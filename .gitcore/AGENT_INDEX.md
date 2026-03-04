---
title: "Agent Index"
type: INDEX
id: "index-agents"
created: 2025-12-01
updated: 2026-03-03
project: Git-Core-Protocol
protocol_version: 3.5.1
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

## Context Load Order

```bash
cat .gitcore/ARCHITECTURE.md
cat .gitcore/features.json
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md
cat docs/agent-docs/RESEARCH_STACK_CONTEXT.md
```

## Work Assignment Rules

1. Architecture changes go to `@architect`.
2. Implementation goes to `@protocol-codex` or `@protocol-claude`.
3. Large context tasks go to `@protocol-gemini`.
4. Routing metadata is maintained by `@router`.

