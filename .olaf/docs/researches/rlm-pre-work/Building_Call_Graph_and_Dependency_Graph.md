# Building Call Graph and Dependency Graph: Practical Approaches

## Call Graph: What It Is

A **call graph** maps which functions/methods call which other functions/methods.

```
SIMPLE EXAMPLE:
UserController.updateUser() 
    └── UserService.processUser()
        └── UserRepository.findById()
        └── UserRepository.save()
        └── EmailService.sendNotification()
```

---

## 3 Ways to Build Call Graph (From Simple to Complex)

### Method 1: Static Analysis with Tree-Sitter (Basic but Fast)

**What you get**: Direct function calls in the code
**Accuracy**: ~70-80% (misses dynamic calls)
**Speed**: Very fast
**Complexity**: Low

```python
# Example: Building basic call graph with tree-sitter
def build_call_graph(code_files):
    call_graph = {}
    
    for file in code_files:
        tree = parser.parse(file.content)
        
        # Find all function calls
        for call_node in tree.root_node.walk():
            if call_node.type == 'call_expression':
                function_name = extract_call_name(call_node)
                containing_function = find_containing_function(call_node)
                
                if containing_function not in call_graph:
                    call_graph[containing_function] = []
                call_graph[containing_function].append(function_name)
    
    return call_graph
```

**What this catches**:
- `userService.processUser()` - Direct calls
- `repository.save(user)` - Method calls
- `Math.max(a, b)` - Static method calls

**What this misses**:
- Interface/abstract method calls
- Reflection calls
- Dependency injection
- Event listeners
- Callback functions

---

### Method 2: Pattern-Based Analysis (Medium Complexity)

**What you get**: Direct calls + common framework patterns
**Accuracy**: ~85-90% (catches most framework patterns)
**Speed**: Medium
**Complexity**: Medium

```python
# Example: Framework pattern matching
def analyze_framework_patterns(code_files):
    call_graph = {}
    
    for file in code_files:
        # Spring DI patterns
        if '@Autowired' in file.content:
            # Find injected fields and their usage
            injected_fields = find_autowired_fields(file)
            for field in injected_fields:
                calls = find_field_usage(file, field)
                add_to_call_graph(calls)
        
        # REST endpoint patterns
        if '@RestController' in file.content:
            endpoints = find_rest_endpoints(file)
            for endpoint in endpoints:
                service_calls = find_service_calls(endpoint)
                add_to_call_graph(service_calls)
        
        # Event listener patterns
        if '@EventListener' in file.content:
            events = find_event_listeners(file)
            for event in events:
                event_handlers = find_event_handlers(event)
                add_to_call_graph(event_handlers)
    
    return call_graph
```

**Framework patterns to detect**:
- Spring: `@Autowired`, `@Service`, `@RestController`
- Angular: Component dependencies, Service injections
- Django: View → Model → Service patterns
- Node.js: Express routes → Service → Repository

---

### Method 3: LSP-Based Semantic Analysis (Most Accurate)

**What you get**: True semantic understanding with type resolution
**Accuracy**: ~95-98% (near-perfect for static calls)
**Speed**: Slow
**Complexity**: High

```python
# Example: Using LSP for call graph
def build_lsp_call_graph(workspace_path):
    # Start LSP server for each language
    lsp_servers = start_lsp_servers(workspace_path)
    call_graph = {}
    
    for file in workspace_files:
        # Get semantic information from LSP
        symbols = lsp_servers[file.language].document_symbols(file.path)
        
        for symbol in symbols:
            if symbol.kind == 'function' or symbol.kind == 'method':
                # Find all references to this function
                references = lsp_servers[file.language].references(
                    file.path, symbol.range.start
                )
                
                # Build call relationships
                callers = [ref for ref in references if ref.is_call]
                call_graph[symbol.name] = [caller.location for caller in callers]
    
    return call_graph
```

**Advantages of LSP**:
- Resolves interface implementations
- Handles inheritance correctly
- Understands generic types
- Provides go-to-definition accuracy
- Handles overloaded methods

**Challenges**:
- Need to run LSP server for each language
- Memory intensive for large codebases
- Complex setup and maintenance
- May not work for all languages/frameworks

---

## Dependency Graph: What It Is

A **dependency graph** maps which modules/files depend on which other modules/files.

```
SIMPLE EXAMPLE:
UserService.java
    ├── UserRepository.java (import)
    ├── EmailService.java (import)
    ├── spring-boot-starter-data-jpa (dependency)
    └── spring-boot-starter-mail (dependency)
```

---

## 3 Ways to Build Dependency Graph

### Method 1: Import/Require Analysis (Basic)

**What you get**: Module-level dependencies from imports
**Accuracy**: ~80% (good for most cases)
**Speed**: Very fast
**Complexity**: Low

```python
# Example: Building dependency graph from imports
def build_dependency_graph(code_files):
    dependency_graph = {}
    
    for file in code_files:
        imports = extract_imports(file.content)
        dependencies = []
        
        for import_stmt in imports:
            # Map import to actual file/module
            target_file = resolve_import_to_file(import_stmt, file.path)
            if target_file:
                dependencies.append(target_file)
        
        dependency_graph[file.path] = dependencies
    
    return dependency_graph

def extract_imports(content):
    imports = []
    # Language-specific patterns
    patterns = [
        r'import\s+([\w.]+);',           # Java
        r'from\s+([\w.]+)\s+import',     # Python
        r'require\([\'"]([\w.]+)[\'"]\)', # Node.js
        r'#include\s+[<"]([\w.]+)[>"]'   # C/C++
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, content)
        imports.extend(matches)
    
    return imports
```

---

### Method 2: Build File Analysis (Medium)

**What you get**: External dependencies from build files
**Accuracy**: ~90% (captures all declared dependencies)
**Speed**: Fast
**Complexity**: Medium

```python
# Example: Analyzing build files
def analyze_build_dependencies(project_root):
    dependencies = {}
    
    # Maven/Gradle (Java)
    if os.path.exists(f"{project_root}/pom.xml"):
        dependencies.update(parse_maven_dependencies())
    
    if os.path.exists(f"{project_root}/build.gradle"):
        dependencies.update(parse_gradle_dependencies())
    
    # npm/yarn (Node.js)
    if os.path.exists(f"{project_root}/package.json"):
        dependencies.update(parse_npm_dependencies())
    
    # pip (Python)
    if os.path.exists(f"{project_root}/requirements.txt"):
        dependencies.update(parse_pip_dependencies())
    
    return dependencies

def parse_maven_dependencies():
    # Parse pom.xml for <dependency> entries
    dependencies = {}
    # Implementation details...
    return dependencies
```

---

### Method 3: Combined Analysis (Most Complete)

**What you get**: Internal + external dependencies
**Accuracy**: ~95%
**Speed**: Medium
**Complexity**: Medium-High

```python
# Example: Combined dependency analysis
def build_complete_dependency_graph(project_root):
    # Internal dependencies (from imports)
    internal_deps = build_dependency_graph_from_code(project_root)
    
    # External dependencies (from build files)
    external_deps = analyze_build_dependencies(project_root)
    
    # Configuration dependencies
    config_deps = analyze_configuration_dependencies(project_root)
    
    # Runtime dependencies (from annotations/decorators)
    runtime_deps = analyze_runtime_dependencies(project_root)
    
    return {
        'internal': internal_deps,
        'external': external_deps,
        'configuration': config_deps,
        'runtime': runtime_deps
    }
```

---

## Recommended Approach for Stack Trace Analysis

### For **Minimum Viable** (Fast, Good Enough):

```
USE STATIC ANALYSIS + PATTERN MATCHING:

1. Call Graph:
   ├── Extract direct calls with tree-sitter
   ├── Add framework patterns (Spring, Angular, etc.)
   └── Mark uncertain relationships with confidence scores

2. Dependency Graph:
   ├── Extract imports/requires
   ├── Parse build files (pom.xml, package.json)
   └── Add configuration file references
```

### Implementation Example:

```python
def build_minimum_viable_graphs(project_root):
    # Step 1: Parse all code files
    code_files = parse_all_code_files(project_root)
    
    # Step 2: Build basic call graph
    call_graph = build_static_call_graph(code_files)
    call_graph = enhance_with_framework_patterns(call_graph, code_files)
    
    # Step 3: Build dependency graph
    dependency_graph = build_import_dependency_graph(code_files)
    dependency_graph = enhance_with_build_deps(dependency_graph, project_root)
    
    # Step 4: Add confidence scores
    call_graph = add_confidence_scores(call_graph)
    dependency_graph = add_confidence_scores(dependency_graph)
    
    return {
        'call_graph': call_graph,
        'dependency_graph': dependency_graph
    }
```

---

## What LLM Gets From These Graphs

### With Call Graph:
```
STACK TRACE: NullPointerException at UserService.java:45

LLM CAN QUERY:
├── "Who calls UserService.processUser()?"
│   └── UserController.updateUser(), AdminController.bulkUpdate()
├── "What does UserService.processUser() call?"
│   └── UserRepository.findById(), EmailService.sendNotification()
├── "What are the entry points to this code?"
│   └── REST endpoints: PUT /users/{id}, POST /admin/users/bulk
└── "Is this called from multiple places?"
    └── Yes, 2 different controllers
```

### With Dependency Graph:
```
STACK TRACE: ClassNotFoundException at UserService.java:3

LLM CAN QUERY:
├── "What does UserService depend on?"
│   └── UserRepository, EmailService, spring-boot-starter-data-jpa
├── "Are there circular dependencies?"
│   └── No detected cycles
├── "What external libraries are involved?"
│   └── Spring Boot JPA, Mail starter
└── "What might be missing from classpath?"
    └── Check if spring-boot-starter-data-jpa is in dependencies
```

---

## Quality vs. Effort Trade-offs

| Approach | Accuracy | Speed | Complexity | When to Use |
|----------|----------|-------|------------|-------------|
| Static Only | 70-80% | Very Fast | Low | Quick analysis, large codebases |
| Static + Patterns | 85-90% | Fast | Medium | Most production use cases |
| LSP Semantic | 95-98% | Slow | High | Critical systems, small codebases |
| Combined | 90-95% | Medium | Medium-High | Best overall approach |

---

## Practical Recommendation

**For stack trace analysis, use Static + Patterns**:

1. **It's fast enough** for real-time analysis
2. **It's accurate enough** for most debugging scenarios
3. **It handles common frameworks** that cause most errors
4. **It marks uncertainty** so LLM knows when to be cautious
5. **It's maintainable** without complex LSP setup

**Add LSP only if**:
- You have very high accuracy requirements
- Your codebase is small enough for LSP to be practical
- You have resources to maintain LSP infrastructure

The key insight: **Good enough + fast is better than perfect + slow** for debugging scenarios.
