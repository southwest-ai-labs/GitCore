---
title: "Agent Index"
type: INDEX
id: "index-agents"
created: 2025-12-01
updated: 2026-03-13
project: Git-Core-Protocol
protocol_version: 3.6.1
---

# Agent Index (Minimal)

## Routing

| Agent | Role | Trigger |
|-------|------|---------|
| `@architect` | Architecture decisions | `architecture` label |
| `@protocol-codex` | Implementation and refactors | default coding tasks |
| `@protocol-claude` | Structured engineering and reviews | complex integration tasks |
| `@protocol-gemini` | Large-context analysis | wide-scope analysis/refactor |
| `@router` | Dispatch assistant | issue triage and routing |
| `@src-generator` | **SRC** - Generate/Update documentation | `needs-src`, `update-src` labels |
| `@protocol-validator` | **SRC** - Validate implementation vs requirements | `validate-src` label |

## SRC Routing (Software Requirements Specification)

| Trigger | Agent | Action |
|---------|-------|--------|
| `needs-src` | @src-generator | Generate new SRC from code analysis |
| `update-src` | @src-generator | Update existing SRC documents |
| `validate-src` | @protocol-validator | Validate code against SRC requirements |
| `src-review` | @architect | Review and approve SRC |

## Context Load Order

```bash
# Core protocol
cat .gitcore/ARCHITECTURE.md
cat .gitcore/features.json
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md

# SRC context (when applicable)
cat .gitcore/SRC_CONFIG.md
cat .gitcore/SDLC_WORKFLOW.md
cat DOCS/SRC/index.md
cat DOCS/SRC/REQUIREMENTS.md

# Research
cat docs/agent-docs/RESEARCH_STACK_CONTEXT.md
```

## Work Assignment Rules

1. Architecture changes go to `@architect`.
2. Implementation goes to `@protocol-codex` or `@protocol-claude`.
3. Large context tasks go to `@protocol-gemini`.
4. Routing metadata is maintained by `@router`.
5. **SRC generation** goes to `@src-generator` (label: `needs-src` or `update-src`).
6. **SRC validation** goes to `@protocol-validator` (label: `validate-src`).

## Git & GitHub State Workflow

Coding agents interact with tasks using standard developer tools:

```bash
# 1. Start: View assigned issue
gh issue view <issue-id>

# 2. Planning: Set task to "In Progress" in .gitcore/planning/TASK.md

# 3. Implementation: Edit code iteratively

# 4. Commit: Atomic commit referencing issue
git commit -m "feat(scope): implementation description (closes #<issue-id>)"

# 5. Push & PR: Push branch and create pull request
git push -u origin <branch>
gh pr create --fill
```

## SDLC Flow

```
Issue (needs-src) â†’ @src-generator â†’ SRC Generated â†’ @architect approves
    â†“
Implementation (@protocol-codex) â†’ Commit with SRC refs
    â†“
PR â†’ @protocol-validator validates â†’ Merge
```

## xavier Integration

GitCore integrates with xavier Memory System for centralized SRC documentation.

### Configuration

Edit `.gitcore/xavier-config.json` to configure connection.

### Sync Commands

```bash
# Sync SRC to xavier
python scripts/sync-to-xavier.py sync

# Query xavier
python scripts/sync-to-xavier.py query --query "authentication"

# Check status
python scripts/sync-to-xavier.py status
```

### MCP Tools for Agents

| Tool | Description |
|------|-------------|
| `get_src_context` | Get context for a query from xavier |
| `search_src_documents` | Search SRC documents by keywords |
| `get_module_spec` | Get module specification |
| `list_project_src` | List all SRC documents |

### Context Load Order (with xavier)

```bash
# Check if xavier is available
# If yes, load from xavier:
cat xavier:src:project:requirements
cat xavier:src:project:architecture

# If not, fall back to local
cat DOCS/SRC/REQUIREMENTS.md
cat DOCS/SRC/ARCHITECTURE.md
```

### Workflow

```
GitHub Push â†’ Workflow Triggered â†’ Sync to xavier â†’ Agents Query xavier
```

---

*Updated: 2026-03-13 - Added SRC system + xavier integration*
