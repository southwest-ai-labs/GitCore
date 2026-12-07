#Requires -Version 5.1
<#
.SYNOPSIS
  Update GitCore consumer package (.gitcore managed scripts + protocol docs)
  across all projects in the monorepo. Then optionally run scores.

.PARAMETER Root
  Monorepo root (default: parent of GitCore)

.PARAMETER Source
  GitCore path (default: this GitCore)

.PARAMETER Force
  Re-copy even if versions match

.PARAMETER PriorityOnly
  Only priority SWAL projects

.PARAMETER RunScores
  Run implementation-score.ps1 on each project and write summary CSV

.PARAMETER DryRun
  List targets only
#>
param(
    [string]$Root = "",
    [string]$Source = "",
    [switch]$Force,
    [switch]$PriorityOnly,
    [switch]$RunScores = $true,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$GitCoreHome = if ($Source) { (Resolve-Path $Source).Path } else { (Resolve-Path (Join-Path $PSScriptRoot "..")).Path }
if (-not $Root) {
    $Root = (Resolve-Path (Join-Path $GitCoreHome "..")).Path
}

$env:GITCORE_HOME = $GitCoreHome
$consumerUpdate = Join-Path $GitCoreHome "package\consumer\scripts\gitcore-update.ps1"
if (-not (Test-Path $consumerUpdate)) {
    Write-Error "Missing consumer updater: $consumerUpdate"
}

$Priority = @(
    "xavier", "edge-mesh", "gara-g", "shelf", "hosteler-ia", "worldexams",
    "maloca", "veedur-IA.co", "manteniapp", "tiktboost", "GitCore",
    "family-shopping", "gos-pwa", "OrionHealth", "software-factory", "pgheart",
    "synapse-agentic", "synapse-protocol", "edge-hive"
)

Write-Host "══════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  GitCore update-all  source=$GitCoreHome" -ForegroundColor Cyan
Write-Host "  Root=$Root  Force=$Force  PriorityOnly=$PriorityOnly" -ForegroundColor Cyan
Write-Host "══════════════════════════════════════════════════" -ForegroundColor Cyan

$dirs = Get-ChildItem $Root -Directory -ErrorAction SilentlyContinue | Where-Object {
    $_.Name -notin @('node_modules', 'temp', 'agent-work', 'logs', 'temp-orion', 'temp-orion-health') -and
    $_.Name -notlike '.*'
}
if ($PriorityOnly) {
    $dirs = $dirs | Where-Object { $Priority -contains $_.Name }
}

$targets = @()
foreach ($d in $dirs) {
    $markers = @("package.json", "Cargo.toml", "pubspec.yaml", "README.md", "AGENTS.md", ".git", ".gitcore", "pyproject.toml")
    $ok = $false
    foreach ($m in $markers) {
        if (Test-Path (Join-Path $d.FullName $m)) { $ok = $true; break }
    }
    # skip pure data dumps
    if ($d.Name -match '^(node_modules|dist|target)$') { $ok = $false }
    if ($ok) { $targets += $d }
}

Write-Host "Targets: $($targets.Count)" -ForegroundColor Yellow

$results = @()
$i = 0
foreach ($d in $targets) {
    $i++
    $name = $d.Name
    Write-Host "[$i/$($targets.Count)] $name" -ForegroundColor Cyan
    if ($DryRun) {
        $results += [pscustomobject]@{ Project = $name; Status = "dry-run"; Overall = $null }
        continue
    }
    try {
        $skipScore = -not $RunScores
        & $consumerUpdate -ProjectRoot $d.FullName -Source $GitCoreHome -Force:$Force -SkipScore:$skipScore
        $code = $LASTEXITCODE
        $scorePath = Join-Path $d.FullName ".gitcore\implementation-score.json"
        $overall = $null
        if (Test-Path $scorePath) {
            try { $overall = (Get-Content $scorePath -Raw | ConvertFrom-Json).overall_pct } catch { $overall = $null }
        }
        # Treat as ok if managed files copied (score is best-effort)
        $st = if ($code -eq 0 -or (Test-Path (Join-Path $d.FullName ".gitcore\scripts\gitcore-update.ps1"))) { "ok" } else { "error" }
        $results += [pscustomobject]@{ Project = $name; Status = $st; Overall = $overall }
    } catch {
        Write-Host "  FAIL: $_" -ForegroundColor Red
        $results += [pscustomobject]@{ Project = $name; Status = "error"; Overall = $null; Error = "$_" }
    }
}

# Summary
$summaryPath = Join-Path $Root "docs\SWAL\gitcore-update-summary.csv"
$summaryDir = Split-Path $summaryPath -Parent
if (-not (Test-Path $summaryDir)) { New-Item -ItemType Directory -Force -Path $summaryDir | Out-Null }

if (-not $DryRun) {
    $results | Export-Csv -Path $summaryPath -NoTypeInformation -Encoding UTF8
    $jsonSummary = Join-Path $Root "docs\SWAL\gitcore-update-summary.json"
    $results | ConvertTo-Json -Depth 4 | Set-Content $jsonSummary -Encoding UTF8
}

Write-Host ""
$okN = @($results | Where-Object { $_.Status -eq 'ok' }).Count
$errN = @($results | Where-Object { $_.Status -eq 'error' }).Count
Write-Host "Done. ok=$okN errors=$errN" -ForegroundColor Green
if (Test-Path $summaryPath) {
    Write-Host "Summary: $summaryPath" -ForegroundColor DarkGray
}

# Top scores
$scored = $results | Where-Object { $null -ne $_.Overall } | Sort-Object Overall -Descending
if ($scored) {
    Write-Host "`nTop implementation scores:" -ForegroundColor Cyan
    $scored | Select-Object -First 15 | ForEach-Object {
        Write-Host ("  {0,5}%  {1}" -f $_.Overall, $_.Project)
    }
    Write-Host "`nLowest:" -ForegroundColor Yellow
    $scored | Select-Object -Last 10 | ForEach-Object {
        Write-Host ("  {0,5}%  {1}" -f $_.Overall, $_.Project)
    }
}
