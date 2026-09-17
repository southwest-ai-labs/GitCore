# GitCore Protocol Template v3.9.0

> Template repo for SWAL development workflow.  
> GitCore is a **PROTOCOL** — not a product app.  
> **Updated:** 2026-07-20 — JSON Task Management

## Core

| Path | Purpose |
|------|---------|
| `.gitcore/ARCHITECTURE.md` | Non-negotiable decisions |
| `.gitcore/features.json` | Feature tracking |
| `.gitcore/planning/` | PLANNING.md + TASK.md |
| `AGENTS.md` | Agent read order + rules |
| `SRC.md` | Source Code Reference (**mandatory, complete**) |
| `docs/SRS/` | Software Requirements Spec (**mandatory, 100% structure**) |
| Xavier MCP/HTTP | Persistent agent memory |

## Principles (v3.9)

1. **Issues** = long-term state (local `.github/issues` OK when GH Actions off)
2. **tasks.json** = session state
3. **git + gh** = primary interface
4. **Xavier** = memory (HTTP `:8006` and/or **MCP**)
5. **Commits** = conventional + issue refs
6. **Repos private by default** (SWAL, until explicitly public)
7. **GitHub Actions disabled by default** (workflows live in `.github/workflows.disabled/`)
8. **SRS + SRC always present and complete** (definition of done for protocol compliance)
9. **Pro features in apps** = active SWAL node — not Stripe (see monorepo `docs/SWAL/README.md`)

## Version

**3.9.0** (2026-07-20)

### Breaking / policy changes from 3.8

| Topic | 3.8 | 3.9 |
|-------|-----|-----|
| Planning | Markdown tables (TASK.md) | **tasks.json** for strict state |
| Topic | 3.7 | 3.8 |
|-------|-----|-----|
| Visibility | Mixed / adaptive CI | **Private default** |
| CI | Active workflows copied on install | **Workflows disabled**; optional re-enable |
| SRS | Optional post-read | **Mandatory 100% skeleton + fill** |
| SRC | Recommended | **Mandatory complete** |
| Xavier | HTTP curl examples | **HTTP + MCP** first-class |
| SWAL product rules | Not in protocol | **Linked** (node Pro, instance isolation) |

## Completeness gates (must be 100%)

### SRC.md complete when it has:

1. Overview / purpose of the repo  
2. Directory tree (real modules)  
3. Core components table  
4. Build / run / test commands  
5. Env vars (no secrets)  
6. Cross-links to `.gitcore/*`, `docs/SRS/*`, `AGENTS.md`  
7. Protocol version footer  

### docs/SRS/ complete when it has:

1. `index.md` — status table, doc list, synced ratio target  
2. `REQUIREMENTS.md` — REQ-IDs with acceptance criteria + file traces  
3. `ARCHITECTURE.md` — component map + non-functionals summary  
4. Optional: `NON-FUNCTIONAL.md`, `INTERFACES.md`, `DATABASE.md` if domain needs them  
5. Target: **synced ratio 100%** once drift tooling runs; until then `draft` is OK if every REQ has Files + Acceptance  

## Install / upgrade (local monorepo)

```powershell
# From monorepo root
pwsh .\GitCore\scripts\swal-sync-gitcore.ps1 -ProjectPath "E:\proyectosSWAL\shelf"
pwsh .\GitCore\scripts\swal-disable-workflows.ps1 -Root "E:\proyectosSWAL"
pwsh .\GitCore\scripts\swal-ensure-srs-src.ps1 -Root "E:\proyectosSWAL"
```

---

# Anti-leak gate (mandatory, v3.9.1)

The protocol creates internal state in EVERY repo (`.gitcore/planning/`, `chronicles/`,
`waves/`, `issues/`, `.hermes/`, `.atl/`). In a **public** repo that state is a leak.
One gate enforces this, and it is the only place the rules live:

```
scripts/swal-leak-gate.mjs      # visibility-aware; single source of truth
scripts/harden-public-repo.sh   # untrack internal state from a public repo
templates/public-repo.gitignore # fragment to append to a public repo
```

**Do not reimplement the rules per repo.** Historical duplicates
(`scripts/swal-husky-guard.mjs`, `apps/xavier/scripts/check-strategy-leak.sh`)
are now delegates or retired; divergent copies are how leaks slip through.

## Install (once per machine)

```sh
# Global hooks — applies to every repo that has not overridden core.hooksPath
ls ~/.git-hooks/pre-commit        # calls the gate with --staged
git config --global core.hooksPath ~/.git-hooks

# Or per repo, via the protocol installer
./scripts/hooks/install-hooks.sh
```

## Usage

```sh
node scripts/swal-leak-gate.mjs --staged   # pre-commit
node scripts/swal-leak-gate.mjs --push     # pre-push
node scripts/swal-leak-gate.mjs --all      # audit a whole tree (no changes)
node scripts/swal-leak-gate.mjs --all --json
./scripts/harden-public-repo.sh --check --repo <path>   # what is published?
./scripts/harden-public-repo.sh --apply --repo <path>   # untrack it (no commit)
```

Exit `0` clean, `1` violations (blocks), `2` gate misconfigured.

## Visibility

Resolved in order: `policy.visibility` → `SWAL_REPO_VISIBILITY` →
`git config swal.repo-visibility` → `gh repo view` → **fail-closed to `public`**.

Set it explicitly when working offline:

```sh
git config swal.repo-visibility public    # or private
```

## What it blocks

| Scope | Examples |
|---|---|
| Always | API keys, private keys, `.env` (not `.example`), SQLite journals |
| Public only | `.gitcore/{planning,chronicles,waves,sdd,issues}/`, `.hermes/`, `.atl/`, `.jules/`, `AGENT_INDEX.md`, `ARCHITECTURE.md`, `SRC.md`, plan/economics figures, PII paths and emails |

**Never published from a public repo:** `PLANNING.md`, `TASK.md`, `tasks.json`,
`tasks.schema.json` consumers, and any strategy/economics document.

**Safe to publish:** `.gitcore/features.json`, `MANIFEST.json`, `.gitcore/docs/**`,
`.gitcore/scripts/**`, `docs/SRS/**`, `docs/adr/**`, issue templates.

## Exceptions

Documented, never silent:

```json
// .gitcore/leak-policy.json
{
  "visibility": "public",
  "allow": ["docs/example.md:42"],
  "warn_only": ["legacy/**"]
}
```

## Recorded finding (2026-09-16)

Audit with `--all` across the public surface: **17 repos, 628 findings**
(internal planning, `.hermes/` state, wave bodies, PII paths, personal emails).
Remediation per repo: `harden-public-repo.sh --apply`, then commit, then purge
history if the material was already public and rotate any exposed secret.

