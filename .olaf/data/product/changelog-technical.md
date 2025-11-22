# Technical Changelog

## 2025-11

### 2025-11-18
- Fix: Time retrieval improvement [Details](technical/time-retrieval-reliability-fix.md)
- Refactor: renames some folder and now everything is under .olaf [Details](technical/folder-restructure-olaf.md)
- Infrastructure: Added full OLAF CLI to install, distribute and bundle [Details](technical/olaf-cli-install-distribute-bundle.md)

### 2025-11-19
- Cleanup: Completed migration by removing duplicate use-competency skill, keeping use-skill as the single router

### 2025-11-17
- Architecture: Renamed kernel skills from competency-based to skills-based terminology (use-competency→use-skill, list-competencies→list-skills) for architectural clarity [Details](technical/structural-reorganization-kernel-skills.md)
- Breaking: Structural folder reorganization (.olaf/olaf-core/→.olaf/core/) improves directory consistency but requires installer updates for compatibility [Details](technical/structural-reorganization-kernel-skills.md)

### 2025-11-15
- Architecture: Added create-skill capability with skill manifest, templates, and automated generation framework [Details](technical/create-skill-architecture.md)
- Architecture: Enhanced intent-based context injection system with cross-platform code review guidelines [Details](technical/intent-router-code-review-integration.md)
- Architecture: Added core principle for tool selection hierarchy to optimize LLM function usage [Details](technical/tool-selection-hierarchy-principle.md)
- Architecture: Moved development root to .olaf folder for simplified installation [Details](technical/development-root-relocation.md)
- Setup: Created technical changelog structure [Details](technical/changelog-setup.md)