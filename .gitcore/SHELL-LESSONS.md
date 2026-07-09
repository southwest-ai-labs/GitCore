# PowerShell Sandbox Lessons Learned

## Bug: `$` variables lost in PowerShell -Command strings

When running PowerShell via OpenClaw sandbox `exec` tool:
```powershell
powershell -NoProfile -Command "Write-Output 'test' | ForEach-Object { Write-Output $_ }"
```
The `$_` is stripped/interpreted by the sandbox before reaching PowerShell.

## Root Cause
The sandbox wrapper interprets `$` as variable substitution before passing
the string to PowerShell's -Command parameter.

## Fix
Use backtick escape for all automatic PowerShell variables:
```powershell
# BAD - $_ gets lost
powershell -NoProfile -Command "Get-ChildItem | ForEach-Object { $_.Name }"

# GOOD - escaped with backtick
powershell -NoProfile -Command "Get-ChildItem | ForEach-Object { `$_.Name }"

# BAD - $? gets lost
powershell -NoProfile -Command "if (-not $?) { exit 1 }"

# GOOD - escaped
powershell -NoProfile -Command "if (-not `$?) { exit 1 }"
```

## Pattern: Avoid pipes in -Command strings entirely
The safest approach is to use `;` (semicolons) instead of pipes:
```powershell
# BAD - pipes + $_ + ForEach
powershell -NoProfile -Command "cd X; gh issue list | ForEach-Object { $_.title }"

# GOOD - no pipes, simple commands
powershell -NoProfile -Command "cd X; gh issue list --label jules --state open"

# BEST - use python script instead of multiline PowerShell
python script.py
```

## Affected Contexts
- `$_` (pipeline current object in ForEach-Object, Where-Object, Select-Object)
- `$?` (last command success/failure)
- `$LASTEXITCODE` (native command exit code)
- Any `$variable` in inline -Command strings

## When to use Python instead
- Multiple pipe operations
- Complex logic (if/else, loops)
- Any command needing ForEach-Object blocks
- Use: `python C:\path\to\script.py` from workspace dir

## Cross-Agent Rules

The `.cursorrules` and `.windsurfrules` files now contain a `Sandbox Execution Rules` section.
All agents working in this repo MUST read those rules before executing PowerShell commands.

## Quick Reference Card

| Scenario | Safe Command |
|----------|-------------|
| Simple git/gh command | `gh issue list` (direct exec, no wrapper) |
| cd + command | `pwsh -NoProfile -Command "cd X; gh cmd"` |
| Pipes with $ variables | ❌ Use Python script instead |
| Complex logic | `python script.py` (write .py, exec .py) |
