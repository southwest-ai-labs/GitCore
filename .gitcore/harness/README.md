# OrionHealth Harness

Goal-driven implementation pipeline for GitCore Protocol v3.7.0.

## Files
- `orionhealth-scan.py` - Scanner: evaluates features against 14 quality steps
- `scan-report.json` - Latest scan results (generated)
- `features.details/<feature>.json` - Per-feature breakdown

## Scoring
| Component | Weight | Metric |
|-----------|--------|--------|
| Architecture | 25% | 4 clean layers |
| Tests | 30% | >=20 tests per feature |
| Golden Tests | 10% | >=2 golden references |
| E2E/Integration | 10% | Feature covered in E2E |
| Documentation | 10% | README |
| CI/CD | 5% | Active workflows |
| Xavier Memory | 5% | Features tracked in xavier |
| Human Review | 1% | CEO feedback |
| Misc compliance | 4% | Sandbox rules, no cortex/gc refs |

## Usage
```
python .gitcore/harness/orionhealth-scan.py
```

## Integration
- Post-merge GitHub Action (future)
- Jules auto-issue for gaps (future)
- Dashboard web (future)
