# SRC - Source Code Reference

## Overview

This document provides a comprehensive reference to the GitCore Protocol structure.

---

## Directory Structure

```
GitCore/
├── .github/       # Workflows, issue templates, and agent definitions
│   ├── agents/    # Model-specific agent context files
│   └── workflows/ # CI/CD and automation actions
├── .gitcore/      # Protocol metadata, features, planning, and state
│   └── planning/  # PLANNING.md and TASK.md contracts
├── docs/          # Protocol documentation and guides
├── scripts/       # Shell scripts (PowerShell & Bash) for automation
├── templates/     # Project bootstrap templates
├── tests/         # Integration and sanity test suites
└── README.md      # Protocol overview and quick start guide
```

---

## Core Components

### .gitcore/
**Purpose:** Stores configuration and execution state. The `planning/` directory contains `PLANNING.md` and `TASK.md`, which serve as the single source of truth for session tracking.

### .github/agents/
**Purpose:** Model-specific guidelines that gear LLMs (Gemini, Claude, OpenCode, Jules) into GitCore-compliant behaviors.

### scripts/
**Purpose:** Automation shims written natively in PowerShell (`.ps1`) and Bash (`.sh`) to synchronize issues, analyze repository state, and generate reports.

### tests/
**Purpose:** Local suite to validate the integrity of protocol metadata, paths, and version compliance across files.

---

## How to Verify Protocol Health

Since GitCore is a template protocol, there is no build/compilation step. Validation is performed directly via integration scripts:

```bash
# On Windows
pwsh .\scripts\test-integration.ps1

# On Unix/macOS
bash ./scripts/test-adaptive-system.sh
```

---

## Cross-References

This document is part of the GitCore documentation ecosystem. All files share cross-references for traceability.

| Documento | Ruta | Propósito |
|-----------|------|-----------|
| PLANNING.md | `.gitcore/planning/PLANNING.md` | Visión, tech stack, constraints, prioridades Q3 |
| TASK.md | `.gitcore/planning/TASK.md` | Sesión activa, progreso, deuda técnica |
| features.json | `.gitcore/features.json` | Feature tracking (5 features) |
| features.details/ | `.gitcore/features.details/` | Desglose por feature con scores |
| AGENTS.md | `AGENTS.md` | Reglas de agente, orden de lectura |
| .cursorrules | `.cursorrules` | Sandbox Execution Rules (Cursor) |
| .windsurfrules | `.windsurfrules` | Sandbox Execution Rules (Windsurf) |
| docs/SRS/index.md | `docs/SRS/index.md` | Índice SRS |
| docs/SRS/REQUIREMENTS.md | `docs/SRS/REQUIREMENTS.md` | 7 REQ-IDs con trazabilidad |
| docs/SRS/ARCHITECTURE.md | `docs/SRS/ARCHITECTURE.md` | Mapeo arquitectónico |
| Xavier | `http://localhost:8006` | Memoria persistente, decisiones |

---

## SWAL private era (3.8)

| Concern | Location |
|---------|----------|
| Policy | `docs/SWAL_PRIVATE_ERA.md` |
| Templates SRS/SRC | `templates/SRS/*`, `templates/SRC.md.template` |
| Disable workflows | `scripts/swal-disable-workflows.ps1` |
| Sync into projects | `scripts/swal-sync-gitcore.ps1` |
| Ensure SRS/SRC | `scripts/swal-ensure-srs-src.ps1` |
| Set GH private | `scripts/swal-set-repos-private.ps1` |

Workflows for this protocol repo live under `.github/workflows.disabled/` (not executed).

---

*Document version: 3.8.0*
*Last updated: 2026-07-17*
*Part of GitCore Protocol*
