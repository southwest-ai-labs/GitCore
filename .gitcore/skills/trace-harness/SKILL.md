# Trace Harness — SRS Bidireccional + Traceabilidad

> **Estado:** Pipeline F0-F4 COMPLETO en GitCore (b997f8e)
> **Repositorio de referencia:** iberi22/GitCore
> **Skill:** Template genérico para adopción en 1..N proyectos SWAL
> **Variables:**
> - `{{PROJECT_NAME}}` — Nombre del proyecto (ej: GitCore)
> - `{{PROJECT_PATH}}` — Ruta absoluta (ej: E:\scripts-python\GitCore)
> - `{{REPO}}` — Repo GitHub (ej: iberi22/GitCore)
> - `{{XAVIER_PORT}}` — Puerto Xavier (default: 8006)

---

## Pipeline F0-F4

| Fase | Qué hace | Script |
|------|----------|--------|
| **F0** Reconciliación | Crear docs/SRS/, REQUIREMENTS.md (7 REQ-IDs), ARCHITECTURE.md, AGENT_INDEX.md, GH Action | Manual |
| **F1** Mapa Técnico | Escanea scripts/ + workflows/, extrae funciones con AST, cruza con git log | `{{PROJECT_PATH}}/scripts/mapa-tecnico.py` |
| **F2** SRS Vivo | Cruza mapa-tecnico.json contra REQUIREMENTS.md, agrega enlaces `[ver código]` | `{{PROJECT_PATH}}/scripts/enlazar-srs.py` |
| **F3** Drift Detector | GH Action schedule, alerta si requisito +3d sin cambios | `{{PROJECT_PATH}}/scripts/drift-detector.py` |
| **F4** Agent Roles | @rastreador (orphan), @redactor (SRS update), @arqueólogo (commits) | `{{PROJECT_PATH}}/scripts/auto-roles.py` |

## Métricas de Referencia (GitCore)

| Métrica | Valor |
|---------|-------|
| Entries escaneadas | 161 |
| Synced ratio | 100% |
| REQ-IDs vinculados | 7/7 |
| Ghost/Orphan/Drifted | 0/0/0 |
| Scripts creados | 4 (~50KB) |

## Stack de Lenguajes

```
Xavier (Rust)       → Servidor: AST, embeddings, MCP, memoria. Puerto {{XAVIER_PORT}}.
Scripts (Python)    → Orquestación liviana: scanner, SRS, drift, roles.
GH Actions (YAML)   → Trigger post-merge + cron.
Datos (JSON)        → features.json, mapa-tecnico.json, srs-status.json.
```

## Terminología Cairn

| Término | Significado |
|---------|-------------|
| Synced | Código y documentación coinciden |
| Drifted | Documentación existe pero código cambió |
| Orphan | Código existe pero sin documentación |
| Ghost | Documentación existe pero sin implementación |

## Archivos Canónicos

```
.gitcore/
  srs/mapa-tecnico.json
  srs/srs-status.json
  srs/drift-log.json
  skills/trace-harness/SKILL.md
  skills/trace-harness/TEMPLATE.md
  harness/orionhealth-scan.py

docs/SRS/
  index.md
  REQUIREMENTS.md
  ARCHITECTURE.md

scripts/
  mapa-tecnico.py
  enlazar-srs.py
  drift-detector.py
  auto-roles.py
```

## GH Action (harness-scan.yml)

```yaml
# Pipeline completo:
# 1. orionhealth-scan.py
# 2. mapa-tecnico.py
# 3. enlazar-srs.py
# 4. drift-detector.py (solo schedule + dispatch)
# 5. auto-issue-gaps.py (solo post-merge)
```

## Agent Routing

| Agente | Método | Uso |
|--------|--------|-----|
| @harness | GH Action + Python | Evaluación automática |
| @rastreador | `auto-roles.py --role rastreador` | Detectar orphan |
| @redactor | `auto-roles.py --role redactor` | Sugerir REQ-IDs |
| @arqueólogo | `auto-roles.py --role arqueologo` | Resumir commits |
| @jules | Label `jules` + `@jules-ai` | Issues pequeñas |

## Xavier API (consume desde Python)

```python
import urllib.request, json
TOKEN = "8ae8b432..."
URL = "http://localhost:{{XAVIER_PORT}}"

# Guardar memoria
data = json.dumps({"path": "projects/{{PROJECT_NAME}}/srs/status",
      "content": "..."}).encode()
urllib.request.Request(f"{URL}/memory/add", data=data,
    headers={"Authorization": f"Bearer {TOKEN}"}, method="POST")

# Buscar memoria
urllib.request.Request(f"{URL}/memory/search",
    data=json.dumps({"query": "{{PROJECT_NAME}} srs"}).encode(),
    headers={...}, method="POST")
```

## Ciclo Save/Retrieve Xavier (OBLIGATORIO)

```
SAVE → RETRIEVE → VERIFY → REPORT
```

## Validación vs Industria

| Nosotros | Cairn | SpecKit | ReqView |
|----------|-------|---------|---------|
| mapa-tecnico.json | blueprint | spec.md | .reqw JSON |
| enlazar-srs.py | scan gate | /analyze | Trace matrix |
| drift-detector.py | pre-commit hook | — | — |
| synced/drifted/orphan | synced/ghost/orphan | tasks | linked/unlinked |

## Errores Conocidos

| Error | Causa | Solución |
|-------|-------|----------|
| cp1252 emojis en prints | Windows console | Texto plano |
| PowerShell `$_` bug | Sandbox interpreta `$` | Python |
| Sandbox solo ~/clawd/ | Policy | exec(path) |
| Xavier embedding unhealthy | Service partial | Endpoint funcional |

---

*Trace Harness v3.7.1 | Template genérico SWAL | 2026-07-09*
