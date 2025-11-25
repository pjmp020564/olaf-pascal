"""
Comprehensive Documentation Agents - Full JSDoc + External Docs Generation

This module implements a parallel multi-agent system that generates:
1. Inline JSDoc documentation for all code files
2. External documentation (index.md, architecture.md, control-flow.md, use-cases.md)
3. MkDocs configuration
4. Mermaid diagrams based on actual code structure

Quality target: Match or exceed commit-d02da43 documentation

Constraints:
- Truth-based: Only document what's in the code
- Source attribution: Cite file:line for all claims
- No invention: State "Not found" if missing
- Mermaid diagrams from actual structure
- Parallel execution where possible

Architecture:
Phase 1: Repository Analysis (Sequential)
Phase 2: JSDoc Generation (Parallel - multiple files)
Phase 3: External Docs (Parallel - independent docs)
Phase 4: Quality Review (Sequential)
"""

import boto3
import json
import time
import os
import re
import subprocess
import yaml  # For docker-compose parsing
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from pathlib import Path
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from botocore.exceptions import ClientError
from botocore.config import Config

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger
from strands_errors import ToolExecutionError, WorkflowError
from token_tracker import TokenTracker
from agents.doc_post_processor import DocumentationPostProcessor

logger = get_logger()

# Bedrock timeout configuration - increased for large prompts
BEDROCK_CONFIG = Config(
    read_timeout=900,  # 15 minutes (was 60 seconds default)
    connect_timeout=60,
    retries={'max_attempts': 3, 'mode': 'adaptive'}
)


def create_vscode_link(repo_path: str, file_path: str, start_line: int = None, end_line: int = None) -> str:
    """
    Create VSCode-compatible clickable file link for markdown
    
    Args:
        repo_path: Absolute path to repository root
        file_path: Relative file path from repo root
        start_line: Optional starting line number
        end_line: Optional ending line number
    
    Returns:
        Markdown link like: [file.js:10-20](vscode://file/absolute/path/file.js:10)
        or simple citation: file.js if no line numbers
    
    Examples:
        create_vscode_link("/repo", "src/file.js", 10, 20)
        -> [src/file.js:10-20](vscode://file//repo/src/file.js:10)
    """
    # Normalize path separators for markdown (use forward slashes)
    rel_path = file_path.replace('\\', '/')
    # Create display text
    if start_line and end_line:
        display = f"{rel_path}:{start_line}-{end_line}"
    elif start_line:
        display = f"{rel_path}:{start_line}"
    else:
        display = rel_path
    # Markdown link: [file.js:10-20](/file.js)
    # Remove leading './' if present
    link_path = rel_path.lstrip('./')
    return f"[{display}](/{link_path})"


class RepositoryAnalyzer:
    """
    Phase 1: Analyzes repository structure and creates comprehensive map
    
    This agent scans the entire repository and creates a detailed map
    that all other agents will use. It identifies:
    - All code files by language
    - Project structure and organization
    - Technologies and frameworks
    - Entry points and key files
    - Dependencies and configurations
    """
    
    def __init__(self, model_id: str, profile_name: str, region: str, token_tracker: TokenTracker = None):
        self.model_id = model_id
        self.token_tracker = token_tracker or TokenTracker(model_id)
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime', config=BEDROCK_CONFIG)
            logger.info("RepositoryAnalyzer initialized with extended timeout (900s)")
        except Exception as e:
            raise ToolExecutionError('bedrock_init', str(e))
        
        self.system_prompt = """You are a repository structure analyzer.

CRITICAL RULES:
1. Only describe what you actually see in the code
2. Cite file paths for all observations
3. Identify actual technologies from actual files
4. Map actual directory structure
5. No assumptions or generic descriptions

Provide factual, evidence-based analysis."""
    
    def analyze(self, repo_path: str) -> Dict[str, Any]:
        """Analyze repository and create comprehensive map WITH infrastructure analysis"""
        logger.info(f"Analyzing repository: {repo_path}")
        start_time = time.time()
        
        # Collect all files by type
        files_by_type = self._scan_files(repo_path)
        
        # Extract key information
        structure = self._analyze_structure(repo_path, files_by_type)
        technologies = self._detect_technologies(repo_path, files_by_type)
        entry_points = self._find_entry_points(repo_path, files_by_type)
        dependencies = self._extract_dependencies(repo_path)
        
        # NEW: Run infrastructure analysis upfront (reuse results later)
        logger.info("  Running infrastructure analysis...")
        infra_analyzer = InfrastructureAnalyzer()
        infrastructure = infra_analyzer.analyze(repo_path)
        logger.info(f"  ✓ Found {len(infrastructure['external_services'])} external services, "
                   f"{len(infrastructure['environment_schema'])} env vars, "
                   f"{len(infrastructure['proprietary_frameworks'])} proprietary frameworks")
        
        # Get AI analysis
        analysis_prompt = f"""Analyze this repository structure:

FILES BY TYPE:
{json.dumps({k: len(v) for k, v in files_by_type.items()}, indent=2)}

STRUCTURE:
{structure}

TECHNOLOGIES DETECTED:
{json.dumps(technologies, indent=2)}

ENTRY POINTS:
{json.dumps(entry_points, indent=2)}

Provide:
1. PROJECT TYPE: What kind of application is this?
2. ARCHITECTURE: How is code organized? (cite actual directories)
3. TECH STACK: Technologies found in actual files
4. KEY COMPONENTS: Main modules/services (cite file paths)

Only state what you see in the evidence."""
        
        messages = [{"role": "user", "content": [{"text": analysis_prompt}]}]
        
        # Retry with exponential backoff for throttling
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.bedrock_runtime.converse(
                    modelId=self.model_id,
                    messages=messages,
                    system=[{"text": self.system_prompt}],
                    inferenceConfig={"temperature": 0.2, "maxTokens": 8192}
                )
                
                print(f"  ✅ Repository analysis complete")
                
                # Track token usage
                self.token_tracker.add_from_response(response)
                break
                
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', '')
                if error_code == 'ThrottlingException' and attempt < max_retries - 1:
                    wait_time = (2 ** attempt) * 2  # 2s, 4s, 8s
                    logger.warning(f"Throttled, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    raise
        
        ai_analysis = ""
        for block in response['output']['message'].get('content', []):
            if 'text' in block:
                ai_analysis += block['text']
        
        duration = time.time() - start_time
        
        return {
            'repo_path': repo_path,
            'files_by_type': files_by_type,
            'structure': structure,
            'technologies': technologies,
            'entry_points': entry_points,
            'dependencies': dependencies,
            'infrastructure': infrastructure,  # NEW: Infrastructure analysis results
            'ai_analysis': ai_analysis,
            'metadata': {
                'agent': 'repository_analyzer',
                'duration': round(duration, 2),
                'total_files': sum(len(v) for v in files_by_type.values())
            }
        }
    
    def _scan_files(self, repo_path: str) -> Dict[str, List[str]]:
        """Scan and categorize all files"""
        files_by_type = {
            'javascript': [], 'typescript': [], 'python': [], 'java': [],
            'go': [], 'csharp': [], 'php': [], 'scala': [], 'c': [], 'cpp': [],
            'config': [], 'docs': []
        }
        
        extensions_map = {
            # JavaScript / TypeScript
            '.js': 'javascript', '.jsx': 'javascript', '.mjs': 'javascript', '.cjs': 'javascript',
            '.ts': 'typescript', '.tsx': 'typescript',
            # Python
            '.py': 'python', '.pyw': 'python', '.pyx': 'python',
            # Java
            '.java': 'java',
            # Scala
            '.scala': 'scala', '.sc': 'scala',
            # Go
            '.go': 'go',
            # C#
            '.cs': 'csharp',
            # PHP
            '.php': 'php', '.phtml': 'php',
            # C/C++
            '.c': 'c', '.h': 'c',
            '.cpp': 'cpp', '.cc': 'cpp', '.cxx': 'cpp', '.hpp': 'cpp', '.hh': 'cpp', '.hxx': 'cpp',
            # Config files
            '.json': 'config', '.yml': 'config', '.yaml': 'config',
            '.xml': 'config', '.toml': 'config', '.properties': 'config', '.conf': 'config', '.ini': 'config',
            # Documentation
            '.md': 'docs', '.rst': 'docs', '.adoc': 'docs', '.txt': 'docs'
        }
        
        # Comprehensive list of directories to exclude from scanning
        excluded_dirs = {
            # Version control
            '.git', '.svn', '.hg',
            # Dependencies
            'node_modules', 'vendor', 'packages', 'bower_components',
            # Python
            '__pycache__', 'venv', '.venv', 'env', '.env', 'virtualenv', '.pytest_cache', '.mypy_cache', '.tox', 'eggs', '.eggs',
            # Build outputs
            'dist', 'build', 'target', 'out', 'bin', 'obj', '.next', '.nuxt', '.output',
            # IDE/Editor
            '.idea', '.vscode', '.vs', '.eclipse', '.settings',
            # Test coverage
            'coverage', '.coverage', 'htmlcov', '.nyc_output',
            # Temporary
            'tmp', 'temp', '.temp', '.tmp',
            # Logs
            'logs', 'log',
            # Documentation build outputs
            'site', '_site', 'public', '.docusaurus',
            # Java/Maven/Gradle
            'classes', '.gradle', '.mvn',
            # Other
            'cache', '.cache'
        }
        
        for root, dirs, files in os.walk(repo_path):
            # Filter out excluded directories in-place to prevent os.walk from descending into them
            dirs[:] = [d for d in dirs if d not in excluded_dirs and not d.startswith('.')]
            
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in extensions_map:
                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                    file_type = extensions_map[ext]
                    files_by_type[file_type].append(rel_path)
        
        return files_by_type
    
    def _analyze_structure(self, repo_path: str, files_by_type: Dict) -> str:
        """Analyze directory structure"""
        lines = []
        
        def scan_dir(path: str, prefix: str = "", depth: int = 0, max_depth: int = 3):
            if depth > max_depth:
                return
            
            try:
                items = sorted(os.listdir(path))
                # Use the same comprehensive exclusion set
                excluded_dirs = {
                    '.git', '.svn', '.hg', 'node_modules', 'vendor', 'packages', 
                    '__pycache__', 'venv', '.venv', 'env', 'dist', 'build', 'target', 
                    'out', 'bin', '.next', '.idea', '.vscode', 'coverage', 'tmp', 
                    'logs', 'site', '_site', 'public', 'classes', '.gradle', 'cache'
                }
                items = [i for i in items if not i.startswith('.') and i not in excluded_dirs]
                
                for i, item in enumerate(items[:15]):
                    item_path = os.path.join(path, item)
                    is_last = i == len(items) - 1
                    connector = "└── " if is_last else "├── "
                    lines.append(f"{prefix}{connector}{item}")
                    
                    if os.path.isdir(item_path) and depth < max_depth:
                        extension = "    " if is_last else "│   "
                        scan_dir(item_path, prefix + extension, depth + 1, max_depth)
            except:
                pass
        
        lines.append(os.path.basename(repo_path) + "/")
        scan_dir(repo_path)
        return "\n".join(lines[:80])
    
    def _detect_technologies(self, repo_path: str, files_by_type: Dict) -> Dict[str, Any]:
        """Detect technologies from actual files"""
        tech = {'languages': [], 'frameworks': [], 'tools': []}
        
        # Languages from files
        if files_by_type['javascript'] or files_by_type['typescript']:
            tech['languages'].append('JavaScript/TypeScript')
        if files_by_type['python']:
            tech['languages'].append('Python')
        if files_by_type['java']:
            tech['languages'].append('Java')
        if files_by_type['go']:
            tech['languages'].append('Go')
        if files_by_type['csharp']:
            tech['languages'].append('C#')
        
        # Frameworks from package files
        pkg_json = os.path.join(repo_path, 'package.json')
        if os.path.exists(pkg_json):
            try:
                with open(pkg_json, 'r') as f:
                    data = json.load(f)
                    deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                    
                    if 'express' in deps:
                        tech['frameworks'].append('Express.js')
                    if 'react' in deps:
                        tech['frameworks'].append('React')
                    if '@angular/core' in deps:
                        tech['frameworks'].append('Angular')
                    if 'vue' in deps:
                        tech['frameworks'].append('Vue.js')
            except:
                pass
        
        # Tools
        if os.path.exists(os.path.join(repo_path, 'Dockerfile')):
            tech['tools'].append('Docker')
        if os.path.exists(os.path.join(repo_path, '.github')):
            tech['tools'].append('GitHub Actions')
        
        return tech
    
    def _find_entry_points(self, repo_path: str, files_by_type: Dict) -> List[str]:
        """Find application entry points"""
        entry_files = ['index.js', 'main.js', 'app.js', 'server.js', 
                      'main.py', 'app.py', '__main__.py',
                      'Main.java', 'Application.java',
                      'main.go', 'main.ts', 'index.ts']
        
        found = []
        for entry in entry_files:
            for root, dirs, files in os.walk(repo_path):
                if entry in files:
                    rel_path = os.path.relpath(os.path.join(root, entry), repo_path)
                    found.append(rel_path)
                    break
        
        return found[:5]
    
    def _extract_dependencies(self, repo_path: str) -> Dict[str, Any]:
        """Extract dependencies from manifest files"""
        deps = {}
        
        # package.json
        pkg_json = os.path.join(repo_path, 'package.json')
        if os.path.exists(pkg_json):
            try:
                with open(pkg_json, 'r') as f:
                    data = json.load(f)
                    deps['npm'] = {
                        'dependencies': list(data.get('dependencies', {}).keys())[:20],
                        'devDependencies': list(data.get('devDependencies', {}).keys())[:20]
                    }
            except:
                pass
        
        return deps



class JSDocGenerator:
    """
    Phase 2: Generates comprehensive JSDoc for code files
    
    Processes files in parallel and generates JSDoc comments matching
    the quality of commit-d02da43:
    - @param with detailed descriptions
    - @returns with comprehensive info
    - @throws for error conditions
    - @example with usage examples
    - @remarks for implementation context
    """
    
    def __init__(self, model_id: str, profile_name: str, region: str, token_tracker: TokenTracker = None):
        self.model_id = model_id
        self.token_tracker = token_tracker or TokenTracker(model_id)
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime', config=BEDROCK_CONFIG)
            logger.info("JSDocGenerator initialized with extended timeout (900s)")
        except Exception as e:
            raise ToolExecutionError('bedrock_init', str(e))
        
        self.system_prompt = """You are a JSDoc specialist following production best practices.

CRITICAL: NEVER REMOVE EXISTING JSDOC
- Keep ALL existing @param, @returns, @throws, @since, @deprecated
- Keep existing @example if present (though avoid adding new ones)
- NEVER shorten or simplify existing docs

ESSENTIAL TAGS (always add if missing):
- @param {{type}} name - description (for every parameter)
- @returns {{type}} description (for return values)
- @throws {{ErrorType}} description (for exceptions)
- Description on first line

FREQUENTLY RECOMMENDED (add if applicable):
- @since version (when feature was added)
- @deprecated [description] (for obsolete code)
- @async (for async functions)
- @static, @private, @readonly (for modifiers)

AVOID ADDING (unless already present):
- @example (use unit tests instead)
- @author (git history provides this)
- @version (package.json handles this)
- @todo (use issue trackers)

GOLDEN RULES:
1. Focus on WHY, not WHAT (code shows what)
2. Document business logic and edge cases
3. Always document exceptions
4. Keep existing docs unchanged
5. For TypeScript: focus on behavior, not types
6. NEVER invent meanings for acronyms (SSP, API, etc.) - leave as-is
7. NEVER translate or interpret acronyms - use them exactly

Preserve existing > Add missing. Never reduce or invent!"""
    
    def generate_jsdoc_for_files(self, repo_analysis: Dict, output_dir: str, 
                                max_files: int = 10000, resume: bool = True) -> Dict[str, Any]:
        """
        Generate JSDoc for files iteratively with progress tracking
        
        Args:
            repo_analysis: Repository analysis results
            output_dir: Where to save documented files
            max_files: Maximum number of files to process (default: 10000)
            resume: If True, skip already processed files
        """
        logger.info(f"Generating JSDoc documentation (max {max_files} files)")
        start_time = time.time()
        
        # Get JavaScript/TypeScript files
        js_files = repo_analysis['files_by_type'].get('javascript', [])
        ts_files = repo_analysis['files_by_type'].get('typescript', [])
        
        # Filter out .js files that have corresponding .ts files (compiled output)
        ts_basenames = set()
        for ts_file in ts_files:
            # Get the base name without extension
            base = os.path.splitext(ts_file)[0]
            ts_basenames.add(base)
        
        filtered_js_files = []
        skipped_compiled = 0
        for js_file in js_files:
            base = os.path.splitext(js_file)[0]
            if base in ts_basenames:
                # This .js file has a corresponding .ts file, skip it
                skipped_compiled += 1
            else:
                filtered_js_files.append(js_file)
        
        if skipped_compiled > 0:
            logger.info(f"Skipped {skipped_compiled} .js files that have corresponding .ts files")
            print(f"  Skipped {skipped_compiled} compiled .js files (have .ts source)")
        
        all_files = (filtered_js_files + ts_files)[:max_files]
        
        repo_path = repo_analysis['repo_path']
        total_files = len(all_files)
        
        # Progress tracking
        progress_file = os.path.join(output_dir, '.jsdoc_progress.json')
        processed_files = set()
        
        if resume and os.path.exists(progress_file):
            try:
                with open(progress_file, 'r') as f:
                    progress_data = json.load(f)
                    processed_files = set(progress_data.get('processed', []))
                logger.info(f"Resuming: {len(processed_files)} files already processed")
            except:
                pass
        
        results = []
        skipped = 0
        failed = 0
        skipped_files_details = []  # Track skipped files with reasons
        failed_files_details = []   # Track failed files with errors
        
        # Filter out already processed files
        files_to_process = [f for f in all_files if f not in processed_files]
        skipped_resume = len(all_files) - len(files_to_process)
        skipped = skipped_resume
        
        if skipped_resume > 0:
            logger.info(f"Resuming: {skipped_resume} files already processed")
            print(f"  Resuming: {skipped_resume} files already processed from previous run")
        
        print(f"  Processing {len(files_to_process)} files in parallel (max 3 concurrent)")
        print()
        
        # Process files in PARALLEL using ThreadPoolExecutor
        completed_count = 0
        
        def process_file_wrapper(file_path):
            """Wrapper to process a single file and save it"""
            try:
                print(f"  🔄 Starting: {file_path}")
                full_path = os.path.join(repo_path, file_path)
                result = self._generate_jsdoc_for_file(full_path, file_path)
                
                if result:
                    # Save file immediately
                    output_file = os.path.join(output_dir, result['file_path'])
                    os.makedirs(os.path.dirname(output_file), exist_ok=True)
                    
                    with open(output_file, 'w', encoding='utf-8') as f:
                        f.write(result['documented_content'])
                    
                    return ('success', file_path, result)
                else:
                    return ('skipped', file_path, None)
                    
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                return ('failed', file_path, str(e))
        
        executor = ThreadPoolExecutor(max_workers=3)
        try:
            # Submit all files
            future_to_file = {executor.submit(process_file_wrapper, f): f for f in files_to_process}
            
            # Process results as they complete with timeout
            for future in as_completed(future_to_file, timeout=3600):  # 1 hour max
                file_path = future_to_file[future]
                completed_count += 1
                
                try:
                    # Get result with timeout
                    status, file_path, data = future.result(timeout=300)  # 5 min per file max
                    
                    if status == 'success':
                        results.append(data)
                        processed_files.add(file_path)
                        print(f"[OK] [{completed_count}/{len(files_to_process)}] {file_path}")
                        logger.info(f"[OK] {file_path}")
                    elif status == 'skipped':
                        print(f"⊘ [{completed_count}/{len(files_to_process)}] {file_path} (already documented)")
                    else:  # failed
                        failed += 1
                        print(f"[X] [{completed_count}/{len(files_to_process)}] {file_path}: {data}")
                    
                    # Update progress periodically
                    if completed_count % 5 == 0:
                        with open(progress_file, 'w') as f:
                            json.dump({
                                'processed': list(processed_files),
                                'total': total_files,
                                'timestamp': datetime.now().isoformat()
                            }, f)
                        
                        elapsed = time.time() - start_time
                        rate = completed_count / (elapsed / 60) if elapsed > 0 else 0
                        remaining = (len(files_to_process) - completed_count) / rate if rate > 0 else 0
                        print(f"  Progress: {completed_count}/{len(files_to_process)} | "
                              f"Success: {len(results)} | Failed: {failed} | "
                              f"Rate: {rate:.1f} files/min | ETA: {remaining:.1f} min")
                        
                except Exception as e:
                    failed += 1
                    logger.error(f"Error getting result for {file_path}: {e}")
                    print(f"[X] [{completed_count}/{len(files_to_process)}] {file_path}: {e}")
                    
                    # Track failed file details
                    try:
                        full_path = os.path.join(repo_path, file_path)
                        if os.path.exists(full_path):
                            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                                lines = len(f.readlines())
                                f.seek(0)
                                content = f.read()
                                tokens = int(len(content) / 4)
                            failed_files_details.append({
                                'file': file_path,
                                'lines': lines,
                                'tokens': tokens,
                                'error': str(e)
                            })
                    except:
                        failed_files_details.append({
                            'file': file_path,
                            'lines': 'unknown',
                            'tokens': 'unknown',
                            'error': str(e)
                        })
        
        except KeyboardInterrupt:
            print("\n⚠️  Interrupted by user - shutting down gracefully...")
            logger.warning("Interrupted by user")
            # Cancel pending futures
            for future in future_to_file:
                future.cancel()
        
        finally:
            # Cancel all pending futures
            print("  Cancelling pending tasks...")
            for future in future_to_file:
                if not future.done():
                    future.cancel()
            
            # Force shutdown without waiting
            executor.shutdown(wait=False)
            print("  Executor shutdown complete")
        
        # Final progress save
        print("  Saving final progress...")
        try:
            with open(progress_file, 'w') as f:
                json.dump({
                    'processed': list(processed_files),
                    'total': total_files,
                    'timestamp': datetime.now().isoformat()
                }, f)
            print("  Progress saved")
        except Exception as e:
            logger.error(f"Failed to save progress: {e}")
        
        duration = time.time() - start_time
        print(f"  Calculating results...")
        
        result = {
            'files_processed': len(results),
            'files_skipped': skipped,
            'files_failed': failed,
            'total_files': total_files,
            'jsdoc_results': results,
            'failed_files_details': failed_files_details,
            'metadata': {
                'agent': 'jsdoc_generator',
                'duration': round(duration, 2)
            }
        }
        
        print(f"  Returning results...")
        return result
    
    def _generate_jsdoc_for_file(self, full_path: str, rel_path: str) -> Optional[Dict]:
        """
        Generate JSDoc for a single file
        
        Token management:
        - Max file size: 2000 lines (~8000 tokens)
        - Prompt overhead: ~2000 tokens
        - Total input: ~10000 tokens (well under 64k limit)
        - Output: ~8000 tokens (under 8192 limit)
        """
        try:
            with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                content = ''.join(lines)
            
            # Skip if file is too small
            if len(content) < 100:
                logger.info(f"{rel_path}: Skipped (too small - {len(content)} chars)")
                return None
            
            # Count existing JSDoc comments
            existing_jsdoc = content.count('/**')
            if existing_jsdoc > 10:  # Already well documented
                logger.info(f"{rel_path}: Skipped (already documented - {existing_jsdoc} JSDoc blocks)")
                return None
            
            # Token estimation (rough: 1 token ≈ 4 characters)
            estimated_tokens = len(content) / 4
            
            # Check against 128K input limit
            MAX_INPUT_TOKENS = 128000
            if estimated_tokens > MAX_INPUT_TOKENS:
                print(f"  ⚠️  File too large: {rel_path}")
                print(f"     Estimated tokens: {int(estimated_tokens)} > {MAX_INPUT_TOKENS} limit")
                logger.error(f"{rel_path}: Exceeds 128K token limit (~{int(estimated_tokens)} tokens)")
                return None
            
            # Handle large files by splitting into chunks
            if len(lines) > 800 or estimated_tokens > 30000:
                print(f"  📦 Large file detected: {rel_path}")
                print(f"     Lines: {len(lines)} | Est. tokens: {int(estimated_tokens)}")
                print(f"     Will split into chunks for processing...")
                logger.info(f"{rel_path}: Large file ({len(lines)} lines, ~{int(estimated_tokens)} tokens), processing in chunks")
                return self._generate_jsdoc_for_large_file(full_path, rel_path, lines)
            
            print(f"  🤖 Calling AI for: {rel_path} ({len(lines)} lines, ~{int(estimated_tokens)} tokens)")
            
            prompt = f"""Add production-quality JSDoc following best practices. NEVER reduce existing docs.

FILE: {rel_path} ({len(lines)} lines)
```javascript
{content}
```

PRESERVE ALL EXISTING JSDOC:
- Keep @example if present (don't add new ones)
- Keep @remarks, @since, @deprecated
- Keep ALL existing @param, @returns, @throws
- NEVER shorten descriptions

ADD IF MISSING (essential tags):
- Description (first line - focus on WHY)
- @param {{type}} name - description (every parameter)
- @returns {{type}} description (return values)
- @throws {{ErrorType}} description (exceptions)
- @async (for async functions)
- @deprecated (for obsolete code)

EXAMPLE:
```javascript
/**
 * Calculates user permissions based on role
 * @param {{string}} userId - Unique user identifier
 * @param {{Object}} options - Configuration
 * @param {{string}} options.role - User role
 * @returns {{Promise<Permissions>}} Resolved permissions
 * @throws {{ValidationError}} When userId invalid
 * @async
 */
```

RULES:
1. Focus on WHY, not WHAT
2. Document business logic and edge cases
3. Always document exceptions
4. Keep existing @example (don't add new)
5. For TypeScript: document behavior, not types
6. NEVER invent meanings for acronyms (SSP, API, etc.)
7. Use acronyms exactly as they appear in code

Return COMPLETE file. Preserve > Add! Never invent!"""
            
            messages = [{"role": "user", "content": [{"text": prompt}]}]
            
            # Retry with exponential backoff for throttling
            max_retries = 5
            for attempt in range(max_retries):
                try:
                    response = self.bedrock_runtime.converse(
                        modelId=self.model_id,
                        messages=messages,
                        system=[{"text": self.system_prompt}],
                        inferenceConfig={"temperature": 0.2, "maxTokens": 8192}
                    )
                    
                    # Track token usage
                    self.token_tracker.add_from_response(response)
                    
                    # Display token usage
                    usage = response.get('usage', {})
                    input_tok = usage.get('inputTokens', 0)
                    output_tok = usage.get('outputTokens', 0)
                    print(f"  ✅ AI response: {rel_path} | {input_tok} in / {output_tok} out")
                    break
                    
                except ClientError as e:
                    error_code = e.response.get('Error', {}).get('Code', '')
                    error_msg = e.response.get('Error', {}).get('Message', str(e))
                    print(f"  ❌ API Error [{error_code}]: {error_msg}")
                    
                    if error_code == 'ThrottlingException' and attempt < max_retries - 1:
                        wait_time = (2 ** attempt) * 2  # 2s, 4s, 8s, 16s, 32s
                        logger.warning(f"Throttled on {rel_path}, retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})...")
                        time.sleep(wait_time)
                    else:
                        raise
            
            documented_code = ""
            for block in response['output']['message'].get('content', []):
                if 'text' in block:
                    documented_code += block['text']
            
            # Extract code from markdown if present
            if '```' in documented_code:
                match = re.search(r'```(?:javascript|typescript|js|ts)?\n(.*?)\n```', 
                                documented_code, re.DOTALL)
                if match:
                    documented_code = match.group(1)
            
            return {
                'file_path': rel_path,
                'original_content': content,
                'documented_content': documented_code,
                'jsdoc_added': documented_code.count('/**') - existing_jsdoc,
                'original_lines': len(lines)
            }
            
        except Exception as e:
            logger.error(f"Error processing {rel_path}: {e}")
            raise  # Re-raise to be caught by caller
    
    def _generate_jsdoc_for_large_file(self, full_path: str, rel_path: str, lines: List[str]) -> Optional[Dict]:
        """
        Process large files by splitting into chunks
        
        Strategy:
        1. Split file into logical chunks (by class/function boundaries)
        2. Process each chunk separately
        3. Reassemble with JSDoc added
        """
        try:
            chunk_size = 500  # lines per chunk
            chunks = []
            documented_chunks = []
            
            # Split into chunks at method/function boundaries
            # Keep JSDoc comments with their methods
            current_chunk = []
            in_jsdoc = False
            
            for i, line in enumerate(lines):
                # Track if we're in a JSDoc comment
                if '/**' in line:
                    in_jsdoc = True
                if '*/' in line and in_jsdoc:
                    in_jsdoc = False
                
                current_chunk.append(line)
                
                # Identify method/function boundaries
                # Don't split if we're in JSDoc or just finished JSDoc
                is_method_start = (
                    not in_jsdoc and
                    (line.strip().startswith('export class') or
                     line.strip().startswith('export function') or
                     line.strip().startswith('export const') or
                     line.strip().startswith('class ') or
                     line.strip().startswith('function ') or
                     line.strip().startswith('async ') or
                     line.strip().startswith('public ') or
                     line.strip().startswith('private ') or
                     line.strip().startswith('protected ') or
                     (i > 0 and lines[i-1].strip().endswith('*/') and 
                      (line.strip().startswith('export') or 
                       line.strip().startswith('function') or
                       line.strip().startswith('async') or
                       'function' in line or '(' in line)))
                )
                
                # Split at method boundaries if chunk is large enough
                # Ensure we keep JSDoc with its method
                if is_method_start and len(current_chunk) >= chunk_size and len(current_chunk) > 50:
                    # Look back to include any JSDoc that precedes this method
                    lookback = min(20, len(current_chunk))
                    for j in range(lookback):
                        idx = len(current_chunk) - lookback + j
                        if idx >= 0 and '/**' in current_chunk[idx]:
                            # Found JSDoc, split before it
                            chunks.append(''.join(current_chunk[:idx]))
                            current_chunk = current_chunk[idx:]
                            break
                    else:
                        # No JSDoc found, split here
                        chunks.append(''.join(current_chunk[:-1]))
                        current_chunk = [current_chunk[-1]]
            
            # Add remaining lines
            if current_chunk:
                chunks.append(''.join(current_chunk))
            
            print(f"     ✂️  Split into {len(chunks)} chunks")
            logger.info(f"{rel_path}: Split into {len(chunks)} chunks")
            
            # Process each chunk
            for idx, chunk in enumerate(chunks):
                print(f"     Processing chunk {idx+1}/{len(chunks)}...")
                prompt = f"""Add MINIMAL JSDoc to this code chunk ({idx+1}/{len(chunks)}).

FILE: {rel_path} (chunk {idx+1}/{len(chunks)})
```javascript
{chunk}
```

Add brief JSDoc only where needed.
Return the chunk with JSDoc added.
Preserve all code exactly."""
                
                messages = [{"role": "user", "content": [{"text": prompt}]}]
                
                # Retry with exponential backoff for throttling
                max_retries = 5
                for attempt in range(max_retries):
                    try:
                        response = self.bedrock_runtime.converse(
                            modelId=self.model_id,
                            messages=messages,
                            system=[{"text": self.system_prompt}],
                            inferenceConfig={"temperature": 0.2, "maxTokens": 8192}
                        )
                        
                        # Track token usage
                        self.token_tracker.add_from_response(response)
                        break
                        
                    except ClientError as e:
                        error_code = e.response.get('Error', {}).get('Code', '')
                        if error_code == 'ThrottlingException' and attempt < max_retries - 1:
                            wait_time = (2 ** attempt) * 2
                            logger.warning(f"Throttled on {rel_path} chunk {idx+1}, retrying in {wait_time}s...")
                            time.sleep(wait_time)
                        else:
                            raise
                
                documented_chunk = ""
                for block in response['output']['message'].get('content', []):
                    if 'text' in block:
                        documented_chunk += block['text']
                
                # Extract code from markdown if present
                if '```' in documented_chunk:
                    match = re.search(r'```(?:javascript|typescript|js|ts)?\n(.*?)\n```', 
                                    documented_chunk, re.DOTALL)
                    if match:
                        documented_chunk = match.group(1)
                
                documented_chunks.append(documented_chunk)
                print(f"     [OK] Chunk {idx+1}/{len(chunks)} complete")
            
            # Reassemble chunks
            print(f"     🔗 Reassembling {len(chunks)} chunks...")
            documented_code = '\n'.join(documented_chunks)
            print(f"     [OK] File reassembled successfully")
            
            return {
                'file_path': rel_path,
                'original_content': ''.join(lines),
                'documented_content': documented_code,
                'jsdoc_added': documented_code.count('/**') - ''.join(lines).count('/**'),
                'original_lines': len(lines),
                'chunks_processed': len(chunks)
            }
            
        except Exception as e:
            logger.error(f"Error processing large file {rel_path}: {e}")
            raise


class InfrastructureAnalyzer:
    """
    Specialized agent for analyzing infrastructure and deployment configurations (POLYGLOT)
    
    Supported Technologies:
    ✅ JavaScript/TypeScript (Node.js, Express, React, Angular, Vue, NestJS, Fastify)
    ✅ Java (Spring Boot, Quarkus, Plain Java with Maven/Gradle)
    ✅ Python (Django, Flask, FastAPI, Pyramid)
    ✅ Go (Gin, Fiber, Echo)
    ✅ PHP (Laravel, Symfony, Slim, CakePHP, Yii)
    ✅ Scala (Play Framework, Akka)
    ✅ C/C++ (CMake, Makefile)
    
    Focus areas:
    - Docker (docker-compose.yml, Dockerfile, .dockerignore)
    - Environment files (.env.example, application.properties, application.yml)
    - Package manifests:
      * Node.js: package.json
      * Java: pom.xml, build.gradle, build.gradle.kts
      * Python: requirements.txt, pyproject.toml
      * Go: go.mod
      * PHP: composer.json
      * Scala: build.sbt
      * C/C++: CMakeLists.txt, Makefile
    - CI/CD configs (Jenkinsfile, .github/workflows, .gitlab-ci.yml)
    - Kubernetes/Helm (helm/, k8s/, *.yaml in deploy/)
    - Database configs:
      * Node.js: knexfile.js, sequelize config, ormconfig.json
      * Java: persistence.xml, hibernate.cfg.xml, application.yml
      * Python: alembic.ini
      * General: migrations directories
    
    Extracts:
    - External services (Redis, PostgreSQL, MongoDB, RabbitMQ, etc.)
    - Environment variable schemas
    - Technology versions (all languages and frameworks)
    - Deployment infrastructure
    """
    
    def analyze(self, repo_path: str) -> Dict[str, Any]:
        """Perform deep infrastructure analysis"""
        logger.info("  InfrastructureAnalyzer: Scanning deployment configs...")
        
        analysis = {
            'external_services': [],
            'environment_schema': {},
            'technology_versions': {},
            'deployment_configs': [],
            'docker_info': {},
            'database_info': {},
            'proprietary_frameworks': []  # NEW: Detect custom/proprietary frameworks
        }
        
        # Analyze Docker configurations
        analysis['docker_info'] = self._analyze_docker(repo_path)
        
        # Analyze environment files
        analysis['environment_schema'] = self._analyze_env_files(repo_path)
        
        # Analyze package manifests for versions
        analysis['technology_versions'] = self._analyze_package_versions(repo_path)
        
        # Analyze database configs
        analysis['database_info'] = self._analyze_database_configs(repo_path)
        
        # NEW: Detect proprietary/custom frameworks
        analysis['proprietary_frameworks'] = self._detect_proprietary_frameworks(repo_path)
        
        # Detect external services (pass database_info for better detection)
        analysis['external_services'] = self._detect_external_services(
            analysis['docker_info'],
            analysis['environment_schema'],
            analysis['database_info']
        )
        
        # Analyze deployment configs (Kubernetes, Helm)
        analysis['deployment_configs'] = self._analyze_deployment_configs(repo_path)
        
        logger.info(f"  InfrastructureAnalyzer: Found {len(analysis['external_services'])} external services")
        return analysis
    
    def _analyze_docker(self, repo_path: str) -> Dict:
        """Analyze Docker configurations (RECURSIVE SEARCH)"""
        docker_info = {'docker_compose': None, 'dockerfiles': [], 'services': []}
        
        # Recursively search for docker-compose files (not just root)
        for root, dirs, files in os.walk(repo_path):
            # Skip common excludes
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', '.venv', 'target', 'build', 'dist']]
            
            # Don't go too deep
            depth = root[len(repo_path):].count(os.sep)
            if depth > 4:
                continue
            
            for file in files:
                # Find docker-compose files
                if file in ['docker-compose.yml', 'docker-compose.yaml'] and not docker_info['docker_compose']:
                    compose_path = os.path.join(root, file)
                    try:
                        with open(compose_path, 'r', encoding='utf-8') as f:
                            rel_path = os.path.relpath(compose_path, repo_path)
                            docker_info['docker_compose'] = {
                                'file': rel_path,
                                'content': f.read(10000)  # First 10KB
                            }
                        
                        # Extract service names from compose file
                        import yaml
                        try:
                            with open(compose_path, 'r', encoding='utf-8') as f:
                                compose_data = yaml.safe_load(f)
                                if 'services' in compose_data:
                                    docker_info['services'] = list(compose_data['services'].keys())
                        except:
                            pass
                    except Exception as e:
                        logger.debug(f"Could not read {file}: {e}")
                
                # Find all Dockerfiles
                elif file == 'Dockerfile' or file.startswith('Dockerfile.'):
                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                    try:
                        with open(os.path.join(root, file), 'r', encoding='utf-8') as f:
                            docker_info['dockerfiles'].append({
                                'file': rel_path,
                                'content': f.read(5000)  # First 5KB
                            })
                    except:
                        pass
        
        return docker_info
    
    def _analyze_env_files(self, repo_path: str) -> Dict:
        """Analyze environment variable files (POLYGLOT with RECURSIVE SEARCH)"""
        env_schema = {}
        
        # Recursively search for environment files
        for root, dirs, files in os.walk(repo_path):
            # Skip common excludes
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', '.venv', 'target', 'build', 'dist', 'vendor']]
            
            # Don't go too deep
            depth = root[len(repo_path):].count(os.sep)
            if depth > 4:
                continue
            
            for file in files:
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, repo_path)
                
                # .env files (Node.js, PHP, Python)
                if file in ['.env.example', '.env.template', '.env.sample', 'env.example', '.env.dist']:
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            for line in f.readlines():
                                line = line.strip()
                                if line and not line.startswith('#') and '=' in line:
                                    key = line.split('=')[0].strip()
                                    comment = ''
                                    if '#' in line:
                                        comment = line.split('#', 1)[1].strip()
                                    env_schema[key] = {
                                        'file': rel_path,
                                        'comment': comment
                                    }
                    except Exception as e:
                        logger.debug(f"Could not read {rel_path}: {e}")
                
                # Spring Boot application.properties
                elif file == 'application.properties' or file.startswith('application-') and file.endswith('.properties'):
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            for line in f.readlines():
                                line = line.strip()
                                if line and not line.startswith('#') and '=' in line:
                                    key = line.split('=')[0].strip()
                                    comment = ''
                                    if '#' in line:
                                        comment = line.split('#', 1)[1].strip()
                                    env_schema[key] = {
                                        'file': rel_path,
                                        'comment': comment
                                    }
                    except Exception as e:
                        logger.debug(f"Could not read {rel_path}: {e}")
                
                # Spring Boot application.yml/yaml
                elif file in ['application.yml', 'application.yaml'] or \
                     (file.startswith('application-') and (file.endswith('.yml') or file.endswith('.yaml'))):
                    try:
                        import yaml
                        with open(file_path, 'r', encoding='utf-8') as f:
                            data = yaml.safe_load(f)
                            # Flatten YAML structure to extract keys
                            self._extract_yaml_keys(data, env_schema, rel_path)
                    except Exception as e:
                        logger.debug(f"Could not read {rel_path}: {e}")
                
                # Config files in various directories
                elif file.endswith('.env'):
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            for line in f.readlines():
                                line = line.strip()
                                if line and not line.startswith('#') and '=' in line:
                                    key = line.split('=')[0].strip()
                                    env_schema[key] = {'file': rel_path, 'comment': ''}
                    except:
                        pass
        
        return env_schema
    
    def _extract_yaml_keys(self, data: Any, env_schema: Dict, file_name: str, prefix: str = ''):
        """Recursively extract keys from YAML configuration"""
        if isinstance(data, dict):
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    self._extract_yaml_keys(value, env_schema, file_name, full_key)
                else:
                    env_schema[full_key] = {
                        'file': file_name,
                        'comment': f'Value: {value}' if value and len(str(value)) < 50 else ''
                    }
    
    def _analyze_package_versions(self, repo_path: str) -> Dict:
        """Extract technology versions from package manifests (POLYGLOT: JS/TS, Java, Python, Go, PHP, Scala, C/C++)"""
        versions = {}
        
        # ========== JavaScript / TypeScript / Node.js ==========
        pkg_json_path = os.path.join(repo_path, 'package.json')
        if os.path.exists(pkg_json_path):
            try:
                with open(pkg_json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    # Get Node/npm engine requirements
                    if 'engines' in data:
                        versions.update(data['engines'])
                    
                    # Get major framework versions
                    deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                    
                    for pkg, version in deps.items():
                        if pkg in ['express', 'react', '@angular/core', 'vue', 'next', 'sequelize', 
                                   'nestjs', 'fastify', 'koa', 'hapi', 'typescript']:
                            versions[pkg] = version
            except Exception as e:
                logger.debug(f"Could not read package.json: {e}")
        
        # ========== Java: Maven (Spring Boot, Quarkus, Plain Java) ==========
        pom_xml_path = os.path.join(repo_path, 'pom.xml')
        if os.path.exists(pom_xml_path):
            try:
                with open(pom_xml_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Extract Java version
                    java_version_match = re.search(r'<java\.version>([^<]+)</java\.version>', content)
                    if java_version_match:
                        versions['Java'] = java_version_match.group(1)
                    
                    # Extract Maven compiler source/target
                    if 'Java' not in versions:
                        source_match = re.search(r'<maven\.compiler\.source>([^<]+)</maven\.compiler\.source>', content)
                        if source_match:
                            versions['Java'] = source_match.group(1)
                    
                    # Extract Spring Boot version
                    spring_boot_match = re.search(r'<parent>.*?<groupId>org\.springframework\.boot</groupId>.*?<version>([^<]+)</version>', content, re.DOTALL)
                    if spring_boot_match:
                        versions['Spring Boot'] = spring_boot_match.group(1)
                    
                    # Extract Quarkus version
                    quarkus_match = re.search(r'<quarkus\.version>([^<]+)</quarkus\.version>|<quarkus\.platform\.version>([^<]+)</quarkus\.platform\.version>', content)
                    if quarkus_match:
                        versions['Quarkus'] = quarkus_match.group(1) or quarkus_match.group(2)
                    
                    # Extract major frameworks from dependencies
                    for framework in ['spring-boot-starter-web', 'spring-boot-starter-data-jpa', 'hibernate-core',
                                    'quarkus-resteasy', 'quarkus-hibernate-orm']:
                        framework_match = re.search(rf'<artifactId>{framework}</artifactId>.*?<version>([^<]+)</version>', content, re.DOTALL)
                        if framework_match:
                            versions[framework] = framework_match.group(1)
            except Exception as e:
                logger.debug(f"Could not read pom.xml: {e}")
        
        # ========== Java: build.gradle / build.gradle.kts (RECURSIVE) ==========
        gradle_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'target', 'build', '__pycache__', 'venv', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 4:
                continue
            
            for gradle_file in ['build.gradle', 'build.gradle.kts']:
                if gradle_file in files:
                    gradle_files.append(os.path.join(root, gradle_file))
        
        # Process first Gradle file found
        for gradle_path in gradle_files:
            try:
                with open(gradle_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Extract Java version
                    java_match = re.search(r'sourceCompatibility\s*=\s*[\'"]?(\d+(?:\.\d+)?)[\'"]?', content)
                    if java_match:
                        versions['Java'] = java_match.group(1)
                    
                    # Extract Spring Boot version
                    spring_boot_match = re.search(r'org\.springframework\.boot[\'"].*?version\s+[\'"]([^\'"]+)[\'"]', content)
                    if spring_boot_match:
                        versions['Spring Boot'] = spring_boot_match.group(1)
                    
                    # Extract Quarkus version
                    quarkus_match = re.search(r'quarkusPlatformVersion\s*=\s*[\'"]([^\'"]+)[\'"]', content)
                    if quarkus_match:
                        versions['Quarkus'] = quarkus_match.group(1)
                break  # Only process first Gradle file
            except Exception as e:
                logger.debug(f"Could not read Gradle file: {e}")
        
        # ========== Scala: build.sbt (RECURSIVE) ==========
        build_sbt_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'target', 'build', '__pycache__', 'venv', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 3:
                continue
            
            if 'build.sbt' in files:
                build_sbt_files.append(os.path.join(root, 'build.sbt'))
        
        for build_sbt_path in build_sbt_files:
            try:
                with open(build_sbt_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Extract Scala version
                    scala_match = re.search(r'scalaVersion\s*:=\s*[\'"]([^\'"]+)[\'"]', content)
                    if scala_match:
                        versions['Scala'] = scala_match.group(1)
                    
                    # Extract Play Framework version
                    play_match = re.search(r'com\.typesafe\.play[\'"].*?[\'"]([^\'"]+)[\'"]', content)
                    if play_match:
                        versions['Play Framework'] = play_match.group(1)
                    
                    # Extract Akka version
                    akka_match = re.search(r'com\.typesafe\.akka[\'"].*?[\'"]([^\'"]+)[\'"]', content)
                    if akka_match:
                        versions['Akka'] = akka_match.group(1)
                break  # Only process first build.sbt
            except Exception as e:
                logger.debug(f"Could not read build.sbt: {e}")
        
        # ========== Python (RECURSIVE) ==========
        # requirements.txt
        req_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', '.venv', 'target', 'build', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 3:
                continue
            
            if 'requirements.txt' in files:
                req_files.append(os.path.join(root, 'requirements.txt'))
        
        for req_txt_path in req_files:
            try:
                with open(req_txt_path, 'r', encoding='utf-8') as f:
                    for line in f.readlines():
                        line = line.strip()
                        if line and not line.startswith('#'):
                            # Parse Flask==2.0.1 or django>=3.2
                            if '==' in line or '>=' in line or '<=' in line:
                                parts = re.split(r'[>=<]+', line)
                                if len(parts) >= 2:
                                    pkg, ver = parts[0].strip(), parts[1].strip()
                                    if pkg.lower() in ['flask', 'django', 'fastapi', 'sqlalchemy', 'pyramid']:
                                        versions[pkg] = ver
                break  # Only process first requirements.txt
            except Exception as e:
                logger.debug(f"Could not read requirements.txt: {e}")
        
        # Python: pyproject.toml (modern Python projects) - RECURSIVE
        pyproject_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', '.venv', 'target', 'build', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 3:
                continue
            
            if 'pyproject.toml' in files:
                pyproject_files.append(os.path.join(root, 'pyproject.toml'))
        
        for pyproject_path in pyproject_files:
            try:
                with open(pyproject_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Extract Python version requirement
                    python_match = re.search(r'python\s*=\s*[\'"]([^\'"]+)[\'"]', content)
                    if python_match:
                        versions['Python'] = python_match.group(1)
                break  # Only process first pyproject.toml
            except Exception as e:
                logger.debug(f"Could not read pyproject.toml: {e}")
        
        # ========== Go (RECURSIVE) ==========
        go_mod_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', 'target', 'build', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 3:
                continue
            
            if 'go.mod' in files:
                go_mod_files.append(os.path.join(root, 'go.mod'))
        
        for go_mod_path in go_mod_files:
            try:
                with open(go_mod_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Extract Go version
                    go_match = re.search(r'go\s+(\d+\.\d+(?:\.\d+)?)', content)
                    if go_match:
                        versions['Go'] = go_match.group(1)
                    
                    # Extract popular Go frameworks
                    if 'gin-gonic/gin' in content:
                        gin_match = re.search(r'github\.com/gin-gonic/gin\s+v([^\s]+)', content)
                        if gin_match:
                            versions['Gin'] = gin_match.group(1)
                    
                    if 'gofiber/fiber' in content:
                        fiber_match = re.search(r'github\.com/gofiber/fiber/v\d+\s+v([^\s]+)', content)
                        if fiber_match:
                            versions['Fiber'] = fiber_match.group(1)
                    
                    if 'labstack/echo' in content:
                        echo_match = re.search(r'github\.com/labstack/echo/v\d+\s+v([^\s]+)', content)
                        if echo_match:
                            versions['Echo'] = echo_match.group(1)
                break  # Only process first go.mod
            except Exception as e:
                logger.debug(f"Could not read go.mod: {e}")
        
        # ========== PHP (RECURSIVE) ==========
        composer_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', 'target', 'build', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 3:
                continue
            
            if 'composer.json' in files:
                composer_files.append(os.path.join(root, 'composer.json'))
        
        for composer_json_path in composer_files:
            try:
                with open(composer_json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    # Extract PHP version requirement
                    if 'require' in data and 'php' in data['require']:
                        versions['PHP'] = data['require']['php']
                    
                    # Extract popular PHP frameworks
                    require = data.get('require', {})
                    for pkg, ver in require.items():
                        if pkg in ['laravel/framework', 'symfony/symfony', 'symfony/framework-bundle',
                                  'slim/slim', 'cakephp/cakephp', 'yiisoft/yii2']:
                            versions[pkg] = ver
                break  # Only process first composer.json
            except Exception as e:
                logger.debug(f"Could not read composer.json: {e}")
        
        # ========== C/C++: CMake (RECURSIVE) ==========
        cmake_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'build', 'target', '__pycache__', 'venv', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 4:
                continue
            
            if 'CMakeLists.txt' in files:
                cmake_files.append(os.path.join(root, 'CMakeLists.txt'))
        
        # Process first CMakeLists.txt (usually root or main)
        for cmake_path in cmake_files:
            try:
                with open(cmake_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Extract CMake minimum version
                    cmake_match = re.search(r'cmake_minimum_required\s*\(\s*VERSION\s+([^\)]+)\)', content, re.IGNORECASE)
                    if cmake_match:
                        versions['CMake'] = cmake_match.group(1).strip()
                    
                    # Extract C++ standard
                    cpp_std_match = re.search(r'CMAKE_CXX_STANDARD\s+(\d+)', content)
                    if cpp_std_match:
                        versions['C++ Standard'] = f"C++{cpp_std_match.group(1)}"
                    
                    # Extract C standard
                    c_std_match = re.search(r'CMAKE_C_STANDARD\s+(\d+)', content)
                    if c_std_match:
                        versions['C Standard'] = f"C{c_std_match.group(1)}"
                break  # Only process first CMakeLists.txt
            except Exception as e:
                logger.debug(f"Could not read CMakeLists.txt: {e}")
        
        # C/C++: Makefile (RECURSIVE)
        makefile_files = []
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'build', 'target', '__pycache__', 'venv', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 4:
                continue
            
            if 'Makefile' in files or 'makefile' in files:
                makefile_files.append(os.path.join(root, 'Makefile' if 'Makefile' in files else 'makefile'))
        
        # Process first Makefile found
        for makefile_path in makefile_files:
            try:
                with open(makefile_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Try to detect C++ standard from compiler flags
                    std_match = re.search(r'-std=(c\+\+\d+|c\d+|gnu\+\+\d+)', content)
                    if std_match:
                        std = std_match.group(1)
                        if 'c++' in std or 'gnu++' in std:
                            versions['C++ Standard'] = std.upper().replace('GNU++', 'C++')
                        else:
                            versions['C Standard'] = std.upper()
                break  # Only process first Makefile
            except Exception as e:
                logger.debug(f"Could not read Makefile: {e}")
        
        return versions
    
    def _detect_external_services(self, docker_info: Dict, env_schema: Dict, database_info: Dict = None) -> List[str]:
        """Detect external services from Docker, environment configs, and database configs (POLYGLOT)"""
        services = set()
        
        # From docker-compose services
        if docker_info.get('services'):
            for service in docker_info['services']:
                service_lower = service.lower()
                if 'redis' in service_lower:
                    services.add('Redis')
                if 'postgres' in service_lower or 'postgresql' in service_lower:
                    services.add('PostgreSQL')
                if 'mysql' in service_lower or 'mariadb' in service_lower:
                    services.add('MariaDB/MySQL')
                if 'mongo' in service_lower:
                    services.add('MongoDB')
                if 'rabbitmq' in service_lower:
                    services.add('RabbitMQ')
                if 'elasticsearch' in service_lower:
                    services.add('Elasticsearch')
                if 'kafka' in service_lower:
                    services.add('Apache Kafka')
                if 'activemq' in service_lower:
                    services.add('ActiveMQ')
        
        # From docker-compose content
        if docker_info.get('docker_compose'):
            content = docker_info['docker_compose']['content'].lower()
            if 'image: redis' in content or 'image:redis' in content:
                services.add('Redis')
            if 'image: postgres' in content or 'image:postgres' in content:
                services.add('PostgreSQL')
            if 'image: mysql' in content or 'image: mariadb' in content:
                services.add('MariaDB/MySQL')
            if 'image: mongo' in content:
                services.add('MongoDB')
            if 'image: kafka' in content or 'image: confluentinc/cp-kafka' in content:
                services.add('Apache Kafka')
        
        # From environment variables
        for key in env_schema.keys():
            key_lower = key.lower()
            if 'redis' in key_lower:
                services.add('Redis')
            if 'postgres' in key_lower:
                services.add('PostgreSQL')
            if 'mysql' in key_lower or 'mariadb' in key_lower:
                services.add('MariaDB/MySQL')
            if 'mongo' in key_lower:
                services.add('MongoDB')
            if 'rabbitmq' in key_lower or 'rabbit' in key_lower:
                services.add('RabbitMQ')
            if 'kafka' in key_lower:
                services.add('Apache Kafka')
            if 'activemq' in key_lower:
                services.add('ActiveMQ')
            if 'elasticsearch' in key_lower or 'elastic' in key_lower:
                services.add('Elasticsearch')
        
        # From database config files (POLYGLOT)
        if database_info and database_info.get('config_files'):
            for config in database_info['config_files']:
                content_lower = config.get('content', '').lower()
                file_lower = config.get('file', '').lower()
                
                # Detect databases from JDBC URLs, connection strings, etc.
                if 'postgresql' in content_lower or 'jdbc:postgresql' in content_lower:
                    services.add('PostgreSQL')
                if 'mysql' in content_lower or 'jdbc:mysql' in content_lower:
                    services.add('MariaDB/MySQL')
                if 'oracle' in content_lower or 'jdbc:oracle' in content_lower:
                    services.add('Oracle Database')
                if 'sqlserver' in content_lower or 'jdbc:sqlserver' in content_lower:
                    services.add('Microsoft SQL Server')
                if 'mongodb' in content_lower or 'mongo://' in content_lower:
                    services.add('MongoDB')
                if 'redis' in content_lower:
                    services.add('Redis')
                if 'h2' in content_lower and 'jdbc:h2' in content_lower:
                    services.add('H2 Database (embedded)')
                if 'activemq' in content_lower:
                    services.add('ActiveMQ')
                if 'kafka' in content_lower:
                    services.add('Apache Kafka')
        
        return sorted(list(services))
    
    def _analyze_database_configs(self, repo_path: str) -> Dict:
        """Analyze database configuration files (POLYGLOT with recursive search)"""
        db_info = {'migrations': [], 'config_files': []}
        
        # Check for migration directories (various frameworks)
        migration_dirs = [
            # Node.js / JavaScript
            'migrations', 'db/migrations', 'database/migrations',
            'backend/migrations', 'backend/db/migrations',
            # Java / Spring Boot
            'src/main/resources/db/migration', 'src/main/resources/db/migrations',
            'db/migration', 'database/migration',
            # Python
            'alembic/versions', 'migrations/versions',
            # General
            'sql/migrations', 'scripts/migrations'
        ]
        
        for mig_dir in migration_dirs:
            mig_path = os.path.join(repo_path, mig_dir)
            if os.path.isdir(mig_path):
                files = os.listdir(mig_path)
                db_info['migrations'].append({
                    'dir': mig_dir,
                    'count': len([f for f in files if not f.startswith('.')])
                })
        
        # Check for database config files (exact paths first)
        db_config_files = [
            # Node.js / JavaScript
            'knexfile.js', 'database.json', 'config/database.js',
            'backend/config/sequelize-cli.json', 'ormconfig.json',
            # Java / Spring Boot
            'src/main/resources/application.properties',
            'src/main/resources/application.yml',
            'src/main/resources/application.yaml',
            'persistence.xml', 'src/main/resources/META-INF/persistence.xml',
            # Python
            'alembic.ini', 'config/database.yml',
            # General
            'hibernate.cfg.xml', 'src/main/resources/hibernate.cfg.xml'
        ]
        
        for config_file in db_config_files:
            config_path = os.path.join(repo_path, config_file)
            if os.path.exists(config_path):
                try:
                    with open(config_path, 'r', encoding='utf-8') as f:
                        db_info['config_files'].append({
                            'file': config_file,
                            'content': f.read(3000)
                        })
                except:
                    pass
        
        # Recursive search for application.properties/yml (Spring Boot profiles, etc.)
        # This catches application-dev.yml, application-prod.properties, etc.
        config_patterns = [
            'application.properties', 'application.yml', 'application.yaml',
            'application-*.properties', 'application-*.yml', 'application-*.yaml',
            'bootstrap.properties', 'bootstrap.yml',
            'persistence.xml', 'hibernate.cfg.xml',
            'ormconfig.json', 'database.yml', 'database.yaml'
        ]
        
        # Recursively search for config directories throughout the entire project
        # This handles multi-module Maven/Gradle projects where each module has src/main/resources
        for root, dirs, files in os.walk(repo_path):
            # Skip common build/dependency directories
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', '.venv', 'target', 'build', 'dist', 'vendor', '.mvn']]
            
            # Don't go too deep (max 6 levels for multi-module projects)
            depth = root[len(repo_path):].count(os.sep)
            if depth > 6:
                continue
            
            # Check if we're in a config directory (src/main/resources, config, etc.)
            rel_path = os.path.relpath(root, repo_path)
            is_config_dir = (
                'src' + os.sep + 'main' + os.sep + 'resources' in rel_path or
                'src' + os.sep + 'test' + os.sep + 'resources' in rel_path or
                root.endswith(os.sep + 'config') or
                root.endswith(os.sep + 'configs') or
                root.endswith(os.sep + 'configuration') or
                os.sep + 'config' + os.sep in rel_path or
                os.sep + 'META-INF' + os.sep in rel_path
            )
            
            if is_config_dir:
                for file in files:
                    # Check if file matches any pattern
                    for pattern in config_patterns:
                        if pattern.endswith('*'):
                            # Simple wildcard matching
                            if file.startswith(pattern[:-1]):
                                self._add_config_file(repo_path, root, file, db_info)
                                break
                        elif '*' in pattern:
                            # Pattern like application-*.yml
                            prefix, suffix = pattern.split('*', 1)
                            if file.startswith(prefix) and file.endswith(suffix):
                                self._add_config_file(repo_path, root, file, db_info)
                                break
                        elif file == pattern:
                            self._add_config_file(repo_path, root, file, db_info)
                            break
        
        return db_info
    
    def _add_config_file(self, repo_path: str, root: str, file: str, db_info: Dict):
        """Helper to add config file to db_info (avoid duplicates)"""
        file_path = os.path.join(root, file)
        rel_path = os.path.relpath(file_path, repo_path)
        
        # Check if already added
        if any(cf['file'] == rel_path for cf in db_info['config_files']):
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                db_info['config_files'].append({
                    'file': rel_path,
                    'content': f.read(3000)
                })
        except:
            pass
    
    def _detect_proprietary_frameworks(self, repo_path: str) -> List[Dict]:
        """
        Detect proprietary/custom frameworks and internal libraries
        
        Common patterns for proprietary frameworks:
        - Company-specific group IDs in Maven (com.amadeus.*, com.company.*)
        - Internal npm packages (@company/*, company-*)
        - Custom framework artifacts (ddk-*, framework-*, platform-*)
        - Non-standard dependency sources (internal registries, private repos)
        
        Returns list of detected frameworks with details
        """
        frameworks = []
        detected_groups = set()
        
        # ========== Java: Maven pom.xml ==========
        # Search recursively for all pom.xml files (multi-module projects)
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', 'target', 'build', '__pycache__', 'venv', 'vendor', '.mvn']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 4:
                continue
            
            if 'pom.xml' in files:
                pom_path = os.path.join(root, 'pom.xml')
                rel_path = os.path.relpath(pom_path, repo_path)
                
                try:
                    with open(pom_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                        # Pattern 1: Company-specific groupIds (not standard OSS)
                        # Exclude well-known open source groups
                        known_oss = ['org.springframework', 'org.apache', 'com.google', 'io.quarkus', 
                                   'org.hibernate', 'org.slf4j', 'junit', 'org.mockito', 'com.fasterxml']
                        
                        # Find all dependencies with groupId
                        dependencies = re.findall(r'<dependency>.*?<groupId>([^<]+)</groupId>.*?<artifactId>([^<]+)</artifactId>(?:.*?<version>([^<]+)</version>)?.*?</dependency>', 
                                                content, re.DOTALL)
                        
                        for group_id, artifact_id, version in dependencies:
                            group_id = group_id.strip()
                            artifact_id = artifact_id.strip()
                            
                            # Skip known OSS libraries
                            if any(group_id.startswith(oss) for oss in known_oss):
                                continue
                            
                            # Detect proprietary patterns
                            is_proprietary = False
                            framework_type = "Unknown"
                            
                            # Pattern: Company domain in groupId (com.amadeus.*, com.mycompany.*)
                            if '.' in group_id:
                                parts = group_id.split('.')
                                if len(parts) >= 2 and parts[0] == 'com':
                                    # Check if it looks like a company domain (not standard like com.fasterxml)
                                    if parts[1] not in ['google', 'fasterxml', 'github', 'sun', 'oracle']:
                                        is_proprietary = True
                                        framework_type = f"Internal {parts[1].capitalize()} Framework"
                            
                            # Pattern: Custom framework naming (ddk-*, framework-*, platform-*)
                            framework_prefixes = ['ddk-', 'framework-', 'platform-', 'core-', 'common-', 'shared-']
                            if any(artifact_id.startswith(prefix) for prefix in framework_prefixes):
                                is_proprietary = True
                                framework_type = "Custom Framework Component"
                            
                            # Add to detected frameworks
                            if is_proprietary and group_id not in detected_groups:
                                detected_groups.add(group_id)
                                
                                # Extract version if available
                                version_str = version if version and not version.startswith('${') else "N/A"
                                
                                frameworks.append({
                                    'type': 'Java/Maven',
                                    'group_id': group_id,
                                    'artifact_id': artifact_id,
                                    'version': version_str,
                                    'framework_type': framework_type,
                                    'found_in': rel_path,
                                    'language': 'Java'
                                })
                
                except Exception as e:
                    logger.debug(f"Could not analyze {rel_path} for proprietary frameworks: {e}")
        
        # ========== JavaScript/TypeScript: package.json ==========
        for root, dirs, files in os.walk(repo_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', 'target', 'build', 'vendor']]
            depth = root[len(repo_path):].count(os.sep)
            if depth > 3:
                continue
            
            if 'package.json' in files:
                pkg_path = os.path.join(root, 'package.json')
                rel_path = os.path.relpath(pkg_path, repo_path)
                
                try:
                    with open(pkg_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        
                        all_deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                        
                        for pkg_name, version in all_deps.items():
                            is_proprietary = False
                            framework_type = "Unknown"
                            
                            # Pattern: Scoped packages (@company/*)
                            if pkg_name.startswith('@'):
                                scope = pkg_name.split('/')[0]
                                # Exclude well-known scopes (comprehensive list)
                                known_scopes = [
                                    '@angular', '@angular-devkit', '@angular-eslint', '@ngtools', '@ngx-translate',
                                    '@react', '@vue', '@nestjs', '@types', '@babel', '@typescript-eslint',
                                    '@testing-library', '@emotion', '@storybook', '@commitlint', '@uirouter',
                                    '@ngrx', '@ionic', '@capacitor', '@sentry', '@fortawesome', '@material-ui',
                                    '@mui', '@chakra-ui', '@headlessui', '@radix-ui', '@tailwindcss'
                                ]
                                if scope not in known_scopes:
                                    is_proprietary = True
                                    framework_type = f"Internal {scope[1:].capitalize()} Package"
                            
                            # Pattern: Company-prefixed packages (company-*, mycompany-*)
                            company_prefixes = ['amadeus-', 'internal-', 'platform-', 'framework-']
                            if any(pkg_name.startswith(prefix) for prefix in company_prefixes):
                                is_proprietary = True
                                framework_type = "Custom Framework Package"
                            
                            if is_proprietary and pkg_name not in detected_groups:
                                detected_groups.add(pkg_name)
                                
                                frameworks.append({
                                    'type': 'JavaScript/TypeScript',
                                    'package_name': pkg_name,
                                    'version': version,
                                    'framework_type': framework_type,
                                    'found_in': rel_path,
                                    'language': 'JavaScript/TypeScript'
                                })
                
                except Exception as e:
                    logger.debug(f"Could not analyze {rel_path} for proprietary frameworks: {e}")
        
        # Log summary
        if frameworks:
            logger.info(f"  ✓ Detected {len(frameworks)} proprietary framework dependencies")
            # Group by framework type
            by_type = {}
            for fw in frameworks:
                ft = fw['framework_type']
                by_type[ft] = by_type.get(ft, 0) + 1
            for ft, count in by_type.items():
                logger.info(f"    - {ft}: {count} dependencies")
        
        return frameworks

    
    def _analyze_deployment_configs(self, repo_path: str) -> List[Dict]:
        """Analyze Kubernetes/Helm deployment configurations"""
        deployments = []
        
        # Check for helm directory
        helm_dir = os.path.join(repo_path, 'helm')
        if os.path.isdir(helm_dir):
            deployments.append({'type': 'Helm', 'path': 'helm/'})
        
        # Check for k8s directory
        k8s_dir = os.path.join(repo_path, 'k8s')
        if os.path.isdir(k8s_dir):
            deployments.append({'type': 'Kubernetes', 'path': 'k8s/'})
        
        # Check for Jenkinsfile
        if os.path.exists(os.path.join(repo_path, 'Jenkinsfile')):
            deployments.append({'type': 'Jenkins', 'path': 'Jenkinsfile'})
        
        # Check for GitHub Actions
        gh_workflows = os.path.join(repo_path, '.github/workflows')
        if os.path.isdir(gh_workflows):
            deployments.append({'type': 'GitHub Actions', 'path': '.github/workflows/'})
        
        return deployments


class CodeAnalyzer:
    """
    Specialized agent for analyzing application code and business logic
    
    Focus areas:
    - Controllers and route handlers
    - Service layer and business logic
    - API endpoints and interfaces
    - Data models and schemas
    - Application features and capabilities
    
    Extracts:
    - Use cases and features
    - API structure
    - Business logic patterns
    - Data models
    """
    
    def analyze(self, repo_path: str, files_by_type: Dict) -> Dict[str, Any]:
        """Perform deep code analysis"""
        logger.info("  CodeAnalyzer: Analyzing application code...")
        
        analysis = {
            'controllers': [],
            'services': [],
            'models': [],
            'routes': [],
            'features': []
        }
        
        # Smart controller discovery - try multiple common locations (POLYGLOT)
        controller_paths = [
            # JavaScript/TypeScript/Node.js
            'controllers', 'backend/controllers', 'src/controllers', 'api/controllers',
            'app/controllers', 'server/controllers', 'handlers', 'api/handlers',
            'endpoints', 'api/endpoints', 'resolvers', 'api/resolvers',
            # Java/Spring Boot
            'src/main/java/*/controller', 'src/main/java/*/controllers',
            'src/main/java/*/rest', 'src/main/java/*/resource',
            # Python
            'app/views', 'views', 'api/views',
            # PHP
            'app/Http/Controllers', 'Http/Controllers',
            # Go
            'internal/handlers', 'pkg/handlers', 'handlers',
            # Scala
            'app/controllers'
        ]
        for path in controller_paths:
            analysis['controllers'] = self._sample_directory(repo_path, path, max_files=10)
            if analysis['controllers']:
                logger.info(f"  CodeAnalyzer: Found controllers in {path}/")
                break
        
        # Smart services discovery (POLYGLOT)
        service_paths = [
            # JavaScript/TypeScript/Node.js
            'services', 'backend/services', 'src/services', 'api/services',
            'app/services', 'server/services', 'lib/services', 'core/services',
            # Java/Spring Boot
            'src/main/java/*/service', 'src/main/java/*/services',
            # Python
            'services', 'app/services',
            # PHP
            'app/Services', 'Services',
            # Go
            'internal/service', 'pkg/service', 'service',
            # Scala
            'app/services'
        ]
        for path in service_paths:
            analysis['services'] = self._sample_directory(repo_path, path, max_files=8)
            if analysis['services']:
                logger.info(f"  CodeAnalyzer: Found services in {path}/")
                break
        
        # Smart models discovery (POLYGLOT)
        model_paths = [
            # JavaScript/TypeScript/Node.js
            'models', 'backend/models', 'src/models', 'api/models',
            'app/models', 'server/models', 'entities', 'domain',
            # Java/Spring Boot
            'src/main/java/*/model', 'src/main/java/*/models',
            'src/main/java/*/entity', 'src/main/java/*/entities',
            'src/main/java/*/domain',
            # Python
            'models', 'app/models', 'domain',
            # PHP
            'app/Models', 'Models',
            # Go
            'internal/model', 'pkg/model', 'model',
            # Scala
            'app/models', 'domain'
        ]
        for path in model_paths:
            analysis['models'] = self._sample_directory(repo_path, path, max_files=8)
            if analysis['models']:
                logger.info(f"  CodeAnalyzer: Found models in {path}/")
                break
        
        # Smart routes discovery
        route_paths = [
            'routes', 'backend/routes', 'src/routes', 'api/routes',
            'app/routes', 'server/routes', 'router', 'api/router'
        ]
        for path in route_paths:
            analysis['routes'] = self._sample_directory(repo_path, path, max_files=8)
            if analysis['routes']:
                logger.info(f"  CodeAnalyzer: Found routes in {path}/")
                break
        
        # If still no controllers/routes found, search for files with common naming patterns (POLYGLOT)
        if not analysis['controllers'] and not analysis['routes']:
            logger.info("  CodeAnalyzer: No standard directories found, searching for files by name pattern...")
            analysis['controllers'] = self._find_files_by_pattern(repo_path, [
                # JavaScript/TypeScript
                '*Controller.js', '*Controller.ts', '*controller.js', '*controller.ts',
                '*Handler.js', '*Handler.ts', '*handler.js', '*handler.ts',
                # Java
                '*Controller.java', '*Resource.java', '*Endpoint.java',
                # Python
                '*controller.py', '*views.py', '*handlers.py',
                # Go
                '*controller.go', '*handler.go',
                # PHP
                '*Controller.php',
                # Scala
                '*Controller.scala', '*Routes.scala',
                # C#
                '*Controller.cs'
            ], max_files=10)
            analysis['routes'] = self._find_files_by_pattern(repo_path, [
                # JavaScript/TypeScript
                '*Routes.js', '*Routes.ts', '*routes.js', '*routes.ts',
                '*Router.js', '*Router.ts', '*router.js', '*router.ts',
                # Java
                '*Routes.java', '*Routing.java',
                # Python
                '*routes.py', '*urls.py',
                # Go
                '*routes.go', '*router.go',
                # PHP
                '*routes.php', 'web.php', 'api.php',
                # Scala
                '*routes', 'routes'
            ], max_files=8)
        
        logger.info(f"  CodeAnalyzer: Sampled {len(analysis['controllers'])} controllers, {len(analysis['services'])} services")
        return analysis
    
    def _sample_directory(self, repo_path: str, dir_name: str, max_files: int = 10) -> List[Dict]:
        """Sample files from a directory (POLYGLOT)"""
        samples = []
        dir_path = os.path.join(repo_path, dir_name)
        
        if not os.path.isdir(dir_path):
            return samples
        
        # Get all code files (polyglot support)
        code_files = []
        code_extensions = (
            # JavaScript/TypeScript
            '.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx',
            # Python
            '.py', '.pyw',
            # Java
            '.java',
            # Scala
            '.scala', '.sc',
            # Go
            '.go',
            # C#
            '.cs',
            # PHP
            '.php', '.phtml',
            # C/C++
            '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hh', '.hxx'
        )
        
        for root, dirs, files in os.walk(dir_path):
            # Skip excludes
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', 'target', 'build', 'dist']]
            
            for file in files:
                if file.endswith(code_extensions):
                    code_files.append(os.path.join(root, file))
        
        # Sample up to max_files
        for file_path in code_files[:max_files]:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    rel_path = os.path.relpath(file_path, repo_path)
                    samples.append({
                        'file': rel_path,
                        'content': f.read(5000)  # First 5KB
                    })
            except:
                pass
        
        return samples
    
    def _find_files_by_pattern(self, repo_path: str, patterns: List[str], max_files: int = 10) -> List[Dict]:
        """Find files matching name patterns anywhere in repo"""
        import glob
        samples = []
        
        for pattern in patterns:
            # Search recursively from repo root
            search_pattern = os.path.join(repo_path, '**', pattern)
            found_files = glob.glob(search_pattern, recursive=True)
            
            # Filter out node_modules, dist, build, etc.
            found_files = [f for f in found_files if not any(
                exclude in f for exclude in ['node_modules', 'dist', 'build', '__pycache__', 'venv', '.git']
            )]
            
            for file_path in found_files[:max_files - len(samples)]:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        rel_path = os.path.relpath(file_path, repo_path)
                        samples.append({
                            'file': rel_path,
                            'content': f.read(5000)  # First 5KB
                        })
                except:
                    pass
                
                if len(samples) >= max_files:
                    break
            
            if len(samples) >= max_files:
                break
        
        return samples


class TechnicalUseCaseAnalyzer:
    """
    Specialized agent for extracting technical use cases from code artifacts.
    
    Focuses on technical evidence:
    - Controllers/Routes (HTTP endpoints, methods, paths)
    - API specifications (OpenAPI/Swagger)
    - GraphQL schemas (queries, mutations)
    - Test files (test descriptions reveal functionality)
    - API documentation files
    """
    
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
    
    def analyze(self) -> Dict[str, Any]:
        """Extract technical use cases from code artifacts"""
        logger.info("🔍 TechnicalUseCaseAnalyzer: Starting analysis...")
        
        return {
            "endpoints": self._analyze_endpoints(),
            "graphql_operations": self._analyze_graphql(),
            "test_scenarios": self._analyze_tests(),
            "api_specs": self._analyze_api_specs()
        }
    
    def _analyze_endpoints(self) -> List[Dict]:
        """Parse controllers/routes for endpoints"""
        logger.info("  Analyzing controllers and routes...")
        endpoints = []
        
        # Use smart discovery for controllers (API endpoints)
        controller_paths = ['controllers', 'backend/controllers', 'src/controllers', 'api/controllers', 
                           'app/controllers', 'handlers', 'api/handlers', 'endpoints']
        controllers = []
        for path in controller_paths:
            controllers = self._sample_directory(path, max_files=30, max_lines=200)
            if controllers:
                logger.info(f"  Found controllers in {path}/")
                break
        
        if not controllers:  # Fallback to pattern search (POLYGLOT)
            logger.info("  Searching for controllers by file name pattern...")
            controllers = self._find_files_by_pattern([
                # JavaScript/TypeScript
                '*Controller.js', '*Controller.ts', '*controller.js', '*controller.ts',
                '*Handler.js', '*Handler.ts', '*handler.js', '*handler.ts',
                # Java
                '*Controller.java', '*Resource.java', '*Endpoint.java',
                # Python
                '*controller.py', '*views.py', '*handlers.py', '*api.py',
                # Go
                '*controller.go', '*handler.go',
                # PHP
                '*Controller.php',
                # Scala
                '*Controller.scala',
                # C#
                '*Controller.cs'
            ], max_files=30)
        
        # Use smart discovery for routes
        route_paths = ['routes', 'backend/routes', 'src/routes', 'api/routes', 'app/routes', 'router', 'api']
        routes = []
        for path in route_paths:
            routes = self._sample_directory(path, max_files=20, max_lines=150)
            if routes:
                logger.info(f"  Found routes in {path}/")
                break
        
        if not routes:  # Fallback to pattern search (POLYGLOT)
            logger.info("  Searching for routes by file name pattern...")
            routes = self._find_files_by_pattern([
                # JavaScript/TypeScript
                '*Routes.js', '*Routes.ts', '*routes.js', '*routes.ts',
                '*Router.js', '*Router.ts', '*router.js', '*router.ts',
                # Java
                '*Routes.java', '*Routing.java', '*RouterConfig.java',
                # Python
                '*routes.py', '*urls.py',
                # Go
                '*routes.go', '*router.go', '*mux.go',
                # PHP
                '*routes.php', 'web.php', 'api.php',
                # Scala
                '*Routes.scala', 'routes'
            ], max_files=20)
        
        # Combine and extract endpoint info
        for file_data in controllers + routes:
            endpoints.append({
                'file': file_data['file'],
                'content': file_data['content'],
                'type': 'controller' if 'controller' in file_data['file'].lower() else 'route'
            })
        
        logger.info(f"  ✓ Found {len(endpoints)} endpoint files")
        return endpoints
    
    def _analyze_graphql(self) -> List[Dict]:
        """Parse GraphQL schemas (POLYGLOT)"""
        logger.info("  Analyzing GraphQL schemas...")
        graphql_files = self._find_files_by_pattern(
            [
                # Pure GraphQL
                '*.graphql', '*.gql',
                # JavaScript/TypeScript
                'schema.*.js', 'schema.*.ts',
                # Java (GraphQL-Java)
                '*.graphqls', 'schema.graphqls',
                # Python (Graphene, Strawberry, Ariadne)
                'schema.py', '*_schema.py',
                # PHP (Lighthouse, Webonyx)
                'schema.graphql',
                # Scala (Sangria)
                'Schema.scala', '*Schema.scala'
            ], max_files=5)
        
        if graphql_files:
            logger.info(f"  ✓ Found {len(graphql_files)} GraphQL schema files")
        else:
            logger.info("  No GraphQL schemas found")
        
        return graphql_files
    
    def _analyze_tests(self) -> List[Dict]:
        """Parse test files - test descriptions reveal functionality"""
        logger.info("  Analyzing test files...")
        test_files = []
        
        test_paths = ['tests', 'test', '__tests__', 'spec']
        for path in test_paths:
            test_files = self._sample_directory(path, max_files=15, max_lines=100)
            if test_files:
                logger.info(f"  ✓ Found {len(test_files)} test files in {path}/")
                break
        
        if not test_files:
            logger.info("  No test files found")
        
        return test_files
    
    def _analyze_api_specs(self) -> List[Dict]:
        """Parse OpenAPI/Swagger specs"""
        logger.info("  Analyzing API specification files...")
        api_files = []
        
        for api_file in ['api.md', 'API.md', 'swagger.json', 'openapi.json', 'api.yml', 'openapi.yaml']:
            content = self._read_file_content(api_file, max_lines=200)
            if content:
                api_files.append({'file': api_file, 'content': content})
                logger.info(f"  ✓ Found API documentation: {api_file}")
        
        if not api_files:
            logger.info("  No API specification files found")
        
        return api_files
    
    def _sample_directory(self, rel_path: str, max_files: int = 10, max_lines: int = 100) -> List[Dict]:
        """Sample files from a directory (POLYGLOT)"""
        full_path = os.path.join(self.repo_path, rel_path)
        if not os.path.exists(full_path):
            return []
        
        # Polyglot file extensions
        code_extensions = (
            '.js', '.jsx', '.mjs', '.cjs', '.ts', '.tsx',  # JavaScript/TypeScript
            '.py', '.pyw',  # Python
            '.java',  # Java
            '.scala', '.sc',  # Scala
            '.go',  # Go
            '.cs',  # C#
            '.php', '.phtml',  # PHP
            '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hh', '.hxx',  # C/C++
            '.graphql', '.gql',  # GraphQL
            '.json', '.yaml', '.yml', '.md'  # Config/Docs
        )
        
        samples = []
        try:
            for root, dirs, files in os.walk(full_path):
                # Skip common ignore directories
                dirs[:] = [d for d in dirs if d not in ['node_modules', 'dist', 'build', '__pycache__', 'venv', '.git', 'target']]
                
                for file in files:
                    if len(samples) >= max_files:
                        break
                    
                    # Only include code files
                    if not any(file.endswith(ext) for ext in code_extensions):
                        continue
                    
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            content = ''.join(lines[:max_lines])
                            rel_file_path = os.path.relpath(file_path, self.repo_path)
                            samples.append({
                                'file': rel_file_path,
                                'content': content
                            })
                    except:
                        pass
                
                if len(samples) >= max_files:
                    break
        except:
            pass
        
        return samples
    
    def _find_files_by_pattern(self, patterns: List[str], max_files: int = 10) -> List[Dict]:
        """Find files matching name patterns anywhere in repo"""
        import glob
        samples = []
        
        for pattern in patterns:
            # Search recursively from repo root
            search_pattern = os.path.join(self.repo_path, '**', pattern)
            found_files = glob.glob(search_pattern, recursive=True)
            
            # Filter out node_modules, dist, build, etc.
            found_files = [f for f in found_files if not any(
                exclude in f for exclude in ['node_modules', 'dist', 'build', '__pycache__', 'venv', '.git']
            )]
            
            for file_path in found_files[:max_files - len(samples)]:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        rel_path = os.path.relpath(file_path, self.repo_path)
                        samples.append({
                            'file': rel_path,
                            'content': f.read(5000)  # First 5KB
                        })
                except:
                    pass
                
                if len(samples) >= max_files:
                    break
            
            if len(samples) >= max_files:
                break
        
        return samples
    
    def _read_file_content(self, rel_path: str, max_lines: int = 100) -> str:
        """Read content from a single file"""
        file_path = os.path.join(self.repo_path, rel_path)
        if not os.path.exists(file_path):
            return ""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return ''.join(lines[:max_lines])
        except:
            return ""


class BusinessUseCaseAnalyzer:
    """
    Specialized agent for extracting business use cases from documentation and domain models.
    
    Focuses on business evidence:
    - README.md (feature lists, user guides)
    - Documentation files (*.md in docs/)
    - Domain models/entities (business objects)
    - Service layer methods (business operations)
    - Configuration files (feature flags, business rules)
    """
    
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
    
    def analyze(self) -> Dict[str, Any]:
        """Extract business use cases from documentation and models"""
        logger.info("🔍 BusinessUseCaseAnalyzer: Starting analysis...")
        
        return {
            "readme_use_cases": self._analyze_readme(),
            "documentation": self._analyze_docs(),
            "domain_models": self._analyze_models(),
            "business_services": self._analyze_services()
        }
    
    def _analyze_readme(self) -> Dict:
        """Parse README for features, user guides"""
        logger.info("  Analyzing README...")
        readme_content = ""
        
        readme_files = ['README.md', 'README.txt', 'readme.md', 'Readme.md']
        for readme in readme_files:
            content = self._read_file_content(readme, max_lines=300)
            if content:
                readme_content = content
                logger.info(f"  ✓ Found README with {len(content)} chars")
                break
        
        if not readme_content:
            logger.info("  No README found")
        
        return {
            'content': readme_content,
            'found': bool(readme_content)
        }
    
    def _analyze_docs(self) -> List[Dict]:
        """Parse documentation files"""
        logger.info("  Analyzing documentation files...")
        docs_files = []
        
        docs_paths = ['docs', 'documentation', 'doc', 'DOCS']
        for docs_path in docs_paths:
            docs_samples = self._sample_directory(docs_path, max_files=10, max_lines=150)
            if docs_samples:
                docs_files.extend(docs_samples)
                logger.info(f"  ✓ Found {len(docs_samples)} documentation files in {docs_path}/")
                break
        
        if not docs_files:
            logger.info("  No documentation files found")
        
        return docs_files
    
    def _analyze_models(self) -> List[Dict]:
        """Parse domain models/entities - infer business domains (POLYGLOT)"""
        logger.info("  Analyzing domain models...")
        models = []
        
        model_paths = [
            # JavaScript/TypeScript/Node.js
            'models', 'backend/models', 'src/models', 'app/models', 'domain', 'entities',
            # Java/Spring Boot
            'src/main/java/*/model', 'src/main/java/*/models',
            'src/main/java/*/entity', 'src/main/java/*/entities',
            'src/main/java/*/domain',
            # Python
            'app/models', 'models',
            # PHP
            'app/Models', 'Models',
            # Go
            'internal/model', 'pkg/model', 'model',
            # Scala
            'app/models', 'domain'
        ]
        for path in model_paths:
            models = self._sample_directory(path, max_files=15, max_lines=100)
            if models:
                logger.info(f"  ✓ Found {len(models)} model files in {path}/")
                break
        
        if not models:
            logger.info("  No model files found")
        
        return models
    
    def _analyze_services(self) -> List[Dict]:
        """Parse service layer - extract business operations (POLYGLOT)"""
        logger.info("  Analyzing service layer...")
        services = []
        
        service_paths = [
            # JavaScript/TypeScript/Node.js
            'services', 'backend/services', 'src/services', 'app/services', 'lib/services',
            # Java/Spring Boot
            'src/main/java/*/service', 'src/main/java/*/services',
            # Python
            'app/services', 'services',
            # PHP
            'app/Services', 'Services',
            # Go
            'internal/service', 'pkg/service', 'service',
            # Scala
            'app/services', 'services'
        ]
        for path in service_paths:
            services = self._sample_directory(path, max_files=15, max_lines=150)
            if services:
                logger.info(f"  ✓ Found {len(services)} service files in {path}/")
                break
        
        if not services:
            logger.info("  No service files found")
        
        return services
    
    def _sample_directory(self, rel_path: str, max_files: int = 10, max_lines: int = 100) -> List[Dict]:
        """Sample files from a directory (POLYGLOT)"""
        full_path = os.path.join(self.repo_path, rel_path)
        if not os.path.exists(full_path):
            return []
        
        samples = []
        try:
            for root, dirs, files in os.walk(full_path):
                # Skip common ignore directories
                dirs[:] = [d for d in dirs if d not in ['node_modules', 'dist', 'build', 'target', '__pycache__', 'venv', '.git', 'vendor']]
                
                for file in files:
                    if len(samples) >= max_files:
                        break
                    
                    # Include all language files
                    if not any(file.endswith(ext) for ext in [
                        '.js', '.ts', '.jsx', '.tsx',  # JavaScript/TypeScript
                        '.py', '.pyw',  # Python
                        '.java',  # Java
                        '.scala', '.sc',  # Scala
                        '.go',  # Go
                        '.php', '.phtml',  # PHP
                        '.c', '.cpp', '.cc', '.cxx', '.h', '.hpp', '.hh', '.hxx',  # C/C++
                        '.cs',  # C#
                        '.md', '.txt'  # Documentation
                    ]):
                        continue
                    
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            content = ''.join(lines[:max_lines])
                            rel_file_path = os.path.relpath(file_path, self.repo_path)
                            samples.append({
                                'file': rel_file_path,
                                'content': content
                            })
                    except:
                        pass
                
                if len(samples) >= max_files:
                    break
        except:
            pass
        
        return samples
    
    def _read_file_content(self, rel_path: str, max_lines: int = 100) -> str:
        """Read content from a single file"""
        file_path = os.path.join(self.repo_path, rel_path)
        if not os.path.exists(file_path):
            return ""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return ''.join(lines[:max_lines])
        except:
            return ""


class ExternalDocsWriter:
    """
    Phase 3: Generates external documentation files with deep analysis
    
    Each document gets specialized analysis:
    - index.md: Deep analysis of structure, features, setup
    - architecture.md: Deep analysis of architecture, patterns, components
    - control-flow.md: Deep analysis of workflows, processes, flows  
    - use-cases.md: Deep analysis of functionality, APIs, use cases
    - mkdocs.yml: Configuration
    
    All based on thorough code evidence with source attribution.
    NOW WITH TEMPLATE SUPPORT for enterprise-quality documentation.
    """
    
    def __init__(self, model_id: str, profile_name: str, region: str, token_tracker: TokenTracker = None):
        self.model_id = model_id
        self.token_tracker = token_tracker or TokenTracker(model_id)
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime', config=BEDROCK_CONFIG)
            
            # Initialize template engine (new system with examples)
            from .template_engine import TemplateEngine
            self.template_engine = TemplateEngine()
            
            # Load all templates with examples
            self.templates = {}
            for doc_name in ['index.md', 'architecture.md', 'control-flow.md', 'use-cases.md']:
                template_content = self.template_engine.load_template(doc_name)
                if template_content:
                    self.templates[doc_name] = template_content
                    # Count example blocks
                    example_count = template_content.count('EXAMPLE')
                    logger.info(f"Loaded template for {doc_name} with {example_count} example blocks")
            
            logger.info(f"ExternalDocsWriter initialized with {len(self.templates)} templates (template_engine)")
        except Exception as e:
            raise ToolExecutionError('bedrock_init', str(e))
    
    def generate_all_docs(self, repo_analysis: Dict, use_case_discovery_results: Optional[Dict] = None, 
                          output_dir: Optional[str] = None, replace_all: bool = False) -> Dict[str, Any]:
        """
        Generate all external docs with deep, specialized analysis
        
        Strategy:
        1. Deep analysis for each document (sequential - thorough)
        2. Generate all 4 docs in parallel (fast)
        3. Generate mkdocs.yml (quick)
        
        Args:
            repo_analysis: Repository analysis from RepositoryAnalyzer
            use_case_discovery_results: Optional use case discovery results (guided/auto/hybrid mode)
            output_dir: Optional output directory for immediate file writing
            replace_all: If True, replace existing files. If False, skip existing files.
        """
        logger.info("Generating external documentation (thorough mode)")
        start_time = time.time()
        
        repo_path = repo_analysis['repo_path']
        
        # Track which files are being generated
        files_to_generate = {}
        files_skipped = []
        
        # If output_dir provided, prepare directories and check existing files
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            
            # Check which files exist if not replacing all
            # Note: output_dir is the directory where markdown files should be written
            # mkdocs.yml goes in parent directory
            if not replace_all:
                for doc_name in ['index.md', 'architecture.md', 'control-flow.md', 'use-cases.md']:
                    file_path = os.path.join(output_dir, doc_name)
                    if os.path.exists(file_path):
                        files_skipped.append(doc_name)
                        logger.info(f"⏭️ Skipping {doc_name} (already exists)")
                        print(f"⏭️ Skipping {doc_name} (already exists)")
                
                # mkdocs.yml goes in parent directory
                mkdocs_path = os.path.join(os.path.dirname(output_dir), 'mkdocs.yml')
                if os.path.exists(mkdocs_path):
                    files_skipped.append('mkdocs.yml')
                    logger.info(f"⏭️ Skipping mkdocs.yml (already exists)")
                    print(f"⏭️ Skipping mkdocs.yml (already exists)")
        
        print("\n" + "=" * 80)
        print("EXTERNAL DOCUMENTATION GENERATION - THOROUGH MODE")
        print("=" * 80)
        print("Phase 1: Deep Analysis (sequential - ensures quality)")
        print("Phase 2: Document Generation (parallel - for speed)")
        print("=" * 80)
        print()
        
        # PHASE 1: Deep Analysis for Each Document (Sequential)
        print("Phase 1: Performing deep analysis for each document...")
        print()
        
        analyses = {}
        
        if 'index.md' not in files_skipped:
            print("[1/4] Analyzing for index.md (config files, entry points)...")
            analyses['index'] = self._deep_analyze_for_index(repo_path, repo_analysis)
            logger.info("[OK] Analysis complete for index.md")
        
        if 'architecture.md' not in files_skipped:
            print("[2/4] Analyzing for architecture.md (code structure, patterns)...")
            analyses['architecture'] = self._deep_analyze_for_architecture(repo_path, repo_analysis)
            logger.info("[OK] Analysis complete for architecture.md")
        
        if 'control-flow.md' not in files_skipped:
            print("[3/4] Analyzing for control-flow.md (workflows, processes)...")
            analyses['control_flow'] = self._deep_analyze_for_control_flow(repo_path, repo_analysis)
            logger.info("[OK] Analysis complete for control-flow.md")
        
        if 'use-cases.md' not in files_skipped:
            print("[4/4] Analyzing for use-cases.md (functionality, APIs)...")
            # Pass use case discovery results to use case analysis
            analyses['use_cases'] = self._deep_analyze_for_use_cases(repo_path, repo_analysis, use_case_discovery_results)
            logger.info("[OK] Analysis complete for use-cases.md")
        
        print()
        print("=" * 80)
        print("Phase 2: Generating documents in parallel...")
        print("=" * 80)
        print()
        
        # PHASE 2: Generate Documents in Parallel (only files not skipped)
        docs = {}
        
        if analyses:  # Only run parallel generation if there are docs to generate
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = {}
                
                if 'index' in analyses:
                    futures[executor.submit(self._generate_index_from_analysis, analyses['index'])] = 'index.md'
                if 'architecture' in analyses:
                    futures[executor.submit(self._generate_architecture_from_analysis, analyses['architecture'])] = 'architecture.md'
                if 'control_flow' in analyses:
                    futures[executor.submit(self._generate_control_flow_from_analysis, analyses['control_flow'])] = 'control-flow.md'
                if 'use_cases' in analyses:
                    futures[executor.submit(self._generate_use_cases_from_analysis, analyses['use_cases'])] = 'use-cases.md'
                
                for future in as_completed(futures):
                    doc_name = futures[future]
                    try:
                        content = future.result()
                        docs[doc_name] = content
                        
                        # Write file immediately if output_dir provided
                        if output_dir:
                            # All markdown files go in output_dir
                            # mkdocs.yml would go in parent, but not generated here
                            output_file = os.path.join(output_dir, doc_name)
                            
                            with open(output_file, 'w', encoding='utf-8') as f:
                                f.write(content)
                            print(f"✅ Written: {doc_name}")
                            logger.info(f"✅ Written: {doc_name}")
                        else:
                            print(f"[OK] Generated {doc_name}")
                            logger.info(f"[OK] Generated {doc_name}")
                    except Exception as e:
                        logger.error(f"Failed to generate {doc_name}: {e}")
                        docs[doc_name] = f"# Error\n\nFailed to generate: {e}"
                        print(f"[X] Failed {doc_name}: {e}")
        
        # Generate mkdocs.yml (quick) - only if not skipped
        if 'mkdocs.yml' not in files_skipped:
            print("\nGenerating mkdocs.yml...")
            mkdocs_content = self._generate_mkdocs_config(repo_analysis)
            docs['mkdocs.yml'] = mkdocs_content
            
            # Write immediately if output_dir provided
            # mkdocs.yml goes in parent directory of output_dir (content/)
            if output_dir:
                parent_dir = os.path.dirname(output_dir)
                output_file = os.path.join(parent_dir, 'mkdocs.yml')
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(mkdocs_content)
                print("✅ Written: mkdocs.yml")
                logger.info("✅ Written: mkdocs.yml")
            else:
                logger.info("[OK] Generated mkdocs.yml")
        
        duration = time.time() - start_time
        
        # Print summary
        if files_skipped:
            print(f"\n📊 Summary: {len(docs)} generated, {len(files_skipped)} skipped")
        
        return {
            'docs': docs,
            'metadata': {
                'agent': 'external_docs_writer',
                'duration': round(duration, 2),
                'docs_generated': len(docs),
                'docs_skipped': len(files_skipped),
                'skipped_files': files_skipped
            }
        }
    
    def _read_file_content(self, repo_path: str, file_path: str, max_lines: int = 100) -> str:
        """Read file content safely"""
        full_path = os.path.join(repo_path, file_path)
        if os.path.exists(full_path):
            try:
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()[:max_lines]
                    return ''.join(lines)
            except:
                return ""
        return ""
    
    def _sample_directory(self, repo_path: str, directory: str, max_files: int = 10, max_lines: int = 100) -> List[Dict]:
        """Sample files from a directory"""
        samples = []
        dir_path = os.path.join(repo_path, directory)
        
        if not os.path.exists(dir_path):
            return samples
        
        extensions = {'.js', '.ts', '.py', '.java', '.go', '.cs', '.jsx', '.tsx'}
        
        for root, dirs, files in os.walk(dir_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', 'venv', 'dist', 'build']]
            
            for file in files:
                if len(samples) >= max_files:
                    break
                
                ext = os.path.splitext(file)[1]
                if ext in extensions:
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, repo_path)
                    content = self._read_file_content(repo_path, rel_path, max_lines)
                    
                    if content:
                        samples.append({
                            'file': rel_path,
                            'content': content,
                            'lines': len(content.split('\n'))
                        })
            
            if len(samples) >= max_files:
                break
        
        return samples
    
    # DEEP ANALYSIS METHODS
    
    def _deep_analyze_for_index(self, repo_path: str, repo_analysis: Dict) -> Dict:
        """
        Deep analysis for index.md using DUAL-AGENT approach
        
        Strategy:
        1. Reuse InfrastructureAnalyzer results from repo_analysis (already done in Phase 1)
        2. CodeAnalyzer: Controllers, services, models, features
        3. Merge results for comprehensive index.md
        """
        logger.info("  Dual-Agent Analysis for index.md:")
        
        # Reuse infrastructure analysis from Phase 1 (optimization!)
        infra_analysis = repo_analysis.get('infrastructure', {})
        if not infra_analysis:
            # Fallback: run it now if not available
            logger.warning("  Infrastructure analysis not found in repo_analysis, running now...")
            infra_analyzer = InfrastructureAnalyzer()
            infra_analysis = infra_analyzer.analyze(repo_path)
        else:
            logger.info("  ✓ Reusing infrastructure analysis from Phase 1 (cached)")
        
        # Run CodeAnalyzer (focused on application code)
        code_analyzer = CodeAnalyzer()
        code_analysis = code_analyzer.analyze(repo_path, repo_analysis.get('files_by_type', {}))
        
        # Traditional analysis (README, config files, entry points)
        traditional_analysis = {
            'config_files': {},
            'readme': '',
            'entry_points': []
        }
        
        # Read config files completely
        for config_file in ['package.json', 'requirements.txt', 'pom.xml', 'setup.py', 'Cargo.toml']:
            content = self._read_file_content(repo_path, config_file, max_lines=200)
            if content:
                traditional_analysis['config_files'][config_file] = content
        
        # Read README
        for readme in ['README.md', 'README.rst', 'README.txt', 'README']:
            content = self._read_file_content(repo_path, readme, max_lines=100)
            if content:
                traditional_analysis['readme'] = content
                break
        
        # Read entry points
        for entry in repo_analysis['entry_points']:
            content = self._read_file_content(repo_path, entry, max_lines=100)
            if content:
                traditional_analysis['entry_points'].append({'file': entry, 'content': content})
        
        # Merge all analyses
        merged_analysis = {
            'repo_analysis': repo_analysis,
            'infrastructure': infra_analysis,  # NEW: Docker, .env, Redis, etc.
            'code': code_analysis,             # NEW: Controllers, services, models
            **traditional_analysis              # README, config files, entry points
        }
        
        logger.info(f"  ✓ Infrastructure: {len(infra_analysis['external_services'])} services, "
                   f"{len(infra_analysis['environment_schema'])} env vars, "
                   f"{len(infra_analysis.get('proprietary_frameworks', []))} proprietary frameworks")
        logger.info(f"  ✓ Code: {len(code_analysis['controllers'])} controllers, "
                   f"{len(code_analysis['services'])} services")
        
        return merged_analysis
    
    def _deep_analyze_for_architecture(self, repo_path: str, repo_analysis: Dict) -> Dict:
        """Deep analysis for architecture.md"""
        logger.info("  Sampling code from all major directories...")
        
        analysis = {
            'repo_analysis': repo_analysis,
            'backend_samples': [],
            'frontend_samples': [],
            'service_samples': [],
            'controller_samples': [],
            'model_samples': []
        }
        
        # Sample from different layers
        analysis['backend_samples'] = self._sample_directory(repo_path, 'backend', max_files=15)
        analysis['frontend_samples'] = self._sample_directory(repo_path, 'frontend', max_files=15)
        analysis['service_samples'] = self._sample_directory(repo_path, 'services', max_files=10)
        analysis['controller_samples'] = self._sample_directory(repo_path, 'controllers', max_files=10)
        analysis['model_samples'] = self._sample_directory(repo_path, 'models', max_files=10)
        
        # If no specific directories, sample from root
        if not any([analysis['backend_samples'], analysis['frontend_samples']]):
            analysis['root_samples'] = self._sample_directory(repo_path, '.', max_files=20)
        
        return analysis
    
    def _deep_analyze_for_control_flow(self, repo_path: str, repo_analysis: Dict) -> Dict:
        """Deep analysis for control-flow.md"""
        logger.info("  Analyzing controllers, routes, middleware...")
        
        analysis = {
            'repo_analysis': repo_analysis,
            'controllers': [],
            'routes': [],
            'middleware': [],
            'services': []
        }
        
        # Use smart discovery for controllers
        controller_paths = ['controllers', 'backend/controllers', 'src/controllers', 'api/controllers', 'app/controllers', 'handlers', 'api/handlers']
        for path in controller_paths:
            analysis['controllers'] = self._sample_directory(repo_path, path, max_files=20, max_lines=150)
            if analysis['controllers']:
                break
        if not analysis['controllers']:  # Fallback to pattern search
            code_analyzer = CodeAnalyzer()
            analysis['controllers'] = code_analyzer._find_files_by_pattern(repo_path, 
                ['*Controller.js', '*Controller.ts', '*controller.js', '*controller.ts'], max_files=20)
        
        # Use smart discovery for routes
        route_paths = ['routes', 'backend/routes', 'src/routes', 'api/routes', 'app/routes', 'router']
        for path in route_paths:
            analysis['routes'] = self._sample_directory(repo_path, path, max_files=15, max_lines=100)
            if analysis['routes']:
                break
        if not analysis['routes']:  # Fallback to pattern search
            code_analyzer = CodeAnalyzer()
            analysis['routes'] = code_analyzer._find_files_by_pattern(repo_path,
                ['*Routes.js', '*Routes.ts', '*routes.js', '*routes.ts'], max_files=15)
        
        # Find and read middleware
        analysis['middleware'] = self._sample_directory(repo_path, 'middleware', max_files=10, max_lines=100)
        if not analysis['middleware']:
            analysis['middleware'] = self._sample_directory(repo_path, 'middlewares', max_files=10, max_lines=100)
        
        # Sample services
        analysis['services'] = self._sample_directory(repo_path, 'services', max_files=15, max_lines=150)
        
        return analysis
    
    def _deep_analyze_for_use_cases(self, repo_path: str, repo_analysis: Dict, use_case_discovery_results: Optional[Dict] = None) -> Dict:
        """
        Deep analysis for use-cases.md using DUAL-AGENT ARCHITECTURE
        
        Args:
            repo_path: Path to repository
            repo_analysis: Repository analysis
            use_case_discovery_results: Optional use case discovery results from UseCaseDiscovery
        """
        logger.info("🔍 Starting dual-agent use case analysis...")
        
        # Instantiate both specialized analyzers
        technical_analyzer = TechnicalUseCaseAnalyzer(repo_path)
        business_analyzer = BusinessUseCaseAnalyzer(repo_path)
        
        # Run analyses (could be parallelized with threading if needed)
        technical_results = technical_analyzer.analyze()
        business_results = business_analyzer.analyze()
        
        # Log what was found
        logger.info(f"📊 Technical indicators: {', '.join(technical_results.keys())}")
        logger.info(f"📊 Business indicators: {', '.join(business_results.keys())}")
        
        # Build comprehensive summary of indicators found
        indicators_found = []
        
        # Technical indicators
        if technical_results.get('endpoints'):
            indicators_found.append(f"{len(technical_results['endpoints'])} endpoints")
        if technical_results.get('graphql_operations'):
            indicators_found.append(f"{len(technical_results['graphql_operations'])} GraphQL operations")
        if technical_results.get('test_scenarios'):
            indicators_found.append(f"{len(technical_results['test_scenarios'])} test files")
        if technical_results.get('api_specs'):
            indicators_found.append(f"{len(technical_results['api_specs'])} API specs")
        
        # Business indicators
        if business_results.get('readme_use_cases', {}).get('found'):
            indicators_found.append("README")
        if business_results.get('documentation'):
            indicators_found.append(f"{len(business_results['documentation'])} docs")
        if business_results.get('domain_models'):
            indicators_found.append(f"{len(business_results['domain_models'])} models")
        if business_results.get('business_services'):
            indicators_found.append(f"{len(business_results['business_services'])} services")
        
        if indicators_found:
            logger.info(f"  📊 Use case indicators: {', '.join(indicators_found)}")
        else:
            logger.warning("  ⚠️  No use case indicators found - documentation will be limited")
        
        # Merge results into comprehensive analysis structure
        return {
            'repo_analysis': repo_analysis,
            'technical_analysis': technical_results,
            'business_analysis': business_results,
            'use_case_discovery': use_case_discovery_results,
            'repo_path': repo_path
        }
    
    # GENERATION METHODS (called in parallel)
    
    def _generate_index_from_analysis(self, analysis: Dict) -> str:
        """Generate index.md from deep analysis WITH TEMPLATE STRUCTURE + DUAL AGENTS"""
        repo_analysis = analysis['repo_analysis']
        repo_path = repo_analysis.get('repo_path', '')
        
        # Detect repository links
        github_url = self._detect_github_url(repo_path)
        vscode_url = f"vscode://file/{repo_path.replace(chr(92), '/')}"
        
        # Extract infrastructure and code analyses
        infra = analysis.get('infrastructure', {})
        code = analysis.get('code', {})
        
        # Build comprehensive prompt with actual code
        config_sections = []
        for filename, content in analysis['config_files'].items():
            config_sections.append(f"\n### {filename}:\n```\n{content}\n```")
        
        entry_sections = []
        for entry in analysis['entry_points']:
            entry_sections.append(f"\n### {entry['file']}:\n```\n{entry['content']}\n```")
        
        # NEW: Format infrastructure analysis
        infra_section = f"""
INFRASTRUCTURE ANALYSIS (Docker, Env, Services):

External Services Detected: {', '.join(infra.get('external_services', [])) or 'None'}

Environment Variables Schema ({len(infra.get('environment_schema', {}))} variables):
{json.dumps(infra.get('environment_schema', {}), indent=2)}

Technology Versions:
{json.dumps(infra.get('technology_versions', {}), indent=2)}

Docker Services: {', '.join(infra.get('docker_info', {}).get('services', [])) or 'None'}

Database Migrations: {len(infra.get('database_info', {}).get('migrations', []))} migration directories found

Deployment Configurations: {', '.join([d['type'] for d in infra.get('deployment_configs', [])])}

Proprietary/Custom Frameworks ({len(infra.get('proprietary_frameworks', []))} detected):
{json.dumps(infra.get('proprietary_frameworks', []), indent=2) if infra.get('proprietary_frameworks') else 'None - Using standard open-source frameworks'}
"""
        
        # NEW: Format code analysis
        code_section = f"""
CODE ANALYSIS (Controllers, Services, Features):

Controllers Found: {len(code.get('controllers', []))} files
Services Found: {len(code.get('services', []))} files
Models Found: {len(code.get('models', []))} files
Routes Found: {len(code.get('routes', []))} files
"""
        
        # Get template structure with examples
        template_examples = ""
        if 'index.md' in self.templates:
            template_content = self.templates['index.md']
            # Include the full template with examples
            template_examples = "\n\nTEMPLATE WITH EXAMPLES TO FOLLOW:\n" + template_content
            logger.info(f"Using template for index.md with examples")
        
        prompt = f"""Generate comprehensive ENTERPRISE-QUALITY index.md (project overview) matching reference documentation.

CRITICAL INSTRUCTIONS:
1. Follow the EXAMPLE FORMAT blocks shown in the template below
2. Use infrastructure analysis to detect Redis, databases, caching, and environment variables
3. Include COMPLETE .env schema from environment_schema data
4. Specify ACTUAL technology versions from technology_versions data
5. For source citations, use this format: (Source: filename) - DO NOT include line numbers in index.md
6. IMPORTANT: Add "Repository Links" section at the TOP with GitHub and VSCode links
7. **NEW**: If proprietary/custom frameworks are detected, add a "Custom Frameworks" section explaining:
   - Which proprietary frameworks are used (groupId, artifactId for Java; package names for JS/TS)
   - Their purpose/type (e.g., "Internal Amadeus DDK Framework", "Company Platform Components")
   - Where they're referenced (which pom.xml or package.json files)
   - Note if standard frameworks (Spring Boot, Express, etc.) are NOT present

{template_examples}

REPOSITORY LINKS TO INCLUDE:
- **GitHub Repository**: [{github_url if github_url else 'Not available'}]({github_url if github_url else '#'})
- **Open in VSCode**: [vscode://file/{repo_path.replace(chr(92), '/')}](vscode://file/{repo_path.replace(chr(92), '/')})

ACTUAL CODE EVIDENCE FROM REPOSITORY:

REPOSITORY STRUCTURE:
{repo_analysis['structure']}

TECHNOLOGIES DETECTED:
{json.dumps(repo_analysis['technologies'], indent=2)}

{infra_section}

{code_section}

README CONTENT:
```
{analysis['readme']}
```

CONFIGURATION FILES (COMPLETE):
{''.join(config_sections)}

ENTRY POINT FILES:
{''.join(entry_sections)}

GENERATION INSTRUCTIONS:

*** CRITICAL: MERMAID DIAGRAM REQUIREMENTS ***
YOU MUST include AT LEAST 4 Mermaid diagrams in index.md to make it visual and easy to understand:

1. **System Architecture Overview** (after Overview section)
   - Type: graph TB with subgraphs
   - Show: Frontend → Backend → Database → External Services layers
   - Keep it simple: 8-12 nodes maximum

2. **Technology Stack Diagram** (in Technology Stack section)
   - Type: graph LR with subgraphs
   - Group by: Frontend, Backend, Data/Cache, DevOps
   - Show relationships with arrows

3. **User Workflow / Sequence Diagram** (after Key Features)
   - Type: sequenceDiagram
   - Show: Typical user interaction (Login → View Data → Create/Update flow)
   - Include: User, UI, API, Auth, Cache (if Redis), Database
   - Demonstrate cache hit/miss if caching exists
   - 10-15 interactions maximum

4. **Deployment Architecture** (in Deployment section)
   - Type: graph TB with subgraphs
   - Show: Users → Load Balancer → App Pods → External Services
   - Include Kubernetes elements if detected (Pods, Services)
   - Highlight external dependencies (Database, Redis, APIs)

DIAGRAM QUALITY RULES:
- Keep diagrams SIMPLE and READABLE (humans first, not machines)
- Maximum 15 nodes per diagram
- Use subgraphs to organize complex diagrams
- Label all arrows clearly
- Use meaningful node IDs (not A, B, C - use UI, API, DB)

FOLLOW THE EXACT STRUCTURE from the reference template, which includes these sections:

1. PROJECT TITLE AND DESCRIPTION
   - Use actual project name from package.json or README
   - Professional description based on README and actual functionality
   - List **Key Technologies** including ALL external services from infrastructure analysis
   - Example: "**Key Technologies**: Angular 11.2.6, Express.js, Sequelize ORM, MariaDB, Redis, Docker, Kubernetes"

2. KEY FEATURES
   - Document ACTUAL functionality found in code
   - Cite specific controller/service files for each feature
   - Include caching features if Redis found in external_services
   - Organize by functional category

3. TECHNOLOGY STACK
   - List ALL technologies from actual dependencies AND infrastructure analysis
   - Include versions from technology_versions data
   - Include external services (Redis, databases, etc.) with deployment info
   - Organize by layer: Frontend, Backend, Database (include all DBs), Testing, DevOps
   - Example Backend section should include: "**Redis Caching** - In-memory caching layer (Source: docker-compose.yml)"

4. PROJECT STRUCTURE
   - Show actual directory organization from repository
   - Explain purpose of each major directory
   - Include key files and their roles

5. GETTING STARTED / PREREQUISITES
   - List actual prerequisites from dependencies
   - Include SPECIFIC version requirements from technology_versions
   - Example: "Node.js (v14+)", "MariaDB (v10.4+)", "Redis (for production)"
   - Document environment setup

6. INSTALLATION / CONFIGURATION
   - Use ACTUAL commands from package.json scripts or README
   - Create COMPLETE `.env` file example using environment_schema data
   - Include ALL environment variables: Database, Redis, JWT, External services
   - Example .env format:
```env
# Database Configuration
DB_HOST=<SspEntities DB host>
DB_USER=<DB user>
DB_PASSWORD=<DB password>

# Redis Configuration (if Redis found in external_services)
REDIS_HOST=redis_host
REDIS_PORT=6379
REDIS_PASSWORD=redis_password

# (Include ALL variables from environment_schema)
```

7. RUNNING THE APPLICATION
   - Show actual startup commands
   - Include both development and production modes
   - Document service URLs (frontend, backend, API docs)

8. API DOCUMENTATION (if applicable)
   - Link to actual API docs or OpenAPI specs if found
   - List main endpoint categories from controllers

9. TESTING
   - Show actual test commands from package.json
   - List test frameworks found in dependencies

10. DEPLOYMENT
    - Document deployment approach using deployment_configs data
    - Include Docker, Kubernetes, Jenkins, GitHub Actions if found
    - Show actual deployment commands

11. SUPPORT / CONTRIBUTING
    - Based on actual CONTRIBUTING.md or README sections

CRITICAL QUALITY STANDARDS:
- Match or EXCEED template length (~5,000 characters)
- Include ALL sections from template
- Base ALL content on actual code evidence
- Cite file paths for every claim (use simple format: "Source: filename")
- Use ACTUAL project name, dependencies, commands, versions
- Include COMPLETE environment variable schema
- Document ALL external services (Redis, databases, message queues, etc.)
- Specify technology versions (Node v14+, MariaDB v10.4+, etc.)
- No generic descriptions - everything must be verifiable
- Professional technical writing style
- Clear, actionable information for developers

REMEMBER: The original user documentation included Redis configuration and complete .env schema - ensure you include these!"""
        
        return self._call_ai(prompt, "index.md", max_tokens=6000, github_url=github_url, repo_path=repo_path)  # Increased for comprehensive overview
    
    def _generate_architecture_from_analysis(self, analysis: Dict) -> str:
        """Generate architecture.md from deep analysis WITH TEMPLATE STRUCTURE"""
        repo_analysis = analysis['repo_analysis']
        repo_path = repo_analysis.get('repo_path', '')
        
        # Detect repository links
        github_url = self._detect_github_url(repo_path)
        vscode_url = f"vscode://file/{repo_path.replace(chr(92), '/')}"
        
        # Format code samples
        def format_samples(samples, label):
            if not samples:
                return f"\n{label}: Not found in repository"
            
            result = [f"\n{label}:"]
            for sample in samples[:10]:  # Limit to 10 per section
                result.append(f"\n### {sample['file']} ({sample['lines']} lines):\n```\n{sample['content'][:1000]}\n```")
            return '\n'.join(result)
        
        backend_code = format_samples(analysis['backend_samples'], "BACKEND CODE SAMPLES")
        frontend_code = format_samples(analysis['frontend_samples'], "FRONTEND CODE SAMPLES")
        service_code = format_samples(analysis['service_samples'], "SERVICE LAYER SAMPLES")
        controller_code = format_samples(analysis['controller_samples'], "CONTROLLER SAMPLES")
        
        # Get template structure with examples
        template_examples = ""
        if 'architecture.md' in self.templates:
            template_content = self.templates['architecture.md']
            # Include the full template with examples
            template_examples = "\n\nTEMPLATE WITH EXAMPLES TO FOLLOW:\n" + template_content
            logger.info(f"Using template for architecture.md with examples")
        
        prompt = f"""Generate comprehensive ENTERPRISE-QUALITY architecture.md matching reference documentation standards.

CRITICAL: Follow the EXAMPLE FORMAT blocks shown in the template below. These examples show the EXACT structure, formatting, diagrams, and code patterns expected.

IMPORTANT: Add "Repository Links" section at the VERY TOP with GitHub and VSCode links in a clean format.

{template_examples}

REPOSITORY LINKS TO INCLUDE AT TOP:
**Repository Links**:
- 🔗 [GitHub Repository]({github_url if github_url else '#'}) - {github_url if github_url else 'Not available'}
- 💻 [Open in VSCode](vscode://file/{repo_path.replace(chr(92), '/')})

ACTUAL CODE EVIDENCE FROM REPOSITORY:

REPOSITORY STRUCTURE:
{repo_analysis['structure']}

{backend_code}

{frontend_code}

{service_code}

{controller_code}

GENERATION INSTRUCTIONS:

FOLLOW THE EXACT STRUCTURE ABOVE from the reference template, including:
1. ALL sections listed (System Design, Architectural Patterns, Technology Stack, etc.)
2. Database Schema section with detailed tables, fields, associations
3. Security Architecture section with authentication/authorization flows
4. Caching Strategy section with cache layers and invalidation
5. Error Handling section with error hierarchy
6. Performance Optimization section with database/API optimization
7. Scalability Considerations section
8. Deployment Architecture section with containers/Kubernetes

For EACH section:
- Base content on ACTUAL code evidence provided above
- Cite specific files (e.g., backend/server.js:45-67)
- Use ACTUAL class/function/variable names from code
- Include production-ready operational details
- Add Mermaid diagrams where template shows them

For OPERATIONAL sections (Security, Performance, Deployment):
- Infer patterns from code structure and configuration
- Document what EXISTS in the code
- If deployment files (Dockerfile, k8s) found, document them
- If security middleware found, document it thoroughly
- If caching found, explain the strategy

CRITICAL QUALITY STANDARDS:
- Match or EXCEED template length (~10,000 characters)
- Include complex Mermaid diagrams (with subgraphs) BUT keep them READABLE
- Provide enterprise-level depth
- Every claim must cite source file
- No generic descriptions - actual code only
- If something not in code, state "Not found in codebase"

MERMAID DIAGRAM REQUIREMENTS (Architecture):
- Use "graph LR" layout for main architecture diagram (left-to-right is more readable)
- Maximum 6-8 subgraphs to avoid overcrowding
- Each subgraph should have 3-5 items maximum
- Use concise labels: "Component Svc" instead of "Component Service Layer"
- Abbreviate common terms: Svc, Mgmt, DB, Auth, etc.
- Group logically: Client Layer, API Gateway, Controllers, Services, Data Access, Storage
- Example structure showing READABLE diagram with proper detail balance:
  * Client subgraph (framework + key features: 3-4 items)
  * Gateway subgraph (middleware stack: 4-5 items)
  * Controllers subgraph (main controllers: 4-6 items)
  * Services subgraph (core services: 4-7 items)
  * Data Access subgraph (ORM/models: 2-3 items)
  * Storage subgraph (databases/cache: 2-4 items)
- Total nodes visible: aim for 25-35 nodes across all subgraphs (readable limit)
- Color scheme: Use dark backgrounds (#1a1a1a, #2d2d2d) with white text (#ffffff)

Format as professional Markdown with production-quality Mermaid diagrams."""
        
        return self._call_ai(prompt, "architecture.md", max_tokens=8000, github_url=github_url, repo_path=repo_path)  # Increased for enterprise quality
    
    def _generate_control_flow_from_analysis(self, analysis: Dict) -> str:
        """Generate control-flow.md from deep analysis WITH TEMPLATE STRUCTURE"""
        repo_analysis = analysis['repo_analysis']
        repo_path = repo_analysis.get('repo_path', '')
        
        # Detect repository links
        github_url = self._detect_github_url(repo_path)
        
        def format_samples(samples, label):
            if not samples:
                return f"\n{label}: Not found"
            result = [f"\n{label}:"]
            for sample in samples:
                result.append(f"\n### {sample['file']}:\n```\n{sample['content'][:800]}\n```")
            return '\n'.join(result)
        
        controllers = format_samples(analysis['controllers'], "CONTROLLER FILES")
        routes = format_samples(analysis['routes'], "ROUTE FILES")
        middleware = format_samples(analysis['middleware'], "MIDDLEWARE FILES")
        services = format_samples(analysis['services'], "SERVICE FILES")
        
        # Get template structure with examples
        template_examples = ""
        if 'control-flow.md' in self.templates:
            template_content = self.templates['control-flow.md']
            # Include the full template with examples
            template_examples = "\n\nTEMPLATE WITH EXAMPLES TO FOLLOW:\n" + template_content
            logger.info(f"Using template for control-flow.md with examples")
        
        prompt = f"""Generate comprehensive ENTERPRISE-QUALITY control-flow.md matching reference documentation with EXTENSIVE Mermaid diagrams.

CRITICAL: Follow the EXAMPLE FORMAT blocks shown in the template below. These examples show the EXACT Mermaid diagram types (flowchart, sequenceDiagram, stateDiagram) and structure expected for different flow types.

{template_examples}

ACTUAL CODE EVIDENCE FROM REPOSITORY:

{controllers}

{routes}

{middleware}

{services}

GENERATION INSTRUCTIONS:

CRITICAL: ANALYZE THE ACTUAL CODE PROVIDED ABOVE - DO NOT use generic examples or assume this is a specific type of system.
Identify the REAL workflows from the ACTUAL controllers, services, and middleware in the code.

DISCOVER WORKFLOWS FROM ACTUAL CODE:
Examine the code to find real workflows such as:
- Application initialization and startup sequence
- Request processing pipeline (middleware chain)
- Core business operations from controllers
- Authentication and authorization flows
- Data persistence and caching patterns
- Error handling and recovery mechanisms
- Any other significant workflows found in the code

DO NOT include workflows that don't exist in the code. DO NOT assume "Component Creation" or "Package Dependency" unless you see those in the actual code.

For EACH workflow discovered in ACTUAL code:
- Create detailed Mermaid sequence diagram showing ACTUAL code flow
- Use ACTUAL file names, function names, method names from code
- Show participant interactions (Client, API, Controller, Service, Database)
- Include decision points, loops, error paths
- Cite specific files for each step (e.g., backend/server.js:45)

MERMAID DIAGRAM QUALITY REQUIREMENTS (Sequence Diagrams):
- Maximum 6-8 participants per diagram to maintain readability
- Show actual method calls and data flow
- Include error handling paths
- Add notes for business logic
- Use proper sequence diagram syntax
- Target 15-25 lines per diagram (more than 30 becomes unreadable)
- Use concise participant names: "Client", "API", "Controller", "Service", "DB", "Cache"
- Group related operations with alt/opt/loop blocks
- Focus on main flow - don't show every tiny detail
- If flow is complex, split into multiple focused diagrams rather than one huge diagram

CRITICAL QUALITY STANDARDS:
- Match or EXCEED template length (~14,500 characters)
- Include ALL 11+ workflow sections
- Create comprehensive BUT READABLE Mermaid diagrams for each workflow
- Base ALL content on actual code evidence
- Cite file:line for every claim
- Use actual function/method names
- Document complete end-to-end flows
- Include error handling in each flow

Format as professional Markdown with production-quality Mermaid sequence diagrams."""
        
        return self._call_ai(prompt, "control-flow.md", max_tokens=10000, github_url=github_url, repo_path=repo_path)  # Increased for 11 diagrams
    
    def _generate_use_cases_from_analysis(self, analysis: Dict) -> str:
        """Generate use-cases.md from dual-agent analysis WITH TEMPLATE STRUCTURE"""
        repo_analysis = analysis['repo_analysis']
        repo_path = repo_analysis.get('repo_path', '')
        
        # Detect repository links
        github_url = self._detect_github_url(repo_path)
        
        # Extract dual-agent results
        technical_analysis = analysis.get('technical_analysis', {})
        business_analysis = analysis.get('business_analysis', {})
        use_case_discovery = analysis.get('use_case_discovery', {})
        
        def format_samples(samples, label):
            if not samples:
                return f"\n{label}: Not found"
            result = [f"\n{label}:"]
            for sample in samples[:15]:  # More samples for use cases
                result.append(f"\n### {sample['file']}:\n```\n{sample['content'][:1000]}\n```")
            return '\n'.join(result)
        
        # Format TECHNICAL analysis sections
        technical_section = """
## TECHNICAL ANALYSIS (Endpoints, APIs, Tests)

This section contains technical evidence from code artifacts: controllers, routes, GraphQL schemas, tests, and API specifications.
"""
        
        # Endpoints (controllers + routes)
        endpoints = technical_analysis.get('endpoints', [])
        if endpoints:
            technical_section += f"\n### ENDPOINTS ({len(endpoints)} files found):\n"
            for endpoint in endpoints[:15]:
                technical_section += f"\n#### {endpoint['file']} ({endpoint['type']}):\n```\n{endpoint['content'][:1000]}\n```\n"
        else:
            technical_section += "\n### ENDPOINTS: Not found\n"
        
        # GraphQL operations
        graphql_ops = technical_analysis.get('graphql_operations', [])
        if graphql_ops:
            technical_section += format_samples(graphql_ops, "\n### GRAPHQL OPERATIONS")
        else:
            technical_section += "\n### GRAPHQL OPERATIONS: Not found\n"
        
        # Test scenarios
        test_scenarios = technical_analysis.get('test_scenarios', [])
        if test_scenarios:
            technical_section += format_samples(test_scenarios, "\n### TEST SCENARIOS (reveal functionality)")
        else:
            technical_section += "\n### TEST SCENARIOS: Not found\n"
        
        # API specifications
        api_specs = technical_analysis.get('api_specs', [])
        if api_specs:
            technical_section += "\n### API SPECIFICATION FILES:\n"
            for api_file in api_specs:
                technical_section += f"\n#### {api_file['file']}:\n```\n{api_file['content']}\n```\n"
        else:
            technical_section += "\n### API SPECIFICATIONS: Not found\n"
        
        # Format BUSINESS analysis sections
        business_section = """
## BUSINESS ANALYSIS (Documentation, Models, Services)

This section contains business evidence from documentation, domain models, and business logic.
"""
        
        # README use cases
        readme_data = business_analysis.get('readme_use_cases', {})
        if readme_data.get('found'):
            business_section += f"\n### README CONTENT (describes functionality):\n```\n{readme_data.get('content', '')[:2000]}\n```\n"
        else:
            business_section += "\n### README: Not found\n"
        
        # Documentation files
        documentation = business_analysis.get('documentation', [])
        if documentation:
            business_section += format_samples(documentation, "\n### DOCUMENTATION FILES")
        else:
            business_section += "\n### DOCUMENTATION FILES: Not found\n"
        
        # Domain models
        domain_models = business_analysis.get('domain_models', [])
        if domain_models:
            business_section += format_samples(domain_models, "\n### DOMAIN MODELS (business entities)")
        else:
            business_section += "\n### DOMAIN MODELS: Not found\n"
        
        # Business services
        business_services = business_analysis.get('business_services', [])
        if business_services:
            business_section += format_samples(business_services, "\n### BUSINESS SERVICES (business logic)")
        else:
            business_section += "\n### BUSINESS SERVICES: Not found\n"
        
        # Add USER-EXPECTED USE CASES section if available
        expected_use_cases_section = ""
        if use_case_discovery and use_case_discovery.get('expected_use_cases'):
            expected_list = use_case_discovery.get('expected_use_cases', [])
            expected_use_cases_section = f"""

## USER-EXPECTED USE CASES (Priority List)

The user has specified that these {len(expected_list)} use cases should be documented as priorities:

"""
            for i, uc_name in enumerate(expected_list, 1):
                expected_use_cases_section += f"{i}. {uc_name}\n"
            
            expected_use_cases_section += """
CRITICAL INSTRUCTION: You MUST document ALL of these expected use cases first by finding evidence for them in the technical and business analysis above. Search for related endpoints, models, services, and documentation that match these use case names.
"""
        
        # Add AUTO-DISCOVERED USE CASES section if available
        discovered_use_cases_section = ""
        if use_case_discovery and use_case_discovery.get('discovered_use_cases'):
            discovered_list = use_case_discovery.get('discovered_use_cases', [])
            if discovered_list:
                discovered_use_cases_section = f"""

## AUTO-DISCOVERED USE CASES (Additional Use Cases Found)

The system has auto-discovered {len(discovered_list)} additional use cases from code analysis:

"""
                for i, uc in enumerate(discovered_list, 1):
                    uc_title = uc.get('title', 'Unknown')
                    uc_endpoint = uc.get('endpoint', '')
                    uc_method = uc.get('http_method', '')
                    discovered_use_cases_section += f"{i}. **{uc_title}** - `{uc_method} {uc_endpoint}`\n"
                
                discovered_use_cases_section += """
CRITICAL INSTRUCTION: After documenting all expected use cases above, you MUST also document these auto-discovered use cases. Use the endpoint and code evidence provided in the technical analysis to create comprehensive documentation for each one.
"""
        
        # Get template structure with examples
        template_examples = ""
        if 'use-cases.md' in self.templates:
            template_content = self.templates['use-cases.md']
            # Include the full template with examples
            template_examples = "\n\nTEMPLATE WITH EXAMPLES TO FOLLOW:\n" + template_content
            logger.info(f"Using template for use-cases.md with examples")
        
        prompt = f"""Generate comprehensive ENTERPRISE-QUALITY use-cases.md matching reference documentation with DETAILED use cases.

CRITICAL: Follow the EXAMPLE FORMAT blocks shown in the template below. These examples show the EXACT structure for documenting use cases including actors, preconditions, main flow, alternative flows, API examples, and business rules.

{template_examples}

ACTUAL CODE EVIDENCE FROM REPOSITORY (DUAL-AGENT ANALYSIS):

You have access to BOTH technical and business analysis from specialized agents:

{technical_section}

{business_section}

{expected_use_cases_section}

{discovered_use_cases_section}

GENERATION INSTRUCTIONS:

CRITICAL: ANALYZE THE ACTUAL CODE PROVIDED ABOVE - DO NOT use generic examples or assume this is an "Entity Manager" system.
Identify the REAL use cases from the ACTUAL code and documentation.

DUAL-AGENT USE CASE DISCOVERY STRATEGY:

1. MATCH TECHNICAL with BUSINESS evidence:
   - Technical endpoint "/api/orders" + Business model "Order.js" → "Order Management" use case
   - Technical GraphQL mutation "createExpense" + Business service "expenseService.js" → "Expense Creation" use case
   - Technical test "should approve request" + Business docs feature "Approval Workflow" → "Request Approval" use case

2. TECHNICAL-ONLY use cases (when no business context):
   - Document the technical endpoint with what you can infer from code
   - Example: POST /api/components with Component model → "Component Management"
   - Focus on API details, request/response, validation from code

3. BUSINESS-ONLY use cases (when no technical implementation found):
   - Document the business feature conceptually
   - Example: README mentions "Multi-currency support" but no code found → describe as planned feature
   - Mark clearly as "Not yet implemented" if no code evidence

4. COMPREHENSIVE use cases (best quality - both agents found evidence):
   - Combine technical API details with business context
   - Example: POST /api/expenses endpoint + Expense domain model + expenseService business logic
   - Include: business goal, actors, technical implementation, API details, business rules

USE CASE DISCOVERY FROM TECHNICAL ANALYSIS:
- Controllers/Routes → API endpoints reveal use cases
- GraphQL schemas → Mutations/queries are use cases
- Tests → Test descriptions reveal functionality patterns
- API specs → OpenAPI/Swagger documents use cases

USE CASE DISCOVERY FROM BUSINESS ANALYSIS:
- README → Describes features and functionality
- Documentation → May explicitly list use cases, workflows
- Models → Entity names reveal business domains (User, Order, Product)
- Services → Method names reveal operations (createOrder, approveExpense)

*** CRITICAL: MERMAID DIAGRAM REQUIREMENTS FOR USE CASES ***
YOU MUST include AT LEAST 4-6 Mermaid diagrams to make use cases visual and easy to understand:

1. **Component Lifecycle / State Diagram** (in Overview section, after introduction)
   - Type: stateDiagram-v2
   - Show: State transitions for main entities (e.g., Draft → Review → Approved → Active → Archived)
   - Based on: Status fields in models, state management in services
   - Keep: 5-8 states maximum, show valid transitions

2. **Per Use Case: Workflow Diagram** (for EACH major use case)
   - Type: flowchart TD (top-down flow)
   - Show: Complete user journey with decision points and error paths
   - Include: All alternative flows (validation errors, business rule violations)
   - Use WHITE TEXT on DARK backgrounds: Green (#1a4d1a) for success, Red (#4d1a1a) for errors, Yellow (#4d4d1a) for warnings
   - Maximum: 20 nodes per diagram

3. **Per Use Case: Sequence Diagram** (for complex multi-system use cases)
   - Type: sequenceDiagram
   - Show: User → UI → API → Service → Database interactions
   - Include: Authentication, validation, business logic steps
   - Highlight: alt/else blocks for error handling
   - Maximum: 15 interactions

4. **Dependency/Relationship Diagrams** (when relevant)
   - Type: graph TD or graph LR
   - Example: Package dependencies, circular dependency detection
   - Show: Entity relationships, data flow between components
   - Use WHITE TEXT on DARK backgrounds to highlight issues (dark red for cycles, dark yellow for warnings)

5. **API Flow Diagrams** (for API-heavy use cases)
   - Type: sequenceDiagram or flowchart
   - Show: Request → Validation → Processing → Response flow
   - Include: Cache interactions, external service calls
   - Highlight: Success vs error response paths

DIAGRAM PLACEMENT RULES:
- State diagram: At the top in Overview section (shows big picture)
- Flowchart: In "Main Flow" subsection of each use case (before numbered steps)
- Sequence diagram: After "Main Flow" steps (shows technical implementation detail)
- Don't duplicate text in diagrams - they should COMPLEMENT the written steps

DIAGRAM QUALITY RULES (CRITICAL):
- Keep diagrams SIMPLE and READABLE - humans must understand at a glance
- Use meaningful node labels (not A/B/C - use "Validate Input", "Save to DB")
- Show error paths clearly - users need to see what can go wrong
- Use subgraphs sparingly - only when grouping really helps clarity
- Label all arrows with action/condition text
- Verify diagrams match actual code flow from technical analysis

For EACH use case discovered, provide COMPLETE documentation:
- **Use Case Title**: Clear, descriptive name combining business + technical perspective
- **Description**: What it does (combine business goal with technical implementation)
- **Actors**: Who uses it (from business analysis or inferred from endpoints)
- **Preconditions**: Required state/permissions (from code validation, auth middleware)
- **Main Flow**: Detailed step-by-step (10-15 steps combining business workflow + technical calls)
- **Alternative Flows**: Error cases, edge cases (from test files, error handling code)
- **Postconditions**: Result state (from business logic and response codes)
- **API Endpoint**: Actual endpoint from technical analysis (e.g., POST /api/components)
- **Request Example**: Actual JSON structure from code (controllers, models, tests)
- **Response Example**: Actual JSON response structure from code
- **Business Rules**: Validation, constraints from services and models
- **Source**: Cite specific files from both technical and business analyses

ADDITIONAL SECTIONS (use dual-agent data):
- API Endpoints Summary Table (ALL endpoints from technical analysis)
- Business Rules section (validation logic from business services)
- Data Models section (entity structures from domain models)

CRITICAL QUALITY STANDARDS:
- Match or EXCEED template length (~21,000 characters)
- Include ALL 10+ use case sections from template
- Each use case should be 1500-2000 characters
- Base ALL content on actual code evidence from BOTH agents
- Cite file:line for every claim using clickable links
- Include actual API endpoints, request/response examples from technical analysis
- Include business context, actors, workflows from business analysis
- Document business rules and validation logic
- Show error handling for each use case
- Clearly indicate when use case has only technical OR only business evidence

RECONCILIATION APPROACH:
1. Start with USER-EXPECTED use cases (if provided) - find evidence for these FIRST
2. For each expected use case, search technical and business analysis for matching evidence
3. Document expected use cases with all available evidence
4. Then add additional auto-discovered use cases from technical endpoints
5. Ensure no hallucination - only document what's in the provided analyses

Format as professional Markdown with tables and code examples.

CRITICAL: At the top of your document, include the header "**Total Use Cases Documented**: X" where X is the EXACT number of use cases you actually document below (count the "## Use Case N:" headers). DO NOT guess or use a placeholder - count your actual use cases."""
        
        content = self._call_ai(prompt, "use-cases.md", max_tokens=12000, github_url=github_url, repo_path=repo_path)  # Increased for 12 detailed use cases
        
        # Post-process to fix the use case count if needed
        # Count actual use cases documented
        actual_count = len(re.findall(r'^## Use Case \d+:', content, re.MULTILINE))
        
        # Fix the count in the header if it's wrong
        content = re.sub(
            r'\*\*Total Use Cases Documented\*\*:\s*\d+',
            f'**Total Use Cases Documented**: {actual_count}',
            content
        )
        
        logger.info(f"Post-processed use-cases.md: found {actual_count} actual use cases")
        return content


    
    def _call_ai(self, prompt: str, doc_name: str, max_tokens: int = 2000, github_url: str = None, repo_path: str = None) -> str:
        """Helper to call AI with consistent settings"""
        
        # Build source citation instruction with BOTH VSCode and GitHub links
        if github_url and repo_path:
            source_citation_instruction = f"""2. Cite file:line for ALL claims using DUAL clickable links (VSCode + GitHub):
   - Provide BOTH links on separate lines for each source citation
   - Line 1 - VSCode: **VSCode: [filename:lines](vscode://file/{repo_path.replace(chr(92), '/')}/path/to/file#L45)**
   - Line 2 - GitHub: **GitHub: [filename:lines]({github_url}/blob/master/path/to/file#L45-L67)**
   - Example format:
     **VSCode: [backend/app.js:45-67](vscode://file/{repo_path.replace(chr(92), '/')}/backend/app.js#L45)**  
     **GitHub: [backend/app.js:45-67]({github_url}/blob/master/backend/app.js#L45-L67)**
   - Always include line numbers: #L45 for VSCode, #L45-L67 for GitHub
   - This allows users to click links in both VSCode and MkDocs web interface"""
        elif github_url:
            source_citation_instruction = f"""2. Cite file:line for ALL claims using clickable GitHub links:
   - Format: **Source: [filename:lines]({github_url}/blob/master/path/to/file#L45-L67)**
   - Example: **Source: [backend/app.js:45-67]({github_url}/blob/master/backend/app.js#L45-L67)**
   - Always include line numbers in the URL fragment (#L45-L67)"""
        else:
            source_citation_instruction = """2. Cite file:line for ALL claims using markdown links:
   - Format: **Source: [filename:lines](/path/to/file)**
   - Example: **Source: [backend/app.js:45-67](/backend/app.js)**"""
        
        system_prompt = f"""You are a technical documentation specialist creating commit-d02da43 quality documentation.

CRITICAL RULES:
1. Only document what exists in the ACTUAL code provided
{source_citation_instruction}
3. Mermaid diagrams must show ACTUAL structure from code
4. Use ACTUAL class/function/variable names from code
5. No generic descriptions, patterns, or assumptions
6. If information not in provided code, state "Not found in codebase"
7. All code examples must be from ACTUAL code provided
8. All API endpoints must be ACTUAL endpoints from routes
9. All commands must be ACTUAL commands from config files
10. NEVER assume this is an "Entity Manager" or any specific system - analyze the ACTUAL code
11. Use case titles, descriptions, and flows must come from ACTUAL code, not templates
12. If you don't see a use case in the code, DON'T invent it

MERMAID DIAGRAM GUIDELINES (CRITICAL - READABLE SIMPLIFIED DIAGRAMS):

FOR FLOWCHARTS/GRAPHS:
- MAXIMUM NODES: 8-10 nodes total per diagram (absolute limit)
- Subgraphs are GOOD for organization but keep them SIMPLE:
  * Maximum 2-3 subgraphs per diagram
  * Maximum 2-4 nodes per subgraph
  * Use clear, short subgraph titles (e.g., "Client Layer", "API Layer", "Data Layer")
- Use CONCISE labels: 1-3 words max (e.g., "React UI", "Auth API", "User DB")
- ALWAYS use TB (Top-Bottom) layout: "graph TB" or "flowchart TB" - NEVER LR
- Keep connections CLEAN: avoid crossing lines, show only essential flows
- If system is complex, create MULTIPLE focused diagrams:
  * Example: "System Overview" (high-level, 6 nodes), "Data Flow" (detailed, 8 nodes), "Auth Flow" (specific, 5 nodes)
- Use different arrow styles for different types of interactions:
  * --> for primary data flow
  * -.-> for optional/secondary flow
  * ==> for important/critical flow
- SIMPLIFY: Remove non-essential components, merge similar items, eliminate redundant connections

FOR SEQUENCE DIAGRAMS:
- Limit to 4-6 participants maximum
- Use clear, short participant names (1-2 words)
- Group related messages with Note over/Note left/Note right for clarity
- Use activation boxes (activate/deactivate) to show when components are processing
- Use descriptive message labels that explain the action
- Keep sequence focused on ONE specific flow (e.g., "User Login Flow", "Data Fetch Flow")

Quality target: Match commit-d02da43 documentation standards.

Write professional, thorough, evidence-based documentation."""
        
        try:
            logger.info(f"  Calling AI for {doc_name} (max_tokens: {max_tokens})...")
            messages = [{"role": "user", "content": [{"text": prompt}]}]
            response = self.bedrock_runtime.converse(
                modelId=self.model_id,
                messages=messages,
                system=[{"text": system_prompt}],
                inferenceConfig={"temperature": 0.4, "maxTokens": max_tokens}
            )
            
            # Track token usage
            if self.token_tracker and 'usage' in response:
                usage = response['usage']
                self.token_tracker.add_usage(
                    input_tokens=usage.get('inputTokens', 0),
                    output_tokens=usage.get('outputTokens', 0)
                )
            
            content = ""
            for block in response['output']['message'].get('content', []):
                if 'text' in block:
                    content += block['text']
            
            logger.info(f"  [OK] AI response received for {doc_name} ({len(content)} chars)")
            return content
        except Exception as e:
            logger.error(f"AI call failed for {doc_name}: {e}")
            return f"# Error\n\nFailed to generate {doc_name}: {e}"
    
    def _detect_github_url(self, repo_path: str) -> str:
        """Detect GitHub/GitLab URL from git remote"""
        try:
            result = subprocess.run(
                ['git', 'config', '--get', 'remote.origin.url'],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                git_url = result.stdout.strip()
                # Convert SSH to HTTPS format
                if git_url.startswith('git@'):
                    # git@github.com:user/repo.git -> https://github.com/user/repo
                    git_url = git_url.replace(':', '/').replace('git@', 'https://').replace('.git', '')
                elif git_url.endswith('.git'):
                    git_url = git_url[:-4]
                return git_url
        except:
            pass
        return None
    
    def _generate_mkdocs_config(self, repo_analysis: Dict) -> str:
        """Generate mkdocs.yml configuration"""
        project_name = os.path.basename(repo_analysis['repo_path'])
        repo_path = repo_analysis['repo_path']
        
        # Detect repository URL for GitHub link
        github_url = self._detect_github_url(repo_path)
        # Convert Windows backslashes to forward slashes for vscode:// URL
        vscode_url = f"vscode://file/{repo_path.replace(chr(92), '/')}"
        
        config = f"""site_name: {project_name} Documentation
nav:
  - Home: index.md
  - Technical Architecture: architecture.md
  - Control Flow Diagrams: control-flow.md
  - Functional Use Cases: use-cases.md
theme:
  name: material
  language: en
docs_dir: content
plugins:
  - search
  - mermaid2
markdown_extensions:
  - admonition
  - toc:
      permalink: true
  - pymdownx.details
  - pymdownx.superfences:
      custom_fences:
        - name: mermaid
          class: mermaid
          format: !!python/name:pymdownx.superfences.fence_code_format
"""

        # Add extra section with repository links - always add both
        config += """
extra:
  repository_links:"""
        config += f"""
    vscode: "{vscode_url}"
"""
        if github_url:
            config += f"""    github: "{github_url}"
"""
        
        return config



class DocumentationValidator:
    """
    Phase 4: Validates documentation quality
    
    Ensures:
    - All claims have source attribution
    - Mermaid diagrams reflect actual structure
    - No invented information
    - JSDoc follows standards
    """
    
    def __init__(self, model_id: str, profile_name: str, region: str, token_tracker: TokenTracker = None):
        self.model_id = model_id
        self.token_tracker = token_tracker or TokenTracker(model_id)
        try:
            session = boto3.Session(profile_name=profile_name, region_name=region)
            self.bedrock_runtime = session.client('bedrock-runtime', config=BEDROCK_CONFIG)
            logger.info("DocumentationValidator initialized with extended timeout (900s)")
        except Exception as e:
            raise ToolExecutionError('bedrock_init', str(e))
        
        self.system_prompt = """You validate documentation for accuracy and source attribution.

Check:
1. Are claims backed by actual code?
2. Are file paths cited?
3. Are Mermaid diagrams based on actual structure?
4. Any invented information?
5. JSDoc quality and completeness

Provide specific validation feedback."""
    
    def validate(self, docs: Dict[str, str], repo_analysis: Dict) -> Dict[str, Any]:
        """Validate generated documentation"""
        logger.info("Validating documentation")
        start_time = time.time()
        
        prompt = f"""Validate this documentation for accuracy and source attribution.

REPOSITORY STRUCTURE:
{repo_analysis['structure']}

GENERATED DOCS:
{json.dumps({k: len(v) for k, v in docs.items()}, indent=2)}

SAMPLE - index.md (first 500 chars):
{docs.get('index.md', '')[:500]}

SAMPLE - architecture.md (first 500 chars):
{docs.get('architecture.md', '')[:500]}

Validate:
1. SOURCE ATTRIBUTION: Are claims cited with file paths?
2. ACCURACY: Does documentation match actual structure?
3. MERMAID DIAGRAMS: Do they reflect actual architecture?
4. COMPLETENESS: Any missing critical information?
5. QUALITY: Professional and clear?

Provide validation report with issues and recommendations."""
        
        messages = [{"role": "user", "content": [{"text": prompt}]}]
        response = self.bedrock_runtime.converse(
            modelId=self.model_id,
            messages=messages,
            system=[{"text": self.system_prompt}],
            inferenceConfig={"temperature": 0.3, "maxTokens": 1500}
        )
        
        validation = ""
        for block in response['output']['message'].get('content', []):
            if 'text' in block:
                validation += block['text']
        
        duration = time.time() - start_time
        
        return {
            'validation_report': validation,
            'metadata': {
                'agent': 'validator',
                'duration': round(duration, 2)
            }
        }


# Orchestrators for each command

class JSDocOrchestrator:
    """Orchestrates JSDoc generation workflow"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        # Create shared token tracker
        self.token_tracker = TokenTracker(model_id)
        self.analyzer = RepositoryAnalyzer(model_id, profile_name, region, self.token_tracker)
        self.jsdoc_gen = JSDocGenerator(model_id, profile_name, region, self.token_tracker)
        logger.info("JSDocOrchestrator initialized")
    
    def generate_jsdoc(self, repo_path: str, output_dir: str, max_files: int = 10000, 
                      resume: bool = True) -> Dict[str, Any]:
        """
        Generate JSDoc for repository iteratively
        
        Args:
            repo_path: Path to repository
            output_dir: Where to save documented files
            max_files: Maximum files to process (default: 10000)
            resume: Resume from previous run if interrupted
        """
        logger.info(f"Starting JSDoc generation for {repo_path}")
        logger.info(f"Max files: {max_files} | Resume: {resume}")
        start_time = time.time()
        
        try:
            # Phase 1: Analyze repository
            logger.info("Phase 1/2: Analyzing repository")
            print("\nPhase 1/2: Analyzing repository structure...")
            repo_analysis = self.analyzer.analyze(repo_path)
            
            js_count = len(repo_analysis['files_by_type'].get('javascript', []))
            ts_count = len(repo_analysis['files_by_type'].get('typescript', []))
            total_code_files = js_count + ts_count
            
            print(f"  Found {js_count} JavaScript files")
            print(f"  Found {ts_count} TypeScript files")
            print(f"  Total: {total_code_files} files")
            print(f"  Will process: {min(total_code_files, max_files)} files")
            print()
            
            # Phase 2: Generate JSDoc iteratively
            logger.info("Phase 2/2: Generating JSDoc (iterative)")
            print("Phase 2/2: Generating JSDoc documentation...")
            print("  Processing files one at a time (this may take a while)")
            print("  Progress saved after each file (safe to interrupt with Ctrl+C)")
            print()
            
            os.makedirs(output_dir, exist_ok=True)
            
            print("  Calling generate_jsdoc_for_files...")
            jsdoc_results = self.jsdoc_gen.generate_jsdoc_for_files(
                repo_analysis, 
                output_dir,
                max_files=max_files,
                resume=resume
            )
            
            print("  Back from generate_jsdoc_for_files")
            duration = time.time() - start_time
            
            print("  Getting token usage summary...")
            token_summary = self.token_tracker.get_summary()
            print("  Token summary retrieved")
            
            print("  Building result dictionary...")
            result = {
                'success': True,
                'files_processed': jsdoc_results['files_processed'],
                'files_skipped': jsdoc_results['files_skipped'],
                'files_failed': jsdoc_results['files_failed'],
                'total_files': jsdoc_results['total_files'],
                'output_dir': output_dir,
                'duration': round(duration, 2),
                'token_usage': token_summary
            }
            
            print("  Returning from generate_jsdoc...")
            
            # Cleanup to prevent hanging
            try:
                if hasattr(self.analyzer, 'bedrock_runtime'):
                    self.analyzer.bedrock_runtime._client_config = None
                if hasattr(self.jsdoc_gen, 'bedrock_runtime'):
                    self.jsdoc_gen.bedrock_runtime._client_config = None
            except:
                pass
            
            return result
            
        except KeyboardInterrupt:
            logger.info("JSDoc generation interrupted by user")
            duration = time.time() - start_time
            return {
                'success': False,
                'error': 'Interrupted by user',
                'partial': True,
                'output_dir': output_dir,
                'duration': round(duration, 2)
            }
        except Exception as e:
            logger.error(f"JSDoc generation failed: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }


class ExternalDocsOrchestrator:
    """Orchestrates external documentation generation workflow"""
    
    def __init__(self, model_id: str, profile_name: str, region: str):
        # Create shared token tracker for all components
        self.token_tracker = TokenTracker(model_id)
        self.analyzer = RepositoryAnalyzer(model_id, profile_name, region, self.token_tracker)
        self.docs_writer = ExternalDocsWriter(model_id, profile_name, region, self.token_tracker)
        self.validator = DocumentationValidator(model_id, profile_name, region, self.token_tracker)
        logger.info("ExternalDocsOrchestrator initialized with token tracking")
    
    def generate_external_docs(self, repo_path: str, output_dir: str, use_cases_config: Optional[str] = None, replace_all: bool = False) -> Dict[str, Any]:
        """
        Generate external documentation
        
        Args:
            repo_path: Path to repository
            output_dir: Where to save documentation
            use_cases_config: Path to use-cases-config.json (optional)
            replace_all: If False (default), skip existing files. If True, replace all files.
        """
        logger.info(f"Starting external docs generation for {repo_path}")
        logger.info(f"Replace mode: {'Replace all files' if replace_all else 'Skip existing files'}")
        start_time = time.time()
        
        # Prepare output directories upfront
        os.makedirs(output_dir, exist_ok=True)
        content_dir = os.path.join(output_dir, 'content')
        os.makedirs(content_dir, exist_ok=True)
        
        try:
            # Phase 1: Analyze repository
            logger.info("Phase 1/5: Analyzing repository")
            repo_analysis = self.analyzer.analyze(repo_path)
            
            # Phase 1.5: Use case discovery (if config provided)
            use_case_discovery_results = None
            if use_cases_config:
                logger.info("Phase 1.5/5: Discovering and validating use cases")
                from agents.use_case_discovery import UseCaseDiscovery, generate_validation_report
                
                # Load config to determine mode
                from agents.template_engine import TemplateEngine
                template_engine = TemplateEngine()
                user_config = template_engine.load_use_cases_config(use_cases_config)
                
                mode = user_config.get('discovery_mode', 'hybrid') if user_config else 'auto'
                discovery = UseCaseDiscovery(mode=mode)
                use_case_discovery_results = discovery.discover(repo_path, use_cases_config, repo_analysis)
                
                # Generate validation report
                validation_report_content = generate_validation_report(use_case_discovery_results)
                logger.info(f"Use case discovery complete: {use_case_discovery_results['validation_summary']}")
            
            # Phase 2: Generate docs (pass discovery results + output config for incremental writing)
            logger.info("Phase 2/5: Generating documentation files")
            docs_results = self.docs_writer.generate_all_docs(
                repo_analysis, 
                use_case_discovery_results,
                output_dir=content_dir,  # Pass content_dir for immediate writing
                replace_all=replace_all
            )
            
            # Phase 2.5: Post-process to fix validation issues
            logger.info("Phase 3/5: Post-processing documentation (fixing validation issues)")
            github_url = self.docs_writer._detect_github_url(repo_path)
            post_processor = DocumentationPostProcessor(repo_path, github_url)
            
            # Process only markdown docs (not mkdocs.yml)
            docs_to_process = {k: v for k, v in docs_results['docs'].items() if k.endswith('.md')}
            processed_docs, fixes_applied = post_processor.process_all_docs(docs_to_process)
            
            # Merge processed docs back
            docs_results['docs'].update(processed_docs)
            
            # Add fixes summary to results
            fixes_summary = post_processor.generate_fixes_summary()
            logger.info(f"Post-processing applied {sum(fixes_applied.values())} fixes")
            
            # Phase 3: Validate
            logger.info("Phase 4/5: Validating documentation")
            validation = self.validator.validate(docs_results['docs'], repo_analysis)
            
            # Phase 5: Save docs (only files that weren't written incrementally + post-processed docs)
            logger.info("Phase 5/5: Saving documentation files")
            
            # Files were already written during Phase 2 if output_dir was passed
            # Only need to re-save post-processed docs
            for doc_name, content in docs_results['docs'].items():
                if doc_name == 'mkdocs.yml':
                    output_file = os.path.join(output_dir, doc_name)
                else:
                    output_file = os.path.join(content_dir, doc_name)
                
                # Re-write to apply post-processing changes
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(content)
            
            # Save validation report (documentation quality)
            with open(os.path.join(output_dir, 'VALIDATION_REPORT.md'), 'w', encoding='utf-8') as f:
                f.write("# Documentation Validation Report\n\n")
                f.write(fixes_summary)
                f.write("\n---\n\n")
                f.write(validation['validation_report'])
            
            # Save use case validation report (if use case discovery was performed)
            if use_case_discovery_results:
                with open(os.path.join(output_dir, 'USE_CASE_VALIDATION_REPORT.md'), 'w', encoding='utf-8') as f:
                    f.write(validation_report_content)
            
            duration = time.time() - start_time
            
            # Get token usage summary and cost
            token_summary = self.token_tracker.get_summary()
            
            # Log token usage
            logger.info(f"📊 Token Usage Summary:")
            logger.info(f"  Total Input Tokens: {token_summary['input_tokens']:,}")
            logger.info(f"  Total Output Tokens: {token_summary['output_tokens']:,}")
            logger.info(f"  Total Tokens: {token_summary['total_tokens']:,}")
            logger.info(f"  Total API Calls: {token_summary['api_calls']}")
            logger.info(f"  💰 Estimated Cost: ${token_summary['estimated_cost_usd']:.4f}")
            
            # Print to console for visibility
            print("\n" + "=" * 80)
            print("📊 TOKEN USAGE & COST SUMMARY")
            print("=" * 80)
            print(f"Total Input Tokens:  {token_summary['input_tokens']:,}")
            print(f"Total Output Tokens: {token_summary['output_tokens']:,}")
            print(f"Total Tokens:        {token_summary['total_tokens']:,}")
            print(f"Total API Calls:     {token_summary['api_calls']}")
            print(f"💰 Estimated Cost:   ${token_summary['estimated_cost_usd']:.4f}")
            print("=" * 80)
            
            return {
                'success': True,
                'docs_generated': len(docs_results['docs']),
                'output_dir': output_dir,
                'validation': validation['validation_report'],
                'duration': round(duration, 2),
                'token_usage': token_summary
            }
            
        except Exception as e:
            logger.error(f"External docs generation failed: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
