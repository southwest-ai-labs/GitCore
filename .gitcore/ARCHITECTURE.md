# GitCore Architecture

> **Version:** 3.7.1 | **Commit:** b997f8e

## Three-Layer Architecture

```
GitCore (Python)
  scripts/         ← Harness scripts (F0-F4)
  .gitcore/        ← Config, skill, SRS data
    harness/       ← Scanner + report
    skills/        ← trace-harness skill template
    srs/           ← mapa-tecnico, srs-status, drift-log

Xavier (Rust, port 8006)
  Memoria persistente
  MCP tools (27+)
  Embedding search

GitHub Actions (YAML)
  Post-merge trigger
  Cron schedule (6am UTC)
```

## Files

| File | Size | Purpose |
|------|------|---------|
| `.gitcore/srs/mapa-tecnico.json` | — | 161 entries, 100.0% synced |
| `.gitcore/srs/srs-status.json` | — | SRS state snapshot |
| `.gitcore/srs/drift-log.json` | — | Drift detector output |
| `docs/SRS/REQUIREMENTS.md` | 290 lines | 7 REQ-IDs with traceability |
| `.gitcore/harness/scan-report.json` | — | OrionHealth score |

## Agents

See [AGENT_INDEX.md](AGENT_INDEX.md) for full agent routing and provider priority.
