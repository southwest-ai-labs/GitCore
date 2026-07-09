# Architecture Requirements — GitCore Protocol v3.7.1

> Mapa de decisiones arquitectonicas a requisitos SRS.

## Mapa ARQ ↔ REQ

| Decision | Requisito | Archivos | Estado |
|----------|-----------|----------|--------|
| Hosting: GitHub Pages | REQ-001 | .gitcore/ARCHITECTURE.md | ✅ |
| Task State: GitHub Issues | REQ-003 | gh CLI | ✅ |
| Session State: TASK.md | REQ-002 | .gitcore/planning/TASK.md | ✅ |
| Planning State: PLANNING.md | REQ-002 | .gitcore/planning/PLANNING.md | ✅ |
| Primary Interface: git+gh | REQ-003 | — | ✅ |
| Memory: Xavier | REQ-005 | scripts/sync-to-xavier.py | ⚠️ drifted |
| CI/CD minimo | REQ-004 | .github/workflows/ | ⚠️ drifted |
| Harness evaluacion | REQ-006 | .gitcore/harness/ | ✅ |
| Cross-agent rules | REQ-007 | .cursorrules | ✅ |

## Restricciones Arquitectonicas (No-Funcionales)

| ID | Restriccion | Afecta |
|----|------------|--------|
| NF-001 | Sin CLI propietario | REQ-003 |
| NF-002 | PowerShell scripts escapados para sandbox | REQ-007 |
| NF-003 | Todos los agentes leen .cursorrules antes de ejecutar | REQ-007 |
| NF-004 | Memoria solo via Xavier (8006) | REQ-005 |

## Trazabilidad Hipertextual

- [ARCHITECTURE.md](.gitcore/ARCHITECTURE.md) — decisiones canonicas
- [features.json](.gitcore/features.json) — estado actual
- [Xavier docs](http://localhost:8006) — memoria central
