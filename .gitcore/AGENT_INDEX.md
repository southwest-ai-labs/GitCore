---
title: "Agent Index"
type: INDEX
id: "index-agents"
created: 2025-12-01
updated: 2026-07-09
project: Git-Core-Protocol
protocol_version: 3.7.1
---

# Agent Index v3.7.1

## Routing

| Agent | Role | Trigger |
|-------|------|---------|
| `@architect` | Architecture decisions | `architecture` label |
| `@protocol-codex` | Implementation and refactors | default coding tasks |
| `@protocol-claude` | Structured engineering and reviews | complex integration tasks |
| `@protocol-gemini` | Large-context analysis | wide-scope analysis/refactor |
| `@router` | Dispatch assistant | issue triage and routing |
| `@harness` | SRS generation, validation, drift detection | `needs-srs`, `drift-detected` labels |
| `@jules` | Autonomous coding (via GitHub Issues + `@jules-ai`) | `jules` label |

## Context Load Order

```bash
# Core protocol (always)
cat .gitcore/ARCHITECTURE.md
cat .gitcore/features.json
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md

# Harness context
cat .gitcore/harness/scan-report.json
cat .gitcore/harness/README.md

# SRS context (when applicable)
cat docs/SRS/index.md
cat docs/SRS/REQUIREMENTS.md
cat docs/SRS/ARCHITECTURE.md
```

## Work Assignment Rules

1. Architecture changes go to `@architect`.
2. Implementation goes to `@protocol-codex` or `@protocol-claude`.
3. Large context tasks go to `@protocol-gemini`.
4. **SRS tasks** go to `@harness` (label: `needs-srs`, `drift-detected`).
5. **Autonomous coding** goes to `@jules` (label: `jules` + comment `@jules-ai`).
6. Routing metadata is maintained by `@router`.

## SDLC Flow

```
Issue (needs-srs) -> @harness generates SRS -> @architect approves
    |
    v
Implementation (@protocol-codex) -> Commit with SRS refs
    |
    v
PR -> @harness validates (via orionhealth-scan) -> Merge
    |
    v
Post-merge -> GitHub Action runs scanner -> Updates features.json
    |
    v
If score < 50% -> auto-issue-gaps.py creates issues
If drift detected -> @jules fixes
If score >= 90% -> human review hook (#251)
```

## xavier Integration

GitCore integrates with xavier Memory System via MCP tools.

### Tools Available in xavier

| Tool | Description |
|------|-------------|
| `sync_gitcore` | Sync docs from GitCore project |
| `get_src_context` | Get context for a query from xavier |
| `search_src_documents` | Search SRC documents by keywords |
| `get_module_spec` | Get module specification |
| `list_project_src` | List all SRC documents |
| `codegraph_explore` | Explore code structure (AST) |
| `xavier_context_save/restore/search` | Memory operations |

### Sync Commands

```bash
# Sync SRS to xavier
python scripts/sync-to-xavier.py sync

# Query xavier
python scripts/sync-to-xavier.py query --query "authentication"

# Check status
python scripts/sync-to-xavier.py status
```

### Context Load Order (with xavier)

```bash
# Check if xavier is available
# If yes, load from xavier:
#   xavier:projects/gitcore/requirements
#   xavier:projects/gitcore/non-functional

# If not, fall back to local
cat docs/SRS/REQUIREMENTS.md
cat docs/SRS/ARCHITECTURE.md
```

## Cross-Agent Rules (Sandbox)

**All agents MUST read `.cursorrules` -> Sandbox Execution Rules before running PowerShell commands.**

Critical rules:
1. Use Python scripts for complex commands (pipes + ForEach)
2. Escape `$_` as `` `$_ ``, `$?` as `` `$? ``, `$LASTEXITCODE` as `` `$LASTEXITCODE ``
3. Use `;` instead of `&&` in PowerShell
4. Do NOT use NVIDIA as primary provider (overloaded errors)

See `.gitcore/SHELL-LESSONS.md` for full documentation.

---

*Updated: 2026-07-09 - v3.7.1: SRS directory, harness integration, cross-agent rules*
