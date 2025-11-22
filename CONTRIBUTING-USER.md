# OLAF User Contribution Guide

Welcome! This guide is for **OLAF users** who want to create and share prompts, skills, and competencies with the community.

> **Note:** This is the user-focused contribution guide. For other contribution types, see:
> - **Overview of all contributions**: [CONTRIBUTING.md](CONTRIBUTING.md)
> - **CLI tool development**: [.olaf/core/scripts/olaf/CONTRIBUTING.md](.olaf/core/scripts/olaf/CONTRIBUTING.md)

---

## Table of Contents

- [Creating Your Own Prompts](#creating-your-own-prompts)
- [Sharing Your Prompts](#sharing-your-prompts)
- [From Prompt to Skill](#from-prompt-to-skill)
- [Review Process](#review-process)
- [Best Practices](#best-practices)
- [Benefits of Contributing](#benefits-of-contributing)

---

## What You'll Learn

In this guide, you'll discover how to:

- ✨ **Create prompts** using OLAF's meta-prompting features
- 📤 **Share your prompts** with the community
- 🎯 **Get your prompts reviewed** by experts
- 🚀 **See your prompts become official skills** used by other teams

---

## Creating Your Own Prompts

OLAF provides a meta-prompting feature that helps you create well-structured, reusable prompts.

### Step 1: Use the Create-Prompt Skill

In your AI agent (GitHub Copilot, Windsurf, etc.), simply say:

```
create prompt
```

The AI will guide you through the prompt creation process using OLAF's standard workflow.

### Step 2: Provide Prompt Details

The AI will ask you questions to understand your prompt:

1. **What is the purpose of your prompt?**
2. **What inputs does it need?**
3. **What outputs should it produce?**
4. **Does it need a template for consistent output?**

### Example: Creating a "Generate Pseudo-Code" Prompt

Let's create a prompt that generates pseudo-code from existing code files.

**Your conversation with the AI:**

```
You: create prompt

AI: I'll help you create a new prompt following OLAF standards. 
    What would you like your prompt to do?

You: I want to create a prompt that reads code files and generates 
     pseudo-code documentation. This will help newcomers understand 
     the logic without getting lost in implementation details.

AI: Great! Let me gather more details:
    1. What inputs will users provide?
    2. What should the output look like?
    3. Should it follow a specific template?

You: 
    1. Users will provide one or more code files or a directory path
    2. Output should be structured pseudo-code with clear steps, 
       conditions, and logic flow
    3. Yes, use a template with sections: Purpose, Input Analysis, 
       Logic Flow, Key Decisions, and Edge Cases

AI: Perfect! I'll create:
    - Prompt file: .olaf/core/skills/generate-pseudocode/prompts/generate-pseudocode.md
    - Template file: .olaf/data/templates/pseudocode-output-template.md
    - Skill manifest: .olaf/core/skills/generate-pseudocode/skill-manifest.json
```

### What Gets Created

After the creation process, you'll have:

```
.olaf/
├── core/
│   └── skills/
│       └── generate-pseudocode/
│           ├── skill-manifest.json
│           └── prompts/
│               └── generate-pseudocode.md
└── data/
    └── templates/
        └── pseudocode-output-template.md
```

### Step 3: Test Your Prompt

Try your new prompt:

```
You: generate pseudocode from src/authentication/login.js

AI: [Uses your new prompt to analyze the code and produce 
     structured pseudo-code following your template]
```

### Step 4: Refine as Needed

- Test with different types of code
- Adjust the prompt for better results
- Update the template if the output needs changes
- Add examples to the prompt file

---

## Sharing Your Prompts

Once you've created and tested a prompt that works well, you can share it with the OLAF community!

### Why Share?

- **Help others** solve similar problems
- **Get feedback** from experienced users
- **Contribute to the ecosystem**
- **Have your prompt reviewed** by experts who can turn it into an official skill

### Step 1: Prepare Your Prompt for Sharing

Ensure your prompt includes:

1. **Clear description** of what it does
2. **Usage examples** showing how to invoke it
3. **Input requirements** (what users need to provide)
4. **Expected outputs** (what users will get)
5. **Any limitations** or known issues
6. **Test results** from your usage

**Example for our pseudo-code prompt:**

```markdown
# Generate Pseudo-Code

## Description
Analyzes code files and generates clear, structured pseudo-code 
documentation to help developers understand logic flow without 
implementation details.

## Usage
```
generate pseudocode from [file-path]
generate pseudocode from [directory-path]
```

## Inputs
- Single code file path
- Directory containing code files
- Supported languages: JavaScript, Python, Java, C#, Go

## Outputs
Structured pseudo-code document with:
- Purpose and overview
- Input/output analysis
- Step-by-step logic flow
- Key decision points
- Edge case handling

## Limitations
- Works best with well-structured code
- May struggle with highly complex nested logic
- Requires clear variable/function names

## Testing
✅ Tested with: JavaScript REST API, Python data processor, 
   Java authentication module
✅ Works well with functions under 200 lines
⚠️ Consider breaking down larger files before processing
```

### Step 2: Use the Share-Prompt Workflow

In your AI agent, use the share prompt workflow:

```
You: share my prompt generate-pseudocode
```

The AI will:

1. **Validate** your prompt has all required components
2. **Package** your prompt with metadata
3. **Identify the source repository** you installed OLAF from
4. **Create a contribution branch** for review
5. **Prepare the submission** with your prompt files

### Step 3: Submission Details

The share process will:

**Location**: Submit to the repository you installed OLAF from
- If you installed from `https://github.com/Amadeus-xDLC/genai.olaf`, your contribution goes there
- If you installed from a custom organization registry, it goes there

**Branch**: Creates a dedicated review branch
- Branch name format: `user-contributions/prompt-[your-prompt-name]-[timestamp]`
- Example: `user-contributions/prompt-generate-pseudocode-20251118`

**Contents**:
```
Your submission includes:
├── .olaf/core/skills/generate-pseudocode/
│   ├── skill-manifest.json
│   └── prompts/
│       └── generate-pseudocode.md
├── .olaf/data/templates/
│   └── pseudocode-output-template.md
└── CONTRIBUTION-INFO.md (auto-generated)
    ├── Author information
    ├── Prompt description
    ├── Test results
    └── Usage examples
```

### Step 4: Create Pull Request

After the AI prepares your submission:

```
AI: Your prompt has been prepared for submission!

    Repository: https://github.com/Amadeus-xDLC/genai.olaf
    Branch: user-contributions/prompt-generate-pseudocode-20251118
    
    Next steps:
    1. Review the changes in the branch
    2. Create a Pull Request with the title:
       "User Contribution: Generate Pseudo-Code Prompt"
    3. Our experts will review and provide feedback

    Would you like me to create the PR now? (requires GitHub authentication)
```

You can either:
- Let the AI create the PR (if you have GitHub CLI configured)
- Manually create the PR on GitHub

---

## From Prompt to Skill

### What Happens After Submission?

1. **Expert Review**: OLAF maintainers and experts review your prompt
   - Check quality and usefulness
   - Test with different scenarios
   - Evaluate adherence to OLAF standards
   - Assess potential value to the community

2. **Feedback**: You may receive:
   - Requests for improvements
   - Suggestions for enhancements
   - Questions about use cases
   - Compatibility concerns

3. **Enhancement**: If approved, experts may:
   - Refine the prompt for broader applicability
   - Add additional features or options
   - Create variations for different contexts
   - Integrate with existing competencies

4. **Promotion to Official Skill**: Exceptional prompts become:
   - **Official Skills** available in collections
   - **Part of OLAF distributions** via bundles
   - **Available to all teams** who install OLAF
   - **Maintained and updated** by the community

### Criteria for Promotion

Your prompt is more likely to become an official skill if it:

- ✅ **Solves a common problem** many users face
- ✅ **Works reliably** across different scenarios
- ✅ **Follows OLAF standards** for structure and documentation
- ✅ **Has clear use cases** with examples
- ✅ **Is well-tested** with evidence of successful usage
- ✅ **Provides unique value** not covered by existing skills

### Example Journey: From User Prompt to Team Skill

```
Week 1: User creates "generate-pseudocode" prompt
        Tests it on their projects
        
Week 2: User shares prompt via PR
        Review begins

Week 3: Experts provide feedback:
        - Suggest adding support for more languages
        - Recommend adding complexity metrics
        - Request better error handling

Week 4: User updates prompt based on feedback
        
Week 5: Prompt approved and merged!
        Added to "code-documentation" collection
        
Week 6: Other teams start using it
        Feedback drives further improvements
        
Week 8: Prompt promoted to official skill
        Available in OLAF core distribution
        Now used by 50+ teams across organization
```

---

## Review Process

### Timeline

- **Initial Review**: 3-5 business days
- **Feedback Round**: 1-2 weeks (depending on changes needed)
- **Final Approval**: 1 week after all feedback addressed
- **Total**: Typically 2-4 weeks from submission to merge

### Review Criteria

Reviewers check for:

1. **Functionality**
   - Does the prompt work as described?
   - Are there any edge cases not handled?
   - Does it produce consistent results?

2. **Quality**
   - Is the prompt clear and well-written?
   - Are instructions easy to follow?
   - Is the output useful and well-formatted?

3. **Documentation**
   - Are usage examples provided?
   - Are limitations clearly stated?
   - Is the purpose well-explained?

4. **Standards Compliance**
   - Follows OLAF prompt structure?
   - Uses appropriate templates?
   - Includes proper metadata?

5. **Value**
   - Addresses a real need?
   - Not duplicating existing functionality?
   - Applicable to multiple use cases?

### What Reviewers Look For

**Good Example** ✅:
```markdown
# Generate Pseudo-Code

## Purpose
Transform complex code into clear pseudo-code for documentation 
and understanding.

## Usage
```
generate pseudocode from src/utils/validator.js
```

## Expected Output
Structured pseudo-code with clear logic flow, decision points, 
and edge case handling.

## Tested Scenarios
- ✅ JavaScript function with nested conditions
- ✅ Python class with multiple methods
- ✅ Error handling with try-catch blocks
- ⚠️ Recursive functions (may need manual review)
```

**Needs Improvement** ⚠️:
```markdown
# Code thing

Does stuff with code.

Usage: code thing
```

### Getting Help

If you need help with:
- **Prompt structure**: Check [`.olaf/docs/core-features/prompt-engineering.md`](.olaf/docs/core-features/prompt-engineering.md)
- **Examples**: See [`.olaf/docs/getting-started/getting-started.md`](.olaf/docs/getting-started/getting-started.md)
- **Questions**: Open a [GitHub Discussion](https://github.com/Amadeus-xDLC/genai.olaf/discussions)

---

## Best Practices

### Creating Effective Prompts

1. **Start simple** - Focus on one clear task
2. **Test thoroughly** - Use in real scenarios before sharing
3. **Document well** - Future you (and others) will thank you
4. **Include examples** - Show, don't just tell
5. **State limitations** - Be honest about what it can't do

### Writing Clear Descriptions

```
❌ Bad: "This prompt helps with code"
✅ Good: "Generates structured pseudo-code from source files 
         to document logic flow for team members"

❌ Bad: "Use it on files"
✅ Good: "Usage: generate pseudocode from [file-path]
         Example: generate pseudocode from src/auth/login.js"

❌ Bad: "Makes output"
✅ Good: "Outputs a structured document with:
         - Purpose and overview
         - Step-by-step logic flow
         - Key decision points
         - Edge case handling"
```

### Testing Your Prompts

Before sharing, test with:
- ✅ Different input types (files, directories, data)
- ✅ Edge cases (empty inputs, large files, errors)
- ✅ Various AI models (if possible)
- ✅ Different complexity levels
- ✅ Real-world scenarios from your work

---

## Benefits of Contributing

### For You

- 🎯 **Improve your prompt** through expert feedback
- 📚 **Learn best practices** from experienced contributors
- 🤝 **Join the community** of OLAF contributors
- ⭐ **Get recognition** for valuable contributions

### For Your Team

- 🔧 **Standardize workflows** across your organization
- 📖 **Share knowledge** and best practices
- ⚡ **Increase productivity** with proven prompts
- 🎓 **Onboard faster** with documented patterns

### For the Community

- 🌍 **Help others** solve similar problems
- 🚀 **Advance the framework** with new capabilities
- 💡 **Inspire innovation** with creative use cases
- 🤝 **Build together** a comprehensive AI toolkit

---

## Getting Started

Ready to contribute?

1. **Create a prompt** using `create prompt` in your AI agent
2. **Test it** with real scenarios
3. **Document it** with clear examples
4. **Share it** using `share my prompt [name]`
5. **Respond to feedback** from reviewers
6. **Celebrate** when it's merged! 🎉

---

## Questions?

- **Documentation**: [`.olaf/docs/`](.olaf/docs/)
- **Examples**: [`.olaf/docs/getting-started/conversations/`](.olaf/docs/getting-started/conversations/)
- **Discussions**: [GitHub Discussions](https://github.com/Amadeus-xDLC/genai.olaf/discussions)
- **Issues**: [GitHub Issues](https://github.com/Amadeus-xDLC/genai.olaf/issues)

---

## License

By contributing, you agree that your contributions will be licensed under the same license as the project. See [LICENSE](LICENSE) for details.

---

*Thank you for helping make OLAF better for everyone!* 🙏
