# GitCore Pipeline Audit

**Date:** 2026-04-21
**Auditor:** Bel / OpenClaw
**Purpose:** Refactor GitCore as the robust orchestration layer for SWAL pipeline (OpenClaw → Jules/OpenCode/Gemini)

---

## Section 1: WORKFLOW ANALYSIS

| Workflow | Purpose | Copilot-Specific? | Essential? | Status | Notes |
|----------|---------|------------------|-----------|--------|-------|
| `guardian-agent.yml` | Auto-merge PRs based on confidence scoring | No | ✅ YES | **KEEP** | Works for any PR, not agent-specific. Best CI-gate for SWAL. |
| `src.yml` | Unified SRC generate + validate | No | ✅ YES | **KEEP** | Core SDLC documentation. Essential for SRC system. |
| `auto-release.yml` | CI-driven version bumping | No | ✅ YES | **KEEP** | Automated releases based on conventional commits. |
| `ci-health.yml` | Monitor CI failures, auto-retry transient errors | No | ✅ YES | **KEEP** | Monitors workflows. Very useful for SWAL. |
| `setup-labels.yml` | Create Git-Core protocol labels | No | ✅ YES | **KEEP** | One-time setup. Creates all SDLC labels. |
| `src-validate.yml` | Validate code vs SRC requirements | No | ✅ YES | **KEEP** | Part of src.yml but can run separately. |
| `src-generate.yml` | Auto-generate SRC docs on push | No | ✅ YES | **KEEP** | Part of src.yml but can run separately. |
| `sync-issues.yml` | Sync issues across repos | No | 🟡 MAYBE | **KEEP** | Useful for multi-repo management. |
| `build-tools.yml` | Build Rust tools in CI | No | 🟡 MAYBE | **KEEP** | Builds context-research-agent, atomicity-checker. Useful if tools are used. |
| `triage-agent.yml` | Auto-label issues on open | No | 🟡 MAYBE | **REFACTOR** | Useful but needs update for SWAL labels (jules, opencode, etc.) |
| `auto-assign.yml` | Auto-assign on comment/label | PARTIAL | 🟡 MAYBE | **REFACTOR** | `notify-copilot-label` step → DELETE. Keep auto-assign logic. |
| `protocol-propagation.yml` | Propagate protocol updates across repos | No | 🟡 MAYBE | **KEEP** | Complex but useful if managing multiple GitCore repos. |
| `e2e-testing.yml` | End-to-end testing pipeline | No | 🟡 MAYBE | **KEEP** | Depends on whether E2E tests exist. |
| `cortex-sync.yml` | Sync docs to Cortex | No | ✅ YES | **KEEP** | Critical for memory system. |
| `commit-atomicity.yml` | Check atomic commit patterns | No | 🟡 MAYBE | **KEEP** | Useful for commit quality. |
| `structure-validator.yml` | Validate repo structure | No | 🟡 MAYBE | **KEEP** | Validate .gitcore exists. |
| `update-protocol.yml` | Update protocol version across repos | No | 🟡 MAYBE | **KEEP** | Part of protocol-propagation. |
| `living-context.yml` | Maintain living context in PRs | No | 🟡 MAYBE | **KEEP** | Context tracking. |
| `guardian-core.ps1` | Guardian agent logic (PowerShell) | No | ✅ YES | **KEEP** | Used by guardian-agent.yml. |
| `auto-implementation.yml` | Auto-implement after timeout | **YES** | ❌ NO | **DELETE** | Entirely Copilot workspace-specific. |
| `copilot-auto-implementation.yml` | Copilot auto-implement | **YES** | ❌ NO | **DELETE** | Copilot-specific. |
| `copilot-meta-analysis.yml` | Meta-analysis after bot reviews | **YES** | ❌ NO | **DELETE** | References Claude Sonnet 4.5 (outdated). Copilot + old model. |
| `aggregate-telemetry.yml` | Ecosystem telemetry aggregation | No | ❌ NO | **DELETE** | Telemetry system. Not used in current SWAL pipeline. |
| `dependency-manager.yml` | Dependency quarantine lifecycle | No | ❌ NO | **DELETE** | Dependency lifecycle not used. |
| `deploy-docs.yml` | Deploy docs to GitHub Pages | No | ❌ NO | **DELETE** | No GitHub Pages deployment in current architecture. |
| `evolution-cycle.yml` | Evolution protocol cycle | No | ❌ NO | **DELETE** | Part of unused telemetry/evolution system. |
| `planner-agent.yml` | Auto-generate issues from roadmap | No | ❌ NO | **DELETE** | SWAL uses OpenClaw for planning, not this. Redundant. |
| `security.yml` | Security scanning | No | 🟡 MAYBE | **KEEP** | Depends on if security scanning is needed. |
| `release.yml` | Release build + publish | No | 🟡 MAYBE | **KEEP** | Depends on release process. |
| `user-notifications.yml` | Notify users on events | No | ❌ NO | **DELETE** | Not used. |
| `workflow-validator.yml` | Validate workflow files | No | 🟡 MAYBE | **KEEP** | Nice to have for workflow quality. |
| `copilot-instructions.md` | Copilot IDE instructions | **YES** | ❌ NO | **DELETE** | Copilot-specific, not relevant for SWAL agents. |
| `_repo-config.yml` | Repo config for triage | No | 🟡 MAYBE | **KEEP** | Used by triage-agent.yml. |

---

## Section 2: SCRIPT ANALYSIS

| Script | Purpose | Deprecated? | Used? | Status | Notes |
|--------|---------|------------|-------|--------|-------|
| `gc-cortex-sync.py` | Sync SRC docs to Cortex | No | ✅ YES | **KEEP** | Core Cortex integration. Essential. |
| `bump-version.ps1` | Increment protocol version | No | ✅ YES | **KEEP** | Used by auto-release.yml. |
| `dispatcher-core.ps1` | Dispatch issues to agents based on risk | No | ✅ YES | **KEEP** | Core routing logic. Refactor for Jules/OpenCode. |
| `guardian-core.ps1` | Guardian agent decision logic | No | ✅ YES | **KEEP** | Auto-merge scoring. Essential. |
| `check-protocol-update.ps1` | Check if protocol needs update | No | 🟡 MAYBE | **KEEP** | Protocol versioning. |
| `detect-repo-config.ps1` | Detect repo type (GitCore vs other) | No | 🟡 MAYBE | **KEEP** | Used by ci-health.yml. |
| `sync-issues.ps1` | Sync issues across repos | No | 🟡 MAYBE | **KEEP** | Multi-repo sync. |
| `git-atomize.ps1` | Atomic commit helper | No | 🟡 MAYBE | **KEEP** | Commit standardization. |
| `init_project.ps1` | Initialize new GitCore project | No | 🟡 MAYBE | **KEEP** | Project initialization. |
| `test-integration.ps1` | Run integration tests | No | 🟡 MAYBE | **KEEP** | Testing. |
| `test-adaptive-system.ps1` | Test adaptive workflows | No | 🟡 MAYBE | **KEEP** | Testing. |
| `agent-state.ps1` | Agent state management | No | 🟡 MAYBE | **KEEP** | Agent state tracking. |
| `archive-sessions.ps1` | Archive old sessions | No | ❌ NO | **DELETE** | Not used. |
| `ai-report.ps1` | AI report generation | No | ❌ NO | **DELETE** | Not used. |
| `analyze-architecture.ps1` | Architecture analysis | No | ❌ NO | **DELETE** | Not used. |
| `evolution-metrics.ps1` | Evolution metrics | No | ❌ NO | **DELETE** | Part of unused telemetry system. |
| `export-session.ps1` | Export session | No | ❌ NO | **DELETE** | Not used. |
| `generate-session-metrics.ps1` | Generate session metrics | No | ❌ NO | **DELETE** | Not used. |
| `generate-workspace-agent.ps1` | Generate workspace agent | **YES** | ❌ NO | **DELETE** | VS Code/Copilot workspace specific. |
| `deploy-self-healing.ps1` | Deploy self-healing CI | No | ❌ NO | **DELETE** | Not used (ci-health.yml handles this). |
| `migrate-docs-to-diataxis.ps1` | Migrate docs to Diátaxis | No | ❌ NO | **DELETE** | Not used. |
| `migrate-ide-rules.ps1` | Migrate IDE rules | **YES** | ❌ NO | **DELETE** | VS Code specific. |
| `merge-draft-pr.ps1` | Merge draft PRs | No | ❌ NO | **DELETE** | Not used. |
| `next-task.ps1` | Get next task | No | ❌ NO | **DELETE** | Not used. |
| `release-protocol.ps1` | Release protocol | No | ❌ NO | **DELETE** | Not used (auto-release.yml handles). |
| `send-telemetry.ps1` | Send telemetry | No | ❌ NO | **DELETE** | Not used. |
| `install-cli.ps1` | Install gc CLI | No | 🟡 MAYBE | **REFACTOR** | May be useful but needs review. |
| `equip-agent.ps1` | Equip agent with role/recipe | **YES** | ❌ NO | **DELETE** | Deprecated, says use 'gc context equip'. References Copilot. |
| `bump-version.sh` | Linux version of bump-version | No | 🟡 MAYBE | **KEEP** | Same as .ps1 but for Linux. |
| `gc-cortex-sync.py` | Python version (same as above) | No | ✅ YES | **KEEP** | The only script that matters for Cortex. |

---

## Section 3: DEPRECATED INTEGRATIONS TO REMOVE

### Files to DELETE (deprecated integrations)

| File | Reason |
|------|--------|
| `.vscode/settings.json` | Copilot welcome message only |
| `CLAUDE.md` | Empty placeholder from old Claude CLI |
| `.github/agents/protocol-grok.agent.md` | Grok not in SWAL stack |
| `.github/agents/quick.agent.md` | Haiku 4.5 outdated model reference |
| `.github/agents/workspace-hub.agent.md` | VS Code workspace-specific leak |
| `.github/instructions/grok-tools.instructions.md` | Grok companion |
| `.github/workflows/copilot-auto-implementation.yml` | Copilot workspace mode |
| `.github/workflows/copilot-meta-analysis.yml` | Copilot + Claude Sonnet 4.5 (outdated) |
| `.github/workflows/aggregate-telemetry.yml` | Unused telemetry system |
| `.github/workflows/dependency-manager.yml` | Unused dependency lifecycle |
| `.github/workflows/deploy-docs.yml` | No GitHub Pages deployment |
| `.github/workflows/evolution-cycle.yml` | Unused evolution system |
| `.github/workflows/planner-agent.yml` | Redundant with OpenClaw planning |
| `.github/workflows/user-notifications.yml` | Not used |
| `.github/agents/protocol-grok.agent.md` | Already deleted |
| `.github/agents/quick.agent.md` | Already deleted |
| `scripts/equip-agent.ps1` | Deprecated, references copilot |
| `scripts/archive-sessions.ps1` | Not used |
| `scripts/ai-report.ps1` | Not used |
| `scripts/analyze-architecture.ps1` | Not used |
| `scripts/evolution-metrics.ps1` | Not used |
| `scripts/export-session.ps1` | Not used |
| `scripts/generate-session-metrics.ps1` | Not used |
| `scripts/generate-workspace-agent.ps1` | VS Code specific |
| `scripts/deploy-self-healing.ps1` | Not used |
| `scripts/migrate-docs-to-diataxis.ps1` | Not used |
| `scripts/migrate-ide-rules.ps1` | VS Code specific |
| `scripts/merge-draft-pr.ps1` | Not used |
| `scripts/next-task.ps1` | Not used |
| `scripts/release-protocol.ps1` | Not used |
| `scripts/send-telemetry.ps1` | Not used |

### Model References to UPDATE

| File | Old Reference | Update To |
|------|--------------|-----------|
| `protocol-codex.agent.md` | GPT-5.1-Codex (doesn't exist) | `opencode run --model minimax/MiniMax-M2.7` |
| `protocol-claude.agent.md` | Claude Sonnet 4.5 | `claude -p "..." --permission-mode bypassPermissions` |
| `protocol-gemini.agent.md` | Gemini 3 Pro (Preview) | `gemini -p "..." -y` |
| `setup-labels.yml` | `copilot`, `copilot-implementing` labels | Add SWAL labels: `jules`, `opencode`, `gemini` |
| `auto-assign.yml` | `notify-copilot-label` job | DELETE job, keep auto-assign logic |
| `copilot-meta-analysis.yml` | Entire file | DELETE |

### Labels to ADD (for SWAL pipeline)

Add to `setup-labels.yml`:
```yaml
# SWAL Agent Labels
create_label "jules" "EA4335" "Assigned to Google Jules"
create_label "opencode" "0969DA" "Assigned to OpenCode (MiniMax)"
create_label "gemini" "4285F4" "Gemini deep analysis"
create_label "needs-src" "7057FF" "Requires SRC generation"
create_label "update-src" "9B59B6" "Requires SRC update"
create_label "validate-src" "FBCA04" "Requires SRC validation"
create_label "src-approved" "28A745" "SRC approved by architect"
```

### Labels to REMOVE:
- `copilot` (replaced by `opencode`)
- `copilot-implementing`
- `coderabbit` (CodeRabbit not in SWAL stack)
- `codex-review` (Codex AI not primary)

---

## Section 4: SWAL PIPELINE RECOMMENDATIONS

### Current SWAL Pipeline (OpenClaw Orchestrator)

```
BEL (Human) → OpenClaw (orchestrator) → Sub-agents → Cortex Memory
                                              ↓
                              Jules / OpenCode / Gemini / Claude Code
```

### GitCore's Role in SWAL Pipeline

GitCore should be the **project-level protocol** that:
1. Provides standard directory structure (`.gitcore/`)
2. Enforces SDLC phases via labels (needs-src → update-src → validate-src)
3. Tracks tasks in `.gitcore/planning/TASK.md`
4. Syncs decisions to Cortex via `gc-cortex-sync.py`
5. Uses GitHub Actions only for CI/CD gates (not agent dispatch)

### Recommended GitHub Actions (KEEP)
| Workflow | OpenClaw Integration |
|----------|---------------------|
| `guardian-agent.yml` | OpenClaw receives PR events, Guardian handles auto-merge gate |
| `src.yml` | OpenClaw triggers on `needs-src` label, SRC agent generates docs |
| `ci-health.yml` | OpenClaw cron job monitors, creates issues for failures |
| `auto-release.yml` | CI-only, no OpenClaw integration needed |
| `setup-labels.yml` | Run once on repo setup |

### Recommended OpenClaw Cron Jobs (replacing GitHub Actions)
| Cron Job | Replaces | Why |
|---------|---------|-----|
| `dispatcher-core.ps1` logic | `planner-agent.yml` | OpenClaw has better context for issue creation |
| Issue routing | `triage-agent.yml` | OpenClaw can route based on full context |
| Daily project health | `ci-health.yml` scheduled | OpenClaw cron every 6h for multi-repo monitoring |
| SRC sync | `cortex-sync.yml` | OpenClaw syncs on demand, not scheduled |

### What OpenClaw Should Handle (vs GitHub Actions)
**OpenClaw handles:**
- Agent dispatch and spawning (Jules/OpenCode/Gemini)
- Issue routing and label management
- Task tracking (TASK.md updates)
- Cortex decision logging
- Cross-repo context loading
- Gestalt Swarm orchestration

**GitHub Actions handle:**
- CI/CD (tests, builds, lints)
- Auto-merge gates (guardian-agent)
- Version bumping (auto-release)
- SRC documentation generation (src.yml)
- Label setup (setup-labels, run once)

---

## Section 5: PROPOSED WORKFLOW CONSOLIDATION

### Consolidate: triage-agent.yml + auto-assign.yml → triage.yml

Create a single `triage.yml`:
```yaml
name: 🎯 Triage Agent

on:
  issues:
    types: [opened, labeled]
  issue_comment:
    types: [created]

permissions:
  issues: write

jobs:
  triage:
    runs-on: ubuntu-latest
    steps:
      - name: 🏷️ Auto-Label
        uses: actions/github-script@v7
        with:
          script: |
            // SWAL labels only (no copilot)
            const swalLabels = ['bug', 'enhancement', 'needs-src', 'update-src', 
              'validate-src', 'in-progress', 'blocked', 'architecture'];
            
            const title = context.payload.issue.title.toLowerCase();
            const body = (context.payload.issue.body || '').toLowerCase();
            
            const labels = [];
            if (title.includes('bug') || body.includes('error')) labels.push('bug');
            if (title.includes('feat')) labels.push('enhancement');
            if (body.includes('needs-src')) labels.push('needs-src');
            
            // Add SWAL labels only
            labels.forEach(l => { if (swalLabels.includes(l)) { /* add */ } });
```

### Consolidate: src-generate.yml + src-validate.yml → src.yml (already done ✅)

`src.yml` already unifies these. No change needed.

### Delete: planner-agent.yml
OpenClaw + Jules handle planning better. The planner-agent creates issues from roadmap analysis, but OpenClaw has full context of all projects via Cortex.

### Replace: dispatcher-core.ps1
Update to route to Jules/OpenCode/Gemini instead of Copilot/Jules:
```powershell
# New routing logic
switch ($Strategy) {
    "jules-only"   { $AssignedAgent = "jules" }
    "opencode-only" { $AssignedAgent = "opencode" }
    "gemini-only"   { $AssignedAgent = "gemini" }
    "claude-only"   { $AssignedAgent = "claude" }
    "round-robin" {
        if ($i % 4 -eq 0) { $AssignedAgent = "jules" }
        elseif ($i % 4 -eq 1) { $AssignedAgent = "opencode" }
        elseif ($i % 4 -eq 2) { $AssignedAgent = "gemini" }
        else { $AssignedAgent = "claude" }
    }
}
```

---

## Section 6: ACTION ITEMS

### DELETE (immediate, no dependency)
- [ ] `.vscode/settings.json`
- [ ] `CLAUDE.md`
- [ ] `.github/agents/protocol-grok.agent.md`
- [ ] `.github/agents/quick.agent.md`
- [ ] `.github/agents/workspace-hub.agent.md`
- [ ] `.github/instructions/grok-tools.instructions.md`
- [ ] `.github/workflows/copilot-auto-implementation.yml`
- [ ] `.github/workflows/copilot-meta-analysis.yml`
- [ ] `.github/workflows/aggregate-telemetry.yml`
- [ ] `.github/workflows/dependency-manager.yml`
- [ ] `.github/workflows/deploy-docs.yml`
- [ ] `.github/workflows/evolution-cycle.yml`
- [ ] `.github/workflows/planner-agent.yml`
- [ ] `.github/workflows/user-notifications.yml`
- [ ] `scripts/equip-agent.ps1`
- [ ] `scripts/archive-sessions.ps1`
- [ ] `scripts/ai-report.ps1`
- [ ] `scripts/analyze-architecture.ps1`
- [ ] `scripts/evolution-metrics.ps1`
- [ ] `scripts/export-session.ps1`
- [ ] `scripts/generate-session-metrics.ps1`
- [ ] `scripts/generate-workspace-agent.ps1`
- [ ] `scripts/deploy-self-healing.ps1`
- [ ] `scripts/migrate-docs-to-diataxis.ps1`
- [ ] `scripts/migrate-ide-rules.ps1`
- [ ] `scripts/merge-draft-pr.ps1`
- [ ] `scripts/next-task.ps1`
- [ ] `scripts/release-protocol.ps1`
- [ ] `scripts/send-telemetry.ps1`

### UPDATE (within same session)
- [ ] `setup-labels.yml` — Add SWAL agent labels (jules, opencode, gemini, needs-src, update-src, validate-src, src-approved). Remove copilot/coderabbit/codex-review labels.
- [ ] `auto-assign.yml` — DELETE `notify-copilot-label` job. Keep auto-assign logic.
- [ ] `protocol-codex.agent.md` — Update model to `opencode run --model minimax/MiniMax-M2.7`. Remove GPT-5.1-Codex reference.
- [ ] `protocol-claude.agent.md` — Update to `claude -p "..." --permission-mode bypassPermissions`. Remove "Claude Sonnet 4.5".
- [ ] `protocol-gemini.agent.md` — Update to `gemini -p "..." -y`. Remove "Gemini 3 Pro Preview".
- [ ] `dispatcher-core.ps1` — Add SWAL routing (jules, opencode, gemini, claude). Remove copilot references.

### REFACTOR (next sprint)
- [ ] Create `triage.yml` unifying `triage-agent.yml` + `auto-assign.yml` SWAL logic
- [ ] Update `AGENTS.md` cross-repo integration section (remove Copilot workspace, update to OpenCode/Jules/Gemini)
- [ ] Update `features.json` failing features (workflow_complexity_reduction, protocol_consistency_checks — should pass after deletions)

### OPENCLAW INTEGRATION (new cron jobs)
- [ ] Create OpenClaw cron job: Issue routing (replaces triage-agent.yml scheduled)
- [ ] Create OpenClaw cron job: Daily health check (replaces ci-health.yml scheduled)
- [ ] Create OpenClaw cron job: SRC sync to Cortex (replaces cortex-sync.yml scheduled)

### VERSION BUMP
- [ ] Run `bump-version.ps1 -Type minor` to go 3.6.0 → 3.6.1 (post-refactor cleanup)

---

## Summary

**Before:** 28 workflows + 26 scripts, many Copilot/VS Code specific
**After cleanup:** ~15 workflows + ~10 scripts, 100% agent-system agnostic

**SWAL Pipeline Alignment:**
- OpenClaw = Orchestrator (dispatch, spawn, Cortex sync)
- Jules/OpenCode/Gemini = Execution agents (spawned by OpenClaw)
- GitHub Actions = CI/CD gates only (tests, auto-merge, releases, SRC docs)
- GitCore = Project structure + SDLC enforcement (labels, TASK.md, features.json)

*Audit completed: 2026-04-21 19:30 GMT-5*
