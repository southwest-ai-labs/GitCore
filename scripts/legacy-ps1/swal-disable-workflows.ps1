#Requires -Version 5.1
<#
.SYNOPSIS
  Disable GitHub Actions workflows under a monorepo root by renaming
  .github/workflows -> .github/workflows.disabled

.PARAMETER Root
  Monorepo root (default: parent of GitCore)

.PARAMETER DryRun
  Only print actions
#>
param(
  [string]$Root = "",
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
if (-not $Root) {
  $Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
}

Write-Host "SWAL disable workflows | Root=$Root | DryRun=$DryRun" -ForegroundColor Cyan

$disabled = 0
$skipped = 0
$errors = 0

$dirs = Get-ChildItem -Path $Root -Directory -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -notin @('node_modules', '.git', 'temp', 'agent-work', 'logs') -and $_.Name -notlike '.*' }

foreach ($d in $dirs) {
  $wf = Join-Path $d.FullName ".github\workflows"
  $disabledPath = Join-Path $d.FullName ".github\workflows.disabled"
  if (-not (Test-Path $wf)) {
    if (Test-Path $disabledPath) { $skipped++ }
    continue
  }
  # Skip empty
  $count = @(Get-ChildItem $wf -File -ErrorAction SilentlyContinue).Count
  if ($count -eq 0) { $skipped++; continue }

  try {
    if (Test-Path $disabledPath) {
      # Merge: move files into existing disabled folder
      Get-ChildItem $wf -File | ForEach-Object {
        $dest = Join-Path $disabledPath $_.Name
        if ($DryRun) {
          Write-Host "  MERGE $($d.Name)/$($_.Name) -> workflows.disabled" -ForegroundColor Yellow
        } else {
          if (Test-Path $dest) {
            $dest = Join-Path $disabledPath ($_.BaseName + ".disabled.yml")
          }
          Move-Item $_.FullName $dest -Force
        }
      }
      if (-not $DryRun) {
        Remove-Item $wf -Recurse -Force -ErrorAction SilentlyContinue
        # leave placeholder so agents know CI is off
        $keep = Join-Path $d.FullName ".github\workflows"
        New-Item -ItemType Directory -Force -Path $keep | Out-Null
        Set-Content -Path (Join-Path $keep "README.md") -Value @(
          "# Workflows disabled (GitCore 3.8 / SWAL private era)",
          "",
          "Active definitions live in ``../workflows.disabled/``.",
          "GitHub will not run them while they are outside ``workflows/``.",
          "Re-enable only with an exception in ``.gitcore/ARCHITECTURE.md``."
        ) -Encoding UTF8
      }
    } else {
      if ($DryRun) {
        Write-Host "  RENAME $($d.Name): workflows -> workflows.disabled ($count files)" -ForegroundColor Yellow
      } else {
        Rename-Item $wf "workflows.disabled"
        $keep = Join-Path $d.FullName ".github\workflows"
        New-Item -ItemType Directory -Force -Path $keep | Out-Null
        Set-Content -Path (Join-Path $keep "README.md") -Value @(
          "# Workflows disabled (GitCore 3.8 / SWAL private era)",
          "",
          "Active definitions live in ``../workflows.disabled/``.",
          "GitHub will not run them while they are outside ``workflows/``.",
          "Re-enable only with an exception in ``.gitcore/ARCHITECTURE.md``."
        ) -Encoding UTF8
      }
    }
    $disabled++
    Write-Host "  OK $($d.Name)" -ForegroundColor Green
  } catch {
    $errors++
    Write-Host "  ERR $($d.Name): $_" -ForegroundColor Red
  }
}

Write-Host ""
Write-Host "Done. disabled_ops=$disabled skipped=$skipped errors=$errors" -ForegroundColor Cyan
