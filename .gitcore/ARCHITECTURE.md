---
title: "System Architecture"
type: ARCHITECTURE
id: "arch-system"
created: 2025-12-01
updated: 2026-03-03
agent: copilot
project: Git-Core-Protocol
protocol_version: 3.6.0
---

# Architecture (GitCore Minimal)

## Critical Decisions

| # | Category | Decision | Rationale | Never Use |
|---|----------|----------|-----------|-----------|
| 1 | Hosting | GitHub Pages | Native git workflow, low cost | Vercel/Netlify/AWS for this project |
| 2 | Task State | GitHub Issues | Shared external state for all agents | TODO/TASK tracking files outside canonical path |
| 3 | Session State | `.gitcore/planning/TASK.md` | Local execution trace tied to commits | Ad-hoc task markdowns in root/docs |
| 4 | Planning State | `.gitcore/planning/PLANNING.md` | Scope and phase source of truth | Scattered planning docs |
| 5 | Primary Interface | `gc` CLI | Consistent operational workflow | Script-first orchestration as primary path |

## System Components

1. `tools/git-core/`: Rust workspace for `gc` and supporting crates.
2. `.github/workflows/`: automation (planner, guardian, dependency, validation, release).
3. `.gitcore/`: protocol state and contracts.
4. `scripts/`: compatibility wrappers and project utilities.

## Mandatory Dependency Context

Read `docs/agent-docs/RESEARCH_STACK_CONTEXT.md` before dependency upgrades.

## Data Flow

```mermaid
graph TD
    User[User] --> CLI[gc CLI]
    CLI --> GH[GitHub Issues/PRs]
    Agents[AI Agents] --> Planning[.gitcore/planning]
    Planning --> GH
    Workflows[GitHub Workflows] --> GH
```

## Enforcement

1. Architecture overrides ambiguous issue wording.
2. Every phase maps to tasks in `.gitcore/planning/TASK.md`.
3. Completed tasks must carry issue and commit references.

