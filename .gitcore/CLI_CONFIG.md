# CLI Orchestration Structure (Minimal)

## Priority Matrix

| Priority | Tool | Scope |
|----------|------|-------|
| 1 | `gc` | Protocol-native operations (health, context, report, task, issue, pr) |
| 2 | `gh` | Direct GitHub operations when needed |
| 3 | `git` | Version control primitives |
| 4 | `scripts/*.ps1|*.sh` | Compatibility wrappers and migration support |

## Required Commands

```bash
gc check
gc issue list --limit 5
gc report
```

## Planning-Aware Operation

Before coding:

1. Read `.gitcore/planning/PLANNING.md`.
2. Read `.gitcore/planning/TASK.md`.
3. Validate with `gc check`.

After progress:

1. Update `.gitcore/planning/TASK.md`.
2. Include issue + commit references.

## Legacy Script Policy

Legacy scripts remain supported as compatibility shims, but should delegate to `gc` whenever possible.

