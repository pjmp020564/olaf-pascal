#!/usr/bin/env python3
"""
Example usage of the code mapper
"""

from code_mapper.mapper import CodeMapper
from code_mapper.config import MapperConfig
from code_mapper.formatters import JSONFormatter, TextFormatter, MarkdownFormatter

def example_basic():
    """Basic usage example"""
    config = MapperConfig(
        max_depth=3,
        verbose=True
    )
    
    mapper = CodeMapper(config)
    results = mapper.map_paths(['.'])
    
    formatter = TextFormatter()
    print(formatter.format(results))


def example_json_output():
    """JSON output example"""
    config = MapperConfig(
        languages=['python', 'javascript'],
        include_comments=True
    )
    
    mapper = CodeMapper(config)
    results = mapper.map_paths(['src'])
    
    formatter = JSONFormatter()
    print(formatter.format(results))


def example_markdown_doc():
    """Generate markdown documentation"""
    config = MapperConfig(
        max_depth=2,
        languages=['python']
    )
    
    mapper = CodeMapper(config)
    results = mapper.map_paths(['.'])
    
    formatter = MarkdownFormatter()
    output = formatter.format(results)
    
    with open('CODE_STRUCTURE.md', 'w') as f:
        f.write(output)
    
    print("Documentation written to CODE_STRUCTURE.md")


if __name__ == '__main__':
    # Run examples
    print("=" * 60)
    print("Example 1: Basic text output")
    print("=" * 60)
    example_basic()
    
    print("\n" + "=" * 60)
    print("Example 2: JSON output")
    print("=" * 60)
    example_json_output()
    
    print("\n" + "=" * 60)
    print("Example 3: Generate markdown documentation")
    print("=" * 60)
    example_markdown_doc()
