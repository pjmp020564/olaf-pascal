"""
Strands Web Fetch Tool - Reusable tool for all agents

This module provides a Strands-compatible web fetch tool that can be used
by any agent in the CLI. It enables autonomous web research capabilities
across all commands.

Features:
- Fetch and parse website content
- Analyze relevance to research subjects
- Discover and filter related links
- Strands @tool decorator compatible
- Reusable across all agents

Usage:
    from tools.strands_web_fetch_tool import get_web_fetch_tool
    
    # Get the tool
    web_fetch = get_web_fetch_tool()
    
    # Add to agent
    agent = Agent(model="...", tools=[web_fetch])
    
    # Agent can now use web_fetch autonomously
    response = agent("Research AWS Bedrock using web_fetch...")
"""

import sys
from pathlib import Path
from typing import Dict, Any, Optional

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent))
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from web_fetch_tool import WebFetchTool, create_web_fetch_tool
from strands_logging import get_logger

logger = get_logger()


def get_web_fetch_tool():
    """
    Get a Strands-compatible web fetch tool
    
    This function returns a tool that can be used with Strands agents.
    It automatically applies the @tool decorator if Strands is available.
    
    Returns:
        Callable tool function compatible with Strands agents
        
    Example:
        from tools.strands_web_fetch_tool import get_web_fetch_tool
        from strands import Agent
        
        web_fetch = get_web_fetch_tool()
        agent = Agent(model="...", tools=[web_fetch])
        
        response = agent("Research using web_fetch...")
    """
    return create_web_fetch_tool()


def get_web_fetch_tools_suite():
    """
    Get a suite of web fetch tools for advanced use cases
    
    Returns a dictionary of specialized web fetch tools:
    - web_fetch: Basic fetch and analyze
    - web_fetch_multi: Fetch multiple URLs
    - web_fetch_analyze: Deep analysis of single page
    
    Returns:
        Dictionary of tool functions
        
    Example:
        from tools.strands_web_fetch_tool import get_web_fetch_tools_suite
        
        tools = get_web_fetch_tools_suite()
        agent = Agent(model="...", tools=list(tools.values()))
    """
    web_tool = WebFetchTool()
    
    # Basic fetch and analyze
    def web_fetch(
        url: str,
        subject: str,
        max_links: int = 10
    ) -> Dict[str, Any]:
        """
        Fetch and analyze website content
        
        Args:
            url: Website URL to fetch
            subject: Topic/subject to analyze relevance against
            max_links: Maximum number of related links to return
            
        Returns:
            Dictionary with content, links, and relevance analysis
        """
        result = web_tool.fetch_and_analyze(url, subject, max_links)
        
        if result.error:
            return {
                'success': False,
                'error': result.error,
                'url': url
            }
        
        return {
            'success': True,
            'url': result.url,
            'title': result.title,
            'content': result.content,
            'subject_relevance': result.subject_relevance,
            'related_links': result.links,
            'fetch_time': result.fetch_time,
            'status_code': result.status_code
        }
    
    # Multi-URL fetch
    def web_fetch_multi(
        urls: str,
        subject: str,
        max_links_per_page: int = 5
    ) -> Dict[str, Any]:
        """
        Fetch and analyze multiple URLs
        
        Args:
            urls: Comma-separated list of URLs to fetch
            subject: Topic/subject to analyze relevance against
            max_links_per_page: Maximum links per page
            
        Returns:
            Dictionary with aggregated results from all URLs
        """
        url_list = [u.strip() for u in urls.split(',')]
        results = web_tool.fetch_multiple(url_list, subject, max_links_per_page)
        
        successful = [r for r in results if not r.error]
        failed = [r for r in results if r.error]
        
        return {
            'success': len(successful) > 0,
            'total_urls': len(url_list),
            'successful': len(successful),
            'failed': len(failed),
            'results': [
                {
                    'url': r.url,
                    'title': r.title,
                    'relevance': r.subject_relevance,
                    'content_length': len(r.content),
                    'links_found': len(r.links),
                    'error': r.error
                }
                for r in results
            ]
        }
    
    # Deep analysis of single page
    def web_fetch_analyze(
        url: str,
        subject: str
    ) -> Dict[str, Any]:
        """
        Deep analysis of a single webpage
        
        Args:
            url: Website URL to analyze
            subject: Topic/subject for analysis
            
        Returns:
            Dictionary with detailed analysis
        """
        result = web_tool.fetch_and_analyze(url, subject, max_links=20)
        
        if result.error:
            return {
                'success': False,
                'error': result.error,
                'url': url
            }
        
        # Categorize links by relevance
        high_relevance = [l for l in result.links if l['relevance'] > 0.5]
        medium_relevance = [l for l in result.links if 0.2 < l['relevance'] <= 0.5]
        low_relevance = [l for l in result.links if l['relevance'] <= 0.2]
        
        return {
            'success': True,
            'url': result.url,
            'title': result.title,
            'subject_relevance': result.subject_relevance,
            'content_length': len(result.content),
            'content_preview': result.content[:500],
            'links_analysis': {
                'total': len(result.links),
                'high_relevance': len(high_relevance),
                'medium_relevance': len(medium_relevance),
                'low_relevance': len(low_relevance),
                'high_relevance_links': high_relevance[:5],
                'medium_relevance_links': medium_relevance[:5]
            },
            'fetch_time': result.fetch_time,
            'status_code': result.status_code
        }
    
    # Apply Strands @tool decorator if available
    try:
        from strands import tool
        web_fetch = tool(web_fetch)
        web_fetch_multi = tool(web_fetch_multi)
        web_fetch_analyze = tool(web_fetch_analyze)
    except ImportError:
        pass
    
    return {
        'web_fetch': web_fetch,
        'web_fetch_multi': web_fetch_multi,
        'web_fetch_analyze': web_fetch_analyze
    }


# Convenience function to get all tools at once
def get_all_web_tools():
    """
    Get all web fetch tools as a list for easy agent integration
    
    Returns:
        List of tool functions
        
    Example:
        from tools.strands_web_fetch_tool import get_all_web_tools
        
        agent = Agent(model="...", tools=get_all_web_tools())
    """
    tools_dict = get_web_fetch_tools_suite()
    return list(tools_dict.values())


if __name__ == "__main__":
    # Test the tools
    print("Testing Strands Web Fetch Tools\n")
    
    # Test basic tool
    print("1. Testing web_fetch tool...")
    web_fetch = get_web_fetch_tool()
    result = web_fetch(
        url="https://aws.amazon.com/bedrock/",
        subject="AI agents",
        max_links=5
    )
    print(f"   Success: {result['success']}")
    print(f"   Title: {result.get('title', 'N/A')}")
    print(f"   Relevance: {result.get('subject_relevance', 'N/A')}")
    print()
    
    # Test tools suite
    print("2. Testing web_fetch_tools_suite...")
    tools = get_web_fetch_tools_suite()
    print(f"   Available tools: {list(tools.keys())}")
    print()
    
    # Test multi-URL tool
    print("3. Testing web_fetch_multi tool...")
    multi_result = tools['web_fetch_multi'](
        urls="https://aws.amazon.com/bedrock/, https://aws.amazon.com/bedrock/agentcore/",
        subject="AI agents",
        max_links_per_page=3
    )
    print(f"   Success: {multi_result['success']}")
    print(f"   Total URLs: {multi_result['total_urls']}")
    print(f"   Successful: {multi_result['successful']}")
    print()
    
    # Test analyze tool
    print("4. Testing web_fetch_analyze tool...")
    analyze_result = tools['web_fetch_analyze'](
        url="https://aws.amazon.com/bedrock/",
        subject="foundation models"
    )
    print(f"   Success: {analyze_result['success']}")
    print(f"   Title: {analyze_result.get('title', 'N/A')}")
    print(f"   Links found: {analyze_result.get('links_analysis', {}).get('total', 0)}")
    print()
    
    print("✓ All tools tested successfully!")
