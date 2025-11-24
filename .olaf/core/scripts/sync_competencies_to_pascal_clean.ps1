#!/usr/bin/env pwsh
# Sync competency manifest changes to pascal-clean branch

$ErrorActionPreference = "Stop"

Write-Host "`n=== Syncing Competencies to pascal-clean ===" -ForegroundColor Cyan

# Get current branch
$currentBranch = git branch --show-current
Write-Host "Current branch: $currentBranch" -ForegroundColor Yellow

# Stash any uncommitted changes
Write-Host "`nStashing current changes..." -ForegroundColor Yellow
git stash push -m "Temp stash before sync to pascal-clean"

# Switch to pascal-clean
Write-Host "`nSwitching to pascal-clean..." -ForegroundColor Yellow
git checkout pascal-clean

# Copy competency manifests from current branch
Write-Host "`nCopying competency manifests..." -ForegroundColor Yellow
git checkout $currentBranch -- .olaf/core/competencies/*/competency-manifest.json
git checkout $currentBranch -- .olaf/core/schemas/olaf-competency-manifest.schema.json
git checkout $currentBranch -- .olaf/core/scripts/validate_competencies.py

# Run validation
Write-Host "`nValidating competencies on pascal-clean..." -ForegroundColor Yellow
python .olaf/core/scripts/validate_competencies.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✓ Validation passed!" -ForegroundColor Green
    
    # Show what changed
    Write-Host "`nChanges to commit:" -ForegroundColor Yellow
    git status --short
    
    # Commit
    Write-Host "`nCommitting changes..." -ForegroundColor Yellow
    git add .olaf/core/competencies/*/competency-manifest.json
    git add .olaf/core/schemas/olaf-competency-manifest.schema.json
    git add .olaf/core/scripts/validate_competencies.py
    
    git commit -m "Sync competency manifests from $currentBranch

Updated all competency manifests to use bom.skills (not bom.competencies)
Updated schema to allow empty entry_points
Added validation script validate_competencies.py
All 12 competencies validated successfully"
    
    Write-Host "`n✓ Changes committed to pascal-clean!" -ForegroundColor Green
    
    # Switch back to original branch
    Write-Host "`nSwitching back to $currentBranch..." -ForegroundColor Yellow
    git checkout $currentBranch
    
    # Pop stash if any
    $stashList = git stash list
    if ($stashList -match "Temp stash before sync to pascal-clean") {
        Write-Host "Restoring stashed changes..." -ForegroundColor Yellow
        git stash pop
    }
    
    Write-Host "`n✓ Sync complete!" -ForegroundColor Green
    Write-Host "Competencies updated on pascal-clean branch" -ForegroundColor Green
    
} else {
    Write-Host "`n✗ Validation failed on pascal-clean!" -ForegroundColor Red
    Write-Host "Rolling back..." -ForegroundColor Yellow
    git reset --hard HEAD
    git checkout $currentBranch
    
    # Pop stash if any
    $stashList = git stash list
    if ($stashList -match "Temp stash before sync to pascal-clean") {
        git stash pop
    }
    
    Write-Host "`nChanges NOT synced to pascal-clean" -ForegroundColor Red
    exit 1
}
