---
name: trace-harness
description: "Pipeline SRS bidireccional + traceabilidad codigo<->requisitos. Template generico para adopcion en 1..N proyectos SWAL. Conecta Python + Xavier (Rust)."
metadata:
  author: swal
  protocol:
    version: "3.7.1"
    updated: "2026-07-09"
  variables:
    PROJECT_NAME: "{{PROJECT_NAME}}"
    PROJECT_PATH: "{{PROJECT_PATH}}"
    REPO: "{{REPO}}"
    XAVIER_PORT: "{{XAVIER_PORT}}"
    XAVIER_TOKEN: "***"
---

# Trace Harness -- SRS Bidireccional + Traceabilidad

> Template generico para traceabilidad codigo<->requisitos en proyectos SWAL.
> Basado en Cairn, SpecKit, ReqView. Protocol: 3.7.1

**COMO USAR ESTE TEMPLATE:**
1. Copiar `.gitcore/skills/trace-harness/` al proyecto destino
2. Reemplazar {{PROJECT_NAME}}, {{PROJECT_PATH}}, {{REPO}} en todo el directorio
3. Ejecutar primer scan: `python .gitcore/harness/scan.py`
4. Ver TEMPLATE.md para instrucciones detalladas

---

## 1. Stack de Lenguajes

| Capa | Lenguaje | Rol |
|------|----------|-----|
| Xavier | Rust | Servidor pesado: AST, embeddings, memoria, 27+ MCP tools. Puerto {{XAVIER_PORT}}. NO modificar, consumir via API. |
| Scripts Pipeline | Python | Orquestacion liviana: scan, report, sync, mapa tecnico, drift detection. Unico lenguaje de scripting del harness. |
| Trigger CI | YAML + bash | GH Action: invoca "python script.py". Cron nocturno: drift detector. |
| Datos compartidos | JSON | features.json, scan-report.json, mapa-tecnico.json |

**Reglas:**
- NO usar TypeScript (no hay frontend web)
- NO usar Rust para scripts del harness (compilar binario cada cambio es overkill)
- NO usar PowerShell para scripts complejos (sandbox bug con $_, $?, $LASTEXITCODE)

---

## 2. Terminologia (Cairn-style)

| Termino | Significado |
|---------|-------------|
| Synced | Codigo y documentacion coinciden |
| Drifted | Docs existen pero codigo cambio sin actualizar SRS |
| Orphan | Codigo existe pero sin documentacion (sin REQ-ID) |
| Ghost | Docs existen pero sin implementacion |
| Blueprint | features.json + ARCHITECTURE.md |
| Reconcile | Comparar blueprint contra codigo real |
| Gate | Bloquear/alertar commits que rompen el plan |
| Query | Agentes consultan estado actual via Xavier |

---

## 3. Estructura de Archivos (template)

```
{{PROJECT_PATH}}/
├── .gitcore/
│   ├── ARCHITECTURE.md          Decisiones canonicas
│   ├── AGENT_INDEX.md           Routing de agentes
│   ├── features.json            Features core con score
│   ├── features.details/        Score por feature
│   ├── SHELL-LESSONS.md         Sandbox bugs
│   ├── skills/
│   │   └── trace-harness/
│   │       ├── SKILL.md         Este archivo
│   │       └── TEMPLATE.md      Instrucciones de adopcion
│   ├── srs/
│   │   └── mapa-tecnico.json    Mapa FUNC-001 <-> codigo (Fase 1)
│   ├── planning/
│   │   ├── PLANNING.md
│   │   └── TASK.md
│   └── harness/
│       ├── scan.py              Scanner principal
│       ├── scan-report.json     Ultimo resultado
│       └── README.md            Documentacion

    docs/SRS/
    ├── index.md
    ├── REQUIREMENTS.md           REQ-001 a REQ-00N
    └── ARCHITECTURE.md           ARQ <-> REQ

    .github/workflows/harness-scan.yml

    scripts/
    ├── sync-to-xavier.py         Cliente -> Xavier API (Rust)
    ├── auto-issue-gaps.py        Issues para features < 50%
    ├── mapa-tecnico.py           (F1) AST + Git -> IDs
    └── drift-detector.py         (F3) Cron nocturno
```

---

## 4. Pipeline Completo (Fase 0 a 4)

### Fase 0: Reconciliacion

**Entregables:**
- docs/SRS/index.md, REQUIREMENTS.md (con REQ-IDs), ARCHITECTURE.md
- .github/workflows/harness-scan.yml
- .gitcore/AGENT_INDEX.md actualizado
- Stubs deprecated eliminados

### Fase 1: Mapa Tecnico

**Script:** scripts/mapa-tecnico.py

Escanea scripts/, harness/, workflows/, extrae funciones/clases con ast, cruza con git log.
Genera .gitcore/srs/mapa-tecnico.json con entries:
  {id: FUNC-001, type: function, file: path, line: N,
   req_ids: [REQ-N], commits: [hash...], status: synced|drifted|orphan}

### Fase 2: SRS Vivo

Toma SRS + mapa-tecnico.json, verifica rutas en disco, agrega enlaces hipertextuales,
marca estado synced/drifted/orphan por REQ-ID.

### Fase 3: Drift Detector

Script drift-detector.py. Corre via GH Action schedule (0 6 * * *).
Compara mapa-tecnico.json actual vs Xavier.
Si requisito lleva +3 dias sin cambios pese a codigo cambiado -> alerta Telegram.

### Fase 4: Agent Roles (opcional)

| Agente | Rol | Label |
|--------|-----|-------|
| @rastreador | Detecta funciones huerfanas | needs-trace |
| @redactor | PR de actualizacion SRS | needs-srs-update |
| @arqueologo | Resume commits recientes | needs-summary |

---

## 5. Agentes y Routing

| Agente | Metodo | Cuando |
|--------|--------|--------|
| @harness | python .gitcore/harness/scan.py | Evaluacion automatica |
| @protocol-codex | opencode run --model zai/glm-5.2 "tarea" | Implementacion |
| @protocol-claude | claude -p "tarea" | Engineering pesado |
| @jules | Label jules + @jules-ai | Issues pequenas |
| @architect | Label architecture | Decisiones arq. |

Provider Priority:
  #1 Z.AI GLM 5.2 (OpenCode/Claude Code) Ilimitado
  #3 MiniMax M2.7                           Ilimitado backup
  #4 Google Gemini 3.1 Pro                   ~50 req/d
  #5 DeepSeek chat                           10K req/d
  #6 NVIDIA devstral-2                       FALLBACK ONLY

Cross-agent: Leer .cursorrules -> Sandbox Rules antes de PowerShell.

---

## 6. Flujo SDLC

1. Issue (needs-srs) -> @harness genera SRS + REQ-ID
2. @architect aprueba
3. @protocol-codex implementa con SRS ref en commit
4. PR -> @harness valida (scan)
5. Merge -> GH Action: scan + auto-issue-gaps
   - Score < 50%: auto-issue-gaps.py
   - Drift: @jules
   - Score >= 90%: Human review
6. Xavier sync

---

## 7. Xavier API (Rust) -- Consumo Python

Endpoint: http://localhost:{{XAVIER_PORT}} (default 8006)
Auth: Authorization: Bearer {{XAVIER_TOKEN}} (NO X-xavier-Token)

```python
import requests
# Guardar
requests.post(f"http://localhost:{port}/memory/add",
    headers={"Authorization": token},
    json={"path": f"projects/{{PROJECT_NAME}}/srs/mapa-tecnico",
          "content": {"features": 5, "score": 35.9}})
# Buscar
requests.post(f"http://localhost:{port}/memory/search",
    headers={"Authorization": token},
    json={"query": "{{PROJECT_NAME}} requirements", "limit": 5})
```

MCP tools: sync_gitcore, codegraph_explore, xavier_context_save/restore/search,
get_src_context, search_src_documents, get_module_spec, list_project_src

---

## 8. Sandbox Rules

BUG: $_, $?, $LASTEXITCODE se pierden en PowerShell -Command.
Fix: Backtick escape (`$_) o Python para pipes.

PowerShell: usar ; no &&. Where-Object: escapar $_.
Pipes + ForEach -> Python.

Documentado en: .cursorrules, SHELL-LESSONS.md

---

## 9. Quick Start

```bash
cd {{PROJECT_PATH}}
cat .gitcore/features.json
cat .gitcore/harness/scan-report.json
python .gitcore/harness/scan.py
python scripts/mapa-tecnico.py
python scripts/sync-to-xavier.py sync
gh issue list --state open
git log --oneline -10
```

---

## 10. Error Handling

| Error | Causa | Accion |
|-------|-------|--------|
| Xavier 401 | Token invalido | .env o Credential Manager |
| embedding unhealthy | Service down | curl /health |
| GH Action fail | Paths incorrectos | Revisar YAML |
| scan-report.json empty | Scanner no ejecutado | python scan.py |
| PowerShell $_ bug | Sandbox interpreta $ | Usar Python |

---

*Trace Harness v3.7.1 | Template generico SWAL | 2026-07-09*
