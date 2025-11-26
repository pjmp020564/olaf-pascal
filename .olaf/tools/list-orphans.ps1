$ErrorActionPreference = 'Stop'
# Collect all skills under .olaf/core/skills
$skillFiles = Get-ChildItem -Path "$PSScriptRoot\..\core\skills" -Recurse -File -Filter 'skill-manifest.json'
$skills = @()
foreach ($f in $skillFiles) {
  $json = Get-Content $f.FullName -Raw | ConvertFrom-Json
  $id = $null
  if ($json.metadata -and $json.metadata.id) { $id = $json.metadata.id }
  elseif ($json.name) { $id = $json.name }
  if ($id) { $skills += $id }
}
$skills = $skills | Sort-Object -Unique

# Collect all referenced skills from competencies
$compFiles = Get-ChildItem -Path "$PSScriptRoot\..\core\competencies" -Recurse -File -Filter 'competency-manifest.json'
$refs = @()
$comps = @()
foreach ($cf in $compFiles) {
  $c = Get-Content $cf.FullName -Raw | ConvertFrom-Json
  if ($c.metadata.id) { $comps += $c.metadata.id }
  if ($c.skills) { $refs += $c.skills }
  if ($c.bom -and $c.bom.skills) { $refs += $c.bom.skills }
  if ($c.bom -and $c.bom.entry_points) { $refs += ($c.bom.entry_points | ForEach-Object { $_.id }) }
}
$comps = $comps | Sort-Object -Unique
$refs = $refs | Sort-Object -Unique

$orphans = Compare-Object -ReferenceObject $skills -DifferenceObject $refs |
  Where-Object { $_.SideIndicator -eq '<=' } |
  ForEach-Object { $_.InputObject }

Write-Output '=== Remaining competencies ==='
$comps
Write-Output ''
Write-Output '=== Orphan skills (not referenced by any competency) ==='
$orphans
