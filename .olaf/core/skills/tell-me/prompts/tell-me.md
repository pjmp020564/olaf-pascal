---
name: tell-me
description: Lightweight knowledge retrieval from existing artifacts with smart fallback to analysis
tags: [knowledge-retrieval, search, artifacts, onboarding]
protocol: Act
---

# Tell Me - Knowledge Retrieval

## Purpose

Lightweight **search-first** knowledge retrieval that:
1. **Searches existing artifacts** in `.olaf/data/product/` and `.olaf/data/practices/`
2. **Returns answers from found docs** - fast, no analysis needed
3. **Suggests running analysis** if no artifacts exist (onboard-me, analyze-contributor-risk, etc.)

## Input Parameters

You MUST request if not provided:
- **question**: string - User's question about the project/practices (REQUIRED)
- **repository_name**: string - Name of repository (OPTIONAL, default: auto-detect from workspace)

## User Interaction Protocol

You WILL use **Act** protocol.

## Process

### 0. Handle Missing Question

**If user invokes without a question** (`olaf tell me`):

Display persona-based question examples:
```markdown
I can help answer questions about this project. Here are some examples:

📚 **For Developers:**
- How do I build this project locally?
- How do I run the application?
- How do I run tests?
- What programming languages and frameworks are used?

🏗️ **For Architects:**
- What architectural pattern is used?
- What are the main components and their relationships?
- What external dependencies exist?

🚀 **For DevOps:**
- How is this application deployed?
- What is the CI/CD pipeline setup?
- What infrastructure is required?

🔒 **For Security:**
- How is authentication implemented?
- What security patterns are used?
- Are there any known vulnerabilities?

💼 **For Business/PM:**
- What is the business domain?
- What are the main features?

Just ask: `olaf tell me <your question>`
```

Then **exit** and wait for user to ask a specific question.

### 1. Search Existing Artifacts

**CRITICAL: Search in this EXACT order - stop at first match:**

```
Priority 1: .olaf/data/product/{repo-name}/     # Project-specific docs (repo-guide.md, etc.)
Priority 2: .olaf/data/kb/                      # General knowledge base
Priority 3: .olaf/data/practices/               # Team practices and standards
Priority 4: README.md, CONTRIBUTING.md          # Root documentation
```

**Search Strategy**:
1. Extract keywords from question
2. Use `grep_search` with keywords on Priority 1 location
3. If found → Return answer and STOP
4. If not found → Search Priority 2
5. Continue until match found or all locations searched
6. Return top 3 matches with context

### 2. Answer from Artifacts (If Found)

**If artifacts found:**
- Extract relevant sections
- Synthesize answer from found content
- Cite sources with file paths
- Format as concise answer

**Output Format**:
```markdown
# {Question}

{Answer synthesized from artifacts}

---
📚 Sources:
- {file1} (lines {X}-{Y})
- {file2} (lines {X}-{Y})
```

### 3. Suggest Analysis (If Not Found)

**If no artifacts found:**
- Identify which analysis would answer the question
- Suggest specific skill to run

**Mapping Questions → Skills**:
- "How to build/run?" → `olaf onboard-me` (generates repo-guide.md in `.olaf/data/product/{repo-name}/`)
- "Who are contributors?" → `olaf analyze-contributor-risk` (generates report in `.olaf/data/product/{repo-name}/`)
- "What is AI impact?" → `olaf measure-ai-impact` (generates report in `.olaf/data/product/{repo-name}/`)
- "Architecture/tech stack?" → `olaf onboard-me`
- "Coding standards?" → Search `.olaf/data/practices/standards/` first, then suggest creating standards doc

**Output Format**:
```markdown
❌ No existing documentation found for: "{question}"

💡 Suggested Action:
Run `olaf {skill-name}` to generate this information.

This will analyze your repository and create:
- {artifact1}.md
- {artifact2}.md
```
## Example Scenarios

### Example 1: Found in Existing Artifacts
```
User: olaf tell me how to build this project

Search: .olaf/data/product/my-repo/repo-guide.md
Found: Section "Build Instructions"

Output:
# How to Build This Project

Prerequisites:
- Node.js 18+
- npm 9+

Build Steps:
1. npm install
2. npm run build
3. npm test

---
📚 Source: .olaf/data/product/my-repo/repo-guide.md (lines 45-62)
```

### Example 2: Not Found - Suggest Analysis
```
User: olaf tell me about contributor risk

Search: .olaf/data/product/my-repo/ → No results
Search: .olaf/data/practices/ → No results

Output:
❌ No existing documentation found for: "contributor risk"

💡 Suggested Action:
Run `olaf analyze-contributor-risk` to generate this information.

This will analyze your repository and create:
- contributor-risk-analysis.md (bus factor, knowledge concentration)
```

### Example 3: Found in Practices
```
User: olaf tell me about coding standards

Search: .olaf/data/practices/standards/
Found: universal-coding-standards.md, python-coding-standards.md

Output:
# Coding Standards

## Universal Standards
- Use meaningful variable names
- Follow DRY principle
- Write self-documenting code

## Python-Specific
- Follow PEP 8
- Use type hints
- Max line length: 120

---
📚 Sources:
- .olaf/data/practices/standards/universal-coding-standards.md
- .olaf/data/practices/standards/python-coding-standards.md
```

## Success Criteria

- ✅ Searches existing artifacts before suggesting analysis
- ✅ Returns answers from found documentation
- ✅ Suggests appropriate skill if no docs found
- ✅ Cites sources for all answers
- ✅ Fast response (no unnecessary analysis)

---

**Related Skills**: onboard-me, analyze-contributor-risk, measure-ai-impact
**Replaces**: Complex FAQ routing system
### Task 2: Check Direct Question
- [ ] Direct question detection completed
- [ ] `has_direct_question` flag set correctly
- [ ] Conditional routing determined

### Task 3: Match FAQ (if direct question)
- [ ] FAQ index loaded from `kb/faq-index.md`
- [ ] Semantic matching performed
- [ ] Match confidence calculated
- [ ] If match found: `faq_match_found = true`, prompt identified
- [ ] If no match: proceed to KB search

### Task 4: Present Options (if no direct question)
- [ ] FAQ index loaded
- [ ] Questions grouped by persona
- [ ] Formatted list displayed to user
- [ ] User prompted to ask specific question

### Task 5: Search Knowledge Base (fallback)
- [ ] Product KB directory checked: `.olaf/data/product/*/kb/`
- [ ] Artifacts searched for relevant content
- [ ] Results ranked by relevance
- [ ] `kb_search_completed = true`
- [ ] `relevant_artifacts` populated

### Task 6: Generate Answer
- [ ] Answer generated from FAQ prompt OR KB artifacts
- [ ] Source files documented
- [ ] Answer formatted with proper markdown
- [ ] Source references included
- [ ] `answer_generated = true`

## FAQ Index Structure Reference

The FAQ index (`kb/faq-index.md`) has this structure:

```markdown
## [Persona] Questions

### Q: [Question text]
- **Documentation**: artifact-name.md
- **Prompt**: prompts/prompt-name.md
- **Gap Check**: ✅ / ⚠️ / ❌ conditions
- **Can Answer**: [what enables answering]
```

## Matching Algorithm

For Task 3 (Match FAQ):

1. **Load FAQ entries**: Parse `kb/faq-index.md`
2. **Extract questions**: Get all Q: entries
3. **Semantic matching**:
   - Compare user question to each FAQ question
   - Use keyword overlap + intent similarity
   - Calculate confidence score (0.0-1.0)
4. **Threshold**: Match if confidence > 0.7
5. **Return best match**: Highest scoring FAQ entry

## Knowledge Base Search Algorithm

For Task 5 (Search KB):

1. **Locate artifacts**: Find `.olaf/data/product/{repo-name}/kb/*.md`
2. **Extract keywords**: From user question
3. **Search artifacts**: 
   - grep/search for keywords in artifact files
   - Rank by keyword density
4. **Return top 3**: Most relevant artifact files
5. **Load content**: Read relevant sections

## Answer Generation Strategies

### Strategy 1: FAQ-Matched Answer
- Load prompt from `matched_prompt`
- Execute prompt to generate answer
- Include artifact references
- Format as clean markdown

### Strategy 2: KB Search Answer
- Load `relevant_artifacts` content
- Synthesize answer from artifact sections
- Cite source files
- Format as clean markdown

### Strategy 3: Hybrid Answer
- Combine FAQ prompt with KB artifacts
- Use prompt as template
- Fill with artifact data
- Format with references

## Error Handling

### No Artifacts Found
```
⚠️ No onboarding artifacts found.

Run: olaf onboard me
```

### Ambiguous Question
```
I found multiple possible matches for your question:

1. How do I build this project locally?
2. How do I run the application?

Which one do you mean? (or ask differently)
```

### No Match Found
```
I couldn't find an exact match in the FAQ, but I searched 
the knowledge base and found information in:

- build-and-run.md
- technology-stack.md

[synthesized answer here]
```

## Integration with Onboard-Me

This skill depends on `onboard-me` skill having run first:

- **Onboard-me** generates: `.olaf/data/product/{repo-name}/kb/*.md`
- **Tell-me** reads: artifacts to answer questions
- **Fallback**: If no artifacts, prompt user to run onboard-me

## Example Interactions

### Example 1: Direct Question Match
```
User: olaf tell me how to build this project
System: [Executes chain]
  ✓ Task 1: Parsed question
  ✓ Task 2: Direct question detected
  ✓ Task 3: Matched FAQ "How do I build this project locally?"
  ✓ Task 6: Generated answer from build-and-run.md

Answer:
# Building This Project

Prerequisites:
- Node.js 18+
- npm 9+

Build steps:
1. Install dependencies: `npm install`
2. Build: `npm run build`
3. Run tests: `npm test`

Source: build-and-run.md (generated 2025-11-20)
```

### Example 2: No Direct Question
```
User: olaf tell me
System: [Executes chain]
  ✓ Task 1: Parsed (empty question)
  ✓ Task 2: No direct question
  ✓ Task 4: Presenting options

I can answer questions about this project:

📚 For Developers:
• How do I build this project locally?
• How do I run the application?
• What programming languages are used?

🏗️ For Architects:
• What architectural pattern is used?
• How is this system designed?

Just ask me any question!
```

### Example 3: KB Fallback
```
User: olaf tell me about database migrations
System: [Executes chain]
  ✓ Task 1: Parsed question
  ✓ Task 2: Direct question detected
  ✓ Task 3: No FAQ match (confidence: 0.45)
  ✓ Task 5: Searched KB, found relevant content
  ✓ Task 6: Generated answer from KB search

Answer:
# Database Migrations

I found information about database migrations in:
- database-design.md
- deployment-guide.md

[synthesized answer from those artifacts]

Source: database-design.md, deployment-guide.md
```

## Notes

- **Chain-based execution**: Sequential task flow with conditional routing
- **FAQ-first approach**: Try to match known questions before KB search
- **Fallback mechanism**: KB search if no FAQ match
- **Interactive mode**: Can present options if no specific question
- **Depends on onboard-me**: Requires artifacts to exist
- **No file creation**: Read-only skill, returns answers only
