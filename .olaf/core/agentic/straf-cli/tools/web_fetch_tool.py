"""
Web Fetch Tool for AWS Strands Agents

This tool enables agents to:
1. Fetch and parse website content
2. Extract relevant information based on subject context
3. Discover related links on the page
4. Filter links by relevance to the subject

Usage:
    from web_fetch_tool import WebFetchTool
    
    tool = WebFetchTool()
    result = tool.fetch_and_analyze(
        url="https://example.com",
        subject="machine learning",
        max_links=10
    )
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from typing import Dict, List, Any, Optional
import logging
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class FetchResult:
    """Result of web fetch operation"""
    url: str
    title: str
    content: str
    links: List[Dict[str, str]]
    subject_relevance: float
    fetch_time: str
    status_code: int
    error: Optional[str] = None


class WebFetchTool:
    """
    Web Fetch Tool for extracting and analyzing web content
    
    Features:
    - Fetches webpage content with proper headers
    - Extracts main content (removes navigation, ads, etc.)
    - Identifies links and filters by relevance
    - Analyzes content relevance to a given subject
    - Handles errors gracefully
    """
    
    def __init__(
        self,
        timeout: int = 10,
        max_content_length: int = 50000,
        user_agent: Optional[str] = None
    ):
        """
        Initialize WebFetchTool
        
        Args:
            timeout: Request timeout in seconds
            max_content_length: Maximum content to fetch in bytes
            user_agent: Custom user agent string
        """
        self.timeout = timeout
        self.max_content_length = max_content_length
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        self.session = requests.Session()
        
        # Set comprehensive headers to handle cookies and verification
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0'
        })
        
        # Enable cookie jar for session persistence
        self.session.cookies.update({
            'cookie_consent': 'accepted',
            'gdpr_consent': 'accepted'
        })
    
    def fetch_and_analyze(
        self,
        url: str,
        subject: str,
        max_links: int = 10,
        extract_main_content: bool = True
    ) -> FetchResult:
        """
        Fetch webpage and analyze content relevance
        
        Args:
            url: URL to fetch
            subject: Subject/topic to analyze relevance against
            max_links: Maximum number of related links to return
            extract_main_content: Whether to extract main content only
            
        Returns:
            FetchResult with content, links, and relevance score
        """
        start_time = datetime.now()
        
        try:
            # Fetch the webpage
            response = self.session.get(
                url,
                timeout=self.timeout,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract title
            title = self._extract_title(soup)
            
            # Extract content
            if extract_main_content:
                content = self._extract_main_content(soup)
            else:
                content = self._extract_all_text(soup)
            
            # Extract and filter links
            links = self._extract_links(soup, url, subject, max_links)
            
            # Calculate relevance score
            relevance = self._calculate_relevance(content, subject)
            
            fetch_time = (datetime.now() - start_time).total_seconds()
            
            return FetchResult(
                url=url,
                title=title,
                content=content[:self.max_content_length],
                links=links,
                subject_relevance=relevance,
                fetch_time=f"{fetch_time:.2f}s",
                status_code=response.status_code
            )
            
        except requests.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            return FetchResult(
                url=url,
                title="",
                content="",
                links=[],
                subject_relevance=0.0,
                fetch_time=(datetime.now() - start_time).total_seconds(),
                status_code=0,
                error=str(e)
            )
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title"""
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text(strip=True)
        
        h1 = soup.find('h1')
        if h1:
            return h1.get_text(strip=True)
        
        return "Untitled"
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """
        Extract main content, removing navigation, sidebars, etc.
        """
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer"]):
            script.decompose()
        
        # Try to find main content areas
        main_content = None
        for selector in ['main', 'article', '[role="main"]', '.content', '.post']:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if main_content:
            text = main_content.get_text(separator='\n', strip=True)
        else:
            # Fallback to body
            body = soup.find('body')
            text = body.get_text(separator='\n', strip=True) if body else ""
        
        # Clean up whitespace
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def _extract_all_text(self, soup: BeautifulSoup) -> str:
        """Extract all text from page"""
        for script in soup(["script", "style"]):
            script.decompose()
        
        text = soup.get_text(separator='\n', strip=True)
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def _extract_links(
        self,
        soup: BeautifulSoup,
        base_url: str,
        subject: str,
        max_links: int
    ) -> List[Dict[str, str]]:
        """
        Extract and filter links by relevance to subject
        """
        links_data = []
        seen_urls = set()
        
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if not href:
                continue
            
            # Convert relative URLs to absolute
            absolute_url = urljoin(base_url, href)
            
            # Skip duplicates and invalid URLs
            if absolute_url in seen_urls or not self._is_valid_url(absolute_url):
                continue
            
            seen_urls.add(absolute_url)
            
            # Extract link text
            link_text = link.get_text(strip=True)
            if not link_text:
                link_text = href
            
            # Calculate relevance
            relevance = self._calculate_link_relevance(link_text, subject)
            
            links_data.append({
                'url': absolute_url,
                'text': link_text,
                'relevance': relevance
            })
        
        # Sort by relevance and return top N
        links_data.sort(key=lambda x: x['relevance'], reverse=True)
        return links_data[:max_links]
    
    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and not a fragment/anchor"""
        if url.startswith('#') or url.startswith('javascript:'):
            return False
        
        try:
            result = urlparse(url)
            return all([result.scheme in ['http', 'https'], result.netloc])
        except:
            return False
    
    def _calculate_relevance(self, content: str, subject: str) -> float:
        """
        Calculate how relevant content is to the subject
        
        Simple scoring based on keyword frequency
        """
        if not content or not subject:
            return 0.0
        
        content_lower = content.lower()
        subject_lower = subject.lower()
        
        # Split subject into keywords
        keywords = subject_lower.split()
        
        # Count keyword occurrences
        matches = sum(content_lower.count(keyword) for keyword in keywords)
        
        # Normalize score (0.0 to 1.0)
        max_possible = len(keywords) * (len(content) // 100)
        if max_possible == 0:
            return 0.0
        
        score = min(matches / max_possible, 1.0)
        return round(score, 2)
    
    def _calculate_link_relevance(self, link_text: str, subject: str) -> float:
        """Calculate relevance of a link to the subject"""
        if not link_text or not subject:
            return 0.0
        
        link_lower = link_text.lower()
        subject_lower = subject.lower()
        
        keywords = subject_lower.split()
        matches = sum(1 for keyword in keywords if keyword in link_lower)
        
        score = matches / len(keywords) if keywords else 0.0
        return round(score, 2)
    
    def fetch_multiple(
        self,
        urls: List[str],
        subject: str,
        max_links_per_page: int = 5
    ) -> List[FetchResult]:
        """
        Fetch and analyze multiple URLs
        
        Args:
            urls: List of URLs to fetch
            subject: Subject for relevance analysis
            max_links_per_page: Max links to extract per page
            
        Returns:
            List of FetchResult objects
        """
        results = []
        for url in urls:
            result = self.fetch_and_analyze(
                url,
                subject,
                max_links=max_links_per_page
            )
            results.append(result)
        
        return results


# Strands Agent Tool Decorator Integration
def create_web_fetch_tool():
    """
    Create a web fetch tool compatible with Strands agents
    
    Returns a tool function that can be used with @tool decorator
    """
    web_tool = WebFetchTool()
    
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
    
    # Try to apply Strands @tool decorator if available
    try:
        from strands import tool
        web_fetch = tool(web_fetch)
    except ImportError:
        # Strands not available, return raw function
        pass
    
    return web_fetch


if __name__ == "__main__":
    # Example usage
    tool = WebFetchTool()
    
    result = tool.fetch_and_analyze(
        url="https://aws.amazon.com/bedrock/",
        subject="AI agents machine learning",
        max_links=5
    )
    
    print(f"Title: {result.title}")
    print(f"Relevance: {result.subject_relevance}")
    print(f"Content length: {len(result.content)} chars")
    print(f"Related links found: {len(result.links)}")
    for link in result.links:
        print(f"  - {link['text']}: {link['url']} (relevance: {link['relevance']})")
