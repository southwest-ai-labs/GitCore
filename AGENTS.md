# Git-Core Protocol v3.9.0 - Agent Configuration

## Prime Directive

Use GitHub Issues as long-term state and .gitcore/planning/tasks.json as session execution state.

## Canonical Files

| File | Purpose |
|------|---------|
| .gitcore/ARCHITECTURE.md | Non-negotiable architecture decisions |
| .gitcore/AGENT_INDEX.md | Role routing and context loading |
| .gitcore/features/ | Feature tracking descentralizado (1 JSON por feature) |
| .gitcore/planning/PLANNING.md | Scope, phases, long-form text (NO task tables) |
| .gitcore/planning/tasks.json | Active session tasks (Strict JSON structure) |

## Execution Loop

### Step 1: Health Check
```
gh issue list --assignee @me
pwsh .\scripts\test-integration.ps1
ls .gitcore/features/
cat .gitcore/planning/tasks.json
```
*Review Sandbox Execution Rules in `.cursorrules` before running PowerShell.*

### Step 2: Read Context
```
cat .gitcore/ARCHITECTURE.md
cat .gitcore/AGENT_INDEX.md
```

### Step 3: Execute
```
gh issue edit <id> --add-assignee @me
git checkout -b feat/issue-<id>
git add .
git commit -m "feat(scope): description (closes #<id>)"
git push -u origin feat/issue-<id>
gh pr create --fill
```

### Step 4: Update State
```
# Update tasks.json with progress
# Save decision to xavier
curl -X POST http://localhost:8006/memory/add -H "Authorization: Bearer ***" -H "Content-Type: application/json" -d '{"path":"decisions/gitcore/<date>","content":"decision text"}'
```

## Memory (xavier)
xavier (http://localhost:8006) is the central memory system for all SWAL agents.
Query at session start: /memory/search
Store after milestones: /memory/add

## Forbidden Files (Outside Canonical Planning Path)
- TODO.md, TASKS.md, BACKLOG.md, NOTES.md, STATUS.md, ROADMAP.md
- CHECKLIST.md, SUMMARY.md, REPORT.md, IMPLEMENTATION*.md

## Anti-Leak Gate (mandatory)

Every repo carries internal state (`.gitcore/planning/`, `chronicles/`, `waves/`,
`issues/`, `.hermes/`, `.atl/`). In a **public** repo that is a leak. One gate
enforces this and it is the ONLY place the rules live:

```sh
node scripts/swal-leak-gate.mjs --staged   # runs automatically via the pre-commit hook
node scripts/swal-leak-gate.mjs --all      # audit the whole tree
./scripts/harden-public-repo.sh --check    # is this public repo publishing internals?
```

- **Public repos MUST NOT track:** `.gitcore/{planning,chronicles,waves,sdd,issues}/`,
  `.hermes/`, `.atl/`, `.gestalt/`, `.jules/`, `AGENT_INDEX.md`, `ARCHITECTURE.md`,
  `SRC.md`, `PLANNING.md`, `TASK.md`, `tasks.json`, `.mcp.json`, and any
  strategy/economics document. Use `templates/public-repo.gitignore`.
- **Safe to publish:** `.gitcore/features.json`, `MANIFEST.json`, `.gitcore/docs/**`,
  `.gitcore/scripts/**`, `docs/SRS/**`, `docs/adr/**`, issue templates.
- Never reimplement the rules per repo. Edit the canonical gate; the historical
  `swal-husky-guard.mjs` and `check-strategy-leak.sh` are delegates, not authorities.
- Visibility: set `git config swal.repo-visibility public|private`. Unknown => public
  (fail-closed).
- Full reference: `PROTOCOL_REFERENCE.md` → "Anti-leak gate".

## Architecture First Rule
If issue text conflicts with .gitcore/ARCHITECTURE.md, architecture wins.

## Commit Standard
```
<type>(<scope>): <description> (closes #<issue>)
```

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
> - Antes de delegar: `xavier_search(tags=[skill]) -> skill_view(paths)`
> Ver skills `skill-registry` y `xavier-skill-indexer`.
<!-- SWAL-REGISTRY-END -->

<!-- SWAL-SDD-START -->
## SDD One-Page + SRS Mapping
> Spec efimero `.gitcore/sdd/specs/###-feat/onepage.md` referencia `REQ-xxx` durable de `docs/SRS/REQUIREMENTS.md` (IEEE 830 reduced). Drift detector `srs-src-drift-detector` mantiene traceabilidad. Docs humanos estables en `docs/`, specs AI en `.gitcore/sdd/` aislado.
<!-- SWAL-SDD-END -->


