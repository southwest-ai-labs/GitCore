# PLAN: GitCore Protocol v3.7.0

Last updated: 2026-07-08

## Vision
GitCore = lightweight protocol harness. No CLI. No SRC. Pure git+gh + xavier memory.
OrionHealth Harness = goal-driven implementation pipeline for all SWAL projects.

## Constraints
1. Long-term state: GitHub Issues.
2. Session state: `.gitcore/planning/PLANNING.md` and `.gitcore/planning/TASK.md`.
3. Primary interface: `git` + `gh` CLI. NOT `gc`.
4. Memory: xavier (localhost:8006). NOT Cortex.
5. Sandbox: Python scripts for complex logic. Escaped `$` in PowerShell -Command.

## Active Phase
| Phase | Name | Objective | State |
|-------|------|-----------|-------|
| F1 | v3.7.0 Refactor | Remove gc CLI, Cortex, legacy docs | ✅ COMPLETE |
| F2 | Sandbox Rules | Cross-agent PowerShell execution rules | ✅ COMPLETE |
| F3 | **OrionHealth Harness** | Goal-driven implementation pipeline | 🔵 IN PROGRESS |
| F4 | Multi-project template | .gitcore/harness/ as reusable template | ⏳ PENDING |

## Success Criteria (F3)
1. .gitcore/harness/ directory with scanner script
2. features.details/<feature>.json for each feature
3. Scores match actual repo state (5 features)
4. Jules auto-creates issues for gaps
5. Human review hook for CEO feedback

## Risks
| Risk | Mitigation |
|------|-----------|
| Jules reintroduces deleted files | Always PR from latest main |
| PowerShell sandbox bugs | Python scripts for complex logic |
