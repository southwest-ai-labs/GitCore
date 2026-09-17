#Requires -Version 5.1
<#
.SYNOPSIS
  Ensure every project has complete SRS + SRC structure (GitCore 3.8).
  Does not overwrite existing REQUIREMENTS content unless -ForceTemplates.
#>
param(
  [string]$Root = "",
  [switch]$PriorityOnly,
  [switch]$ForceTemplates,
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
if (-not $Root) {
  $Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
}

$ProtocolVersion = "3.8.0"
$Date = Get-Date -Format "yyyy-MM-dd"
$GitCore = Join-Path $Root "GitCore"
$TplRoot = Join-Path $GitCore "templates"

$Priority = @(
  "xavier", "edge-mesh", "gara-g", "shelf", "hosteler-ia", "worldexams",
  "maloca", "veedur-IA.co", "manteniapp", "tiktboost", "GitCore",
  "family-shopping", "gos-pwa", "OrionHealth", "software-factory"
)

function Get-ProjectBlurb([string]$path, [string]$name) {
  foreach ($f in @("README.md", "PROJECT_README.md")) {
    $p = Join-Path $path $f
    if (Test-Path $p) {
      $line = Get-Content $p -TotalCount 15 | Where-Object { $_ -match '\w' -and $_ -notmatch '^#' -and $_ -notmatch '^\s*$' } | Select-Object -First 1
      if ($line) { return $line.Trim().Substring(0, [Math]::Min(160, $line.Trim().Length)) }
    }
  }
  return "SWAL project: $name"
}

function Expand-Template([string]$text, [hashtable]$map) {
  foreach ($k in $map.Keys) {
    $text = $text -replace [regex]::Escape("{{$k}}"), [string]$map[$k]
  }
  return $text
}

function Ensure-File([string]$path, [string]$content, [switch]$force) {
  if ((Test-Path $path) -and -not $force) { return $false }
  if ($DryRun) {
    Write-Host "  WRITE $path" -ForegroundColor Yellow
    return $true
  }
  $dir = Split-Path $path -Parent
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
  Set-Content -Path $path -Value $content -Encoding UTF8
  return $true
}

Write-Host "SWAL ensure SRS/SRC | Root=$Root | PriorityOnly=$PriorityOnly" -ForegroundColor Cyan

$dirs = Get-ChildItem -Path $Root -Directory -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -notin @('node_modules', '.git', 'temp', 'agent-work', 'logs') -and $_.Name -notlike '.*' }

if ($PriorityOnly) {
  $dirs = $dirs | Where-Object { $Priority -contains $_.Name }
}

$created = 0
foreach ($d in $dirs) {
  # Skip pure noise dirs without code markers
  $markers = @("package.json", "Cargo.toml", "pubspec.yaml", "pyproject.toml", "README.md", "AGENTS.md", ".git")
  $has = $false
  foreach ($m in $markers) { if (Test-Path (Join-Path $d.FullName $m)) { $has = $true; break } }
  if (-not $has) { continue }

  $name = $d.Name
  $map = @{
    PROJECT_NAME      = $name
    PROTOCOL_VERSION  = $ProtocolVersion
    DATE              = $Date
    PROJECT_PATH      = $d.FullName
    PROJECT_BLURB     = (Get-ProjectBlurb $d.FullName $name)
    STACK             = "see package manifests"
    REQ_COUNT         = "7+"
    CONTENT_STATUS    = "draft (structure complete)"
    SYNCED_RATIO      = "n/a (local)"
  }

  Write-Host "Project: $name" -ForegroundColor Cyan

  # SRC.md
  $srcPath = Join-Path $d.FullName "SRC.md"
  if (-not (Test-Path $srcPath) -or $ForceTemplates) {
    $tpl = Get-Content (Join-Path $TplRoot "SRC.md.template") -Raw
    if (Ensure-File $srcPath (Expand-Template $tpl $map) -force:$ForceTemplates) { $created++ }
  }

  # SRS
  $srsDir = Join-Path $d.FullName "docs\SRS"
  foreach ($pair in @(
      @{ File = "index.md"; Tpl = "SRS\index.md.template" },
      @{ File = "REQUIREMENTS.md"; Tpl = "SRS\REQUIREMENTS.md.template" },
      @{ File = "ARCHITECTURE.md"; Tpl = "SRS\ARCHITECTURE.md.template" }
    )) {
    $out = Join-Path $srsDir $pair.File
    if (-not (Test-Path $out) -or $ForceTemplates) {
      $tpl = Get-Content (Join-Path $TplRoot $pair.Tpl) -Raw
      if (Ensure-File $out (Expand-Template $tpl $map) -force:$ForceTemplates) { $created++ }
    }
  }

  # Minimal .gitcore if missing
  $gc = Join-Path $d.FullName ".gitcore"
  if (-not (Test-Path $gc)) {
    if (-not $DryRun) {
      New-Item -ItemType Directory -Force -Path (Join-Path $gc "planning") | Out-Null
      Set-Content (Join-Path $gc "ARCHITECTURE.md") -Value @"
# $name — Architecture (GitCore $ProtocolVersion)

## Non-negotiables
1. Follow GitCore $ProtocolVersion
2. Repo private by default; GH Actions disabled by default
3. SRC.md + docs/SRS complete
4. Pro = SWAL node (not Stripe) when product app
5. Xavier for agentic memory (HTTP/MCP)

See monorepo ``docs/SWAL/README.md`` when applicable.
"@ -Encoding UTF8
      Set-Content (Join-Path $gc "AGENT_INDEX.md") -Value "# Agent index — $name`n`nDefault: follow root AGENTS.md read order.`n" -Encoding UTF8
      Set-Content (Join-Path $gc "planning\PLANNING.md") -Value "# PLANNING — $name`n`n**Protocol:** $ProtocolVersion`n**Updated:** $Date`n`n## Scope`nBootstrap GitCore + SRS/SRC. Fill domain plan.`n" -Encoding UTF8
      Set-Content (Join-Path $gc "planning\TASK.md") -Value "# TASK — $name`n`n**Date:** $Date`n`n## Active`n- [ ] Complete domain REQs in docs/SRS/REQUIREMENTS.md`n- [ ] Refresh SRC.md tree from real modules`n- [ ] Confirm workflows disabled`n" -Encoding UTF8
      Set-Content (Join-Path $gc "features.json") -Value "{`"version`":1,`"features`":[]}" -Encoding UTF8
      $created += 5
    } else {
      Write-Host "  would create .gitcore/*" -ForegroundColor Yellow
    }
  }

  $ver = Join-Path $d.FullName ".git-core-protocol-version"
  if (-not (Test-Path $ver) -or $ForceTemplates) {
    if (Ensure-File $ver $ProtocolVersion -force:$true) { $created++ }
  }
}

Write-Host "Files created/updated ops≈$created" -ForegroundColor Green
