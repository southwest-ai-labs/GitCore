# Service Matrix

## Priority Order

1. `gc`: protocol-native operations.
2. `gh`: direct GitHub actions.
3. `git`: repository primitives.
4. `scripts/*`: compatibility wrappers.

## Recommended Command Set

```bash
# git status + gh issue list
# gh issue list --assignee @me
# git log --oneline -10
```

## Legacy Compatibility Policy

Legacy scripts may remain but should delegate to `gc` whenever feasible.

