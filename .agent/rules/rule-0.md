---
trigger: always_on
---

# GitCore Rule-0 (Minimal)

## Core State Model

1. Long-term tracking lives in GitHub Issues.
2. Session planning/execution lives in:
   - `.gitcore/planning/PLANNING.md`
   - `.gitcore/planning/TASK.md`

## Mandatory Startup

```bash
git status + gh issue list
cat .gitcore/ARCHITECTURE.md
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md
```

## Forbidden State Files (Outside Canonical Path)

- `TODO.md`, `TASKS.md`, `BACKLOG.md`
- `PLANNING.md`, `TASK.md`, `ROADMAP.md`, `PROGRESS.md`
- `NOTES.md`, `SCRATCH.md`, `STATUS.md`, `CHECKLIST.md`

## Tooling Order

1. `gc`
2. `gh`
3. Legacy scripts (shim only)

## Architecture Rule

`.gitcore/ARCHITECTURE.md` overrides ambiguous issue text.

