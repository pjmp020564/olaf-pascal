#!/usr/bin/env python3
"""
Documentation Inventory Cataloger for Project Onboarding

Catalogs all documentation files by type and module to understand
project documentation structure and coverage.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List


class DocumentationInventory:
    """Catalogs documentation files by type and location."""
    
    # Documentation file patterns by type
    DOC_PATTERNS = {
        "readme": [
            "README.md", "README.txt", "README.rst", "README",
            "*/README.md", "*/README.txt", "*/README.rst"
        ],
        "architecture": [
            "ARCHITECTURE.md", "*/ARCHITECTURE.md",
            "DESIGN.md", "*/DESIGN.md",
            "docs/architecture/*", "architecture/*"
        ],
        "api": [
            "API.md", "*/API.md",
            "api/*", "docs/api/*",
            "openapi.yml", "openapi.yaml", "swagger.yml", "swagger.yaml",
            "*/openapi.yml", "*/swagger.yml"
        ],
        "contributing": [
            "CONTRIBUTING.md", "CONTRIBUTING.txt",
            "*/CONTRIBUTING.md"
        ],
        "changelog": [
            "CHANGELOG.md", "CHANGELOG.txt", "HISTORY.md",
            "*/CHANGELOG.md", "CHANGES.md"
        ],
        "license": [
            "LICENSE", "LICENSE.md", "LICENSE.txt",
            "COPYING", "*/LICENSE"
        ],
        "docs_folder": [
            "docs/*", "documentation/*", "wiki/*",
            "*/docs/*"
        ],
        "getting_started": [
            "GETTING_STARTED.md", "*/GETTING_STARTED.md",
            "docs/getting-started.md", "docs/quickstart.md"
        ],
        "tutorial": [
            "TUTORIAL.md", "*/TUTORIAL.md",
            "docs/tutorial/*", "tutorials/*"
        ],
        "faq": [
            "FAQ.md", "*/FAQ.md",
            "docs/faq.md"
        ],
        "security": [
            "SECURITY.md", "*/SECURITY.md",
            "docs/security.md"
        ],
    }
    
    def __init__(self, repo_path: str):
        """Initialize inventory cataloger with repository path."""
        self.repo = Path(repo_path)
        if not self.repo.exists():
            raise FileNotFoundError(f"Repository path not found: {repo_path}")
    
    def catalog_all(self) -> Dict:
        """Catalog all documentation files."""
        documentation = []
        
        for doc_type, patterns in self.DOC_PATTERNS.items():
            for pattern in patterns:
                # Handle glob patterns
                if "*" in pattern:
                    matches = list(self.repo.glob(pattern))
                else:
                    matches = [self.repo / pattern] if (self.repo / pattern).exists() else []
                
                for file_path in matches:
                    if file_path.is_file():
                        # Determine module based on path
                        module = self._determine_module(file_path)
                        
                        documentation.append({
                            "type": doc_type,
                            "path": str(file_path.relative_to(self.repo)),
                            "module": module
                        })
        
        return {"documentation": documentation}
    
    def _determine_module(self, file_path: Path) -> str:
        """Determine the module/component from file path."""
        relative_path = file_path.relative_to(self.repo)
        parts = relative_path.parts
        
        # Root level files
        if len(parts) == 1:
            return "root"
        
        # First directory indicates module
        # Common patterns: src/, lib/, packages/, services/, etc.
        first_dir = parts[0]
        
        # Skip common top-level dirs to get to actual module
        if first_dir in ["src", "lib", "packages", "services", "docs", "documentation"]:
            if len(parts) > 1:
                return parts[1]
            return first_dir
        
        return first_dir


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) < 2:
        print("Usage: extract-documentation-inventory.py <repo_path>", file=sys.stderr)
        sys.exit(1)
    
    repo_path = sys.argv[1]
    
    try:
        inventory = DocumentationInventory(repo_path)
        results = inventory.catalog_all()
        print(json.dumps(results, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
