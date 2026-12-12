# GitCore Protocol v4.0.0 — Lean Agent Contract

> **GitCore is a protocol harness** — not a product app.
> Unified CLI: `gitcore` (`bin/gitcore.mjs`). Memory: **Xavier** (`xavier` CLI / MCP).

## 1. Startup (Just-In-Time, Minimal Context)
1. Read `../../AGENTS.md` (SWAL workspace root — single source of truth for delegation, 4-line slice contracts, 25-min hard cut, raw evidence, and adversarial review).
2. Read the repo's own `AGENTS.md` (<120 lines; repo-specific stack, commands, and worktree port/DB conventions only — never duplicate global protocol rules).
3. Query memory once: `xavier search "<repo> <task>" -n 5` (or `mem_search` MCP).
4. Check actionable wave tasks (if any): `gitcore tasks ready`.
5. Read `.gitcore/ARCHITECTURE.md` only if touching core architecture.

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

<!-- SWAL-ROUTING-START -->
## SWAL Routing Minimalista (SDD Hibrido F1)
> Antes de crear `.gitcore/sdd/` aplica routing organico (gentle-ai v2.3.0).
> - **Direct inline**: 1-3 files trivial -> inline sin delegar, sin SDD
> - **Delegated direct**: 4+ files o 2+ non-trivial -> delegate_task con Xavier skill search, sin SDD
> - **Optional SDD**: ambiguedad alta -> proponer SDD opcional, si SI crear `.gitcore/sdd/specs/###-feat/onepage.md` (1 pagina spec P1 + plan HOW minimo + tasks [P])
> Ver skill `sdd-hibrido` (`~/.hermes/skills/sdd-hibrido/references/routing.md`). `rm -rf .gitcore/sdd` limpia sin tocar features.json.
<!-- SWAL-ROUTING-END -->

<!-- SWAL-REGISTRY-START -->
## Skill Registry + Xavier Indexer (F1b)
> Skills viven FUERA de `.gitcore` (global `~/.hermes/skills` + proyecto `.skills/`). GitCore solo referencia via `.atl/skill-registry.md` + cache `.skill-registry.cache.json` y opcional `.gitcore/skill-registry.json`.
> - Refresh: `~/.hermes/scripts/skill-registry-refresh.sh --cwd <proyecto>`
> - Index: `~/.hermes/scripts/xavier-index-skills.sh --cwd <proyecto>` (Xavier tags [skill])
> - Antes de delegar: `mem_search` en Xavier para ubicar la skill y luego `skill_view` para leerla
> Ver skills `skill-registry` y `xavier-skill-indexer`.
<!-- SWAL-REGISTRY-END -->

<!-- SWAL-SDD-START -->
## SDD One-Page + SRS Mapping
> Spec efimero `.gitcore/sdd/specs/###-feat/onepage.md` referencia `REQ-xxx` durable de `docs/SRS/REQUIREMENTS.md` (IEEE 830 reduced). Drift detector `srs-src-drift-detector` mantiene traceabilidad. Docs humanos estables en `docs/`, specs AI en `.gitcore/sdd/` aislado.
<!-- SWAL-SDD-END -->
