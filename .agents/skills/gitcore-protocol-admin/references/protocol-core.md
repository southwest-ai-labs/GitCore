# Protocol Core

## Canonical State Sources

1. GitHub Issues: long-term state.
2. `.gitcore/planning/PLANNING.md`: high-level planning and phases.
3. `.gitcore/planning/TASK.md`: active execution with issue/commit traceability.

## Mandatory Startup

```bash
# git status + gh issue list
cat .gitcore/ARCHITECTURE.md
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md
```

## Non-Negotiables

1. Architecture overrides ambiguous issue descriptions.
2. `gc` is the primary operational interface.
3. Planning files outside `.gitcore/planning/` are non-compliant.

