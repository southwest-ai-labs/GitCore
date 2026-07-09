# AGENT_INDEX.md — GitCore Agent Protocol

> **Version:** 3.7.1 | **Commit:** b997f8e | **Updated:** 2026-07-09

## Company

**SouthWest AI Labs** — Laboratorio de IA
- Repo: `iberi22/GitCore`

**Stakeholders:**
- **Sebas (CEO)** — Telegram: 5885831693
- **Bel (Belal)** — Telegram: 2076598024
- **Leonardo Duque** — Ventas ManteniApp

## Trace Harness Pipeline (F0-F4 COMPLETE ✅)

### Estado Actual

| Métrica | Valor |
|---------|-------|
| Entries escaneadas | 161 |
| Requisitos SRS | 7/7 synced |
| Synced ratio | 100.0% |
| Ghost | 0 |
| Orphan | 0 |
| Drifted | 0 |
| Scripts harness | 4 |

### Pipeline Integrado (GH Action: harness-scan.yml)

| Paso | Script | Trigger |
|------|--------|---------|
| 1. OrionHealth Scan | `orionhealth-scan.py` | push + schedule + dispatch |
| 2. Mapa Técnico | `mapa-tecnico.py` | push + schedule + dispatch |
| 3. SRS Vivo | `enlazar-srs.py` | push + schedule + dispatch |
| 4. Drift Detector | `drift-detector.py` | schedule (6am UTC) + dispatch |
| 5. Agent Roles | `auto-roles.py` | manual (--all) |
| 6. Auto-issue gaps | `auto-issue-gaps.py` | post-merge |

### Agent Routing

| Agente | Método | Uso |
|--------|--------|-----|
| @harness | GH Action + Python scripts | Evaluación automática |
| @rastreador | `auto-roles.py --role rastreador` | Detectar orphan functions |
| @redactor | `auto-roles.py --role redactor` | Sugerir nuevos REQ-IDs |
| @arqueólogo | `auto-roles.py --role arqueologo` | Resumir commits recientes |
| @protocol-codex | OpenCode Z.AI GLM 5.2 | Implementación |
| @protocol-claude | Claude Code Z.AI GLM 5.2 | Engineering pesado |
| @jules | Label `jules` + `@jules-ai` | Issues pequeñas |

### Provider Priority

| Prioridad | Provider | Modelo | Límite |
|-----------|----------|--------|--------|
| 🔥 1 | Z.AI (OpenCode) | zai/glm-5.2 | ∞ |
| 🔥 2 | Z.AI (Claude Code) | glm-5.2 anthropic | ∞ |
| 3 | MiniMax (OpenCode) | minimax/MiniMax-M2.7 | ∞ |
| 4 | Gemini | gemini-3.1-pro | ~50/d |
| 5 | DeepSeek | deepseek-chat | 10K req/d |
| ⛔ | NVIDIA | devstral-2 | FALLBACK ONLY |

### Xavier — Memoria Central

```
URL: http://localhost:8006
Auth: Authorization: Bearer ***
```

**Paths en Xavier:**
- `projects/gitcore/srs/mapa-tecnico`
- `projects/gitcore/sprint/2026-07-09/trace-harness-complete`
- `projects/gitcore/architecture`

**Ciclo Save/Retrieve (OBLIGATORIO):**
```
SAVE → RETRIEVE → VERIFY → REPORT
```

### Sandbox Rules (Windows)

| Bug | Fix |
|-----|-----|
| `$_`, `$?` perdidos en -Command | Backtick escape o Python |
| `&&` no válido | Usar `;` o scripts Python |
| cp1252 no imprime emojis | Texto plano en prints |
| Sandbox solo escribe en ~/clawd/ | Usar exec para paths externos |

### Scripts Creados

| Script | Tamaño | Función |
|--------|--------|---------|
| `scripts/mapa-tecnico.py` | 13.7KB | Blueprint scanner (AST + git) |
| `scripts/enlazar-srs.py` | 12.5KB | SRS hipertextual |
| `scripts/drift-detector.py` | 14KB | Drift detection + Telegram |
| `scripts/auto-roles.py` | 10.5KB | Agent roles (rastreador/redactor/arqueólogo) |

### Quick Start

```bash
python scripts/mapa-tecnico.py          # F1: escanear
python scripts/enlazar-srs.py           # F2: enlazar SRS
python scripts/drift-detector.py --offline  # F3: drift local
python scripts/auto-roles.py --all      # F4: todos los roles
python .gitcore/harness/orionhealth-scan.py  # Scan original
```

### Issues Status

- ✅ Todos los issues del harness cerrados
- ✅ Skill trace-harness disponible en `.gitcore/skills/trace-harness/`
- ✅ Template de adopción multi-proyecto en `TEMPLATE.md`
