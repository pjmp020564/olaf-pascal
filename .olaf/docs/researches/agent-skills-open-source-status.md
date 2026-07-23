# Agent Skills Open Source Status & Contribution Guide

## Open Source Status: YES

### **Specification & SDK**
- **Repository**: `github.com/agentskills/agentskills`
- **License**: Open source (Apache 2.0 implied)
- **Maintainers**: Anthropic + community contributions
- **Status**: 4.4k stars, 216 forks, 61 watchers

### **What's Open Source**
1. **Agent Skills Specification** - Format definition and standards
2. **Reference SDK** - Implementation tools and libraries
3. **Documentation** - Complete guides and tutorials
4. **Reference Implementation** - `skills-ref` validation tools

### **Contribution Process**

#### **How to Contribute**
1. **GitHub Repository**: `github.com/agentskills/agentskills`
2. **Standard GitHub Flow**: Fork → Branch → PR → Merge
3. **Community-Driven**: "Open to contributions from the broader ecosystem"

#### **Contribution Areas**
- **Specification improvements** - Format standards and protocols
- **Documentation** - Guides, tutorials, examples
- **Reference SDK** - Tools and validation libraries
- **Skills examples** - Reference implementations

#### **Skills Contributions**
- **Anthropic's Skills Repo**: `github.com/anthropics/skills`
- **Mixed Licensing**: Many skills are Apache 2.0, but some are "source-available"
- **Document Skills**: PDF, DOCX, PPTX, XLSX skills are source-available (not fully open)

## Current Limitations

### **Infrastructure Gaps (Opportunities for Contribution)**
- **No registry protocol** - Could propose network discovery standards
- **No package manager** - Could build npm-style skill management
- **No versioning system** - Could implement semantic versioning for skills
- **No dependency management** - Could create skill dependency resolution

### **Community Contributions Welcome**
The project explicitly states it's "open to contributions from the broader ecosystem" beyond just Anthropic.

## Getting Started Contributing

### **1. Clone the Repository**
```bash
git clone https://github.com/agentskills/agentskills.git
cd agentskills
```

### **2. Explore the Structure**
- `/spec` - Specification documents
- `/skills-ref` - Reference implementation
- `/docs` - Documentation source

### **3. Contribution Ideas**
- **Registry Protocol**: Design network-based skill discovery
- **Package Manager**: Build skill installation/management tools
- **Validation Tools**: Enhance skill testing and verification
- **Community Skills**: Contribute to skill libraries

## Summary

**Yes, the SDK is open source and you can contribute!** The Agent Skills standard is designed as a community-driven project with explicit contribution pathways. The biggest opportunities are in building the missing infrastructure (registry protocols, package managers, versioning) that would address the current filesystem limitations.

---
*Document created: January 5, 2026*
*Sources: agentskills.io, GitHub repositories, official documentation*
