"""
Smart URL Finder - Curated knowledge base of authoritative sources
No API keys needed - uses intelligent topic matching to find best sources
"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class SmartURLFinder:
    """
    Intelligent URL finder that uses LLM to suggest authoritative sources
    Falls back to curated knowledge base when needed
    """
    
    def __init__(self, bedrock_client=None, model_id=None):
        """
        Initialize with comprehensive URL database and optional Bedrock client
        
        Args:
            bedrock_client: Boto3 Bedrock client (optional)
            model_id: Bedrock model ID (optional)
        """
        self.url_database = self._build_url_database()
        self.bedrock_client = bedrock_client
        self.model_id = model_id or 'us.anthropic.claude-sonnet-4-5-20250929-v1:0'
    
    def _build_url_database(self) -> Dict[str, List[tuple]]:
        """
        Build comprehensive database of authoritative sources by topic
        Returns: Dict mapping keywords to (title, url) tuples
        """
        return {
            # AI/ML/Agents
            'agent': [
                ('LangChain Agents', 'https://python.langchain.com/docs/modules/agents/'),
                ('LangChain Agent Types', 'https://python.langchain.com/docs/modules/agents/agent_types/'),
                ('AutoGen Framework', 'https://microsoft.github.io/autogen/'),
                ('AutoGen Tutorial', 'https://microsoft.github.io/autogen/docs/tutorial/introduction'),
                ('CrewAI Documentation', 'https://docs.crewai.com/'),
                ('CrewAI Core Concepts', 'https://docs.crewai.com/core-concepts/Agents/'),
                ('AutoGPT GitHub', 'https://github.com/Significant-Gravitas/AutoGPT'),
                ('LangGraph', 'https://langchain-ai.github.io/langgraph/'),
                ('Hugging Face Agents', 'https://huggingface.co/docs/transformers/transformers_agents'),
                ('Anthropic Research', 'https://www.anthropic.com/research'),
                ('OpenAI Research', 'https://openai.com/research'),
                ('ReAct Pattern', 'https://react-lm.github.io/'),
            ],
            'llm': [
                ('Anthropic Claude', 'https://docs.anthropic.com/'),
                ('OpenAI API', 'https://platform.openai.com/docs/'),
                ('Hugging Face Transformers', 'https://huggingface.co/docs/transformers/'),
                ('LangChain LLMs', 'https://python.langchain.com/docs/modules/model_io/llms/'),
            ],
            'prompt': [
                ('Prompt Engineering Guide', 'https://www.promptingguide.ai/'),
                ('OpenAI Prompt Engineering', 'https://platform.openai.com/docs/guides/prompt-engineering'),
                ('Anthropic Prompt Library', 'https://docs.anthropic.com/claude/prompt-library'),
            ],
            
            # Web APIs
            'graphql': [
                ('GraphQL Official', 'https://graphql.org/'),
                ('GraphQL Learn', 'https://graphql.org/learn/'),
                ('Apollo GraphQL', 'https://www.apollographql.com/docs/'),
                ('Apollo Server', 'https://www.apollographql.com/docs/apollo-server/'),
                ('GraphQL Best Practices', 'https://graphql.org/learn/best-practices/'),
                ('How to GraphQL', 'https://www.howtographql.com/'),
            ],
            'rest': [
                ('RESTful API', 'https://restfulapi.net/'),
                ('REST API Tutorial', 'https://restfulapi.net/rest-api-design-tutorial-with-example/'),
                ('MDN HTTP', 'https://developer.mozilla.org/en-US/docs/Web/HTTP/'),
                ('API Design Guide', 'https://cloud.google.com/apis/design'),
                ('Microsoft REST API Guidelines', 'https://github.com/microsoft/api-guidelines/blob/vNext/Guidelines.md'),
            ],
            'api': [
                ('RESTful API', 'https://restfulapi.net/'),
                ('MDN Web APIs', 'https://developer.mozilla.org/en-US/docs/Web/API'),
                ('API Design Patterns', 'https://microservices.io/patterns/apigateway.html'),
            ],
            
            # DevOps/Infrastructure
            'docker': [
                ('Docker Docs', 'https://docs.docker.com/'),
                ('Docker Get Started', 'https://docs.docker.com/get-started/'),
                ('Docker Compose', 'https://docs.docker.com/compose/'),
                ('Dockerfile Best Practices', 'https://docs.docker.com/develop/develop-images/dockerfile_best-practices/'),
            ],
            'kubernetes': [
                ('Kubernetes Docs', 'https://kubernetes.io/docs/'),
                ('Kubernetes Concepts', 'https://kubernetes.io/docs/concepts/'),
                ('Kubernetes Tutorial', 'https://kubernetes.io/docs/tutorials/'),
                ('K8s Best Practices', 'https://kubernetes.io/docs/concepts/configuration/overview/'),
            ],
            'terraform': [
                ('Terraform Docs', 'https://developer.hashicorp.com/terraform/docs'),
                ('Terraform Tutorial', 'https://developer.hashicorp.com/terraform/tutorials'),
            ],
            'aws': [
                ('AWS Documentation', 'https://docs.aws.amazon.com/'),
                ('AWS Getting Started', 'https://aws.amazon.com/getting-started/'),
            ],
            
            # Programming Languages
            'python': [
                ('Python Official Docs', 'https://docs.python.org/3/'),
                ('Python Tutorial', 'https://docs.python.org/3/tutorial/'),
                ('Real Python', 'https://realpython.com/'),
                ('Python Package Index', 'https://pypi.org/'),
            ],
            'javascript': [
                ('MDN JavaScript', 'https://developer.mozilla.org/en-US/docs/Web/JavaScript'),
                ('JavaScript.info', 'https://javascript.info/'),
                ('Node.js Docs', 'https://nodejs.org/docs/latest/api/'),
                ('JavaScript Guide', 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide'),
            ],
            'typescript': [
                ('TypeScript Handbook', 'https://www.typescriptlang.org/docs/handbook/'),
                ('TypeScript Tutorial', 'https://www.typescriptlang.org/docs/handbook/typescript-in-5-minutes.html'),
            ],
            'rust': [
                ('Rust Book', 'https://doc.rust-lang.org/book/'),
                ('Rust by Example', 'https://doc.rust-lang.org/rust-by-example/'),
            ],
            'go': [
                ('Go Documentation', 'https://go.dev/doc/'),
                ('Go Tour', 'https://go.dev/tour/'),
                ('Effective Go', 'https://go.dev/doc/effective_go'),
            ],
            
            # Machine Learning
            'machine learning': [
                ('Scikit-learn', 'https://scikit-learn.org/stable/tutorial/index.html'),
                ('TensorFlow', 'https://www.tensorflow.org/tutorials'),
                ('PyTorch', 'https://pytorch.org/tutorials/'),
                ('Keras', 'https://keras.io/guides/'),
                ('ML Crash Course', 'https://developers.google.com/machine-learning/crash-course'),
            ],
            'neural': [
                ('Neural Networks', 'https://www.3blue1brown.com/topics/neural-networks'),
                ('Deep Learning Book', 'https://www.deeplearningbook.org/'),
            ],
            'transformer': [
                ('Attention Is All You Need', 'https://arxiv.org/abs/1706.03762'),
                ('Hugging Face Transformers', 'https://huggingface.co/docs/transformers/'),
            ],
            
            # Web Development
            'react': [
                ('React Docs', 'https://react.dev/'),
                ('React Tutorial', 'https://react.dev/learn'),
            ],
            'vue': [
                ('Vue.js Guide', 'https://vuejs.org/guide/'),
                ('Vue.js Tutorial', 'https://vuejs.org/tutorial/'),
            ],
            'angular': [
                ('Angular Docs', 'https://angular.io/docs'),
                ('Angular Tutorial', 'https://angular.io/tutorial'),
            ],
            
            # Databases
            'postgresql': [
                ('PostgreSQL Docs', 'https://www.postgresql.org/docs/'),
                ('PostgreSQL Tutorial', 'https://www.postgresqltutorial.com/'),
            ],
            'mongodb': [
                ('MongoDB Docs', 'https://www.mongodb.com/docs/'),
                ('MongoDB University', 'https://learn.mongodb.com/'),
            ],
            'redis': [
                ('Redis Docs', 'https://redis.io/docs/'),
                ('Redis Tutorial', 'https://redis.io/docs/getting-started/'),
            ],
            
            # Architecture Patterns
            'microservices': [
                ('Microservices.io', 'https://microservices.io/'),
                ('Microservices Patterns', 'https://microservices.io/patterns/'),
            ],
            'event': [
                ('Event-Driven Architecture', 'https://aws.amazon.com/event-driven-architecture/'),
            ],
            
            # Security
            'oauth': [
                ('OAuth 2.0', 'https://oauth.net/2/'),
                ('OAuth 2.0 Simplified', 'https://www.oauth.com/'),
            ],
            'jwt': [
                ('JWT.io', 'https://jwt.io/introduction'),
            ],
        }
    
    def find_urls(self, topic: str, max_results: int = 10, aspect: str = None) -> List[Dict[str, str]]:
        """
        Find authoritative URLs for a topic using LLM + curated database
        
        Args:
            topic: Topic to research
            max_results: Maximum number of URLs to return
            aspect: Specific aspect to focus on (e.g., 'tutorial', 'patterns', 'tools')
            
        Returns:
            List of dicts with 'title', 'url', 'snippet' keys
        """
        results = []
        seen_urls = set()
        
        # First, try LLM-generated URLs if Bedrock is available
        if self.bedrock_client:
            try:
                llm_urls = self._generate_urls_with_llm(topic, aspect, max_results)
                for url_info in llm_urls:
                    url = url_info['url']
                    if url not in seen_urls:
                        seen_urls.add(url)
                        results.append(url_info)
                logger.info(f"LLM generated {len(llm_urls)} URLs for '{topic}'")
            except Exception as e:
                logger.warning(f"LLM URL generation failed: {e}, falling back to database")
        
        # Add curated database URLs if we need more
        if len(results) < max_results:
            topic_lower = topic.lower()
            for keyword, urls in self.url_database.items():
                if keyword in topic_lower:
                    for title, url in urls:
                        if url not in seen_urls and len(results) < max_results:
                            seen_urls.add(url)
                            results.append({
                                'title': title,
                                'url': url,
                                'snippet': f'Curated resource for {keyword}',
                                'keyword': keyword
                            })
        
        # Add Wikipedia
        wiki_title = topic.replace(' ', '_')
        wiki_url = f'https://en.wikipedia.org/wiki/{wiki_title}'
        if wiki_url not in seen_urls and len(results) < max_results:
            results.append({
                'title': f'Wikipedia: {topic}',
                'url': wiki_url,
                'snippet': f'Encyclopedia article on {topic}',
                'keyword': 'wikipedia'
            })
        
        logger.info(f"Found {len(results)} total URLs for topic '{topic}' (aspect: {aspect})")
        return results[:max_results]
    
    def _generate_urls_with_llm(self, topic: str, aspect: str, max_results: int) -> List[Dict[str, str]]:
        """
        Use Bedrock LLM to generate authoritative URLs for a topic
        
        Args:
            topic: Topic to research
            aspect: Specific aspect (overview, patterns, tools, etc.)
            max_results: Maximum URLs to generate
            
        Returns:
            List of URL dictionaries
        """
        aspect_context = f" focusing on {aspect}" if aspect else ""
        
        system_prompt = """You are an expert research librarian who knows the best authoritative sources for technical topics.
Your job is to suggest real, existing URLs for official documentation, tutorials, and educational resources.

CRITICAL: Only suggest URLs that actually exist. Prefer:
- Official documentation sites
- Well-known educational platforms
- Authoritative technical resources
- GitHub repositories for open source projects

Do NOT make up URLs. If unsure, suggest general educational sites."""
        
        user_prompt = f"""Suggest {max_results} authoritative URLs for learning about "{topic}"{aspect_context}.

For each URL, provide:
1. The actual URL (must be real and accessible)
2. A title describing the resource
3. A brief snippet explaining why it's valuable

Format your response as a JSON array:
[
  {{"url": "https://example.com/docs", "title": "Official Documentation", "snippet": "Comprehensive guide"}},
  ...
]

Respond with ONLY the JSON array, no other text."""
        
        try:
            import json
            import boto3
            
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=[{"role": "user", "content": [{"text": user_prompt}]}],
                system=[{"text": system_prompt}],
                inferenceConfig={
                    "maxTokens": 1024,
                    "temperature": 0.3,
                }
            )
            
            content = response['output']['message']['content'][0]['text']
            
            # Extract JSON from response
            if '```json' in content:
                content = content.split('```json')[1].split('```')[0]
            elif '```' in content:
                content = content.split('```')[1].split('```')[0]
            
            urls = json.loads(content.strip())
            
            # Validate and format
            validated_urls = []
            for item in urls:
                if isinstance(item, dict) and 'url' in item:
                    validated_urls.append({
                        'url': item['url'],
                        'title': item.get('title', 'Resource'),
                        'snippet': item.get('snippet', ''),
                        'keyword': 'llm-generated'
                    })
            
            return validated_urls
            
        except Exception as e:
            logger.error(f"LLM URL generation error: {e}")
            return []
    
    def generate_search_queries(self, topic: str) -> List[Dict[str, str]]:
        """
        Generate diverse search queries focusing on different aspects
        
        Args:
            topic: Main topic
            
        Returns:
            List of dicts with 'query' and 'aspect' keys
        """
        # Extract main keywords from topic
        words = topic.lower().split()
        
        # Generate queries focusing on different aspects
        queries = [
            {'query': topic, 'aspect': 'overview'},
            {'query': f"{topic} patterns", 'aspect': 'patterns'},
            {'query': f"{topic} best practices", 'aspect': 'practices'},
            {'query': f"{topic} tools", 'aspect': 'tools'},
        ]
        
        # Add keyword-specific variations
        if 'architecture' in words:
            queries.append({'query': topic.replace('architecture', 'design patterns'), 'aspect': 'patterns'})
        
        if any(word in words for word in ['api', 'rest', 'graphql']):
            queries.append({'query': f"{topic} implementation", 'aspect': 'implementation'})
        
        if any(word in words for word in ['agent', 'ai', 'ml']):
            queries.append({'query': f"{topic} frameworks", 'aspect': 'frameworks'})
        
        return queries
    
    def search_multiple_queries(self, queries: List[Dict[str, str]], results_per_query: int = 5) -> List[Dict[str, str]]:
        """
        Search multiple queries with different aspects and combine unique results
        
        Args:
            queries: List of dicts with 'query' and 'aspect' keys
            results_per_query: Results per query
            
        Returns:
            Combined unique results
        """
        all_results = []
        seen_urls = set()
        
        for query_info in queries:
            # Handle both dict and string formats for backward compatibility
            if isinstance(query_info, dict):
                query = query_info['query']
                aspect = query_info.get('aspect')
            else:
                query = query_info
                aspect = None
            
            results = self.find_urls(query, results_per_query, aspect=aspect)
            for result in results:
                url = result['url']
                if url not in seen_urls:
                    seen_urls.add(url)
                    all_results.append(result)
        
        return all_results


# Convenience function
def find_urls_for_topic(topic: str, max_results: int = 10) -> List[Dict[str, str]]:
    """
    Quick function to find URLs for a topic
    
    Args:
        topic: Topic to research
        max_results: Maximum URLs to return
        
    Returns:
        List of URL results
    """
    finder = SmartURLFinder()
    return finder.find_urls(topic, max_results)
