# OLAF Installation Guide

Simple installation guide for the OLAF framework.

## Installation Methods

Choose the method that best fits your workflow:

1. **[VSCode/Windsurf Extension](#method-1-vscodewindsurf-extension)** - Easiest, IDE-integrated (Recommended for most users)
2. **[CLI Tool (olaf.exe)](#method-2-cli-tool-olafexe)** - Command-line power users, automation, CI/CD
3. **[Manual Installation](#method-3-manual-installation)** - Full control, offline use

---

## Method 1: VSCode/Windsurf Extension

The easiest way to install OLAF is through our VSCode extension, which works with VSCode and Windsurf IDEs.

### 1. Install the Extension

#### From VSCode Marketplace
1. Open VSCode or Windsurf
2. Press `Ctrl+Shift+X` (Windows/Linux) or `Cmd+Shift+X` (macOS) to open Extensions view
3. Search for "OLAF"
4. Click "Install"

#### From VSIX Package
1. Download the latest `.vsix` file from [GitHub Releases](https://github.com/AmadeusITGroup/olaf/releases)
2. Open VSCode or Windsurf
3. Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS)
4. Type "Extensions: Install from VSIX"
5. Select the downloaded `.vsix` file

### 2. Install OLAF Components

1. Open Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`)
2. Type "OLAF: Install" and press Enter
3. Select installation scope:
   - **Project**: Install for the current project (recommended)

4. The extension will automatically download the latest release and install all components

### 3. Verify Installation

- Check the presence of `.olaf/core` and `.olaf/data` folders in your workspace

---

## Method 2: CLI Tool (olaf.exe)

The OLAF CLI tool provides command-line access for installing, managing, and distributing OLAF across repositories. Perfect for automation, CI/CD pipelines, and power users.

### Download Options

**Option A: Download Page (Recommended)**

Visit our download page with direct links for all platforms:
```
https://raw.githubusercontent.com/Amadeus-xDLC/genai.olaf/main/.olaf/installs/olaf/index.html
```

**Option B: Direct Download from Repository**

Navigate to the repository and download the binary for your platform:
```
https://github.com/Amadeus-xDLC/genai.olaf/tree/main/.olaf/installs/olaf
```

Choose your platform:
- **Windows**: `.olaf/installs/olaf/windows-amd64/olaf.exe` or `windows-arm64/olaf.exe`
- **macOS**: `.olaf/installs/olaf/darwin-amd64/olaf` or `darwin-arm64/olaf` (Apple Silicon)
- **Linux**: `.olaf/installs/olaf/linux-amd64/olaf` or `linux-arm64/olaf`

### Installation Steps

**Windows:**
```powershell
# Download olaf.exe to a directory in your PATH, e.g., C:\Program Files\olaf\
# Or add the directory containing olaf.exe to your PATH

# Verify installation
.\olaf.exe --version
```

**macOS/Linux:**
```bash
# Download the binary
curl -L -o olaf https://raw.githubusercontent.com/Amadeus-xDLC/genai.olaf/main/.olaf/installs/olaf/darwin-arm64/olaf

# Make it executable
chmod +x olaf

# Move to a directory in your PATH
sudo mv olaf /usr/local/bin/

# Verify installation
olaf --version
```

### Quick Start with CLI

```bash
# Navigate to your project directory
cd /path/to/your/project

# Install OLAF with the core collection
olaf  install (or .\olaf.exe install)

# List installed skills
olaf ls  (or .\olaf.exe ls)

# View all available commands
olaf --help (or .\olaf.exe --help) 
```

### CLI Documentation

For complete CLI documentation, see:
- **User Guide**: `.olaf/core/scripts/olaf/README.md` in the repository
- **Contributing**: `.olaf/core/scripts/olaf/CONTRIBUTING.md` for build instructions

---

## Method 3: Manual Installation

If you prefer manual installation or the extension is not available:

### 1. Download the ZIP file from Github
```
https://github.com/Amadeus-xDLC/genai.olaf/archive/refs/heads/main.zip
```

### 2. Extract the ZIP file
- Extract to any location on your computer
- This creates a folder named `genai.olaf-main`

### 3. Copy the framework folders
From the extracted `genai.olaf-main` folder, copy these folders to your project directory:
 - `.olaf/` - Complete OLAF framework (core, data, docs)
  - `.github/` - GitHub integration and workflow configurations (optional)
  - `.windsurf/` - Windsurf IDE configuration and workflows (optional)

---

## OLAF Python Tools Virtual Environment (Recommended)

Many OLAF helper tools are implemented in Python (for example, the
Tree-sitter based code-mapper, git-differ, and markdown compliance
checkers). To avoid polluting your global Python installation or
project-specific environments, we recommend using a single shared
virtual environment at the **repository root**.

From the root of this repository:

```powershell
# Create/activate the shared OLAF venv and install tool dependencies
./setup-olaf-venv.ps1

# After this, the current PowerShell session is in the venv and you can run
# OLAF Python tools, for example:
python .olaf/core/scripts/code-mapper/run.py --help
```

This script will:

- Create `.venv/` at the repository root if it does not already exist
- Activate that environment in the current PowerShell session
- Install Python requirements for code-mapper from
  `.olaf/core/scripts/code-mapper/requirements.txt`

You can safely re-run `setup-olaf-venv.ps1` at any time; it will reuse
the existing `.venv` and only reinstall/update dependencies as needed.

> Note: `.venv/` is a local, machine-specific folder and should **not** be
> committed to git. It can be recreated at any time from the
> requirements files.

---

## What You Get

After installation (any method), you will have:

- **`.olaf/core/`** - Core competencies, skills, prompts, and reference materials
- **`.olaf/data/`** - Data storage, context, and project files
- ** .olaf/work/** - Workspace for staging, carry-over, and stash
- **`.github/`** - GitHub Copilot integration and workflow configurations (optional)
- **`.windsurf/`** - Windsurf rules and workflows (optional)

---

## Updating OLAF

### With VSCode Extension
Use the extension's update command (when available)

### With CLI Tool
```bash
# Re-run install to update
olaf install --select core
```

### Manual Update
Download and extract the latest ZIP file, then copy the folders again to replace existing files.

---

## Support
This is an experimental project and is not supported by Amadeus IT Group.
We do not provide any support for this project , but you can help us by reporting issues


For issues or questions:
- **GitHub Issues**: [Report bugs or request features](https://github.com/AmadeusITGroup/olaf/issues)
- **Documentation**: [Read the full documentation](https://github.com/AmadeusITGroup/olaf/wiki)
- Contact the OLAF team or repository maintainers
