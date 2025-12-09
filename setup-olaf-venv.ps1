param(
    [switch]$SkipInstall
)

# Simple helper to create/activate a shared OLAF Python venv and
# install per-tool requirements (starting with code-mapper).

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $repoRoot

Write-Host "[OLAF] Repository root: $repoRoot"

# 1) Create venv if it does not exist
if (-not (Test-Path ".venv")) {
    Write-Host "[OLAF] Creating Python virtual environment in .venv ..."
    python -m venv .venv
} else {
    Write-Host "[OLAF] Existing .venv detected. Skipping creation."
}

# 2) Activate venv in this PowerShell session
$activatePath = Join-Path $repoRoot ".venv\Scripts\Activate.ps1"
if (-not (Test-Path $activatePath)) {
    Write-Host "[OLAF] ERROR: Could not find venv activation script at $activatePath" -ForegroundColor Red
    exit 1
}

Write-Host "[OLAF] Activating virtual environment ..."
. $activatePath

if (-not $SkipInstall) {
    # 3) Install code-mapper requirements (Tree-sitter, etc.)
    $codeMapperReq = Join-Path $repoRoot ".olaf\core\scripts\code-mapper\requirements.txt"
    if (Test-Path $codeMapperReq) {
        Write-Host "[OLAF] Installing code-mapper requirements from $codeMapperReq ..."
        pip install -r $codeMapperReq
    } else {
        Write-Host "[OLAF] WARNING: requirements.txt for code-mapper not found at $codeMapperReq" -ForegroundColor Yellow
    }

    # TODO: add other OLAF Python tool requirements here as they get their own files
}

Write-Host "[OLAF] Virtual environment is active. You can now run OLAF Python tools, e.g.:" -ForegroundColor Green
Write-Host "       python .olaf/core/scripts/code-mapper/run.py --help"
