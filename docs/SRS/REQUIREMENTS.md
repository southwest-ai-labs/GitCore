# Software Requirements Specification — GitCore Protocol v3.7.1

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
- [ver ARCHITECTURE.md](.gitcore/ARCHITECTURE.md#L22)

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

### Criterios de Aceptacion
- Workflows legacy eliminados (src-generate, src-validate, xavier-sync)
- guardian-agent.yml para PR merge decisions
- src.yml combinado (generate + validate)

### Trazabilidad
- [ver workflows](.github/workflows/)

---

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
- [ver README](.gitcore/harness/README.md)

---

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

### Trazabilidad
- [ver SHELL-LESSONS.md](.gitcore/SHELL-LESSONS.md)
- [ver .cursorrules](.cursorrules)
