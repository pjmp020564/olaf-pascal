# Git Worktree Operations in Multi-Root and Subfolder Workspaces

## What is Git Worktree?

A **Git worktree** allows you to have multiple working directories (checkouts) linked to the same repository. Each worktree can check out a different branch simultaneously.

```
SINGLE REPO WITH MULTIPLE WORKTREES:
├── main-repo/              (main branch)
├── feature-worktree/       (feature branch)  
├── hotfix-worktree/        (hotfix branch)
└── shared .git/ directory
```

---

## 1) Basic Worktree Operations

### Create a New Worktree
```bash
# Create worktree for feature branch
git worktree add ../feature-branch feature-branch

# Create worktree with specific path
git worktree add ../my-feature my-feature-branch

# Create worktree and checkout new branch
git worktree add ../new-feature -b new-feature-branch
```

### List Worktrees
```bash
git worktree list
```

### Remove Worktree
```bash
git worktree remove ../feature-branch
```

### Prune Worktrees
```bash
# Remove worktrees whose directories no longer exist
git worktree prune
```

---

## 2) Multi-Root Workspaces

A **multi-root workspace** is when you have multiple separate Git repositories open simultaneously in your IDE.

### Example Multi-Root Setup:
```
WORKSPACE_ROOT/
├── project-a/          (Git repo A)
│   ├── .git/
│   └── source files
├── project-b/          (Git repo B)  
│   ├── .git/
│   └── source files
├── project-c/          (Git repo C)
│   ├── .git/
│   └── source files
└── workspace.settings
```

### Worktree Operations in Multi-Root:

**Each repository manages its own worktrees independently:**

```bash
# In project-a directory
cd project-a
git worktree add ../project-a-feature feature-branch

# In project-b directory  
cd project-b
git worktree add ../project-b-hotfix hotfix-branch

# Each repo has its own .git directory
project-a/.git/worktrees/
project-b/.git/worktrees/
```

**IDE Integration:**
- IDE can show multiple repositories simultaneously
- Each repository can have multiple branches checked out
- Changes tracked per repository
- Worktrees appear as separate folders in IDE

---

## 3) Subfolder Workspaces

A **subfolder workspace** is when you have a single Git repository but organize work in subfolders.

### Example Subfolder Setup:
```
SINGLE_REPO_ROOT/
├── .git/
├── frontend/
│   ├── src/
│   └── package.json
├── backend/
│   ├── src/
│   └── pom.xml
├── docs/
│   └── README.md
└── tests/
    └── unit/
```

### Worktree Operations in Subfolder:

**Worktrees can be created at any level:**

```bash
# Create worktree for entire repo
git worktree add ../repo-main main

# Create worktree and focus on specific subfolder
git worktree add ../frontend-work main
cd ../frontend-work
# Now working in frontend/ subfolder of main branch
```

**Subfolder-specific workflows:**
```bash
# Create worktree for feature that only touches backend
git worktree add ../backend-feature feature-backend-only
cd ../backend-feature
git checkout feature-backend-only
# Work primarily in backend/ subfolder
```

---

## 4) Advanced Worktree Patterns

### Pattern 1: Feature Branch Worktrees
```bash
# Main development stays in main repo
# Feature branches get their own worktrees

git worktree add ../feature-user-auth feature/user-auth
git worktree add ../feature-payment-api feature/payment-api
git worktree add ../bugfix-login-crash bugfix/login-crash
```

**Benefits:**
- Switch between features without stashing
- Each feature has isolated working directory
- Can test features simultaneously
- Easy to compare branches side-by-side

### Pattern 2: Environment-Specific Worktrees
```bash
git worktree add ../staging staging
git worktree add ../production production
git worktree add ../development development
```

**Use Cases:**
- Different config files per environment
- Environment-specific testing
- Deployments from different worktrees
- Isolated environment setups

### Pattern 3: Component-Based Worktrees
```bash
# For monorepos with multiple components
git worktree add ../frontend-work main
git worktree add ../backend-work main  
git worktree add ../docs-work main
```

**Benefits:**
- Focus on specific component
- Component-specific IDE settings
- Isolated build processes
- Easier code navigation

---

## 5) IDE Integration Benefits

### Multi-Root + Worktrees:
```
IDE VIEW:
├── project-a/ (main)
├── project-a-feature/ (feature branch)
├── project-b/ (main)
├── project-b-hotfix/ (hotfix branch)
└── project-c/ (main)
```

**Advantages:**
- Work on multiple repositories simultaneously
- Each repository can have multiple branches active
- Cross-repository operations (copy code, compare)
- Unified search across all repositories
- Consistent IDE settings across worktrees

### Subfolder + Worktrees:
```
IDE VIEW:
├── main-repo/ (main branch)
│   ├── frontend/
│   ├── backend/
│   └── docs/
├── feature-repo/ (feature branch)
│   ├── frontend/
│   ├── backend/
│   └── docs/
└── hotfix-repo/ (hotfix branch)
    ├── frontend/
    ├── backend/
    └── docs/
```

**Advantages:**
- Same codebase, different branches
- Easy comparison between branches
- Branch-specific IDE configurations
- Isolated testing environments
- Quick context switching

---

## 6) Practical Workflows

### Workflow 1: Code Review
```bash
# Create worktree for PR review
git worktree add ../pr-review-123 pr/feature-123

# Compare changes side-by-side
# Main worktree: current state
# PR worktree: proposed changes
```

### Workflow 2: Bug Investigation
```bash
# Create worktree for bug investigation
git worktree add ../bug-investigation main

# Bisect in worktree while keeping main stable
cd ../bug-investigation
git bisect start
git bisect bad HEAD
git bisect good v1.0.0
```

### Workflow 3: Parallel Development
```bash
# Work on multiple features simultaneously
git worktree add ../feature-a feature/user-profile
git worktree add ../feature-b feature/payment-system
git worktree add ../feature-c feature/notification-service

# Each worktree has its own:
# - Uncommitted changes
# - IDE settings
# - Build configuration
# - Test environment
```

---

## 7) Worktree Management Best Practices

### Organization:
```bash
# Consistent naming convention
../worktrees/feature-{name}
../worktrees/bugfix-{name}
../worktrees/hotfix-{name}

# Or by purpose
../features/{feature-name}
../bugfixes/{bug-number}
../environments/{env-name}
```

### Cleanup:
```bash
# Regular cleanup of finished worktrees
git worktree prune

# Remove specific worktree when done
git worktree remove ../feature-completed

# List all worktrees to see status
git worktree list
```

### Safety:
```bash
# Always check worktree status before removal
git worktree list

# Don't delete worktree directories manually
# Use git worktree remove instead

# Be careful with shared .git directory
# Don't modify .git/worktrees/ manually
```

---

## 8) Common Issues and Solutions

### Issue 1: Worktree in use
```bash
Error: This worktree is currently checked out
# Solution: Check out another branch first
git checkout main
git worktree remove ../problematic-worktree
```

### Issue 2: Detached HEAD in worktree
```bash
# Solution: Create proper branch
git checkout -b proper-branch-name
git worktree add ../proper-worktree proper-branch-name
```

### Issue 3: Conflicts between worktrees
```bash
# Solution: Each worktree has its own working directory
# No conflicts in uncommitted changes
# Only conflicts when trying to checkout same branch in multiple places
```

### Issue 4: IDE confusion with multiple .git
```bash
# Solution: Most modern IDEs handle worktrees well
# May need to refresh or re-open worktree
# Check IDE settings for multi-root support
```

---

## 9) Integration with Development Tools

### Build Tools:
```bash
# Each worktree can have its own build configuration
# Maven/Gradle: different profiles per worktree
# npm: different package.json versions
# Docker: different compose files
```

### Testing:
```bash
# Run tests in isolated environment
cd ../feature-worktree
npm test

# Run integration tests in different worktree
cd ../integration-worktree  
npm run test:integration
```

### Deployment:
```bash
# Deploy from specific worktree
cd ../staging-worktree
kubectl apply -f k8s/staging/

# Deploy production from dedicated worktree
cd ../production-worktree
kubectl apply -f k8s/production/
```

---

## 10) Summary: When to Use Each Approach

### Multi-Root Workspaces:
- **Use when**: Working with multiple independent repositories
- **Benefits**: Repository isolation, independent versioning
- **Worktrees**: Each repo manages its own worktrees

### Subfolder Workspaces:  
- **Use when**: Single repository with organized components
- **Benefits**: Unified versioning, easier cross-component changes
- **Worktrees**: Multiple branches of same codebase

### Combined Approach:
- **Use when**: Complex project with multiple repos and branches
- **Benefits**: Maximum flexibility, isolated development environments
- **Worktrees**: Both repo-level and branch-level isolation

The key advantage of worktrees in both scenarios is **simultaneous multi-branch development** without the overhead of multiple clones or constant context switching.
