# GitCore Protocol v4.0.0 — Lean Agent Contract

> **GitCore is a protocol harness** — not a product app.
> Unified CLI: `gitcore` (`bin/gitcore.mjs`). Memory: **Xavier** (`xavier` CLI / MCP).

## 1. Startup (Just-In-Time, Minimal Context)
1. Read this `AGENTS.md` (<120 lines).
2. Query memory once: `xavier search "<repo> <task>" -n 5` (or `mem_search` MCP).
3. Check actionable wave tasks (if any): `gitcore tasks ready`.
4. Read `.gitcore/ARCHITECTURE.md` only if touching core architecture.

## 2. Routing (SDD Híbrido)
- **Direct inline (1–3 trivial files):** Implement and verify directly. No `.gitcore/sdd/`.
- **Delegated (4+ files or parallel):** Use subagents with disjoint `file_island`s.
- **Optional SDD (high ambiguity):** Create 1-page spec in `.gitcore/sdd/specs/###-feat/onepage.md` linked to `REQ-xxx` if `docs/SRS/REQUIREMENTS.md` exists.

## 3. Anti-Leak Gate (Mandatory)
Every commit/push on public repos is guarded by `scripts/swal-leak-gate.mjs` via global hooks (`gitcore sync-hooks`).
- **Audit:** `gitcore audit --public`
- **Harden public repo:** `gitcore harden --repo <path> --visibility public --apply`
- **Never publish in public repos:** `.gitcore/{planning,chronicles,waves,sdd,issues}/`, `.gitcore/tasks.jsonl`, `.hermes/`, `.atl/`, `.gestalt/`, `.jules/`, `.xavier/`, `.mcp.json`, `*.db*`, `PLANNING.md`, `TASK.md`.
- **Safe to publish:** `.gitcore/features.json`, `.gitcore/features/`, `MANIFEST.json`, `docs/SRS/**`, `docs/adr/**`.

## 4. Verification & Commits
- Verify with real deterministic checks (`exit code 0`), never by agent self-report.
- Conventional commits: `<type>(<scope>): <description> (closes #<issue>)`.
- Save durable decisions to Xavier (`xavier add ...` or `memory_save` MCP).
