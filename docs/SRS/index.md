# GitCore Software Requirements Specification (SRS)

> **Version:** 3.7.1 | **Commit:** b997f8e | **Updated:** 2026-07-09

## Estado Actual

| Métrica | Valor |
|---------|-------|
| Requisitos totales | 7 |
| Synced (OK) | 7 |
| Ghost | 0 |
| Synced ratio | 100.0% |
| Entries escaneadas | 161 |

## Documents

- [REQUIREMENTS.md](REQUIREMENTS.md) — 7 requisitos con traceabilidad mapa-tecnico.py, enlazar-srs.py
- [ARCHITECTURE.md](ARCHITECTURE.md) — Mapeo arquitectónico

## Pipeline

| Fase | Script | Estado |
|------|--------|--------|
| F0 Reconciliación | — | ✅ docs/SRS, GH Action, AGENT_INDEX v3.7.1 |
| F1 Mapa Técnico | `scripts/mapa-tecnico.py` | ✅ 161 entries, AST + git log |
| F2 SRS Vivo | `scripts/enlazar-srs.py` | ✅ Enlaces hipertextuales REQ-ID ↔ código |
| F3 Drift Detector | `scripts/drift-detector.py` | ✅ GH Action schedule + Telegram |
| F4 Agent Roles | `scripts/auto-roles.py` | ✅ @rastreador, @redactor, @arqueólogo |
