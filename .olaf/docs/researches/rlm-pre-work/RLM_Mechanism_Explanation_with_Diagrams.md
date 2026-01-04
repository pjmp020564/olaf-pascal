# RLM Mechanism: How It Works with Diagrams

## Core Concept: REPL as External Memory

RLM treats the REPL environment as **external memory** that the LLM can programmatically interact with. Instead of trying to fit everything in context, the LLM uses the REPL to store, search, and manipulate information.

---

## 1) High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     ROOT LLM                                │
│  (Sees: system prompt + current task + REPL summary)        │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ 1. Generates Python code to:
                      │    - Search/extract from context
                      │    - Process/manipulate data
                      │    - Call sub-LLMs for sub-tasks
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   REPL ENVIRONMENT                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │   CONTEXT DATA  │  │  HELPER FUNCS   │  │   STATE      │ │
│  │ (loaded files)  │  │ (llm_query,     │  │ (variables,  │ │
│  │                 │  │  search, etc.)  │  │  results)    │ │
│  └─────────────────┘  └─────────────────┘  └──────────────┘ │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ 2. Executes code, returns:
                      │    - stdout (execution results)
                      │    - stderr (errors)
                      │    - FINAL() or FINAL_VAR() answers
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   ROOT LLM (again)                          │
│  (Sees: execution results + decides next action)           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ 3. Loop continues until:
                      │    - FINAL(answer) found
                      │    - Max iterations reached
                      ▼
               ┌──────────────┐
               │  FINAL ANSWER │
               └──────────────┘
```

---

## 2) The "Context Folding" Process

This is the key insight - how RLM handles massive context:

```
ITERATION 1: Initial Context Loading
┌─────────────────────────────────────────────────────────────┐
│ ROOT LLM sees:                                              │
│ "You have 1000 files loaded in REPL. Use search() to find   │
│  relevant information for: [user question]"                 │
└─────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ REPL EXECUTION:                                             │
│ # LLM generates:                                            │
│ results = search("keyword", "file_pattern")                │
│ relevant_chunks = extract_top_k(results, k=10)              │
│ print("Found 10 relevant sections")                        │
└─────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ ROOT LLM now sees:                                          │
│ "Found 10 relevant sections from 1000 files. Here they are: │
│  [chunk1, chunk2, ..., chunk10]"                            │
└─────────────────────────────────────────────────────────────┘

ITERATION 2: Focused Processing
┌─────────────────────────────────────────────────────────────┐
│ ROOT LLM sees:                                              │
│ "Based on these 10 chunks, analyze patterns and extract     │
│  key insights. Use sub-LLM calls for complex analysis."    │
└─────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│ REPL EXECUTION:                                             │
│ # LLM generates:                                            │
│ insights = llm_query("Analyze this pattern: " + chunk)      │
│ summary = consolidate(insights)                            │
│ print("Analysis complete")                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 3) How the LLM "Knows What to Extract"

This is the most fascinating part - it's not magic, it's **prompt engineering + symbolic scaffolding**:

### A) The System Prompt Provides the "Operating System"

```
SYSTEM PROMPT (simplified):
"You are operating in a REPL environment with:
- search(query, file_pattern): Find relevant files/chunks
- llm_query(prompt): Call sub-LLM for sub-tasks  
- llm_query_batched(prompts): Parallel sub-LLM calls
- FINAL(answer): Return final answer
- FINAL_VAR(var_name): Store answer in variable

Your task: [user question]
Context: [description of available data]

Strategy:
1. First, explore what data is available
2. Search for relevant information
3. Process/analyze what you found
4. Use sub-LLMs for complex sub-tasks
5. Return FINAL(answer) when ready"
```

### B) The "Symbolic Information" in Prompts

```
EXAMPLE PROMPT STRUCTURE:

┌─ Task Description ─┐
│ "Analyze code quality across 500 files"                     │
└────────────────────┘

┌─ Available Data Schema ─┐  
│ "Files are loaded as:                                            │
│  - file_contents[name]: Full source code                        │
│  - file_metadata[name]: Size, language, last_modified           │
│  - dependency_graph: Module import relationships               │
│  - test_results: Coverage and pass/fail data                    │
│  Use search() to find files by pattern or content"              │
└───────────────────────────────────────────────────────────────────┘

┌─ Strategy Guidance ─┐
│ "Recommended approach:                                        │
│  1. Identify high-risk files (large, complex, low coverage)   │
│  2. Use llm_query() to analyze each high-risk file             │
│  3. Consolidate findings into priority ranking                  │
│  4. Return FINAL(priority_list)"                               │
└───────────────────────────────────────────────────────────────┘
```

### C) The LLM's "Decision Process"

```
LLM Decision Flow (simplified):

┌─────────────────┐
│ "I need to X"   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐     ┌─────────────────┐
│ "What data do I  │────▶│ "Is it in REPL?  │
│  need for X?"    │     │  Use search()"   │
└─────────┬───────┘     └─────────────────┘
          │
          ▼
┌─────────────────┐     ┌─────────────────┐
│ "How should I    │────▶│ "Complex task?   │
│  process it?"    │     │  Use llm_query()"│
└─────────┬───────┘     └─────────────────┘
          │
          ▼
┌─────────────────┐     ┌─────────────────┐
│ "Do I have      │────▶│ "Ready to answer│
│  enough info?"  │     │  Use FINAL()"    │
└─────────┬───────┘     └─────────────────┘
          │
          ▼
┌─────────────────┐
│ "Need more info"│
│ "Continue loop" │
└─────────────────┘
```

---

## 4) Concrete Example: Code Analysis Task

### Step-by-Step Execution:

```
USER QUERY: "Find all security vulnerabilities in our codebase"

INITIAL STATE:
- 1000+ Python files loaded in REPL
- System prompt tells LLM what tools are available
- Task: Find security vulnerabilities

ITERATION 1:
┌─ LLM THINKING ─┐
│ "I need to find security issues. First, let me see what files │
│  exist and look for common vulnerability patterns."           │
└─────────────────┘

┌─ LLM GENERATES CODE ─┐
│ # Find files with common vulnerability patterns              │
│ vuln_patterns = ['sql', 'eval', 'exec', 'pickle', 'subprocess'] │
│ suspicious_files = []                                       │
│ for pattern in vuln_patterns:                               │
│     files = search(pattern, '*.py')                         │
│     suspicious_files.extend(files)                          │
│ print(f"Found {len(suspicious_files)} potentially vulnerable files") │
└────────────────────┘

REPL EXECUTES → OUTPUT: "Found 47 potentially vulnerable files"

ITERATION 2:
┌─ LLM THINKING ─┐  
│ "47 files is too many to analyze manually. I'll use sub-LLMs │
│  to analyze each file in parallel for specific vulnerability │
│  types."                                                      │
└─────────────────┘

┌─ LLM GENERATES CODE ─┐
│ # Analyze each file for vulnerabilities                     │
│ analyses = []                                                │
│ for file in suspicious_files[:10]:  # Batch process         │
│     prompt = f"Analyze this file for security vulnerabilities: │
│               {file_contents[file]}"                          │
│     analysis = llm_query(prompt)                             │
│     analyses.append(analysis)                                │
│ print(f"Analyzed 10 files")                                  │
└────────────────────┘

REPL EXECUTES → OUTPUT: "Analyzed 10 files. Found 3 SQL injection risks, 2 eval() uses"

ITERATION 3:
┌─ LLM THINKING ─┐
│ "I have specific vulnerabilities identified. Let me get the   │
│  exact locations and context for each one."                     │
└─────────────────┘

┌─ LLM GENERATES CODE ─┐
│ # Get detailed context for vulnerabilities                    │
│ vuln_details = []                                            │
│ for vuln in found_vulnerabilities:                           │
│     file_name = vuln['file']                                 │
│     line_num = vuln['line']                                  │
│     context = get_context(file_name, line_num, lines=5)     │
│     vuln_details.append({                                     │
│         'file': file_name,                                   │
│         'line': line_num,                                    │
│         'type': vuln['type'],                                │
│         'context': context                                   │
│     })                                                        │
│ FINAL(vuln_details)                                          │
└────────────────────┘

REPL EXECUTES → FINAL ANSWER: Detailed vulnerability report
```

---

## 5) The "Magic" is Actually Smart Prompt Design

### What makes this work:

1. **Structured Environment**: The REPL provides a predictable, programmable interface
2. **Rich Tooling**: `search()`, `llm_query()`, etc. give the LLM "senses"
3. **Clear Task Decomposition**: System prompt guides the LLM's strategy
4. **Iterative Refinement**: Each iteration builds on previous results
5. **Symbolic Grounding**: The LLM operates on concrete data, not just text

### Why it's not just random:

```
NOT THIS: 
LLM: "I think I should look for... uh... files?"

BUT THIS:
LLM: "I have search() available. The task is security analysis.
     Common vulnerability patterns are X, Y, Z.
     Let me search for these patterns first."
```

The prompt provides:
- **What tools are available**
- **What the data schema looks like**  
- **Recommended strategies**
- **Success criteria**

---

## 6) Performance vs. Traditional Approaches

```
Traditional LLM (context window limited):
┌─────────────────┐
│ Prompt: "Analyze │ 1000 files for security issues"
│ [file1, file2,   │ 
│  ... file1000]   │  ← Hits context limit
└─────────────────┘
         │
         ▼
┌─────────────────┐
│ "I can only see  │
│  first 50 files" │
└─────────────────┘

RLM Approach:
┌─────────────────┐
│ Prompt: "You have │ 1000 files loaded. Use search() to find
│  security issues" │  relevant files, then analyze them."
└─────────────────┘
         │
         ▼
┌─────────────────┐
│ LLM programs:    │
│ "search('vuln')" │ → Finds 47 files
│ "llm_query(...)" │ → Analyzes each
│ "FINAL(report)"  │ → Complete answer
└─────────────────┘
```

---

## 7) Key Insights

1. **The LLM doesn't "know" what to extract initially** - it uses the provided tools to discover and explore
2. **The prompt provides the "knowledge"** about what tools exist and what strategies are effective
3. **Each iteration refines understanding** based on concrete results from the REPL
4. **Sub-LLM calls provide specialization** - different models can focus on different aspects
5. **The REPL acts as "working memory"** - persistent state across iterations

This is why RLM can handle arbitrarily large contexts while maintaining coherent reasoning - it's not trying to hold everything in "attention" at once, but rather building understanding incrementally through programmatic interaction.
