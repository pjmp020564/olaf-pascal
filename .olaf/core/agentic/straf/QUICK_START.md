# STRAF Quick Start Guide

## Prerequisites

1. **AWS Setup**
   ```bash
   # Configure AWS credentials
   aws configure --profile bedrock
   # Or use existing SSO: aws sso login --profile bedrock
   ```

2. **Install Dependencies**
   ```bash
   pip install strands-agents strands-agents-tools boto3 psutil requests beautifulsoup4
   ```

## Basic Usage

### 1. Direct Agent Execution
```bash
# Run synchronously (wait for completion)
python olaf-core/competencies/straf/tools/olaf_strands_agent.py \
  --prompt "researcher/search-and-learn.md" \
  --context "Learn about AWS Strands SDK" \
  --aws-profile bedrock
```

### 2. Background Agent Spawning
```bash
# Spawn agent in background
python olaf-core/competencies/straf/tools/olaf_strands_wrapper.py \
  --prompt "developer/review-code.md" \
  --context "Review STRAF integration"

# Check status
python olaf-core/competencies/straf/tools/olaf_strands_wrapper.py \
  --status --task-id <TASK_ID>

# Get results
python olaf-core/competencies/straf/tools/olaf_strands_wrapper.py \
  --get-output --task-id <TASK_ID>
```

### 3. Programmatic API
```python
from olaf_strands_api import OLAFStrandsAPI

api = OLAFStrandsAPI(project_root="../../../../")
result = api.spawn_agent(
    prompt="technical-writer/create-presentation-plan.md",
    context="Topic: STRAF Overview, Audience: Developers"
)
print(f"Task ID: {result['task_id']}")
```

## Running the Demonstration

Execute the STRAF capabilities demonstration:

```bash
# Using OLAF prompt system
olaf straf/demonstrate-straf-capabilities

# Or directly with agent
python olaf-core/competencies/straf/tools/olaf_strands_agent.py \
  --prompt "straf/demonstrate-straf-capabilities.md" \
  --context "Full STRAF capabilities showcase"
```

## Common Issues

- **AWS Access**: Ensure Bedrock access is enabled in your AWS account
- **Model Access**: Check available models with `check_bedrock_models.py`
- **Permissions**: Verify your AWS profile has Bedrock invoke permissions
- **Dependencies**: Install all required Python packages

## Next Steps

1. Review the full documentation in `tools/README.md`
2. Explore example scripts in the tools directory
3. Run stress tests with `stress_test_agents.py`
4. Integrate with your OLAF workflows