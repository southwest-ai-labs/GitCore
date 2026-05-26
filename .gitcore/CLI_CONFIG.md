# CLI & Script Orchestration Matrix

## Priority Matrix

| Priority | Tool | Scope |
|----------|------|-------|
| 1 | `git` | Version control primitives (atomic commits, branching) |
| 2 | `gh` | Direct GitHub operations (issues, pull requests, release management) |
| 3 | `scripts/*.ps1` | Windows PowerShell orchestration shims (health checks, repo configuration detection) |
| 4 | `scripts/*.sh` | Unix/macOS Bash orchestration shims |

## Required Validation Commands

```bash
# 1. Health checks & consistency validation
pwsh .\scripts\test-integration.ps1  # Windows
./scripts/test-adaptive-system.sh    # Unix

# 2. Track assigned issues
gh issue list --assignee "@me"

# 3. Create a pull request
gh pr create --fill
```

## Planning-Aware Operation

Before coding:

1. Read `.gitcore/planning/PLANNING.md`.
2. Read `.gitcore/planning/TASK.md`.
3. Validate protocol health with `test-integration.ps1`.

After progress:

1. Update `.gitcore/planning/TASK.md` status.
2. Include the corresponding issue ID and the atomic commit hash.

## Cross-Repo Operations

GitCore agents orchestrate other SWAL repos via these conventions:

### Cortex Memory (Local)

```bash
# Search memory at session start
curl -X POST http://localhost:8003/memory/search -H "Authorization: Bearer dev-token" -H "Content-Type: application/json" -d "{\"query\": \"<search>\", \"maxResults\": 5}"

# Store decision after work
curl -X POST http://localhost:8003/memory/add -H "Authorization: Bearer dev-token" -H "Content-Type: application/json" -d "{\"path\": \"<path>\", \"content\": \"<content>\", \"tags\": [\"<tag>\"]}"
```

### Skills (iberi22/swal-skills)

```bash
# Fetch skill at runtime
curl https://raw.githubusercontent.com/iberi22/swal-skills/main/skills/<name>/SKILL.md

# List available skills
curl https://raw.githubusercontent.com/iberi22/swal-skills/main/_registry/manifest.yaml
```

### Recipes (iberi22/agents-flows-recipes)

```bash
# Fetch POML recipe
curl https://raw.githubusercontent.com/iberi22/agents-flows-recipes/main/poml/<dept>/<recipe>.poml
```

### Gestalt Swarm (E:\scripts-python\gestalt-rust)

```bash
# Launch N parallel agents
cargo run --release -p gestalt_swarm -- --agents 4 --goal "<task>" --model MiniMax-M2.7

# Save swarm results to Cortex
curl -X POST http://localhost:8003/memory/add -H "Authorization: Bearer dev-token" -H "Content-Type: application/json" -d "{\"path\": \"context/<project>/swarm-results\", \"content\": \"<results>\", \"tags\": [\"swarm\"]}"
```
