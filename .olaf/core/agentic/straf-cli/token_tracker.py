"""
Token Tracking and Cost Calculation Utility

Tracks API usage metrics:
- Input tokens
- Output tokens
- Number of API calls
- Estimated cost

Pricing (as of 2024):
- Claude Sonnet 4: $3.00 per 1M input tokens, $15.00 per 1M output tokens
"""

from typing import Dict, Any
from threading import Lock


class TokenTracker:
    """Thread-safe token usage tracker"""
    
    # Pricing per 1M tokens (in USD) - Updated November 2025
    PRICING = {
        'us.anthropic.claude-sonnet-4-20250514-v1:0': {
            'input': 3.00,
            'output': 15.00
        },
        'us.anthropic.claude-sonnet-4-5-20250929-v1:0': {
            'input': 3.00,
            'output': 15.00
        },
        'anthropic.claude-sonnet-4-20250514-v1:0': {
            'input': 3.00,
            'output': 15.00
        },
        'anthropic.claude-sonnet-4-5-20250929-v1:0': {
            'input': 3.00,
            'output': 15.00
        },
        # Add other models as needed
        'default': {
            'input': 3.00,
            'output': 15.00
        }
    }
    
    def __init__(self, model_id: str = None):
        """
        Initialize token tracker
        
        Args:
            model_id: Model identifier for pricing lookup
        """
        self.model_id = model_id
        self.input_tokens = 0
        self.output_tokens = 0
        self.api_calls = 0
        self.lock = Lock()
        
        # Get pricing for model
        self.pricing = self.PRICING.get(model_id, self.PRICING['default'])
    
    def add_usage(self, input_tokens: int, output_tokens: int):
        """
        Add token usage from an API call
        
        Args:
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
        """
        with self.lock:
            self.input_tokens += input_tokens
            self.output_tokens += output_tokens
            self.api_calls += 1
    
    def add_from_response(self, response: Dict[str, Any]):
        """
        Extract and add token usage from Bedrock response
        
        Args:
            response: Bedrock API response dictionary
        """
        try:
            usage = response.get('usage', {})
            input_tokens = usage.get('inputTokens', 0)
            output_tokens = usage.get('outputTokens', 0)
            self.add_usage(input_tokens, output_tokens)
        except Exception:
            pass  # Silently ignore if usage data not available
    
    def get_total_tokens(self) -> int:
        """Get total tokens (input + output)"""
        with self.lock:
            return self.input_tokens + self.output_tokens
    
    def calculate_cost(self) -> float:
        """
        Calculate estimated cost in USD
        
        Returns:
            Estimated cost in dollars
        """
        with self.lock:
            input_cost = (self.input_tokens / 1_000_000) * self.pricing['input']
            output_cost = (self.output_tokens / 1_000_000) * self.pricing['output']
            return input_cost + output_cost
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get usage summary
        
        Returns:
            Dictionary with usage statistics
        """
        with self.lock:
            # Calculate cost inline to avoid nested lock
            input_cost = (self.input_tokens / 1_000_000) * self.pricing['input']
            output_cost = (self.output_tokens / 1_000_000) * self.pricing['output']
            cost = input_cost + output_cost
            
            return {
                'api_calls': self.api_calls,
                'total_calls': self.api_calls,  # Alias for compatibility
                'input_tokens': self.input_tokens,
                'total_input_tokens': self.input_tokens,  # Alias for compatibility
                'output_tokens': self.output_tokens,
                'total_output_tokens': self.output_tokens,  # Alias for compatibility
                'total_tokens': self.input_tokens + self.output_tokens,
                'estimated_cost_usd': round(cost, 4),
                'estimated_cost': round(cost, 4),  # Alias for compatibility
                'model': self.model_id
            }
    
    def format_summary(self) -> str:
        """
        Format usage summary as a readable string
        
        Returns:
            Formatted summary string
        """
        summary = self.get_summary()
        
        lines = [
            "=" * 80,
            "API USAGE SUMMARY",
            "=" * 80,
            f"Model:          {summary['model']}",
            f"API Calls:      {summary['api_calls']:,}",
            f"Input Tokens:   {summary['input_tokens']:,}",
            f"Output Tokens:  {summary['output_tokens']:,}",
            f"Total Tokens:   {summary['total_tokens']:,}",
            f"Estimated Cost: ${summary['estimated_cost_usd']:.4f} USD",
            "=" * 80
        ]
        
        return "\n".join(lines)
    
    def format_concise_summary(self) -> str:
        """
        Format concise usage summary for report footer
        
        Returns:
            Concise formatted summary
        """
        summary = self.get_summary()
        
        # Extract model name (short version)
        model_short = summary['model'].split('.')[-1] if summary['model'] else 'unknown'
        
        lines = [
            "---",
            "",
            "## API Usage",
            "",
            f"**Service:** AWS Bedrock  ",
            f"**Model:** {summary['model']}  ",
            f"**Tokens:** {summary['input_tokens']:,} in / {summary['output_tokens']:,} out ({summary['total_tokens']:,} total)  ",
            f"**Cost:** ${summary['estimated_cost_usd']:.4f} USD  ",
            "",
            "_Pricing: $3.00 per 1M input tokens, $15.00 per 1M output tokens_"
        ]
        
        return "\n".join(lines)
    
    def reset(self):
        """Reset all counters"""
        with self.lock:
            self.input_tokens = 0
            self.output_tokens = 0
            self.api_calls = 0
