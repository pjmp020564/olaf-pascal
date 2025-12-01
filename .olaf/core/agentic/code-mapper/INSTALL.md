# Code Mapper - Installation Guide

## The Problem

The build is failing because Python is not available in your current environment.

## Solutions

### Option 1: Run Directly with Python (Recommended)

No build needed! Just install dependencies and run:

```bash
# Install Python (if not already installed)
# On Ubuntu/Debian WSL:
sudo apt update
sudo apt install python3 python3-pip

# Install dependencies
pip3 install -r requirements.txt

# Run directly
python3 run.py --help
python3 run.py .
```

### Option 2: Use from Windows Python

If you have Python installed on Windows:

```powershell
# In PowerShell (not WSL)
cd C:\Users\ppaccaud\coderepos\plandex\code_mapper

# Install dependencies
pip install -r requirements.txt

# Run
python run.py --help
python run.py .
```

### Option 3: Install as Package

```bash
pip3 install -e .
code-mapper --help
```

### Option 4: Build Binary (requires Python first)

```bash
# First install Python (see Option 1)
pip3 install -r requirements.txt
pip3 install pyinstaller

# Then build
pyinstaller code-mapper.spec

# Use binary
./dist/code-mapper --help
```

## Quick Test

Once Python is set up, test with:

```bash
python3 run.py --version
python3 run.py . --max-depth 1
```

## Dependencies

The tool requires these Python packages:
- tree-sitter (and language bindings)
- pathspec

All are listed in `requirements.txt`
