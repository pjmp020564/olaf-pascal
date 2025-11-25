# Strands CLI - AWS Strands Multi-Agent Command-Line Interface

A comprehensive command-line interface demonstrating AWS Strands patterns for building multi-agent systems. This reference implementation showcases eight different agent patterns, from simple Q&A to complex multi-agent collaboration.

## Overview

The Strands CLI is a complete, production-ready implementation that demonstrates:
- **Think Tool**: Agent reasoning and planning
- **Workflows**: Multi-step orchestration
- **Memory**: Context persistence across interactions
- **Subagents**: Specialized agent spawning
- **Cross-Agent Communication**: Multi-agent coordination
- **Error Handling**: Graceful failure and recovery
- **Observability**: Logging and performance tracking

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Commands](#commands)
- [Configuration](#configuration)
- [IAM Permissions](#iam-permissions)
- [Usage Examples](#usage-examples)
- [Architecture](#architecture)
- [Troubleshooting](#troubleshooting)
- [Development](#development)

## Installation

### Prerequisites

- Python 3.8 or higher
- AWS account with Bedrock access
- AWS credentials configured

### Step 1: Install Dependencies

```bash
cd reference-implementations/strands-cli
pip install -r ../../requirements.txt
```

### Step 2: Configure AWS Credentials

Choose one of the following methods:

**Option A: AWS CLI Configuration**
```bash
aws configure --profile bedrock
# Enter your AWS Access Key ID, Secret Access Key, and region
```

**Option B: Environment Variables**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-east-1
```

**Option C: IAM Role** (if running on EC2/ECS)
- Attach an IAM role with Bedrock permissions to your instance

### Step 3: Enable Bedrock Models

1. Go to AWS Console → Amazon Bedrock → Model access
2. Request access to Claude models (Haiku, Sonnet, Opus)
3. Wait for approval (usually instant for Claude models)

### Step 4: Create Configuration File (Optional)

```bash
cp strands_cli_config.json.example strands_cli_config.json
# Edit strands_cli_config.json with your preferences
```

### Step 5: Verify Installation

```bash
python cli.py ask "What is AWS Strands?"
```

If you see a response, installation is successful!

## Quick Start

### Simple Question Answering

```bash
python cli.py ask "What are the benefits of serverless computing?"
```

### Data Analysis

```bash
# Create sample data
echo "Sales: Product A: 1250 units, Product B: 890 units" > data.txt

# Analyze it
python cli.py analyze --file data.txt --output report.txt
```

### Multi-Agent Collaboration

```bash
python cli.py collaborate \
  --topic "AWS Lambda optimization" \
  --goal "Reduce costs by 30%"
```

## Commands

The Strands CLI provides eight commands demonstrating different AWS Strands patterns:

### 1. `ask` - Simple Q&A with Think Tool

**Pattern**: Single agent with think tool for reasoning

```bash
python cli.py ask "Your question here"
```

**Use Cases**:
- Quick questions about AWS services
- Technical concept explanations
- Best practice recommendations
- Architecture guidance

**Documentation**: [ASK_USAGE.md](commands/ASK_USAGE.md)

### 2. `analyze` - Multi-Step Workflow with Subagents

**Pattern**: Workflow orchestration with specialized subagents

```bash
python cli.py analyze --file <input_file> --output <output_file> [--format text|json|html]
```

**Use Cases**:
- Data file analysis
- Report generation
- Multi-stage processing
- Structured workflows

**Documentation**: [ANALYZE_USAGE.md](commands/ANALYZE_USAGE.md)

### 3. `collaborate` - Multi-Agent Coordination

**Pattern**: Multiple agents with cross-agent communication

```bash
python cli.py collaborate --topic <topic> --goal <goal> [--prompts-file <file>]
```

**Use Cases**:
- Complex problem solving
- Architecture design
- System audits
- Strategy development

**Documentation**: [COLLABORATE_USAGE.md](commands/COLLABORATE_USAGE.md)

### 4. `document` - Codebase Documentation Generation

**Pattern**: Large-scale analysis with memory and subagents

```bash
python cli.py document --repo <path> --output <file> [--audience developer|business|architect]
```

**Use Cases**:
- Generating developer documentation
- Creating business overviews
- Documenting legacy codebases
- Architecture documentation

**Documentation**: [DOCUMENT_COMMAND_OVERVIEW.md](DOCUMENT_COMMAND_OVERVIEW.md)

### 5. `multi-persona` - Multi-Persona Analysis

**Pattern**: Multiple specialized agents analyzing from different perspectives

```bash
python cli.py multi-persona --solution <path> --output <file> [--prompts-file <file>]
```

**Use Cases**:
- Comprehensive solution analysis
- Multi-repository assessments
- Stakeholder-specific insights
- Architecture reviews

**Documentation**: [MULTI_PERSONA_GUIDE.md](MULTI_PERSONA_GUIDE.md)

### 6. `migration-plan` - Migration Planning

**Pattern**: Automated discovery and planning with architecture preservation

```bash
python cli.py migration-plan --solution <path> --output <file> [--prompt-file <file>]
```

**Use Cases**:
- Technology migration planning
- Legacy system modernization
- Framework upgrades
- Architecture evolution

**Documentation**: [MIGRATION_PLAN_GUIDE.md](MIGRATION_PLAN_GUIDE.md)

### 7. `migration-implement` - Incremental Migration

**Pattern**: Component-level migration with validation

```bash
python cli.py migration-implement \
  --component-path <path> \
  --component-name <name> \
  --output <dir> \
  [--reference <path>] \
  [--validate] \
  [--visual-compare]
```

**Use Cases**:
- Incremental component migration
- UI framework transitions
- Code modernization
- Migration validation

### 8. `team-design` - Conversational Design

**Pattern**: Peer-to-peer multi-agent dialogue

```bash
python cli.py team-design --request <text> [--codebase <path>] [--output <file>]
```

**Use Cases**:
- Collaborative design sessions
- Architecture discussions
- Feature planning
- Design reviews

**Documentation**: [TEAM_DESIGN_GUIDE.md](TEAM_DESIGN_GUIDE.md)

## Configuration

### Configuration File

Create `strands_cli_config.json` in the CLI directory:

```json
{
  "aws_profile": "bedrock",
  "bedrock_region": "us-east-1",
  "default_model": "us.anthropic.claude-sonnet-4-20250514-v1:0",
  "memory_dir": ".strands_memory",
  "max_iterations": 10,
  "temperature": 0.7,
  "log_level": "INFO"
}
```

### Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `aws_profile` | AWS credentials profile name | `bedrock` |
| `bedrock_region` | AWS region for Bedrock API | `us-east-1` |
| `default_model` | Bedrock model ID to use | `us.anthropic.claude-sonnet-4-20250514-v1:0` |
| `memory_dir` | Directory for agent memory storage | `.strands_memory` |
| `max_iterations` | Maximum agent reasoning iterations | `10` |
| `temperature` | Response randomness (0.0-1.0) | `0.7` |
| `log_level` | Logging level (DEBUG, INFO, WARNING, ERROR) | `INFO` |

### Command-Line Overrides

Override configuration via command-line flags:

```bash
# Use different AWS profile
python cli.py --profile production ask "Question"

# Use different region
python cli.py --region us-west-2 ask "Question"

# Use specific model
python cli.py --model us.anthropic.claude-sonnet-4-20250514-v1:0 ask "Question"

# Enable verbose logging
python cli.py --verbose ask "Question"
```

### Model Selection

Choose the right model for your use case:

| Model | Speed | Cost | Best For |
|-------|-------|------|----------|
| Claude Haiku | Fast | Low | Simple questions, quick tasks |
| Claude Sonnet | Medium | Medium | Most use cases, balanced performance |
| Claude Opus | Slow | High | Complex reasoning, critical tasks |

**Model IDs**:
- Haiku: `us.anthropic.claude-3-5-haiku-20241022-v1:0`
- Sonnet: `us.anthropic.claude-sonnet-4-20250514-v1:0`
- Opus: `anthropic.claude-3-opus-20240229-v1:0`

## IAM Permissions

### Minimum Required Permissions

Create an IAM policy with these permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BedrockModelAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": [
        "arn:aws:bedrock:*::foundation-model/anthropic.claude-*",
        "arn:aws:bedrock:*::foundation-model/us.anthropic.claude-*"
      ]
    },
    {
      "Sid": "CloudWatchLogging",
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:log-group:/aws/strands/*"
    }
  ]
}
```

### Recommended Permissions (with Observability)

For production use with full observability:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "BedrockModelAccess",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream",
        "bedrock:GetFoundationModel",
        "bedrock:ListFoundationModels"
      ],
      "Resource": "*"
    },
    {
      "Sid": "CloudWatchLogging",
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents",
        "logs:DescribeLogStreams"
      ],
      "Resource": "arn:aws:logs:*:*:log-group:/aws/strands/*"
    },
    {
      "Sid": "CloudWatchMetrics",
      "Effect": "Allow",
      "Action": [
        "cloudwatch:PutMetricData"
      ],
      "Resource": "*",
      "Condition": {
        "StringEquals": {
          "cloudwatch:namespace": "StrandsCLI"
        }
      }
    },
    {
      "Sid": "XRayTracing",
      "Effect": "Allow",
      "Action": [
        "xray:PutTraceSegments",
        "xray:PutTelemetryRecords"
      ],
      "Resource": "*"
    }
  ]
}
```

### Attaching Permissions

**For IAM Users**:
```bash
aws iam put-user-policy \
  --user-name your-username \
  --policy-name StrandsCLIPolicy \
  --policy-document file://strands-cli-policy.json
```

**For IAM Roles** (EC2/ECS):
```bash
aws iam put-role-policy \
  --role-name your-role-name \
  --policy-name StrandsCLIPolicy \
  --policy-document file://strands-cli-policy.json
```

## Usage Examples

### Example 1: AWS Best Practices Q&A

```bash
python cli.py ask "What are AWS Lambda best practices for production?"
```

### Example 2: Sales Data Analysis

```bash
# Create sample data
cat > sales.txt << EOF
Q4 2024 Sales Report
Product A: 1250 units, $125,000
Product B: 890 units, $67,200
Product C: 2100 units, $189,000
EOF

# Analyze with HTML output
python cli.py analyze --file sales.txt --output report.html --format html

# Open in browser
open report.html  # macOS
start report.html # Windows
```

### Example 3: Architecture Design Collaboration

```bash
python cli.py collaborate \
  --topic "Microservices architecture for e-commerce platform" \
  --goal "Design scalable, cost-effective architecture"
```

### Example 4: Codebase Documentation

```bash
# Document for developers
python cli.py document \
  --repo ./my-project \
  --output DEVELOPER_DOCS.md \
  --audience developer

# Document for business stakeholders
python cli.py document \
  --repo ./my-project \
  --output BUSINESS_OVERVIEW.md \
  --audience business
```

### Example 5: Custom Agent Prompts

Create `custom_prompts.json`:

```json
{
  "research": "You are a cloud cost optimization specialist. Focus on cost analysis and savings opportunities.",
  "planning": "Create cost-reduction plans with ROI calculations and risk assessment.",
  "execution": "Implement cost optimizations with minimal service disruption.",
  "review": "Validate cost savings and identify additional optimization opportunities."
}
```

Run with custom prompts:

```bash
python cli.py collaborate \
  --topic "AWS infrastructure costs" \
  --goal "Reduce monthly costs by 40%" \
  --prompts-file custom_prompts.json
```

### Example 6: Verbose Logging for Debugging

```bash
python cli.py --verbose analyze --file data.txt --output report.txt
```

Output includes:
- Detailed stage-by-stage logging
- Token usage per agent
- Duration for each operation
- Full workflow statistics

## Architecture

### High-Level Architecture

```mermaid
graph TD
    A[CLI Parser<br/>cli.py] --> B[Command Handlers]
    
    B --> C1[ask_handler]
    B --> C2[analyze_handler]
    B --> C3[collaborate_handler]
    B --> C4[document_handler]
    B --> C5[multi_persona_handler]
    B --> C6[migration_plan_handler]
    B --> C7[migration_implement_handler]
    B --> C8[team_design_handler]
    
    C1 --> D1[qa_agent]
    C2 --> D2[analysis_agents]
    C3 --> D3[collaboration_agents]
    C4 --> D4[documentation_agents]
    C5 --> D5[multi_persona_agents]
    C6 --> D6[migration_planning_agents]
    C7 --> D7[migration_implementation_agents]
    C8 --> D8[team_conversation_agents]
    
    D1 --> E[Utility Layer]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
    D6 --> E
    D7 --> E
    D8 --> E
    
    E --> F1[memory_manager]
    E --> F2[output_formatter]
    E --> F3[error_handler]
    E --> F4[token_tracker]
    
    F1 --> G[AWS Bedrock]
    F2 --> G
    F3 --> G
    F4 --> G
    
    style A fill:#e1f5ff
    style B fill:#fff4e1
    style E fill:#f3e5f5
    style G fill:#e8f5e9
```

### Command Pattern Architectures

#### Ask Command (Simple Think Tool)

```mermaid
graph LR
    A[User Question] --> B[QA Agent]
    B --> C[Think Tool]
    C --> D[Bedrock LLM]
    D --> E[Response]
    
    style B fill:#e1f5ff
    style C fill:#fff4e1
    style D fill:#f3e5f5
```

#### Analyze Command (Workflow + Subagents)

```mermaid
graph TD
    A[Input File] --> B[Analysis Coordinator]
    B --> C[Data Loader Subagent]
    B --> D[Analyzer Subagent]
    B --> E[Visualizer Subagent]
    
    C --> F[Memory Store]
    D --> F
    E --> F
    
    F --> G[Aggregator]
    G --> H[Output Report]
    
    style B fill:#e1f5ff
    style C fill:#fff4e1
    style D fill:#fff4e1
    style E fill:#fff4e1
    style F fill:#f3e5f5
```

#### Collaborate Command (Multi-Agent Coordination)

```mermaid
graph TD
    A[Task Description] --> B[Coordinator Agent]
    
    B --> C[Architect Agent]
    B --> D[Security Agent]
    B --> E[Cost Optimizer Agent]
    B --> F[DevOps Agent]
    
    C --> G[Message Bus]
    D --> G
    E --> G
    F --> G
    
    G --> H[Shared Memory]
    H --> B
    
    B --> I[Consensus Builder]
    I --> J[Final Recommendation]
    
    style B fill:#e1f5ff
    style C fill:#fff4e1
    style D fill:#fff4e1
    style E fill:#fff4e1
    style F fill:#fff4e1
    style G fill:#f3e5f5
    style H fill:#f3e5f5
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Handler
    participant Agent
    participant Memory
    participant Bedrock
    participant Output
    
    User->>CLI: Execute command
    CLI->>CLI: Parse arguments
    CLI->>CLI: Load configuration
    
    CLI->>Handler: Route to handler
    Handler->>Agent: Initialize agent(s)
    
    Agent->>Memory: Load context
    Memory-->>Agent: Previous state
    
    Agent->>Bedrock: Invoke model
    Bedrock-->>Agent: Response
    
    Agent->>Memory: Store results
    Agent->>Output: Format output
    
    Output-->>User: Display results
```

### Pattern Implementations

| Command | Pattern | Agents | Memory | Workflow | Cross-Agent Comm |
|---------|---------|--------|--------|----------|------------------|
| ask | Think Tool | 1 | ✗ | ✗ | ✗ |
| analyze | Workflow + Subagents | 3 | ✓ | ✓ | ✗ |
| collaborate | Multi-Agent | 4 | ✓ | ✓ | ✓ |
| document | Large-Scale Analysis | 5+ | ✓ | ✓ | ✓ |
| multi-persona | Specialized Agents | 5 | ✓ | ✓ | ✓ |
| migration-plan | Discovery + Planning | 3 | ✓ | ✓ | ✗ |
| migration-implement | Validation | 3 | ✓ | ✓ | ✗ |
| team-design | Peer Dialogue | 4 | ✓ | ✓ | ✓ |

### Directory Structure

```
strands-cli/
├── cli.py                      # Main CLI entry point
├── README.md                   # This file
├── strands_cli_config.json     # Configuration (create from .example)
│
├── commands/                   # Command handlers
│   ├── ask_handler.py
│   ├── analyze_handler.py
│   ├── collaborate_handler.py
│   ├── document_handler.py
│   ├── multi_persona_handler.py
│   ├── migration_plan_handler.py
│   ├── migration_implement_handler.py
│   └── team_design_handler.py
│
├── agents/                     # Agent implementations
│   ├── qa_agent.py
│   ├── analysis_agents.py
│   ├── collaboration_agents.py
│   ├── documentation_agents.py
│   ├── multi_persona_analysis_agents.py
│   ├── migration_planning_agents.py
│   ├── migration_implementation_agents.py
│   └── team_conversation_agents.py
│
├── utils/                      # Shared utilities
│   ├── memory_manager.py
│   ├── output_formatter.py
│   ├── error_handler.py
│   └── token_tracker.py
│
├── examples/                   # Standalone examples
│   ├── ask_example.py
│   ├── analyze_example.py
│   ├── collaborate_example.py
│   └── document_example.py
│
└── .strands_memory/           # Agent memory storage (auto-created)
```

## Troubleshooting

### Common Issues

#### 1. "Failed to initialize Bedrock client"

**Cause**: AWS credentials not configured or invalid

**Solutions**:
```bash
# Check credentials
aws sts get-caller-identity

# Configure credentials
aws configure --profile bedrock

# Or set environment variables
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1
```

#### 2. "Model not available in region"

**Cause**: Bedrock model not enabled or not available in your region

**Solutions**:
- Go to AWS Console → Bedrock → Model access
- Request access to Claude models
- Try a different region (us-east-1 or us-west-2 recommended)

```bash
python cli.py --region us-east-1 ask "Question"
```

#### 3. "Rate limit exceeded"

**Cause**: Too many requests to Bedrock API

**Solutions**:
- Wait a few seconds and retry
- The CLI automatically retries with exponential backoff
- Consider using a different model or region
- Request quota increase in AWS Console

#### 4. "Command not found" or "Module not found"

**Cause**: Dependencies not installed or wrong directory

**Solutions**:
```bash
# Install dependencies
pip install -r ../../requirements.txt

# Ensure you're in the correct directory
cd reference-implementations/strands-cli

# Verify Python version
python --version  # Should be 3.8+
```

#### 5. "Permission denied" errors

**Cause**: Insufficient IAM permissions

**Solutions**:
- Check IAM policy includes `bedrock:InvokeModel`
- Verify policy is attached to your user/role
- See [IAM Permissions](#iam-permissions) section

#### 6. "Empty or invalid response"

**Cause**: Model output parsing issue or network problem

**Solutions**:
```bash
# Enable verbose logging to see raw responses
python cli.py --verbose ask "Question"

# Try a different model
python cli.py --model us.anthropic.claude-3-5-haiku-20241022-v1:0 ask "Question"

# Check network connectivity
curl https://bedrock-runtime.us-east-1.amazonaws.com
```

#### 7. "File not found" (analyze command)

**Cause**: Input file path incorrect

**Solutions**:
```bash
# Use absolute path
python cli.py analyze --file /full/path/to/file.txt --output report.txt

# Or relative path from CLI directory
python cli.py analyze --file ../../data/file.txt --output report.txt

# Verify file exists
ls -la file.txt
```

### Debugging Tips

**Enable Verbose Logging**:
```bash
python cli.py --verbose <command> <args>
```

**Check Configuration**:
```bash
# View current configuration
cat strands_cli_config.json

# Test with minimal config
python cli.py --profile default --region us-east-1 ask "Test"
```

**Test AWS Connectivity**:
```bash
# Test Bedrock access
aws bedrock list-foundation-models --region us-east-1

# Test with AWS CLI
aws bedrock-runtime invoke-model \
  --model-id us.anthropic.claude-3-5-haiku-20241022-v1:0 \
  --body '{"anthropic_version":"bedrock-2023-05-31","messages":[{"role":"user","content":"Hello"}],"max_tokens":100}' \
  --region us-east-1 \
  output.json
```

**Check Logs**:
```bash
# View recent logs
tail -f strands_cli.log

# Search for errors
grep ERROR strands_cli.log
```

### Getting Help

If you're still experiencing issues:

1. **Check the documentation**:
   - Command-specific guides in `commands/` directory
   - Pattern documentation in `docs/` directory

2. **Review examples**:
   - Standalone examples in `examples/` directory
   - Test scripts: `test_*.py`

3. **Enable debug logging**:
   ```bash
   python cli.py --verbose <command> <args> 2>&1 | tee debug.log
   ```

4. **Check AWS Service Health**:
   - Visit AWS Service Health Dashboard
   - Check Bedrock service status in your region

## Development

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test file
python test_analyze.py
python test_custom_prompts.py
python test_token_tracker.py

# Run with verbose output
python -m pytest -v
```

### Adding a New Command

1. **Create command handler** in `commands/`:
```python
# commands/mycommand_handler.py
def handle_mycommand(args, config):
    """Handle mycommand execution"""
    # Implementation
    return 0  # Success
```

2. **Create agent implementation** in `agents/`:
```python
# agents/mycommand_agent.py
class MyCommandAgent:
    """Agent for mycommand"""
    # Implementation
```

3. **Add to CLI parser** in `cli.py`:
```python
mycommand_parser = subparsers.add_parser(
    'mycommand',
    help='Description',
    description='Detailed description'
)
# Add arguments
```

4. **Add routing** in `cli.py`:
```python
elif args.command == 'mycommand':
    from commands.mycommand_handler import handle_mycommand
    return handle_mycommand(args, self.config)
```

5. **Create documentation**:
   - `commands/MYCOMMAND_USAGE.md`
   - Update this README

6. **Add tests**:
   - `test_mycommand.py`

### Code Style

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Document all public functions and classes
- Keep functions focused and single-purpose
- Handle errors gracefully with informative messages

### Performance Monitoring

The CLI includes built-in performance tracking:

```python
from utils.token_tracker import TokenTracker

tracker = TokenTracker()
tracker.start_operation("my_operation")
# ... do work ...
tracker.end_operation("my_operation", tokens_used=1234)
tracker.print_summary()
```

## Related Documentation

### Core Concepts
- [Think Tool](../../docs/01-core-concepts/think-tool.md)
- [Workflows](../../docs/01-core-concepts/workflows.md)
- [Memory](../../docs/01-core-concepts/memory.md)
- [Cross-Agent Communication](../../docs/01-core-concepts/cross-agent-communication.md)
- [Subagents](../../docs/01-core-concepts/subagents.md)

### Patterns
- [Combining Patterns](../../docs/02-patterns/combining-patterns.md)
- [Error Handling](../../docs/02-patterns/error-handling.md)
- [Debugging](../../docs/02-patterns/debugging.md)

### Examples
- [Basic Examples](../../examples/01-basic/)
- [Intermediate Examples](../../examples/02-intermediate/)
- [Advanced Examples](../../examples/03-advanced/)

## License

This reference implementation is part of the AWS Strands Learning Guide.

## Contributing

This is a reference implementation for learning purposes. Feel free to:
- Extend with new commands
- Add custom agent implementations
- Improve error handling
- Enhance documentation

## Support

For issues or questions:
1. Check the [Troubleshooting](#troubleshooting) section
2. Review command-specific documentation in `commands/`
3. Examine example implementations in `examples/`
4. Enable verbose logging for detailed diagnostics
