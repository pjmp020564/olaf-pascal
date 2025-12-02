"""
Foundation Generator - Create 3 essential files for understanding a codebase

Generates:
1. PROJECT_STRUCTURE.md - Directory tree + languages + entry points
2. CODE_MAP.md - Complete code map with all definitions
3. STRUCTURAL_FILES.md - Build/CI/CD/Docker/K8s config files

Usage:
    python run.py --foundation <path>
"""

import sys
from pathlib import Path
from typing import Dict, List, Set
import json

try:
    from .mapper import CodeMapper
    from .formatters import MarkdownFormatter
    from .config import MapperConfig
except ImportError:
    from mapper import CodeMapper
    from formatters import MarkdownFormatter
    from config import MapperConfig


def _safe_is_dir(path: Path) -> bool:
    """Safely check if path is a directory, handling broken symlinks on Windows."""
    try:
        return path.is_dir()
    except (OSError, PermissionError):
        return False


# Structural file patterns to detect
STRUCTURAL_PATTERNS = {
    'Build & Dependency Management': [
        'requirements.txt', 'requirements*.txt', 'pyproject.toml', 'setup.py', 'setup.cfg',
        'pom.xml', 'build.gradle', 'build.gradle.kts', 'settings.gradle',
        'package.json', 'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml',
        'go.mod', 'go.sum',
        'Cargo.toml', 'Cargo.lock',
        'Gemfile', 'Gemfile.lock',
        'composer.json', 'composer.lock'
    ],
    'CI/CD Configuration': [
        '.github/workflows/*.yml', '.github/workflows/*.yaml',
        'Jenkinsfile', 'jenkins/*.groovy',
        '.gitlab-ci.yml',
        '.circleci/config.yml',
        'azure-pipelines.yml',
        '.travis.yml',
        'bitbucket-pipelines.yml',
        '.drone.yml'
    ],
    'Containerization': [
        'Dockerfile', 'Dockerfile.*', '.dockerignore',
        'docker-compose.yml', 'docker-compose.yaml',
        'docker-compose.*.yml', 'docker-compose.*.yaml',
        'Containerfile'
    ],
    'Kubernetes/Orchestration': [
        'helm/', 'Chart.yaml', 'values.yaml',
        'k8s/', 'kubernetes/',
        'kustomization.yaml', 'kustomization.yml',
        '*.k8s.yaml', '*.k8s.yml',
        'deployment.yaml', 'service.yaml', 'ingress.yaml'
    ],
    'Build Automation': [
        'Makefile', 'makefile',
        'CMakeLists.txt',
        'build.sh', 'build.bat',
        'configure', 'configure.ac'
    ],
    'Infrastructure as Code': [
        'terraform/', '*.tf', '*.tfvars',
        'ansible/', 'playbook.yml',
        'cloudformation/', '*.cfn.yaml'
    ]
}


def detect_structural_files(root_path: Path) -> Dict[str, List[str]]:
    """Detect all structural/config files in the project"""
    found = {}
    
    # Skip common build/dependency directories
    skip_dirs = {'node_modules', '.git', '__pycache__', '.venv', 'venv', 'target', 'build', 'dist', '.tox', '.pytest_cache'}
    
    def should_skip_path(path: Path) -> bool:
        """Check if path contains any skip directories"""
        return any(skip_dir in path.parts for skip_dir in skip_dirs)
    
    for category, patterns in STRUCTURAL_PATTERNS.items():
        matches = []
        for pattern in patterns:
            # Handle glob patterns
            if '*' in pattern or '/' in pattern:
                # Search with glob
                for match in root_path.rglob(pattern.replace('*', '*')):
                    if match.is_file() and not should_skip_path(match):
                        matches.append(str(match.relative_to(root_path)))
            else:
                # Direct file search
                for match in root_path.rglob(pattern):
                    if match.is_file() and not should_skip_path(match):
                        matches.append(str(match.relative_to(root_path)))
        
        if matches:
            found[category] = sorted(set(matches))
    
    return found


def detect_languages(root_path: Path) -> Dict[str, int]:
    """Count files by language/extension"""
    extensions = {}
    
    # Common code file extensions
    code_extensions = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.jsx': 'React/JSX',
        '.tsx': 'React/TSX',
        '.java': 'Java',
        '.go': 'Go',
        '.rs': 'Rust',
        '.c': 'C',
        '.cpp': 'C++',
        '.cs': 'C#',
        '.rb': 'Ruby',
        '.php': 'PHP',
        '.swift': 'Swift',
        '.kt': 'Kotlin',
        '.scala': 'Scala'
    }
    
    for ext, lang in code_extensions.items():
        count = len(list(root_path.rglob(f'*{ext}')))
        if count > 0:
            extensions[lang] = count
    
    return extensions


def generate_directory_tree(root_path: Path, max_depth: int = 3) -> str:
    """Generate a simple directory tree representation"""
    
    def tree_lines(path: Path, prefix: str = "", depth: int = 0):
        if depth > max_depth:
            return
        
        try:
            entries = sorted(path.iterdir(), key=lambda x: (not _safe_is_dir(x), x.name))
        except PermissionError:
            return
        
        # Filter out common ignore patterns
        skip = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', 'target', 'build', 'dist', 
                'litellm-venv', 'env', '.env', 'virtualenv'}
        entries = [e for e in entries if e.name not in skip]
        
        for i, entry in enumerate(entries):
            is_last = i == len(entries) - 1
            current_prefix = "└── " if is_last else "├── "
            
            # For directories, check if we should summarize .md files
            if entry.is_dir() and depth < max_depth:
                # Count .md files in this directory
                try:
                    md_files = list(entry.glob('*.md'))
                    md_count = len(md_files)
                    
                    # If directory has 5+ .md files, summarize instead of listing
                    if md_count >= 5:
                        yield f"{prefix}{current_prefix}{entry.name}/ ({md_count} .md files)"
                        # Skip recursion into this directory
                        continue
                except:
                    pass
            
            yield f"{prefix}{current_prefix}{entry.name}{'/' if entry.is_dir() else ''}"
            
            if entry.is_dir() and depth < max_depth:
                extension = "    " if is_last else "│   "
                yield from tree_lines(entry, prefix + extension, depth + 1)
    
    lines = [f"{root_path.name}/"]
    lines.extend(tree_lines(root_path))
    
    return "\n".join(lines)


def run_foundation_generator(args) -> int:
    """Generate all 3 foundation files"""
    
    target_path = Path(args.foundation).resolve()
    if not target_path.exists():
        print(f"Error: Path not found: {args.foundation}", file=sys.stderr)
        return 1
    
    # Determine output directory
    if args.output_dir:
        output_dir = Path(args.output_dir).resolve()
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = target_path
    
    print(f"Analyzing: {target_path}")
    print(f"Output directory: {output_dir}")
    print("=" * 80)
    
    # 1. Generate PROJECT_STRUCTURE.md
    print("\n[1/3] Generating PROJECT_STRUCTURE.md...")
    
    languages = detect_languages(target_path)
    
    structure_content = f"""# Project Structure

## Directory Tree
```
{generate_directory_tree(target_path)}
```

## Languages Detected
"""
    
    for lang, count in sorted(languages.items(), key=lambda x: -x[1]):
        structure_content += f"- **{lang}**: {count} files\n"
    
    structure_file = output_dir / "PROJECT_STRUCTURE.md"
    structure_file.write_text(structure_content, encoding='utf-8')
    print(f"   ✓ Created: {structure_file}")
    
    # 2. Generate CODE_MAP.md
    print("\n[2/3] Generating CODE_MAP.md...")
    
    config = MapperConfig(
        max_depth=10,
        max_file_size=1024 * 1024,
        respect_gitignore=True
    )
    
    mapper = CodeMapper(config)
    results = mapper.map_paths([str(target_path)])
    
    formatter = MarkdownFormatter()
    map_content = formatter.format(results)
    
    map_file = output_dir / "CODE_MAP.md"
    map_file.write_text(map_content, encoding='utf-8')
    print(f"   ✓ Created: {map_file}")
    print(f"   Files mapped: {len(results['files'])}")
    
    # 3. Generate STRUCTURAL_FILES.md
    print("\n[3/3] Generating STRUCTURAL_FILES.md...")
    
    structural_files = detect_structural_files(target_path)
    
    structural_content = "# Structural/Configuration Files Inventory\n\n"
    
    if not structural_files:
        structural_content += """**Status: NO STRUCTURAL FILES FOUND**

This project has no detected:
- Build/dependency management files
- CI/CD configuration
- Containerization (Docker)
- Orchestration (Kubernetes/Helm)
- Build automation scripts
- Infrastructure as Code

**Project Type**: Standalone code without infrastructure configuration.
"""
    else:
        for category, files in structural_files.items():
            structural_content += f"## {category}\n\n"
            for f in files:
                structural_content += f"- `{f}`\n"
            structural_content += "\n"
    
    structural_file_path = output_dir / "STRUCTURAL_FILES.md"
    structural_file_path.write_text(structural_content, encoding='utf-8')
    print(f"   ✓ Created: {structural_file_path}")
    
    # Summary
    print("\n" + "=" * 80)
    print("Foundation files generated successfully!")
    print("\nNext steps:")
    print("1. Review PROJECT_STRUCTURE.md to understand the directory layout")
    print("2. Check CODE_MAP.md to see all definitions and navigate the codebase")
    print("3. Review STRUCTURAL_FILES.md to understand infrastructure setup")
    print("\nThen use:")
    print("  --impact-query 'file:symbol' - to trace dependencies")
    print("  --contextual-read 'file:symbol' - to get detailed implementation")
    
    return 0
