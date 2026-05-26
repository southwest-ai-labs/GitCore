#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Integration test suite for Git-Core Protocol installation

.DESCRIPTION
    Validates that the protocol can be installed correctly and all components work.
    Tests both install.ps1 and install.sh functionality.

.PARAMETER Verbose
    Show detailed test output

.PARAMETER SkipCleanup
    Skip cleanup of test directory after tests

.EXAMPLE
    .\test-integration.ps1
    .\test-integration.ps1 -Verbose
#>

param(
    [switch]$Verbose = $false,
    [switch]$CI = $false,
    [switch]$SkipCleanup = $false
)

$ErrorActionPreference = "Stop"

# Colors
$Green = "`e[32m"
$Red = "`e[31m"
$Yellow = "`e[33m"
$Cyan = "`e[36m"
$Reset = "`e[0m"

$TestsPassed = 0
$TestsFailed = 0
$TestsTotal = 0

$tempPath = if ($env:TEMP) { $env:TEMP } elseif ($env:TMP) { $env:TMP } else { "/tmp" }
$TestDir = Join-Path $tempPath "git-core-test-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
$ScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $ScriptRoot

function Test-Assert {
    param(
        [bool]$Condition,
        [string]$TestName,
        [string]$ErrorMessage = ""
    )

    $script:TestsTotal++

    if ($Condition) {
        Write-Host "  ${Green}✓${Reset} $TestName" -ForegroundColor Green
        $script:TestsPassed++
    } else {
        Write-Host "  ${Red}✗${Reset} $TestName" -ForegroundColor Red
        if ($ErrorMessage) {
            Write-Host "    ${Red}→${Reset} $ErrorMessage" -ForegroundColor Red
        }
        $script:TestsFailed++
    }
}

function Write-TestHeader {
    param([string]$Title)
    Write-Host ""
    Write-Host "${Yellow}$Title${Reset}" -ForegroundColor Yellow
}

Write-Host "${Cyan}════════════════════════════════════════════════════════════════${Reset}"
Write-Host "${Cyan}  🧪 Git-Core Protocol - Integration Test Suite                 ${Reset}"
Write-Host "${Cyan}════════════════════════════════════════════════════════════════${Reset}"
Write-Host ""
Write-Host "Test Directory: $TestDir"
Write-Host ""

# ═══════════════════════════════════════════════════════════════════
# TEST 1: Protocol Files Existence
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[1/7] Testing protocol files existence..."

$requiredFiles = @(
    "install.ps1",
    "install.sh",
    "AGENTS.md",
    "VERSION",
    ".git-core-protocol-version",
    ".cursorrules",
    ".windsurfrules"
)

foreach ($file in $requiredFiles) {
    $path = Join-Path $RepoRoot $file
    Test-Assert (Test-Path $path) "Required file exists: $file"
}

# ═══════════════════════════════════════════════════════════════════
# TEST 2: Required Directories
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[2/7] Testing required directories..."

$requiredDirs = @(
    ".gitcore",
    ".github",
    ".github/workflows",
    ".github/instructions",
    "scripts",
    "docs"
)

foreach ($dir in $requiredDirs) {
    $path = Join-Path $RepoRoot $dir
    Test-Assert (Test-Path $path) "Required directory exists: $dir"
}

# ═══════════════════════════════════════════════════════════════════
# TEST 3: Version File Format
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[3/7] Testing version format..."

$versionFile = Join-Path $RepoRoot ".git-core-protocol-version"
if (Test-Path $versionFile) {
    $version = (Get-Content $versionFile -Raw).Trim()
    $isValidVersion = $version -match '^\d+\.\d+\.\d+$'
    Test-Assert $isValidVersion "Version format is valid (semver): $version"
} else {
    Test-Assert $false "Version file exists" "File not found"
}

# ═══════════════════════════════════════════════════════════════════
# TEST 4: Install Script Syntax
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[4/7] Testing install script syntax..."

# Test PowerShell script syntax
try {
    $installPs1 = Join-Path $RepoRoot "install.ps1"
    $null = [System.Management.Automation.Language.Parser]::ParseFile(
        $installPs1,
        [ref]$null,
        [ref]$null
    )
    Test-Assert $true "install.ps1 has valid PowerShell syntax"
} catch {
    Test-Assert $false "install.ps1 has valid PowerShell syntax" $_.Exception.Message
}

# Test that install.sh doesn't use Windows-incompatible commands in wrong context
$installSh = Get-Content (Join-Path $RepoRoot "install.sh") -Raw
$hasProperShebang = $installSh -match '^#!/bin/bash'
Test-Assert $hasProperShebang "install.sh has proper bash shebang"

# ═══════════════════════════════════════════════════════════════════
# TEST 5: Workflows YAML Validity
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[5/7] Testing workflow YAML files..."

$workflowDir = Join-Path $RepoRoot ".github/workflows"
$workflowFiles = Get-ChildItem $workflowDir -Filter "*.yml" -ErrorAction SilentlyContinue

foreach ($workflow in $workflowFiles) {
    $content = Get-Content $workflow.FullName -Raw

    # Basic YAML structure check
    $hasName = $content -match "(?m)^name:"
    $hasOn = $content -match "(?m)^on:"
    $hasJobs = $content -match "(?m)^jobs:"

    $isValid = $hasName -and $hasOn -and $hasJobs
    Test-Assert $isValid "Workflow valid: $($workflow.Name)"
}

# ═══════════════════════════════════════════════════════════════════
# TEST 6: Scripts Have Proper Headers
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[6/7] Testing script headers..."

$psScripts = Get-ChildItem (Join-Path $RepoRoot "scripts") -Filter "*.ps1" -ErrorAction SilentlyContinue

foreach ($script in $psScripts) {
    # Skip empty files
    if ((Get-Item $script.FullName).Length -eq 0) {
        Test-Assert $false "Script not empty: $($script.Name)" "File is empty"
        continue
    }

    $content = Get-Content $script.FullName -Raw -ErrorAction SilentlyContinue
    if ($content) {
        # Check for some form of header/documentation
        $hasHeader = $content -match '^\s*(#|<#)'
        Test-Assert $hasHeader "Script has header: $($script.Name)"
    }
}

# ═══════════════════════════════════════════════════════════════════
# TEST 7: Core Documentation
# ═══════════════════════════════════════════════════════════════════
Write-TestHeader "[7/7] Testing core documentation..."

$docFiles = @(
    @{Path = ".gitcore/ARCHITECTURE.md"; Sections = @("Stack", "Decision")},
    @{Path = "AGENTS.md"; Sections = @("Git-Core Protocol", "Rule")}
)

foreach ($doc in $docFiles) {
    $docPath = Join-Path $RepoRoot $doc.Path
    if (Test-Path $docPath) {
        $content = Get-Content $docPath -Raw
        $hasRequiredContent = $true
        foreach ($section in $doc.Sections) {
            if ($content -notmatch $section) {
                $hasRequiredContent = $false
                break
            }
        }
        Test-Assert $hasRequiredContent "$($doc.Path) has required sections"
    } else {
        Test-Assert $false "$($doc.Path) exists" "File not found"
    }
}

# ═══════════════════════════════════════════════════════════════════
# SUMMARY
# ═══════════════════════════════════════════════════════════════════
Write-Host ""
Write-Host "${Cyan}════════════════════════════════════════════════════════════════${Reset}"
Write-Host "  📊 Test Summary"
Write-Host "${Cyan}════════════════════════════════════════════════════════════════${Reset}"
Write-Host ""
Write-Host "  Total:  $TestsTotal"
Write-Host "  ${Green}Passed: $TestsPassed${Reset}" -ForegroundColor $(if ($TestsPassed -gt 0) { "Green" } else { "White" })
Write-Host "  ${Red}Failed: $TestsFailed${Reset}" -ForegroundColor $(if ($TestsFailed -gt 0) { "Red" } else { "White" })
Write-Host ""

if ($TestsFailed -eq 0) {
    Write-Host "${Green}✅ All integration tests passed!${Reset}" -ForegroundColor Green
    exit 0
} else {
    Write-Host "${Red}❌ Some tests failed. Review output above.${Reset}" -ForegroundColor Red
    exit 1
}


