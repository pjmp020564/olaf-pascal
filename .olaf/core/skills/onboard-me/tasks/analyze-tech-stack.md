---
task_id: "analyze-tech-stack"
task_name: "Analyze tech stack and build"
dependencies: ["repo_path", "primary_language", "framework", "build_tool", "depth_mode"]
---

# Task: Analyze Tech Stack and Build

## Input Context
**Required Context Variables**: 
- `repo_path`: Repository path
- `primary_language`: Main language
- `framework`: Framework name
- `build_tool`: Build tool name
- `depth_mode`: Onboarding depth level

**Required Files**: Build configuration files
**Required Tools**: `read_file`, `grep_search`

## Task Instructions

### 1. Extract Dependencies (All Modes)

Read dependency configuration file:
- Java Maven: Parse `pom.xml` for `<dependencies>`
- Java Gradle: Parse `build.gradle` for dependencies
- JavaScript: Parse `package.json` dependencies
- Python: Parse `requirements.txt`, `pyproject.toml`
- .NET: Parse `.csproj` PackageReference items

Store key dependencies (top 10-15 most important):
- Database drivers
- HTTP clients
- Testing frameworks
- Logging frameworks
- Security libraries

### 2. Analyze Build Configuration (All Modes)

Extract build commands:
- Read build file for build/compile commands
- Identify standard commands:
  - `mvn clean install`, `./gradlew build`
  - `npm install && npm run build`
  - `pip install -r requirements.txt`
  - `dotnet build`

Store in `build_commands` list.

### 3. Analyze Run Configuration (All Modes)

Extract run commands:
- Check for run scripts in build files
- Check `package.json` scripts section
- Check README for run instructions
- Check for common patterns (Spring Boot jar, npm start, python main.py)

Store in `run_commands` list.

### 4. Detect CI/CD (Standard & Deep Modes)

If `depth_mode` in ["standard", "deep"]:
- Check for `.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `azure-pipelines.yml`
- Set `ci_cd_detected = true/false`
- Store CI/CD platform name if found

### 5. Detect Containerization (Standard & Deep Modes)

If `depth_mode` in ["standard", "deep"]:
- Check for `Dockerfile`, `docker-compose.yml`, `.dockerignore`
- Set `dockerfile_exists = true/false`
- If exists, note base image and exposed ports

### 6. Analyze Deployment Configuration (Deep Mode Only)

If `depth_mode == "deep"`:
- Check for Kubernetes manifests (`k8s/`, `*.yaml`)
- Check for Terraform/CloudFormation files
- Check for deployment documentation

## Output Requirements

**Context Variables Created**:
- `dependencies`: List of key dependencies
- `build_commands`: List of build commands
- `run_commands`: List of run commands
- `setup_commands`: List of setup/install commands
- `ci_cd_detected`: Boolean
- `ci_cd_platform`: CI/CD platform name (if detected)
- `dockerfile_exists`: Boolean
- `docker_base_image`: Base image (if Dockerfile exists)
- `deployment_platform`: Detected deployment platform (deep mode only)
