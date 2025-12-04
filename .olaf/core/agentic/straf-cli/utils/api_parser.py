"""
API Parser - Multi-language API endpoint discovery using tree-sitter

This module provides tree-sitter based AST parsing for discovering API endpoints
across multiple programming languages and frameworks.

Supported:
- Java: Spring Boot (@RestController, @RequestMapping), JAX-RS (@Path, @GET, @POST)
- Python: Flask (@app.route), FastAPI (@app.get, @app.post), Django (urlpatterns)
- Go: net/http (http.Handle), Gin (router.GET, router.POST), Echo (e.GET, e.POST)
- C#: ASP.NET Core ([HttpGet], [HttpPost], [Route])
- C/C++: REST frameworks (basic pattern matching)

Requirements: tree-sitter (optional - falls back to regex if not available)
"""

import os
import re
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path

try:
    from tree_sitter import Language, Parser
    TREE_SITTER_AVAILABLE = True
except ImportError:
    TREE_SITTER_AVAILABLE = False


@dataclass
class APIEndpoint:
    """
    Represents a discovered API endpoint
    
    Attributes:
        endpoint: API endpoint path (e.g., "/api/users")
        method: HTTP method or operation (GET, POST, Query, Mutation)
        api_type: API type (REST, SOAP, GraphQL)
        language: Programming language (java, python, go, csharp, c, cpp)
        file_path: Source file path
        line_number: Line number in source file
        description: Description from comments/docstrings
        parameters: List of parameter names
        response_type: Response type/schema
        has_documentation: Whether documentation exists
        has_tests: Whether tests exist
        has_specification: Whether specification exists
        documentation_generated: Generated in this run
        tests_generated: Generated in this run
        spec_generated: Generated in this run
        test_data_generated: Generated in this run
    """
    endpoint: str
    method: str
    api_type: str  # REST, SOAP, GraphQL
    language: str  # java, python, go, csharp, c, cpp
    file_path: str
    line_number: int = 0
    description: Optional[str] = None
    parameters: List[str] = field(default_factory=list)
    response_type: Optional[str] = None
    has_documentation: bool = False
    has_tests: bool = False
    has_specification: bool = False
    documentation_generated: bool = False
    tests_generated: bool = False
    spec_generated: bool = False
    test_data_generated: bool = False


class APIParser:
    """
    Multi-language API parser using tree-sitter and regex fallback
    
    Discovers API endpoints by parsing source code files and extracting
    route definitions, annotations, and decorators.
    """
    
    # File extensions to scan by language
    LANGUAGE_EXTENSIONS = {
        'java': ['.java'],
        'python': ['.py'],
        'go': ['.go'],
        'csharp': ['.cs'],
        'c': ['.c'],
        'cpp': ['.cpp', '.cc', '.cxx']
    }
    
    # Directories to exclude from scanning
    EXCLUDE_DIRS = {
        'node_modules', 'venv', '.venv', 'env', '.env',
        '__pycache__', '.git', '.svn', 'build', 'dist',
        'target', 'bin', 'obj', '.idea', '.vscode',
        'test', 'tests', '__tests__', 'testing',
        'vendor', 'vendors', 'third_party', 'dependencies',
        'node_modules', 'site-packages', 'lib', 'libs',
        'examples', 'example', 'demo', 'demos', 'sample', 'samples'
    }
    
    # File patterns to exclude (test files, example files, etc.)
    EXCLUDE_FILE_PATTERNS = [
        '_test.go',      # Go test files
        'test.go',
        '_test.py',      # Python test files
        'test_*.py',
        '*_test.java',   # Java test files
        'Test*.java',
        '*Test.java',
        'example.', 'Example.',  # Example files
        'sample.', 'Sample.',     # Sample files
    ]
    
    def __init__(self):
        """Initialize the API parser"""
        self.use_tree_sitter = TREE_SITTER_AVAILABLE
        if not self.use_tree_sitter:
            print("Warning: tree-sitter not available, using regex fallback")
    
    def _should_exclude_file(self, file_path: str) -> bool:
        """
        Check if a file should be excluded based on path patterns
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if file should be excluded
        """
        file_path_lower = file_path.lower()
        file_name = os.path.basename(file_path_lower)
        
        # Exclude test files
        for pattern in self.EXCLUDE_FILE_PATTERNS:
            if pattern.startswith('*'):
                if file_name.endswith(pattern[1:]):
                    return True
            elif pattern.endswith('*'):
                if file_name.startswith(pattern[:-1]):
                    return True
            elif pattern in file_name:
                return True
        
        # Exclude paths containing test/vendor/example directories
        path_parts = file_path_lower.split(os.sep)
        excluded_path_keywords = ['test', 'vendor', 'example', 'sample', 'demo', 'mock', 'fixture']
        if any(keyword in path_parts for keyword in excluded_path_keywords):
            return True
        
        return False
    
    def discover_apis(self, repo_path: str) -> List[APIEndpoint]:
        """
        Discover all API endpoints in a repository
        
        Args:
            repo_path: Path to repository root
            
        Returns:
            List of discovered API endpoints
        """
        apis = []
        
        # Scan each language
        for language, extensions in self.LANGUAGE_EXTENSIONS.items():
            language_apis = self._scan_language(repo_path, language, extensions)
            apis.extend(language_apis)
        
        return apis
    
    def _scan_language(
        self,
        repo_path: str,
        language: str,
        extensions: List[str]
    ) -> List[APIEndpoint]:
        """
        Scan repository for APIs in a specific language
        
        Args:
            repo_path: Repository path
            language: Language name
            extensions: File extensions to scan
            
        Returns:
            List of discovered endpoints
        """
        apis = []
        
        # Find all files with matching extensions
        for root, dirs, files in os.walk(repo_path):
            # Exclude directories
            dirs[:] = [d for d in dirs if d not in self.EXCLUDE_DIRS]
            
            for file in files:
                if any(file.endswith(ext) for ext in extensions):
                    file_path = os.path.join(root, file)
                    
                    # Skip excluded files (tests, examples, dependencies)
                    if self._should_exclude_file(file_path):
                        continue
                    
                    file_apis = self._parse_file(file_path, language)
                    apis.extend(file_apis)
        
        return apis
    
    def _parse_file(self, file_path: str, language: str) -> List[APIEndpoint]:
        """
        Parse a single file for API endpoints
        
        Args:
            file_path: Path to source file
            language: Programming language
            
        Returns:
            List of discovered endpoints
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Use language-specific parser
            if language == 'java':
                return self._parse_java(file_path, content)
            elif language == 'python':
                return self._parse_python(file_path, content)
            elif language == 'go':
                return self._parse_go(file_path, content)
            elif language == 'csharp':
                return self._parse_csharp(file_path, content)
            elif language in ('c', 'cpp'):
                return self._parse_c_cpp(file_path, content)
            
        except Exception as e:
            # Silently skip files with errors
            pass
        
        return []
    
    def _parse_java(self, file_path: str, content: str) -> List[APIEndpoint]:
        """Parse Java files for Spring Boot and JAX-RS endpoints"""
        apis = []
        
        # Spring Boot patterns
        # @RequestMapping, @GetMapping, @PostMapping, etc.
        mapping_patterns = [
            (r'@GetMapping\s*\(\s*["\']([^"\']+)["\']', 'GET'),
            (r'@PostMapping\s*\(\s*["\']([^"\']+)["\']', 'POST'),
            (r'@PutMapping\s*\(\s*["\']([^"\']+)["\']', 'PUT'),
            (r'@DeleteMapping\s*\(\s*["\']([^"\']+)["\']', 'DELETE'),
            (r'@PatchMapping\s*\(\s*["\']([^"\']+)["\']', 'PATCH'),
            (r'@RequestMapping\s*\([^)]*value\s*=\s*["\']([^"\']+)["\']', 'GET'),
        ]
        
        for pattern, method in mapping_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                endpoint = match.group(1)
                line_number = content[:match.start()].count('\n') + 1
                
                apis.append(APIEndpoint(
                    endpoint=endpoint,
                    method=method,
                    api_type='REST',
                    language='java',
                    file_path=file_path,
                    line_number=line_number
                ))
        
        # JAX-RS patterns
        # @Path annotation
        path_pattern = r'@Path\s*\(\s*["\']([^"\']+)["\']'
        path_matches = re.finditer(path_pattern, content)
        
        for match in path_matches:
            endpoint = match.group(1)
            line_number = content[:match.start()].count('\n') + 1
            
            # Look for HTTP method annotations nearby
            method = 'GET'  # Default
            if re.search(r'@POST', content[match.start():match.start()+200]):
                method = 'POST'
            elif re.search(r'@PUT', content[match.start():match.start()+200]):
                method = 'PUT'
            elif re.search(r'@DELETE', content[match.start():match.start()+200]):
                method = 'DELETE'
            
            apis.append(APIEndpoint(
                endpoint=endpoint,
                method=method,
                api_type='REST',
                language='java',
                file_path=file_path,
                line_number=line_number
            ))
        
        # SOAP patterns (JAX-WS)
        # @WebService, @WebMethod
        webservice_pattern = r'@WebService.*?@WebMethod\s*(?:\([^)]*name\s*=\s*["\']([^"\']+)["\'])?'
        soap_matches = re.finditer(webservice_pattern, content, re.DOTALL)
        
        for match in soap_matches:
            operation = match.group(1) if match.group(1) else 'operation'
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=operation,
                method='SOAP',
                api_type='SOAP',
                language='java',
                file_path=file_path,
                line_number=line_number
            ))
        
        # GraphQL patterns (graphql-java)
        # .type("Query").dataFetcher("field", ...)
        graphql_pattern = r'\.type\s*\(\s*["\']([^"\']+)["\']\s*\)\.dataFetcher\s*\(\s*["\']([^"\']+)["\']'
        gql_matches = re.finditer(graphql_pattern, content)
        
        for match in gql_matches:
            operation_type = match.group(1)  # Query or Mutation
            field = match.group(2)
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=field,
                method=operation_type,
                api_type='GraphQL',
                language='java',
                file_path=file_path,
                line_number=line_number
            ))
        
        return apis
    
    def _parse_python(self, file_path: str, content: str) -> List[APIEndpoint]:
        """Parse Python files for Flask, FastAPI, Django endpoints"""
        apis = []
        
        # Flask patterns
        # @app.route('/path')
        flask_pattern = r'@app\.route\s*\(\s*["\']([^"\']+)["\'](?:.*?methods\s*=\s*\[["\']([A-Z]+)["\']\])?'
        flask_matches = re.finditer(flask_pattern, content)
        
        for match in flask_matches:
            endpoint = match.group(1)
            method = match.group(2) if match.group(2) else 'GET'
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=endpoint,
                method=method,
                api_type='REST',
                language='python',
                file_path=file_path,
                line_number=line_number
            ))
        
        # FastAPI patterns
        # @app.get('/path'), @app.post('/path'), etc.
        fastapi_patterns = [
            (r'@app\.get\s*\(\s*["\']([^"\']+)["\']', 'GET'),
            (r'@app\.post\s*\(\s*["\']([^"\']+)["\']', 'POST'),
            (r'@app\.put\s*\(\s*["\']([^"\']+)["\']', 'PUT'),
            (r'@app\.delete\s*\(\s*["\']([^"\']+)["\']', 'DELETE'),
            (r'@app\.patch\s*\(\s*["\']([^"\']+)["\']', 'PATCH'),
        ]
        
        for pattern, method in fastapi_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                endpoint = match.group(1)
                line_number = content[:match.start()].count('\n') + 1
                
                apis.append(APIEndpoint(
                    endpoint=endpoint,
                    method=method,
                    api_type='REST',
                    language='python',
                    file_path=file_path,
                    line_number=line_number
                ))
        
        # SOAP patterns (spyne, zeep)
        # @rpc decorator
        soap_pattern = r'@rpc\s*\([^)]*\s*([\w]+)\s*,'
        soap_matches = re.finditer(soap_pattern, content)
        
        for match in soap_matches:
            # Find the function name after decorator
            func_search = re.search(r'def\s+(\w+)\s*\(', content[match.end():match.end()+100])
            if func_search:
                operation = func_search.group(1)
                line_number = content[:match.start()].count('\n') + 1
                
                apis.append(APIEndpoint(
                    endpoint=operation,
                    method='SOAP',
                    api_type='SOAP',
                    language='python',
                    file_path=file_path,
                    line_number=line_number
                ))
        
        # GraphQL patterns (graphene, strawberry, ariadne)
        # class Query(graphene.ObjectType): field = graphene.Field(...)
        graphql_query_pattern = r'class\s+(Query|Mutation)\s*\([^)]*\):.*?([\w]+)\s*=\s*(?:graphene\.Field|strawberry\.field)'
        gql_matches = re.finditer(graphql_query_pattern, content, re.DOTALL)
        
        for match in gql_matches:
            operation_type = match.group(1)
            field = match.group(2)
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=field,
                method=operation_type,
                api_type='GraphQL',
                language='python',
                file_path=file_path,
                line_number=line_number
            ))
        
        return apis
    
    def _parse_go(self, file_path: str, content: str) -> List[APIEndpoint]:
        """Parse Go files for net/http, Gin, Echo, Gorilla Mux endpoints"""
        apis = []
        
        # Gorilla Mux patterns (including custom wrappers like HandlePlandexFn)
        # HandlePlandexFn(r, prefix+"/path", false, handlers.CreateAccountHandler).Methods("POST")
        # or similar patterns: router.HandleFunc("/path", handler).Methods("POST")
        mux_pattern = r'(?:HandlePlandexFn|router\.HandleFunc|r\.HandleFunc)\s*\([^,]*,\s*(?:prefix\s*\+\s*)?["\']([^"\']+)["\'][^)]*\)\.Methods\s*\(\s*["\']([A-Z]+)["\']'
        mux_matches = re.finditer(mux_pattern, content)
        
        for match in mux_matches:
            endpoint = match.group(1)
            method = match.group(2)
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=endpoint,
                method=method,
                api_type='REST',
                language='go',
                file_path=file_path,
                line_number=line_number
            ))
        
        # Gin patterns
        # router.GET("/path", handler)
        gin_patterns = [
            (r'router\.GET\s*\(\s*["\']([^"\']+)["\']', 'GET'),
            (r'router\.POST\s*\(\s*["\']([^"\']+)["\']', 'POST'),
            (r'router\.PUT\s*\(\s*["\']([^"\']+)["\']', 'PUT'),
            (r'router\.DELETE\s*\(\s*["\']([^"\']+)["\']', 'DELETE'),
            (r'router\.PATCH\s*\(\s*["\']([^"\']+)["\']', 'PATCH'),
        ]
        
        for pattern, method in gin_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                endpoint = match.group(1)
                line_number = content[:match.start()].count('\n') + 1
                
                apis.append(APIEndpoint(
                    endpoint=endpoint,
                    method=method,
                    api_type='REST',
                    language='go',
                    file_path=file_path,
                    line_number=line_number
                ))
        
        # net/http patterns
        # http.HandleFunc("/path", handler)
        http_pattern = r'http\.HandleFunc\s*\(\s*["\']([^"\']+)["\']'
        http_matches = re.finditer(http_pattern, content)
        
        for match in http_matches:
            endpoint = match.group(1)
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=endpoint,
                method='GET',  # Default, actual method determined at runtime
                api_type='REST',
                language='go',
                file_path=file_path,
                line_number=line_number
            ))
        
        return apis
    
    def _parse_csharp(self, file_path: str, content: str) -> List[APIEndpoint]:
        """Parse C# files for ASP.NET Core endpoints"""
        apis = []
        
        # ASP.NET Core patterns
        # [HttpGet("path")], [Route("path")]
        aspnet_patterns = [
            (r'\[HttpGet\s*\(\s*["\']([^"\']+)["\']', 'GET'),
            (r'\[HttpPost\s*\(\s*["\']([^"\']+)["\']', 'POST'),
            (r'\[HttpPut\s*\(\s*["\']([^"\']+)["\']', 'PUT'),
            (r'\[HttpDelete\s*\(\s*["\']([^"\']+)["\']', 'DELETE'),
            (r'\[HttpPatch\s*\(\s*["\']([^"\']+)["\']', 'PATCH'),
        ]
        
        for pattern, method in aspnet_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                endpoint = match.group(1)
                line_number = content[:match.start()].count('\n') + 1
                
                apis.append(APIEndpoint(
                    endpoint=endpoint,
                    method=method,
                    api_type='REST',
                    language='csharp',
                    file_path=file_path,
                    line_number=line_number
                ))
        
        # SOAP patterns (WCF)
        # [OperationContract]
        soap_pattern = r'\[OperationContract.*?\]\s*(?:\w+\s+)+?(\w+)\s*\('
        soap_matches = re.finditer(soap_pattern, content, re.DOTALL)
        
        for match in soap_matches:
            operation = match.group(1)
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=operation,
                method='SOAP',
                api_type='SOAP',
                language='csharp',
                file_path=file_path,
                line_number=line_number
            ))
        
        return apis
    
    def _parse_c_cpp(self, file_path: str, content: str) -> List[APIEndpoint]:
        """Parse C/C++ files for REST framework endpoints"""
        apis = []
        
        # Basic pattern matching for common REST frameworks
        # This is simplified - real implementations vary widely
        
        # Example: CROW framework (C++)
        # CROW_ROUTE(app, "/path")
        crow_pattern = r'CROW_ROUTE\s*\([^,]+,\s*["\']([^"\']+)["\']'
        crow_matches = re.finditer(crow_pattern, content)
        
        for match in crow_matches:
            endpoint = match.group(1)
            line_number = content[:match.start()].count('\n') + 1
            
            apis.append(APIEndpoint(
                endpoint=endpoint,
                method='GET',
                api_type='REST',
                language='cpp',
                file_path=file_path,
                line_number=line_number
            ))
        
        return apis
