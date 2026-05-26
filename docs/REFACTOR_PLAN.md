# GitCore Protocol — Refactor Plan

> **Audit Date:** 2026-04-21  
> **Auditor:** SWAL Subagent (GitCore Admin Audit)  
> **Context:** Skill at `C:\Users\belal\clawd\skills\gitcore-admin\SKILL.md` claims protocol `3.6.0`, but the actual repo files are inconsistent. Bel requested full audit of deprecated/VS Code logic and agent routing updates.

---

## Section A: Deprecated Files to Delete

### A1: Entirely Deprecated Files

| File | Reason for Deletion | Effort |
|------|---------------------|--------|
| `.github/copilot-instructions.md` | Renamed to `AGENTS.md` + `.gitcore/AGENT_INDEX.md`. The file name itself references deprecated tooling (GitHub Copilot). Still referenced in `AGENTS.md` canonical-files table — that reference must be updated or the file removed. | LOW — delete + update AGENTS.md |
| `.github/agents/protocol-grok.agent.md` | Grok (xAI) is not part of SWAL's active agent stack. No integration found in TOOLS.md, AGENTS.md, or CLI_CONFIG.md. The `fallback-system.instructions.md` also references Grok as a non-standard model. | LOW — delete the file and remove Grok handoff from router.agent.md |
| `.github/agents/quick.agent.md` | References `Claude Haiku 4.5` — a model that is no longer current. The "quick" role should be replaced by OpenCode/MiniMax-M2.7 with a `--fast` flag or a dedicated lightweight prompt. | MEDIUM — merge into OpenCode routing |
| `.vscode/settings.json` | Contains only a GitHub Copilot welcome message setting and basic editor config. No real value. The Copilot setting is for the deprecated VS Code Copilot Chat extension. | LOW — delete file entirely |
| `CLAUDE.md` | This is a **template file** with literal `{PLACEHOLDER}` strings like `{src_or_main_folder}`, `{TEST_COMMAND}`, etc. It was never customized for GitCore itself. It serves no function in the actual repo. | LOW — delete |
| `.github/instructions/grok-tools.instructions.md` | Companion to the Grok agent. No SWAL project uses Grok. | LOW — delete |

### A2: Deprecated Content Within Files (NOT full delete)

| File | Deprecated Content | Action | Effort |
|------|-------------------|--------|--------|
| `docs/agent-docs/CLI_GUIDE.md` | Section "4. `copilot` (GitHub Copilot CLI)" — references `gh copilot suggest` and `gh copilot explain`. Copilot CLI is deprecated in favor of OpenCode/MiniMax. | Replace with OpenCode CLI section. Update entire doc to reflect current tools (`opencode`, `jules`, `gemini`, `gc`, `gh`). | MEDIUM |
| `docs/agent-docs/CLI_GUIDE.md` | Section "5. `jules`" — mentions Jules but uses `jules run <task>` which is not the correct Jules CLI syntax. Should reference GitHub Issues workflow (`@jules-ai` comment, `jules` label). | Fix Jules documentation. | LOW |
| `.github/instructions/auto-context.instructions.md` | References `gh copilot explain "$(gh pr diff)"` in Proactive Execution Protocol. Deprecated. | Replace with `gemini -p "Analyze..."` or OpenCode equivalent. | LOW |
| `.github/instructions/auto-context.instructions.md` | The entire "Proactive Execution Protocol" section has `gh copilot explain` as the AI report mechanism. This entire section needs rewriting around Gemini/OpenCode. | Rewrite AI report section around `gemini -p` and OpenCode `--report`. | MEDIUM |
| `.github/instructions/codex-tools.instructions.md` | References `GPT-5.1-Codex (Preview)` as the model. This is a non-existent/hypothetical model name. Current SWAL primary is `MiniMax-M2.7` via OpenCode. | Update model references to `MiniMax-M2.7 (OpenCode)` and `MiniMax-M2.5`. | LOW |
| `.github/instructions/claude-tools.instructions.md` | References `Claude Sonnet 4.5` and `Claude Opus 4.5` — outdated naming. Current Claude Code uses `Claude Sonnet 4` (no `.5`). | Update to current Claude model names. | LOW |
| `.github/instructions/gemini-tools.instructions.md` | References `Gemini 3 Pro (Preview)` with `1M+ tokens`. Current Gemini is 2.5/3.1 with improved capabilities. | Update to `Gemini 3.1 Pro` with `1M+ context`. | LOW |
| `.github/instructions/claude.md` | File is titled `claude.md` but content is a template for CLAUDE.md files (the old Claude CLI). The frontmatter even says `agent: copilot`. This is the old Claude CLI instruction file, superseded by `claude-tools.instructions.md`. | Rename to `claude-tools.instructions.md` OR merge into existing `claude-tools.instructions.md`, then delete the original. | MEDIUM |

---

## Section B: Version Fixes Needed

### B1: Inconsistent Protocol Versions Found

| File | Current Version | Correct Version | Notes |
|------|-----------------|-----------------|-------|
| `PROTOCOL_REFERENCE.md` | `3.6.0` | `3.6.0` ✅ | Correct. Header says "Current: 3.6.0, Updated: 2026-04-17" |
| `AGENTS.md` | `3.6.0` in frontmatter, `#v3.6.0` tag | `3.6.0` ✅ | Correct. But note: AGENTS.md embeds an ARCHITECTURE.md reference that says `3.5.1` — that's a different file. |
| `CHANGELOG.md` | `[3.6.0] - 2026-04-17 (Unreleased)` | `3.6.0` ✅ | Correct. 3.6.0 features are documented but not yet shipped. |
| `AGENT_INDEX.md` | `3.5.1` | `3.6.0` | **MUST UPDATE** — Should be 3.6.0 to match the protocol release that added CI-driven auto-release, Gestalt Swarm integration, and skills/recipes system. |
| `features.json` | `3.5.1` | `3.6.0` | **MUST UPDATE** — metadata.protocol_version field. |
| `ARCHITECTURE.md` | `3.5.1` | `3.6.0` | **MUST UPDATE** — frontmatter protocol_version. This is the single source of truth for architecture decisions; it must match the current protocol version. |
| `.github/copilot-instructions.md` | Not specified (mentions `3.5.1 minimal profile`) | N/A | Delete file per Section A. |

### B2: Version Fix Actions

1. **`AGENT_INDEX.md`**: Change frontmatter `protocol_version: 3.5.1` → `protocol_version: 3.6.0`, update `updated:` date to `2026-04-21`.
2. **`features.json`**: Change `metadata.protocol_version: "3.5.1"` → `"3.6.0"`, update `last_verified:` to current date.
3. **`ARCHITECTURE.md`**: Change frontmatter `protocol_version: 3.5.1` → `protocol_version: 3.6.0`, update `updated:` date to `2026-04-21`.

> **Root cause identified:** The 3.6.0 bump was started (CHANGELOG, PROTOCOL_REFERENCE, AGENTS.md) but the three core `.gitcore/` files were never updated. All three must be updated atomically.

---

## Section C: Agent Routing Updates

### C1: Current Agent Stack vs. What Should Be Supported

**Current in AGENT_INDEX.md:**
- `@architect` → unclear model
- `@protocol-codex` → "GPT-5.1 Codex" (non-existent model name)
- `@protocol-claude` → "Claude Sonnet 4.5" (outdated)
- `@protocol-gemini` → "Gemini 3 Pro (Preview)" (outdated)
- `@router` → generic
- `@src-generator` → SRC system (still relevant)
- `@protocol-validator` → SRC system (still relevant)

**SWAL's actual current agent stack (per TOOLS.md + AGENTS.md):**

| Agent | Current Model | Should Be | Priority |
|-------|--------------|-----------|----------|
| `@protocol-codex` | MiniMax-M2.7 (OpenCode) | `minimax/MiniMax-M2.7` via OpenCode | 🔴 PRIMARY |
| Jules | GitHub Issues bot | `@jules-ai` via GitHub Issues + `jules` label | 🔴 PRIMARY |
| `@protocol-claude` | Claude Code | `claude -p "..." --permission-mode bypassPermissions` | 🟡 SECONDARY |
| `@protocol-gemini` | Gemini CLI | `gemini -p "..." -y` (or Gemini CLI) | 🟡 SECONDARY |
| `@architect` | Claude Opus | Keep routing to `architect` but update model reference | 🟢 KEEP |
| `@src-generator` | Any LLM | Keep as SRC generation agent | 🟢 KEEP |
| `@protocol-validator` | Any LLM | Keep as SRC validation agent | 🟢 KEEP |

### C2: Agent Files to Update or Delete

| File | Status | Action |
|------|--------|--------|
| `protocol-codex.agent.md` | **OUTDATED** | Update model to `MiniMax-M2.7 (OpenCode)`, update tool references to OpenCode CLI (`opencode run --model minimax/MiniMax-M2.7 "..."`), remove VS Code tool references. |
| `protocol-claude.agent.md` | **OUTDATED** | Update model to `claude -p "..." --permission-mode bypassPermissions`, remove `vscodeAPI`, `extensions`, `runSubagent` tool references (not available in Claude Code CLI). |
| `protocol-gemini.agent.md` | **OUTDATED** | Update model to `Gemini 3.1 Pro`, update context references to `1M+ tokens` (still accurate). Keep — Gemini is relevant for large context. |
| `protocol-grok.agent.md` | **DELETE** | Not used in SWAL stack. See Section A. |
| `quick.agent.md` | **DELETE** | Haiku 4.5 is outdated. Replace with OpenCode fast-mode routing. |
| `architect.agent.md` | **OUTDATED** | Model reference `Claude Opus 4.5 (Preview)` should be `Claude Opus 4` (current naming). Keep otherwise. |
| `router.agent.md` | **OUTDATED** | Remove Grok and Haiku references. Add OpenCode and Jules routing options. |
| `context-loader.agent.md` | **OUTDATED** | Remove `vscodeAPI`, `extensions` tool references. Model `Claude Sonnet 4` should be updated. Keep structure. |
| `workflow-manager.agent.md` | **OUTDATED** | Similar tool references outdated. Keep structure, update model names. |
| `code-review.agent.md` | **OUTDATED** | Model `Claude Opus 4.5 (Preview)` outdated. Keep structure. |
| `commit-helper.agent.md` | **OUTDATED** | Model `Claude Haiku 4.5` outdated. Keep structure. |
| `pr-creator.agent.md` | **OUTDATED** | Model `Claude Sonnet 4` outdated. Keep structure. |
| `session-exporter.agent.md` | **OUTDATED** | Model `Claude Haiku 4.5` outdated. Keep structure. |
| `recipe-loader.agent.md` | **OUTDATED** | Reference to `iberi22/agents-flows-recipes` POML recipes is correct. Model outdated. |
| `workspace-hub.agent.md` | **DELETE** | This file contains hardcoded project paths (`e:\scripts-python\...`) that are workspace-specific. GitCore is a **template protocol** — it should not contain workspace-specific project navigation. This is a consumer-project file that leaked into the template. |
| `workflow-manager.agent.md` | **REVIEW** | References recipe system — relevant. But mentions Grok, Haiku, Sonnet. Update to current model names. |

### C3: Routing Updates for Router Agent

Current router handoffs include: `protocol-grok` (delete), `quick` (Haiku — outdated).  
Recommended router handoffs:

```
@protocol-codex   → OpenCode/MiniMax-M2.7 (implementation)
@protocol-claude  → Claude Code (structured engineering)
@protocol-gemini  → Gemini CLI (large context analysis)
@architect        → Claude Opus (architecture decisions)
@src-generator    → SRC generation (documentation)
@protocol-validator → SRC validation (quality)
@context-loader   → State discovery
@code-review      → Code review
@commit-helper    → Atomic commits
```

Remove: `protocol-grok`, `quick` (replaced by OpenCode fast-mode).

---

## Section D: Quick Wins (Low Effort, High Impact)

1. **Delete deprecated files** (Section A1): 5 files, ~5 minutes.
   - `.vscode/settings.json`
   - `CLAUDE.md`
   - `.github/agents/protocol-grok.agent.md`
   - `.github/agents/quick.agent.md`
   - `.github/instructions/grok-tools.instructions.md`

2. **Fix version numbers** (Section B): Update 3 files, ~3 minutes.
   - `AGENT_INDEX.md`: `3.5.1` → `3.6.0`
   - `features.json`: `"3.5.1"` → `"3.6.0"`
   - `ARCHITECTURE.md`: `3.5.1` → `3.6.0`

3. **Remove `gh copilot explain` from auto-context.instructions.md** (1 replacement): ~1 minute.

4. **Fix `CLI_GUIDE.md` Jules section** (`jules run <task>` → GitHub Issues workflow): ~2 minutes.

5. **Delete `workspace-hub.agent.md`** (workspace-specific, doesn't belong in template): ~1 minute.

**Total quick wins: ~13 minutes estimated.**

---

## Section E: Medium Effort Tasks

### E1: Rewrite `CLI_GUIDE.md` (est. 1-2 hours)

The entire doc references deprecated tools. Rewrite around:
- `gc` — GitCore CLI (primary)
- `gh` — GitHub CLI (remote state)
- `opencode` — OpenCode/MiniMax (primary coding agent)
- `gemini` — Gemini CLI (large context)
- `jules` — Jules (GitHub Issues autonomous agent)
- `claude` — Claude Code CLI (engineering fallback)

### E2: Update Agent Model References (est. 2-3 hours)

All `.github/agents/*.md` files have outdated model names. Pattern:
- `Claude Sonnet 4.5` → `Claude Sonnet 4`
- `Claude Opus 4.5 (Preview)` → `Claude Opus 4`
- `Claude Haiku 4.5` → `Claude Haiku 4`
- `GPT-5.1-Codex (Preview)` → `MiniMax-M2.7 (OpenCode)`
- `Gemini 3 Pro (Preview)` → `Gemini 3.1 Pro`

Also remove unavailable tools from agent files:
- `vscodeAPI` — not available in CLI agents
- `extensions` — not available in CLI agents
- `runSubagent` — not standard across all agents
- `runNotebooks` — rarely available

### E3: Rewrite `auto-context.instructions.md` Proactive Execution section (est. 1 hour)

Replace `gh copilot explain` references with `gemini -p` or OpenCode reporting. Rewrite the AI report generation flow.

### E4: Merge or resolve duplicate `claude.md` files (est. 30 minutes)

`.github/instructions/claude.md` (old Claude CLI template) overlaps with `.github/instructions/claude-tools.instructions.md` (Claude tool calling best practices). Merge or clearly separate concerns.

---

## Section F: Protocol Version Bump Plan (3.5.1 → 3.6.0)

### Phase 1: Version Alignment (do first)

```
1. Edit .gitcore/ARCHITECTURE.md → protocol_version: 3.6.0, updated: 2026-04-21
2. Edit .gitcore/features.json → protocol_version: "3.6.0", last_verified: 2026-04-21
3. Edit .gitcore/AGENT_INDEX.md → protocol_version: 3.6.0, updated: 2026-04-21
4. Run: gc check (verify no consistency errors)
```

### Phase 2: Delete Deprecated Files

```
5. Delete .vscode/settings.json
6. Delete CLAUDE.md (template file)
7. Delete .github/agents/protocol-grok.agent.md
8. Delete .github/agents/quick.agent.md
9. Delete .github/instructions/grok-tools.instructions.md
10. Delete .github/agents/workspace-hub.agent.md
```

### Phase 3: Update Agent Model References

```
11. protocol-codex.agent.md → MiniMax-M2.7 (OpenCode)
12. protocol-claude.agent.md → Claude Code CLI
13. protocol-gemini.agent.md → Gemini 3.1 Pro
14. architect.agent.md → Claude Opus 4
15. context-loader.agent.md → Claude Sonnet 4
16. router.agent.md → Remove Grok/Quick, add OpenCode/Jules
```

### Phase 4: Documentation Updates

```
17. Fix CLI_GUIDE.md deprecated tool references
18. Fix auto-context.instructions.md gh copilot explain references
19. Merge/update .github/instructions/claude.md
```

### Phase 5: Validation

```
20. gc check
21. node E:\scripts-python\cortex\scripts\llm-resource-monitor.js status
22. Verify CHANGELOG.md [3.6.0] section is accurate
23. Update CHANGELOG.md [3.6.0] date from (Unreleased) to 2026-04-21
```

### Phase 6: Commit

```bash
git checkout -b refactor/gitcore-3.6.0-cleanup
git add .
git commit -m "refactor: complete 3.6.0 cleanup - remove deprecated agents/tools, fix versions"
gh pr create --fill
```

---

## Summary

| Category | Count | Est. Effort |
|----------|-------|-------------|
| Files to delete | 6 | ~10 min |
| Version fixes | 3 files | ~5 min |
| Agent model updates | 8-10 files | ~2-3 hrs |
| Documentation rewrites | 2-3 files | ~2-3 hrs |
| Quick wins total | 5 items | ~15 min |
| **Full refactor** | **~20 tasks** | **~4-6 hours** |

**Recommended approach:** Execute quick wins (Phase 1 + Phase 2) immediately. Schedule medium-effort tasks for a dedicated session. All work can be done by a single subagent in 1-2 sessions.
