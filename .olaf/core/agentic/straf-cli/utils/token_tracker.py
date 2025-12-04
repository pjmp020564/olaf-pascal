"""
Token Tracker - Track LLM usage, tokens, and costs

This module provides utilities for tracking LLM API calls, token usage,
and estimated costs across all CLI commands and agents.

Key Features:
- Track number of LLM calls
- Accumulate input/output tokens
- Calculate estimated costs based on model pricing
- Thread-safe for multi-agent scenarios
- Export usage reports

Usage Examples:
    from utils.token_tracker import TokenTracker
    
    # Initialize tracker
    tracker = TokenTracker()
    
    # Track a Bedrock API call
    response = bedrock_runtime.converse(...)
    tracker.track_request(response, model_id='claude-sonnet-4')
    
    # Get usage summary
    summary = tracker.get_summary()
    print(f"Total calls: {summary['total_calls']}")
    print(f"Total cost: ${summary['estimated_cost']:.4f}")
    
    # Display formatted summary
    tracker.print_summary()

Requirements: 4.5, 4.6
"""

import threading
import time
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
import sys

# Import utilities
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_logging import get_logger

logger = get_logger()


# Model pricing (per 1M tokens) - Update these based on current AWS Bedrock pricing
MODEL_PRICING = {
    # Claude 4.5 Sonnet (NEW - most powerful)
    'us.anthropic.claude-sonnet-4-5-20250929-v1:0': {
        'input': 3.00,
        'output': 15.00
    },
    # Claude 3.5 Sonnet
    'anthropic.claude-3-5-sonnet-20240620-v1:0': {
        'input': 3.00,
        'output': 15.00
    },
    'anthropic.claude-3-5-sonnet-20241022-v2:0': {
        'input': 3.00,
        'output': 15.00
    },
    # Claude 3.5 Sonnet v2
    'us.anthropic.claude-sonnet-4-20250514-v1:0': {
        'input': 3.00,
        'output': 15.00
    },
    # Claude 3 Opus
    'anthropic.claude-3-opus-20240229-v1:0': {
        'input': 15.00,
        'output': 75.00
    },
    # Claude 3 Sonnet
    'anthropic.claude-3-sonnet-20240229-v1:0': {
        'input': 3.00,
        'output': 15.00
    },
    # Claude 3 Haiku
    'anthropic.claude-3-haiku-20240307-v1:0': {
        'input': 0.25,
        'output': 1.25
    },
    # Default pricing (if model not found)
    'default': {
        'input': 3.00,
        'output': 15.00
    }
}


class TokenTracker:
    """
    Track LLM API usage, tokens, and costs
    
    This class provides thread-safe tracking of:
    - Number of API calls
    - Input tokens (prompt)
    - Output tokens (completion)
    - Estimated costs based on model pricing
    - Per-agent breakdown (optional)
    """
    
    def __init__(self):
        """Initialize the token tracker"""
        self._lock = threading.Lock()
        self.start_time = time.time()
        
        # Overall statistics
        self.total_calls = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_cost = 0.0
        
        # Per-model breakdown
        self.model_stats: Dict[str, Dict[str, Any]] = {}
        
        # Per-agent breakdown (optional)
        self.agent_stats: Dict[str, Dict[str, Any]] = {}
        
        # Call history
        self.call_history: list = []
    
    def track_request(
        self,
        response: Dict[str, Any],
        model_id: str,
        agent_name: Optional[str] = None
    ):
        """
        Track a Bedrock API request
        
        Args:
            response: Bedrock converse() API response
            model_id: Model ID used for the request
            agent_name: Optional agent name for per-agent tracking
        """
        with self._lock:
            # Extract token usage from response
            usage = response.get('usage', {})
            input_tokens = usage.get('inputTokens', 0)
            output_tokens = usage.get('outputTokens', 0)
            
            # Calculate cost
            pricing = MODEL_PRICING.get(model_id, MODEL_PRICING['default'])
            input_cost = (input_tokens / 1_000_000) * pricing['input']
            output_cost = (output_tokens / 1_000_000) * pricing['output']
            call_cost = input_cost + output_cost
            
            # Update overall stats
            self.total_calls += 1
            self.total_input_tokens += input_tokens
            self.total_output_tokens += output_tokens
            self.total_cost += call_cost
            
            # Update per-model stats
            if model_id not in self.model_stats:
                self.model_stats[model_id] = {
                    'calls': 0,
                    'input_tokens': 0,
                    'output_tokens': 0,
                    'cost': 0.0
                }
            
            self.model_stats[model_id]['calls'] += 1
            self.model_stats[model_id]['input_tokens'] += input_tokens
            self.model_stats[model_id]['output_tokens'] += output_tokens
            self.model_stats[model_id]['cost'] += call_cost
            
            # Update per-agent stats if agent name provided
            if agent_name:
                if agent_name not in self.agent_stats:
                    self.agent_stats[agent_name] = {
                        'calls': 0,
                        'input_tokens': 0,
                        'output_tokens': 0,
                        'cost': 0.0
                    }
                
                self.agent_stats[agent_name]['calls'] += 1
                self.agent_stats[agent_name]['input_tokens'] += input_tokens
                self.agent_stats[agent_name]['output_tokens'] += output_tokens
                self.agent_stats[agent_name]['cost'] += call_cost
            
            # Add to call history
            self.call_history.append({
                'timestamp': time.time(),
                'model_id': model_id,
                'agent_name': agent_name,
                'input_tokens': input_tokens,
                'output_tokens': output_tokens,
                'cost': call_cost
            })
            
            logger.debug(
                f"Tracked API call: {model_id} | "
                f"Agent: {agent_name or 'N/A'} | "
                f"Tokens: {input_tokens} in / {output_tokens} out | "
                f"Cost: ${call_cost:.4f}"
            )
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get usage summary
        
        Returns:
            Dictionary with usage statistics
        """
        with self._lock:
            duration = time.time() - self.start_time
            
            return {
                'total_calls': self.total_calls,
                'total_input_tokens': self.total_input_tokens,
                'total_output_tokens': self.total_output_tokens,
                'total_tokens': self.total_input_tokens + self.total_output_tokens,
                'estimated_cost': self.total_cost,
                'duration_seconds': duration,
                'model_breakdown': dict(self.model_stats),
                'agent_breakdown': dict(self.agent_stats),
                'calls_per_minute': (self.total_calls / duration * 60) if duration > 0 else 0
            }
    
    def print_summary(self, show_breakdown: bool = False):
        """
        Print formatted usage summary
        
        Args:
            show_breakdown: Whether to show per-model and per-agent breakdown
        """
        summary = self.get_summary()
        
        print("\n" + "="*80)
        print("USAGE STATISTICS")
        print("="*80)
        print(f"LLM Calls:        {summary['total_calls']:,}")
        print(f"Input Tokens:     {summary['total_input_tokens']:,}")
        print(f"Output Tokens:    {summary['total_output_tokens']:,}")
        print(f"Total Tokens:     {summary['total_tokens']:,}")
        print()
        print(f"Estimated Cost:   ${summary['estimated_cost']:.4f}")
        print(f"Duration:         {self._format_duration(summary['duration_seconds'])}")
        print(f"Calls/Minute:     {summary['calls_per_minute']:.1f}")
        
        if show_breakdown and summary['model_breakdown']:
            print()
            print("-"*80)
            print("PER-MODEL BREAKDOWN")
            print("-"*80)
            for model_id, stats in summary['model_breakdown'].items():
                model_name = self._get_model_display_name(model_id)
                print(f"\n{model_name}:")
                print(f"  Calls:         {stats['calls']:,}")
                print(f"  Input Tokens:  {stats['input_tokens']:,}")
                print(f"  Output Tokens: {stats['output_tokens']:,}")
                print(f"  Cost:          ${stats['cost']:.4f}")
        
        if show_breakdown and summary['agent_breakdown']:
            print()
            print("-"*80)
            print("PER-AGENT BREAKDOWN")
            print("-"*80)
            # Sort agents by cost (highest first)
            sorted_agents = sorted(
                summary['agent_breakdown'].items(),
                key=lambda x: x[1]['cost'],
                reverse=True
            )
            for agent_name, stats in sorted_agents:
                print(f"\n{agent_name}:")
                print(f"  Calls:         {stats['calls']:,}")
                print(f"  Input Tokens:  {stats['input_tokens']:,}")
                print(f"  Output Tokens: {stats['output_tokens']:,}")
                print(f"  Cost:          ${stats['cost']:.4f}")
        
        print("="*80)
    
    def _format_duration(self, seconds: float) -> str:
        """Format duration in human-readable format"""
        if seconds < 1:
            return f"{seconds * 1000:.0f}ms"
        elif seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"
    
    def _get_model_display_name(self, model_id: str) -> str:
        """Get friendly display name for model"""
        if 'claude-sonnet-4' in model_id or 'claude-3-5-sonnet' in model_id:
            return 'Claude 3.5 Sonnet'
        elif 'claude-3-opus' in model_id:
            return 'Claude 3 Opus'
        elif 'claude-3-sonnet' in model_id:
            return 'Claude 3 Sonnet'
        elif 'claude-3-haiku' in model_id:
            return 'Claude 3 Haiku'
        else:
            return model_id
    
    def export_to_dict(self) -> Dict[str, Any]:
        """
        Export full tracking data to dictionary
        
        Returns:
            Dictionary with all tracking data
        """
        with self._lock:
            return {
                'summary': self.get_summary(),
                'call_history': list(self.call_history),
                'start_time': self.start_time,
                'end_time': time.time()
            }
    
    def reset(self):
        """Reset all tracking data"""
        with self._lock:
            self.start_time = time.time()
            self.total_calls = 0
            self.total_input_tokens = 0
            self.total_output_tokens = 0
            self.total_cost = 0.0
            self.model_stats.clear()
            self.agent_stats.clear()
            self.call_history.clear()


# Global tracker instance for easy access
_global_tracker: Optional[TokenTracker] = None
_tracker_lock = threading.Lock()


def get_global_tracker() -> TokenTracker:
    """
    Get or create the global token tracker instance
    
    Returns:
        Global TokenTracker instance
    """
    global _global_tracker
    
    with _tracker_lock:
        if _global_tracker is None:
            _global_tracker = TokenTracker()
        return _global_tracker


def reset_global_tracker():
    """Reset the global token tracker"""
    global _global_tracker
    
    with _tracker_lock:
        if _global_tracker is not None:
            _global_tracker.reset()
        else:
            _global_tracker = TokenTracker()


def track_bedrock_call(
    response: Dict[str, Any],
    model_id: str,
    agent_name: Optional[str] = None
):
    """
    Convenience function to track a Bedrock call using global tracker
    
    Args:
        response: Bedrock converse() API response
        model_id: Model ID used
        agent_name: Optional agent name
    """
    tracker = get_global_tracker()
    tracker.track_request(response, model_id, agent_name)


def print_usage_summary(show_breakdown: bool = False):
    """
    Convenience function to print usage summary from global tracker
    
    Args:
        show_breakdown: Whether to show detailed breakdown
    """
    tracker = get_global_tracker()
    tracker.print_summary(show_breakdown)
