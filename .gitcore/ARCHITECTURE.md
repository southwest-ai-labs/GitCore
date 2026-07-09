---
title: "System Architecture"
type: ARCHITECTURE
id: arch-system
created: 2025-12-01
updated: 2026-07-08
agent: openclaw
project: Git-Core-Protocol
protocol_version: 3.7.0
---

# Architecture (GitCore Minimal v3.7.0)

## Critical Decisions

| # | Category | Decision | Rationale | Never Use |
|---|----------|----------|-----------|-----------|
| 1 | Hosting | GitHub Pages | Native git workflow, low cost | Vercel/Netlify/AWS |
| 2 | Task State | GitHub Issues | Shared external state | TODO/TASK files outside canonical path |
| 3 | Session State | .gitcore/planning/TASK.md | Local execution trace | Ad-hoc task markdowns |
| 4 | Planning State | .gitcore/planning/PLANNING.md | Scope source of truth | Scattered planning docs |
| 5 | Primary Interface | git + gh CLI | Maduros, estandar | CLI propietario (eliminado) |
| 6 | Memory System | xavier (localhost:8006) | Unico sistema de memoria | xavier (eliminado 2026-04-29) |

## System Components

1. .gitcore/: protocol state, contracts y planning.
2. .github/workflows/: automation pipelines.
3. scripts/: PowerShell y Bash shims.
4. docs/: documentacion del protocolo.
5. .github/agents/: definiciones de agentes.
6. xavier (http://localhost:8006): memoria central.

## Data Flow

    User --> git/gh CLI
    AI Agents --> .gitcore/planning + xavier memory
    xavier --> project context + rules
    GitHub Workflows --> Issues + PRs

## Enforcement

1. Architecture overrides ambiguous issue wording.
2. Every phase maps to tasks in .gitcore/planning/TASK.md.
3. Completed tasks must carry issue references.
4. All memory operations through xavier (localhost:8006).
