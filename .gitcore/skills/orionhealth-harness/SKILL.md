---
name: orionhealth-harness
description: "Pipeline SRS bidireccional + traceabilidad codigo<->requisitos. Template generico para adopcion en 1..N proyectos. Conecta Python + Xavier (Rust)."
metadata:
  author: swal
  protocol:
    version: "3.7.1"
    updated: "2026-07-09"
  variables:
    PROJECT_NAME: "{{PROJECT_NAME}}"     # Reemplazar por nombre del proyecto
    PROJECT_PATH: "{{PROJECT_PATH}}"     # Reemplazar por ruta absoluta
    REPO: "{{REPO}}"                     # Reemplazar por iberi22/<repo>
    XAVIER_PORT: "{{XAVIER_PORT}}"       # Default: 8006
    XAVIER_TOKEN: "{{XAVIER_TOKEN}}"     # Desde .env o Windows Credential Manager
---

# OrionHealth Harness -- SRS Bidireccional + Traceabilidad

> Template generico para traceabilidad codigo<->requisitos en proyectos SWAL.
> Basado en Cairn (blueprint->scan->gate->query), SpecKit (agentes con roles), ReqView (JSON+Git).
> Protocol: 3.7.1

**COMO USAR ESTE TEMPLATE:**
1. Copiar `.gitcore/skills/orionhealth-harness/` al proyecto destino
2. Reemplazar {{PROJECT_NAME}}, {{PROJECT_PATH}}, {{REPO}} en todo el directorio
3. Configurar variables de entorno segun TEMPLATE.md
4. Ejecutar primer scan: `python .gitcore/harness/orionhealth-scan.py`

---

## 1. Stack de Lenguajes

| Capa | Lenguaje | Rol |
|------|----------|-----|
| Xavier | Rust | Servidor pesado: AST, embeddings, memoria, 27+ MCP tools. Puerto {{XAVIER_PORT}}. NO modificar, consumir via API. |
| Scripts Pipeline | Python | Orquestacion liviana: scanner, gaps, sync, mapa tecnico, drift detector. Unico lenguaje de scripting. |
| Trigger CI | YAML + bash | GH Action: "python script.py". Cron nocturno: drift detector. |
| Datos compartidos | JSON | features.json, scan-report.json, mapa-tecnico.json |

**NO usar TypeScript** (no hay frontend web en el harness).
**NO usar Rust** para scripts (compilar binario cada cambio es overkill).
**NO usar PowerShell** para scripts complejos (sandbox bug con $_, $?, $LASTEXITCODE -- documentado en SHELL-LESSONS.md).

---

## 2. Terminologia (Cairn-style)

| Termino | Significado |
|---------|-------------|
| Synced | Codigo y documentacion coinciden |
| Drifted | Documentation existe pero codigo cambio sin actualizar SRS |
| Orphan | Codigo existe pero sin documentacion (sin REQ-ID) |
| Ghost | Documentation existe pero sin implementacion |
| Blueprint | features.json + ARCHITECTURE.md |
| Reconcile | Comparar blueprint contra codigo real (orionhealth-scan.py) |
| Gate | Bloquear commits que rompen el plan (GH Action post-merge) |
| Query | Agentes consultan estado actual (Xavier MCP tools) |

---

## 3. Estructura de Archivos (template)

```
{{PROJECT_PATH}}/
├── .gitcore/
│   ├── ARCHITECTURE.md           Decisiones canonicas (NO modificar)
│   ├── AGENT_INDEX.md            Routing de agentes
│   ├── features.json             5 features core con score
│   ├── features.details/         Score por feature individual
│   ├── SHELL-LESSONS.md          Sandbox bugs documentados
│   ├── skills/
│   │   └── orionhealth-harness/
│   │       ├── SKILL.md          Este archivo (template)
│   │       └── TEMPLATE.md       Instrucciones de adopcion
│   ├── srs/
│   │   └── mapa-tecnico.json     Mapa FUNC-001 <-> codigo <-> commits (Fase 1)
│   ├── planning/
│   │   ├── PLANNING.md           Scope y fases
│   │   └── TASK.md               Tarea activa
│   └── harness/
│       ├── orionhealth-scan.py   Scanner principal (14 quality steps)
│       ├── scan-report.json      Ultimo resultado del scan
│       └── README.md             Documentacion del harness

    docs/SRS/                     Software Requirements Specification
    ├── index.md                  Indice del SRS
    ├── REQUIREMENTS.md           Requisitos con IDs REQ-001 a REQ-00N
    └── ARCHITECTURE.md           Mapa ARQ <-> REQ + restricciones NF

    .github/workflows/harness-scan.yml    Post-merge GH Action

    scripts/
    ├── sync-to-xavier.py         Cliente Python -> Xavier API (Rust)
    ├── auto-issue-gaps.py        Crea issues para features < 50%
    ├── mapa-tecnico.py           (Fase 1) Extrae AST + Git -> IDs
    └── drift-detector.py         (Fase 3) Compara mapa vs Xavier -> alerta
```

---

## 4. Pipeline Completo (Fase 0 a 4)

### Fase 0: Reconciliacion

**Que hace:**
1. Crear docs/SRS/ con estructura IEEE 830 reducida
2. Migrar docs/SRC/ a docs/SRS/ si existe
3. Crear REQUIREMENTS.md con IDs REQ-001 a REQ-00N
4. Crear ARCHITECTURE.md con mapa ARQ<->REQ
5. Crear .github/workflows/harness-scan.yml
6. Eliminar stubs deprecated

**Entregables:**
- docs/SRS/index.md
- docs/SRS/REQUIREMENTS.md (con REQ-IDs)
- docs/SRS/ARCHITECTURE.md
- .github/workflows/harness-scan.yml
- .gitcore/AGENT_INDEX.md actualizado

### Fase 1: Mapa Tecnico

**Script:** scripts/mapa-tecnico.py (a crear por proyecto)

**Que hace:**
1. Escanea recursivamente scripts/, .gitcore/harness/, .github/workflows/
2. Extrae funciones (Python ast), entry points (PS/Shell), clases
3. Cruza con git log para commits asociados
4. Asigna IDs: FUNC-001, CLS-001, SCRIPT-001
5. Genera .gitcore/srs/mapa-tecnico.json
6. Asigna status: synced|drifted|orphan

**Formato mapa-tecnico.json:**
```json
{
  "project": "{{PROJECT_NAME}}",
  "generated": "2026-07-09",
  "git_head": "abc1234",
  "xavier_synced": false,
  "entries": [
    {
      "id": "FUNC-001",
      "type": "function",
      "name": "run_scan",
      "file": ".gitcore/harness/orionhealth-scan.py",
      "line": 42,
      "req_ids": ["REQ-006"],
      "commits": ["abc1234", "def5678"],
      "status": "synced",
      "last_modified": "2026-07-09"
    }
  ]
}
```

### Fase 2: SRS Vivo con Enlaces Hipertextuales

**Que hace:**
1. Toma SRS + mapa-tecnico.json
2. Busqueda inversa: verifica que cada ruta en REQUIREMENTS.md exista
3. Agrega enlaces [ver codigo](path#L12) funcionales
4. Marca estado: synced/drifted/orphan

**Estados SRS:**
- synced  = ruta existe + codigo con commits recientes
- drifted = ruta existe pero codigo cambio sin actualizar doc
- orphan  = ruta no existe o archivo eliminado

### Fase 3: Drift Detector

**Script:** scripts/drift-detector.py (a crear)

**Logica:**
1. Corre via GH Action schedule (cron: 0 6 * * *)
2. Compara mapa-tecnico.json actual vs Xavier
3. Detecta requisitos +3 dias sin cambios pese a codigo cambiado
4. Alerta Telegram

**Formato alerta:**
```json
{
  "type": "drift_alert",
  "project": "{{PROJECT_NAME}}",
  "req_id": "REQ-003",
  "days_since_update": 7,
  "commits_since_update": 5,
  "message": "REQ-003: codigo cambio 5 veces pero SRS no se actualizo en 7 dias"
}
```

### Fase 4: SpecKit-style Agent Roles (opcional)

| Agente | Rol | Label trigger |
|--------|-----|---------------|
| @rastreador | Detecta funciones huerfanas (orphan) | needs-trace |
| @redactor | PR de actualizacion SRS automatico | needs-srs-update |
| @arqueologo | Resume commits recientes en SRS | needs-summary |

---

## 5. Agentes y Routing

| Agente | Metodo | Cuando |
|--------|--------|--------|
| @harness | python .gitcore/harness/orionhealth-scan.py | Evaluacion automatica |
| @protocol-codex | opencode run --model zai/glm-5.2 "tarea" | Implementacion |
| @protocol-claude | claude -p "tarea" --permission-mode bypassPermissions | Engineering pesado |
| @jules | Label jules + @jules-ai en issue | Issues pequenas |
| @architect | Label architecture | Decisiones arq. |

**Provider Priority (actualizado 2026-07-01):**

| # | Provider | Modelo | Limite |
|---|----------|--------|--------|
| 🔥1 | Z.AI (OpenCode) | zai/glm-5.2 | Ilimitado PRIMARY |
| 🔥2 | Z.AI (Claude Code) | glm-5.2 (anthropic compat) | Ilimitado PRIMARY |
| 3 | MiniMax (OpenCode) | minimax/M2.7 | Ilimitado backup |
| 4 | Google Gemini | gemini-3.1-pro | ~50 req/d |
| 5 | DeepSeek | deepseek-chat | 10K req/d |
| ⛔ | NVIDIA | devstral-2 | FALLBACK ONLY |

**Cross-agent rule:** Leer .cursorrules -> Sandbox Execution Rules antes de PowerShell.

---

## 6. Flujo SDLC del Harness

```
1. ISSUE CREADO (label: needs-srs)
   |
   v
2. @HARNESS: genera SRS -> asigna REQ-ID -> actualiza features.json
   |
   v
3. @ARCHITECT: aprueba arquitectura
   |
   v
4. @PROTOCOL-CODEX: implementa -> commit con SRS ref en mensaje
   |
   v
5. PR -> @HARNESS valida (orionhealth-scan)
   |
   v
6. PR MERGEADO -> GH ACTION: har
   +-- Si score < 50%: auto-issue-gaps.py crea issues
   +-- Si drift detectado: @jules corrige
   +-- Si score >= 90%: Human review hook (#251-style)
   |
   v
7. POST-MERGE: Xavier sync (mapa-tecnico.json actualizado)
```

---

## 7. Xavier API (Rust) -- Consumo desde Python

Xavier es 100% Rust. Los scripts Python lo consumen via HTTP REST.

**Endpoint:** http://localhost:{{XAVIER_PORT}} (default: 8006)
**Auth:** Authorization: Bearer {{XAVIER_TOKEN}} (NO X-xavier-Token)

### Health Check
```bash
curl -s http://localhost:{{XAVIER_PORT}}/health
# Esperado: {"status":"ok","service":"xavier","version":"0.4.1"}
```

### Guardar en Memoria (Python)
```python
import requests
requests.post("http://localhost:{{XAVIER_PORT}}/memory/add",
    headers={"Authorization": "Bearer {{XAVIER_TOKEN}}"},
    json={"path": "projects/{{PROJECT_NAME}}/srs/mapa-tecnico",
          "content": {"features": 5, "score": 35.9},
          "metadata": {"type": "srs_snapshot", "project": "{{PROJECT_NAME}}"}})
```

### Buscar en Memoria (Python)
```python
requests.post("http://localhost:{{XAVIER_PORT}}/memory/search",
    headers={"Authorization": "Bearer {{XAVIER_TOKEN}}"},
    json={"query": "{{PROJECT_NAME}} requirements traceability", "limit": 5})
```

### MCP Tools Relevantes (Xavier expone 27+)
- sync_gitcore -- Sincronizar docs
- codegraph_explore -- Explorar AST del proyecto
- xavier_context_save / restore / search -- Memoria
- get_src_context -- Contexto semantico
- search_src_documents -- Buscar en documentos SRS
- get_module_spec -- Especificacion de modulo
- list_project_src -- Listar documentos del proyecto

---

## 8. Sandbox Execution Rules

**BUG CONOCIDO:** $_, $?, $LASTEXITCODE se pierden en strings de PowerShell -Command porque el sandbox de OpenClaw interpreta $ antes de pasarlos.

| Contexto | Hacer | NO Hacer |
|----------|-------|----------|
| PowerShell simple | cmd1 ; cmd2 | cmd1 && cmd2 |
| Where-Object | `$_ (backtick escape) | $_.Extension crudo |
| Pipes + ForEach | Usar Python script | PowerShell heredoc |
| Multi-linea output | Esperar que se renderiza como imagen | Confiar en texto plano |

**Documentado en:** .cursorrules, .windsurfrules, .gitcore/SHELL-LESSONS.md

---

## 9. Validacion vs Industria

| Nosotros | Cairn | SpecKit | ReqView |
|----------|-------|---------|---------|
| features.json | cairn.blueprint | spec.md | .reqw (JSON) |
| orionhealth-scan.py | cairn scan | /speckit.analyze | Traceability matrix |
| GH Action gate | pre-commit hook | -- | -- |
| Xavier query | cairn get | MCP tools | Search |
| synced/drifted/orphan | synced/ghost/orphan | tasks | linked/unlinked |
| agent roles | -- | spec/plan/tasks/analyze | -- |

---

## 10. Quick Start

```bash
# 1. Leer estado actual
cd {{PROJECT_PATH}}
cat .gitcore/features.json
cat .gitcore/harness/scan-report.json

# 2. Correr scanner manual
python .gitcore/harness/orionhealth-scan.py

# 3. Generar mapa tecnico (Fase 1)
python scripts/mapa-tecnico.py

# 4. Sincronizar con Xavier
python scripts/sync-to-xavier.py sync

# 5. Ver issues abiertos
gh issue list --state open

# 6. Revisar ultimos commits
git log --oneline -10
```

---

## 11. Error Handling

| Error | Causa | Accion |
|-------|-------|--------|
| Xavier 401 | Token incorrecto | Verificar .env o Credential Manager |
| embedding unhealthy | Service down | curl health endpoint |
| GH Action fail | Path incorrecto | Verificar workflow YAML |
| scan-report.json empty | Scanner no corrio | python orionhealth-scan.py |
| PowerShell $_ bug | Sandbox interpreta $ | Usar Python en vez de PS |

---

*OrionHealth Harness v3.7.1 | Template generico | 2026-07-09*
