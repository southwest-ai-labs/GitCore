# TASK: GitCore v3.7.0 — Documentación Cross-Ref & Test-Driven Features

**Last updated:** 2026-07-10
**Current Phase:** F4 — Documentación Cross-Ref (IN PROGRESS)
**Feature tracking:** `.gitcore/features.json` (5 features, 3 passing, 2 failing)

---

## Resumen Ejecutivo

Actualización de toda la base documental de GitCore para incluir:
- Cross-references obligatorios entre todos los artefactos (PLANNING, TASK, SRC, AGENTS, features, SRS)
- Sistema test-driven: cada feature en features.json ahora incluye `test_validation` y `details_path`
- Orden de lectura claro para agentes (7 pasos documentados en AGENTS.md)
- NO CONFUNDIR SRC vs SRS explicitado en AGENTS.md

---

## Progreso por Componente

| Componente | Estado | Features.json ID | Score |
|-----------|--------|------------------|-------|
| Protocol Docs Core | ✅ Passing | `protocol_docs_minimal_core` | 45.6 |
| Planning Contract | ✅ Passing | `planning_gitcore_contract` | 45.6 |
| Git + GH Interface | ✅ Passing | `git_gh_primary_interface` | 45.6 |
| CI/CD Workflows | ❌ Failing | `workflow_ci_cd_minimal` | 21.4 |
| Xavier Memory | ❌ Failing | `xavier_memory_integration` | 21.4 |

**Health Score:** 3/5 features passing (60%)

---

## Fase Actual: F4 — Documentación Cross-Ref

### Tabla de Tareas

| ID | Tarea | Feature ID | Prioridad | Estado | Owner | Notas |
|----|-------|-----------|-----------|--------|-------|-------|
| F4-01 | Reescribir PLANNING.md con template robusto (visión, stack, constraints, cross-refs, Q3, ciclo) | `planning_gitcore_contract` | HIGH | 🔵 IN PROGRESS | Agent | Cross-refs a SRC.md, SRS, features, AGENTS, Xavier |
| F4-02 | Reescribir TASK.md con template completo (ejecutivo, progreso, fase, deuda, vínculos) | `planning_gitcore_contract` | HIGH | 🔵 IN PROGRESS | Agent | Vincular cada tarea a features.json IDs |
| F4-03 | Actualizar features.json: agregar details_path y test_validation | `protocol_docs_minimal_core` | HIGH | 🔵 IN PROGRESS | Agent | details_path → `.gitcore/features.details/<id>/` |
| F4-04 | Actualizar SRC.md: agregar sección Cross-references | `protocol_docs_minimal_core` | HIGH | 🔵 IN PROGRESS | Agent | Tabla con todos los documentos |
| F4-05 | Actualizar AGENTS.md: ORDEN DE LECTURA + tabla NO CONFUNDIR SRC vs SRS | `protocol_docs_minimal_core` | HIGH | 🔵 IN PROGRESS | Agent | 7 pasos de lectura |
| F4-06 | Agregar referencias cruzadas en .cursorrules y .windsurfrules | `protocol_docs_minimal_core` | MEDIUM | ⏳ PENDING | Agent | Cross-refs a nuevos docs |
| F4-07 | Validar que todas las fechas sean 2026-07-10 | `planning_gitcore_contract` | MEDIUM | ⏳ PENDING | Agent | ISO 8601 |

---

## Hitos Completados (F1-F3)

| ID | Hito | Feature ID | Commit / Referencia |
|----|------|-----------|---------------------|
| F1-01 | Remove gc CLI, legacy docs, Cortex refs | `protocol_docs_minimal_core` | 2bb55d8, aa96dfe |
| F1-02 | Update skills to v3.7.0 | `protocol_docs_minimal_core` | cbe4d75 |
| F2-01 | Sandbox Execution Rules in .cursorrules | `git_gh_primary_interface` | 72a205e |
| F2-02 | Fix PowerShell $ bug in 8 .ps1 scripts | `git_gh_primary_interface` | d229792 |
| F2-03 | Merge PR #247 (Sandbox Rules in skills) | `git_gh_primary_interface` | e24d9d5 |
| F2-04 | Close 30 DEPRECATION issues + 4 stale | `git_gh_primary_interface` | N/A |
| F3-01 | Create .gitcore/harness/ directory structure | `workflow_ci_cd_minimal` | #238 |
| F3-02 | Write scanner script (orionhealth-scan.py) | `workflow_ci_cd_minimal` | #238 |
| F3-03 | Generate features.details/<feature>.json | `workflow_ci_cd_minimal` | #238 |
| F3-04 | Wire scanner into post-commit trigger | `workflow_ci_cd_minimal` | #238 |
| F3-05 | Jules integration: auto-issue for gaps | `workflow_ci_cd_minimal` | #238 |
| F3-06 | Human review hook (CEO feedback) | `workflow_ci_cd_minimal` | #238 |

---

## Deuda Técnica

| ID | Deuda | Feature ID | Impacto | Propuesta |
|----|-------|-----------|---------|-----------|
| TD-01 | features.details tienen steps genéricos (copia idéntica entre features) | `protocol_docs_minimal_core` | Bajo — scores no reflejan diferencias reales | Customizar steps por feature |
| TD-02 | workflow_ci_cd_minimal y xavier_memory_integration siguen failing | Ambos | Alto — 40% features no pasan | Priorizar limpieza de workflows legacy y actualizar sync-xavier |
| TD-03 | Faltan tests unitarios (tests_min_20 = 0 en todos los details) | Todos | Alto — sin red de seguridad | Implementar test suite mínima de 20 tests |
| TD-04 | Golden tests (0/2 en todos los details) | Todos | Medio — sin regression testing | Agregar 2 golden tests |
| TD-05 | E2E integration (0 en todos los details) | Todos | Medio — sin validación integrada | Pipeline E2E |
| TD-06 | Sin RULES.md independiente | `protocol_docs_minimal_core` | Bajo — reglas en .cursorrules y .windsurfrules | Decisión consciente: no crear duplicado |

---

## Tareas Descubiertas

| ID | Tarea Descubierta | Feature ID | Prioridad | Origen |
|----|------------------|-----------|-----------|--------|
| DISC-01 | Validar que cross-refs sean bidireccionales | `planning_gitcore_contract` | MEDIUM | Durante F4-01 |
| DISC-02 | Agregar script de validación de cross-references | `workflow_ci_cd_minimal` | LOW | Durante F4-04 |
| DISC-03 | Actualizar features.details con steps custom por feature | `protocol_docs_minimal_core` | MEDIUM | Durante F4-03 |
| DISC-04 | Revisar que AGENT_INDEX.md refleje nuevos documentos | `planning_gitcore_contract` | LOW | Durante F4-05 |

---

## Feature Validation Status

| Feature ID | details_path | test_validation | Passing |
|-----------|-------------|-----------------|---------|
| `protocol_docs_minimal_core` | `.gitcore/features.details/protocol_docs_minimal_core/` | ✅ Agregado | ✅ Sí |
| `planning_gitcore_contract` | `.gitcore/features.details/planning_gitcore_contract/` | ✅ Agregado | ✅ Sí |
| `git_gh_primary_interface` | `.gitcore/features.details/git_gh_primary_interface/` | ✅ Agregado | ✅ Sí |
| `workflow_ci_cd_minimal` | `.gitcore/features.details/workflow_ci_cd_minimal/` | ✅ Agregado | ❌ No |
| `xavier_memory_integration` | `.gitcore/features.details/xavier_memory_integration/` | ✅ Agregado | ❌ No |
