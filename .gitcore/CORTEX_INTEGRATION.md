# GitCore + Cortex Integration

**Versión:** 2.0  
**Fecha:** 2026-03-13  
**Estado:** En Implementación

---

## Overview

This document describes the integration between GitCore Protocol and Cortex Memory System to centralize SRC documentation.

## Quick Links

- [Plan V2 (Detailed)](E:\scripts-python\cortex\docs\GITCORE_CORTEX_INTEGRATION_V2.md)
- [Architecture](#architecture)
- [Setup](#setup)
- [Usage](#usage)

---

## Architecture

```
GitCore Project
    │
    ├── gc src sync ──→ MCP ──→ Cortex Memory
    │
    │    ←─── Query ─────
    │
    └── Agents consult Cortex for context
```

## Components

| Component | Location | Description |
|-----------|----------|-------------|
| Sync Script | `scripts/gc-cortex-sync.py` | Syncs DOCS/SRC to Cortex |
| MCP Config | `.gitcore/cortex-config.json` | Cortex connection settings |
| Workflow | `.github/workflows/cortex-sync.yml` | CI automation |

---

## Setup

### 1. Configure Cortex Connection

Edit `.gitcore/cortex-config.json`:

```json
{
  "cortex": {
    "endpoint": "http://localhost:3000",
    "namespace": "gitcore",
    "auth_token": "your-token"
  },
  "projects": {
    "default": {
      "sync_on_commit": true,
      "sync_branches": ["main", "develop"]
    }
  }
}
```

### 2. Install Dependencies

```bash
pip install requests pydantic
```

---

## Usage

### Sync SRC to Cortex

```bash
# Sync current project
python scripts/gc-cortex-sync.py sync

# Sync specific project
python scripts/gc-cortex-sync.py sync --project manteniapp

# Query from Cortex
python scripts/gc-cortex-sync.py query --project manteniapp --query "authentication"
```

### Available Commands

| Command | Description |
|---------|-------------|
| `sync` | Sync DOCS/SRC to Cortex |
| `query` | Query Cortex for context |
| `status` | Show sync status |
| `init` | Initialize project for Cortex |

---

## CI Integration

The workflow `.github/workflows/cortex-sync.yml` runs automatically on:

- Push to main/develop
- Manual trigger

---

## For Agents

### Query Context

Agents can query Cortex for project context:

```
Use MCP tool: get_src_context(project_id="manteniapp", query="authentication")
```

### Available Tools

- `get_src_context` - Get context for a query
- `search_src_documents` - Search by keywords
- `get_module_spec` - Get module specification
- `list_project_src` - List all SRC documents

---

## Status

| Feature | Status |
|---------|--------|
| Configuration | ✅ Ready |
| Sync Script | 🔄 In Progress |
| MCP Tools | ⏳ Pending |
| CI Integration | ⏳ Pending |

---

*Last updated: 2026-03-13*
