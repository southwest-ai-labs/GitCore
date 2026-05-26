---
title: "Git-Core Protocol"
type: DOCUMENTATION
id: "doc-readme"
created: 2025-12-01
updated: 2026-04-21
project: Git-Core-Protocol
protocol_version: 3.6.0
---

# 🧠 Git-Core Protocol v3.6.0

> ⚠️ **GitCore is a PROTOCOL (workflow template), NOT a project.**
>
> GitCore es una convención de workflow que cualquier proyecto SWAL adopta. Se copia `.gitcore/` al proyecto y se personaliza.
>
> **Referencia canonical:** [`PROTOCOL_REFERENCE.md`](PROTOCOL_REFERENCE.md)

---

## SWAL Agent Stack

GitCore usa **OpenClaw como orquestador principal** y delega a agentes según el tipo de tarea:

| Agente | CLI | Uso | Prioridad |
|--------|-----|-----|-----------|
| **Jules** | GitHub Issues + `@jules-ai` | Bugs, features autonomous | 🔴 PRIMARY |
| **OpenCode** | `opencode run --model minimax/MiniMax-M2.7` | Heavy coding, refactors | 🔴 PRIMARY |
| **Claude Code** | `claude -p "..." --permission-mode bypassPermissions` | Engineering, reviews | 🟡 SECONDARY |
| **Gemini** | `gemini -p "..." -y` | Deep analysis, 1M+ context | 🟡 SECONDARY |

---

## Quick Start

```bash
# 1. Inicializar GitCore en un proyecto (vía script nativo)
cd mi-proyecto
pwsh ./scripts/init_project.ps1   # En Windows
bash ./scripts/init_project.sh    # En Unix/macOS

# 2. Leer contexto obligatorio
cat .gitcore/ARCHITECTURE.md
cat .gitcore/planning/TASK.md

# 3. Listar issues activos
gh issue list --limit 5

# 4. Empezar a trabajar
gh issue edit <id> --add-assignee "@me"
git checkout -b feat/issue-<id>
```

---

## SDLC Workflow (GitCore 3.6.0)

```
ISSUE CREADO
    ↓
[needs-src]    → @src-generator → SRC Requirements
    ↓
[update-src]   → @architect → SRC Approved
    ↓
IMPLEMENT      → Jules/OpenCode/Claude → Atomic commits
    ↓
[validate-src] → @protocol-validator → Validation Report
    ↓
PR → Guardian Agent → Auto-merge (70% threshold)
    ↓
DEPLOY
```

### Labels SDLC
| Label | Fase | Acción |
|-------|------|--------|
| `needs-src` | ANALYSIS | Generar SRC Requirements |
| `update-src` | DESIGN | Actualizar SRC |
| `validate-src` | TESTING | Validar código vs SRC |
| `src-approved` | DESIGN | SRC aprobado |

### SWAL Agent Labels
| Label | Agente | CLI |
|-------|--------|-----|
| `jules` | Jules | `gh issue edit #N --add-assignee @jules-ai` |
| `opencode` | OpenCode | `opencode run --model minimax/MiniMax-M2.7` |
| `gemini` | Gemini | `gemini -p "..." -y` |
| `claude` | Claude Code | `claude -p "..." --permission-mode bypassPermissions` |

---

## Directory Structure

```
.gitcore/
├── ARCHITECTURE.md        # Decisiones arquitectónicas (no negociables)
├── AGENT_INDEX.md         # Routing de agentes y contexto
├── features.json          # Estado de features del protocolo
├── planning/
│   ├── PLANNING.md        # Scope, fases, constraints
│   └── TASK.md           # Tareas activas (session-level)
├── SDLC_WORKFLOW.md      # Flujo SDLC completo
├── CORTEX_INTEGRATION.md # Sync a Cortex
└── cortex-config.json     # Config de Cortex

.github/
├── agents/               # Agentes para cada modelo
│   ├── protocol-codex.agent.md   # OpenCode/MiniMax
│   ├── protocol-claude.agent.md  # Claude Code
│   ├── protocol-gemini.agent.md  # Gemini CLI
│   └── architect.agent.md        # Arquitectura
├── instructions/          # Instrucciones por modelo
├── workflows/            # GitHub Actions
└── copilot-instructions.md  # Reglas IDE (legacy)

scripts/
├── gc-cortex-sync.py     # Sync SRC → Cortex
├── dispatcher-core.ps1   # Routing a agentes SWAL
├── guardian-core.ps1      # Auto-merge decision
└── bump-version.ps1      # Version bumping
```

---

## Standard Git & GitHub Integration

```bash
# Issues
gh issue list --limit 5
gh issue list --assignee "@me"

# Planning & Validation (vía scripts nativos)
pwsh ./scripts/detect-repo-config.ps1  # Escaneo de estructura y dependencias
pwsh ./scripts/test-integration.ps1     # Test de salud e integración general

# Reporte de PR
bash ./scripts/ai-report.sh

# Sincronización a Cortex
python scripts/gc-cortex-sync.py sync
pwsh scripts/dispatcher-core.ps1 -Strategy round-robin
```

---

## Features v3.6.0

- ✅ **SDLC Phase Enforcement** — ANALYSIS → DESIGN → IMPLEMENT → TEST
- ✅ **Cortex Decision Sync** — Log después de cada fase SDLC
- ✅ **SWAL Agent Routing** — Jules/OpenCode/Gemini/Claude
- ✅ **SRC Documentation** — DOCS/SRC con estructura IEEE 830
- ✅ **Guardian Auto-Merge** — 70% confidence threshold
- ✅ **Protocol Version Enforcement** — 3.6.0 consistente
- ✅ **Task Tracking (TASK.md)** — Tabla con issue/commit refs

---

## Cross-Repo Integration

GitCore se integra con el stack SWAL via **URL references** (no code import):

| Sistema | Ubicación | Integration |
|---------|-----------|-------------|
| **Cortex** | `http://localhost:8003` | `scripts/gc-cortex-sync.py` |
| **Gestalt Swarm** | `E:\scripts-python\gestalt-rust` | `sessions_spawn` + `swarm_bridge.py` |
| **Skills** | `C:\Users\belal\clawd\skills\` | URL references in skills |
| **OpenClaw** | Gateway local | Orchestrator principal |

---

## Forbidden Files (No crear fuera del canonical path)

❌ NUNCA crear:
- `TODO.md`, `TASKS.md`, `BACKLOG.md`
- `PLANNING.md`, `TASK.md` fuera de `.gitcore/planning/`
- `NOTES.md`, `SCRATCH.md`, `STATUS.md`

✅ SOLO usar:
- GitHub Issues para tracking
- `.gitcore/planning/TASK.md` para estado de sesión
- Commits atómicos con referencias a issues

---

## Version

**Protocol Version: 3.6.0** (2026-04-21)

Para actualizar versión:
```bash
pwsh scripts/bump-version.ps1 -Type minor  # 3.6.0 → 3.6.1
```

---

## Docs

- [`PROTOCOL_REFERENCE.md`](PROTOCOL_REFERENCE.md) — Especificación completa
- [`docs/PIPELINE_AUDIT.md`](docs/PIPELINE_AUDIT.md) — Auditoría de workflows
- [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md) — Plan de refactoring
- [`AGENTS.md`](AGENTS.md) — Configuración de agentes

---

*Git-Core Protocol — SWAL Pipeline — v3.6.0*
