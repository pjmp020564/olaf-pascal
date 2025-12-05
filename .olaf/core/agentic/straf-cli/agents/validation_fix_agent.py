"""
Validation Fix Agent - AI-Powered Documentation Fixer

This agent reads the VALIDATION_REPORT.md and intelligently fixes
documentation issues using AI, including:
- Language-specific documentation standards (GoDoc vs JSDoc vs JavaDoc)
- Missing source citations
- Unverifiable claims
- Invented information
- Invalid Mermaid diagrams
- Generic descriptions

Workflow:
1. Read VALIDATION_REPORT.md
2. Parse specific issues
3. Load affected documentation files
4. Use AI to fix each issue intelligently
5. Update documentation files
6. Generate fixes summary report
"""

import boto3
import json
import os
import re
from typing import Dict, List, Tuple, Any, Optional
from pathlib import Path
from botocore.config import Config
import logging

logger = logging.getLogger('strands')

# Bedrock configuration
BEDROCK_CONFIG = Config(
    read_timeout=900,
    connect_timeout=60,
    retries={'max_attempts': 3, 'mode': 'adaptive'}
)


class ValidationFixAgent:
    """AI-powered agent that fixes documentation based on validation report"""
    
    def __init__(self, model_id: str, profile_name: str = 'bedrock', region: str = 'us-east-1'):
        """
        Initialize the validation fix agent
        
        Args:
            model_id: Bedrock model ID
            profile_name: AWS profile name
            region: AWS region
        """
        self.model_id = model_id
        self.profile_name = profile_name
        self.region = region
        
        # Initialize Bedrock client
        session = boto3.Session(profile_name=profile_name)
        self.bedrock = session.client(
            service_name='bedrock-runtime',
            region_name=region,
            config=BEDROCK_CONFIG
        )
        
        self.fixes_applied = []
        self.total_tokens = 0
    
    @staticmethod
    def get_language_aware_validation_prompt(language: str) -> str:
        """
        Get language-specific validation prompt section
        
        Args:
            language: Detected project language (go, python, java, etc.)
            
        Returns:
            Language-specific validation instructions
        """
        doc_standards = {
            'go': {
                'name': 'GoDoc',
                'format': '// Package name provides...\n// Function description',
                'check': 'GoDoc comment format (// style)',
                'wrong_standards': ['JSDoc', 'JavaDoc', 'Python docstrings']
            },
            'python': {
                'name': 'Python Docstrings',
                'format': '"""Triple-quoted docstrings"""',
                'check': 'Python docstring completeness',
                'wrong_standards': ['JSDoc', 'JavaDoc', 'GoDoc']
            },
            'java': {
                'name': 'JavaDoc',
                'format': '/** JavaDoc comment */',
                'check': 'JavaDoc tag completeness (@param, @return)',
                'wrong_standards': ['JSDoc', 'GoDoc', 'Python docstrings']
            },
            'javascript': {
                'name': 'JSDoc',
                'format': '/** JSDoc comment */',
                'check': 'JSDoc tag completeness (@param, @returns)',
                'wrong_standards': ['JavaDoc', 'GoDoc', 'Python docstrings']
            },
            'typescript': {
                'name': 'TSDoc',
                'format': '/** TSDoc comment */',
                'check': 'TSDoc tag completeness',
                'wrong_standards': ['JSDoc', 'GoDoc', 'Python docstrings']
            },
            'csharp': {
                'name': 'XML Documentation',
                'format': '/// <summary>...</summary>',
                'check': 'XML doc tag completeness',
                'wrong_standards': ['JSDoc', 'JavaDoc', 'GoDoc']
            },
        }
        
        lang_info = doc_standards.get(language, {
            'name': 'inline comments',
            'format': 'Language-appropriate comments',
            'check': 'Code comment quality',
            'wrong_standards': ['JSDoc', 'JavaDoc', 'GoDoc']
        })
        
        return f"""
## {lang_info['name'].upper()} QUALITY ASSESSMENT

**Project Language**: {language.upper()}
**Expected Documentation Standard**: {lang_info['name']}
**Format**: {lang_info['format']}

### Documentation Assessment Criteria
- ✅ Check for proper {lang_info['check']}
- ❌ REJECT references to: {', '.join(lang_info['wrong_standards'])} (wrong for this language)
- ✅ Verify documentation follows {language} conventions

**CRITICAL**: This is a {language.upper()} project. Any validation mentioning {', '.join(lang_info['wrong_standards'])} 
is INCORRECT and should be flagged as a validation error.
"""
    
    def fix_documentation(
        self,
        validation_report_path: str,
        docs_dir: str,
        repo_path: str
    ) -> Dict[str, Any]:
        """
        Fix documentation based on validation report
        
        Args:
            validation_report_path: Path to VALIDATION_REPORT.md
            docs_dir: Directory containing documentation files
            repo_path: Path to repository root
            
        Returns:
            Dictionary with fix results
        """
        logger.info("🔧 Starting AI-powered validation fixes...")
        
        # 1. Read and parse validation report
        issues = self._parse_validation_report(validation_report_path)
        logger.info(f"  Found {len(issues)} issue categories in validation report")
        
        if not issues:
            logger.info("  No issues to fix")
            return {
                'success': True,
                'fixes_applied': 0,
                'issues_found': 0,
                'docs_fixed': [],
                'summary': 'No validation issues found',
                'tokens_used': 0
            }
        
        # 2. Detect project language
        language = self._detect_project_language(repo_path)
        logger.info(f"  Detected project language: {language}")
        
        # 3. Fix each documentation file
        docs_fixed = {}
        for doc_file in ['index.md', 'architecture.md', 'control-flow.md', 'use-cases.md']:
            doc_path = os.path.join(docs_dir, 'content', doc_file)
            if not os.path.exists(doc_path):
                continue
            
            logger.info(f"  Processing {doc_file}...")
            
            # Read current content
            with open(doc_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Apply AI fixes
            fixed_content, fixes = self._fix_document_with_ai(
                content=content,
                filename=doc_file,
                issues=issues,
                language=language,
                repo_path=repo_path
            )
            
            if fixes:
                # Write fixed content
                with open(doc_path, 'w', encoding='utf-8') as f:
                    f.write(fixed_content)
                
                docs_fixed[doc_file] = fixes
                logger.info(f"  ✅ Fixed {len(fixes)} issues in {doc_file}")
        
        # 4. Generate fixes summary
        total_fixes = sum(len(fixes) for fixes in docs_fixed.values())
        logger.info(f"  ✅ Total fixes applied: {total_fixes}")
        
        return {
            'success': True,
            'fixes_applied': total_fixes,
            'issues_found': len(issues),
            'docs_fixed': list(docs_fixed.keys()),
            'summary': f"Applied {total_fixes} AI-powered fixes across {len(docs_fixed)} documents",
            'details': docs_fixed,
            'tokens_used': self.total_tokens
        }
    
    def _parse_validation_report(self, report_path: str) -> List[Dict[str, Any]]:
        """
        Parse validation report to extract specific issues
        
        Args:
            report_path: Path to VALIDATION_REPORT.md
            
        Returns:
            List of issues with categories
        """
        if not os.path.exists(report_path):
            logger.warning(f"Validation report not found: {report_path}")
            return []
        
        with open(report_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        issues = []
        
        # Extract issue categories from actual validation report format
        issue_patterns = {
            'jsdoc_wrong_language': r'(?i)jsdoc.*?(?:go|golang).*?repository',
            'wrong_doc_standard': r'(?i)(?:jsdoc|javadoc|python docstring).*?(?:not applicable|wrong|incorrect)',
            'missing_citations': r'(?i)missing file path citations',
            'unverifiable_claims': r'(?i)unverifiable claims',
            'invented_info': r'(?i)potential fabrications',
            'mermaid_errors': r'(?i)parse error on line.*?expecting',
            'no_source_attribution': r'(?i)claims made without source files',
        }
        
        for category, pattern in issue_patterns.items():
            matches = re.findall(pattern, content, re.DOTALL | re.IGNORECASE)
            if matches:
                issues.append({
                    'category': category,
                    'severity': 'high' if category in ['invented_info', 'missing_citations'] else 'medium',
                    'description': matches[0][:500]  # First 500 chars
                })
        
        return issues
    
    def _detect_project_language(self, repo_path: str) -> str:
        """
        Detect primary programming language of project
        
        Args:
            repo_path: Path to repository
            
        Returns:
            Language name (go, python, java, javascript, csharp, etc.)
        """
        # Count file extensions
        extensions = {}
        for root, dirs, files in os.walk(repo_path):
            # Skip hidden and common non-source directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', 'vendor', '__pycache__']]
            
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                extensions[ext] = extensions.get(ext, 0) + 1
        
        # Map extensions to languages
        language_map = {
            '.go': 'go',
            '.py': 'python',
            '.java': 'java',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.cs': 'csharp',
            '.cpp': 'cpp',
            '.c': 'c',
            '.rb': 'ruby',
            '.rs': 'rust',
        }
        
        # Find most common language
        max_count = 0
        detected_lang = 'unknown'
        for ext, count in extensions.items():
            if ext in language_map and count > max_count:
                max_count = count
                detected_lang = language_map[ext]
        
        return detected_lang
    
    def _fix_document_with_ai(
        self,
        content: str,
        filename: str,
        issues: List[Dict[str, Any]],
        language: str,
        repo_path: str
    ) -> Tuple[str, List[str]]:
        """
        Use AI to fix documentation based on validation issues
        
        Args:
            content: Current document content
            filename: Name of document file
            issues: List of validation issues
            language: Detected project language
            repo_path: Path to repository
            
        Returns:
            Tuple of (fixed_content, list_of_fixes_applied)
        """
        # Build prompt
        issues_summary = "\n".join([
            f"- {issue['category']}: {issue['description'][:200]}"
            for issue in issues
        ])
        
        doc_standards = self._get_doc_standards(language)
        
        # Get wrong standards to remove
        wrong_standards = self._get_wrong_standards(language)
        
        system_prompt = f"""You are a technical documentation expert who fixes documentation quality issues.

Your task is to fix the provided markdown documentation based on validation issues.

CRITICAL RULES:
1. **LANGUAGE-SPECIFIC DOCS**: This is a {language.upper()} project using {doc_standards}
2. **REMOVE WRONG STANDARDS**: Delete ALL references to {', '.join(wrong_standards)} - these are WRONG for {language}
3. **FIX DOC STANDARD SECTIONS**: If there's a section about "JSDoc" or other wrong standards, either:
   - Remove it completely (if not applicable)
   - Replace with correct {doc_standards} section
   - Mark as "NOT APPLICABLE - {language} uses {doc_standards}"
4. Add source file citations where claims are made without evidence
5. Remove or mark unverifiable claims as "inferred" or "likely"
6. Fix Mermaid diagram syntax errors (fix brackets, remove special chars like &)
7. Keep all existing good content - only fix issues
8. Maintain markdown formatting
9. Do NOT invent new information
10. If you cannot verify a claim, either remove it or add "Note: This is inferred from project structure"

WRONG DOCUMENTATION STANDARDS FOR {language.upper()}:
{', '.join(wrong_standards)} ← DELETE these if mentioned

CORRECT DOCUMENTATION STANDARD:
{doc_standards} ← This is what {language} uses

Return ONLY the fixed markdown content, no explanations."""

        user_prompt = f"""Fix this {filename} documentation based on these validation issues:

VALIDATION ISSUES:
{issues_summary}

PROJECT LANGUAGE: {language}
EXPECTED DOC STANDARD: {doc_standards}

CURRENT DOCUMENT:
{content}

Return the fixed markdown content:"""

        # Call AI
        try:
            response = self.bedrock.invoke_model(
                modelId=self.model_id,
                contentType='application/json',
                accept='application/json',
                body=json.dumps({
                    'anthropic_version': 'bedrock-2023-05-31',
                    'max_tokens': 16000,
                    'system': system_prompt,
                    'messages': [
                        {'role': 'user', 'content': user_prompt}
                    ],
                    'temperature': 0.3
                })
            )
            
            result = json.loads(response['body'].read())
            fixed_content = result['content'][0]['text']
            
            # Track tokens
            self.total_tokens += result['usage']['input_tokens'] + result['usage']['output_tokens']
            
            # Detect what was fixed
            fixes_applied = self._detect_changes(content, fixed_content, issues)
            
            return fixed_content, fixes_applied
            
        except Exception as e:
            logger.error(f"Error calling AI for {filename}: {e}")
            return content, []
    
    def _get_doc_standards(self, language: str) -> str:
        """Get documentation standard name for language"""
        standards = {
            'go': 'GoDoc',
            'python': 'Python docstrings',
            'java': 'JavaDoc',
            'javascript': 'JSDoc',
            'typescript': 'TSDoc',
            'csharp': 'XML Documentation Comments',
            'cpp': 'Doxygen',
            'c': 'Doxygen',
            'rust': 'rustdoc',
        }
        return standards.get(language, 'inline comments')
    
    def _get_wrong_standards(self, language: str) -> List[str]:
        """Get list of wrong documentation standards for this language"""
        all_standards = ['JSDoc', 'JavaDoc', 'GoDoc', 'TSDoc', 'Python docstrings', 'XML Documentation', 'Doxygen', 'rustdoc']
        correct_standard = self._get_doc_standards(language)
        
        # Remove the correct one from the list
        wrong = [s for s in all_standards if not s.lower().startswith(correct_standard.lower().split()[0])]
        return wrong
    
    def _detect_changes(
        self,
        original: str,
        fixed: str,
        issues: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Detect what changes were made
        
        Args:
            original: Original content
            fixed: Fixed content
            issues: List of issues
            
        Returns:
            List of fix descriptions
        """
        fixes = []
        
        # Check for JSDoc removal (common fix)
        if 'JSDoc' in original and 'JSDoc' not in fixed:
            fixes.append("Removed incorrect JSDoc references")
        
        # Check for GoDoc addition
        if 'GoDoc' not in original and 'GoDoc' in fixed:
            fixes.append("Added correct GoDoc references")
        
        # Check for citation additions
        original_citations = len(re.findall(r'\[.*?\]\(vscode://file/', original))
        fixed_citations = len(re.findall(r'\[.*?\]\(vscode://file/', fixed))
        if fixed_citations > original_citations:
            fixes.append(f"Added {fixed_citations - original_citations} source citations")
        
        # Check for unverifiable claim markers
        if 'Note: This is inferred' in fixed and 'Note: This is inferred' not in original:
            fixes.append("Marked unverifiable claims")
        
        # Check for Mermaid fixes
        if 'mermaid' in original.lower():
            # Look for common fixes
            if 'K[Log & Exit' in original and 'K[Log and Exit' in fixed:
                fixes.append("Fixed Mermaid diagram syntax error")
        
        # If no specific fixes detected but content changed
        if not fixes and original != fixed:
            fixes.append("Applied general improvements")
        
        return fixes
