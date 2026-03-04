$ErrorActionPreference = "Stop"

$checks = @(
    ".gitcore/ARCHITECTURE.md",
    ".gitcore/AGENT_INDEX.md",
    ".gitcore/features.json",
    ".gitcore/planning/PLANNING.md",
    ".gitcore/planning/TASK.md",
    "AGENTS.md",
    ".github/copilot-instructions.md"
)

$failed = $false

Write-Host "Running protocol doctor checks..."
foreach ($path in $checks) {
    if (Test-Path $path) {
        Write-Host "[OK] $path"
    } else {
        Write-Host "[MISSING] $path" -ForegroundColor Red
        $failed = $true
    }
}

if (Test-Path ".gitcore/features.json") {
    try {
        Get-Content -Raw ".gitcore/features.json" | ConvertFrom-Json | Out-Null
        Write-Host "[OK] .gitcore/features.json is valid JSON"
    } catch {
        Write-Host "[ERROR] .gitcore/features.json is invalid JSON" -ForegroundColor Red
        $failed = $true
    }
}

if ($failed) {
    Write-Host "Protocol doctor found issues." -ForegroundColor Red
    exit 1
}

Write-Host "Protocol doctor passed."

