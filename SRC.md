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

*Document version: 3.6.0*
*Last updated: 2026-05-26*
*Part of GitCore Protocol*
