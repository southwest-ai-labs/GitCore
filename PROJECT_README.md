# PROJECT_README.md

> **IMPORTANT:** Replace all `<!-- QUESTION: ... -->` blocks with actual answers from Bel.

## Overview

**GitCore** is the Git-Core Protocol - a living standard for AI-assisted development, now powered by Rust-native agents for 10-30x speedup. It provides a structured workflow where **Human ↔ AI Agent ↔ GitHub** communicate seamlessly via GitHub Issues as state.

## Problem Statement

AI coding assistants lose context, produce inconsistent commits, and don't follow team conventions. Git-Core Protocol enforces architectural consistency, atomic commits, and automated documentation.

## Target Users

- Software development teams using AI coding assistants
- Individual developers wanting structured AI workflows
- Organizations needing AI agent governance

## Tech Stack

| Component | Technology |
|-----------|------------|
| CLI / Core | Pure Git & GitHub CLI (`git`, `gh`) |
| Scripts | Bash + PowerShell (nativos) |
| CI/CD | GitHub Actions (adaptive) |
| Agents | Claude, Gemini, OpenCode, Jules |

## Architecture Overview

```
Git-Core Protocol
├── Git & GitHub CLI      → Core tools for repository state
├── Scripts               → Native PowerShell/Bash workflow shims
├── Agent Roles           → Context Injector (Software, Research, Security, etc.)
├── Adaptive Workflows     → Public/Private repo optimization
├── Evolution Protocol    → Self-improvement cycle
└── Federated Telemetry    → Anonymous usage metrics
```

## Key Modules

| Module | Purpose |
|--------|---------|
| `tools/git-core-cli/` | Rust CLI source |
| `scripts/` | Install and equip scripts |
| `.github/agents/` | Model-specific agent definitions |
| `docs/` | Full protocol documentation |
| `telemetry/` | Federated telemetry system |

## Quick Start

```bash
# Inicializar GitCore en tu proyecto
cd mi-proyecto
pwsh ./scripts/init_project.ps1   # Windows
bash ./scripts/init_project.sh    # Unix

# O instalar vía script remoto
curl -fsSL https://raw.githubusercontent.com/iberi22/Git-Core-Protocol/main/install.sh | bash
```

## Status

**Production Ready** - v3.6.0

## License

CC BY-NC-SA 4.0 (documentation) + custom for code

## Related Projects

| Project | Relationship |
|---------|-------------|
| gestalt-rust | Rust CLI implementing Git-Core |
| gestalt-cli | The CLI that uses Git-Core |

---

*Questions marked with `<!-- QUESTION: ... -->` need answers from Bel.*
