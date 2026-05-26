# GitCore Protocol Template

> **Template repo for SWAL autonomous development workflow.**
> 
> GitCore is NOT a project — it's a **PROTOCOL** that defines how to develop software using autonomous coding agents (Jules, OpenCode, Claude Code, etc.).

---

## What is GitCore?

GitCore is a **development workflow protocol** that any SWAL project adopts. It's not code — it's the convention layer that governs:

- How issues are created and tracked
- How agents (Jules, OpenCode, etc.) are triggered
- How commits follow conventional commits
- How CI/CD auto-releases work
- How skills and recipes are integrated from external repos
- How context memory (Cortex) is used
- How Gestalt Swarm is invoked for parallel execution

---

## Structure

```
.gitcore/                  # Core GitCore files
├── ARCHITECTURE.md         # Non-negotiable architecture decisions
├── AGENT_INDEX.md          # Role routing and context loading order
├── features.json           # Feature status and verification commands
├── CLI_CONFIG.md           # Service/tool usage matrix (Cortex, skills, recipes, swarm)
├── planning/
│   ├── PLANNING.md         # Scope, phases, constraints
│   └── TASK.md            # Active tasks (session-level, not long-term)
├── adr/                   # Architecture Decision Records
│   └── README.md          # ADR index
└── docs/
    ├── agent-docs/         # Agent-specific documentation
    └── PROTOCOL_REFERENCE.md # This file — canonical protocol docs

.github/
├── copilot-instructions.md # IDE-facing operational rules
└── workflows/              # CI/CD pipelines
```

---

## Adopting GitCore in a New Project

```bash
# Copy the GitCore template structure
cp -r /path/to/GitCore/.gitcore ./YOUR_PROJECT/
cp -r /path/to/GitCore/.github/copilot-instructions.md YOUR_PROJECT/.github/
```

Then customize:
1. Update `AGENT_INDEX.md` for project-specific roles
2. Update `features.json` with project's features
3. Update `planning/PLANNING.md` with project scope
4. Update `planning/TASK.md` with current active tasks

---

## Core Principles

1. **Issues = Long-term state** — GitHub Issues track everything
2. **TASK.md = Session state** — Current session work
3. **Agents = Autonomous** — Jules reads issues, executes, opens PRs
4. **Skills = External** — Loaded via raw GitHub URLs from `iberi22/swal-skills`
5. **Recipes = External** — Loaded via raw GitHub URLs from `iberi22/agents-flows-recipes`
6. **Memory = Centralized** — All decisions saved to Cortex (http://localhost:8003)
7. **Gestalt = Parallel** — Heavy tasks run via Gestalt Swarm (Rust/Tokio)
8. **Commits = Conventional** — `type(scope): description (closes #N)`

---

## Protocol Version

**Current:** 3.6.0  
**Updated:** 2026-04-17

---

*GitCore — The protocol that orchestrates agents, not the agents themselves.*
