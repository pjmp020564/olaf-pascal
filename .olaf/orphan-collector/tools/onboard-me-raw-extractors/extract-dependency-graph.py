#!/usr/bin/env python3
"""
Basic dependency graph extractor for onboard-me skill.

Builds a lightweight module dependency graph for a single repository by
analyzing imports in Python, JavaScript/TypeScript, and Java files.

Output: JSON to stdout with nodes and edges.

This is intentionally heuristic and stdlib-only; it is meant to give
onboard-me enough structure to support architecture and dependency
artifacts, not to be a perfect static analyzer.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

SUPPORTED_EXTENSIONS = {".py", ".js", ".ts", ".tsx", ".jsx", ".java"}


def discover_source_files(repo: Path) -> List[Path]:
    """Return all source files under repo with supported extensions."""
    files: List[Path] = []
    for path in repo.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            # Skip typical junk/vendor dirs by path substring
            rel = str(path.relative_to(repo))
            if any(part in rel.split("/") for part in [
                "node_modules", "dist", "build", "target", "venv", ".git", "__pycache__"
            ]):
                continue
            files.append(path)
    return files


def module_name_for(path: Path, repo: Path) -> str:
    """Derive a simple module name from a file path.

    Example: src/service/user_service.py -> src.service.user_service
    """
    rel = path.relative_to(repo)
    parts = list(rel.parts)
    if parts and parts[-1].endswith(tuple(SUPPORTED_EXTENSIONS)):
        parts[-1] = parts[-1].rsplit(".", 1)[0]
    return ".".join(parts)


def parse_imports(file_path: Path) -> List[str]:
    """Very lightweight import parser.

    Returns a list of imported module identifiers as strings.
    """
    imports: List[str] = []
    suffix = file_path.suffix.lower()
    try:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return imports

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        # Python: import x / from x import y
        if suffix == ".py":
            if stripped.startswith("import "):
                # import a, b.c as d
                targets = stripped[len("import "):].split(",")
                for t in targets:
                    token = t.strip().split(" ")[0]
                    if token:
                        imports.append(token)
            elif stripped.startswith("from ") and " import " in stripped:
                # from a.b import c
                token = stripped[len("from "):].split(" import ", 1)[0].strip()
                if token:
                    imports.append(token)

        # JS/TS: import ... from 'x'; require('x')
        elif suffix in {".js", ".ts", ".tsx", ".jsx"}:
            if stripped.startswith("import ") and " from " in stripped:
                # import x from 'y'
                after_from = stripped.split(" from ", 1)[1]
                token = after_from.strip().strip("'\"`").split("/")[-1]
                if token:
                    imports.append(token)
            elif "require(" in stripped:
                # const x = require('y')
                start = stripped.find("require(") + len("require(")
                end = stripped.find(")", start)
                if end != -1:
                    mod = stripped[start:end].strip().strip("'\"")
                    if mod:
                        imports.append(mod.split("/")[-1])

        # Java: import com.example.Foo;
        elif suffix == ".java":
            if stripped.startswith("import ") and stripped.endswith(";"):
                token = stripped[len("import "): -1].strip()
                if token:
                    imports.append(token)

    return imports


def build_dependency_graph(repo: Path) -> Dict:
    """Build a very simple dependency graph for the repo."""
    files = discover_source_files(repo)

    nodes: Dict[str, Dict] = {}
    edges: Set[Tuple[str, str, str]] = set()  # (from, to, kind)

    for path in files:
        mod = module_name_for(path, repo)
        if mod not in nodes:
            nodes[mod] = {
                "id": mod,
                "path": str(path.relative_to(repo)),
                "language": path.suffix.lower().lstrip("."),
            }

        for imp in parse_imports(path):
            # Keep it very simple: record the raw import string and classify kind
            kind = "import"
            edges.add((mod, imp, kind))

    return {
        "nodes": list(nodes.values()),
        "edges": [
            {"from": f, "to": t, "kind": k}
            for (f, t, k) in sorted(edges)
        ],
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: extract-dependency-graph.py <repo_path>", file=sys.stderr)
        sys.exit(1)

    repo_path = Path(sys.argv[1]).resolve()
    if not repo_path.exists() or not repo_path.is_dir():
        print(f"Error: repository path not found: {repo_path}", file=sys.stderr)
        sys.exit(1)

    graph = build_dependency_graph(repo_path)
    print(json.dumps(graph, indent=2))


if __name__ == "__main__":
    main()
