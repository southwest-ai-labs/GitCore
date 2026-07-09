---
title: "Agent Index"
type: INDEX
project: Git-Core-Protocol
protocol_version: 3.7.0
updated: 2026-07-08
---

# Agent Index (Minimal v3.7.0)

## Routing

| Agent | Role | Trigger |
|-------|------|---------|
| @architect | Architecture decisions | architecture label |
| @protocol-codex | Implementation | default coding |
| @protocol-claude | Reviews and complex engineering | complex label |
| @protocol-gemini | Large-context analysis | analysis label |

## Context Load Order

`ash
cat .gitcore/ARCHITECTURE.md
cat .gitcore/features.json
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md
`

## Git Workflow

`ash
gh issue view <issue-id>
git checkout -b feat/issue-<id>
git commit -m "type(scope): description (closes #<id>)"
git push -u origin <branch>
gh pr create --fill
`

## xavier Memory

All agents query and store context in xavier (localhost:8006).

`ash
curl -s -X POST http://localhost:8006/memory/search -H "Authorization: Bearer 8ae8b432a2f42cffcdf26838d9646ab429ca6582f593af66bd42e61dab6991f7" -H "Content-Type: application/json" -d '{"query": "project context"}'
curl -s -X POST http://localhost:8006/memory/add -H "Authorization: Bearer 8ae8b432a2f42cffcdf26838d9646ab429ca6582f593af66bd42e61dab6991f7" -H "Content-Type: application/json" -d '{"path": "decisions/<project>/<date>", "content": "decision text"}'
`
"@ | Set-Content -Path "E:\scripts-python\GitCore\.gitcore\AGENT_INDEX.md" -Encoding UTF8

# ======================================================================
# 4. Eliminar docs obsoletos de .gitcore/
# ======================================================================
 = @(
    "XAVIER_INTEGRATION.md",
    "CLI_CONFIG.md",
    "SRC_CONFIG.md",
    "SDLC_WORKFLOW.md",
    "xavier-config.json",
    "STATE.md",
    "TODO.md",
    "CONTEXT_LOG.md",
    "STRUCTURE.md"
)

foreach ( in ) {
     = "E:\scripts-python\GitCore\.gitcore\"
    if (Test-Path ) {
        Remove-Item  -Force
        Write-Output "  DELETED: .gitcore/"
    } else {
        Write-Output "  NOT FOUND: .gitcore/"
    }
}

# ======================================================================
# 5. PROJECT_README.md - Simplificado
# ======================================================================
@"
# Git-Core Protocol

> Protocolo de workflow para desarrollo asistido por IA.
> Template que cualquier proyecto SWAL adopta.

## Quick Start

`ash
cd mi-proyecto
pwsh ./scripts/init_project.ps1
`

## Core

- **git** + **gh** CLI: unica interfaz operativa
- **xavier** (localhost:8006): memoria central
- **SCRIPTS**: PowerShell/Bash para orquestacion
- **CI/CD**: GitHub Actions minimos

## Directorios

| Path | Contenido |
|------|-----------|
| .gitcore/ | Protocolo (ARCHITECTURE, features, planning) |
| .github/workflows/ | CI/CD pipelines |
| .github/agents/ | Definiciones de agentes |
| scripts/ | Scripts de orquestacion |
| docs/ | Documentacion del protocolo |

## Version

**v3.7.0** (2026-07-08)
