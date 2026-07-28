param(
  [string]$Destination = (Join-Path $env:USERPROFILE ".codex\skills"),
  [string[]]$Skills = @(),
  [switch]$Force
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillsRoot = Join-Path $RepoRoot "skills"

if (-not (Test-Path -LiteralPath $SkillsRoot)) {
  throw "Cannot find skills directory: $SkillsRoot"
}

New-Item -ItemType Directory -Force -Path $Destination | Out-Null

$available = Get-ChildItem -LiteralPath $SkillsRoot -Directory | Sort-Object Name
if ($Skills.Count -gt 0) {
  $wanted = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
  foreach ($skillName in $Skills) {
    [void]$wanted.Add($skillName)
  }
  $selected = $available | Where-Object { $wanted.Contains($_.Name) }
  $missing = $Skills | Where-Object { $_ -notin $selected.Name }
  if ($missing.Count -gt 0) {
    throw "Unknown skill(s): $($missing -join ', ')"
  }
} else {
  $selected = $available
}

foreach ($skill in $selected) {
  $target = Join-Path $Destination $skill.Name
  if ((Test-Path -LiteralPath $target) -and -not $Force) {
    Write-Host "Skip existing skill: $($skill.Name). Use -Force to overwrite files."
    continue
  }

  New-Item -ItemType Directory -Force -Path $target | Out-Null
  Copy-Item -Path (Join-Path $skill.FullName "*") -Destination $target -Recurse -Force
  Write-Host "Installed: $($skill.Name)"
}

Write-Host "Done. Restart Codex to reload installed skills if it is already running."
