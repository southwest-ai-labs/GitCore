---
name: gitcore-patterns
description: Recommended usage patterns and safety rules for GitCore operations.
---

# GitCore Patterns

## Overview

Recommended patterns for efficient and safe operation within the GitCore protocol environment. These patterns ensure high atomicity, traceability, and execution safety.

## Intelligent Patterns

### Pattern 1: Atomic Feature Implementation
Focus on creating small, logical commits that each address a single concern. This facilitates easier reviews and safer reverts.

### Pattern 2: Multi-Agent Triage
When working in a multi-agent environment, ensure tasks are properly routed based on the `AGENT_INDEX.md` definitions to avoid overlapping efforts.

### Pattern 6: Sandbox Execution (CRITICAL)

When running PowerShell commands via exec tool, automatic variables ($_, $?, $LASTEXITCODE) must be escaped or avoided due to sandbox stripping.

1. **Direct Exec**: Use direct commands (gh, git) without pwsh wrapper when possible.
2. **Escaped Variables**: Use backtick to escape PowerShell automatic variables (e.g., `` `$_ `` , `` `$? ``).
3. **Python for Logic**: Use Python scripts for complex logic, multiline commands, or heavy pipeline usage.
4. **No Unescaped Dollarsign Underscore**: NEVER use unescaped `` $_ `` in PowerShell -Command strings.

Reference: See `.cursorrules` for full Sandbox Execution Rules.
