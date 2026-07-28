Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Install-CodexSkillsFromGitHub {
  param(
    [Parameter(Mandatory = $true)]
    [string]$Repo,
    [string]$Branch = "main",
    [string]$Destination = (Join-Path $env:USERPROFILE ".codex\skills"),
    [switch]$Force
  )

  if ([string]::IsNullOrWhiteSpace($Repo) -or $Repo -eq "__REPOSITORY_FULL_NAME__") {
    throw "Set a GitHub repository in owner/repo form, for example: Install-CodexSkillsFromGitHub -Repo yourname/codex-skills-lab -Force"
  }

  $tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("codex-skills-" + [System.Guid]::NewGuid().ToString("N"))
  $zipPath = "$tempRoot.zip"
  New-Item -ItemType Directory -Force -Path $tempRoot | Out-Null

  try {
    $url = "https://github.com/$Repo/archive/refs/heads/$Branch.zip"
    Invoke-WebRequest -Uri $url -OutFile $zipPath
    Expand-Archive -LiteralPath $zipPath -DestinationPath $tempRoot -Force
    $repoDir = Get-ChildItem -LiteralPath $tempRoot -Directory | Select-Object -First 1
    if (-not $repoDir) {
      throw "Downloaded archive did not contain a repository directory."
    }

    $installer = Join-Path $repoDir.FullName "install.ps1"
    & $installer -Destination $Destination -Force:$Force
  } finally {
    Remove-Item -LiteralPath $zipPath -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
  }
}

$DefaultRepo = "Yu952705/protein_design_skill"
if ($DefaultRepo -ne "__REPOSITORY_FULL_NAME__") {
  Install-CodexSkillsFromGitHub -Repo $DefaultRepo -Branch "main" -Force
}
