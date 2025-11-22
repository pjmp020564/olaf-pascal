# STRAF Competency Pack
**Strategic Task Routing & Agent Framework**

## Overview
The STRAF competency pack provides AWS Strands SDK integration for autonomous AI agents with local execution, background processing, and enterprise-scale concurrency within the OLAF framework.

## Core Capabilities
- **Autonomous Agent Execution**: AWS Bedrock-powered agents with Claude models
- **Background Processing**: Non-blocking async agent spawning and management  
- **Concurrent Operations**: Support for 45+ simultaneous agents
- **Windows Integration**: PowerShell and Python execution tools
- **OLAF Memory Map**: Native integration with OLAF path resolution
- **Process Management**: Task tracking, status monitoring, resource usage

## Tools Included
- `olaf_strands_agent.py` - Main agent implementation
- `olaf_strands_wrapper.py` - Async process manager
- `olaf_strands_api.py` - Programmatic Python API
- `windows_execution_tools.py` - Windows-compatible execution
- `aws_config_manager.py` - AWS Bedrock configuration
- Supporting utilities for testing and validation

## Requirements
- AWS Bedrock access with Claude models
- Python packages: `strands-agents`, `boto3`, `psutil`
- AWS credentials configured (profile: `bedrock`)

## Use Cases
- Autonomous code review and analysis
- Concurrent research tasks
- Background documentation generation
- Distributed testing workflows
- Enterprise agent orchestration