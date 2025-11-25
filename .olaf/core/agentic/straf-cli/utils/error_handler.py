"""
Error Handler - Graceful error handling for CLI operations

This module provides utilities for handling errors gracefully in the Strands CLI,
including retry logic, error recovery, and user-friendly error messages.

Key Features:
- Retry logic with exponential backoff
- Circuit breaker pattern
- Error context tracking
- User-friendly error messages
- Error logging and reporting

Usage Examples:
    from utils.error_handler import ErrorHandler, retry_with_backoff
    
    # Initialize error handler
    handler = ErrorHandler()
    
    # Handle errors with context
    try:
        risky_operation()
    except Exception as e:
        handler.handle_error(e, context={'operation': 'data_load'})
    
    # Use retry decorator
    @retry_with_backoff(max_retries=3)
    def unstable_api_call():
        return api.fetch_data()
    
    # Use circuit breaker
    breaker = CircuitBreaker(failure_threshold=5, timeout=60)
    result = breaker.call(lambda: external_service())

Requirements: 4.5, 4.6
"""

import sys
import time
import traceback
from typing import Any, Callable, Dict, Optional, Type
from functools import wraps
from pathlib import Path

# Import base error classes
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from strands_errors import StrandsError, ConfigurationError, ToolExecutionError, WorkflowError
from strands_logging import get_logger

logger = get_logger()


class RetryableError(StrandsError):
    """Exception that indicates an operation can be retried"""
    pass


class CircuitBreakerError(StrandsError):
    """Exception raised when circuit breaker is open"""
    pass


def retry_with_backoff(
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
    max_delay: float = 60.0,
    retryable_exceptions: tuple = (RetryableError, ConnectionError, TimeoutError)
):
    """
    Decorator for retrying functions with exponential backoff
    
    Args:
        max_retries: Maximum number of retry attempts
        initial_delay: Initial delay between retries in seconds
        backoff_factor: Multiplier for delay after each retry
        max_delay: Maximum delay between retries
        retryable_exceptions: Tuple of exception types that trigger retry
        
    Returns:
        Decorated function with retry logic
        
    Example:
        @retry_with_backoff(max_retries=3, initial_delay=1.0)
        def fetch_data():
            return api.get_data()
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e
                    
                    if attempt < max_retries:
                        logger.warning(
                            f"Attempt {attempt + 1}/{max_retries + 1} failed: {e}. "
                            f"Retrying in {delay:.1f}s..."
                        )
                        time.sleep(delay)
                        delay = min(delay * backoff_factor, max_delay)
                    else:
                        logger.error(f"All {max_retries + 1} attempts failed")
                except Exception as e:
                    # Non-retryable exception, raise immediately
                    logger.error(f"Non-retryable error: {e}")
                    raise
            
            # All retries exhausted
            raise last_exception
        
        return wrapper
    return decorator


class CircuitBreaker:
    """
    Circuit breaker pattern implementation
    
    Prevents repeated calls to failing operations by "opening" the circuit
    after a threshold of failures. After a timeout, the circuit enters a
    "half-open" state to test if the operation has recovered.
    
    States:
    - CLOSED: Normal operation, calls pass through
    - OPEN: Too many failures, calls fail immediately
    - HALF_OPEN: Testing if operation has recovered
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: float = 60.0,
        expected_exception: Type[Exception] = Exception
    ):
        """
        Initialize circuit breaker
        
        Args:
            failure_threshold: Number of failures before opening circuit
            timeout: Seconds to wait before attempting recovery
            expected_exception: Exception type that counts as failure
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time = None
        self.state = 'CLOSED'  # CLOSED, OPEN, HALF_OPEN
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function through circuit breaker
        
        Args:
            func: Function to execute
            *args: Positional arguments for function
            **kwargs: Keyword arguments for function
            
        Returns:
            Function result
            
        Raises:
            CircuitBreakerError: If circuit is open
        """
        if self.state == 'OPEN':
            # Check if timeout has elapsed
            if time.time() - self.last_failure_time >= self.timeout:
                logger.info("Circuit breaker entering HALF_OPEN state")
                self.state = 'HALF_OPEN'
            else:
                raise CircuitBreakerError(
                    f"Circuit breaker is OPEN. "
                    f"Wait {self.timeout - (time.time() - self.last_failure_time):.1f}s"
                )
        
        try:
            result = func(*args, **kwargs)
            
            # Success - reset or close circuit
            if self.state == 'HALF_OPEN':
                logger.info("Circuit breaker closing after successful call")
                self.state = 'CLOSED'
                self.failure_count = 0
            
            return result
            
        except self.expected_exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            logger.warning(
                f"Circuit breaker failure {self.failure_count}/{self.failure_threshold}: {e}"
            )
            
            if self.failure_count >= self.failure_threshold:
                logger.error("Circuit breaker opening due to repeated failures")
                self.state = 'OPEN'
            
            raise
    
    def reset(self):
        """Reset circuit breaker to CLOSED state"""
        self.state = 'CLOSED'
        self.failure_count = 0
        self.last_failure_time = None


class ErrorHandler:
    """
    Centralized error handling for CLI operations
    
    Provides consistent error handling, logging, and user-friendly messages
    across all CLI commands.
    """
    
    def __init__(self, verbose: bool = False):
        """
        Initialize error handler
        
        Args:
            verbose: Enable verbose error output with stack traces
        """
        self.verbose = verbose
        self.error_count = 0
        self.error_history: list = []
    
    def handle_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None,
        exit_on_error: bool = False
    ) -> Optional[int]:
        """
        Handle an error with appropriate logging and user messaging
        
        Args:
            error: Exception to handle
            context: Additional context about the error
            exit_on_error: Whether to exit the program after handling
            
        Returns:
            Exit code if exit_on_error is False, otherwise exits
        """
        self.error_count += 1
        
        # Build error context
        error_info = {
            'type': type(error).__name__,
            'message': str(error),
            'context': context or {},
            'timestamp': time.time()
        }
        
        self.error_history.append(error_info)
        
        # Log error with context
        context_str = f" | Context: {context}" if context else ""
        logger.error(f"{type(error).__name__}: {error}{context_str}")
        
        # Print user-friendly message
        self._print_user_message(error, context)
        
        # Print stack trace if verbose
        if self.verbose:
            print("\nStack trace:", file=sys.stderr)
            traceback.print_exc()
        
        # Exit if requested
        if exit_on_error:
            sys.exit(self._get_exit_code(error))
        
        return self._get_exit_code(error)
    
    def _print_user_message(self, error: Exception, context: Optional[Dict[str, Any]]):
        """
        Print user-friendly error message
        
        Args:
            error: Exception that occurred
            context: Additional context
        """
        print("\n" + "="*80, file=sys.stderr)
        print("ERROR", file=sys.stderr)
        print("="*80, file=sys.stderr)
        
        # Provide specific guidance based on error type
        if isinstance(error, ConfigurationError):
            print("Configuration Error:", file=sys.stderr)
            print(f"  {error}", file=sys.stderr)
            print("\nSuggestions:", file=sys.stderr)
            print("  - Check your configuration file (strands_cli_config.json)", file=sys.stderr)
            print("  - Verify AWS credentials are configured", file=sys.stderr)
            print("  - Ensure Bedrock model access is enabled", file=sys.stderr)
            
        elif isinstance(error, ToolExecutionError):
            print("Tool Execution Error:", file=sys.stderr)
            print(f"  Tool: {error.tool_name}", file=sys.stderr)
            print(f"  Error: {error.error}", file=sys.stderr)
            if error.details:
                print(f"  Details: {error.details}", file=sys.stderr)
            print("\nSuggestions:", file=sys.stderr)
            print("  - Check tool parameters and inputs", file=sys.stderr)
            print("  - Verify required resources are accessible", file=sys.stderr)
            print("  - Review tool documentation", file=sys.stderr)
            
        elif isinstance(error, WorkflowError):
            print("Workflow Error:", file=sys.stderr)
            print(f"  Step: {error.step}", file=sys.stderr)
            print(f"  Error: {error.error}", file=sys.stderr)
            if error.workflow_id:
                print(f"  Workflow ID: {error.workflow_id}", file=sys.stderr)
            print("\nSuggestions:", file=sys.stderr)
            print("  - Check workflow step dependencies", file=sys.stderr)
            print("  - Verify input data for the failed step", file=sys.stderr)
            print("  - Review workflow logs for details", file=sys.stderr)
            
        elif isinstance(error, FileNotFoundError):
            print("File Not Found:", file=sys.stderr)
            print(f"  {error}", file=sys.stderr)
            print("\nSuggestions:", file=sys.stderr)
            print("  - Verify the file path is correct", file=sys.stderr)
            print("  - Check file permissions", file=sys.stderr)
            print("  - Ensure the file exists", file=sys.stderr)
            
        elif isinstance(error, PermissionError):
            print("Permission Error:", file=sys.stderr)
            print(f"  {error}", file=sys.stderr)
            print("\nSuggestions:", file=sys.stderr)
            print("  - Check file/directory permissions", file=sys.stderr)
            print("  - Verify you have necessary access rights", file=sys.stderr)
            print("  - Try running with appropriate privileges", file=sys.stderr)
            
        else:
            print(f"{type(error).__name__}:", file=sys.stderr)
            print(f"  {error}", file=sys.stderr)
            print("\nFor more details, run with --verbose flag", file=sys.stderr)
        
        print("="*80, file=sys.stderr)
    
    def _get_exit_code(self, error: Exception) -> int:
        """
        Get appropriate exit code for error type
        
        Args:
            error: Exception that occurred
            
        Returns:
            Exit code
        """
        if isinstance(error, ConfigurationError):
            return 2
        elif isinstance(error, ToolExecutionError):
            return 3
        elif isinstance(error, WorkflowError):
            return 4
        elif isinstance(error, FileNotFoundError):
            return 5
        elif isinstance(error, PermissionError):
            return 6
        elif isinstance(error, KeyboardInterrupt):
            return 130
        else:
            return 1
    
    def get_error_summary(self) -> Dict[str, Any]:
        """
        Get summary of errors encountered
        
        Returns:
            Dictionary with error statistics
        """
        error_types = {}
        for error_info in self.error_history:
            error_type = error_info['type']
            error_types[error_type] = error_types.get(error_type, 0) + 1
        
        return {
            'total_errors': self.error_count,
            'error_types': error_types,
            'recent_errors': self.error_history[-5:]  # Last 5 errors
        }
    
    def clear_history(self):
        """Clear error history"""
        self.error_count = 0
        self.error_history.clear()


def safe_execute(
    func: Callable,
    error_handler: Optional[ErrorHandler] = None,
    context: Optional[Dict[str, Any]] = None,
    default_return: Any = None
) -> Any:
    """
    Safely execute a function with error handling
    
    Args:
        func: Function to execute
        error_handler: ErrorHandler instance (creates new one if not provided)
        context: Additional context for error handling
        default_return: Value to return if function fails
        
    Returns:
        Function result or default_return on error
    """
    if error_handler is None:
        error_handler = ErrorHandler()
    
    try:
        return func()
    except Exception as e:
        error_handler.handle_error(e, context=context)
        return default_return
