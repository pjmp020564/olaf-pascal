"""
Template engine for documentation generation
Replaces placeholders in templates with actual code-derived content
"""
import re
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger('strands')


class TemplateEngine:
    """Engine to process templates with placeholders and generate documentation"""
    
    def __init__(self, templates_dir: str = None):
        """Initialize with templates directory"""
        if templates_dir is None:
            # Default to templates/external-docs relative to this file
            templates_dir = Path(__file__).parent.parent / 'templates' / 'external-docs'
        self.templates_dir = Path(templates_dir)
        logger.info(f"TemplateEngine initialized with templates_dir: {self.templates_dir}")
    
    def load_template(self, template_name: str) -> str:
        """Load a template file"""
        template_path = self.templates_dir / f"TEMPLATE_{template_name}"
        if not template_path.exists():
            logger.warning(f"Template not found: {template_path}")
            return ""
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        logger.info(f"Loaded template: {template_name} ({len(content)} chars)")
        return content
    
    def load_use_cases_config(self, config_path: Optional[str] = None) -> Optional[Dict]:
        """Load use cases configuration if provided"""
        if config_path and Path(config_path).exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            # Support both 'expected_use_cases' (new format) and 'use_cases' (old format)
            use_cases_count = len(config.get('expected_use_cases', config.get('use_cases', [])))
            logger.info(f"Loaded use cases config with {use_cases_count} use cases")
            return config
        return None
    
    def render_template(self, template: str, data: Dict[str, Any]) -> str:
        """
        Render template by replacing placeholders with data
        Supports:
        - Simple placeholders: {{VARIABLE_NAME}}
        - Loops: {{#EACH_ITEM}}...{{/EACH_ITEM}}
        """
        result = template
        
        # Handle loops first (e.g., {{#EACH_USE_CASE}}...{{/EACH_USE_CASE}})
        result = self._process_loops(result, data)
        
        # Replace simple placeholders
        for key, value in data.items():
            placeholder = f"{{{{{key}}}}}"
            if placeholder in result:
                # Convert value to string, handle None
                str_value = str(value) if value is not None else ""
                result = result.replace(placeholder, str_value)
        
        # Clean up any remaining unreplaced placeholders
        result = self._clean_unreplaced_placeholders(result)
        
        return result
    
    def _process_loops(self, template: str, data: Dict[str, Any]) -> str:
        """Process loop constructs in template"""
        # Pattern: {{#EACH_SOMETHING}}...{{/EACH_SOMETHING}}
        loop_pattern = r'\{\{#EACH_(\w+)\}\}(.*?)\{\{/EACH_\1\}\}'
        
        def replace_loop(match):
            loop_var = match.group(1)
            loop_template = match.group(2)
            
            # Look for data with this loop variable (e.g., EACH_USE_CASE -> use_cases)
            data_key = loop_var.lower()
            if data_key not in data:
                logger.warning(f"Loop data not found for: {loop_var}")
                return ""
            
            items = data[data_key]
            if not isinstance(items, list):
                logger.warning(f"Loop data is not a list: {loop_var}")
                return ""
            
            # Render loop template for each item
            rendered_items = []
            for i, item in enumerate(items):
                item_rendered = loop_template
                # Replace placeholders in loop template
                for key, value in item.items():
                    placeholder = f"{{{{{key}}}}}"
                    str_value = str(value) if value is not None else ""
                    item_rendered = item_rendered.replace(placeholder, str_value)
                rendered_items.append(item_rendered)
            
            return '\n'.join(rendered_items)
        
        return re.sub(loop_pattern, replace_loop, template, flags=re.DOTALL)
    
    def _clean_unreplaced_placeholders(self, text: str) -> str:
        """Remove or comment out unreplaced placeholders"""
        # Remove simple unreplaced placeholders
        text = re.sub(r'\{\{[A-Z_]+\}\}', '', text)
        # Remove empty sections (multiple newlines)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text
    
    def get_template_structure(self, template_name: str) -> Dict[str, Any]:
        """Extract structure from template (placeholders, sections)"""
        template = self.load_template(template_name)
        
        # Extract all placeholders
        placeholders = re.findall(r'\{\{([A-Z_]+)\}\}', template)
        unique_placeholders = sorted(set(placeholders))
        
        # Extract sections (markdown headers)
        sections = re.findall(r'^#+\s+(.+)$', template, re.MULTILINE)
        
        # Find loops
        loops = re.findall(r'\{\{#EACH_(\w+)\}\}', template)
        
        return {
            'template_name': template_name,
            'placeholders': unique_placeholders,
            'sections': sections,
            'loops': loops,
            'total_placeholders': len(unique_placeholders),
            'requires_loops': len(loops) > 0
        }


def build_prompt_for_placeholder(
    placeholder_name: str,
    code_evidence: str,
    context: Dict[str, Any],
    template_section: str = ""
) -> str:
    """
    Build AI prompt to fill a specific placeholder
    
    Args:
        placeholder_name: Name of placeholder to fill (e.g., 'PROJECT_NAME')
        code_evidence: Actual code snippets related to this placeholder
        context: Additional context (repo structure, technologies, etc.)
        template_section: The template section containing this placeholder (with EXAMPLE)
    
    Returns:
        Prompt string for AI
    """
    
    # Base prompt with template example
    base_prompt = f"""You are filling the placeholder '{{{{placeholder_name}}}}' in documentation.

TEMPLATE SECTION WITH EXAMPLE:
{template_section}

Follow the EXAMPLE FORMAT exactly. Extract information from actual code only.

Code Evidence:
{code_evidence}

Generate content for {{{{placeholder_name}}}}:"""
    
    # Placeholder-specific instructions
    specific_prompts = {
        'ERROR_HIERARCHY_TREE': """
Generate an ASCII tree diagram showing ALL custom exception/error classes.
Use EXACTLY this format:
```
Error
├── FirstException
├── SecondException
├── ThirdException
└── LastException
```
Find all error/exception classes in the code and organize them hierarchically.""",
        
        'ERROR_RESPONSE_JSON_EXAMPLE': """
Generate actual error response JSON structure from error handling middleware.
Include: error name, message format, HTTP status code, timestamp.
Use EXACTLY this format:
```json
{{
  "error": {{
    "name": "ExceptionName",
    "message": "Error message template",
    "status": 404,
    "timestamp": "2025-10-22T20:53:00Z"
  }}
}}
```
Extract from actual error middleware code.""",
        
        'CACHE_KEY_PATTERNS': """
Show actual cache key patterns used in the code.
Format as JavaScript code examples:
```javascript
// Pattern description
const keyName = `pattern_${variable}`;
```
Extract from actual caching implementation.""",
        
        'MERMAID_SEQUENCE_DIAGRAM': """
Generate Mermaid sequence diagram using ACTUAL class/function names from code.
Format:
```mermaid
sequenceDiagram
    participant ActualClassName1
    participant ActualClassName2
    
    ActualClassName1->>ActualClassName2: actualMethodName()
    ActualClassName2-->>ActualClassName1: return value
```
Use real names from the code evidence provided.""",
    }
    
    specific = specific_prompts.get(placeholder_name, "")
    
    return f"""{base_prompt}

{specific}

CRITICAL RULES:
1. Use ACTUAL names, values, and patterns from code
2. Follow the EXAMPLE FORMAT in the template exactly
3. Cite source files for all claims
4. No generic placeholders or assumptions
5. If not found in code, state "Not found in codebase"
"""
