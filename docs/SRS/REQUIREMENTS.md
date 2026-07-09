# Software Requirements Specification — GitCore Protocol v3.7.1
> **Estado SRS:** 7/7 synced (100.0%) | HEAD: da96282


> IEEE 830 reduced template. Fixed skeleton — agents fill dynamic fields only.

## REQ-001: Protocol Definition Publication
- **Category:** Functional
- **Priority:** High
- **Source:** ARCHITECTURE.md, AGENT_INDEX.md
- **Files:** `.gitcore/ARCHITECTURE.md`, `.gitcore/AGENT_INDEX.md`, `.gitcore/features.json`
- **Commits:** [2bb55d8], [c3fdf83]
- **SRS Estado:** `synced`
- **Última verificación:** 2026-07-09

### Descripción
El protocolo debe definir su arquitectura, decisiones críticas, y estado de features en archivos dentro de `.gitcore/`.

### Criterios de Aceptación
- ARCHITECTURE.md existe con decisiones no-negociables
- AGENT_INDEX.md define routing de agentes
- features.json lista el estado actual de cada feature

### Trazabilidad
- [ver ARCHITECTURE.md](.gitcore/ARCHITECTURE.md)
- [ver AGENT_INDEX.md](.gitcore/AGENT_INDEX.md)
- [ver features.json](.gitcore/features.json)

---

## REQ-002: Planning Local + Memoria Persistente
- **Category:** Functional
- **Priority:** High
- **Source:** PLANNING.md, TASK.md
- **Files:** `.gitcore/planning/PLANNING.md`, `.gitcore/planning/TASK.md`
- **Commits:** [c3fdf83], [2014ac7]
- **SRS Estado:** `synced`
- **Última verificación:** 2026-07-09

### Descripción
El planning debe residir en `.gitcore/planning/` como archivos locales, y las decisiones persistentes deben guardarse en Xavier.

### Criterios de Aceptación
- PLANNING.md define el scope actual
- TASK.md rastrea la sesion activa
- Xavier almacena decisiones y contexto historico

### Traceabilidad: REQ-002
- **Estado:** SYNCED
- **Entries asociados:** 2
  - `SCRIPT-005` [`.gitcore/planning/PLANNING.md`](.gitcore/planning/PLANNING.md#L1) (OK) [synced]
  - `SCRIPT-006` [`.gitcore/planning/TASK.md`](.gitcore/planning/TASK.md#L1) (OK) [synced]

### Trazabilidad
- [ver PLANNING.md](.gitcore/planning/PLANNING.md)
- [ver TASK.md](.gitcore/planning/TASK.md)


---

## REQ-003: Interfaz Operativa git + gh
- **Category:** Functional
- **Priority:** High
- **Source:** ARCHITECTURE.md
- **Files:** (no scripts — es convencion de workflow)
- **Commits:** [2bb55d8], [aa96dfe]
- **SRS Estado:** `synced`
- **Última verificación:** 2026-07-09

### Descripción
La unica interfaz operativa debe ser git CLI + gh CLI. Sin CLI propietario.

### Criterios de Aceptación
- gc CLI eliminado del repo
- gh issue list, git commit, gh pr create como unico flujo
- Sin scripts que emulen CLI propietario

### Trazabilidad

  - `SCRIPT-019` [`.github/workflows/protocol-propagation.yml`](.github/workflows/protocol-propagation.yml#L1) (OK) [synced]
  - `SCRIPT-020` [`.github/workflows/release.yml`](.github/workflows/release.yml#L1) (OK) [synced]
  - `SCRIPT-021` [`.github/workflows/security.yml`](.github/workflows/security.yml#L1) (OK) [synced]
  - `SCRIPT-022` [`.github/workflows/setup-labels.yml`](.github/workflows/setup-labels.yml#L1) (OK) [synced]
  - `SCRIPT-023` [`.github/workflows/src.yml`](.github/workflows/src.yml#L1) (OK) [synced]
  - `SCRIPT-024` [`.github/workflows/structure-validator.yml`](.github/workflows/structure-validator.yml#L1) (OK) [synced]
  - `SCRIPT-025` [`.github/workflows/sync-issues.yml`](.github/workflows/sync-issues.yml#L1) (OK) [synced]
  - `SCRIPT-026` [`.github/workflows/triage-agent.yml`](.github/workflows/triage-agent.yml#L1) (OK) [synced]
  - `SCRIPT-027` [`.github/workflows/update-protocol.yml`](.github/workflows/update-protocol.yml#L1) (OK) [synced]
  - `SCRIPT-028` [`.github/workflows/workflow-validator.yml`](.github/workflows/workflow-validator.yml#L1) (OK) [synced]


---


## REQ-004: CI/CD Minimo
- **Category:** Non-Functional
- **Priority:** Medium
- **Source:** workflows legacy
- **Files:** `.github/workflows/`
- **Commits:** [c3fdf83]
- **SRS Estado:** `drifted`
- **Última verificación:** 2026-07-09

### Descripcion
Los workflows CI/CD deben ser minimos y funcionales, reducidos a 5-6 esenciales.

### Traceabilidad: REQ-004
- **Estado:** SYNCED
- **Entries asociados:** 21
  - `FUNC-021` [`scripts/auto-issue-gaps.py`](scripts/auto-issue-gaps.py#L9) (OK) [synced]
  - `SCRIPT-024` [`.github/workflows/auto-assign.yml`](.github/workflows/auto-assign.yml#L1) (OK) [synced]
  - `SCRIPT-025` [`.github/workflows/auto-release.yml`](.github/workflows/auto-release.yml#L1) (OK) [synced]
  - `SCRIPT-026` [`.github/workflows/build-tools.yml`](.github/workflows/build-tools.yml#L1) (OK) [synced]
  - `SCRIPT-027` [`.github/workflows/ci-health.yml`](.github/workflows/ci-health.yml#L1) (OK) [synced]
  - `SCRIPT-028` [`.github/workflows/commit-atomicity.yml`](.github/workflows/commit-atomicity.yml#L1) (OK) [synced]
  - `SCRIPT-029` [`.github/workflows/e2e-testing.yml`](.github/workflows/e2e-testing.yml#L1) (OK) [synced]
  - `SCRIPT-030` [`.github/workflows/guardian-agent.yml`](.github/workflows/guardian-agent.yml#L1) (OK) [synced]
  - `SCRIPT-031` [`.github/workflows/harness-scan.yml`](.github/workflows/harness-scan.yml#L1) (OK) [synced]
  - `SCRIPT-032` [`.github/workflows/living-context.yml`](.github/workflows/living-context.yml#L1) (OK) [synced]
  - `SCRIPT-033` [`.github/workflows/protocol-propagation.yml`](.github/workflows/protocol-propagation.yml#L1) (OK) [synced]
  - `SCRIPT-034` [`.github/workflows/release.yml`](.github/workflows/release.yml#L1) (OK) [synced]
  - `SCRIPT-035` [`.github/workflows/security.yml`](.github/workflows/security.yml#L1) (OK) [synced]
  - `SCRIPT-036` [`.github/workflows/setup-labels.yml`](.github/workflows/setup-labels.yml#L1) (OK) [synced]
  - `SCRIPT-037` [`.github/workflows/src.yml`](.github/workflows/src.yml#L1) (OK) [synced]
  - `SCRIPT-038` [`.github/workflows/structure-validator.yml`](.github/workflows/structure-validator.yml#L1) (OK) [synced]
  - `SCRIPT-039` [`.github/workflows/sync-issues.yml`](.github/workflows/sync-issues.yml#L1) (OK) [synced]
  - `SCRIPT-040` [`.github/workflows/triage-agent.yml`](.github/workflows/triage-agent.yml#L1) (OK) [synced]
  - `SCRIPT-041` [`.github/workflows/update-protocol.yml`](.github/workflows/update-protocol.yml#L1) (OK) [synced]
  - `SCRIPT-042` [`.github/workflows/workflow-validator.yml`](.github/workflows/workflow-validator.yml#L1) (OK) [synced]
  - `SCRIPT-043` [`.github/workflows/_repo-config.yml`](.github/workflows/_repo-config.yml#L1) (OK) [synced]
### Criterios de Aceptacion
- Workflows legacy eliminados (src-generate, src-validate, xavier-sync)
- guardian-agent.yml para PR merge decisions
- src.yml combinado (generate + validate)

### Trazabilidad
- [ver workflows](.github/workflows/)

---

  - `SCRIPT-012` [`.github/workflows/build-tools.yml`](.github/workflows/build-tools.yml#L1) (OK) [synced]
  - `SCRIPT-013` [`.github/workflows/ci-health.yml`](.github/workflows/ci-health.yml#L1) (OK) [synced]
  - `SCRIPT-014` [`.github/workflows/commit-atomicity.yml`](.github/workflows/commit-atomicity.yml#L1) (OK) [synced]
  - `SCRIPT-015` [`.github/workflows/e2e-testing.yml`](.github/workflows/e2e-testing.yml#L1) (OK) [synced]
  - `SCRIPT-016` [`.github/workflows/guardian-agent.yml`](.github/workflows/guardian-agent.yml#L1) (OK) [synced]
  - `SCRIPT-017` [`.github/workflows/harness-scan.yml`](.github/workflows/harness-scan.yml#L1) (OK) [synced]
  - `SCRIPT-018` [`.github/workflows/living-context.yml`](.github/workflows/living-context.yml#L1) (OK) [synced]
  - `SCRIPT-019` [`.github/workflows/protocol-propagation.yml`](.github/workflows/protocol-propagation.yml#L1) (OK) [synced]
  - `SCRIPT-020` [`.github/workflows/release.yml`](.github/workflows/release.yml#L1) (OK) [synced]
  - `SCRIPT-021` [`.github/workflows/security.yml`](.github/workflows/security.yml#L1) (OK) [synced]
  - `SCRIPT-022` [`.github/workflows/setup-labels.yml`](.github/workflows/setup-labels.yml#L1) (OK) [synced]
  - `SCRIPT-023` [`.github/workflows/src.yml`](.github/workflows/src.yml#L1) (OK) [synced]
  - `SCRIPT-024` [`.github/workflows/structure-validator.yml`](.github/workflows/structure-validator.yml#L1) (OK) [synced]
  - `SCRIPT-025` [`.github/workflows/sync-issues.yml`](.github/workflows/sync-issues.yml#L1) (OK) [synced]
  - `SCRIPT-026` [`.github/workflows/triage-agent.yml`](.github/workflows/triage-agent.yml#L1) (OK) [synced]
  - `SCRIPT-027` [`.github/workflows/update-protocol.yml`](.github/workflows/update-protocol.yml#L1) (OK) [synced]
  - `SCRIPT-028` [`.github/workflows/workflow-validator.yml`](.github/workflows/workflow-validator.yml#L1) (OK) [synced]
  - `SCRIPT-029` [`.github/workflows/_repo-config.yml`](.github/workflows/_repo-config.yml#L1) (OK) [synced]

  - `FUNC-089` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L124) (OK) [synced]
  - `FUNC-090` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L143) (OK) [synced]
  - `FUNC-091` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L153) (OK) [synced]
  - `FUNC-092` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L160) (OK) [synced]
  - `FUNC-093` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L194) (OK) [synced]
  - `FUNC-094` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L212) (OK) [synced]
  - `FUNC-095` [`scripts/sync-to-xavier.py`](scripts/sync-to-xavier.py#L250) (OK) [synced]

- **Entries asociados:** 0

## REQ-005: Xavier como Unico Sistema de Memoria
- **Category:** Functional
- **Priority:** High
- **Source:** sync-to-xavier.py
- **Files:** `scripts/sync-to-xavier.py`, `.gitcore/xavier2-index.json`
- **Commits:** [aa96dfe], [c8d63cd]
- **SRS Estado:** `drifted`
- **Ultima verificación:** 2026-07-09

### Descripcion
Xavier (localhost:8006) debe ser el unico sistema de memoria. Cortex eliminado.

### Criterios de Aceptacion
- sync-to-xavier.py apunta a Xavier endpoint (8006)
- skills apuntan a Xavier
- Sin referencias a Cortex en el repo

### Trazabilidad
- [ver sync-to-xavier.py](scripts/sync-to-xavier.py)

---

### Traceabilidad: REQ-006
- **Estado:** SYNCED
- **Entries asociados:** 22
  - `FUNC-001` [`.gitcore/harness/orionhealth-scan.py`](.gitcore/harness/orionhealth-scan.py#L48) (OK) [synced]
  - `SCRIPT-004` [`.gitcore/harness/README.md`](.gitcore/harness/README.md#L1) (OK) [synced]
  - `SCRIPT-007` [`.gitcore/skills/trace-harness/SKILL.md`](.gitcore/skills/trace-harness/SKILL.md#L1) (OK) [synced]
  - `SCRIPT-008` [`.gitcore/skills/trace-harness/TEMPLATE.md`](.gitcore/skills/trace-harness/TEMPLATE.md#L1) (OK) [synced]
  - `FUNC-002` [`.gitcore/harness/orionhealth-scan.py`](.gitcore/harness/orionhealth-scan.py#L48) (OK) [synced]
  - `SCRIPT-012` [`.gitcore/harness/README.md`](.gitcore/harness/README.md#L1) (OK) [synced]
  - `SCRIPT-013` [`.gitcore/skills/trace-harness/SKILL.md`](.gitcore/skills/trace-harness/SKILL.md#L1) (OK) [synced]
  - `SCRIPT-014` [`.gitcore/skills/trace-harness/TEMPLATE.md`](.gitcore/skills/trace-harness/TEMPLATE.md#L1) (OK) [synced]
  - `FUNC-036` [`scripts/enlazar-srs.py`](scripts/enlazar-srs.py#L35) (OK) [synced]
  - `FUNC-037` [`scripts/enlazar-srs.py`](scripts/enlazar-srs.py#L167) (OK) [synced]
  - `FUNC-038` [`scripts/enlazar-srs.py`](scripts/enlazar-srs.py#L231) (OK) [synced]
  - `FUNC-039` [`scripts/enlazar-srs.py`](scripts/enlazar-srs.py#L240) (OK) [synced]
  - `FUNC-059` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L57) (OK) [synced]
  - `FUNC-060` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L63) (OK) [synced]
  - `FUNC-061` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L96) (OK) [synced]
  - `FUNC-062` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L110) (OK) [synced]
  - `FUNC-063` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L120) (OK) [synced]
  - `FUNC-064` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L135) (OK) [synced]
  - `FUNC-065` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L173) (OK) [synced]
  - `FUNC-066` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L201) (OK) [synced]
  - `FUNC-067` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L229) (OK) [synced]
  - `FUNC-068` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L251) (OK) [synced]
- **Estado:** DRIFTED
- **Entries asociados:** 11
  - `FUNC-001` [`.gitcore/harness/orionhealth-scan.py`](.gitcore/harness/orionhealth-scan.py#L48) (OK) [synced]
  - `FUNC-044` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L55) (OK) [drifted]
  - `FUNC-045` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L61) (OK) [drifted]
  - `FUNC-046` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L94) (OK) [drifted]
  - `FUNC-047` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L108) (OK) [drifted]
  - `FUNC-048` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L118) (OK) [drifted]
  - `FUNC-049` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L133) (OK) [drifted]
  - `FUNC-050` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L171) (OK) [drifted]
  - `FUNC-051` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L199) (OK) [drifted]
  - `FUNC-052` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L227) (OK) [drifted]
  - `FUNC-053` [`scripts/mapa-tecnico.py`](scripts/mapa-tecnico.py#L249) (OK) [drifted]


- **Entries asociados:** 0

## REQ-006: OrionHealth Harness — Evaluacion Automatica
- **Category:** Functional
- **Priority:** Medium
- **Source:** harness/
- **Files:** `.gitcore/harness/orionhealth-scan.py`, `.gitcore/harness/README.md`
- **Commits:** [c3fdf83], [2014ac7]
- **SRS Estado:** `synced`
- **Ultima verificación:** 2026-07-09

### Descripcion
El harness debe evaluar automaticamente cada feature contra 14 pasos de calidad y generar un score.

### Criterios de Aceptacion
- Scanner corre y produce scan-report.json
- features.details/ contiene desglose por feature
- Score general disponible en features.json

### Trazabilidad
- [ver scanner](.gitcore/harness/orionhealth-scan.py)

### Traceabilidad: REQ-006
- **Estado:** GHOST
- **Entries asociados:** 0
- [ver README](.gitcore/harness/README.md)

---

### Traceabilidad: REQ-007
- **Estado:** SYNCED
- **Entries asociados:** 1
  - `SCRIPT-003` [`.gitcore/SHELL-LESSONS.md`](.gitcore/SHELL-LESSONS.md#L1) (OK) [synced]

## REQ-007: Sandbox Execution Rules — Cross-Agent Compliance
- **Category:** Non-Functional
- **Priority:** High
- **Source:** SHELL-LESSONS.md, .cursorrules
- **Files:** `.cursorrules`, `.windsurfrules`, `.gitcore/SHELL-LESSONS.md`
- **Commits:** [72a205e], [e24d9d5], [c8d63cd]
- **SRS Estado:** `synced`
- **Ultima verificación:** 2026-07-09

### Descripcion
Todos los agentes deben cumplir las Sandbox Execution Rules para evitar el bug de PowerShell `$`.

### Criterios de Aceptacion
- .cursorrules contiene Sandbox Execution Rules
- SHELL-LESSONS.md documenta el bug y el fix
- Ningun script .ps1 tiene `` $_ `` sin escapar

### Traceabilidad: REQ-007
- **Estado:** GHOST
- **Entries asociados:** 0

### Trazabilidad
- [ver SHELL-LESSONS.md](.gitcore/SHELL-LESSONS.md)
- [ver .cursorrules](.cursorrules)
