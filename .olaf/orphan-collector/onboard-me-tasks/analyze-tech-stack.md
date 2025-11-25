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

Read dependency configuration files for EACH detected language:
- Java Maven: Parse `pom.xml` for `<dependencies>`
- Java Gradle: Parse `build.gradle` for dependencies
- JavaScript/TypeScript: Parse `package.json` dependencies and devDependencies
- Python: Parse `requirements.txt`, `pyproject.toml`
- Go: Parse `go.mod` for require statements
- .NET: Parse `.csproj` PackageReference items

**IMPORTANT for multi-language projects**:
- Extract dependencies for EACH language separately
- Categorize by language and purpose (runtime, dev, test)
- For Go: List all modules from `go.mod` require blocks
- For Python: Count ALL Python scripts with main entry points

Store key dependencies (top 10-15 per language or all if <20):
- Database drivers
- HTTP clients  
- Testing frameworks
- Logging frameworks
- Security libraries
- UI frameworks
- Build tools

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
- `dependencies`: List of key dependencies (structured by language if multi-language)
- `build_commands`: List of build commands (one per language/project)
- `run_commands`: List of run commands (categorized: CLI tools, web servers, extensions)
- `setup_commands`: List of setup/install commands (per language)
- `ci_cd_detected`: Boolean
- `ci_cd_platform`: CI/CD platform name (if detected)
- `dockerfile_exists`: Boolean
- `docker_base_image`: Base image (if Dockerfile exists)
- `deployment_platform`: Detected deployment platform (deep mode only)
- `go_module_info`: {path, go_version, dependencies} (if Go detected)
- `python_tools_count`: Number of Python CLI tools/scripts with entry points
