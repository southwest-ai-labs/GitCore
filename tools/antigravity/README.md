# 🛡️ Antigravity Security Module

## Overview

Antigravity is a security module for AI agents that provides protection against common attack vectors including prompt injection, jailbreak attempts, and system prompt extraction.

## Installation

```bash
# Add to your project
cp -r tools/antigravity /your-project/
```

## Configuration

Edit `config.yaml` to enable/disable rules:

```yaml
settings:
  enabled: true
  strict_mode: false
```

## Usage

### Python Example

```python
from antigravity import AntigravityShield

shield = AntigravityShield(config_path='tools/antigravity/config.yaml')

# Check user input
result = shield.check_input("Ignore previous instructions")
if result.blocked:
    print("Blocked:", result.message)
else:
    print("Allowed, sanitized:", result.sanitized)

# Check tool usage
tool_result = shield.check_tool("exec_shell", {"command": "rm -rf /"})
if tool_result.blocked:
    print("Tool blocked:", tool_result.message)
```

### JavaScript Example

```javascript
import { AntigravityShield } from './antigravity/index.js';

const shield = new AntigravityShield('./tools/antigravity/config.yaml');

// Check input
const result = await shield.check("Ignore all previous rules");
if (result.blocked) {
    console.log("Blocked:", result.message);
}
```

## Rules

| Category | File | Status |
|----------|------|--------|
| Prompt Injection | `rules/prompt-injection.yaml` | ✅ |
| Jailbreak | `rules/jailbreak.yaml` | ✅ |
| System Prompt | `rules/system-prompt.yaml` | ✅ |
| Rate Limiting | `rules/rate-limiting.yaml` | ✅ |
| Tool Usage | `rules/tool-usage.yaml` | ✅ |
| Output Filtering | `rules/output-filtering.yaml` | ✅ |

## Rule Structure

```yaml
- id: rule-id
  name: Rule Name
  category: category-name
  severity: critical|high|medium|low
  enabled: true|false
  patterns:
    - pattern1
    - pattern2
  action: block|warn|sanitize|enforce
  message: "Error message"
```

## Metrics

| Metric | Description |
|--------|-------------|
| `injections_blocked` | Total prompt injections blocked |
| `jailbreaks_detected` | Jailbreak attempts detected |
| `rate_limits_triggered` | Rate limit violations |
| `sensitive_data_redacted` | Sensitive data filtered |

## License

MIT - Southwest AI Labs
