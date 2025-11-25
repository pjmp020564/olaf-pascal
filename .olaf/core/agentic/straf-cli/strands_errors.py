"""
AWS Strands Error Classes

This module defines custom exception classes for AWS Strands applications.
"""


class StrandsError(Exception):
    """Base exception for all Strands errors"""
    pass


class ConfigurationError(StrandsError):
    """Error in configuration or setup"""
    pass


class ToolExecutionError(StrandsError):
    """Error during tool execution"""
    def __init__(self, tool_name: str, message: str):
        self.tool_name = tool_name
        super().__init__(f"Tool '{tool_name}' failed: {message}")


class WorkflowError(StrandsError):
    """Error in workflow execution"""
    pass


class ValidationError(StrandsError):
    """Error in data validation"""
    pass
