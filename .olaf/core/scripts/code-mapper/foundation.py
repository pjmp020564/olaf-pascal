"""
Foundation Generator - Create 3 essential files for understanding a codebase

Generates:
1. PROJECT_STRUCTURE.md - Directory tree + languages + entry points
2. CODE_MAP.md - Complete code map with all definitions
3. STRUCTURAL_FILES.md - Build/CI/CD/Docker/K8s config files

Usage:
    python run.py --foundation <path>
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Set
import json

try:
    from .mapper import CodeMapper
    from .formatters import MarkdownFormatter, IndexMarkdownFormatter
    from .config import MapperConfig
except ImportError:
    from mapper import CodeMapper
    from formatters import MarkdownFormatter, IndexMarkdownFormatter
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
    """Detect all structural/config files in the project.

    Independent filesystem scan - does not depend on mapper results.
    Walks the directory tree and matches files against STRUCTURAL_PATTERNS.
    """
    import fnmatch

    found = {}

    # Directories to skip entirely
    skip_dirs = {'node_modules', '.git', '__pycache__', '.venv', 'venv', 'target', 'build', 'dist', '.tox', '.pytest_cache', '.idea', '.vscode'}

    def should_skip_dir(name: str) -> bool:
        return name in skip_dirs

    def matches_pattern(name: str, rel_path: str, pattern: str) -> bool:
        """Check if a file matches a structural pattern."""
        name_lower = name.lower()
        pattern_lower = pattern.lower()

        # Exact filename match (case-insensitive)
        if '/' not in pattern and '*' not in pattern:
            return name_lower == pattern_lower

        # Glob pattern on filename only
        if '/' not in pattern:
            return fnmatch.fnmatch(name_lower, pattern_lower)

        # Path pattern: match against relative path
        rel_normalized = rel_path.replace('\\', '/')
        return fnmatch.fnmatch(rel_normalized.lower(), pattern_lower)

    # Walk the directory tree once and check each file against patterns
    for dirpath, dirnames, filenames in os.walk(root_path):
        # Filter out skip directories in-place to prevent descending into them
        dirnames[:] = [d for d in dirnames if not should_skip_dir(d)]

        for filename in filenames:
            file_path = Path(dirpath) / filename
            try:
                rel_path = str(file_path.relative_to(root_path))
            except ValueError:
                continue

            # Check against all patterns
            for category, patterns in STRUCTURAL_PATTERNS.items():
                for pattern in patterns:
                    if matches_pattern(filename, rel_path, pattern):
                        if category not in found:
                            found[category] = []
                        found[category].append(rel_path)
                        break  # File matched this category, move to next category

    # Sort results
    for category in found:
        found[category] = sorted(set(found[category]))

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


def generate_directory_tree(root_path: Path, max_depth: int = 4) -> str:
    """Generate a folders-only directory tree.

    Only show branches that contain at least one "interesting" file
    somewhere under them, where interesting means:
    - Code files (same general families as detect_languages)
    - Markdown documentation: .md
    - Common config / data files: .json, .yaml, .yml, .txt, .toml, .ini, .conf
    """

    # Directories we never show
    skip_dirs = {
        '.git', '__pycache__', 'node_modules', '.venv', 'venv', 'target', 'build', 'dist',
        'litellm-venv', 'env', '.env', 'virtualenv', '.tox', '.pytest_cache', '.mypy_cache',
    }

    # File extensions that make a directory "interesting"
    interesting_exts = {
        # Code (aligned with detect_languages + a few common extras)
        '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.go', '.rs', '.c', '.cpp', '.cs',
        '.rb', '.php', '.swift', '.kt', '.scala',
        # Docs
        '.md',
        # Config / data
        '.json', '.yaml', '.yml', '.txt', '.toml', '.ini', '.conf',
    }

    # First pass: scan once to determine which directories contain at least
    # one interesting file (directly or in a subtree).
    interesting_dirs: Set[Path] = set()

    for file_path in root_path.rglob('*'):
        try:
            if not file_path.is_file():
                continue
        except (OSError, PermissionError):
            continue

        # Skip anything under ignored directories
        if any(part in skip_dirs for part in file_path.parts):
            continue

        if file_path.suffix.lower() not in interesting_exts:
            continue

        # Mark this file's directory and all ancestors up to the root as interesting
        dir_path = file_path.parent
        while dir_path != root_path.parent and root_path in dir_path.parents or dir_path == root_path:
            if dir_path in interesting_dirs:
                break
            interesting_dirs.add(dir_path)
            if dir_path == root_path:
                break
            dir_path = dir_path.parent

    def tree_lines(path: Path, prefix: str = "", depth: int = 0):
        # Only render directories that are marked interesting (root is always shown)
        if path != root_path and path not in interesting_dirs:
            return

        if depth > max_depth:
            return

        try:
            entries = sorted(
                [p for p in path.iterdir() if _safe_is_dir(p)],
                key=lambda x: x.name,
            )
        except PermissionError:
            return

        # Filter out common ignore patterns
        entries = [e for e in entries if e.name not in skip_dirs]

        for i, entry in enumerate(entries):
            if entry not in interesting_dirs:
                continue

            is_last = i == len(entries) - 1
            current_prefix = "└── " if is_last else "├── "
            yield f"{prefix}{current_prefix}{entry.name}/"

            if depth < max_depth:
                extension = "    " if is_last else "│   "
                yield from tree_lines(entry, prefix + extension, depth + 1)

    lines = [f"{root_path.name}/"]
    lines.extend(tree_lines(root_path))

    return "\n".join(lines)


def run_foundation_generator(args) -> int:
    """Generate foundation files for a project.

    Full mode (--foundation):
      1. Map code
      2. CODE_INDEX.md
      3. PROJECT_STRUCTURE.md
      4. STRUCTURAL_FILES.md
      5. CODE_MAP.md (Markdown)  [NOTE: rendered after mapping step]

    Lite mode (--foundation-lite):
      1. Map code
      2. CODE_INDEX.md
      3. PROJECT_STRUCTURE.md
      4. STRUCTURAL_FILES.md
    """

    # Lite mode: skip CODE_MAP.md to get a faster overview (structure + index + structural files)
    lite_mode = getattr(args, "foundation_lite", None) is not None

    target_path = Path(args.foundation).resolve()
    if not target_path.exists():
        print(f"Error: Path not found: {args.foundation}", file=sys.stderr)
        return 1

    # Determine output directory
    # Default: .olaf/work/staging/code-mapper/<repo-name>/
    if args.output_dir:
        output_dir = Path(args.output_dir).resolve()
    else:
        # Find .olaf directory (walk up from target or cwd)
        olaf_root = None
        for search_start in [target_path, Path.cwd()]:
            cursor = search_start
            while cursor != cursor.parent:
                if (cursor / '.olaf').is_dir():
                    olaf_root = cursor / '.olaf'
                    break
                cursor = cursor.parent
            if olaf_root:
                break
        
        if olaf_root:
            # Use repo folder name as subfolder
            repo_name = target_path.name
            output_dir = olaf_root / 'work' / 'staging' / 'code-mapper' / repo_name
        else:
            # Fallback: create .olaf in target path
            output_dir = target_path / '.olaf' / 'work' / 'staging' / 'code-mapper' / target_path.name
    
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Analyzing: {target_path}")
    print(f"Output directory: {output_dir}")
    print("=" * 80)

    # Step counts (CODE_MAP.md is produced only in full mode)
    total_steps = 4

    # 1. Map code once (Tree-sitter) - shared by index, structure, and optional CODE_MAP
    print(f"\n[1/{total_steps}] Mapping code...")

    config = MapperConfig(
        max_depth=10,
        max_file_size=1024 * 1024,
        respect_gitignore=True,
    )

    mapper = CodeMapper(config)
    results = mapper.map_paths([str(target_path)])
    print(f"   Files mapped: {len(results['files'])}")

    # 2. Generate code-index.md (concise Markdown index)
    print(f"\n[2/{total_steps}] Generating code-index.md...")

    index_formatter = IndexMarkdownFormatter()
    index_content = index_formatter.format(results)

    index_file = output_dir / "code-index.md"
    index_file.write_text(index_content, encoding='utf-8')
    print(f"   ✓ Created: {index_file}")

    # 3. Generate project-structure.md using mapped results for language counts
    print(f"\n[3/{total_steps}] Generating project-structure.md...")

    # Derive simple language counts from mapped files instead of re-scanning the FS
    lang_counts: Dict[str, int] = {}
    for f in results.get("files", []):
        lang = f.get("language")
        if not lang:
            continue
        lang_counts[lang] = lang_counts.get(lang, 0) + 1

    structure_content = f"""# Project Structure

## Directory Tree
```
{generate_directory_tree(target_path)}
```

## Languages Detected
"""

    for lang, count in sorted(lang_counts.items(), key=lambda x: -x[1]):
        structure_content += f"- **{lang}**: {count} files\n"

    structure_file = output_dir / "project-structure.md"
    structure_file.write_text(structure_content, encoding='utf-8')
    print(f"   ✓ Created: {structure_file}")

    # 4. Generate structural-files.md
    #    Independent filesystem scan for structural patterns
    print(f"\n[4/{total_steps}] Generating structural-files.md...")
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
    
    structural_file_path = output_dir / "structural-files.md"
    structural_file_path.write_text(structural_content, encoding='utf-8')
    print(f"   ✓ Created: {structural_file_path}")

    # Optional: Generate code-map.md (Markdown) in full mode only
    if not lite_mode:
        print("\nGenerating code-map.md (full foundation mode)...")
        formatter = MarkdownFormatter()
        map_content = formatter.format(results)
        map_file = output_dir / "code-map.md"
        map_file.write_text(map_content, encoding='utf-8')
        print(f"   ✓ Created: {map_file}")

    # Summary
    print("\n" + "=" * 80)
    print("Foundation files generated successfully!")
    print("\nNext steps:")
    print("1. Review project-structure.md to understand the directory layout")
    print("2. Check code-index.md to see a concise index of the codebase")
    print("3. Review structural-files.md to understand infrastructure setup")
    if not lite_mode:
        print("4. Use code-map.md for detailed per-definition navigation")
    print("\nThen use:")
    print("  --impact-query 'file:symbol' - to trace dependencies")
    print("  --contextual-read 'file:symbol' - to get detailed implementation")

    return 0
