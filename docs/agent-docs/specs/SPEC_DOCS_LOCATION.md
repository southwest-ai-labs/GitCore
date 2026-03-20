---
title: "Documentation Location Protocol"
type: SPECIFICATION
id: "spec-docs-location"
created: 2026-03-20
updated: 2026-03-20
agent: system
model: minimax
summary: |
  All agent-generated documentation MUST be stored in .gitcore/ directory.
  This is a hard protocol rule to ensure clean repositories and proper agent coordination.
keywords: [gitcore, documentation, protocol, location]
tags: ["#protocol", "#documentation", "#gitcore"]
protocol_version: 1.0.0
project: Git-Core-Protocol
---

# 📁 Documentation Location Protocol v1.0

> **"All Agent Docs Go in .gitcore/"**

## Rule (HARD)

**ALL** agent-generated documentation files **MUST** be stored in the `.gitcore/` directory of the project root.

### Required Files (in .gitcore/)

| File | Purpose |
|------|---------|
| `SRC.md` | Source code reference - auto-generated |
| `ARCHITECTURE.md` | System architecture diagrams |
| `STATE.md` | Current project state |
| `TODO.md` | Prioritized task list |
| `CHANGELOG.md` | Release notes and changes |
| `AGENT_INDEX.md` | Agent directory and capabilities |

### Forbidden

❌ Documentation files in project root (except README.md, LICENSE.md)
❌ Documentation files in `docs/` directory (use `.gitcore/` instead)
❌ Scattered `.md` files in random locations

## Rationale

1. **Clean repositories** - Root stays clean for humans
2. **Agent coordination** - All agents know where to look
3. **Version control** - Single location for git tracking
4. **Portability** - Easy to backup/migrate agent memory

## Enforcement

This rule is enforced by:
- `gitcore-auto-maintainer.js` - Auto-migrates docs to .gitcore/
- `gitcore-monitor-v2.js` - Checks compliance
- ClawHub skills MUST follow this rule

## Migration

Existing documentation in wrong locations should be migrated to `.gitcore/`:

```bash
# If SRC.md exists in root but not in .gitcore/
mv SRC.md .gitcore/SRC.md

# If docs/ contains agent files
mv docs/*.md .gitcore/
```

---

*Protocol Rule: GitCore Auto-Maintainer V3+*
