---
title: "Agent CLI Guide"
description: "Instructions for agents on using the Git-Core ecosystem CLIs"
---

# 🛠️ Agent CLI Guide

This guide defines the standard operating procedures for Command Line Interfaces (CLIs) within Git-Core managed projects under the **SWAL Pipeline**. All coding agents must follow these native CLI usage patterns to ensure stability and state consistency.

---

## 🌟 The "SWAL" Operational Stack

We rely entirely on standard, universal, and highly robust developer tools:

1.  **`git`** (Git): Local version control and atomic commit enforcer.
2.  **`gh`** (GitHub CLI): Interface for GitHub issues, PRs, and team assignments.
3.  **`opencode`** (OpenCode CLI): MiniMax-M2.7 autonomous coding engine.
4.  **`gemini`** (Gemini CLI): Deep codebase and architecture analysis.
5.  **`claude`** (Claude Code CLI): Engineering implementation and code reviews.

---

## 1. `git` (Atomic Commits & Version Control)
**Role:** Local Version Control & Architectural Guard.
**Rule:** Ensure all changes are modular, single-scope, and strictly formatted.

### Commit Guidelines (Mandatory)
* **Atomic changes:** Commit exactly ONE logical change per commit.
* **Message format:** `<type>(<scope>): <description> (closes #<issue-id>)`
  * Example: `feat(auth): add JWT login validation (closes #42)`
  * Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`

### Common Patterns
```bash
# 1. Stage focused files only (NEVER 'git add .')
git add src/auth/jwt.py

# 2. Commit with atomic message and issue closing ref
git commit -m "feat(auth): implement JWT token verification (closes #42)"
```

---

## 2. `gh` (GitHub CLI)
**Role:** Remote State & Task Orchestrator.
**Rule:** GitHub Issues are the single source of truth for agent state. No local tracking files.

### Standard Operations
* **List assigned issues:** `gh issue list --assignee "@me" --state open`
* **View task description:** `gh issue view <issue-id>`
* **Add comments/updates:** `gh issue comment <issue-id> --body "Starting development..."`
* **Create PR:** `gh pr create --fill`

### Assigning Subagents (Google Jules / OpenCode)
* **To assign Google Jules:** `gh issue edit <issue-id> --add-label jules`
* **To assign OpenCode:** `gh issue edit <issue-id> --add-label opencode`

---

## 3. `opencode` (OpenCode CLI)
**Role:** Primary Autonomous Coding Implementation.
**Usage:** Executing coding tasks with MiniMax-M2.7.

### Standard Patterns
```bash
# Run task implementation
opencode run --model minimax/MiniMax-M2.7 "implement the database schema for roles"

# Dry run analysis
opencode run --model minimax/MiniMax-M2.7 --dry-run "add error logging to middleware"
```

---

## 4. `gemini` & `claude` (AI Intelligence Tools)
**Role:** Large Context Analysis & Interactive Engineering.

### Gemini CLI (Large Context & Architecture)
* **When to use:** Deep analysis of codebases, auditing architecture compliance, or generating technical documentation.
```bash
gemini -p "Analyze the entire codebase for performance bottlenecks" -y
```

### Claude Code CLI (Refactors & Code Reviews)
* **When to use:** Multi-step complex debugging or strict code reviews.
```bash
claude -p "Review the PR changes for security issues" --permission-mode bypassPermissions
```

---

## 🔄 Interaction Flow (Standard Task Loop)

1.  **Discover:** `gh issue list --assignee "@me"` (Find assigned task)
2.  **Context:** Read `.gitcore/ARCHITECTURE.md` and `.gitcore/planning/TASK.md` (Mandatory rules)
3.  **Plan:** Formulate the step-by-step implementation plan.
4.  **Code:** Perform focused changes using iterative steps.
5.  **Verify:** Run project test suites (e.g. `npm test`, `cargo test`, or local `.ps1` validation).
6.  **Commit:** `git add` the precise file set followed by a structured `git commit -m`.
7.  **Push & PR:** `git push` followed by `gh pr create --fill`.
8.  **Complete:** Update `.gitcore/planning/TASK.md` to `Completed` state.

---

## 🛡️ Safety Rules
* **NEVER** use `--force` or force push changes to git branches unless explicitly authorized.
* **NEVER** write or commit local `.md` tracking files (TODO, PLANNING, PROGRESS) outside of `.gitcore/planning/`. Keep all work traces inside GitHub Issues.
* **ALWAYS** run tests and confirm success before pushing a PR.
