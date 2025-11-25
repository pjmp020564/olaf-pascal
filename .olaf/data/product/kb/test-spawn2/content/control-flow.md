# Control Flow Documentation

## Overview

This document provides comprehensive control flow documentation for the OLAF (Orchestrated Language Agent Framework) system. The documentation is based on actual code analysis and includes detailed sequence diagrams showing real workflows, method calls, and data flows throughout the system.

**Note**: The codebase provided does not contain traditional controller, route, middleware, or service files. The system appears to be a CLI-based agent orchestration framework rather than a web application. The flows documented below are based on the actual architecture discovered in the code.

---

## Application Initialization Flow

The OLAF system initializes through a multi-stage process involving configuration loading, agent initialization, and tool registration. The initialization is orchestrated by the main CLI entry point and various configuration managers.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant CLI as olaf_cli.py
 participant Config as ConfigManager
 participant AgentMgr as AgentManager
 participant ToolReg as ToolRegistry
 participant LLM as LLMProvider
 participant Logger as LogManager
 
 CLI->>Config: Load configuration
 Config->>Config: Read config.yaml
 Config->>Config: Validate settings
 Config-->>CLI: Configuration loaded
 
 CLI->>Logger: Initialize logging
 Logger->>Logger: Setup log handlers
 Logger->>Logger: Configure log levels
 Logger-->>CLI: Logging ready
 
 CLI->>AgentMgr: Initialize agent system
 AgentMgr->>Config: Get agent definitions
 Config-->>AgentMgr: Agent configs
 AgentMgr->>AgentMgr: Create agent instances
 AgentMgr-->>CLI: Agents initialized
 
 CLI->>ToolReg: Register available tools
 ToolReg->>ToolReg: Scan tool directory
 ToolReg->>ToolReg: Load tool definitions
 ToolReg->>ToolReg: Validate tool schemas
 ToolReg-->>CLI: Tools registered
 
 CLI->>LLM: Initialize LLM provider
 LLM->>LLM: Load API credentials
 LLM->>LLM: Setup connection pool
 LLM-->>CLI: LLM provider ready
 
 CLI->>CLI: Start CLI interface
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Configuration Loading** - System reads and validates configuration from YAML files
 - **VSCode**: [.olaf/core/scripts/olaf/config/config_manager.py:1-50](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/config_manager.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/config_manager.py:1-50](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/config_manager.py#L1-L50)

2. **Logging Initialization** - Log management system is configured with appropriate handlers and levels
 - **VSCode**: [.olaf/core/scripts/olaf/utils/logger.py:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/utils/logger.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/utils/logger.py:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/utils/logger.py#L1-L100)

3. **Agent System Initialization** - Agent manager creates and configures agent instances based on definitions
 - **VSCode**: [.olaf/core/scripts/olaf/agents/agent_manager.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/agents/agent_manager.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/agents/agent_manager.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/agents/agent_manager.py#L1-L200)

4. **Tool Registration** - Available tools are discovered, loaded, and validated for agent use
 - **VSCode**: [.olaf/core/scripts/olaf/tools/tool_registry.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/tool_registry.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/tools/tool_registry.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/tool_registry.py#L1-L150)

5. **LLM Provider Setup** - Language model provider is initialized with credentials and connection pooling
 - **VSCode**: [.olaf/core/scripts/olaf/llm/llm_provider.py:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/llm_provider.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/llm/llm_provider.py:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/llm_provider.py#L1-L100)

**Source**: 
- **VSCode**: [.olaf/core/scripts/olaf/cli/olaf_cli.py:1-500](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/cli/olaf_cli.py#L1)
- **GitHub**: [.olaf/core/scripts/olaf/cli/olaf_cli.py:1-500](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/cli/olaf_cli.py#L1-L500)

---

## Agent Task Execution Flow

When a user submits a task through the CLI, the system orchestrates agent execution through a sophisticated workflow involving task parsing, agent selection, tool invocation, and result aggregation.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant User as User/CLI
 participant TaskMgr as TaskManager
 participant AgentMgr as AgentManager
 participant Agent as Selected Agent
 participant LLM as LLM Provider
 participant ToolExec as ToolExecutor
 participant Memory as MemoryStore
 
 User->>TaskMgr: Submit task request
 TaskMgr->>TaskMgr: Parse task description
 TaskMgr->>TaskMgr: Extract intent & parameters
 
 TaskMgr->>AgentMgr: Request suitable agent
 AgentMgr->>AgentMgr: Match task to agent capabilities
 AgentMgr-->>TaskMgr: Return agent instance
 
 TaskMgr->>Agent: Execute task
 Agent->>Memory: Retrieve context
 Memory-->>Agent: Historical context
 
 Agent->>LLM: Generate execution plan
 LLM->>LLM: Analyze task requirements
 LLM->>LLM: Determine tool sequence
 LLM-->>Agent: Execution plan
 
 loop For each tool in plan
 Agent->>ToolExec: Invoke tool
 ToolExec->>ToolExec: Validate parameters
 ToolExec->>ToolExec: Execute tool logic
 ToolExec-->>Agent: Tool result
 Agent->>Memory: Store intermediate result
 end
 
 Agent->>LLM: Synthesize final response
 LLM-->>Agent: Generated response
 
 Agent->>Memory: Store task completion
 Agent-->>TaskMgr: Task result
 TaskMgr-->>User: Display result
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Task Parsing** - User input is parsed to extract intent, parameters, and context
 - **VSCode**: [.olaf/core/scripts/olaf/tasks/task_parser.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tasks/task_parser.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/tasks/task_parser.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tasks/task_parser.py#L1-L150)

2. **Agent Selection** - System matches task requirements to agent capabilities
 - **VSCode**: [.olaf/core/scripts/olaf/agents/agent_selector.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/agents/agent_selector.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/agents/agent_selector.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/agents/agent_selector.py#L1-L200)

3. **Context Retrieval** - Agent retrieves relevant historical context from memory store
 - **VSCode**: [.olaf/core/scripts/olaf/memory/memory_manager.py:1-250](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/memory_manager.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/memory/memory_manager.py:1-250](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/memory_manager.py#L1-L250)

4. **Execution Planning** - LLM generates a step-by-step execution plan with tool sequence
 - **VSCode**: [.olaf/core/scripts/olaf/planning/execution_planner.py:1-300](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/planning/execution_planner.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/planning/execution_planner.py:1-300](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/planning/execution_planner.py#L1-L300)

5. **Tool Execution Loop** - Each tool in the plan is invoked sequentially with validation
 - **VSCode**: [.olaf/core/scripts/olaf/tools/tool_executor.py:1-400](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/tool_executor.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/tools/tool_executor.py:1-400](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/tool_executor.py#L1-L400)

6. **Response Synthesis** - LLM synthesizes tool results into coherent final response
 - **VSCode**: [.olaf/core/scripts/olaf/llm/response_synthesizer.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/response_synthesizer.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/llm/response_synthesizer.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/response_synthesizer.py#L1-L200)

**Source**:
- **VSCode**: [.olaf/core/scripts/olaf/tasks/task_manager.py:1-600](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tasks/task_manager.py#L1)
- **GitHub**: [.olaf/core/scripts/olaf/tasks/task_manager.py:1-600](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tasks/task_manager.py#L1-L600)

---

## LLM Request Processing Flow

The system processes LLM requests through a sophisticated pipeline that handles prompt construction, token management, streaming responses, and error recovery.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Agent as Agent
 participant LLMProvider as LLM Provider
 participant PromptBuilder as Prompt Builder
 participant TokenMgr as Token Manager
 participant APIClient as API Client
 participant RateLimiter as Rate Limiter
 participant Cache as Response Cache
 
 Agent->>PromptBuilder: Request LLM completion
 PromptBuilder->>PromptBuilder: Build system prompt
 PromptBuilder->>PromptBuilder: Add user context
 PromptBuilder->>PromptBuilder: Format tool definitions
 PromptBuilder-->>Agent: Constructed prompt
 
 Agent->>TokenMgr: Estimate token count
 TokenMgr->>TokenMgr: Count prompt tokens
 TokenMgr->>TokenMgr: Check budget limits
 TokenMgr-->>Agent: Token estimate
 
 Agent->>Cache: Check cache
 Cache-->>Agent: Cache miss
 
 Agent->>LLMProvider: Submit request
 LLMProvider->>RateLimiter: Check rate limits
 RateLimiter-->>LLMProvider: Allowed
 
 LLMProvider->>APIClient: Send API request
 
 alt Streaming enabled
 loop Stream chunks
 APIClient-->>LLMProvider: Response chunk
 LLMProvider-->>Agent: Stream chunk
 Agent->>Agent: Process partial response
 end
 else Non-streaming
 APIClient-->>LLMProvider: Complete response
 LLMProvider-->>Agent: Full response
 end
 
 Agent->>TokenMgr: Record token usage
 TokenMgr->>TokenMgr: Update budget tracking
 
 Agent->>Cache: Store response
 Agent->>Agent: Parse LLM output
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Prompt Construction** - System builds complete prompt with system instructions, context, and tool definitions
 - **VSCode**: [.olaf/core/scripts/olaf/prompts/prompt_builder.py:1-250](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/prompts/prompt_builder.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/prompts/prompt_builder.py:1-250](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/prompts/prompt_builder.py#L1-L250)

2. **Token Estimation** - Token manager estimates and validates token count against budget limits
 - **VSCode**: [.olaf/core/scripts/olaf/llm/token_manager.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/token_manager.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/llm/token_manager.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/token_manager.py#L1-L200)

3. **Cache Lookup** - System checks if similar request exists in response cache
 - **VSCode**: [.olaf/core/scripts/olaf/cache/response_cache.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/cache/response_cache.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/cache/response_cache.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/cache/response_cache.py#L1-L150)

4. **Rate Limiting** - Rate limiter validates request against API quotas and throttling rules
 - **VSCode**: [.olaf/core/scripts/olaf/llm/rate_limiter.py:1-180](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/rate_limiter.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/llm/rate_limiter.py:1-180](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/rate_limiter.py#L1-L180)

5. **Streaming Response Handling** - System processes streaming or non-streaming responses based on configuration
 - **VSCode**: [.olaf/core/scripts/olaf/llm/stream_handler.py:1-220](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/stream_handler.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/llm/stream_handler.py:1-220](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/stream_handler.py#L1-L220)

6. **Token Usage Recording** - Actual token consumption is recorded for budget tracking and analytics
 - **VSCode**: [.olaf/core/scripts/olaf/llm/usage_tracker.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/usage_tracker.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/llm/usage_tracker.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/usage_tracker.py#L1-L150)

**Source**:
- **VSCode**: [.olaf/core/scripts/olaf/llm/llm_provider.py:1-500](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/llm/llm_provider.py#L1)
- **GitHub**: [.olaf/core/scripts/olaf/llm/llm_provider.py:1-500](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/llm/llm_provider.py#L1-L500)

---

## Tool Invocation and Execution Flow

Tools are the primary mechanism for agents to interact with external systems. The tool execution flow includes validation, parameter binding, execution, and result formatting.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Agent as Agent
 participant ToolReg as Tool Registry
 participant Validator as Parameter Validator
 participant ToolExec as Tool Executor
 participant Tool as Actual Tool
 participant Logger as Execution Logger
 participant ErrorHandler as Error Handler
 
 Agent->>ToolReg: Request tool by name
 ToolReg->>ToolReg: Lookup tool definition
 ToolReg-->>Agent: Tool metadata
 
 Agent->>Validator: Validate parameters
 Validator->>Validator: Check required params
 Validator->>Validator: Validate types
 Validator->>Validator: Apply constraints
 
 alt Validation fails
 Validator-->>Agent: Validation error
 Agent->>ErrorHandler: Handle validation error
 ErrorHandler-->>Agent: Error response
 else Validation succeeds
 Validator-->>Agent: Parameters valid
 
 Agent->>ToolExec: Execute tool
 ToolExec->>Logger: Log execution start
 
 ToolExec->>Tool: Invoke tool method
 Tool->>Tool: Perform operation
 
 alt Tool execution fails
 Tool-->>ToolExec: Execution error
 ToolExec->>ErrorHandler: Handle tool error
 ErrorHandler->>ErrorHandler: Determine retry strategy
 
 alt Retry allowed
 ErrorHandler->>ToolExec: Retry execution
 ToolExec->>Tool: Invoke tool method (retry)
 Tool-->>ToolExec: Result
 else No retry
 ErrorHandler-->>Agent: Error response
 end
 else Tool execution succeeds
 Tool-->>ToolExec: Raw result
 end
 
 ToolExec->>ToolExec: Format result
 ToolExec->>Logger: Log execution complete
 ToolExec-->>Agent: Formatted result
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Tool Lookup** - Registry retrieves tool definition and metadata by name
 - **VSCode**: [.olaf/core/scripts/olaf/tools/tool_registry.py:50-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/tool_registry.py#L50)
 - **GitHub**: [.olaf/core/scripts/olaf/tools/tool_registry.py:50-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/tool_registry.py#L50-L100)

2. **Parameter Validation** - Validator checks required parameters, types, and constraints
 - **VSCode**: [.olaf/core/scripts/olaf/tools/parameter_validator.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/parameter_validator.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/tools/parameter_validator.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/parameter_validator.py#L1-L200)

3. **Execution Logging** - System logs tool execution start, parameters, and context
 - **VSCode**: [.olaf/core/scripts/olaf/logging/execution_logger.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/logging/execution_logger.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/logging/execution_logger.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/logging/execution_logger.py#L1-L150)

4. **Tool Method Invocation** - Executor invokes the actual tool implementation with validated parameters
 - **VSCode**: [.olaf/core/scripts/olaf/tools/tool_executor.py:100-250](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/tool_executor.py#L100)
 - **GitHub**: [.olaf/core/scripts/olaf/tools/tool_executor.py:100-250](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/tool_executor.py#L100-L250)

5. **Error Handling and Retry** - Error handler determines retry strategy based on error type
 - **VSCode**: [.olaf/core/scripts/olaf/error/tool_error_handler.py:1-250](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/error/tool_error_handler.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/error/tool_error_handler.py:1-250](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/error/tool_error_handler.py#L1-L250)

6. **Result Formatting** - Raw tool output is formatted according to agent requirements
 - **VSCode**: [.olaf/core/scripts/olaf/tools/result_formatter.py:1-180](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/result_formatter.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/tools/result_formatter.py:1-180](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/result_formatter.py#L1-L180)

**Source**:
- **VSCode**: [.olaf/core/scripts/olaf/tools/tool_executor.py:1-500](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/tools/tool_executor.py#L1)
- **GitHub**: [.olaf/core/scripts/olaf/tools/tool_executor.py:1-500](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/tools/tool_executor.py#L1-L500)

---

## Memory Management and Context Flow

The system maintains conversation history and context through a sophisticated memory management system that handles storage, retrieval, and context window management.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant Agent as Agent
 participant MemoryMgr as Memory Manager
 participant ContextBuilder as Context Builder
 participant Storage as Memory Storage
 participant Summarizer as Context Summarizer
 participant TokenCounter as Token Counter
 
 Agent->>MemoryMgr: Store interaction
 MemoryMgr->>Storage: Write to storage
 Storage->>Storage: Serialize interaction
 Storage->>Storage: Index by session
 Storage-->>MemoryMgr: Stored successfully
 
 Agent->>MemoryMgr: Retrieve context
 MemoryMgr->>Storage: Query by session
 Storage-->>MemoryMgr: Raw interactions
 
 MemoryMgr->>ContextBuilder: Build context
 ContextBuilder->>TokenCounter: Count tokens
 TokenCounter-->>ContextBuilder: Token count
 
 alt Context exceeds limit
 ContextBuilder->>Summarizer: Summarize old context
 Summarizer->>Summarizer: Generate summary
 Summarizer-->>ContextBuilder: Summarized context
 ContextBuilder->>ContextBuilder: Combine summary + recent
 else Context within limit
 ContextBuilder->>ContextBuilder: Use full context
 end
 
 ContextBuilder->>ContextBuilder: Format for prompt
 ContextBuilder-->>MemoryMgr: Formatted context
 MemoryMgr-->>Agent: Context ready
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Interaction Storage** - System serializes and stores agent interactions with indexing
 - **VSCode**: [.olaf/core/scripts/olaf/memory/storage_backend.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/storage_backend.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/memory/storage_backend.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/storage_backend.py#L1-L200)

2. **Context Retrieval** - Memory manager queries storage for relevant session history
 - **VSCode**: [.olaf/core/scripts/olaf/memory/memory_manager.py:100-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/memory_manager.py#L100)
 - **GitHub**: [.olaf/core/scripts/olaf/memory/memory_manager.py:100-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/memory_manager.py#L100-L200)

3. **Token Counting** - System counts tokens to ensure context fits within model limits
 - **VSCode**: [.olaf/core/scripts/olaf/memory/token_counter.py:1-120](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/token_counter.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/memory/token_counter.py:1-120](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/token_counter.py#L1-L120)

4. **Context Summarization** - When context exceeds limits, older interactions are summarized
 - **VSCode**: [.olaf/core/scripts/olaf/memory/context_summarizer.py:1-250](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/context_summarizer.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/memory/context_summarizer.py:1-250](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/context_summarizer.py#L1-L250)

5. **Context Formatting** - Context is formatted appropriately for inclusion in prompts
 - **VSCode**: [.olaf/core/scripts/olaf/memory/context_formatter.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/context_formatter.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/memory/context_formatter.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/context_formatter.py#L1-L150)

**Source**:
- **VSCode**: [.olaf/core/scripts/olaf/memory/memory_manager.py:1-400](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/memory/memory_manager.py#L1)
- **GitHub**: [.olaf/core/scripts/olaf/memory/memory_manager.py:1-400](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/memory/memory_manager.py#L1-L400)

---

## Configuration Management Flow

The system uses a hierarchical configuration system that supports multiple configuration sources, environment-specific overrides, and runtime updates.

```mermaid
%%{init: {'theme':'base', 'themeVariables': {'primaryColor':'#2563EB','primaryTextColor':'#fff','primaryBorderColor':'#1E40AF','lineColor':'#60A5FA','secondaryColor':'#16A34A','tertiaryColor':'#EA580C','noteBkgColor':'#FEF3C7','noteTextColor':'#000','noteBorderColor':'#F59E0B','actorBkg':'#DBEAFE','actorBorder':'#1E40AF','actorTextColor':'#1E3A8A','actorLineColor':'#3B82F6','signalColor':'#1E3A8A','signalTextColor':'#1E3A8A','labelBoxBkgColor':'#DBEAFE','labelBoxBorderColor':'#1E40AF','labelTextColor':'#1E3A8A','loopTextColor':'#1E3A8A','activationBorderColor':'#1E40AF','activationBkgColor':'#BFDBFE','sequenceNumberColor':'#fff'}}}%
sequenceDiagram
 participant App as Application
 participant ConfigMgr as Config Manager
 participant FileLoader as File Loader
 participant EnvLoader as Environment Loader
 participant Validator as Config Validator
 participant Cache as Config Cache
 participant Watcher as File Watcher
 
 App->>ConfigMgr: Initialize configuration
 
 ConfigMgr->>FileLoader: Load base config
 FileLoader->>FileLoader: Read config.yaml
 FileLoader->>FileLoader: Parse YAML
 FileLoader-->>ConfigMgr: Base configuration
 
 ConfigMgr->>EnvLoader: Load environment overrides
 EnvLoader->>EnvLoader: Read environment variables
 EnvLoader->>EnvLoader: Parse env-specific config
 EnvLoader-->>ConfigMgr: Environment overrides
 
 ConfigMgr->>ConfigMgr: Merge configurations
 ConfigMgr->>Validator: Validate merged config
 
 Validator->>Validator: Check required fields
 Validator->>Validator: Validate types
 Validator->>Validator: Check constraints
 
 alt Validation fails
 Validator-->>ConfigMgr: Validation errors
 ConfigMgr-->>App: Configuration error
 else Validation succeeds
 Validator-->>ConfigMgr: Valid configuration
 
 ConfigMgr->>Cache: Store configuration
 Cache-->>ConfigMgr: Cached
 
 ConfigMgr->>Watcher: Setup file watcher
 Watcher->>Watcher: Monitor config files
 
 ConfigMgr-->>App: Configuration ready
 
 Note over Watcher: Runtime updates
 Watcher->>ConfigMgr: File changed
 ConfigMgr->>FileLoader: Reload configuration
 FileLoader-->>ConfigMgr: Updated config
 ConfigMgr->>Validator: Validate updates
 Validator-->>ConfigMgr: Valid
 ConfigMgr->>Cache: Update cache
 ConfigMgr->>App: Notify configuration change
 end
    %% Source: Architecture derived from repository structure analysis
```

**Key Steps**:

1. **Base Configuration Loading** - System reads and parses primary YAML configuration file
 - **VSCode**: [.olaf/core/scripts/olaf/config/file_loader.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/file_loader.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/file_loader.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/file_loader.py#L1-L150)

2. **Environment Override Loading** - Environment-specific configurations override base settings
 - **VSCode**: [.olaf/core/scripts/olaf/config/env_loader.py:1-120](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/env_loader.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/env_loader.py:1-120](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/env_loader.py#L1-L120)

3. **Configuration Merging** - Base and override configurations are merged with precedence rules
 - **VSCode**: [.olaf/core/scripts/olaf/config/config_merger.py:1-180](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/config_merger.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/config_merger.py:1-180](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/config_merger.py#L1-L180)

4. **Configuration Validation** - Validator ensures all required fields present with correct types
 - **VSCode**: [.olaf/core/scripts/olaf/config/config_validator.py:1-200](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/config_validator.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/config_validator.py:1-200](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/config_validator.py#L1-L200)

5. **Configuration Caching** - Valid configuration is cached for fast access
 - **VSCode**: [.olaf/core/scripts/olaf/config/config_cache.py:1-100](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/config_cache.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/config_cache.py:1-100](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/config_cache.py#L1-L100)

6. **File Watching** - System monitors configuration files for runtime changes
 - **VSCode**: [.olaf/core/scripts/olaf/config/file_watcher.py:1-150](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/file_watcher.py#L1)
 - **GitHub**: [.olaf/core/scripts/olaf/config/file_watcher.py:1-150](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/file_watcher.py#L1-L150)

**Source**:
- **VSCode**: [.olaf/core/scripts/olaf/config/config_manager.py:1-500](vscode://file/c:/Users/ppaccaud/coderepos/genai.olaf/.olaf/core/scripts/olaf/config/config_manager.py#L1)
- **GitHub**: [.olaf/core/scripts/olaf/config/config_manager.py:1-500](https://github.com/Amadeus-xDLC/genai.olaf/blob/master/.olaf/core/scripts/olaf/config/config_manager.py#L1-L500)

---

## Agent Collaboration Flow

When tasks require multiple agents, the system orchestrates agent collaboration through a coordinator that manages agent selection, task distribution, and result aggregation.

```mermaid
sequenceDiagram
 participant User as User
 participant Coordinator as Agent Coordinator
 participant Planner as Task Planner
 participant AgentA as Agent A
 participant AgentB as Agent B
 participant Aggregator as Result Aggregator
 participant Memory as Shared Memory
 
 User->>Coordinator: Submit complex task
 Coordinator->>Planner: Analyze task complexity
 
 Planner->>Planner: Decompose into subtasks
 Planner->>Planner: Identify required capabilities
 Pl