#Requires -Version 5.1
<#
.SYNOPSIS
  Set GitHub repositories for SWAL org/user to private via gh.
  Skips already-private. Does not delete or transfer.

.PARAMETER Owner
  GitHub owner (default iberi22)

.PARAMETER DryRun
  Print only
#>
param(
  [string]$Owner = "iberi22",
  [switch]$DryRun,
  [string[]]$Only = @()
)

$ErrorActionPreference = "Continue"

# High-value SWAL projects (extend as needed)
$DefaultList = @(
  "xavier", "edge-mesh", "gara-g", "shelf", "hosteler-ia", "worldexams",
  "VeedurIA", "veedur-IA", "manteniapp", "tiktboost", "maloca",
  "OrionHealth", "family-shopping", "gos-pwa", "gastronomic-os",
  "software-factory", "pgheart", "Git-Core-Protocol", "GitCore",
  "synapse-protocol", "synapse-agentic", "edge-hive", "cerebro-flutter",
  "vibro-monitor", "vibromonitor", "less-colegio", "CGP-Colegios"
)

$targets = if ($Only.Count -gt 0) { $Only } else { $DefaultList }

Write-Host "Setting repos private for owner=$Owner" -ForegroundColor Cyan

$changed = 0
$skipped = 0
$missing = 0

foreach ($name in $targets) {
  $full = "$Owner/$name"
  $json = gh repo view $full --json name,visibility,isPrivate 2>$null
  if (-not $json) {
    Write-Host "  MISS $full" -ForegroundColor DarkYellow
    $missing++
    continue
  }
  $obj = $json | ConvertFrom-Json
  if ($obj.isPrivate -eq $true -or $obj.visibility -eq "PRIVATE") {
    Write-Host "  already private $full" -ForegroundColor DarkGray
    $skipped++
    continue
  }
  if ($DryRun) {
    Write-Host "  WOULD private $full (now $($obj.visibility))" -ForegroundColor Yellow
    $changed++
    continue
  }
  gh repo edit $full --visibility private --accept-visibility-change-consequences 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) {
    Write-Host "  PRIVATE $full" -ForegroundColor Green
    $changed++
  } else {
    Write-Host "  FAIL $full" -ForegroundColor Red
  }
}

Write-Host "changed=$changed skipped=$skipped missing=$missing" -ForegroundColor Cyan
