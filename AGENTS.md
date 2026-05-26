---
title: "Git-Core Protocol - Agent Configuration"
type: CONFIGURATION
id: "config-agents"
created: 2025-12-01
updated: 2026-03-03
agent: copilot
model: minimax/MiniMax-M2.7
requested_by: system
summary: |
  Minimal operational profile for Git-Core v3.6.0.
  Uses .gitcore/planning for planning and task state, and standard git/gh for execution.
keywords: [agents, protocol, workflow, planning, task-management]
tags: ["#gitcore", "#protocol", "#v3.6.1", "#minimal"]
project: Git-Core-Protocol
protocol_version: 3.6.1
---

# Git-Core Protocol (Minimal Core)

## Prime Directive

Use GitHub Issues as long-term state and `.gitcore/planning/TASK.md` as session execution state.

## Canonical Files

| File | Purpose |
|------|---------|
| `.gitcore/ARCHITECTURE.md` | Non-negotiable architecture decisions |
| `.gitcore/AGENT_INDEX.md` | Role routing and context loading order |
| `.gitcore/features.json` | Feature status and verification commands |
| `.gitcore/CLI_CONFIG.md` | Service/tool usage matrix |
| `.gitcore/planning/PLANNING.md` | Scope, phases, constraints |
| `.gitcore/planning/TASK.md` | Active tasks, milestones, discovered work |
| `.github/copilot-instructions.md` | IDE-facing operational rules |

## Jules Agent Integration

When operating as the `Jules` agent, you MUST follow these initialization steps before proceeding with any assigned issue:

1. **Read context mandatory:** Execute `cat .gitcore/ARCHITECTURE.md` and `cat AGENTS.md`.
2. **Follow protocol:** You must strictly follow the Git-Core Protocol. Do NOT track state in `TODO.md` or any unauthorized file.
3. **Finish task correctly:** Execute the changes and ensure you run `bash ./scripts/ai-report.sh` before finishing the task.

## Mandatory Execution Loop

### Phase 0: Health Check

```bash
# Run validation tests
pwsh .\scripts\test-integration.ps1  # Windows
./scripts/test-adaptive-system.sh    # Unix

# List active issues
gh issue list --assignee "@me"

cat .gitcore/features.json
cat .gitcore/planning/PLANNING.md
cat .gitcore/planning/TASK.md
```

### Phase 1: Read Context

```bash
cat .gitcore/ARCHITECTURE.md
cat .gitcore/AGENT_INDEX.md
cat docs/agent-docs/RESEARCH_STACK_CONTEXT.md
```

### Phase 2: Execute

```bash
gh issue edit <id> --add-assignee "@me"
git checkout -b feat/issue-<id>
```

### Phase 3: Update State

```bash
git commit -m "feat(scope): short description (closes #<id>)"
gh pr create --fill
bash ./scripts/ai-report.sh
```

Additionally update `.gitcore/planning/TASK.md` with:

1. Task status transition.
2. Issue reference.
3. Commit hash for completed items.

## Planning & Task Management Contract

### Location Rule

Planning artifacts are only valid at:

- `.gitcore/planning/PLANNING.md`
- `.gitcore/planning/TASK.md`

### Content Rule

`PLANNING.md` must contain:

1. Scope and objectives.
2. Constraints and decisions.
3. Phases and success criteria.

`TASK.md` must contain:

1. Current phase and objective.
2. Active tasks table.
3. Milestones completed.
4. Technical debt.
5. Tasks discovered during execution.

### Update Rule

Before coding, read both planning files.
After meaningful progress, update `TASK.md`.

## Forbidden Files (Outside Canonical Planning Path)

Do not create task/state files outside `.gitcore/planning/`:

- `TODO.md`, `TASKS.md`, `BACKLOG.md`
- `PLANNING.md`, `TASK.md`, `ROADMAP.md`, `PROGRESS.md` (outside canonical path)
- `NOTES.md`, `SCRATCH.md`, `STATUS.md`, `CHECKLIST.md`
- `IMPLEMENTATION*.md`, `SUMMARY.md`, `REPORT.md`

## Allowed Documentation Policy

Allowed paths:

- `README*.md`, `AGENTS.md`, `CHANGELOG.md`, `LICENSE*`, `CONTRIBUTING*`
- `.gitcore/**/*.md`
- `.github/**/*.md`
- `docs/**/*.md`

Constraint: allowed files cannot replace issue or task tracking responsibilities.

## Service & Tool Priority

1. Primary: standard `git` and `gh` (GitHub CLI) for repository and task operations.
2. Secondary: custom utility scripts (`scripts/*.ps1`, `scripts/*.sh`) as helpers.

## Cross-Repo Integration (GitCore v3.6.0)

GitCore agents can invoke and orchestrate capabilities from OTHER SWAL repos WITHOUT importing them. Connections are via URL references, CLI commands, and HTTP API calls.


### Skills Integration

**Source:** `iberi22/swal-skills` (GitHub skills library)


Agents load skills from raw GitHub URLs. No local clone required.


```bash
# Fetch any skill via raw GitHub URL
curl https://raw.githubusercontent.com/iberi22/swal-skills/main/skills/<name>/SKILL.md
```


**Standard skill loading in agent context:**

1. Scan task for framework/tool match (e.g., `react`, `rust`, `python`)
2. Fetch skill file: `https://raw.githubusercontent.com/iberi22/swal-skills/main/skills/<matched>/SKILL.md`
3. Follow skill instructions for implementation
4. Report completion back to orchestrator

**Skill catalog:** `https://raw.githubusercontent.com/iberi22/swal-skills/main/_registry/manifest.yaml`

### Recipes Integration

**Source:** `iberi22/agents-flows-recipes` (POML agent recipes)


Agents use POML (Prompt Object Model Language) recipes for domain-specific workflows.


```bash
# Fetch a POML recipe
curl https://raw.githubusercontent.com/iberi22/agents-flows-recipes/main/poml/<department>/<recipe>.poml
```


**Available recipe departments:** `engineering/`, `marketing/`

**Recipe catalog:**

| Recipe | Role | Use Case |
|--------|------|----------|
| `ai-engineer` | AI Engineer | Architecture decisions, implementation planning |
| `frontend-developer` | Frontend | React/Vue/Angular development |
| `backend-architect` | Backend | API design, data modeling |
| `test-writer-fixer` | Test Engineer | Write and fix E2E/unit tests |
| `studio-coach` | Coach | Design review, UX feedback |

### Memory Integration (Cortex)


**Source:** `E:\scripts-python\cortex` | **URL:** `http://localhost:8003` | **Token:** `dev-token`


All SWAL agents store and retrieve context from Cortex.


**At session start â€” recall context:**
```bash
curl -X POST http://localhost:8003/memory/search \
  -H "Authorization: Bearer dev-token" \
  -H "Content-Type: application/json" \
  -d '{"query": "current project state", "maxResults": 5}'
```


**After decisions â€” persist context:**
```bash
curl -X POST http://localhost:8003/memory/add \
  -H "Authorization: Bearer dev-token" \
  -H "Content-Type: application/json" \
  -d '{"path": "decisions/<project>/<date>", "content": "<decision>", "tags": ["architecture"]}'
```


**Memory path conventions:**

```
projects/<project>/overview     â€” Project summary, status, key decisions
decisions/<project>/<date>      â€” Architectural decisions
bugs/<project>/<date>           â€” Bug investigations and fixes
context/<project>/active         â€” Current work context
company/swal/overview           â€” Company-level context
```

### Gestalt Swarm Integration

**Source:** `E:\scripts-python\gestalt-rust` | **Binary:** `target\release\gestalt_swarm.exe`


Gestalt Swarm launches N CLI agents in parallel. GitCore agents invoke it via `exec`.

```bash
# Invoke Gestalt Swarm from any GitCore workflow
cargo run --release -p gestalt_swarm -- --agents 4 --goal "<task>" --model MiniMax-Text-01
```


**Parameters:**

- `--agents N` â€” Number of parallel agents (default: 4, max: 8)
- `--goal "<task>"` â€” Task description for all agents
- `--model <name>` â€” Model name (default: MiniMax-Text-01)
- `--max-concurrency N` â€” Max concurrent LLM calls (default: 8)
- `--cwd <path>` â€” Working directory
- `--quiet, -q` â€” Reduce output verbosity

**GitCore-compatible invocation pattern:**
```bash
cd E:\scripts-python\gestalt-rust
gestalt_swarm_launch() {
    cargo run --release -p gestalt_swarm -- --agents $1 --goal "$2" --model $3
}
# Usage: gestalt_swarm_launch 4 "implement auth layer" MiniMax-M2.7
```


**After swarm execution â€” save results to Cortex:**
```bash
curl -X POST http://localhost:8003/memory/add \
  -H "Authorization: Bearer dev-token" \
  -H "Content-Type: application/json" \
  -d '{"path": "context/<project>/swarm-results", "content": "<aggregated results>", "tags": ["swarm", "parallel"]}'
```


### Orchestration Principle

> GitCore is the **central orchestration layer** that READS and INVOKES other repos' outputs. It does NOT import code from other repos. Each repo stays independent.

**Conventions for cross-repo interaction:**
1. **Skills** â†’ fetched via raw GitHub URLs at runtime
2. **Recipes** â†’ fetched via raw GitHub URLs at runtime
3. **Memory** â†’ HTTP API calls to Cortex (no code import)
4. **Gestalt Swarm** â†’ exec into local Rust binary (no code import)

## Architecture First Rule

If issue text conflicts with `.gitcore/ARCHITECTURE.md`, architecture wins.

## Commit Standard

```text
<type>(<scope>): <description> #<issue>

[optional body]

AI-Context: reference | reasoning
```

