"""
AWS Strands Logging Utilities

This module provides logging configuration and utilities for AWS Strands applications.
"""

import logging
import sys
from typing import Optional


def setup_logging(level: str = 'INFO', format_string: Optional[str] = None) -> logging.Logger:
    """
    Setup logging configuration for Strands applications
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        format_string: Custom format string (optional)
    
    Returns:
        Configured logger instance
    """
    if format_string is None:
        format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configure stdout with UTF-8 encoding to handle Unicode characters (emojis, checkmarks)
    # This prevents UnicodeEncodeError on Windows when logging Unicode characters
    if sys.stdout.encoding != 'utf-8':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=format_string,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Return logger for strands
    logger = logging.getLogger('strands')
    logger.setLevel(getattr(logging, level.upper()))
    
    return logger


def get_logger(name: str = 'strands') -> logging.Logger:
    """
    Get a logger instance
    
    Args:
        name: Logger name (defaults to 'strands')
    
    Returns:
        Logger instance
    """
    return logging.getLogger(name)


def log_with_context(logger: logging.Logger, level: str, message: str, **context):
    """
    Log a message with additional context
    
    Args:
        logger: Logger instance
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        message: Log message
        **context: Additional context to include in log
    """
    context_str = ' '.join([f'{k}={v}' for k, v in context.items()])
    full_message = f"{message} | {context_str}" if context else message
    getattr(logger, level.lower())(full_message)