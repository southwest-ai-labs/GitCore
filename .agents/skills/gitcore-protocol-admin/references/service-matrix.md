# Service Matrix

## Priority Order

1. `gc`: protocol-native operations.
2. `gh`: direct GitHub actions.
3. `git`: repository primitives.
4. `scripts/*`: compatibility wrappers.

## Recommended Command Set

```bash
gh auth status
gh issue list --limit 5
bash scripts/ai-report.sh --dry-run
```

## Legacy Compatibility Policy


