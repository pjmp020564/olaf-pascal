# OLAF CLI Tool

**Version:** 0.0.2

`olaf` is a command-line tool for managing OLAF (Orchestrated Language-Aware Framework) installations across Git repositories. It enables discovery, installation, bundling, and distribution of OLAF competencies and skills.

## Features

- **Install OLAF framework** in single or multiple repositories
- **List available skills** in the current repository
- **Bundle OLAF content** for distribution
- **Seed registry configuration** for local or global use
- **Distribute OLAF** across multiple repositories automatically

---

## Commands

### `olaf install`

Installs OLAF competencies and skills into the current repository.

**Usage:**
```bash
olaf install [flags]
```

**Flags:**
- `--config <path>` - Path to olaf-config.json
- `--registry-repo <url>` - Primary registry repository URL
- `--oss-url <url>` - OSS GitHub repository URL to use as fallback
- `--branch <name>` - Git branch to use for the primary registry repo (requires --registry-repo)
- `--select <ids>` - Comma-separated collection IDs to select (non-interactive)
- `--non-interactive` - Non-interactive mode (requires --select)
- `--dry-run` - Do not modify local files; just print the plan
- `--verbose` - Verbose logging
- `--token <token>` - GitHub token (overrides GITHUB_TOKEN/GH_TOKEN)
- `--remote-only` - Remote-only mode (default)
- `--allow-local` - Allow local fallbacks (overrides --remote-only)
- `--multi` - Install across multiple repos under current tree (interactive if multiple repos detected)
- `--version` - Print version and exit

**Examples:**
```bash
# Interactive installation (default)
olaf install

# Non-interactive installation with specific collections
olaf install --select core,git-workflow --non-interactive

# Install with custom registry
olaf install --registry-repo https://github.com/MyOrg/my-olaf-registry --branch main

# Dry-run to preview changes
olaf install --select core --dry-run

# Verbose mode for debugging
olaf install --verbose
```

---

### `olaf ls`

Lists all available skills in the current repository.

**Usage:**
```bash
olaf ls [flags]
```

**Flags:**
- `--verbose` - Show detailed skill information
- `--help` - Show help for ls

**Examples:**
```bash
# List all skills
olaf ls

# List with detailed information
olaf ls --verbose
```

---

### `olaf bundle`

Creates distribution bundles from the local OLAF repository content. This command generates ZIP and TAR.GZ archives containing public competencies, skills, and reference materials.

**Requirements:**
- Must be run from within a repository with OLAF installed
- Requires `bundle.manifest.json` file (located in `.olaf/core/scripts/olaf/bundle.manifest.json`)

**Usage:**
```bash
olaf bundle [flags]
```

**Flags:**
- `--out <dir>` - Output directory for bundles (defaults to `<repo-root>/.olaf/bundles`)
- `--verbose` - Verbose output for bundle process
- `--help` - Show help for bundle

**Bundle Manifest:**

The `bundle.manifest.json` file controls what gets included in the bundle:

```json
{
  "include": [
    ".github/copilot-instructions.md",
    ".github/prompts",
    ".github/instructions",
    ".windsurf/rules",
    ".windsurf/workflows",
    ".olaf/core",
    ".olaf/data",
    ".olaf/docs"
  ],
  "skeleton": [
    ".olaf/work/staging",
    ".olaf/work/carry-over",
    ".olaf/work/stash"
  ]
}
```

- **`include`**: Directories and files to copy into the bundle
- **`skeleton`**: Empty directories to create in the bundle
- **`exclude`** (optional): Patterns to exclude from bundling

**Output:**
- Creates two archives: `olaf-bundle.zip` and `olaf-bundle.tar.gz`
- Default location: `<repo-root>/.olaf/bundles/`
- Only includes competencies from **public collections**
- Only includes skills referenced by public competencies

**Examples:**
```bash
# Create bundle with default settings
olaf bundle

# Create bundle in specific directory
olaf bundle --out /path/to/output

# Verbose mode to see bundling details
olaf bundle --verbose
```

---

### `olaf seed`

Configures the registry repository and branch for OLAF installations.

**Usage:**
```bash
olaf seed [flags]
```

**Flags:**
- `--repo <url>` - Registry repository URL (https://github.com/<org>/<repo>[@branch])
- `--branch <name>` - Registry branch (defaults to repo default branch)
- `--local` - Write olaf-config.json to current repository root
- `--global` - Write olaf-config.json to ~/.olaf-global
- `--non-interactive` - Do not prompt; require --repo (and optional --branch)
- `--help` - Show help for seed

**Scope:**
- **Local**: Creates `olaf-config.json` in the current repository root
- **Global**: Creates `olaf-config.json` in `~/.olaf-global/` (applies to all repositories)

**Examples:**
```bash
# Interactive seeding (prompts for repo URL)
olaf seed --local

# Non-interactive with specific repo
olaf seed --repo https://github.com/Amadeus-xDLC/genai.olaf@main --local --non-interactive

# Set global configuration
olaf seed --repo https://github.com/MyOrg/olaf-registry --global

# Set both local and global
olaf seed --repo https://github.com/MyOrg/olaf-registry --local --global --branch production
```

---

### `olaf distribute`

Discovers Git repositories on your system and allows batch installation/updating of OLAF across multiple repositories.

**Usage:**
```bash
olaf distribute [flags]
```

**Flags:**
- `--path <dir>` - Root path to search for repositories (defaults to user's home directory)
- `--select <ids>` - Comma-separated collection IDs to install (default: core)
- `--verbose` - Verbose output
- `--help` - Show help for distribute

**Examples:**
```bash
# Discover and install in all repos (interactive)
olaf distribute

# Search in specific directory
olaf distribute --path /path/to/projects

# Non-interactive with specific collections
olaf distribute --select core,git-workflow

# Verbose mode
olaf distribute --verbose
```

---

## Global Flags

- `-h`, `--help` - Show help
- `--version` - Print version information
- `-v` - Short alias for `--version`

---

## Environment Variables

- `GITHUB_TOKEN` - GitHub personal access token (used for API requests)
- `GH_TOKEN` - Alternative to GITHUB_TOKEN

---

## Configuration

### olaf-config.json

OLAF uses configuration files to determine the registry repository and branch:

```json
{
  "registry-repo": "https://github.com/Amadeus-xDLC/genai.olaf",
  "branch": "main"
}
```

**Configuration Priority:**
1. `--config` flag (if specified)
2. Local repository root (`./olaf-config.json`)
3. Global user config (`~/.olaf-global/olaf-config.json`)
4. Defaults

---

## Installation Modes

### Remote-Only Mode (Default)
- Fetches content directly from GitHub repositories
- Does not use local filesystem fallbacks
- Recommended for production use

### Allow-Local Mode
- Enables local fallback if remote fetch fails
- Use `--allow-local` flag
- Useful for development and offline scenarios

---

## Examples

### Basic Workflow

1. **Initialize repository with OLAF:**
   ```bash
   cd /path/to/your/repo
   olaf install --select core
   ```

2. **List installed skills:**
   ```bash
   olaf ls
   ```

3. **Update OLAF installation:**
   ```bash
   olaf install --select core,advanced
   ```

### Advanced Workflows

1. **Set up custom registry:**
   ```bash
   olaf seed --repo https://github.com/MyOrg/custom-olaf --branch production --local
   ```

2. **Create distribution bundle:**
   ```bash
   olaf bundle --out ./releases
   ```

3. **Distribute OLAF to multiple projects:**
   ```bash
   olaf distribute --path ~/projects --select core
   ```

---

## Exit Codes

- `0` - Success
- `1` - Error (with message to stderr)

---

## Troubleshooting

### "No OLAF installation found"
Run `olaf install` first to initialize OLAF in your repository.

### "invalid --repo URL"
Ensure the repository URL follows the format: `https://github.com/<owner>/<repo>` (optionally with `@branch`).

### GitHub API rate limiting
Set the `GITHUB_TOKEN` environment variable with a valid personal access token:
```bash
export GITHUB_TOKEN=ghp_your_token_here
```

### Bundle command fails
Ensure you have a valid `bundle.manifest.json` file in `.olaf/core/scripts/olaf/`. See the Bundle section for the required format.

---

## Version Information

Build version, commit hash, and build date can be retrieved with:
```bash
olaf --version
# or
olaf -v
```

---

## See Also

- [CONTRIBUTING.md](./CONTRIBUTING.md) - How to build and contribute to olaf
- [Repository root README](../../../README.md) - Main OLAF documentation

---

## License

See [LICENSE](../../../LICENSE) in the repository root.
