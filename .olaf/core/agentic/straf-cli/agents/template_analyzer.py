"""
Template Analyzer for External Documentation

This module analyzes reference documentation templates to extract:
- Section structure (headers and hierarchy)
- Mermaid diagram locations and complexity
- Content depth and detail requirements
- Required subsections and topics
"""

import os
import re
from typing import Dict, List, Any
from pathlib import Path


class TemplateAnalyzer:
    """Analyzes reference documentation to extract structure and requirements"""
    
    def __init__(self, template_dir: str = None):
        """
        Initialize template analyzer
        
        Args:
            template_dir: Path to directory containing reference templates
        """
        if template_dir is None:
            # Default to templates directory in strands-cli
            # Go up from agents/ to strands-cli/ then to templates/
            template_dir = os.path.join(
                os.path.dirname(__file__),
                '..',
                'templates',
                'external-docs'
            )
        
        self.template_dir = os.path.abspath(template_dir)
        self.templates = {}
    
    def load_template(self, doc_name: str) -> Dict[str, Any]:
        """
        Load and analyze a template file
        
        Args:
            doc_name: Name of document (e.g., 'architecture.md')
        
        Returns:
            Template analysis dictionary
        """
        template_path = os.path.join(self.template_dir, doc_name)
        
        if not os.path.exists(template_path):
            return None
        
        with open(template_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        analysis = {
            'path': template_path,
            'sections': self._extract_sections(content),
            'mermaid_diagrams': self._extract_mermaid_info(content),
            'content_length': len(content),
            'line_count': len(content.split('\n')),
            'has_code_examples': '```' in content,
            'structure_summary': self._generate_structure_summary(content)
        }
        
        self.templates[doc_name] = analysis
        return analysis
    
    def _extract_sections(self, content: str) -> List[Dict]:
        """
        Extract section headers and hierarchy
        
        Returns:
            List of section dictionaries with title, level, subsections
        """
        sections = []
        lines = content.split('\n')
        current_h2 = None
        current_h3 = None
        
        for line in lines:
            # Level 1 header (# Title)
            if line.startswith('# ') and not line.startswith('## '):
                sections.append({
                    'level': 1,
                    'title': line.replace('# ', '').strip(),
                    'subsections': []
                })
            
            # Level 2 header (## Title)
            elif line.startswith('## ') and not line.startswith('### '):
                current_h2 = {
                    'level': 2,
                    'title': line.replace('## ', '').strip(),
                    'subsections': []
                }
                sections.append(current_h2)
                current_h3 = None
            
            # Level 3 header (### Title)
            elif line.startswith('### ') and not line.startswith('#### '):
                current_h3 = {
                    'level': 3,
                    'title': line.replace('### ', '').strip(),
                    'subsections': []
                }
                if current_h2:
                    current_h2['subsections'].append(current_h3)
                else:
                    sections.append(current_h3)
            
            # Level 4 header (#### Title)
            elif line.startswith('#### '):
                h4 = {
                    'level': 4,
                    'title': line.replace('#### ', '').strip()
                }
                if current_h3:
                    current_h3['subsections'].append(h4)
                elif current_h2:
                    current_h2['subsections'].append(h4)
                else:
                    sections.append(h4)
        
        return sections
    
    def _extract_mermaid_info(self, content: str) -> List[Dict]:
        """
        Extract Mermaid diagram information
        
        Returns:
            List of Mermaid diagram metadata
        """
        diagrams = []
        lines = content.split('\n')
        in_mermaid = False
        current_diagram = None
        current_section = None
        
        # Track current section for context
        for line in lines:
            if line.startswith('## '):
                current_section = line.replace('## ', '').strip()
            
            if '```mermaid' in line:
                in_mermaid = True
                current_diagram = {
                    'section': current_section,
                    'lines': [],
                    'type': None
                }
            elif in_mermaid:
                if '```' in line and line.strip() == '```':
                    in_mermaid = False
                    if current_diagram:
                        diagrams.append(current_diagram)
                    current_diagram = None
                else:
                    if current_diagram:
                        current_diagram['lines'].append(line)
                        # Detect diagram type
                        if current_diagram['type'] is None:
                            if 'graph ' in line or 'graph\t' in line:
                                current_diagram['type'] = 'graph'
                            elif 'sequenceDiagram' in line:
                                current_diagram['type'] = 'sequence'
                            elif 'classDiagram' in line:
                                current_diagram['type'] = 'class'
        
        # Add complexity metrics
        for diagram in diagrams:
            diagram['complexity'] = len(diagram['lines'])
            diagram['has_subgraphs'] = any('subgraph' in line for line in diagram['lines'])
        
        return diagrams
    
    def _generate_structure_summary(self, content: str) -> Dict:
        """
        Generate summary of document structure
        
        Returns:
            Structure summary dictionary
        """
        sections = self._extract_sections(content)
        
        return {
            'total_sections': len([s for s in sections if s['level'] == 2]),
            'total_subsections': len([s for s in sections if s['level'] == 3]),
            'deepest_level': max([s['level'] for s in sections]) if sections else 0,
            'section_titles': [s['title'] for s in sections if s['level'] == 2]
        }
    
    def get_prompt_template(self, doc_name: str) -> str:
        """
        Generate prompt template based on reference doc structure
        
        Args:
            doc_name: Name of document (e.g., 'architecture.md')
        
        Returns:
            Formatted prompt template string
        """
        if doc_name not in self.templates:
            self.load_template(doc_name)
        
        if doc_name not in self.templates:
            return ""
        
        template = self.templates[doc_name]
        sections = template['sections']
        mermaid_diagrams = template['mermaid_diagrams']
        
        prompt = f"""REQUIRED DOCUMENT STRUCTURE (based on enterprise-quality reference):

TOTAL EXPECTED LENGTH: ~{template['content_length']} characters (~{template['line_count']} lines)

REQUIRED SECTIONS:
"""
        
        for section in sections:
            if section['level'] == 2:
                prompt += f"\n## {section['title']}\n"
                if section.get('subsections'):
                    for subsection in section['subsections']:
                        if isinstance(subsection, dict):
                            prompt += f"   ### {subsection['title']}\n"
                            if subsection.get('subsections'):
                                for subsubsection in subsection['subsections']:
                                    if isinstance(subsubsection, dict):
                                        prompt += f"      #### {subsubsection['title']}\n"
        
        if mermaid_diagrams:
            prompt += f"\n\nREQUIRED MERMAID DIAGRAMS ({len(mermaid_diagrams)} total):\n"
            for i, diagram in enumerate(mermaid_diagrams, 1):
                prompt += f"{i}. In section '{diagram['section']}' - {diagram['type']} diagram"
                prompt += f" ({diagram['complexity']} lines"
                if diagram['has_subgraphs']:
                    prompt += ", with subgraphs"
                prompt += ")\n"
        
        prompt += f"\n\nQUALITY REQUIREMENTS:\n"
        prompt += f"- Match or exceed reference length (~{template['content_length']} chars)\n"
        prompt += f"- Include ALL sections listed above\n"
        prompt += f"- Generate complex Mermaid diagrams as shown\n"
        prompt += f"- Provide enterprise-level operational details\n"
        prompt += f"- Include production deployment information\n"
        prompt += f"- Document security, performance, and scalability\n"
        
        return prompt


if __name__ == '__main__':
    # Test the analyzer
    analyzer = TemplateAnalyzer()
    
    for doc in ['index.md', 'architecture.md', 'control-flow.md', 'use-cases.md']:
        print(f"\n{'='*80}")
        print(f"Analyzing: {doc}")
        print('='*80)
        
        template = analyzer.load_template(doc)
        if template:
            print(f"Length: {template['content_length']} chars, {template['line_count']} lines")
            print(f"Sections: {template['structure_summary']['total_sections']}")
            print(f"Mermaid diagrams: {len(template['mermaid_diagrams'])}")
            print(f"\nSection titles:")
            for title in template['structure_summary']['section_titles']:
                print(f"  - {title}")
        else:
            print("Template not found!")
