#!/usr/bin/env python3
"""
Comprehensive Onboarding Guides Generator

Generates 4 stakeholder-specific onboarding guides:
1. DEVELOPER-GUIDE.md - Build, test, languages, practices
2. ARCHITECTURE.md - Patterns, layers, frameworks
3. DOMAIN-GUIDE.md - Business domain, docs, terminology
4. KNOWLEDGE-MAP.md - Code ownership template

Key Design Principles:
- COMPREHENSIVE: Detects ALL languages (Go, Python, Java, JS/TS, etc.)
- CONCISE OUTPUT: Token-efficient markdown (no bloat)
- DIRECT GENERATION: Creates MD files, not JSON
- FACT-BASED: Only documents what exists in code
"""

import os
import json
import re
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Tuple, Optional
from collections import defaultdict

class RepositoryAnalyzer:
    """Comprehensive repository analyzer - detects everything"""
    
    LANGUAGE_EXTENSIONS = {
        'Go': ['.go'],
        'Python': ['.py', '.pyx', '.pyi'],
        'Java': ['.java'],
        'Kotlin': ['.kt', '.kts'],
        'Scala': ['.scala', '.sc'],
        'JavaScript': ['.js', '.mjs', '.cjs'],
        'TypeScript': ['.ts', '.tsx'],
        'C#': ['.cs'],
        'C': ['.c', '.h'],
        'C++': ['.cpp', '.cc', '.cxx', '.hpp', '.hh', '.hxx'],
        'Rust': ['.rs'],
        'PHP': ['.php'],
        'Ruby': ['.rb'],
        'Shell': ['.sh', '.bash', '.zsh', '.ps1'],
        'SQL': ['.sql'],
    }
    
    EXCLUDE_DIRS = {
        '.git', 'node_modules', 'vendor', '__pycache__', 'venv', '.venv',
        'dist', 'build', 'target', 'bin', 'obj', '.next', '.cache',
        'coverage', 'tmp', 'logs', '.idea', '.vscode', 'site', '_site'
    }
    
    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()
        self.files_by_language: Dict[str, List[Path]] = defaultdict(list)
        self.all_files: List[Path] = []
        self.config_files: Dict[str, List[str]] = {}
        
    def analyze(self) -> Dict:
        """Run comprehensive analysis"""
        print("[*] Scanning repository structure...")
        self._scan_files()
        
        print("[*] Analyzing languages and frameworks...")
        languages = self._analyze_languages()
        
        print("[*] Detecting build tools and frameworks...")
        build_info = self._detect_build_tools()
        
        print("[*] Analyzing test setup...")
        test_info = self._analyze_tests()
        
        print("[*] Mapping directory structure...")
        structure = self._analyze_structure()
        
        print("[*] Scanning documentation...")
        docs = self._scan_documentation()
        
        print("[*] Detecting dependencies...")
        deps = self._extract_dependencies()
        
        return {
            'languages': languages,
            'build_info': build_info,
            'test_info': test_info,
            'structure': structure,
            'documentation': docs,
            'dependencies': deps,
            'stats': {
                'total_files': len(self.all_files),
                'total_loc': self._count_total_loc()
            }
        }
    
    def _scan_files(self):
        """Scan all files and categorize by language"""
        for root, dirs, files in os.walk(self.repo_path):
            # Exclude directories BUT keep .olaf (it contains code)
            dirs[:] = [
                d for d in dirs 
                if d not in self.EXCLUDE_DIRS and (
                    not d.startswith('.') or d == '.olaf'
                )
            ]
            
            for file in files:
                file_path = Path(root) / file
                rel_path = file_path.relative_to(self.repo_path)
                self.all_files.append(rel_path)
                
                # Categorize by language
                ext = file_path.suffix.lower()
                for lang, extensions in self.LANGUAGE_EXTENSIONS.items():
                    if ext in extensions:
                        self.files_by_language[lang].append(rel_path)
                        break
    
    def _analyze_languages(self) -> List[Dict]:
        """Analyze all detected languages with versions"""
        results = []
        
        for lang, files in sorted(self.files_by_language.items(), key=lambda x: len(x[1]), reverse=True):
            if not files:
                continue
                
            version = self._detect_language_version(lang)
            loc = self._count_loc_for_files(files)
            entry_points = self._find_entry_points(lang, files)
            
            results.append({
                'name': lang,
                'file_count': len(files),
                'loc': loc,
                'version': version,
                'entry_points': entry_points,
                'percentage': round(loc / max(self._count_total_loc(), 1) * 100, 1)
            })
        
        return results
    
    def _detect_language_version(self, lang: str) -> str:
        """Detect language version from config files"""
        
        if lang == 'Go':
            # Search for any go.mod file in the repo (might be in subdirectory)
            go_mods = list(self.repo_path.rglob('go.mod'))
            if go_mods:
                try:
                    content = go_mods[0].read_text(encoding='utf-8')
                    match = re.search(r'go (\d+\.\d+)', content)
                    if match:
                        return match.group(1)
                except:
                    pass
        
        elif lang == 'Python':
            # Check pyproject.toml
            pyproject = self.repo_path / 'pyproject.toml'
            if pyproject.exists():
                try:
                    content = pyproject.read_text(encoding='utf-8')
                    match = re.search(r'requires-python\s*=\s*["\']>=?(\d+\.\d+)', content)
                    if match:
                        return match.group(1)
                except:
                    pass
            
            # Check runtime.txt or .python-version
            for file in ['.python-version', 'runtime.txt']:
                path = self.repo_path / file
                if path.exists():
                    try:
                        version = path.read_text().strip()
                        if re.match(r'\d+\.\d+', version):
                            return version
                    except:
                        pass
        
        elif lang == 'Java':
            pom_xml = self.repo_path / 'pom.xml'
            if pom_xml.exists():
                try:
                    content = pom_xml.read_text(encoding='utf-8')
                    # Try maven.compiler.source
                    match = re.search(r'<maven\.compiler\.source>(\d+)</maven\.compiler\.source>', content)
                    if match:
                        return match.group(1)
                    # Try java.version property
                    match = re.search(r'<java\.version>(\d+)</java\.version>', content)
                    if match:
                        return match.group(1)
                except:
                    pass
            
            # Check build.gradle
            for gradle_file in ['build.gradle', 'build.gradle.kts']:
                gradle_path = self.repo_path / gradle_file
                if gradle_path.exists():
                    try:
                        content = gradle_path.read_text(encoding='utf-8')
                        match = re.search(r'sourceCompatibility\s*=\s*["\']?(\d+)', content)
                        if match:
                            return match.group(1)
                    except:
                        pass
        
        elif lang in ['JavaScript', 'TypeScript']:
            # Search for package.json (might be in subdirectory for monorepos)
            package_jsons = list(self.repo_path.rglob('package.json'))
            package_json = package_jsons[0] if package_jsons else None
            
            if package_json:
                try:
                    data = json.loads(package_json.read_text(encoding='utf-8'))
                    node_version = data.get('engines', {}).get('node', '')
                    if node_version:
                        # Clean version (remove ^, ~, >=)
                        cleaned = re.sub(r'[\^~>=]+', '', node_version)
                        match = re.search(r'(\d+\.\d+)', cleaned)
                        if match:
                            return f"Node {match.group(1)}"
                    
                    # Check for TypeScript version
                    if lang == 'TypeScript':
                        dev_deps = data.get('devDependencies', {})
                        ts_version = dev_deps.get('typescript', '')
                        if ts_version:
                            cleaned = re.sub(r'[\^~>=]+', '', ts_version)
                            match = re.search(r'(\d+\.\d+)', cleaned)
                            if match:
                                return match.group(1)
                except:
                    pass
        
        return "Not specified"
    
    def _find_entry_points(self, lang: str, files: List[Path]) -> List[str]:
        """Find entry points for a language"""
        entry_points = []
        
        if lang == 'Go':
            # Look for main.go files and main packages
            for file in files:
                if file.name == 'main.go':
                    entry_points.append(str(file))
            
            # Also check go.mod for module name (often indicates CLI tool)
            go_mod = self.repo_path / 'go.mod'
            if go_mod.exists() and not entry_points:
                try:
                    content = go_mod.read_text(encoding='utf-8')
                    match = re.search(r'module\s+([^\s]+)', content)
                    if match:
                        entry_points.append(f"Go module: {match.group(1)}")
                except:
                    pass
        
        elif lang == 'Python':
            # Look for __main__.py, cli.py, main.py, or scripts with shebang
            for file in files:
                if file.name in ['__main__.py', 'main.py', 'cli.py', 'app.py']:
                    entry_points.append(str(file))
                elif self._is_executable_script(self.repo_path / file):
                    entry_points.append(str(file))
        
        elif lang == 'Java':
            # Look for main methods (simplified - check filenames)
            for file in files:
                if 'Application.java' in file.name or 'Main.java' in file.name:
                    entry_points.append(str(file))
        
        elif lang in ['JavaScript', 'TypeScript']:
            # Check package.json main/bin fields
            package_json = self.repo_path / 'package.json'
            if package_json.exists():
                try:
                    data = json.loads(package_json.read_text(encoding='utf-8'))
                    if 'main' in data:
                        entry_points.append(data['main'])
                    if 'bin' in data:
                        if isinstance(data['bin'], dict):
                            entry_points.extend(data['bin'].values())
                        else:
                            entry_points.append(data['bin'])
                except:
                    pass
        
        return entry_points[:5]  # Limit to 5
    
    def _is_executable_script(self, file_path: Path) -> bool:
        """Check if Python file is executable script"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                first_line = f.readline()
                if first_line.startswith('#!') and 'python' in first_line:
                    return True
        except:
            pass
        return False
    
    def _count_loc_for_files(self, files: List[Path]) -> int:
        """Count lines of code for file list"""
        total = 0
        for file in files:
            try:
                with open(self.repo_path / file, 'r', encoding='utf-8', errors='ignore') as f:
                    total += len(f.readlines())
            except:
                pass
        return total
    
    def _count_total_loc(self) -> int:
        """Count total LOC across all files"""
        total = 0
        for files in self.files_by_language.values():
            total += self._count_loc_for_files(files)
        return total if total > 0 else 1
    
    def _detect_build_tools(self) -> Dict:
        """Detect build tools and frameworks"""
        build_info = {
            'tools': [],
            'frameworks': []
        }
        
        # Go
        if (self.repo_path / 'go.mod').exists():
            build_info['tools'].append({'name': 'Go Modules', 'config': 'go.mod'})
        
        # Python
        for file in ['setup.py', 'pyproject.toml', 'requirements.txt', 'Pipfile']:
            if (self.repo_path / file).exists():
                build_info['tools'].append({'name': 'Python Packaging', 'config': file})
                break
        
        # Java
        if (self.repo_path / 'pom.xml').exists():
            build_info['tools'].append({'name': 'Maven', 'config': 'pom.xml'})
            build_info['frameworks'].extend(self._detect_java_frameworks('pom.xml'))
        
        for gradle_file in ['build.gradle', 'build.gradle.kts']:
            if (self.repo_path / gradle_file).exists():
                build_info['tools'].append({'name': 'Gradle', 'config': gradle_file})
                break
        
        # Node.js
        if (self.repo_path / 'package.json').exists():
            build_info['tools'].append({'name': 'npm/yarn', 'config': 'package.json'})
            build_info['frameworks'].extend(self._detect_js_frameworks())
            
            # Check for webpack
            for webpack_file in ['webpack.config.js', 'webpack.config.ts']:
                if (self.repo_path / webpack_file).exists():
                    build_info['tools'].append({'name': 'Webpack', 'config': webpack_file})
                    break
            
            # Check for VS Code extension
            try:
                pkg_data = json.loads((self.repo_path / 'package.json').read_text(encoding='utf-8'))
                if 'engines' in pkg_data and 'vscode' in pkg_data.get('engines', {}):
                    vscode_version = pkg_data['engines']['vscode']
                    build_info['frameworks'].append({'name': 'VS Code Extension', 'version': vscode_version})
            except:
                pass
        
        # Rust
        if (self.repo_path / 'Cargo.toml').exists():
            build_info['tools'].append({'name': 'Cargo', 'config': 'Cargo.toml'})
        
        # .NET
        for pattern in ['*.csproj', '*.sln']:
            matches = list(self.repo_path.glob(pattern))
            if matches:
                build_info['tools'].append({'name': '.NET', 'config': matches[0].name})
                break
        
        return build_info
    
    def _detect_java_frameworks(self, pom_path: str) -> List[Dict]:
        """Detect Java frameworks from pom.xml"""
        frameworks = []
        try:
            content = (self.repo_path / pom_path).read_text(encoding='utf-8')
            
            # Spring Boot
            if 'spring-boot-starter' in content:
                match = re.search(r'<spring-boot\.version>([^<]+)</spring-boot\.version>', content)
                version = match.group(1) if match else "version not specified"
                frameworks.append({'name': 'Spring Boot', 'version': version})
            
            # Quarkus
            if 'quarkus' in content:
                frameworks.append({'name': 'Quarkus', 'version': 'detected'})
            
            # Micronaut
            if 'micronaut' in content:
                frameworks.append({'name': 'Micronaut', 'version': 'detected'})
        except:
            pass
        
        return frameworks
    
    def _detect_js_frameworks(self) -> List[Dict]:
        """Detect JavaScript/TypeScript frameworks"""
        frameworks = []
        try:
            package_json = self.repo_path / 'package.json'
            data = json.loads(package_json.read_text(encoding='utf-8'))
            deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
            
            framework_map = {
                'react': 'React',
                'vue': 'Vue.js',
                'angular': 'Angular',
                'next': 'Next.js',
                'express': 'Express',
                'nestjs': 'NestJS',
                'svelte': 'Svelte',
                'vite': 'Vite'
            }
            
            for dep, name in framework_map.items():
                for key in deps:
                    if dep in key.lower():
                        version = deps.get(key, 'detected')
                        # Clean up version strings
                        if version.startswith('^') or version.startswith('~'):
                            version = version[1:]
                        frameworks.append({'name': name, 'version': version})
                        break
        except:
            pass
        
        return frameworks
    
    def _analyze_tests(self) -> Dict:
        """Analyze test setup"""
        test_info = {
            'frameworks': [],
            'test_files': 0,
            'test_directories': []
        }
        
        # Find test directories
        test_dirs = []
        for root, dirs, files in os.walk(self.repo_path):
            for dir_name in dirs:
                if 'test' in dir_name.lower() and dir_name not in self.EXCLUDE_DIRS:
                    rel_path = Path(root) / dir_name
                    test_dirs.append(str(rel_path.relative_to(self.repo_path)))
        
        test_info['test_directories'] = test_dirs[:5]
        
        # Count test files
        test_patterns = ['test_*.py', '*_test.go', '*Test.java', '*.test.ts', '*.spec.ts']
        for pattern in test_patterns:
            test_info['test_files'] += len(list(self.repo_path.rglob(pattern)))
        
        # Detect test frameworks
        frameworks_detected = set()
        
        # Python: pytest, unittest
        for file in self.files_by_language.get('Python', []):
            try:
                content = (self.repo_path / file).read_text(encoding='utf-8', errors='ignore')
                if 'import pytest' in content or 'from pytest' in content:
                    frameworks_detected.add('pytest')
                if 'import unittest' in content:
                    frameworks_detected.add('unittest')
            except:
                pass
        
        # Go: testing package
        if 'Go' in self.files_by_language:
            frameworks_detected.add('Go testing')
        
        # Java: JUnit
        for file in self.files_by_language.get('Java', []):
            if 'test' in str(file).lower():
                frameworks_detected.add('JUnit (assumed)')
                break
        
        # JavaScript/TypeScript: Jest, Mocha, Vitest, Chai
        if (self.repo_path / 'package.json').exists():
            try:
                data = json.loads((self.repo_path / 'package.json').read_text(encoding='utf-8'))
                deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                if 'jest' in deps or '@types/jest' in deps:
                    frameworks_detected.add('Jest')
                if 'mocha' in deps or '@types/mocha' in deps:
                    frameworks_detected.add('Mocha')
                if 'vitest' in deps:
                    frameworks_detected.add('Vitest')
                if 'chai' in deps:
                    frameworks_detected.add('Chai')
                if '@vscode/test-electron' in deps:
                    frameworks_detected.add('VS Code Test')
            except:
                pass
        
        test_info['frameworks'] = list(frameworks_detected)
        return test_info
    
    def _analyze_structure(self) -> Dict:
        """Analyze directory structure"""
        structure = {
            'type': 'single-project',
            'layers': [],
            'key_directories': []
        }
        
        # Check for monorepo (including .olaf structure)
        monorepo_indicators = ['packages', 'apps', 'libs', 'services', '.olaf']
        for indicator in monorepo_indicators:
            path = self.repo_path / indicator
            if path.exists() and path.is_dir():
                subdirs = [d for d in path.iterdir() if d.is_dir() and not d.name.startswith('.')]
                if len(subdirs) > 1:
                    structure['type'] = 'monorepo'
                    structure['monorepo_root'] = indicator
                    break
        
        # Identify common architectural layers
        layer_patterns = {
            'src': 'Source code',
            'lib': 'Libraries',
            'cmd': 'Commands/CLI',
            'commands': 'Command handlers',
            'services': 'Service layer',
            'api': 'API layer',
            'internal': 'Internal packages',
            'pkg': 'Public packages',
            'config': 'Configuration',
            'docs': 'Documentation',
            'scripts': 'Scripts',
            'test': 'Tests',
            'tests': 'Tests',
            'tools': 'Tooling',
            'utils': 'Utilities'
        }
        
        for pattern, description in layer_patterns.items():
            matches = [d for d in self.repo_path.iterdir() if d.is_dir() and pattern in d.name.lower()]
            if matches:
                structure['layers'].append({'directory': matches[0].name, 'purpose': description})
        
        # Get top-level directories with file counts
        top_dirs = []
        for item in self.repo_path.iterdir():
            if item.is_dir() and item.name not in self.EXCLUDE_DIRS and not item.name.startswith('.'):
                file_count = len([f for f in item.rglob('*') if f.is_file()])
                if file_count > 0:
                    top_dirs.append({'name': item.name, 'files': file_count})
        
        structure['key_directories'] = sorted(top_dirs, key=lambda x: x['files'], reverse=True)[:10]
        
        return structure
    
    def _scan_documentation(self) -> Dict:
        """Scan for documentation files"""
        docs = {
            'readme': None,
            'docs_dir': None,
            'markdown_files': []
        }
        
        # Find README
        for readme in ['README.md', 'README.rst', 'README.txt', 'README']:
            if (self.repo_path / readme).exists():
                docs['readme'] = readme
                break
        
        # Find docs directory
        for docs_dir in ['docs', 'doc', 'documentation']:
            path = self.repo_path / docs_dir
            if path.exists() and path.is_dir():
                docs['docs_dir'] = docs_dir
                break
        
        # Find all markdown files (excluding node_modules, etc.)
        md_files = []
        for md in self.repo_path.rglob('*.md'):
            rel_path = md.relative_to(self.repo_path)
            if not any(excluded in str(rel_path) for excluded in self.EXCLUDE_DIRS):
                md_files.append(str(rel_path))
        
        docs['markdown_files'] = md_files[:20]  # Limit to 20
        
        return docs
    
    def _extract_dependencies(self) -> Dict:
        """Extract key dependencies by language"""
        deps = {}
        
        # Go dependencies
        if (self.repo_path / 'go.mod').exists():
            go_deps = []
            try:
                content = (self.repo_path / 'go.mod').read_text(encoding='utf-8')
                matches = re.findall(r'require\s+([^\s]+)\s+v([^\s]+)', content)
                for pkg, version in matches[:10]:  # Top 10
                    go_deps.append(f"{pkg} v{version}")
            except:
                pass
            if go_deps:
                deps['Go'] = go_deps
        
        # Python dependencies
        req_file = self.repo_path / 'requirements.txt'
        if req_file.exists():
            py_deps = []
            try:
                content = req_file.read_text(encoding='utf-8')
                for line in content.splitlines()[:10]:  # Top 10
                    line = line.strip()
                    if line and not line.startswith('#'):
                        py_deps.append(line)
            except:
                pass
            if py_deps:
                deps['Python'] = py_deps
        
        # Java dependencies (from pom.xml)
        if (self.repo_path / 'pom.xml').exists():
            java_deps = []
            try:
                content = (self.repo_path / 'pom.xml').read_text(encoding='utf-8')
                # Extract groupId:artifactId
                matches = re.findall(r'<groupId>([^<]+)</groupId>\s*<artifactId>([^<]+)</artifactId>', content)
                for group, artifact in matches[:10]:
                    java_deps.append(f"{group}:{artifact}")
            except:
                pass
            if java_deps:
                deps['Java'] = java_deps
        
        # JavaScript dependencies
        if (self.repo_path / 'package.json').exists():
            js_deps = []
            try:
                data = json.loads((self.repo_path / 'package.json').read_text(encoding='utf-8'))
                all_deps = {**data.get('dependencies', {}), **data.get('devDependencies', {})}
                for pkg, version in list(all_deps.items())[:10]:
                    js_deps.append(f"{pkg}@{version}")
            except:
                pass
            if js_deps:
                deps['JavaScript'] = js_deps
        
        return deps


class OnboardingGuideGenerator:
    """Generates 4 stakeholder-specific guides"""
    
    def __init__(self, repo_path: str, output_dir: str):
        self.repo_path = Path(repo_path).resolve()
        self.output_dir = Path(output_dir)
        self.analyzer = RepositoryAnalyzer(str(self.repo_path))  # Pass as string
        self.analysis_data = None
        
    def generate_all(self):
        """Generate all 4 guides"""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Run analysis once
        print("\n" + "="*80)
        print("COMPREHENSIVE REPOSITORY ANALYSIS")
        print("="*80)
        self.analysis_data = self.analyzer.analyze()
        
        print("\n" + "="*80)
        print("GENERATING ONBOARDING GUIDES")
        print("="*80)
        
        # Generate each guide
        guides = [
            ('DEVELOPER-GUIDE.md', self._generate_developer_guide),
            ('ARCHITECTURE.md', self._generate_architecture_guide),
            ('DOMAIN-GUIDE.md', self._generate_domain_guide),
            ('KNOWLEDGE-MAP.md', self._generate_knowledge_map)
        ]
        
        for filename, generator in guides:
            print(f"\n[*] Generating {filename}...")
            content = generator()
            output_path = self.output_dir / filename
            output_path.write_text(content, encoding='utf-8')
            print(f"    [OK] Saved to {output_path}")
        
        print("\n" + "="*80)
        print("[SUCCESS] ALL GUIDES GENERATED SUCCESSFULLY")
        print("="*80)
        print(f"\nOutput directory: {self.output_dir.absolute()}")
        print("\nGenerated guides:")
        for filename, _ in guides:
            print(f"  - {filename}")
    
    def _generate_developer_guide(self) -> str:
        """Generate DEVELOPER-GUIDE.md"""
        data = self.analysis_data
        timestamp = datetime.now().strftime("%Y-%m-%d")
        repo_name = self.repo_path.name
        
        guide = f"""# Developer Onboarding Guide

**Generated**: {timestamp}  
**Repository**: {repo_name}

## Quick Start

### Prerequisites

"""
        
        # List all languages with versions
        for lang_info in data['languages']:
            guide += f"- **{lang_info['name']}** {lang_info['version']}\n"
        
        # Build tools
        if data['build_info']['tools']:
            guide += "\n### Build Tools\n\n"
            for tool in data['build_info']['tools']:
                guide += f"- {tool['name']} (`{tool['config']}`)\n"
        
        guide += "\n### Installation\n\n```bash\n# Clone repository\ngit clone <repo-url>\ncd " + repo_name + "\n\n"
        
        # Language-specific setup
        has_node = False
        for lang_info in data['languages']:
            lang = lang_info['name']
            if lang == 'Go' and (self.repo_path / 'go.mod').exists():
                guide += "# Go: Install dependencies\ngo mod download\n\n"
            elif lang == 'Python' and (self.repo_path / 'requirements.txt').exists():
                guide += "# Python: Install dependencies\npip install -r requirements.txt\n\n"
            elif lang == 'Java' and (self.repo_path / 'pom.xml').exists():
                guide += "# Java: Build with Maven\nmvn clean install\n\n"
            elif lang in ['JavaScript', 'TypeScript'] and (self.repo_path / 'package.json').exists() and not has_node:
                guide += "# Node.js: Install dependencies\nnpm install\n\n"
                has_node = True
        
        guide += "```\n\n"
        
        # Build commands
        guide += "### Build\n\n```bash\n"
        has_build = False
        
        # Check package.json for build scripts
        pkg_json = self.repo_path / 'package.json'
        if pkg_json.exists():
            try:
                data_pkg = json.loads(pkg_json.read_text(encoding='utf-8'))
                scripts = data_pkg.get('scripts', {})
                if 'compile' in scripts:
                    guide += f"# Build: {scripts['compile']}\nnpm run compile\n\n"
                    has_build = True
                elif 'build' in scripts:
                    guide += f"# Build: {scripts['build']}\nnpm run build\n\n"
                    has_build = True
            except:
                pass
        
        # Add language-specific builds if not found
        if not has_build:
            for lang_info in data['languages']:
                lang = lang_info['name']
                if lang == 'Go':
                    guide += "# Go: Build\ngo build ./...\n\n"
                elif lang == 'Java' and (self.repo_path / 'pom.xml').exists():
                    guide += "# Java: Build\nmvn package\n\n"
        
        guide += "```\n\n"
        
        guide += "### Testing\n\n"
        if data['test_info']['frameworks']:
            guide += f"**Test Frameworks**: {', '.join(data['test_info']['frameworks'])}\n\n"
        
        guide += f"**Test Files**: {data['test_info']['test_files']}\n\n"
        
        guide += "```bash\n"
        has_test = False
        
        # Check package.json for test scripts
        if pkg_json.exists():
            try:
                data_pkg = json.loads(pkg_json.read_text(encoding='utf-8'))
                scripts = data_pkg.get('scripts', {})
                if 'test' in scripts:
                    guide += f"# Test: {scripts['test']}\nnpm test\n\n"
                    has_test = True
            except:
                pass
        
        # Add language-specific test commands if not found
        if not has_test:
            for lang_info in data['languages']:
                lang = lang_info['name']
                if lang == 'Go':
                    guide += "# Go: Run tests\ngo test ./...\n\n"
                elif lang == 'Python':
                    if 'pytest' in data['test_info']['frameworks']:
                        guide += "# Python: Run tests\npytest\n\n"
                    elif 'unittest' in data['test_info']['frameworks']:
                        guide += "# Python: Run tests\npython -m unittest discover\n\n"
                elif lang == 'Java':
                    if (self.repo_path / 'pom.xml').exists():
                        guide += "# Java: Run tests\nmvn test\n\n"
        
        guide += "```\n\n"
        
        # Language breakdown
        guide += "## Language Breakdown\n\n"
        guide += "| Language | Files | Lines of Code | Percentage |\n"
        guide += "|----------|-------|---------------|------------|\n"
        for lang_info in data['languages']:
            guide += f"| {lang_info['name']} | {lang_info['file_count']} | {lang_info['loc']:,} | {lang_info['percentage']}% |\n"
        
        # Entry points
        guide += "\n## Entry Points\n\n"
        for lang_info in data['languages']:
            if lang_info['entry_points']:
                guide += f"### {lang_info['name']}\n\n"
                for ep in lang_info['entry_points']:
                    guide += f"- `{ep}`\n"
                guide += "\n"
        
        # Dependencies
        if data['dependencies']:
            guide += "## Key Dependencies\n\n"
            for lang, deps in data['dependencies'].items():
                guide += f"### {lang}\n\n"
                for dep in deps:
                    guide += f"- `{dep}`\n"
                guide += "\n"
        
        # Test directories
        if data['test_info']['test_directories']:
            guide += "## Test Structure\n\n"
            for test_dir in data['test_info']['test_directories']:
                guide += f"- `{test_dir}`\n"
        
        guide += "\n## Coding Practices\n\n"
        guide += "> **Note**: Add project-specific coding standards here\n\n"
        guide += "- Code style: *To be documented*\n"
        guide += "- Linting: *To be documented*\n"
        guide += "- Formatting: *To be documented*\n"
        
        return guide
    
    def _generate_architecture_guide(self) -> str:
        """Generate ARCHITECTURE.md"""
        data = self.analysis_data
        timestamp = datetime.now().strftime("%Y-%m-%d")
        repo_name = self.repo_path.name
        
        guide = f"""# Architecture Overview

**Generated**: {timestamp}  
**Repository**: {repo_name}

## Project Type

**Structure**: {data['structure']['type'].title().replace('-', ' ')}

"""
        
        if data['structure']['type'] == 'monorepo':
            guide += f"**Monorepo Root**: `{data['structure'].get('monorepo_root', 'N/A')}`\n\n"
        
        # Frameworks
        if data['build_info']['frameworks']:
            guide += "## Frameworks\n\n"
            for fw in data['build_info']['frameworks']:
                guide += f"- **{fw['name']}** {fw.get('version', '')}\n"
            guide += "\n"
        
        # Directory structure
        guide += "## Directory Structure\n\n"
        if data['structure']['key_directories']:
            guide += "| Directory | Files | Purpose |\n"
            guide += "|-----------|-------|-------|\n"
            for dir_info in data['structure']['key_directories']:
                # Try to infer purpose
                purpose = "Source code"
                if 'test' in dir_info['name'].lower():
                    purpose = "Tests"
                elif dir_info['name'] in ['docs', 'doc']:
                    purpose = "Documentation"
                elif dir_info['name'] in ['config', 'configs']:
                    purpose = "Configuration"
                elif dir_info['name'] in ['scripts']:
                    purpose = "Automation scripts"
                
                guide += f"| `{dir_info['name']}` | {dir_info['files']} | {purpose} |\n"
        
        # Layers
        if data['structure']['layers']:
            guide += "\n## Architectural Layers\n\n"
            for layer in data['structure']['layers']:
                guide += f"- **{layer['directory']}**: {layer['purpose']}\n"
        
        # Technology stack
        guide += "\n## Technology Stack\n\n"
        for lang_info in data['languages']:
            guide += f"### {lang_info['name']}\n\n"
            guide += f"- Version: {lang_info['version']}\n"
            guide += f"- Files: {lang_info['file_count']}\n"
            guide += f"- Lines: {lang_info['loc']:,}\n\n"
        
        guide += "\n## Architecture Patterns\n\n"
        guide += "> **Note**: Document architectural patterns here (MVC, layered, microservices, etc.)\n\n"
        
        return guide
    
    def _generate_domain_guide(self) -> str:
        """Generate DOMAIN-GUIDE.md"""
        data = self.analysis_data
        timestamp = datetime.now().strftime("%Y-%m-%d")
        repo_name = self.repo_path.name
        
        guide = f"""# Domain & Business Context

**Generated**: {timestamp}  
**Repository**: {repo_name}

## Project Overview

**Total Files**: {data['stats']['total_files']:,}  
**Total Lines**: {data['stats']['total_loc']:,}

"""
        
        # Documentation inventory
        if data['documentation']['readme']:
            guide += f"## Documentation\n\n"
            guide += f"**README**: `{data['documentation']['readme']}`\n\n"
        
        if data['documentation']['docs_dir']:
            guide += f"**Docs Directory**: `{data['documentation']['docs_dir']}`\n\n"
        
        if data['documentation']['markdown_files']:
            guide += f"**Markdown Files**: {len(data['documentation']['markdown_files'])} files\n\n"
            guide += "Key documentation:\n"
            for md_file in data['documentation']['markdown_files'][:10]:
                guide += f"- `{md_file}`\n"
            guide += "\n"
        
        guide += "## Domain Model\n\n"
        guide += "> **Note**: Document business domain, entities, and terminology here\n\n"
        guide += "- Key entities: *To be documented*\n"
        guide += "- Business rules: *To be documented*\n"
        guide += "- Domain terminology: *To be documented*\n\n"
        
        guide += "## Specifications\n\n"
        guide += "> **Note**: Link to specs, ADRs, or feature docs here\n\n"
        
        return guide
    
    def _generate_knowledge_map(self) -> str:
        """Generate KNOWLEDGE-MAP.md"""
        data = self.analysis_data
        timestamp = datetime.now().strftime("%Y-%m-%d")
        repo_name = self.repo_path.name
        
        guide = f"""# Knowledge Map & Code Ownership

**Generated**: {timestamp}  
**Repository**: {repo_name}

## Purpose

This document maps code ownership and expertise areas. Update this manually as the team evolves.

## Module Ownership

| Module/Directory | Owner | Backup | Expertise Area |
|------------------|-------|--------|----------------|
"""
        
        # Create template rows for top directories
        for dir_info in data['structure']['key_directories'][:10]:
            guide += f"| `{dir_info['name']}` | *TBD* | *TBD* | *TBD* |\n"
        
        guide += "\n## Language Expertise\n\n"
        guide += "| Language | Primary Expert | Secondary Expert |\n"
        guide += "|----------|----------------|------------------|\n"
        
        for lang_info in data['languages']:
            guide += f"| {lang_info['name']} | *TBD* | *TBD* |\n"
        
        guide += "\n## Component Contacts\n\n"
        guide += "> **Note**: Fill in component-specific contacts\n\n"
        guide += "- Build/CI: *TBD*\n"
        guide += "- Testing: *TBD*\n"
        guide += "- Deployment: *TBD*\n"
        guide += "- Documentation: *TBD*\n"
        
        return guide


def main():
    parser = argparse.ArgumentParser(description='Generate comprehensive onboarding guides')
    parser.add_argument('repo_path', help='Path to repository')
    parser.add_argument('--output', '-o', default='./onboarding-guides', help='Output directory')
    
    args = parser.parse_args()
    
    generator = OnboardingGuideGenerator(args.repo_path, args.output)
    generator.generate_all()
    
    print("\n✨ Onboarding guides ready for AI refinement!\n")


if __name__ == '__main__':
    main()
