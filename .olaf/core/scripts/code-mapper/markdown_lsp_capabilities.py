"""
MARKDOWN LSP CAPABILITIES FOR CODE ANALYSIS
===========================================

Markdown LSP servers (like Marksman) provide powerful capabilities for analyzing
documentation, README files, and knowledge bases - especially useful for olaf-code-mapper!

CORE CAPABILITIES:
"""

MARKDOWN_LSP_FEATURES = {
    "1. LINK ANALYSIS": {
        "description": "Find all references to a specific document",
        "use_cases": [
            "Track which docs reference a specific guide",
            "Find broken internal links",
            "Build documentation dependency graph",
            "Impact analysis: 'If I rename this doc, what breaks?'"
        ],
        "example": """
        # Example: Find all docs that link to 'git-guidelines.md'
        
        Your repo structure:
        .olaf/data/practices/guidances/git/git-guidelines.md
        .olaf/data/practices/standards/universal-coding-standards.md
        README.md
        
        LSP can find:
        - README.md:15 → [Git Guidelines](./olaf/data/practices/guidances/git/git-guidelines.md)
        - universal-coding-standards.md:42 → See [git-guidelines](../guidances/git/git-guidelines.md)
        
        Result: "2 documents reference git-guidelines.md - need to update both if renamed"
        """
    },
    
    "2. HEADING NAVIGATION": {
        "description": "Find all headings and their references across documents",
        "use_cases": [
            "Build table of contents automatically",
            "Find where specific sections are referenced",
            "Detect duplicate headings",
            "Navigation: 'Go to definition' for heading links"
        ],
        "example": """
        # Example: Find references to heading "## Installation"
        
        doc1.md:
        ## Installation
        Follow these steps...
        
        doc2.md:
        See [Installation](doc1.md#installation) for setup
        
        doc3.md:
        Refer to the [installation guide](doc1.md#installation)
        
        LSP finds: 2 references to doc1.md#installation
        """
    },
    
    "3. WORKSPACE SYMBOLS": {
        "description": "Search all headings/sections across entire documentation",
        "use_cases": [
            "Quick search: 'Find all sections about testing'",
            "Build documentation index",
            "Find duplicate topics",
            "Cross-reference validation"
        ],
        "example": """
        # Search for "authentication" across all markdown files
        
        Results:
        - practices/security/auth.md:## Authentication Flow
        - guides/api-setup.md:### OAuth Authentication  
        - README.md:## Authentication Requirements
        
        Use: "Found 3 sections discussing authentication"
        """
    },
    
    "4. DOCUMENT SYMBOLS": {
        "description": "Get structured outline of a markdown document",
        "use_cases": [
            "Generate TOC automatically",
            "Validate document structure",
            "Find missing sections",
            "Compare document templates"
        ],
        "example": """
        # For file: CODE-REVIEW-GUIDELINES.md
        
        LSP returns:
        - # Code Review Guidelines (line 1)
          - ## Purpose (line 5)
          - ## Process (line 12)
            - ### Pre-Review Checklist (line 15)
            - ### Review Steps (line 23)
          - ## Common Issues (line 45)
        
        Use: Auto-generate navigation, validate structure
        """
    },
    
    "5. DEFINITION PROVIDER": {
        "description": "Jump to definition of linked documents or headings",
        "use_cases": [
            "Navigate documentation quickly",
            "Validate links point to real sections",
            "Build documentation graph",
            "Find circular references"
        ],
        "example": """
        # In doc.md: [See testing guide](./testing.md#unit-tests)
        
        LSP can:
        1. Validate testing.md exists
        2. Validate #unit-tests heading exists in testing.md
        3. Jump to exact line of "## Unit Tests"
        4. Show preview of target section
        """
    },
    
    "6. COMPLETION": {
        "description": "Auto-complete links to other documents and headings",
        "use_cases": [
            "Suggest available documents to link",
            "Auto-complete heading anchors",
            "Prevent typos in links",
            "Discover related documentation"
        ],
        "example": """
        # Type: [Read more about](./
        
        LSP suggests:
        - ./git-guidelines.md
        - ./code-review-guidelines.md
        - ./testing-standards.md
        
        # Type: [See testing](./testing.md#
        
        LSP suggests:
        - #unit-tests
        - #integration-tests
        - #test-coverage
        """
    },
    
    "7. DIAGNOSTICS": {
        "description": "Detect broken links, missing references, formatting issues",
        "use_cases": [
            "Find broken internal links",
            "Detect missing images",
            "Validate anchor links",
            "Check for dead external URLs"
        ],
        "example": """
        # Detects:
        
        ERROR: Link target not found
        - [Missing](./does-not-exist.md)
        
        ERROR: Heading anchor not found
        - [Bad anchor](./real-file.md#nonexistent-heading)
        
        WARNING: External link may be broken
        - [Old URL](http://deprecated-site.com/page)
        """
    },
    
    "8. HOVER INFORMATION": {
        "description": "Show preview of linked content on hover",
        "use_cases": [
            "Preview document content without opening",
            "Show heading content inline",
            "Display image previews",
            "Quick reference lookup"
        ],
        "example": """
        # Hover over: [Git Guidelines](./git-guidelines.md)
        
        LSP shows preview:
        ┌─────────────────────────────────┐
        │ git-guidelines.md               │
        ├─────────────────────────────────┤
        │ # Git Commit Guidelines         │
        │                                 │
        │ Follow these rules:             │
        │ - Use conventional commits      │
        │ - Max 72 chars subject          │
        │ ...                             │
        └─────────────────────────────────┘
        """
    }
}


# POWERFUL USE CASES FOR olaf-code-mapper

OLAF_USE_CASES = {
    "1. DOCUMENTATION IMPACT ANALYSIS": """
    Problem: You want to rename 'git-guidelines.md' to 'git-standards.md'
    
    LSP finds:
    - 5 documents link to git-guidelines.md
    - 12 heading anchors reference it
    - 3 external repos reference it (if tracked)
    
    Result: "Need to update 5 files + external repo docs"
    """,
    
    "2. KNOWLEDGE BASE VALIDATION": """
    Problem: Ensure all practice documents are properly cross-referenced
    
    LSP can:
    - Find orphaned documents (no incoming links)
    - Find documents that don't link to any standards
    - Build dependency graph of practices
    - Detect circular references
    
    Example output:
    ✓ code-review-guidelines.md: 8 incoming links, 4 outgoing
    ⚠ legacy-practice.md: 0 incoming links (orphaned!)
    ✓ testing-standards.md: 15 incoming links, 2 outgoing
    """,
    
    "3. DOCUMENTATION COVERAGE": """
    Problem: Which coding standards are documented vs implemented?
    
    LSP workflow:
    1. Find all "## Standard:" headings across docs
    2. Cross-reference with code using Java LSP
    3. Report: "Testing Standard documented but no test files found"
    
    Example:
    - Standard: "All classes must have Javadoc" (documented)
    - Java LSP: 45 classes missing Javadoc (violation!)
    """,
    
    "4. MULTI-REPO DOCUMENTATION SYNC": """
    Problem: Track if documentation is consistent across repos
    
    Use markdown LSP on multiple repos:
    - Repo A: practices/git-guidelines.md (version 1.2)
    - Repo B: practices/git-guidelines.md (version 1.0)
    
    LSP finds: "Content differs at heading '## Commit Messages'"
    """,
    
    "5. AUTOMATED DOCUMENTATION GRAPH": """
    Problem: Visualize documentation relationships
    
    Use LSP to extract:
    - All documents
    - All links between them
    - All heading references
    
    Output: GraphViz diagram showing doc dependencies
    
    git-guidelines.md
         ↓
    code-review-guidelines.md
         ↓
    testing-standards.md
    """
}


def compare_markdown_vs_code_lsp():
    """Compare what Markdown LSP vs Code LSP can do"""
    
    print("="*80)
    print("MARKDOWN LSP vs CODE LSP - COMPLEMENTARY TOOLS")
    print("="*80)
    print()
    
    print("MARKDOWN LSP (Marksman)")
    print("-" * 80)
    print("WHAT: Analyzes documentation structure and links")
    print("STRENGTH: Documentation impact analysis, link validation")
    print()
    print("Examples:")
    print("  - Find all docs referencing 'git-guidelines.md'")
    print("  - Detect broken internal links")
    print("  - Build documentation dependency graph")
    print("  - Auto-complete document links")
    print("  - Validate heading anchors exist")
    print()
    
    print("CODE LSP (jdtls, pyright, etc.)")
    print("-" * 80)
    print("WHAT: Analyzes code semantics and relationships")
    print("STRENGTH: Code impact analysis, refactoring, type checking")
    print()
    print("Examples:")
    print("  - Find all callers of a Java method")
    print("  - Get type hierarchy of a class")
    print("  - Rename symbol across entire codebase")
    print("  - Find implementations of an interface")
    print("  - Validate types and imports")
    print()
    
    print("COMBINED POWER")
    print("-" * 80)
    print("Use BOTH for complete analysis:")
    print()
    print("Scenario: Refactor authentication system")
    print()
    print("  1. Code LSP (Java):")
    print("     → Find all classes using AuthService (75 files)")
    print()
    print("  2. Markdown LSP:")
    print("     → Find all docs mentioning 'authentication' (8 docs)")
    print()
    print("  3. Impact Report:")
    print("     CODE: 75 Java files need updates")
    print("     DOCS: 8 documentation files need updates")
    print("     TOTAL: 83 files affected by refactoring")
    print()
    print("="*80)


def practical_examples():
    """Show practical examples for olaf-code-mapper"""
    
    print("\n" + "="*80)
    print("PRACTICAL EXAMPLES FOR OLAF-CODE-MAPPER")
    print("="*80)
    print()
    
    examples = [
        {
            "title": "Example 1: Validate Practice Links",
            "code": """
# Find all broken links in .olaf/data/practices/
markdown_lsp.find_diagnostics('.olaf/data/practices/')

Result:
ERROR: .olaf/data/practices/standards/code-review.md:42
  Link target not found: [Testing Guide](../guidances/testing.md)
  
ERROR: .olaf/data/practices/guidances/git/git-guidelines.md:15
  Heading anchor not found: [See commits](#commit-format)
            """
        },
        {
            "title": "Example 2: Documentation Impact Analysis",
            "code": """
# Question: "If I rename git-guidelines.md, what breaks?"
references = markdown_lsp.find_references('.olaf/data/practices/guidances/git/git-guidelines.md')

Result:
Found 7 references:
  1. README.md:45 → Link
  2. CONTRIBUTING.md:23 → Link  
  3. code-review-guidelines.md:67 → Link
  4. universal-coding-standards.md:12 → Link
  5. integration-testing-standards.md:8 → Link
  6. .github/instructions/intent-based-context.md:34 → Link
  7. STARTER-GUIDE.md:89 → Link

Impact: Need to update 7 files if renamed
            """
        },
        {
            "title": "Example 3: Build Documentation Graph",
            "code": """
# Build complete documentation dependency graph
docs = markdown_lsp.workspace_symbols('*.md')
graph = {}

for doc in docs:
    links = markdown_lsp.get_document_links(doc)
    graph[doc] = links

Output:
README.md
  ├─> CONTRIBUTING.md
  ├─> STARTER-GUIDE.md
  └─> .olaf/data/practices/guidances/git/git-guidelines.md

CONTRIBUTING.md
  ├─> code-review-guidelines.md
  └─> testing-standards.md

[Orphaned - no incoming links]:
  - .olaf/data/kb/legacy/old-practice.md (DELETE?)
            """
        }
    ]
    
    for ex in examples:
        print(f"\n{ex['title']}")
        print("-" * 80)
        print(ex['code'])


if __name__ == '__main__':
    print(__doc__)
    print()
    
    print("MARKDOWN LSP CAPABILITIES")
    print("=" * 80)
    for feature, details in MARKDOWN_LSP_FEATURES.items():
        print(f"\n{feature}")
        print(f"{details['description']}")
        print(f"\nUse Cases:")
        for uc in details['use_cases']:
            print(f"  • {uc}")
    
    print("\n\n")
    compare_markdown_vs_code_lsp()
    practical_examples()
    
    print("\n" + "="*80)
    print("BOTTOM LINE")
    print("="*80)
    print()
    print("Markdown LSP is perfect for:")
    print("  - Validating your .olaf/data/practices/ documentation")
    print("  - Finding broken links in knowledge base")
    print("  - Impact analysis when renaming/moving docs")
    print("  - Building documentation dependency graphs")
    print("  - Auto-generating table of contents")
    print()
    print("Combined with Code LSP:")
    print("  -> Analyze BOTH code AND documentation together")
    print("  -> 'Show me all code + docs affected by this refactoring'")
    print()
