param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("code-mapper", "git-differ")]
    [string]$Tool
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $repoRoot

Write-Host "[OLAF] Repository root: $repoRoot"
Write-Host "[OLAF] Target tool: $Tool"

# Ensure we are in an activated venv (best effort: check python path)
try {
    $pythonExe = (Get-Command python -ErrorAction Stop).Source
    Write-Host "[OLAF] Using python: $pythonExe"
} catch {
    Write-Host "[OLAF] ERROR: 'python' not found in PATH. Activate the OLAF venv first (./setup-olaf-venv.ps1)." -ForegroundColor Red
    exit 1
}

# Make sure pyinstaller is available in this environment
try {
    if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
        Write-Host "[OLAF] PyInstaller not found in current environment. Installing into active venv ..."
        pip install pyinstaller
    } else {
        Write-Host "[OLAF] PyInstaller already available."
    }
} catch {
    Write-Host "[OLAF] ERROR while ensuring PyInstaller is installed: $_" -ForegroundColor Red
    exit 1
}

# Tool configuration
$tools = @{
    "code-mapper" = @{
        Path = ".olaf/core/scripts/code-mapper"
        Spec = "code-mapper.spec"
        Entry = "run.py"
    }
    "git-differ" = @{
        Path = ".olaf/core/scripts/git-differ"
        Spec = $null
        Entry = "main.py"
    }
}

if (-not $tools.ContainsKey($Tool)) {
    Write-Host "[OLAF] ERROR: Unknown tool '$Tool'" -ForegroundColor Red
    exit 1
}

$cfg = $tools[$Tool]
$toolPath = Join-Path $repoRoot $cfg.Path

if (-not (Test-Path $toolPath)) {
    Write-Host "[OLAF] ERROR: Tool path not found: $toolPath" -ForegroundColor Red
    exit 1
}

Set-Location $toolPath
Write-Host "[OLAF] Working directory: $(Get-Location)"

# Install tool-specific requirements if present
$req = Join-Path $toolPath "requirements.txt"
if (Test-Path $req) {
    Write-Host "[OLAF] Installing requirements for $Tool from $req ..."
    pip install -r $req
} else {
    Write-Host "[OLAF] No requirements.txt found for $Tool (skipping)."
}

# Run PyInstaller
if ($cfg.Spec -and (Test-Path (Join-Path $toolPath $cfg.Spec))) {
    Write-Host "[OLAF] Building '$Tool' using spec file $($cfg.Spec) ..."
    pyinstaller $cfg.Spec
} else {
    Write-Host "[OLAF] Building '$Tool' using entry script $($cfg.Entry) ..."
    pyinstaller --name $Tool $($cfg.Entry)
}

Write-Host "[OLAF] Build completed. Check the 'dist' directory under: $toolPath" -ForegroundColor Green
