---
task_id: "display-summary"
task_name: "Display completion summary"
dependencies: ["guide_file", "sections_generated", "guide_size_lines", "depth_mode", "repo_name"]
---

# Task: Display Completion Summary

## Input Context
**Required Context Variables**: 
- `guide_file`: Path to generated guide
- `sections_generated`: List of sections
- `guide_size_lines`: Line count
- `depth_mode`: Onboarding depth
- `repo_name`: Repository name
- `estimated_time`: Time estimate (from determine-depth)

**Required Files**: None
**Required Tools**: None

## Task Instructions

### 1. Display Success Banner

Show completion message:
```
✅ Repository Onboarding Complete
==================================
Repository: {repo_name}
Mode: {depth_mode.upper()}
Duration: [actual time if trackable]
Output: {guide_file}

📄 Guide Statistics
   Lines: {guide_size_lines}
   Sections: {len(sections_generated)}
   
📋 Sections Generated:
{foreach section in sections_generated}
   ✓ {section}
{end}

💡 Next Steps:
   • Review the generated guide: {guide_file}
   • Run setup commands to verify
   • Use "olaf tell me <question>" for specific queries
   • Run "olaf onboard me" again and select Enrich for deeper analysis
```

### 2. Suggest Next Actions

Based on `depth_mode`:

**If quick mode**:
```
🚀 Want more detail?
   Run: olaf onboard me
   Then select option 2 (Enrich) to upgrade to Standard mode
```

**If standard mode**:
```
🔍 Want comprehensive analysis?
   Run: olaf onboard me
   Then select option 2 (Enrich) to upgrade to Deep mode
```

**If deep mode**:
```
✨ You have the most comprehensive analysis available
```

### 3. Display Example Questions

Show helpful query examples:
```
📖 Example Questions:
   olaf tell me how to run tests
   olaf tell me about the architecture
   olaf tell me what dependencies are used
   olaf tell me how to deploy this
```

## Output Requirements

**Context Variables Created**: None (final task)

**Files Created**: None

**Display Output**: Completion summary to user
