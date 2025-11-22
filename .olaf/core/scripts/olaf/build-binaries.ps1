[CmdletBinding()]
param()

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Push-Location -Path (Split-Path -Parent $MyInvocation.MyCommand.Path)
try {
    # Find repository root by walking up to .git
    function Find-RepoRoot {
        param([string] $Start)
        $d = Resolve-Path -LiteralPath $Start
        while ($true) {
            if (Test-Path -LiteralPath (Join-Path $d ".git")) { return $d }
            $parent = Split-Path -Path $d -Parent
            if (-not $parent -or $parent -eq $d) { break }
            $d = $parent
        }
        throw "Unable to locate repository root (no .git found starting from $Start)"
    }
    $repoRoot = Find-RepoRoot -Start (Get-Location)
    $outRoot = Join-Path -Path $repoRoot -ChildPath ".olaf/installs/olaf"
    if (-not (Test-Path -Path $outRoot)) {
        New-Item -ItemType Directory -Path $outRoot | Out-Null
    }

    $ldflags = @()
    try {
        $version = git describe --tags --dirty --always 2>$null
        if (-not [string]::IsNullOrWhiteSpace($version)) {
            $ldflags += "-X main.buildVersion=$version"
        }
    } catch {}
    try {
        $commit = git rev-parse --short HEAD 2>$null
        if (-not [string]::IsNullOrWhiteSpace($commit)) {
            $ldflags += "-X main.buildCommit=$commit"
        }
    } catch {}
    $date = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    if (-not [string]::IsNullOrWhiteSpace($date)) {
        $ldflags += "-X main.buildDate=$date"
    }
    $ldflagsArg = if ($ldflags.Count -gt 0) { $ldflags -join ' ' } else { '' }

    $targets = @(
        @{ OS = 'windows'; Arch = 'amd64'; Extension = '.exe' },
        @{ OS = 'windows'; Arch = 'arm64'; Extension = '.exe' },
        @{ OS = 'darwin';  Arch = 'amd64'; Extension = '' },
        @{ OS = 'darwin';  Arch = 'arm64'; Extension = '' },
        @{ OS = 'linux';   Arch = 'amd64'; Extension = '' },
        @{ OS = 'linux';   Arch = 'arm64'; Extension = '' }
    )

    foreach ($target in $targets) {
        $targetDir = Join-Path -Path $outRoot -ChildPath "$($target.OS)-$($target.Arch)"
        if (-not (Test-Path -Path $targetDir)) {
            New-Item -ItemType Directory -Path $targetDir | Out-Null
        }
        $outputName = "olaf$($target.Extension)"
        $outputPath = Join-Path -Path $targetDir -ChildPath $outputName
        Write-Host ("Building {0}/{1} -> {2}" -f $target.OS, $target.Arch, $outputPath)
        $env:GOOS = $target.OS
        $env:GOARCH = $target.Arch
        $env:CGO_ENABLED = '0'
        if ([string]::IsNullOrWhiteSpace($ldflagsArg)) {
            go build -trimpath -o $outputPath .
        } else {
            go build -trimpath -ldflags $ldflagsArg -o $outputPath .
        }
        if ([string]::IsNullOrWhiteSpace($target.Extension)) {
            try { & chmod +x $outputPath 2>$null } catch {}
        }
    }
}
finally {
    Remove-Item Env:GOOS -ErrorAction SilentlyContinue
    Remove-Item Env:GOARCH -ErrorAction SilentlyContinue
    Remove-Item Env:CGO_ENABLED -ErrorAction SilentlyContinue
    Pop-Location
}
Write-Host "All targets built into $outRoot/<os-arch>/olaf[.exe]"