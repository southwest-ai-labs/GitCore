---
title: "Git-Core Protocol"
type: DOCUMENTATION
id: "doc-readme"
created: 2025-12-01
updated: 2026-04-21
project: Git-Core-Protocol
protocol_version: 3.6.1
---

# ðŸ§  Git-Core Protocol v3.6.1

> âš ï¸ **GitCore is a PROTOCOL (workflow template), NOT a project.**
>
> GitCore es una convenciÃ³n de workflow que cualquier proyecto SWAL adopta. Se copia `.gitcore/` al proyecto y se personaliza.
>
> **Referencia canonical:** [`PROTOCOL_REFERENCE.md`](PROTOCOL_REFERENCE.md)

---

## SWAL Agent Stack

GitCore usa **OpenClaw como orquestador principal** y delega a agentes segÃºn el tipo de tarea:

| Agente | CLI | Uso | Prioridad |
|--------|-----|-----|-----------|
| **Jules** | GitHub Issues + `@jules-ai` | Bugs, features autonomous | ðŸ”´ PRIMARY |
| **OpenCode** | `opencode run --model minimax/MiniMax-M2.7` | Heavy coding, refactors | ðŸ”´ PRIMARY |
| **Claude Code** | `claude -p "..." --permission-mode bypassPermissions` | Engineering, reviews | ðŸŸ¡ SECONDARY |
| **Gemini** | `gemini -p "..." -y` | Deep analysis, 1M+ context | ðŸŸ¡ SECONDARY |

---

## Quick Start

```bash
# 1. Inicializar GitCore en un proyecto (vÃ­a script nativo)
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
    â†“
[needs-src]    â†’ @src-generator â†’ SRC Requirements
    â†“
[update-src]   â†’ @architect â†’ SRC Approved
    â†“
IMPLEMENT      â†’ Jules/OpenCode/Claude â†’ Atomic commits
    â†“
[validate-src] â†’ @protocol-validator â†’ Validation Report
    â†“
PR â†’ Guardian Agent â†’ Auto-merge (70% threshold)
    â†“
DEPLOY
```

### Labels SDLC
| Label | Fase | AcciÃ³n |
|-------|------|--------|
| `needs-src` | ANALYSIS | Generar SRC Requirements |
| `update-src` | DESIGN | Actualizar SRC |
| `validate-src` | TESTING | Validar cÃ³digo vs SRC |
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
â”œâ”€â”€ ARCHITECTURE.md        # Decisiones arquitectÃ³nicas (no negociables)
â”œâ”€â”€ AGENT_INDEX.md         # Routing de agentes y contexto
â”œâ”€â”€ features.json          # Estado de features del protocolo
â”œâ”€â”€ planning/
â”‚   â”œâ”€â”€ PLANNING.md        # Scope, fases, constraints
â”‚   â””â”€â”€ TASK.md           # Tareas activas (session-level)
â”œâ”€â”€ SDLC_WORKFLOW.md      # Flujo SDLC completo
â”œâ”€â”€ CORTEX_INTEGRATION.md # Sync a Cortex
â””â”€â”€ cortex-config.json     # Config de Cortex

.github/
â”œâ”€â”€ agents/               # Agentes para cada modelo
â”‚   â”œâ”€â”€ protocol-codex.agent.md   # OpenCode/MiniMax
â”‚   â”œâ”€â”€ protocol-claude.agent.md  # Claude Code
â”‚   â”œâ”€â”€ protocol-gemini.agent.md  # Gemini CLI
â”‚   â””â”€â”€ architect.agent.md        # Arquitectura
â”œâ”€â”€ instructions/          # Instrucciones por modelo
â”œâ”€â”€ workflows/            # GitHub Actions
â””â”€â”€ copilot-instructions.md  # Reglas IDE (legacy)

scripts/
â”œâ”€â”€ gc-cortex-sync.py     # Sync SRC â†’ Cortex
â”œâ”€â”€ dispatcher-core.ps1   # Routing a agentes SWAL
â”œâ”€â”€ guardian-core.ps1      # Auto-merge decision
â””â”€â”€ bump-version.ps1      # Version bumping
```

---

## Standard Git & GitHub Integration

```bash
# Issues
gh issue list --limit 5
gh issue list --assignee "@me"

# Planning & Validation (vÃ­a scripts nativos)
pwsh ./scripts/detect-repo-config.ps1  # Escaneo de estructura y dependencias
pwsh ./scripts/test-integration.ps1     # Test de salud e integraciÃ³n general

# Reporte de PR
bash ./scripts/ai-report.sh

# SincronizaciÃ³n a Cortex
python scripts/gc-cortex-sync.py sync
pwsh scripts/dispatcher-core.ps1 -Strategy round-robin
```

---

## Features v3.6.0

- âœ… **SDLC Phase Enforcement** â€” ANALYSIS â†’ DESIGN â†’ IMPLEMENT â†’ TEST
- âœ… **Cortex Decision Sync** â€” Log despuÃ©s de cada fase SDLC
- âœ… **SWAL Agent Routing** â€” Jules/OpenCode/Gemini/Claude
- âœ… **SRC Documentation** â€” DOCS/SRC con estructura IEEE 830
- âœ… **Guardian Auto-Merge** â€” 70% confidence threshold
- âœ… **Protocol Version Enforcement** â€” 3.6.0 consistente
- âœ… **Task Tracking (TASK.md)** â€” Tabla con issue/commit refs

---

## Cross-Repo Integration

GitCore se integra con el stack SWAL via **URL references** (no code import):

| Sistema | UbicaciÃ³n | Integration |
|---------|-----------|-------------|
| **Cortex** | `http://localhost:8003` | `scripts/gc-cortex-sync.py` |
| **Gestalt Swarm** | `E:\scripts-python\gestalt-rust` | `sessions_spawn` + `swarm_bridge.py` |
| **Skills** | `C:\Users\belal\clawd\skills\` | URL references in skills |
| **OpenClaw** | Gateway local | Orchestrator principal |

---

## Forbidden Files (No crear fuera del canonical path)

âŒ NUNCA crear:
- `TODO.md`, `TASKS.md`, `BACKLOG.md`
- `PLANNING.md`, `TASK.md` fuera de `.gitcore/planning/`
- `NOTES.md`, `SCRATCH.md`, `STATUS.md`

âœ… SOLO usar:
- GitHub Issues para tracking
- `.gitcore/planning/TASK.md` para estado de sesiÃ³n
- Commits atÃ³micos con referencias a issues

---

## Version

**Protocol Version: 3.6.1** (2026-04-21)

Para actualizar versiÃ³n:
```bash
pwsh scripts/bump-version.ps1 -Type minor  # 3.6.0 â†’ 3.6.1
```

---

## Docs

- [`PROTOCOL_REFERENCE.md`](PROTOCOL_REFERENCE.md) â€” EspecificaciÃ³n completa
- [`docs/PIPELINE_AUDIT.md`](docs/PIPELINE_AUDIT.md) â€” AuditorÃ­a de workflows
- [`docs/REFACTOR_PLAN.md`](docs/REFACTOR_PLAN.md) â€” Plan de refactoring
- [`AGENTS.md`](AGENTS.md) â€” ConfiguraciÃ³n de agentes

---

*Git-Core Protocol â€” SWAL Pipeline â€” v3.6.0*
