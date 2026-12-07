#Requires -Version 5.1
<#
.SYNOPSIS
  GitCore root helper: check/update protocol.
  Prefer local monorepo GitCore; use package consumer scripts for projects.

.PARAMETER Update
  Run swal-gitcore-update-all.ps1 -Force

.PARAMETER AllProjects
  When updating, apply to all monorepo projects

.PARAMETER ProjectPath
  Update a single project only
#>
param(
    [switch]$Update,
    [switch]$Force,
    [switch]$AllProjects,
    [string]$ProjectPath = ""
)

$ErrorActionPreference = "Stop"
$GitCoreHome = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$env:GITCORE_HOME = $GitCoreHome
$ver = (Get-Content (Join-Path $GitCoreHome "VERSION") -Raw).Trim()

Write-Host "GitCore source: $GitCoreHome (v$ver)" -ForegroundColor Cyan

if ($ProjectPath) {
    $updater = Join-Path $GitCoreHome "package\consumer\scripts\gitcore-update.ps1"
    & $updater -ProjectRoot $ProjectPath -Source $GitCoreHome -Force:$Force
    exit $LASTEXITCODE
}

if ($Update -or $Force) {
    $all = Join-Path $PSScriptRoot "swal-gitcore-update-all.ps1"
    $priority = -not $AllProjects
    & $all -Root (Split-Path $GitCoreHome -Parent) -Source $GitCoreHome -Force:($Force -or $Update) -PriorityOnly:$priority -RunScores
    exit $LASTEXITCODE
}

Write-Host "Latest local protocol: $ver"
Write-Host ""
Write-Host "Update all priority projects:"
Write-Host "  pwsh $PSScriptRoot\swal-gitcore-update-all.ps1 -Force"
Write-Host "Update ALL monorepo projects:"
Write-Host "  pwsh $PSScriptRoot\swal-gitcore-update-all.ps1 -Force  # without -PriorityOnly by default runs all marker dirs"
Write-Host "  (script default is ALL marker projects; use -PriorityOnly to limit)"
Write-Host "Single project:"
Write-Host "  pwsh $PSScriptRoot\check-protocol-update.ps1 -Update -ProjectPath E:\proyectosSWAL\shelf"
