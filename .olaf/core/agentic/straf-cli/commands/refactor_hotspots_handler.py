"""
Handler for the refactor-hotspots command.
Architecture: Iterative file-by-file improvement with before/after risk measurement.
"""

import os
import sys
import json
import asyncio
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional

# CRITICAL: Bypass all tool confirmations for autonomous execution
os.environ['BYPASS_TOOL_CONSENT'] = 'true'

# Add parent directory to sys.path for imports
parent_dir = Path(__file__).parent.parent
if str(parent_dir) not in sys.path:
    sys.path.insert(0, str(parent_dir))

from agents.hotspot_analyzer_agent_strands import HotspotAnalyzerAgentStrands
from agents.remediation_planner_agent_strands import RemediationPlannerAgentStrands
from agents.refactor_dispatcher_agent import RefactorDispatcherAgent
from agents.lsp_refactor_agent import LSPRefactorAgent
from agents.llm_refactor_agent_strands import LLMRefactorAgent
from agents.invariant_checker_agent import InvariantCheckerAgent
from agents.architectural_refactoring_agent import ArchitecturalRefactoringAgent
from lsp_clients.lsp_client_pool import LSPClientPool

logger = logging.getLogger(__name__)


def handle_refactor_hotspots(args, config):
    """
    Entry point for refactor-hotspots command (called by argparse CLI).
    
    Args:
        args: Argparse namespace with command arguments
        config: Configuration dictionary
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        asyncio.run(execute_refactor_hotspots(args, config))
        return 0
    except Exception as e:
        logger.error(f"Refactor-hotspots failed: {e}", exc_info=True)
        return 1


def run_hotspotizer(workspace_path: Path, top_n: int, hotspotizer_path: Path) -> List[Dict[str, Any]]:
    """
    Run olaf-hotspotizer and return ranked list of files with risk scores and MI.
    
    The hotspotizer now automatically computes MI, so no separate enrichment needed.
    
    Returns:
        List of hotspot dicts with file, risk_score, mi, cyclomatic_complexity, etc.
        Sorted by MI (lowest first = worst maintainability = highest priority)
    """
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
        json_output_path = tmp.name
    
    try:
        result = subprocess.run(
            [
                'python', str(hotspotizer_path),
                '--repo-path', str(workspace_path),
                '--top', str(top_n),
                '--output-json', json_output_path
            ],
            capture_output=True,
            text=True,
            timeout=300  # Increased timeout for MI calculation
        )
        
        if result.returncode != 0:
            logger.error(f"Hotspotizer failed: {result.stderr}")
            return []
        
        # Read JSON output
        with open(json_output_path, 'r', encoding='utf-8') as f:
            hotspots = json.load(f)
        
        # Hotspots are already sorted by MI (lowest first) from olaf-hotspotizer
        return hotspots
    except Exception as e:
        logger.error(f"Error running hotspotizer: {e}")
        return []
    finally:
        Path(json_output_path).unlink(missing_ok=True)


async def execute_refactor_hotspots(args, config):
    """
    Main execution logic for refactor-hotspots command.
    
    Workflow for EACH file:
    1. Measure initial metrics (hotspotizer with MI)
    2. Analyze against standards → Get violations
    3. Prioritize violations → Pick auto-refactorable ones
    4. Apply ONE refactoring
    5. Measure new metrics (hotspotizer with MI)
    6. Compare improvement
    7. Repeat or move to next file
    """
    # Extract parameters
    workspace_path = Path(args.repo_path).resolve()
    top_n = args.top if hasattr(args, 'top') else 5
    auto_refactor = args.auto_refactor if hasattr(args, 'auto_refactor') else False
    
    # AWS config
    model_id = config['default_model']
    aws_profile = config['aws_profile']
    bedrock_region = config['bedrock_region']
    
    logger.info("="*80)
    logger.info("REFACTOR-HOTSPOTS: Iterative File-by-File Improvement")
    logger.info("="*80)
    logger.info(f"Workspace: {workspace_path}")
    logger.info(f"Top files: {top_n}, Auto-refactor: {auto_refactor}")
    logger.info("="*80)
    
    # Get hotspotizer path
    scripts_dir = Path(__file__).parent.parent.parent.parent / 'scripts' / 'olaf-hotspotizer'
    hotspotizer_path = scripts_dir / 'olaf-hotspotizer.py'
    
    if not hotspotizer_path.exists():
        logger.error(f"Hotspotizer not found: {hotspotizer_path}")
        return
    
    # Get standards path
    standards_path = Path(__file__).parent.parent.parent.parent.parent / 'data' / 'practices' / 'standards' / 'universal-coding-standards.md'
    if not standards_path.exists():
        logger.error(f"Coding standards not found: {standards_path}")
        return
    
    # Initialize LSP pool
    logger.info("\nInitializing LSP client pool...")
    lsp_pool = LSPClientPool(workspace_root=workspace_path)
    
    try:
        # PHASE 1: Initial hotspot analysis (now includes MI automatically)
        logger.info("\n" + "="*80)
        logger.info("PHASE 1: INITIAL HOTSPOT ANALYSIS")
        logger.info("="*80)
        
        initial_hotspots = run_hotspotizer(workspace_path, top_n, hotspotizer_path)
        
        if not initial_hotspots:
            logger.info("No hotspots found. Codebase is healthy or has no recent changes.")
            return
        
        # Check if MI is available AND valid (not 0.0 which indicates calculation error)
        has_mi = initial_hotspots and 'maintainability_index' in initial_hotspots[0] and initial_hotspots[0]['maintainability_index'] > 0
        
        logger.info(f"\nFound {len(initial_hotspots)} hotspot files:")
        
        # Display with MI only if valid
        if has_mi:
            logger.info("Files ranked by Maintainability Index (lowest first = needs most work)\n")
            logger.info("{:<40} {:>6} {:>8} {:>8} {:>15}".format(
                "File", "MI", "CC", "LOC", "Category"))
            logger.info("-" * 80)
            for h in initial_hotspots:
                logger.info("{:<40} {:>6.1f} {:>8} {:>8} {:>15}".format(
                    h['file'][:40], 
                    h.get('maintainability_index', 0),
                    h.get('cyclomatic_complexity', 0),
                    h['loc'],
                    h.get('mi_category', 'unknown')
                ))
        else:
            logger.info("Files ranked by Risk Score (higher = more complex/changed)\n")
            logger.info("{:<50} {:>12} {:>8} {:>12}".format("File", "Risk Score", "Mods", "LOC"))
            logger.info("-" * 84)
            for h in initial_hotspots:
                logger.info("{:<50} {:>12.2f} {:>8} {:>12}".format(
                    h['file'][:50], 
                    h['risk_score'], 
                    h['modifications'], 
                    h['loc']
                ))
        
        # Initialize AI agents
        logger.info("\n" + "="*80)
        logger.info("PHASE 2: INITIALIZING AI AGENTS")
        logger.info("="*80)
        
        import boto3
        session = boto3.Session(profile_name=aws_profile)
        bedrock_runtime = session.client('bedrock-runtime', region_name=bedrock_region)
        
        prompts_dir = Path(__file__).parent.parent / 'prompts'
        
        hotspot_analyzer = HotspotAnalyzerAgentStrands(
            bedrock_runtime=bedrock_runtime,
            model_id=model_id,
            prompt_path=prompts_dir / 'hotspot_analyzer.md',
            workspace_root=workspace_path,
            aws_profile=aws_profile,
            aws_region=bedrock_region
        )
        
        remediation_planner = RemediationPlannerAgentStrands(
            bedrock_runtime=bedrock_runtime,
            model_id=model_id,
            prompt_path=prompts_dir / 'remediation_planner.md',
            workspace_root=workspace_path,
            aws_profile=aws_profile,
            aws_region=bedrock_region
        )
        
        lsp_refactor = LSPRefactorAgent(lsp_pool=lsp_pool)
        
        # Agent 4: Architectural Refactoring Agent (for complex multi-file changes)
        architectural_refactor = ArchitecturalRefactoringAgent(
            lsp_pool=lsp_pool,
            bedrock_runtime=bedrock_runtime,
            model_id=model_id,
            workspace_root=workspace_path,
            aws_profile=aws_profile,
            aws_region=bedrock_region
        )
        
        logger.info("Agents initialized")
        
        # PHASE 3: Process each file iteratively
        logger.info("\n" + "="*80)
        logger.info("PHASE 3: FILE-BY-FILE REFACTORING")
        logger.info("="*80)
        
        improvements_log = []
        
        for idx, hotspot in enumerate(initial_hotspots, 1):
            logger.info(f"\n{'='*80}")
            logger.info(f"FILE {idx}/{len(initial_hotspots)}: {hotspot['file']}")
            
            # Show MI only if valid (>0), otherwise fall back to risk score
            if has_mi:
                mi_score = hotspot.get('maintainability_index', 0)
                mi_category = hotspot.get('mi_category', 'unknown')
                cc = hotspot.get('cyclomatic_complexity', 0)
                logger.info(f"Maintainability Index: {mi_score:.1f} ({mi_category})")
                logger.info(f"Cyclomatic Complexity: {cc}")
            else:
                logger.info(f"Risk Score: {hotspot['risk_score']:.2f} (MI calculation pending fix)")
            
            logger.info(f"{'='*80}")
            
            # Track created files for this refactoring session
            created_files_list = []
            
            file_path = Path(workspace_path) / hotspot['file']
            if not file_path.exists():
                logger.warning(f"File not found: {file_path}")
                continue
            
            # Step 1: Analyze against standards
            logger.info("\nStep 1: Analyzing against universal coding standards...")
            
            try:
                file_content = file_path.read_text(encoding='utf-8')
            except Exception as e:
                logger.error(f"Error reading file: {e}")
                continue
            
            violations = await hotspot_analyzer.analyze_file(
                file_path=str(file_path),
                file_content=file_content,
                standards_path=str(standards_path),
                hotspot_metrics=hotspot
            )
            
            if not violations:
                logger.info("  No violations found - file meets coding standards!")
                continue
            
            # Step 2: Plan remediation strategies using Agent 2
            logger.info(f"\nStep 2: Planning remediation strategies for {len(violations)} violations...")
            
            remediation_plans_data = await remediation_planner.plan_remediations(
                violations=violations,
                file_path=str(file_path),
                file_size_lines=len(file_content.splitlines()),
                hotspot_metrics=hotspot
            )
            
            remediation_plans = remediation_plans_data.get('remediation_plans', [])
            summary = remediation_plans_data.get('summary', {})
            
            logger.info(f"  Total violations: {summary.get('total', 0)}")
            logger.info(f"  Auto-refactorable: {summary.get('auto_refactorable', 0)}")
            logger.info(f"  Report-only: {summary.get('report_only', 0)}")
            logger.info(f"  LLM-routable: {summary.get('llm_routable', 0)}")
            logger.info(f"  Architectural-routable: {summary.get('architectural_routable', 0)}")
            
            # Filter auto-refactorable plans
            auto_refactorable_plans = [p for p in remediation_plans 
                                      if p.get('strategy') in ['lsp', 'llm', 'architectural_refactoring']]
            
            if auto_refactorable_plans:
                logger.info("\n  Top remediation plans:")
                for i, plan in enumerate(auto_refactorable_plans[:3], 1):
                    logger.info(f"    {i}. [{plan.get('strategy', 'unknown').upper()}] {plan.get('action', 'unknown')} (priority: {plan.get('priority', 0)})")
                    logger.info(f"       Effort: {plan.get('estimated_effort', 'unknown')} | Complexity: {plan.get('complexity', 'unknown')}")
            
            # Step 3: Apply refactoring (if enabled)
            if auto_refactor and auto_refactorable_plans:
                logger.info("\nStep 3: Executing refactorings...")
                
                # Separate LSP, LLM, and Architectural plans
                lsp_plans = [p for p in auto_refactorable_plans if p.get('strategy') == 'lsp']
                llm_plans = [p for p in auto_refactorable_plans if p.get('strategy') == 'llm']
                arch_plans = [p for p in auto_refactorable_plans if p.get('strategy') == 'architectural_refactoring']
                
                logger.info(f"  LSP plans: {len(lsp_plans)}")
                logger.info(f"  LLM plans: {len(llm_plans)}")
                logger.info(f"  Architectural plans: {len(arch_plans)}")
                
                refactoring_success = False
                applied_action = None
                
                # Try Architectural refactoring first (highest priority for DI)
                if arch_plans:
                    logger.info("\n  Attempting Architectural refactoring...")
                    top_arch_plan = arch_plans[0]
                    action = top_arch_plan.get('action')
                    logger.info(f"    Action: {action}")
                    
                    coordinates = top_arch_plan.get('coordinates', {})
                    action_parameters = top_arch_plan.get('action_parameters', {})
                    
                    if not coordinates or not action_parameters:
                        logger.warning("    ⚠ Missing coordinates or action_parameters - skipping")
                    else:
                        # Route to appropriate architectural refactoring method
                        if action == 'inject_dependency':
                            result = await architectural_refactor.implement_dependency_injection(
                                coordinates=coordinates,
                                action_parameters=action_parameters
                            )
                        elif action == 'extract_to_factory':
                            result = await architectural_refactor.extract_to_factory(
                                coordinates=coordinates,
                                action_parameters=action_parameters
                            )
                        elif action == 'introduce_interface':
                            result = await architectural_refactor.introduce_interface(
                                coordinates=coordinates,
                                action_parameters=action_parameters
                            )
                        else:
                            logger.warning(f"    ⚠ Unknown architectural action: {action}")
                            result = {"success": False, "error": f"Unknown action: {action}"}
                        
                        if result.get('success'):
                            logger.info("    ✓ Architectural refactoring completed successfully")
                            refactoring_success = True
                            applied_action = action
                        else:
                            logger.warning(f"    ⚠ Architectural refactoring failed: {result.get('error')}")
                
                # Try LSP next (if architectural didn't succeed)
                if not refactoring_success and lsp_plans:
                    logger.info("\n  Attempting LSP refactoring...")
                    top_lsp_plan = lsp_plans[0]
                    logger.info(f"    Action: {top_lsp_plan.get('action')}")
                    
                    result = await lsp_refactor.execute_refactor_task(
                        task=top_lsp_plan.get('violation'),
                        workspace_path=str(workspace_path)
                    )
                    
                    if result.get('success'):
                        logger.info("    ✓ LSP refactoring applied successfully")
                        refactoring_success = True
                        applied_action = top_lsp_plan.get('action')
                    else:
                        logger.warning(f"    ⚠ LSP refactoring failed: {result.get('error')}")
                
                # Fallback to LLM for complex refactorings
                if not refactoring_success and llm_plans:
                    logger.info("\n  Applying LLM refactoring...")
                    
                    # Use batching strategy from planner
                    top_llm_plan = llm_plans[0]
                    batching = top_llm_plan.get('batching', 'single')
                    
                    logger.info(f"    Batching strategy: {batching}")
                    
                    if batching == 'batch' and len(llm_plans) <= 5:
                        # Batch mode: apply all LLM plans at once
                        logger.info(f"    Strategy: Batch all {len(llm_plans)} violations together")
                        plans_to_apply = [llm_plans]  # Wrap in list for uniform processing
                    else:
                        # Single mode: process each violation individually
                        logger.info(f"    Strategy: Process {len(llm_plans)} violations one at a time")
                        plans_to_apply = [[plan] for plan in llm_plans]  # Each plan in its own batch
                    
                    # Initialize LLM refactor agent once (pass AWS profile/region for credentials)
                    llm_refactor = LLMRefactorAgent(
                        bedrock_runtime=bedrock_runtime,
                        model_id=model_id,
                        prompt_path=prompts_dir / 'llm_refactor.md',
                        workspace_root=workspace_path,
                        aws_profile=aws_profile,
                        aws_region=bedrock_region
                    )
                    
                    # Process each batch (batch mode = 1 iteration, single mode = N iterations)
                    for batch_idx, plan_batch in enumerate(plans_to_apply, 1):
                        logger.info(f"\n    Processing batch {batch_idx}/{len(plans_to_apply)}:")
                        
                        # Pass entire plans (not just violation objects) so formatter can access action/steps
                        plans_for_agent = plan_batch  # Pass full plan objects
                        
                        for plan in plan_batch:
                            logger.info(f"      - {plan.get('action')}: {plan.get('violation', {}).get('rationale', 'no desc')[:60]}")
                        
                        result = await llm_refactor.refactor_file(
                            file_path=str(file_path),
                            file_content=file_content,
                            violations=plans_for_agent  # Pass full plans, not just violation objects
                        )
                        
                        if result.get('success'):
                            logger.info(f"    ✓ Batch {batch_idx} refactoring applied successfully")
                            
                            # Apply changes to disk
                            apply_result = await llm_refactor.apply_refactoring(result)
                            
                            if apply_result.get('success'):
                                files_created_count = apply_result.get('files_created', 0)
                                logger.info(f"      Files modified: {apply_result.get('files_modified', 0)}")
                                logger.info(f"      Files created: {files_created_count}")
                                refactoring_success = True
                                applied_action = ', '.join([p.get('action', 'unknown') for p in plan_batch])
                                
                                # Track created files for split_file refactorings
                                created_files_list = apply_result.get('created_files', [])
                            else:
                                logger.error(f"    ✗ Failed to apply changes: {apply_result.get('error')}")
                        else:
                            logger.error(f"    ✗ Batch {batch_idx} refactoring failed: {result.get('error')}")
                
                # Step 4: Measure improvement (only if refactoring succeeded)
                if refactoring_success:
                    logger.info("\nStep 4: Measuring improvement...")
                    
                    # Re-run hotspotizer with larger top-N to ensure we capture all related files
                    measurement_top_n = max(100, top_n * 10)
                    new_hotspots = run_hotspotizer(workspace_path, measurement_top_n, hotspotizer_path)
                    
                    # Calculate old metrics (just the original file)
                    old_mi = hotspot.get('maintainability_index', 0)
                    old_risk = hotspot['risk_score']
                    old_loc = hotspot.get('loc', 0)
                    old_complexity = hotspot.get('cyclomatic_complexity', hotspot.get('conditional_count', 0))
                    old_halstead = hotspot.get('halstead_volume', 0)
                    
                    # Calculate new metrics (original file + any created files for split_file refactorings)
                    new_mi_total = 0.0
                    new_risk = 0.0
                    new_loc_total = 0
                    new_complexity_total = 0
                    new_halstead_total = 0.0
                    files_measured = []
                    files_details = []  # For detailed breakdown
                    
                    # Measure the original file
                    new_hotspot = next((h for h in new_hotspots if h['file'] == hotspot['file']), None)
                    if new_hotspot:
                        new_mi_total += new_hotspot.get('maintainability_index', 0)
                        new_risk += new_hotspot['risk_score']
                        new_loc_total += new_hotspot.get('loc', 0)
                        new_complexity_total += new_hotspot.get('cyclomatic_complexity', new_hotspot.get('conditional_count', 0))
                        new_halstead_total += new_hotspot.get('halstead_volume', 0)
                        files_measured.append(hotspot['file'])
                        files_details.append({
                            'file': hotspot['file'],
                            'mi': new_hotspot.get('maintainability_index', 0),
                            'risk': new_hotspot['risk_score'],
                            'loc': new_hotspot.get('loc', 0),
                            'complexity': new_hotspot.get('cyclomatic_complexity', new_hotspot.get('conditional_count', 0)),
                            'halstead': new_hotspot.get('halstead_volume', 0)
                        })
                    
                    # For split_file refactorings, add metrics from newly created files
                    if created_files_list:
                        logger.info(f"  Including {len(created_files_list)} newly created files in metrics calculation...")
                        for created_file in created_files_list:
                            created_hotspot = next((h for h in new_hotspots if h['file'].endswith(created_file) or created_file.endswith(h['file'])), None)
                            if created_hotspot:
                                new_mi_total += created_hotspot.get('maintainability_index', 0)
                                new_risk += created_hotspot['risk_score']
                                new_loc_total += created_hotspot.get('loc', 0)
                                new_complexity_total += created_hotspot.get('cyclomatic_complexity', created_hotspot.get('conditional_count', 0))
                                new_halstead_total += created_hotspot.get('halstead_volume', 0)
                                files_measured.append(created_file)
                                files_details.append({
                                    'file': created_file,
                                    'mi': created_hotspot.get('maintainability_index', 0),
                                    'risk': created_hotspot['risk_score'],
                                    'loc': created_hotspot.get('loc', 0),
                                    'complexity': created_hotspot.get('cyclomatic_complexity', created_hotspot.get('conditional_count', 0)),
                                    'halstead': created_hotspot.get('halstead_volume', 0)
                                })
                    
                    if new_risk > 0 or new_hotspot:
                        # Calculate improvements
                        num_files_before = 1
                        num_files_after = len(files_measured)
                        
                        # Maintainability Index (primary metric)
                        avg_mi_before = old_mi if old_mi > 0 else 0
                        avg_mi_after = new_mi_total / num_files_after if num_files_after > 0 and new_mi_total > 0 else 0
                        mi_improvement = avg_mi_after - avg_mi_before  # Higher MI is better
                        mi_improvement_pct = (mi_improvement / avg_mi_before * 100) if avg_mi_before > 0 else 0
                        
                        # Average Cyclomatic Complexity per file
                        avg_cc_before = old_complexity / num_files_before if num_files_before > 0 else 0
                        avg_cc_after = new_complexity_total / num_files_after if num_files_after > 0 else 0
                        avg_cc_improvement = avg_cc_before - avg_cc_after
                        avg_cc_improvement_pct = (avg_cc_improvement / avg_cc_before * 100) if avg_cc_before > 0 else 0
                        
                        # Average LOC per file
                        avg_loc_before = old_loc / num_files_before if num_files_before > 0 else 0
                        avg_loc_after = new_loc_total / num_files_after if num_files_after > 0 else 0
                        avg_loc_improvement = avg_loc_before - avg_loc_after
                        avg_loc_improvement_pct = (avg_loc_improvement / avg_loc_before * 100) if avg_loc_before > 0 else 0
                        
                        # Average Halstead Volume per file
                        avg_halstead_before = old_halstead / num_files_before if num_files_before > 0 else 0
                        avg_halstead_after = new_halstead_total / num_files_after if num_files_after > 0 else 0
                        avg_halstead_improvement = avg_halstead_before - avg_halstead_after
                        avg_halstead_improvement_pct = (avg_halstead_improvement / avg_halstead_before * 100) if avg_halstead_before > 0 else 0
                        
                        # Max complexity (worst single file)
                        max_cc_before = old_complexity
                        max_cc_after = max([f['complexity'] for f in files_details]) if files_details else 0
                        max_cc_improvement = max_cc_before - max_cc_after
                        max_cc_improvement_pct = (max_cc_improvement / max_cc_before * 100) if max_cc_before > 0 else 0
                        
                        # Total risk improvement
                        risk_improvement = old_risk - new_risk
                        risk_improvement_pct = (risk_improvement / old_risk * 100) if old_risk > 0 else 0
                        
                        # Log comprehensive metrics
                        logger.info(f"\n  📊 METRICS COMPARISON:")
                        logger.info(f"  ┌─ File Count")
                        logger.info(f"  │  Before: {num_files_before} file")
                        logger.info(f"  │  After:  {num_files_after} files (+{num_files_after - num_files_before})")
                        
                        # Show MI if available
                        if avg_mi_before > 0 or avg_mi_after > 0:
                            logger.info(f"  │")
                            logger.info(f"  ├─ 🌟 Maintainability Index (0-100, higher is better)")
                            logger.info(f"  │  Before: {avg_mi_before:.1f}")
                            logger.info(f"  │  After:  {avg_mi_after:.1f}")
                            logger.info(f"  │  Change: {mi_improvement:+.1f} ({mi_improvement_pct:+.1f}%) {'✅' if mi_improvement > 0 else '⚠️'}")
                        
                        logger.info(f"  │")
                        logger.info(f"  ├─ Total Risk")
                        logger.info(f"  │  Before: {old_risk:.2f}")
                        logger.info(f"  │  After:  {new_risk:.2f}")
                        logger.info(f"  │  Change: {risk_improvement:+.2f} ({risk_improvement_pct:+.1f}%)")
                        logger.info(f"  │")
                        logger.info(f"  ├─ Average Cyclomatic Complexity (per file)")
                        logger.info(f"  │  Before: {avg_cc_before:.1f}")
                        logger.info(f"  │  After:  {avg_cc_after:.1f}")
                        logger.info(f"  │  Change: {avg_cc_improvement:+.1f} ({avg_cc_improvement_pct:+.1f}%) {'✅' if avg_cc_improvement > 0 else '⚠️'}")
                        logger.info(f"  │")
                        logger.info(f"  ├─ Max Cyclomatic Complexity (worst file)")
                        logger.info(f"  │  Before: {max_cc_before:.0f}")
                        logger.info(f"  │  After:  {max_cc_after:.0f}")
                        logger.info(f"  │  Change: {max_cc_improvement:+.0f} ({max_cc_improvement_pct:+.1f}%) {'✅' if max_cc_improvement > 0 else '⚠️'}")
                        
                        if avg_halstead_before > 0 or avg_halstead_after > 0:
                            logger.info(f"  │")
                            logger.info(f"  ├─ Average Halstead Volume (per file)")
                            logger.info(f"  │  Before: {avg_halstead_before:.1f}")
                            logger.info(f"  │  After:  {avg_halstead_after:.1f}")
                            logger.info(f"  │  Change: {avg_halstead_improvement:+.1f} ({avg_halstead_improvement_pct:+.1f}%) {'✅' if avg_halstead_improvement > 0 else '⚠️'}")
                        
                        logger.info(f"  │")
                        logger.info(f"  └─ Average Lines of Code (per file)")
                        logger.info(f"     Before: {avg_loc_before:.0f} LOC")
                        logger.info(f"     After:  {avg_loc_after:.0f} LOC")
                        logger.info(f"     Change: {avg_loc_improvement:+.0f} ({avg_loc_improvement_pct:+.1f}%) {'✅' if avg_loc_improvement > 0 else '⚠️'}")
                        
                        if len(files_details) > 1:
                            logger.info(f"\n  📁 Per-File Breakdown:")
                            for detail in files_details:
                                mi_str = f"MI={detail.get('mi', 0):.1f}, " if 'mi' in detail else ""
                                logger.info(f"     • {detail['file']}: {mi_str}{detail['loc']} LOC, CC={detail['complexity']:.0f}, Risk={detail['risk']:.2f}")
                        
                        improvements_log.append({
                            'file': hotspot['file'],
                            'old_mi': avg_mi_before,
                            'new_mi': avg_mi_after,
                            'mi_improvement': mi_improvement,
                            'mi_improvement_pct': mi_improvement_pct,
                            'old_risk': old_risk,
                            'new_risk': new_risk,
                            'improvement': risk_improvement,
                            'improvement_pct': risk_improvement_pct,
                            'action': applied_action,
                            'files_measured': num_files_after,
                            'avg_cc_before': avg_cc_before,
                            'avg_cc_after': avg_cc_after,
                            'avg_cc_improvement': avg_cc_improvement,
                            'avg_cc_improvement_pct': avg_cc_improvement_pct,
                            'max_cc_before': max_cc_before,
                            'max_cc_after': max_cc_after,
                            'avg_loc_before': avg_loc_before,
                            'avg_loc_after': avg_loc_after,
                            'files_details': files_details
                        })
                    else:
                        logger.warning("  File no longer in hotspot list (good!)")
                else:
                    logger.error("  ✗ All refactoring attempts failed")
            else:
                logger.info("\nDry-run mode: Use --auto-refactor to apply changes")
        
        # PHASE 4: MI-Based Summary
        if improvements_log:
            logger.info("\n" + "="*80)
            logger.info("MAINTAINABILITY INDEX - FINAL METRICS (AFTER REFACTORING)")
            logger.info("="*80)
            
            # Aggregate all files created during refactoring
            all_created_files = []
            total_files_created = 0
            for imp in improvements_log:
                file_count = imp.get('files_measured', 1)
                total_files_created += file_count
                
                # Collect file details
                for detail in imp.get('files_details', []):
                    all_created_files.append(detail)
            
            if all_created_files:
                logger.info(f"Files Created: {total_files_created} files (split from {len(improvements_log)} original file(s))")
                logger.info("")
                logger.info("{:<40} {:>6} {:>6} {:>10} {:>6} {:>15}".format(
                    "File", "LOC", "CC", "HV", "MI", "Category"))
                logger.info("-" * 90)
                
                for detail in all_created_files:
                    file_name = detail['file'].split('/')[-1]  # Get just filename
                    logger.info("{:<40} {:>6} {:>6} {:>10.0f} {:>6.1f} {:>15}".format(
                        file_name[:40],
                        detail.get('loc', 0),
                        detail.get('complexity', 0),
                        detail.get('halstead', 0),
                        detail.get('mi', 0),
                        get_mi_category(detail.get('mi', 0))
                    ))
                
                # Calculate average MI across all created files
                avg_mi = sum(f.get('mi', 0) for f in all_created_files) / len(all_created_files)
                avg_loc = sum(f.get('loc', 0) for f in all_created_files) / len(all_created_files)
                avg_cc = sum(f.get('complexity', 0) for f in all_created_files) / len(all_created_files)
                avg_hv = sum(f.get('halstead', 0) for f in all_created_files) / len(all_created_files)
                
                logger.info("")
                logger.info(f"SUMMARY ({total_files_created} files):")
                logger.info(f"  Average MI per file:       {avg_mi:.1f}  {'⚠️' if avg_mi < 65 else '✅'}  {get_mi_category(avg_mi).upper()}")
                logger.info(f"  Average LOC per file:      {avg_loc:.1f}")
                logger.info(f"  Average CC per file:       {avg_cc:.1f}")
                logger.info(f"  Average HV per file:       {avg_hv:.1f}")
            
            # Show improvement analysis
            logger.info("")
            logger.info("="*80)
            logger.info("IMPROVEMENT ANALYSIS")
            logger.info("="*80)
            
            # Calculate aggregated before/after metrics
            total_mi_before = sum(imp.get('old_mi', 0) for imp in improvements_log)
            total_mi_after = sum(imp.get('new_mi', 0) for imp in improvements_log)
            total_loc_before = sum(imp.get('avg_loc_before', 0) for imp in improvements_log)
            total_loc_after = sum(imp.get('avg_loc_after', 0) for imp in improvements_log)
            total_cc_before = sum(imp.get('avg_cc_before', 0) for imp in improvements_log)
            total_cc_after = sum(imp.get('avg_cc_after', 0) for imp in improvements_log)
            total_hv_before = sum(imp.get('avg_halstead_before', 0) for imp in improvements_log if imp.get('avg_halstead_before'))
            total_hv_after = sum(imp.get('avg_halstead_after', 0) for imp in improvements_log if imp.get('avg_halstead_after'))
            
            num_files = len(improvements_log)
            avg_mi_before = total_mi_before / num_files if num_files > 0 else 0
            avg_mi_after = total_mi_after / num_files if num_files > 0 else 0
            avg_loc_before = total_loc_before / num_files if num_files > 0 else 0
            avg_loc_after = total_loc_after / num_files if num_files > 0 else 0
            avg_cc_before = total_cc_before / num_files if num_files > 0 else 0
            avg_cc_after = total_cc_after / num_files if num_files > 0 else 0
            avg_hv_before = total_hv_before / num_files if num_files > 0 and total_hv_before > 0 else 0
            avg_hv_after = total_hv_after / num_files if num_files > 0 and total_hv_after > 0 else 0
            
            # Calculate improvements
            mi_change = avg_mi_after - avg_mi_before
            mi_pct = (mi_change / avg_mi_before * 100) if avg_mi_before > 0 else 0
            loc_change = avg_loc_before - avg_loc_after
            loc_pct = (loc_change / avg_loc_before * 100) if avg_loc_before > 0 else 0
            cc_change = avg_cc_before - avg_cc_after
            cc_pct = (cc_change / avg_cc_before * 100) if avg_cc_before > 0 else 0
            hv_change = avg_hv_before - avg_hv_after
            hv_pct = (hv_change / avg_hv_before * 100) if avg_hv_before > 0 else 0
            
            logger.info("{:<25} {:>12} {:>12} {:>15} {:>15}".format(
                "Metric", "Before", "After", "Change", "% Improvement"))
            logger.info("-" * 80)
            
            logger.info("{:<25} {:>12.1f} {:>12.1f} {:>15} {:>15} {}".format(
                "Maintainability Index",
                avg_mi_before,
                avg_mi_after,
                f"{mi_change:+.1f}",
                f"{mi_pct:+.1f}%",
                "✅" if mi_change > 0 else "⚠️"
            ))
            
            logger.info("{:<25} {:>12.1f} {:>12.1f} {:>15} {:>15} {}".format(
                "Avg LOC per file",
                avg_loc_before,
                avg_loc_after,
                f"{loc_change:+.1f}",
                f"{loc_pct:+.1f}%",
                "✅" if loc_change > 0 else "⚠️"
            ))
            
            logger.info("{:<25} {:>12.1f} {:>12.1f} {:>15} {:>15} {}".format(
                "Avg CC per file",
                avg_cc_before,
                avg_cc_after,
                f"{cc_change:+.1f}",
                f"{cc_pct:+.1f}%",
                "✅" if cc_change > 0 else "⚠️"
            ))
            
            if avg_hv_before > 0:
                logger.info("{:<25} {:>12.1f} {:>12.1f} {:>15} {:>15} {}".format(
                    "Avg Halstead Vol",
                    avg_hv_before,
                    avg_hv_after,
                    f"{hv_change:+.1f}",
                    f"{hv_pct:+.1f}%",
                    "✅" if hv_change > 0 else "⚠️"
                ))
            
            logger.info("")
            
            # Status message
            mi_before_cat = get_mi_category(avg_mi_before)
            mi_after_cat = get_mi_category(avg_mi_after)
            logger.info(f"Status: {mi_before_cat.upper()} → {mi_after_cat.upper()}")
            
            # Show note about risk score if it increased
            total_risk_before = sum(imp.get('old_risk', 0) for imp in improvements_log)
            total_risk_after = sum(imp.get('new_risk', 0) for imp in improvements_log)
            if total_risk_after > total_risk_before:
                risk_increase = total_risk_after - total_risk_before
                logger.info("")
                logger.info(f"NOTE: Risk score increased ({total_risk_before:.2f} → {total_risk_after:.2f}, +{risk_increase:.2f}) due to tracking")
                logger.info(f"      {total_files_created} files instead of {len(improvements_log)}, but Maintainability Index shows")
                logger.info(f"      the TRUE improvement: {mi_pct:+.1f}% better code quality!")
            
            logger.info("")
            logger.info(f"Key Achievement: MI improved from {mi_before_cat.upper()} ({avg_mi_before:.1f}) to {mi_after_cat.upper()} ({avg_mi_after:.1f})")
            if avg_cc_before > 0:
                logger.info(f"  - File complexity reduced by {cc_pct:.0f}%")
            if mi_pct > 0:
                improvement_factor = (avg_mi_after / avg_mi_before) if avg_mi_before > 0 else 0
                logger.info(f"  - Code is now {improvement_factor:.1f}x more maintainable")
            logger.info("="*80)
    
    finally:
        logger.info("\nShutting down LSP servers...")
        await lsp_pool.stop_all()
        logger.info("Done.")


def get_mi_category(mi_score: float) -> str:
    """Helper to get MI category string."""
    if mi_score >= 85:
        return "Excellent"
    elif mi_score >= 65:
        return "Good"
    elif mi_score >= 50:
        return "Needs Attention"
    else:
        return "Critical"

