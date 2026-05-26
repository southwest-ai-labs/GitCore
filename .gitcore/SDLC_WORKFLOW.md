# SDLC Workflow - GitCore Protocol

**Versión:** 1.0  
**Fecha:** 2026-03-13

---

## 1. Visión General

Este documento define el flujo de trabajo SDLC (Software Development Life Cycle) automatizado dentro del protocolo GitCore, integrando el sistema SRC para documentación y validación.

---

## 2. Flujo SDLC Completo

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           SDLC AUTOMATIZADO                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐             │
│  │ ANALISIS│ -> │ DISEÑO  │ -> │ IMPLEM  │ -> │ TESTING │             │
│  └────┬────┘    └────┬────┘    └────┬────┘    └────┬────┘             │
│       │              │              │              │                    │
│       v              v              v              v                    │
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐             │
│  │  ISSUE  │    │   SRC   │    │  CODE   │    │VALIDATE│             │
│  │ created │    │GENERATED│    │COMMITTED│    │   PR   │             │
│  └────┬────┘    └────┬────┘    └────┬────┘    └────┬────┘             │
│       │              │              │              │                    │
│       └──────────────┴──────────────┴──────────────┘                    │
│                              │                                          │
│                              v                                          │
│                    ┌─────────────────┐                                 │
│                    │   DEPLOY/MERGE  │                                 │
│                    └─────────────────┘                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Fases Detalladas

### Fase 1: Análisis (Issue → SRC)

| Step | Acción | Responsable | Output |
|------|--------|-------------|--------|
| 1.1 | Crear issue con `needs-src` | Human/Agent | Issue creado |
| 1.2 | @router detecta label | @router | Issue rutado |
| 1.3 | @src-generator analiza código | @src-generator | SRC Requirements |
| 1.4 | @architect revisa arquitectura | @architect | Approved SRC |

**Scripts de escaneo:**
```bash
pwsh ./scripts/detect-repo-config.ps1  # Windows
bash ./scripts/detect-repo-config.sh   # Unix
```

### Fase 2: Diseño (SRC → Plan)

| Step | Acción | Responsable | Output |
|------|--------|-------------|--------|
| 2.1 | Definir requisitos funcionales | @src-generator | REQUIREMENTS.md |
| 2.2 | Definir requisitos no funcionales | @src-generator | NON-FUNCTIONAL.md |
| 2.3 | Diseñar interfaces | @src-generator | INTERFACES.md |
| 2.4 | Aprobar diseño | @architect | ARCHITECTURE.md |

### Fase 3: Implementación (Plan → Código)

| Step | Acción | Responsable | Output |
|------|--------|-------------|--------|
| 3.1 | Crear tareas en TASK.md | @protocol-codex | TASK.md actualizado |
| 3.2 | Implementar features | @protocol-codex | Código |
| 3.3 | Actualizar estado requirements | @protocol-codex | REQUIREMENTS.md |
| 3.4 | Commit con referencia SRC | @protocol-codex | Commit con #SRC-ID |

**Convenciones de commit:**
```
feat: implement SRC-FUN-001 - authentication
     └─ referencia al requisito
```

### Fase 4: Testing (Código → Validación)

| Step | Acción | Responsable | Output |
|------|--------|-------------|--------|
| 4.1 | Validar vs SRC | @protocol-validator | Report de gaps |
| 4.2 | Ejecutar tests | CI/CD | Test results |
| 4.3 | Code review | @protocol-claude | Review comments |
| 4.4 | Aprobar PR | @architect | PR approved |

**Chequeos de Salud:**
```bash
pwsh ./scripts/test-integration.ps1
```

### Fase 5: Deploy

| Step | Acción | Responsable | Output |
|------|--------|-------------|--------|
| 5.1 | Merge a main | CI/CD | Código mergeado |
| 5.2 | Deploy | CI/CD | Producción |
| 5.3 | Actualizar CHANGELOG | @protocol-codex | CHANGELOG.md |
| 5.4 | Cerrar issues relacionados | Bot | Issues cerrados |

---

## 4. GitHub Issues Integration

### Labels

| Label | Uso |
|-------|-----|
| `needs-src` | Requiere generación SRC |
| `update-src` | Actualización SRC |
| `validate-src` | Validación SRC |
| `src-approved` | SRC aprobado |
| `sdlc` | Issue de ciclo completo |

### Issue Templates

```markdown
## Requirement
[SRC-FUN-XXX]

## Description
...

## Acceptance Criteria
- [ ] Criterio 1
- [ ] Criterio 2

## Linked Requirements
- SRC-FUN-001
- SRC-NF-001
```

---

## 5. Estados de Requirements

```
draft → review → approved → implemented → validated
  ↓        ↓          ↓            ↓            ↓
Borrador  Revision  Por hacer    Done         Testing OK
```

---

## 6. Workflows Automatizados

### src-generate.yml
```yaml
on:
  workflow_dispatch:
  push:
    branches: [main]
jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Generate SRC
        run: |
          mkdir -p DOCS/SRC
          echo "# REQUIREMENTS" > DOCS/SRC/REQUIREMENTS.md
      - name: Create PR
        run: gh pr create --title "docs: update SRC" --body "Automated SRC update"
```

### src-validate.yml
```yaml
on:
  pull_request:
    paths: ['src/**', '**.ts', '**.js', '**.py']
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Validate vs SRC
        run: echo "SRC Validation skipped (using test suite instead)"
```

---

## 7. Validación Automática

### Pre-commit Hook
```bash
#!/bin/bash
# Validar atomización y consistencia de commits
bash ./scripts/git-atomize.sh --check
```

### CI Pipeline
```yaml
- name: Protocol Consistency Validation
  run: pwsh -File ./scripts/test-integration.ps1
  continue-on-error: false
```

---

## 8. Métricas SDLC

| Métrica | Descripción | Target |
|---------|-------------|--------|
| SRC Coverage | % de código documentado | > 90% |
| Validation Pass Rate | % de PRs que pasan validación | > 95% |
| Time to Deploy | Tiempo desde issue a deploy | < 24h |
| Requirement Stability | % requisitos que no cambian | > 80% |

---

*Flujo SDLC para GitCore Protocol*
