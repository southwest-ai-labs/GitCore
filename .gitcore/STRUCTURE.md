# 📋 GitCore Protocol — Repo Structure Standards

This document defines how files should be organized in Xavier and all SWAL repos following the Git-Core Protocol (v3.6.x).

## Root Directory — What Belongs Here

### ✅ ALWAYS in root
These are industry-standard files that AI agents (Cursor, Claude Code, Copilot, OpenClaw) expect at the project root:

| File | Purpose |
|------|---------|
| `AGENTS.md` | **AI agent instructions** — the standard entrypoint for coding agents (Cursor, Claude Code, GitHub Copilot, OpenClaw). Defines project rules, conventions, build commands. |
| `SOUL.md` | Agent personality/identity — who the agent is while working on this project |
| `USER.md` | User/human context — who the human is and their preferences |
| `README.md` | Human-readable project overview |
| `CHANGELOG.md` | Release history |
| `CONTRIBUTING.md` | How to contribute |
| `LICENSE` | License file |
| `SECURITY.md` | Security policy |
| `CODE_OF_CONDUCT.md` | Code of conduct |
| `Cargo.toml` / `package.json` | Language-level project config |
| `.gitignore` | Git exclusion rules |
| `.git-core-protocol-version` | Protocol version marker |
| `.github/` | GitHub-specific config (workflows, issue templates, copilot-instructions.md) |
| `.cursor/rules/` | Cursor AI rules (if using Cursor) |
| `.claude/` | Claude Code config (if using Claude Code) |

### ✅ OK in root (optional)
| File | Purpose |
|------|---------|
| `Dockerfile` | Container build |
| `docker-compose.yml` | Multi-container setup |
| `.env.example` | Environment template |
| `Makefile` / `Justfile` | Build automation |
| `install.ps1` / `build-local.ps1` | Platform-specific scripts |

### ❌ NEVER in root — Move These Files
| File | Correct Location |
|------|-----------------|
| Temp scripts (`fix_*.py`, `fix_*.cjs`) | `scripts/` or delete after use |
| Issue templates | `.github/ISSUE_TEMPLATE/` |
| Build artifacts (`build-errors-*.txt`) | Delete or gitignore |
| Runtime databases (`*.db`, `vec-store.sqlite3*`) | `.xavier/` (gitignored via `.xavier/` rule) |
| ZIP archives, binary blobs | `backup/` or delete |
| Task/TODO files (`TASK_STATE.md`, `TODO.md`, `PLAN.md`) | `.gitcore/planning/` |
| Architecture/spec docs | `docs/` |
| Analysis scripts | `scripts/analysis/` |

## Agent File Convention (Industry Standard)

The placement of `AGENTS.md`, `SOUL.md`, and `USER.md` at the **project root** follows the industry-wide convention:

- **Cursor**: `.cursorrules` / `.cursor/rules/*.mdc` at root
- **Claude Code**: `CLAUDE.md` at root
- **GitHub Copilot**: `.github/copilot-instructions.md`
- **OpenClaw**: workspace files at `~/.openclaw/workspace/` (agent's own workspace)

For SWAL repos, we keep **`AGENTS.md`, `SOUL.md`, `USER.md` at root** as the master source for AI agents working on the repo. These are tracked in git (not gitignored) so all contributors benefit from them.

### Agent configs that DO go in `.gitcore/`
- `ARCHITECTURE.md` — non-negotiable architecture rules
- `STATE.md` — project state tracking
- `planning/*` — task planning files
- `rules/*` — sub-directives (e.g., `XAVIER_AGENT_RULES.md`)
- Features, SDK references, internal docs

## Enforcement

1. Before creating a file at root, check this table
2. Temp files must be cleaned up before PR
3. `.gitignore` must be UTF-8 without BOM (corrupted encoding = broken ignores)
4. CI runs validate no unexpected files at root
