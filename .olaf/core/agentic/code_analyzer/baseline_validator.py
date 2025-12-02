#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Baseline Validation - Step 4

Before refactoring, establish baseline:
1. Verify the code builds successfully
2. Run existing tests and record results
3. Save baseline for comparison after refactoring

This ensures we don't break working code.
"""

import json
import subprocess
import sys
import os
from pathlib import Path
from urllib import request as urlrequest
from urllib.error import URLError, HTTPError
import re
from build_runner import BuildRunner
from plugin_system import registry

# Ensure UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')


def save_baseline(baseline_data, output_file):
    """Save baseline results to JSON file."""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(baseline_data, f, indent=2)
        print(f"✅ Baseline saved to: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Failed to save baseline: {e}")
        return False


def main():
    """Main entry point."""
    script_dir = Path(__file__).parent
    structure_file = script_dir / "refactoring_output" / "step3_code_structure.json"
    
    if not structure_file.exists():
        print(f"Error: {structure_file} does not exist")
        print("Please run Step 3 (code structure extraction) first")
        sys.exit(1)
    
    with open(structure_file, 'r') as f:
        structure = json.load(f)
    
    language = structure.get('language', 'unknown')
    source_file = Path(structure['file'])
    source_dir = source_file.parent
    
    print(f"\n{'='*80}")
    print(f"STEP 4: BASELINE VALIDATION")
    print(f"{'='*80}")
    print(f"Language: {language}")
    print(f"Source Directory: {source_dir}")
    print(f"{'='*80}\n")
    
    baseline = {
        'language': language,
        'source_file': str(source_file),
        'source_dir': str(source_dir),
        'build': {},
        'tests': {},
        'timestamp': None
    }
    
    # Helper: collect project markers for LLM
    def collect_markers(root: Path, lang: str) -> dict:
        markers = {
            'language': lang,
            'root': str(root),
            'files': [],
            'scripts': {}
        }
        # Common marker files
        common = [
            'package.json', 'tsconfig.json', 'pom.xml', 'build.gradle', 'build.gradle.kts',
            'go.mod', 'pyproject.toml', 'requirements.txt', 'Cargo.toml', 'Makefile'
        ]
        for name in common:
            p = root / name
            if p.exists():
                markers['files'].append(name)
                if name == 'package.json':
                    try:
                        pkg = json.loads(p.read_text(encoding='utf-8'))
                        scripts = pkg.get('scripts', {})
                        # only include a few likely ones
                        for k in ['build', 'compile', 'test', 'lint']:
                            if k in scripts:
                                markers['scripts'][k] = scripts[k]
                    except Exception:
                        pass
        return markers

    # Helper: call LLM API to propose build/test plan
    def llm_propose_plan(markers: dict) -> dict | None:
        # First try explicit plan endpoint if provided
        api_url = os.environ.get('BASELINE_LLM_API', '')
        if not api_url:
            api_url = 'http://localhost:3000/baseline/plan'
        plan_payload = json.dumps({
            'context': markers,
            'constraints': {
                'non_interactive': True,
                'no_publish': True,
                'timeout_seconds': 600
            },
            'output_schema': {
                'pre': [{'cmd': [], 'cwd': ''}],
                'build': [{'cmd': [], 'cwd': ''}],
                'test': [{'cmd': [], 'cwd': ''}]
            }
        }).encode('utf-8')
        req = urlrequest.Request(api_url, data=plan_payload, headers={'Content-Type': 'application/json'})
        try:
            with urlrequest.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode('utf-8'))
                if isinstance(data, dict) and 'build' in data:
                    print(f"LLM plan endpoint used: {api_url}")
                    return data
        except Exception:
            pass
        # Fallback to /chat endpoint (EXACTLY like Step 5 transport)
        try:
            # Build the message text (same instruction, but sent as 'message')
            msg = (
                "You are a CI assistant. Produce a JSON plan to build and test this project.\n"
                "Return ONLY JSON with keys pre, build, test (arrays). Each item must have 'cmd' (array of strings) and 'cwd' (absolute path).\n"
                "TEST POLICY: Prefer running unit tests headlessly (e.g., `npm run test:unit`). Avoid generic `npm run test` if it chains lint or integration harness. Do NOT include lint steps in the test phase.\n"
                f"Context: {json.dumps(markers)}\n"
                "Example: {\"pre\":[{\"cmd\":[\"npm\",\"ci\"],\"cwd\":\"C:/path\"}],"
                "\"build\":[{\"cmd\":[\"npm\",\"run\",\"compile\"],\"cwd\":\"C:/path\"}],"
                "\"test\":[{\"cmd\":[\"npm\",\"run\",\"test:unit\"],\"cwd\":\"C:/path\"}]}\n"
            )
            body = {
                'message': msg,
                'vendor': 'copilot',
                'family': 'claude-sonnet-4.5'
            }
            # Use PowerShell Invoke-RestMethod as in Step 5 to avoid encoding issues
            ps_cmd = (
                "$ErrorActionPreference='Stop';" 
                "$b = '" + json.dumps(body).replace("'", "''") + "';"
                "$resp = Invoke-RestMethod -Uri 'http://localhost:3000/chat' -Method Post -ContentType 'application/json; charset=utf-8' -Body $b;"
                "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8;"
                "$resp | ConvertTo-Json -Depth 5"
            )
            result = subprocess.run(
                ["powershell.exe", "-Command", ps_cmd],
                capture_output=True,
                text=False,
                timeout=20
            )
            if result.returncode == 0:
                raw = json.loads(result.stdout.decode('utf-8', errors='replace') or '{}')
                text = raw.get('response') if isinstance(raw, dict) else None
                if text:
                    # Try direct JSON first
                    try:
                        plan = json.loads(text)
                        if isinstance(plan, dict) and 'build' in plan:
                            print("LLM chat endpoint used: http://localhost:3000/chat (direct JSON)")
                            return plan
                    except Exception:
                        pass
                    # Try fenced ```json ... ``` block
                    try:
                        lower = text.lower()
                        if '```json' in lower:
                            start = lower.index('```json') + len('```json')
                            end = lower.find('```', start)
                            if end != -1:
                                block = text[start:end].strip()
                                plan = json.loads(block)
                                if isinstance(plan, dict) and 'build' in plan:
                                    print("LLM chat endpoint used: http://localhost:3000/chat (json fence)")
                                    return plan
                    except Exception:
                        pass
                    # Try extracting first balanced JSON object
                    try:
                        s = text
                        i = s.find('{')
                        if i != -1:
                            depth = 0
                            for j in range(i, len(s)):
                                if s[j] == '{':
                                    depth += 1
                                elif s[j] == '}':
                                    depth -= 1
                                    if depth == 0:
                                        candidate = s[i:j+1]
                                        plan = json.loads(candidate)
                                        if isinstance(plan, dict) and 'build' in plan:
                                            print("LLM chat endpoint used: http://localhost:3000/chat (balanced json)")
                                            return plan
                                        break
                    except Exception:
                        pass
        except Exception:
            return None
        return None

    # Helper: execute a phase of commands
    def run_phase(phase_name: str, items: list[dict], workdir: Path) -> dict:
        outputs = []
        for item in items or []:
            cmd = item.get('cmd') or []
            cwd = Path(item.get('cwd') or workdir)
            if not cmd:
                continue
            # Map npm/npx on Windows
            try:
                import sys as _sys
                if _sys.platform == 'win32' and cmd:
                    first = str(cmd[0]).lower()
                    if first == 'npm':
                        cmd = ['npm.cmd'] + list(cmd[1:])
                    elif first == 'npx':
                        cmd = ['npx.cmd'] + list(cmd[1:])
            except Exception:
                pass
            # Basic safety: deny destructive commands
            dangerous = {'rm', 'del', 'rmdir', 'mkfs', 'format', 'shutdown'}
            if any((str(x).lower() in dangerous) for x in cmd[:1]):
                outputs.append({
                    'cmd': cmd,
                    'cwd': str(cwd),
                    'returncode': -1,
                    'stderr': 'Command blocked by safety policy'
                })
                break
            try:
                res = subprocess.run(
                    cmd,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace',
                    timeout=600
                )
                outputs.append({
                    'cmd': cmd,
                    'cwd': str(cwd),
                    'returncode': res.returncode,
                    'stdout': res.stdout[:2000],
                    'stderr': res.stderr[:2000]
                })
                if res.returncode != 0:
                    break
            except FileNotFoundError:
                outputs.append({'cmd': cmd, 'cwd': str(cwd), 'returncode': -1, 'stderr': f'Command not found: {cmd[0]}'})
                break
            except subprocess.TimeoutExpired:
                outputs.append({'cmd': cmd, 'cwd': str(cwd), 'returncode': -1, 'stderr': 'Command timed out'})
                break
        return {
            'phase': phase_name,
            'steps': outputs,
            'success': bool(outputs) and outputs[-1].get('returncode', 0) == 0
        }

    # Helper: parse basic mocha-like output counts
    def parse_test_counts(steps: list[dict]) -> tuple[int, int, int]:
        passed = failed = pending = 0
        buf = []
        for st in steps or []:
            if st.get('stdout'):
                buf.append(st['stdout'])
            if st.get('stderr'):
                buf.append(st['stderr'])
        text = '\n'.join(buf)
        try:
            m = re.findall(r"(\d+)\s+passing", text)
            if m:
                passed = max(passed, int(m[-1]))
            m = re.findall(r"(\d+)\s+failing", text)
            if m:
                failed = max(failed, int(m[-1]))
            m = re.findall(r"(\d+)\s+pending", text)
            if m:
                pending = max(pending, int(m[-1]))
        except Exception:
            pass
        return passed, failed, pending

    # Step 1: Verify build (LLM-guided first, then fallback)
    print("\n" + "="*80)
    print("PHASE 1: BUILD VERIFICATION")
    print("="*80 + "\n")

    build_runner = BuildRunner(language, source_dir)

    # Try LLM plan first (explicit)
    print("🤖 Requesting build/test plan from LLM service (if available)...")
    markers = collect_markers(build_runner.build_dir, language)
    llm_plan = llm_propose_plan(markers)
    force_llm = os.environ.get('BASELINE_FORCE_LLM', '0') == '1'
    build_result = None
    if llm_plan and 'build' in llm_plan:
        print("🤖 Using LLM-proposed build plan")
        # optional pre
        if 'pre' in llm_plan and llm_plan['pre']:
            pre_res = run_phase('pre', llm_plan['pre'], build_runner.build_dir)
            # Log pre execution details
            psteps = pre_res.get('steps', []) or []
            if psteps:
                print("\n--- Pre Execution Details ---")
                for idx, st in enumerate(psteps, 1):
                    cmd_str = ' '.join(str(c) for c in st.get('cmd', []))
                    print(f"\n[{idx}] cwd: {st.get('cwd','')}\n    cmd: {cmd_str}\n    returncode: {st.get('returncode')}")
                    out = st.get('stdout') or ''
                    err = st.get('stderr') or ''
                    if out:
                        print("-- stdout --")
                        print(out)
                    if err:
                        print("-- stderr --")
                        print(err)
                print("--- End Pre Execution Details ---\n")
            if not pre_res['success']:
                print("⚠️  Pre-steps failed, falling back to default build")
                build_result = build_runner.run_build()
            else:
                bres = run_phase('build', llm_plan['build'], build_runner.build_dir)
                # Log build execution details
                bsteps = bres.get('steps', []) or []
                if bsteps:
                    print("\n--- Build Execution Details ---")
                    for idx, st in enumerate(bsteps, 1):
                        cmd_str = ' '.join(str(c) for c in st.get('cmd', []))
                        print(f"\n[{idx}] cwd: {st.get('cwd','')}\n    cmd: {cmd_str}\n    returncode: {st.get('returncode')}")
                        out = st.get('stdout') or ''
                        err = st.get('stderr') or ''
                        if out:
                            print("-- stdout --")
                            print(out)
                        if err:
                            print("-- stderr --")
                            print(err)
                    print("--- End Build Execution Details ---\n")
                if bres['success']:
                    print("✅ LLM build succeeded!")
                    build_result = {"success": True, "errors": [], "output": json.dumps(bres)[:1000]}
                else:
                    print("⚠️  LLM build failed, falling back to default build")
                    build_result = build_runner.run_build()
        else:
            bres = run_phase('build', llm_plan['build'], build_runner.build_dir)
            # Log build execution details
            bsteps = bres.get('steps', []) or []
            if bsteps:
                print("\n--- Build Execution Details ---")
                for idx, st in enumerate(bsteps, 1):
                    cmd_str = ' '.join(str(c) for c in st.get('cmd', []))
                    print(f"\n[{idx}] cwd: {st.get('cwd','')}\n    cmd: {cmd_str}\n    returncode: {st.get('returncode')}")
                    out = st.get('stdout') or ''
                    err = st.get('stderr') or ''
                    if out:
                        print("-- stdout --")
                        print(out)
                    if err:
                        print("-- stderr --")
                        print(err)
                print("--- End Build Execution Details ---\n")
            if bres['success']:
                print("✅ LLM build succeeded!")
                build_result = {"success": True, "errors": [], "output": json.dumps(bres)[:1000]}
            else:
                print("⚠️  LLM build failed, falling back to default build")
                build_result = build_runner.run_build()
    else:
        # No LLM plan available
        if force_llm:
            print("❌ LLM plan required (BASELINE_FORCE_LLM=1) but not available or invalid")
            baseline['build'] = {
                'success': False,
                'errors': [
                    'LLM plan missing or invalid. Ensure BASELINE_LLM_API is set and service returns {pre?, build[], test?}.'
                ],
                'output': ''
            }
            baseline_file = script_dir / "refactoring_output" / "baseline.json"
            save_baseline(baseline, baseline_file)
            sys.exit(1)
        build_result = build_runner.run_build()
    
    baseline['build'] = {
        'success': build_result['success'],
        'errors': build_result.get('errors', []),
        'output': build_result.get('output', '')[:1000]  # First 1000 chars
    }
    
    if not build_result['success']:
        print("\n" + "="*80)
        print("❌ BASELINE BUILD FAILED")
        print("="*80)
        print("\nThe code does not build in its current state.")
        print("Refactoring cannot proceed - fix build errors first.\n")
        
        # Save failed baseline
        baseline_file = script_dir / "refactoring_output" / "baseline.json"
        save_baseline(baseline, baseline_file)
        
        sys.exit(1)
    
    print("\n✅ Baseline build successful!")
    
    # Step 2: Run existing tests (LLM plan if provided, else plugin)
    print("\n" + "="*80)
    print("PHASE 2: TEST BASELINE")
    print("="*80 + "\n")
    try:
        if llm_plan and 'test' in llm_plan and llm_plan['test']:
            # Force unit tests if LLM returned generic npm test
            try:
                for step in llm_plan['test']:
                    cmd = step.get('cmd') or []
                    if len(cmd) >= 3 and str(cmd[0]).lower() == 'npm' and str(cmd[1]) == 'run' and str(cmd[2]) == 'test':
                        step['cmd'][2] = 'test:unit'
                        print("ℹ️  Rewrote test command to 'npm run test:unit' for headless stability")
            except Exception:
                pass
            print("🤖 Using LLM-proposed test plan")
            tres = run_phase('test', llm_plan['test'], build_runner.build_dir)
            # Print executed test steps and outputs for visibility
            steps = tres.get('steps', []) or []
            if steps:
                print("\n--- Test Execution Details ---")
                for idx, st in enumerate(steps, 1):
                    cmd_str = ' '.join(str(c) for c in st.get('cmd', []))
                    print(f"\n[{idx}] cwd: {st.get('cwd','')}\n    cmd: {cmd_str}\n    returncode: {st.get('returncode')}")
                    out = st.get('stdout') or ''
                    err = st.get('stderr') or ''
                    if out:
                        print("-- stdout --")
                        print(out)
                    if err:
                        print("-- stderr --")
                        print(err)
                print("--- End Test Execution Details ---\n")
            p,f,pend = parse_test_counts(steps)
            total = (p + f) if (p or f) else (0 if tres['success'] else 1)
            baseline['tests'] = {
                'success': tres['success'],
                'test_count': total,
                'passed': p if (p or f) else (0 if not tres['success'] else total),
                'failed': f if (p or f) else (0 if tres['success'] else 1),
                'output': json.dumps(tres)[:2000]
            }
        else:
            # If no LLM test plan, run a sane default for JS/TS so tests visibly run
            if language in ['typescript', 'javascript']:
                print("ℹ️  No LLM test plan provided. Running default: npm run test:unit")
                default_steps = [{'cmd': ['npm', 'run', 'test:unit'], 'cwd': str(build_runner.build_dir)}]
                tres = run_phase('test', default_steps, build_runner.build_dir)
                # Print execution details
                steps = tres.get('steps', []) or []
                if steps:
                    print("\n--- Test Execution Details ---")
                    for idx, st in enumerate(steps, 1):
                        cmd_str = ' '.join(str(c) for c in st.get('cmd', []))
                        print(f"\n[{idx}] cwd: {st.get('cwd','')}\n    cmd: {cmd_str}\n    returncode: {st.get('returncode')}")
                        out = st.get('stdout') or ''
                        err = st.get('stderr') or ''
                        if out:
                            print("-- stdout --")
                            print(out)
                        if err:
                            print("-- stderr --")
                            print(err)
                    print("--- End Test Execution Details ---\n")
                p,f,pend = parse_test_counts(steps)
                total = (p + f) if (p or f) else (0 if tres['success'] else 1)
                baseline['tests'] = {
                    'success': tres['success'],
                    'test_count': total,
                    'passed': p if (p or f) else (0 if not tres['success'] else total),
                    'failed': f if (p or f) else (0 if tres['success'] else 1),
                    'output': json.dumps(tres)[:2000]
                }
            else:
                # Use plugin-based test runner (language-agnostic)
                project_root = str(build_runner.build_dir)
                tr_result = registry.run(
                    "test-runner",
                    affected_files=[str(source_file)],
                    project_root=project_root,
                    run_tests=True,
                    generate_missing=False
                )
                if tr_result.success:
                    data = tr_result.data or {}
                    test_count = len(data.get('existing_tests', []))
                    baseline['tests'] = {
                        'success': True,
                        'test_count': test_count,
                        'passed': test_count,
                        'failed': 0,
                        'output': ('' if not data else str({k: v for k, v in data.items() if k != 'generated_tests'}))[:2000]
                    }
                else:
                    baseline['tests'] = {
                        'success': False,
                        'test_count': 0,
                        'passed': 0,
                        'failed': 0,
                        'output': ('; '.join(tr_result.errors))[:2000] if tr_result.errors else ''
                    }
    except Exception as e:
        baseline['tests'] = {
            'success': False,
            'test_count': 0,
            'passed': 0,
            'failed': 0,
            'output': f'Test phase error: {e}'[:2000]
        }
    
    # Add timestamp
    from datetime import datetime
    baseline['timestamp'] = datetime.now().isoformat()
    
    # Save baseline
    baseline_file = script_dir / "refactoring_output" / "baseline.json"
    if not save_baseline(baseline, baseline_file):
        sys.exit(1)
    
    # Print summary
    print("\n" + "="*80)
    print("BASELINE SUMMARY")
    print("="*80)
    print(f"Build: {'✅ PASS' if baseline['build']['success'] else '❌ FAIL'}")
    print(f"Tests: {baseline['tests']['passed']}/{baseline['tests']['test_count']} passed")
    
    if baseline['tests']['failed'] > 0:
        print(f"       {baseline['tests']['failed']} tests failing (baseline)")
    
    print(f"\nBaseline saved to: {baseline_file}")
    print("\n" + "="*80)
    
    # Decision: proceed or not
    if not baseline['build']['success']:
        print("\n❌ Cannot proceed - build is broken")
        sys.exit(1)
    
    if baseline['tests']['test_count'] == 0:
        print("\n⚠️  WARNING: No tests found in baseline")
        print("Refactoring will proceed, but there's no test safety net")
    
    print("\n✅ Baseline established - ready for refactoring!")
    print("Next step: Step 4 - LLM generates refactoring plan\n")
    
    sys.exit(0)


if __name__ == "__main__":
    main()
