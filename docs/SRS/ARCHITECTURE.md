# GitCore Architecture — Trace Harness Integration

> **Version:** 3.7.1 | **Commit:** b997f8e

## Stack

```
┌─────────────┐     ┌──────────────────┐     ┌──────────────┐
│  GitCore    │────▶│  Trace Harness   │────▶│  Xavier      │
│  (Python)   │     │  (Python scripts) │     │  (Rust/MCP)  │
│  scripts/   │     │  F0-F4 pipeline  │     │  port 8006   │
│  .gitcore/  │     │  GH Action cron  │     │  memoria     │
└─────────────┘     └──────────────────┘     └──────────────┘
```

## Language Roles

| Layer | Lenguaje | Rol |
|-------|----------|-----|
| Memoria | Rust | Xavier server, AST, embeddings, MCP |
| Harness | Python | Scanner, SRS, drift detector, roles |
| CI/CD | YAML + bash | GH Action triggers |
| Datos | JSON | features.json, mapa-tecnico.json |

## Archivos Canónicos

```
.gitcore/
  srs/mapa-tecnico.json      (161 entries, 100% synced)
  srs/srs-status.json        (7/7 reqs synced)
  srs/drift-log.json         (drift detector output)
  harness/orionhealth-scan.py
  skills/trace-harness/       (template generico)

docs/SRS/
  index.md                    (este)
  REQUIREMENTS.md             (7 REQ-IDs)
  ARCHITECTURE.md             (mapeo ARQ<->REQ)
```

## Mapeo ARQ ↔ REQ

| Componente | REQ-ID | Descripción |
|------------|--------|-------------|
| SRS Documentation | REQ-001 a REQ-007 | 7 requisitos IEEE 830 |
| mapa-tecnico.py | REQ-001, REQ-003 | Blueprint scanner |
| enlazar-srs.py | REQ-002, REQ-005 | SRS enlazado |
| drift-detector.py | REQ-004 | Drift detection |
| auto-roles.py | REQ-006, REQ-007 | Agent roles |
