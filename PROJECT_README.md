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
| CLI | Rust (`gc-cli`) |
| Scripts | Bash + PowerShell |
| CI/CD | GitHub Actions (adaptive) |
| Agents | Claude, Gemini, Grok, Copilot |

## Architecture Overview

```
Git-Core Protocol
├── gc CLI (Rust)         → Main CLI tool
├── Scripts               → PowerShell/Bash utilities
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
# Install CLI
cargo install git-core-cli
gc init

# Or use shell scripts
curl -fsSL https://raw.githubusercontent.com/iberi22/Git-Core-Protocol/main/install.sh | bash
```

## Status

**Production Ready** - v3.5.1

## License

CC BY-NC-SA 4.0 (documentation) + custom for code

## Related Projects

| Project | Relationship |
|---------|-------------|
| gestalt-rust | Rust CLI implementing Git-Core |
| gestalt-cli | The CLI that uses Git-Core |

---

*Questions marked with `<!-- QUESTION: ... -->` need answers from Bel.*
