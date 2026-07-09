---
name: gitcore-suite
description: Standard GitCore workflow suite for autonomous agent operations, including health checks, context loading, and implementation cycles.
---

# GitCore Suite

## Overview

Use this skill for standard GitCore SDLC operations. It provides a structured approach for agents to manage tasks, code, and documentation in compliance with the protocol.

## When To Use

Use this skill for:
1. Standard development tasks (feature implementation, bug fixes).
2. Protocol-compliant session management.
3. Automated health and consistency checks.

## Primary Workflow

1. Read `.gitcore/ARCHITECTURE.md` and `.gitcore/planning/TASK.md`.
2. Perform health check: `pwsh .\scripts\test-integration.ps1`.
3. Load issue context: `gh issue view <id>`.
4. Implement changes using atomic commits (one logical change per commit).
5. **Verify Sandbox Execution Rules in `.cursorrules` if running PowerShell.**
6. Update `TASK.md` progress and log significant decisions to xavier.

## Operational Rules

1. **Canonical Path Priority**: Always use `.gitcore/planning/` for task state.
2. **Issue-Driven Development**: Every commit must reference a GitHub Issue.
3. **Tool Preference**: Use `gc` or `gh` for all GitHub interactions to ensure consistency.
4. **Architecture Precedence**: Consult `ARCHITECTURE.md` for non-negotiable decisions.
