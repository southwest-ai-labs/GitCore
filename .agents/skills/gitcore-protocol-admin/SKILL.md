---
name: gitcore-protocol-admin
description: Administer GitCore protocol operations, including planning/task contract bootstrap, protocol consistency checks, and gc-first execution guidance for multi-agent project management.
---

# GitCore Protocol Admin

## Overview

Use this skill when you need to initialize, enforce, or repair GitCore protocol operations across agents, workflows, and planning artifacts.

## When To Use

Use this skill for:

1. Creating or repairing `.gitcore/planning/PLANNING.md` and `.gitcore/planning/TASK.md`.
2. Auditing protocol consistency (version, canonical paths, forbidden file policy).
3. Enforcing `gc`-first operational flows.
4. Preparing or validating multi-agent protocol rollouts.

## Primary Workflow

1. Run `scripts/protocol_doctor.ps1` (Windows) or `scripts/protocol_doctor.sh` (Linux/macOS).
2. If planning files are missing, run bootstrap scripts in `scripts/`.
3. Read references:
   - `references/protocol-core.md`
   - `references/planning-contract.md`
   - `references/service-matrix.md`
4. Apply only minimal changes needed to restore protocol consistency.
5. Re-run protocol doctor and summarize remaining gaps.
5.5. Verify Sandbox Execution Rules in `.cursorrules` if running PowerShell.

## Operational Rules

1. Canonical planning files are only valid at `.gitcore/planning/PLANNING.md` and `.gitcore/planning/TASK.md`.
2. Task progress must reference issue ID and commit hash.
3. Use `gc` commands before legacy script paths.
4. Keep protocol docs concise and non-contradictory.

## Quick Commands

```bash
# Health and context
# git status + gh issue list
# gh issue list --assignee @me

# Planning bootstrap
powershell -File .agents/skills/gitcore-protocol-admin/scripts/bootstrap_planning.ps1

# Protocol consistency check
powershell -File .agents/skills/gitcore-protocol-admin/scripts/protocol_doctor.ps1
```
