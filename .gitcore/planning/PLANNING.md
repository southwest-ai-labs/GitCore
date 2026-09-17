# PLAN: GitCore Protocol v3.7.0 — Documentation & Cross-Ref Update

**Last updated:** 2026-07-10
**Protocol version:** 3.7.0
**Repository:** `E:\scripts-python\GitCore`

---

## Vision

GitCore = lightweight protocol harness for SWAL projects. Sin CLI propietario.
Basado en **git + gh + Xavier** como triada operativa.
Documentación viva con trazabilidad cross-reference entre todos los artefactos.

---

## Tech Stack

| Capa | Tecnología | Rol |
|------|-----------|-----|
| Core | Python 3.10+ | Scripts de análisis, escáneres, SRS pipeline |
| Automation | PowerShell 7 / Bash | Shims de integración, CI/CD loca |
| CI/CD | GitHub Actions (YAML) | Triggers post-merge, cron, dispatch |
| Memoria | Xavier (Rust, port 8006) | Búsqueda semántica, contexto persistente |
| Datos | JSON + Markdown | features.json, SRS, planning contracts |
| Agent Protocol | `.agent/`, `.agents/`, `.github/agents/` | Routing multi-modelo |

---

## Constraints

1. **Long-term state:** GitHub Issues. NO archivos TODO/TASKS/BACKLOG en root.
2. **Session state:** `.gitcore/planning/PLANNING.md` + `.gitcore/planning/TASK.md`.
3. **Primary interface:** `git` + `gh` CLI. NOT `gc`, NOT scripts CLI-wrapper.
4. **Memory:** Xavier (localhost:8006). NOT Cortex, NOT filesystem JSON.
5. **Sandbox:** Python scripts para lógica compleja. PowerShell `-Command` con `$` escapado.
6. **Cross-references obligatorios:** Todo documento debe referenciar sus documentos relacionados.
7. **Test-driven features:** Cada feature en features.json debe tener test_validation asociado.

---

## Cross-Reference Map

```
                    ┌─────────────────────────────────────┐
                    │          PLANNING.md (este)         │
                    │   Visión · Stack · Constraints      │
                    │   Prioridades Q3 · Ciclo trabajo    │
                    └────┬──────┬──────┬──────┬──────────┘
                         │      │      │      │
              ┌──────────┘      │      │      └──────────┐
              ▼                 ▼      ▼                  ▼
     ┌────────────────┐ ┌──────────┐ ┌─────────┐ ┌──────────────┐
     │   TASK.md      │ │ SRC.md   │ │AGENTS.md│ │ features.json│
     │ Ejecución      │ │Estructura│ │Reglas    │ │ Tracking     │
     │ sesión activa  │ │ del repo │ │agente    │ │ + details    │
     └───────┬────────┘ └────┬─────┘ └────┬────┘ └──────┬───────┘
             │               │            │              │
             ▼               ▼            ▼              ▼
     ┌────────────────────────────────────────────────────────┐
     │                 docs/SRS/                               │
     │  index.md · REQUIREMENTS.md · ARCHITECTURE.md           │
     │  7 REQ-IDs con trazabilidad                             │
     └────────────────────────────────────────────────────────┘
                        │
                        ▼
     ┌────────────────────────────────────────────────────────┐
     │                 Xavier (localhost:8006)                 │
     │  Memoria persistente · Decisiones · Contexto histórico │
     └────────────────────────────────────────────────────────┘
```

### Cross-References

| Documento | Ruta | Referencia en |
|-----------|------|---------------|
| SRC.md | `SRC.md` | PLANNING.md, TASK.md, AGENTS.md |
| docs/SRS/index.md | `docs/SRS/index.md` | PLANNING.md, TASK.md, AGENTS.md, SRC.md |
| docs/SRS/REQUIREMENTS.md | `docs/SRS/REQUIREMENTS.md` | PLANNING.md, features.json |
| features.json | `.gitcore/features.json` | PLANNING.md, TASK.md, SRC.md |
| features.details/ | `.gitcore/features.details/` | PLANNING.md, features.json |
| AGENTS.md | `AGENTS.md` | PLANNING.md, .cursorrules, .windsurfrules |
| .cursorrules | `.cursorrules` | AGENTS.md, PLANNING.md |
| .windsurfrules | `.windsurfrules` | AGENTS.md, PLANNING.md |
| Xavier | `http://localhost:8006` | PLANNING.md, TASK.md, AGENTS.md |

---

## Prioridades Q3 2026

| Prioridad | Área | Descripción | Feature ID |
|-----------|------|-------------|------------|
| 🔴 P0 | Documentación | Actualizar templates PLANNING/TASK con cross-refs | `planning_gitcore_contract` |
| 🔴 P0 | Test-Driven Features | Agregar `test_validation` a cada feature | `protocol_docs_minimal_core` |
| 🟡 P1 | CI/CD Limpieza | Eliminar workflows legacy (src-generate, src-validate) | `workflow_ci_cd_minimal` |
| 🟡 P1 | Xavier Integration | Actualizar sync-to-xavier.py a endpoint 8006 | `xavier_memory_integration` |
| 🟢 P2 | Harness Madurez | Extender OrionHealth scan a más pasos | `workflow_ci_cd_minimal` |
| 🟢 P2 | Multi-projecto | Template .gitcore/harness/ reutilizable | — |

---

## Ciclo de Trabajo

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────────┐
│  1. HEALTH  │────▶│  2. CONTEXT  │────▶│  3. EXECUTE │────▶│  4. UPDATE   │
│  CHECK      │     │  LOAD        │     │             │     │  STATE       │
│ ─ gh issues │     │ ─ PLANNING  │     │ ─ gh issue  │     │ ─ TASK.md    │
│ ─ features  │     │ ─ TASK.md   │     │ ─ git       │     │ ─ Xavier     │
│ ─ tests     │     │ ─ ARCH      │     │ ─ gh pr     │     │ ─ features   │
└─────────────┘     └──────────────┘     └─────────────┘     └──────────────┘
```

**Work Cycle Steps:**
1. **Health Check:** `gh issue list --assignee @me` + revisar features.json + test-integration
2. **Context Load:** Leer PLANNING.md + TASK.md + AGENTS.md (ORDEN DE LECTURA)
3. **Execute:** rama `feat/issue-<id>` → commits atómicos → PR
4. **Update State:** TASK.md progreso → Xavier decision log → features.json actualizado

---

## Fases Activas

| Fase | Nombre | Objetivo | Estado | Feature ID |
|------|--------|----------|--------|------------|
| F1 | v3.7.0 Refactor | Remover gc CLI, Cortex, legacy docs | ✅ COMPLETE | `protocol_docs_minimal_core` |
| F2 | Sandbox Rules | Cross-agent PowerShell execution rules | ✅ COMPLETE | `git_gh_primary_interface` |
| F3 | OrionHealth Harness | Goal-driven implementation pipeline | ✅ COMPLETE | `workflow_ci_cd_minimal` |
| F4 | Documentación Cross-Ref | Templates con trazabilidad completa | 🔵 IN PROGRESS | `planning_gitcore_contract` |
| F5 | Test-Driven Features | test_validation en cada feature | ⏳ PENDING | `protocol_docs_minimal_core` |
