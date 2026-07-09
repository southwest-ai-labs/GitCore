# Git-Core Protocol v3.7.0 - Agent Configuration

## Prime Directive

Use GitHub Issues as long-term state and .gitcore/planning/TASK.md as session execution state.

## Canonical Files

| File | Purpose |
|------|---------|
| .gitcore/ARCHITECTURE.md | Non-negotiable architecture decisions |
| .gitcore/AGENT_INDEX.md | Role routing and context loading |
| .gitcore/features.json | Feature tracking (5 core features) |
| .gitcore/planning/PLANNING.md | Scope, phases, constraints |
| .gitcore/planning/TASK.md | Active session tasks |

## Execution Loop

### Step 1: Health Check
```
gh issue list --assignee @me
pwsh .\scripts\test-integration.ps1
cat .gitcore/features.json
cat .gitcore/planning/TASK.md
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
# Update TASK.md with progress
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

## Architecture First Rule
If issue text conflicts with .gitcore/ARCHITECTURE.md, architecture wins.

## Commit Standard
```
<type>(<scope>): <description> (closes #<issue>)
```
