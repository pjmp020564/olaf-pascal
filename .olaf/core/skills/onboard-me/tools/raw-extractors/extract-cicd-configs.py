#!/usr/bin/env python3
"""
CI/CD and Build Configuration Detector for Project Onboarding

Detects CI/CD pipelines, containerization setups, and build systems
across repositories to understand automation and deployment patterns.
"""

import json
import sys
from pathlib import Path
from typing import Dict, List


class CICDConfigDetector:
    """Detects CI/CD configurations, Docker setups, and build systems."""
    
    # CI/CD platform detection patterns
    CICD_PATTERNS = {
        "github_actions": [".github/workflows/*.yml", ".github/workflows/*.yaml"],
        "gitlab_ci": [".gitlab-ci.yml"],
        "jenkins": ["Jenkinsfile", "jenkins/*.groovy"],
        "azure_pipelines": ["azure-pipelines.yml", "azure-pipelines.yaml"],
        "circleci": [".circleci/config.yml"],
        "travis": [".travis.yml"],
        "bitbucket": ["bitbucket-pipelines.yml"],
        "drone": [".drone.yml"],
    }
    
    # Docker and containerization patterns
    DOCKER_PATTERNS = {
        "dockerfile": ["Dockerfile", "*/Dockerfile", "docker/Dockerfile"],
        "docker_compose": ["docker-compose.yml", "docker-compose.yaml", "*/docker-compose.yml"],
        "dockerignore": [".dockerignore"],
    }
    
    # Build system patterns
    BUILD_PATTERNS = {
        "make": ["Makefile", "makefile", "GNUmakefile"],
        "cmake": ["CMakeLists.txt", "*/CMakeLists.txt"],
        "gradle": ["build.gradle", "build.gradle.kts", "settings.gradle"],
        "maven": ["pom.xml"],
        "npm": ["package.json"],
        "yarn": ["yarn.lock"],
        "pnpm": ["pnpm-lock.yaml"],
        "cargo": ["Cargo.toml"],
        "go": ["go.mod"],
        "msbuild": ["*.csproj", "*.sln"],
        "ant": ["build.xml"],
    }
    
    def __init__(self, repo_path: str):
        """Initialize detector with repository path."""
        self.repo = Path(repo_path)
        if not self.repo.exists():
            raise FileNotFoundError(f"Repository path not found: {repo_path}")
    
    def detect_all(self) -> Dict:
        """Detect all CI/CD, Docker, and build configurations."""
        return {
            "cicd_configs": self._detect_cicd(),
            "docker_configs": self._detect_docker(),
            "build_systems": self._detect_build_systems(),
        }
    
    def _detect_cicd(self) -> List[Dict]:
        """Detect CI/CD pipeline configurations."""
        configs = []
        
        for platform, patterns in self.CICD_PATTERNS.items():
            for pattern in patterns:
                # Handle glob patterns
                if "*" in pattern:
                    matches = list(self.repo.glob(pattern))
                else:
                    matches = [self.repo / pattern] if (self.repo / pattern).exists() else []
                
                for file_path in matches:
                    if file_path.is_file():
                        configs.append({
                            "type": platform,
                            "path": str(file_path.relative_to(self.repo))
                        })
        
        return configs
    
    def _detect_docker(self) -> List[Dict]:
        """Detect Docker and containerization configurations."""
        configs = []
        
        for config_type, patterns in self.DOCKER_PATTERNS.items():
            for pattern in patterns:
                # Handle glob patterns
                if "*" in pattern:
                    matches = list(self.repo.glob(pattern))
                else:
                    matches = [self.repo / pattern] if (self.repo / pattern).exists() else []
                
                for file_path in matches:
                    if file_path.is_file():
                        configs.append({
                            "type": config_type,
                            "path": str(file_path.relative_to(self.repo))
                        })
        
        return configs
    
    def _detect_build_systems(self) -> List[Dict]:
        """Detect build system configurations."""
        systems = []
        
        for build_type, patterns in self.BUILD_PATTERNS.items():
            for pattern in patterns:
                # Handle glob patterns
                if "*" in pattern:
                    matches = list(self.repo.glob(pattern))
                else:
                    matches = [self.repo / pattern] if (self.repo / pattern).exists() else []
                
                for file_path in matches:
                    if file_path.is_file():
                        systems.append({
                            "type": build_type,
                            "path": str(file_path.relative_to(self.repo))
                        })
        
        return systems


def main():
    """Main entry point for CLI execution."""
    if len(sys.argv) < 2:
        print("Usage: extract-cicd-configs.py <repo_path>", file=sys.stderr)
        sys.exit(1)
    
    repo_path = sys.argv[1]
    
    try:
        detector = CICDConfigDetector(repo_path)
        results = detector.detect_all()
        print(json.dumps(results, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
