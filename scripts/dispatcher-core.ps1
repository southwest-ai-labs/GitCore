#!/usr/bin/env pwsh

<#
.SYNOPSIS
    Dispatcher Core Logic - SWAL Agent Assignment Engine

.DESCRIPTION
    Analyzes unassigned issues and dispatches them to SWAL AI agents or Humans based on Semantic Risk.

    SWAL Agent Stack:
    - jules: Autonomous coding (GitHub Issues + @jules-ai label)
    - opencode: Heavy coding (OpenCode / MiniMax-M2.7)
    - gemini: Deep analysis (Gemini CLI)
    - claude: Engineering reviews (Claude Code)
    - human: High-risk issues requiring human review

    Logic:
    1. Filter issues by Label (default: 'ai-agent').
    2. Check Semantic Risk (Risk Map vs Issue Context).
    3. If High Risk (>80): Escalate to Human.
    4. If Low Risk: Dispatch to SWAL agents (Round Robin).

.PARAMETER Strategy
    Distribution strategy: 'round-robin', 'jules-only', 'opencode-only', 'gemini-only', 'claude-only', 'random'.

.PARAMETER MaxIssues
    Max number of issues to process.

.PARAMETER LabelFilter
    Label to search for (default: 'ai-agent').

.PARAMETER DryRun
    If set, only outputs the decision.
#>

param (
    [ValidateSet("round-robin", "jules-only", "opencode-only", "gemini-only", "claude-only", "human-only", "random")]
    [string]$Strategy = "round-robin",
    [int]$MaxIssues = 5,
    [string]$LabelFilter = "ai-agent",
    [switch]$DryRun = $false
)

# --- Configuration ---
$RISK_MAP_FILE = ".gitcore/risk-map.json"
$HIGH_RISK_THRESHOLD = 80

# --- SWAL Agent Registry ---
$SWAL_AGENTS = @{
    "jules"    = @{color = "EA4335"; desc = "Google Jules (autonomous coding)"}
    "opencode" = @{color = "0969DA"; desc = "OpenCode (MiniMax-M2.7)"}
    "gemini"   = @{color = "4285F4"; desc = "Gemini CLI (deep analysis)"}
    "claude"   = @{color = "9B59B6"; desc = "Claude Code (engineering)"}
}

# --- Helper Functions ---
function Log-Info { param([string]$Msg) Write-Host "ℹ️ $Msg" -ForegroundColor Cyan }
function Log-Success { param([string]$Msg) Write-Host "✅ $Msg" -ForegroundColor Green }
function Log-Warn { param([string]$Msg) Write-Host "⚠️ $Msg" -ForegroundColor Yellow }
function Log-Error { param([string]$Msg) Write-Host "❌ $Msg" -ForegroundColor Red }

if (-not (Get-Command "gh" -ErrorAction SilentlyContinue)) {
    Log-Error "GitHub CLI (gh) is required but not found."
    exit 1
}

Log-Info "🤖 SWAL Dispatcher Core (v3.6.0)"
Log-Info "Strategy: $Strategy | Max: $MaxIssues | Filter: $LabelFilter"
Log-Info "SWAL Agents: $($SWAL_AGENTS.Keys -join ', ')"

# --- 1. Load Risk Map ---
$RiskKeywords = @{}
if (Test-Path $RISK_MAP_FILE) {
    try {
        $RiskMap = Get-Content $RISK_MAP_FILE -Raw | ConvertFrom-Json
        $PathsConfig = $RiskMap.paths

        foreach ($Pattern in $PathsConfig.PSObject.Properties.Name) {
            $Entry = $PathsConfig.$Pattern
            if ($Entry.risk -ge $HIGH_RISK_THRESHOLD) {
                if ($Pattern -match "src/([^/]+)/") {
                    $Keyword = $matches[1]
                    $RiskKeywords[$Keyword] = $Entry.risk
                }
            }
        }
        if ($RiskKeywords.Count -gt 0) {
            Log-Info "🔥 High Risk Keywords: $($RiskKeywords.Keys -join ', ')"
        }
    } catch {
        Log-Warn "Failed to load Risk Map. Proceeding without risk analysis."
    }
}

# --- 2. Fetch Issues ---
try {
    $IssuesJson = gh issue list --label "$LabelFilter" --state open --json number,title,labels,body --limit 100
    if (-not $IssuesJson) {
        Log-Info "No issues found with label '$LabelFilter'."
        exit 0
    }
    $AllIssues = $IssuesJson | ConvertFrom-Json
} catch {
    Log-Error "Failed to fetch issues."
    exit 1
}

# Filter out already assigned to SWAL agents
$Candidates = @()
foreach ($Issue in $AllIssues) { $AssignedAgents = $Issue.labels.name | Where-Object {`$$_-in @("jules","opencode","gemini","claude","needs-human") }
    if (-not $AssignedAgents) {
        $Candidates += $Issue
    }
}

$Count = [Math]::Min($Candidates.Count, $MaxIssues)
if ($Count -eq 0) {
    Log-Info "No unassigned candidates found."
    exit 0
}

Log-Info "Found $Count candidates to dispatch."

# --- 3. Dispatch Loop ---
$DispatchCount = @{jules=0; opencode=0; gemini=0; claude=0; human=0}

$AgentSequence = @("jules", "opencode", "gemini", "claude")

for ($i = 0; $i -lt $Count; $i++) {
    $Issue = $Candidates[$i]
    $RiskScore = 0
    $RiskReason = "Default"

    # --- Semantic Risk Analysis ---
    foreach ($Key in $RiskKeywords.Keys) {
        if ($Issue.title -match "$Key" -or ($Issue.labels.name -contains $Key)) {
            $RiskScore = $RiskKeywords[$Key]
            $RiskReason = "High Risk: '$Key' (Score: $RiskScore)"
            break
        }
    }

    # --- Decision ---
    $AssignedAgent = ""

    if ($RiskScore -ge $HIGH_RISK_THRESHOLD) {
        $AssignedAgent = "human"
    } else {
        switch ($Strategy) {
            "jules-only"    { $AssignedAgent = "jules" }
            "opencode-only" { $AssignedAgent = "opencode" }
            "gemini-only"   { $AssignedAgent = "gemini" }
            "claude-only"   { $AssignedAgent = "claude" }
            "human-only"    { $AssignedAgent = "human" }
            "random" {
                $AssignedAgent = $AgentSequence[(Get-Random -Minimum 0 -Maximum $AgentSequence.Count)]
            }
            "round-robin" {
                $AssignedAgent = $AgentSequence[$i % $AgentSequence.Count]
            }
            Default {
                $AssignedAgent = "jules"  # Default to Jules for SWAL
            }
        }
    }

    $LabelColor = if ($SWAL_AGENTS[$AssignedAgent]) { $SWAL_AGENTS[$AssignedAgent].color } else { "FF0000" }

    Log-Info "Issue #$($Issue.number): '$($Issue.title)' → $AssignedAgent"

    if ($DryRun) {
        Log-Info "[DRY RUN] Would assign to $AssignedAgent"
        continue
    }

    # --- Execution ---
    if ($AssignedAgent -eq "human") {
        gh issue edit $Issue.number --add-label "needs-human" --remove-label $LabelFilter | Out-Null
        $Body = "⚠️ **Dispatcher**: High Risk detected ($RiskReason). Escalating to Human Review."
        gh issue comment $Issue.number --body $Body | Out-Null
        Log-Warn "Escalated #$($Issue.number) to human (high risk)"
        $DispatchCount.human++
    } else {
        gh issue edit $Issue.number --add-label $AssignedAgent --remove-label $LabelFilter | Out-Null

        $AgentDesc = $SWAL_AGENTS[$AssignedAgent].desc
        $Body = "🤖 **SWAL Agent Dispatcher**: Assigned to **$AssignedAgent** ($AgentDesc).`n`n"
        $Body += "- Strategy: $Strategy`n"
        $Body += "- Risk: Safe (Score: $RiskScore)`n"
        $Body += "- Phase: Implementación`n`n"
        $Body += "Este issue será trabajado por el agente asignado. Sigue el progreso en los commits y PRs."

        gh issue comment $Issue.number --body $Body | Out-Null
        $DispatchCount.$AssignedAgent++
    }
}

# --- Summary ---
Log-Success "Dispatch Summary:"
foreach ($agent in $DispatchCount.Keys) {
    if ($DispatchCount.$agent -gt 0) {
        Log-Success "  $agent`: $($DispatchCount.$agent)"
    }
}

