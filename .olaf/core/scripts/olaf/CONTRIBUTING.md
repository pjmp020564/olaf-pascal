# Contributing to OLAF CLI

Thank you for your interest in contributing to the OLAF CLI tool! This document explains how to build, test, and contribute to the project.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Building from Source](#building-from-source)
- [Project Structure](#project-structure)
- [Development Workflow](#development-workflow)
- [Testing](#testing)
- [Creating Bundles](#creating-bundles)
- [Submitting Changes](#submitting-changes)

---

## Prerequisites

### Required Tools

- **Go 1.21+** - [Download Go](https://golang.org/dl/)
- **Git** - For version control
- **PowerShell** (Windows) or **Bash** (Linux/macOS) - For build scripts

### Optional Tools

- **GitHub CLI** (`gh`) - For authentication and releases
- **Make** - For simplified build commands (Linux/macOS)

---

## Building from Source

### Quick Build

The project includes build scripts for all platforms:

**Windows (PowerShell):**
```powershell
cd .olaf/core/scripts/olaf
.\build-binaries.ps1
```

**Linux/macOS (Bash):**
```bash
cd .olaf/core/scripts/olaf
./build-binaries.sh
```

### Build Output

Binaries are placed in `.olaf/installs/olaf/` at the repository root:

```
.olaf/installs/olaf/
├── olaf-windows-amd64.exe
├── olaf-windows-arm64.exe
├── olaf-darwin-amd64
├── olaf-darwin-arm64
├── olaf-linux-amd64
└── olaf-linux-arm64
```

### Build Script Features

The build scripts automatically:
- Detect the repository root (by finding `.git`)
- Extract version from git tags (`git describe --tags`)
- Inject build metadata (version, commit hash, build date)
- Build for multiple platforms and architectures
- Place binaries in the correct output directory

### Version Information

Build metadata is injected using Go's `-ldflags`:

```go
var (
    buildVersion = "0.0.2"  // Overridden by git describe
    buildCommit  = ""       // Overridden by git rev-parse
    buildDate    = ""       // Overridden by build timestamp
)
```

You can check the version:
```bash
./olaf --version
```

---

## Project Structure

```
.olaf/core/scripts/olaf/
├── main.go                    # Main entry point, command routing
├── go.mod                     # Go module definition
├── bundle.manifest.json       # Bundle configuration for olaf bundle command
├── build-binaries.ps1        # Windows build script
├── build-binaries.sh         # Linux/macOS build script
├── olaf.exe                  # Built executable (Windows)
├── README.md                 # User documentation (this file's sibling)
├── CONTRIBUTING.md           # This file
└── internal/                 # Internal packages
    ├── collections/          # Collection management
    ├── config/               # Configuration handling
    ├── githubx/              # GitHub API integration
    ├── model/                # Data models
    ├── syncer/               # Content synchronization
    ├── ui/                   # User interface helpers
    └── util/                 # Utility functions
```

### Key Files

- **`main.go`**: Contains all command handlers (`handleInstall`, `handleBundle`, `handleLs`, `handleSeed`, `handleDistribute`)
- **`bundle.manifest.json`**: Controls what gets included in distribution bundles
- **`internal/`**: Reusable packages for the CLI tool

---

## Development Workflow

### 1. Clone the Repository

```bash
git clone https://github.com/Amadeus-xDLC/genai.olaf.git
cd genai.olaf/.olaf/core/scripts/olaf
```

### 2. Make Your Changes

Edit the relevant files:
- Command logic: `main.go`
- Internal packages: `internal/*/`
- Bundle manifest: `bundle.manifest.json`

### 3. Build and Test Locally

```bash
# Build for your platform
go build -o olaf-test .

# Test your changes
./olaf-test --help
./olaf-test ls
./olaf-test bundle --verbose
```

### 4. Build for All Platforms

Before submitting, ensure all platforms build successfully:

**Windows:**
```powershell
.\build-binaries.ps1
```

**Linux/macOS:**
```bash
./build-binaries.sh
```

### 5. Test the Bundle Command

The bundle command requires a valid `bundle.manifest.json`:

```bash
# Ensure manifest exists
cat bundle.manifest.json

# Run bundle command
./olaf bundle --verbose
```

Expected output location: `<repo-root>/.olaf/bundles/`

---

## Testing

### Manual Testing

Test each command with various flags:

```bash
# Install command
./olaf install --dry-run --select core
./olaf install --verbose --select core --non-interactive

# Ls command
./olaf ls
./olaf ls --verbose

# Bundle command
./olaf bundle --verbose
./olaf bundle --out ./test-output

# Seed command
./olaf seed --help
./olaf seed --repo https://github.com/test/test --local --non-interactive

# Distribute command
./olaf distribute --path ./test-repos --verbose
```

### Testing Bundle Creation

1. Ensure you have a valid OLAF installation:
   ```bash
   ./olaf install --select core
   ```

2. Verify the manifest exists:
   ```bash
   ls -l bundle.manifest.json
   ```

3. Create a bundle:
   ```bash
   ./olaf bundle --verbose
   ```

4. Check output:
   ```bash
   ls -lh ../../bundles/
   # Should show: olaf-bundle.zip and olaf-bundle.tar.gz
   ```

### Integration Testing

Test the full workflow:

```bash
# 1. Seed configuration
./olaf seed --repo https://github.com/Amadeus-xDLC/genai.olaf --local --non-interactive

# 2. Install OLAF
./olaf install --select core --non-interactive

# 3. List skills
./olaf ls

# 4. Create bundle
./olaf bundle

# 5. Verify bundle contents
unzip -l ../../bundles/olaf-bundle.zip
```

---

## Creating Bundles

### Bundle Manifest

The `bundle.manifest.json` file controls bundle content:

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
  ],
  "exclude": [
    "**/.git",
    "**/.DS_Store",
    "**/node_modules"
  ]
}
```

### Bundle Process

1. **Reads manifest**: Loads `bundle.manifest.json`
2. **Filters competencies**: Only includes public collections (checks `competency-collections.json`)
3. **Resolves skills**: Includes skills referenced by public competencies
4. **Copies content**: Stages files according to `include` patterns
5. **Creates skeleton**: Makes empty directories from `skeleton` list
6. **Creates archives**: Generates both `.zip` and `.tar.gz` formats

### Bundle Output Structure

```
olaf-bundle.zip
├── .olaf/
│   ├── core/
│   │   ├── competencies/
│   │   │   ├── <competency-id>/
│   │   │   └── ...
│   │   ├── skills/
│   │   │   ├── <skill-id>/
│   │   │   └── ...
│   │   └── reference/
│   ├── data/
│   └── docs/
├── .github/
│   ├── copilot-instructions.md
│   ├── prompts/
│   └── instructions/
└── .windsurf/
    ├── rules/
    └── workflows/
```

---

## Submitting Changes

### 1. Create a Branch

```bash
git checkout -b feature/my-improvement
```

### 2. Commit Your Changes

Follow conventional commit format:

```bash
git add .
git commit -m "feat(cli): add new command for xyz"
git commit -m "fix(bundle): resolve issue with manifest parsing"
git commit -m "docs(readme): update installation instructions"
```

### 3. Build and Test

```bash
# Build all platforms
./build-binaries.ps1  # or ./build-binaries.sh

# Run tests
./olaf-test ls
./olaf-test bundle --verbose
```

### 4. Push and Create PR

```bash
git push origin feature/my-improvement
```

Then create a Pull Request on GitHub.

---

## Code Style Guidelines

### Go Code

- Follow standard Go formatting: `go fmt`
- Use meaningful variable names
- Add comments for exported functions
- Handle errors explicitly
- Use `defer` for cleanup operations

### Command Handlers

Each command handler should:
1. Define a `flag.FlagSet`
2. Parse arguments
3. Validate inputs
4. Provide helpful error messages
5. Support `--help` flag
6. Exit with appropriate codes

Example:
```go
func handleMyCommand(args []string) {
    fs := flag.NewFlagSet("mycommand", flag.ExitOnError)
    verbose := fs.Bool("verbose", false, "Verbose output")
    help := fs.Bool("help", false, "Show help")
    
    fs.Usage = func() {
        fmt.Fprintf(os.Stderr, "Usage: olaf mycommand [flags]\n")
        fs.PrintDefaults()
    }
    
    _ = fs.Parse(args)
    if *help {
        fs.Usage()
        return
    }
    
    // Command logic here
}
```

---

## Where Built Binaries Go

### Development Builds

During development, binaries go to:
```
<repo-root>/.olaf/installs/olaf/
```

This is determined by the build scripts, which:
1. Find the repository root (by locating `.git`)
2. Create `.olaf/installs/olaf/` if needed
3. Place all platform binaries there

### Distribution Builds

For releases, binaries are typically:
1. Built by CI/CD (GitHub Actions)
2. Attached to GitHub releases
3. Made available for download

### Manual Installation

Users typically install by:
1. Downloading the appropriate binary for their platform
2. Placing it in a directory on their `PATH`
3. Making it executable (Linux/macOS): `chmod +x olaf`

---

## Common Development Tasks

### Adding a New Command

1. Add handler function in `main.go`:
   ```go
   func handleMyCommand(args []string) {
       // Implementation
   }
   ```

2. Add case in `main()` switch:
   ```go
   case "mycommand":
       handleMyCommand(os.Args[2:])
       return
   ```

3. Update help text in `printRootHelp()`

4. Document in `README.md`

### Modifying Bundle Behavior

1. Edit `handleBundle()` in `main.go`
2. Update `bundle.manifest.json` if needed
3. Test with `./olaf bundle --verbose`

### Adding Configuration Options

1. Add field to config struct in `internal/config/`
2. Parse in `handleSeed()` or relevant command
3. Document in `README.md`

---

## Release Process

1. **Update version**: Increment version in code or rely on git tags
2. **Tag release**: `git tag -a v0.0.3 -m "Release v0.0.3"`
3. **Push tag**: `git push origin v0.0.3`
4. **Build binaries**: Run build scripts for all platforms
5. **Create GitHub release**: Attach binaries to release
6. **Update documentation**: Update version numbers in docs

---

## Getting Help

- **Issues**: Report bugs or request features on [GitHub Issues](https://github.com/Amadeus-xDLC/genai.olaf/issues)
- **Discussions**: Ask questions in [GitHub Discussions](https://github.com/Amadeus-xDLC/genai.olaf/discussions)
- **Documentation**: Check the main [README](../../../README.md)

---

## License

By contributing, you agree that your contributions will be licensed under the same license as the project. See [LICENSE](../../../LICENSE) for details.
