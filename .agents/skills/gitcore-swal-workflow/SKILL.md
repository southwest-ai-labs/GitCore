---
name: gitcore-swal-workflow
description: |-
  Protocolo central de orquestación SWAL: web-research → GitCore issues locales → Gestalt VFS → agentes paralelos → merge + verify.
  Extendido con soporte nativo de Hermes para delegación de agentes, cron jobs y workspaces.
version: 1.1.0
author: BELA
tags: [gitcore, protocol, orchestration, swal, workflow, hermes]
---

# GitCore SWAL Workflow — Orquestación Multi-Agente

## Arquitectura del Pipeline

```
FASE 0: PRE-WAVE
  ├── web-research (Brave Search + Tavily + subagentes)
  ├── xavier verify features (gitcore-auto-verify)
  └── Pre-Wave Validation Audit

FASE 1: DISEÑO DE OLA
  ├── Descomponer en N issues (recomendado: 15)
  ├── Árbol de dependencias (max 3 niveles de profundidad)
  ├── File islands: cada issue toca archivos DISJUNTOS
  └── Agent assignment: qué agente ejecuta cada issue

FASE 2: GENERACIÓN DE ISSUES LOCALES
  ├── Template GitCore → ~/.gitcore/issues/
  ├── features.json mapeado a cada issue
  └── Tree de dependencias en ISSUES_TREE.md

FASE 3: EJECUCIÓN VÍA AGENTES AUTÓNOMOS (SWAL)
  ├── Asíncrona Larga: Spawning en worktrees aislados (`hermes -w`)
  ├── Síncrona Corta: Delegación de tareas (`delegate_task`)
  ├── Background: Kanban + Cron (`hermes kanban`, `hermes cron`)
  └── Merge secuencial post-ejecución

FASE 4: VERIFICACIÓN
  ├── Validación de tests y lints (0 errores)
  ├── xavier verify features (gap post-ejecución)
  └── features.json actualizado
```

## Despliegue de Agentes: Hermes Delegate_Task vs Spawning Worktrees

El ecosistema SWAL aprovecha Hermes para manejar olas paralelizables con File Islands.
Es importante usar la herramienta adecuada según el tipo de issue:

### 1. Spawning Independiente (Para Tareas Largas y Aisladas)
Para misiones autónomas largas, usar git worktrees aislados previene conflictos en git:
```bash
# Terminal PTY interactivo vía tmux para un agente en Worktree
tmux new-session -d -s agente_frontend -x 120 -y 40 'hermes -w'
sleep 5 && tmux send-keys -t agente_frontend 'Implementa la UI aislada en src/frontend' Enter
```

### 2. Delegate Task (Para Subtareas Cortas Síncronas)
Para tareas en paralelo dentro de una sola sesión donde el contexto es compartido y el tiempo de vida es corto:
```python
# Utilizar delegate_task en el workflow
delegate_task(
  tasks=[
    {"goal": "Create data model for user", "context": "...", "toolsets": ["file", "terminal"]},
    {"goal": "Create validation schema", "context": "...", "toolsets": ["file", "terminal"]}
  ]
)
```

## Estructura Local de Issues (GitCore 3.8.0)

Cada proyecto debe tener su directorio `.gitcore/`:

```
<proyecto>/
├── .gitcore/
│   ├── features.json              # Source of truth (GitCore 3.8.0 format)
│   ├── implementation-score.json  # Per-project auto-verified real% score
│   ├── issues/                    # Issues locales en .md
│   ├── ISSUES_TREE.md             # Árbol de dependencias
│   ├── AGENT_MAP.md               # Qué agente hace qué issue
│   ├── planning/                  # Planificación (ADRs, wave designs, research)
│   └── templates/                 # Templates de issues
```

### Flujo de Ola (File Islands Disjuntos)

Las olas se basan en **File Islands**: issues en paralelo NO pueden compartir archivos. 

**Reglas de Árbol de Dependencias:**
- Max 3 niveles de profundidad desde raíz
- Issues en el mismo nivel SIN dependencias entre sí → paralelizables
- Issues en niveles diferentes → ejecución secuencial

## Agentes SWAL Activos

| Agente | CLI | Uso principal |
|--------|-----|---------------|
| **Hermes** | `agent` | Orquestar, investigar, sintetizar, sub-delegación |
| **Claude Code** | `claude -p` | Investigación profunda, implementación compleja |
| **Agy** | `agy --print` | Implementación, refactors, code review |
| **Kimi** | `kimi -p` | Planificar, diseñar, validar (NUNCA implementar) |
| **OpenCode** | `opencode run` | Implementación rápida (LOW), análisis (HIGH) |
| **Jules** | `jules new` | Async GitHub PRs (solo cloud) |

---
*Este protocolo reemplaza los workflows locales antiguos para enfocarse en ejecución en paralelo segura y basada en agentes autónomos nativos.*
