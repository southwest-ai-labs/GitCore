# 🔄 Adaptive Workflow System

> **Smart, context-aware CI/CD that adapts to your repository**

## Overview

The Adaptive Workflow System automatically detects your repository configuration and adjusts workflow behavior accordingly. This eliminates the need for manual configuration while ensuring optimal performance.

## How It Works

```mermaid
graph LR
    A[Push/PR] --> B[_repo-config.yml]
    B --> C{Detect Repo}
    C --> D[Set Variables]
    D --> E[Other Workflows]
```

1. **Detection Phase**: On every push or PR, the `_repo-config.yml` workflow runs first
2. **Analysis**: It determines repository visibility, branch, and activity level
3. **Output**: Sets environment variables for other workflows to consume

## Schedule Modes

The system supports three scheduling intensities:

### 🔥 AGGRESSIVE
- **When**: Main repository with high activity
- **Schedules**: Run every 6-12 hours
- **Best for**: Active development, frequent releases

### ⚖️ MODERATE
- **When**: Standard repositories or forks
- **Schedules**: Run every 24-48 hours
- **Best for**: Regular maintenance, stable projects

### 🐢 CONSERVATIVE
- **When**: Low activity or private forks
- **Schedules**: Run weekly or on-demand only
- **Best for**: Archived projects, personal forks

## Configuration Variables

| Variable | Values | Description |
|----------|--------|-------------|
| `IS_PUBLIC` | `true/false` | Repository visibility |
| `IS_MAIN_REPO` | `true/false` | Whether this is the origin repo |
| `ENABLE_SCHEDULES` | `true/false` | Whether scheduled workflows should run |
| `SCHEDULE_MODE` | `aggressive/moderate/conservative` | Intensity level |

## Installation

The Adaptive Workflow System is installed automatically with the Git-Core Protocol:

```bash
# New installation
curl -fsSL https://raw.githubusercontent.com/iberi22/Git-Core-Protocol/main/install.sh | bash

# Or with PowerShell
irm https://raw.githubusercontent.com/iberi22/Git-Core-Protocol/main/install.ps1 | iex
```

## Using in Your Workflows

To make your workflow adaptive, add a dependency on `_repo-config.yml`:

```yaml
name: My Workflow

on:
  workflow_run:
    workflows: ["🔧 Repository Configuration"]
    types: [completed]

jobs:
  my-job:
    runs-on: ubuntu-latest
    if: ${{ github.event.workflow_run.outputs.ENABLE_SCHEDULES == 'true' }}
    steps:
      - name: Check mode
        run: |
          echo "Running in ${{ github.event.workflow_run.outputs.SCHEDULE_MODE }} mode"
```

## Troubleshooting

### Workflows not running on schedule

1. **Check fork status**: Scheduled workflows are disabled in forks by default
2. **Verify visibility**: Private repos may have different settings
3. **Review logs**: Check `_repo-config.yml` workflow output

### Wrong schedule mode detected

The detection script uses these heuristics:
- Commit frequency in the last 30 days
- Number of open issues/PRs
- Repository age and activity patterns

To override, set environment variables in your repository settings:
```
GIT_CORE_SCHEDULE_MODE=aggressive
```

### Testing locally

Run the detection script to see what mode would be applied:

```powershell
# PowerShell
.\scripts\detect-repo-config.ps1
```

```bash
# Bash
./scripts/detect-repo-config.sh
```

## Related Documentation

- [AUTOMATION_SETUP.md](setup/AUTOMATION_SETUP.md) - Full automation configuration
- [CLI Guide](agent-docs/CLI_GUIDE.md) - Command-line tools reference
