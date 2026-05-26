# scripts/bump-version.ps1
# Increment Git-Core Protocol version across all canonical files
# Usage (local): .\scripts\bump-version.ps1 -Type patch|minor|major
# Usage (CI):    .\scripts\bump-version.ps1 -Type patch -CI

param(
    [string]$Type = 'patch',
    [switch]$CI,
    [string]$Message = ''
)

$ErrorActionPreference = 'Stop'
$VersionFile = '.git-core-protocol-version'

# Get current version
if (-not (Test-Path $VersionFile)) {
    '1.0.0' | Out-File $VersionFile -NoNewline -Encoding utf8
}

$Current = (Get-Content $VersionFile -Raw).Trim()
$Parts = $Current -split '\.'
$Major = [int]$Parts[0]
$Minor = [int]$Parts[1]
$Patch = [int]$Parts[2]

if ($Type -eq 'major') {
    $Major++
    $Minor = 0
    $Patch = 0
} elseif ($Type -eq 'minor') {
    $Minor++
    $Patch = 0
} else {
    $Patch++
}

$NewVersion = "$Major.$Minor.$Patch"

# Update version files
$NewVersion | Out-File $VersionFile -NoNewline -Encoding utf8
$NewVersion | Out-File 'VERSION' -NoNewline -Encoding utf8

if (-not $CI) {
    Write-Host ('[*] Version Bumped: ' + $Current + ' -> ' + $NewVersion) -ForegroundColor Cyan
}

# Update package.json
if (Test-Path 'package.json') {
    $content = Get-Content 'package.json' -Raw
    $content = $content -replace '"version": "[^"]+"', ('"version": "' + $NewVersion + '"')
    $content | Out-File 'package.json' -NoNewline -Encoding utf8
    if (-not $CI) { Write-Host '  [+] Updated package.json' -ForegroundColor Green }
}

# Update AGENTS.md version reference
if (Test-Path 'AGENTS.md') {
    $content = Get-Content 'AGENTS.md' -Raw
    $content = $content -replace 'Protocol Version: [0-9.]+', ('Protocol Version: ' + $NewVersion)
    $content = $content -replace 'protocol_version: [0-9.]+', ('protocol_version: ' + $NewVersion)
    $content = $content -replace 'tags: \["#gitcore", "#protocol", "#v[0-9.]+", "#minimal"\]', ('tags: ["#gitcore", "#protocol", "#v' + $NewVersion + '", "#minimal"]')
    $content | Out-File 'AGENTS.md' -NoNewline -Encoding utf8
    if (-not $CI) { Write-Host '  [+] Updated AGENTS.md' -ForegroundColor Green }
}

# Update README.md version reference
if (Test-Path 'README.md') {
    $content = Get-Content 'README.md' -Raw
    $content = $content -replace 'protocol_version: [0-9.]+', ('protocol_version: ' + $NewVersion)
    $content = $content -replace 'Git-Core Protocol v[0-9.]+', ('Git-Core Protocol v' + $NewVersion)
    $content = $content -replace '\*\*Protocol Version: [0-9.]+\*\*', ('**Protocol Version: ' + $NewVersion + '**')
    $content = $content -replace '\*Git-Core Protocol -- SWAL Pipeline -- v[0-9.]+\*', ('*Git-Core Protocol -- SWAL Pipeline -- v' + $NewVersion + '*')
    $content | Out-File 'README.md' -NoNewline -Encoding utf8
    if (-not $CI) { Write-Host '  [+] Updated README.md' -ForegroundColor Green }
}

# Update features.json
$featuresFile = '.gitcore/features.json'
if (Test-Path $featuresFile) {
    $content = Get-Content $featuresFile -Raw
    $content = $content -replace '"protocol_version": "[^"]+"', ('"protocol_version": "' + $NewVersion + '"')
    $content = $content -replace 'Version [0-9.]+ enforced', ('Version ' + $NewVersion + ' enforced')
    $content | Out-File $featuresFile -NoNewline -Encoding utf8
    if (-not $CI) { Write-Host '  [+] Updated features.json' -ForegroundColor Green }
}

# Update AGENT_INDEX.md
$agentIndexFile = '.gitcore/AGENT_INDEX.md'
if (Test-Path $agentIndexFile) {
    $content = Get-Content $agentIndexFile -Raw
    $content = $content -replace 'protocol_version: [0-9.]+', ('protocol_version: ' + $NewVersion)
    $content | Out-File $agentIndexFile -NoNewline -Encoding utf8
    if (-not $CI) { Write-Host '  [+] Updated AGENT_INDEX.md' -ForegroundColor Green }
}

if (-not $CI) {
    Write-Host ' '
    Write-Host '[*] Running validation tests...' -ForegroundColor Yellow
    
    # Run integration test suite using standard Windows PowerShell
    $testResult = powershell -ExecutionPolicy Bypass -File .\scripts\test-integration.ps1
    $testAdaptiveResult = powershell -ExecutionPolicy Bypass -File .\scripts\test-adaptive-system.ps1
    
    Write-Host $testResult
    Write-Host $testAdaptiveResult

    Write-Host ' '
    Write-Host 'To commit this version bump:' -ForegroundColor Yellow
    Write-Host ('  git add VERSION ' + $VersionFile + ' package.json AGENTS.md README.md .gitcore/features.json .gitcore/AGENT_INDEX.md')
    Write-Host ('  git commit -m "chore: bump version to v' + $NewVersion + '"')
    Write-Host ('  git tag -a v' + $NewVersion + ' -m "Release v' + $NewVersion + '"')
    Write-Host '  git push origin main --tags'
} else {
    Write-Host $NewVersion
}
