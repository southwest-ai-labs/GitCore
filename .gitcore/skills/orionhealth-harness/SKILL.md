---
name: orionhealth-harness
description: "Pipeline SRS bidireccional + traceabilidad codigo<->requisitos. Conecta GitCore (Python) + Xavier (Rust). Basado en Cairn/SpecKit/ReqView."
metadata:
  author: swal
  openclaw:
    autoLoad: false
  protocol:
    version: "3.7.1"
    repo: iberi22/GitCore
    updated: "2026-07-09"
---

# OrionHealth Harness -- SRS Bidireccional + Traceabilidad

> Conecta GitCore (Python) + Xavier (Rust) para traceabilidad codigo<->requisitos.
> Basado en Cairn (blueprint->scan->gate->query), SpecKit (agentes con roles), ReqView (JSON+Git).
> Version: 3.7.1 | Repo: iberi22/GitCore

---

## 1. Stack de Lenguajes

Cada lenguaje tiene su rol. **NO mezclar roles:**

| Capa | Lenguaje | Rol |
|------|----------|-----|
| Xavier | Rust | Servidor pesado: AST, embeddings, memoria, 27 MCP tools. Puerto 8006. NO modificar, consumir via API. |
| Scripts Pipeline | Python | Orquestacion liviana: scanner, gaps, sync, mapa tecnico, drift detector. Lenguaje del harness. |
| Trigger CI | YAML + bash | GH Action: \"python script.py\". Cron nocturno: drift detector. |
| Datos compartidos | JSON | features.json, scan-report.json, mapa-tecnico.json |

NO usar TypeScript (no hay frontend). NO usar Rust para scripts (compilar binario cada cambio es overkill).
NO usar PowerShell para scripts complejos (sandbox bug con $_, $?, $LASTEXITCODE).

---

## 2. Terminologia (Cairn-style)

| Termino | Significado | Ejemplo |
|---------|-------------|---------|
| Synced | Codigo y docs coinciden | REQ-001 cuya ruta existe y codigo cumple |
| Drifted | Docs existen pero codigo cambio | REQ-004 con CI/CD desactualizado |
| Orphan | Codigo existe sin documentacion | Funcion implementada sin REQ ID |
| Ghost | Docs existen sin implementacion | REQ planeado no codificado |
| Blueprint | features.json + ARCHITECTURE.md | Declaracion de lo que debe existir |
| Reconcile | Comparar blueprint vs codigo real | orionhealth-scan.py |
| Gate | Bloquear commits que rompen el plan | GH Action post-merge |
| Query | Agentes consultan estado actual | Xavier MCP tools |

---

## 3. Archivos Canonicos

```
.gitcore/
  ARCHITECTURE.md           Decisiones canonicas (NO modificar)
  AGENT_INDEX.md            Routing de agentes v3.7.1
  features.json             5 features core con score
  features.details/         Score por feature individual
  SHELL-LESSONS.md          Sandbox bugs documentados
  skills/orionhealth-harness/SKILL.md  Este archivo
  srs/mapa-tecnico.json     Mapa FUNC-001 <-> codigo <-> commits (F1)
  planning/PLANNING.md      Scope y fases
  planning/TASK.md          Tarea activa
  harness/orionhealth-scan.py   Scanner principal
  harness/scan-report.json      Ultimo scan
  harness/README.md         Documentacion del harness

docs/SRS/
  index.md                  Indice SRS
  REQUIREMENTS.md           7 requisitos REQ-001 a REQ-007
  ARCHITECTURE.md           Mapa ARQ <-> REQ

.github/workflows/harness-scan.yml    Post-merge

scripts/
  sync-to-xavier.py         Cliente Python -> Xavier API (Rust)
  auto-issue-gaps.py        Crea issues para features < 50%
  mapa-tecnico.py           (F1) Extrae AST + Git -> IDs
  drift-detector.py         (F3) Compara mapa vs Xavier -> alerta


---

## 4. Pipeline Completo (Fase 0 a 4)

### Fase 0: Reconciliacion - COMPLETADA (d511e19)

| Accion | Estado |
|--------|--------|
| docs/SRC/ -> docs/SRS/ | OK |
| REQUIREMENTS.md (REQ-001 a REQ-007) | OK |
| ARCHITECTURE.md (ARQ<->REQ) | OK |
| AGENT_INDEX.md v3.7.1 | OK |
| gc-cortex-sync.py eliminado | OK |
| GH Action harness-scan.yml | OK |
| Issue #249 cerrado | OK |

### Fase 1: Mapa Tecnico - SIGUIENTE

**Script:** scripts/mapa-tecnico.py (NO creado aun)

Que hace:
1. Escanea recursivamente scripts/, .gitcore/harness/, .github/workflows/
2. Extrae funciones (Python ast), entry points (PS/Shell), clases
3. Cruza con git log para commits asociados
4. Asigna IDs: FUNC-001, CLS-001, SCRIPT-001
5. Genera .gitcore/srs/mapa-tecnico.json
6. Asigna status: synced|drifted|orphan

Formato mapa-tecnico.json:
  entries[].id = FUNC-001
  entries[].type = function|class|script
  entries[].file = path relativo
  entries[].line = numero de linea
  entries[].req_ids = [REQ-N]
  entries[].commits = [hash...]
  entries[].status = synced|drifted|orphan

### Fase 2: SRS Vivo con Enlaces Hipertextuales

Que hace:
1. Toma SRS + mapa-tecnico.json
2. Busqueda inversa: verifica rutas en REQUIREMENTS.md existen en disco
3. Agrega enlaces [ver codigo](path#L12) funcionales
4. Marca estado SRS: synced / drifted / orphan

Estados:
  synced  = ruta existe + codigo con commits recientes
  drifted = ruta existe pero codigo cambio sin actualizar doc
  orphan  = ruta no existe o archivo eliminado

### Fase 3: Drift Detector - Cron Nocturno

Script a crear: scripts/drift-detector.py

Logica:
1. Corre via GH Action schedule (cron 0 6 * * *)
2. Compara mapa-tecnico.json actual vs Xavier
3. Detecta requisitos +3 dias sin cambios pese a codigo cambiado
4. Alerta Telegram

### Fase 4: SpecKit-style Agent Roles (opcional)

  @rastreador  = detecta orphan functions (label: needs-trace)
  @redactor    = PR de actualizacion SRS (label: needs-srs-update)
  @arqueologo  = resume commits recientes (label: needs-summary)

---

## 5. Agentes y Routing

| Agente | Metodo | Cuando |
|--------|--------|--------|
| @harness | python .gitcore/harness/orionhealth-scan.py | Evaluacion automatica |
| @protocol-codex | opencode run --model zai/glm-5.2 \"tarea\" | Implementacion |
| @protocol-claude | claude -p \"tarea\" --permission-mode bypassPermissions | Engineering pesado |
| @jules | Label jules + @jules-ai en issue | Issues pequenas |
| @architect | Label architecture | Decisiones arq. |

Provider Priority:
  #1  Z.AI GLM 5.2 (OpenCode)     Ilimitado PRIMARY
  #2  Z.AI GLM 5.2 (Claude Code)  Ilimitado PRIMARY
  #3  MiniMax M2.7 (OpenCode)     Ilimitado backup
  #4  Google Gemini 3.1 Pro       ~50 req/d
  #5  DeepSeek chat               10K req/d
  #6  NVIDIA devstral-2           FALLBACK ONLY

Cross-agent rule: Leer .cursorrules -> Sandbox Execution Rules antes de PowerShell.

---

## 6. Flujo SDLC

1. Issue creado (needs-srs)
2. @harness genera SRS -> asigna REQ-ID
3. @architect aprueba
4. @protocol-codex implementa -> commit con SRS ref
5. PR -> @harness valida (orionhealth-scan)
6. PR mergeado -> GH Action: scanner + auto-issue-gaps
   - Score < 50%: auto-issue-gaps.py
   - Drift: @jules corrige
   - Score >= 90%: Human review (#251)
7. Xavier sync

---

## 7. Xavier API (Rust) - Consumo Python

Endpoint: localhost:8006
Auth: Authorization: Bearer *** (NO X-xavier-Token)

Health: curl -s http://localhost:8006/health
  Esperado: {"status":"ok","service":"xavier","version":"0.4.1"}

Guardar (Python):
  import requests
  requests.post(\"http://localhost:8006/memory/add\",
    headers={\"Authorization\": \"***\"},
    json={\"path\": \"projects/gitcore/srs/mapa-tecnico\",
          \"content\": {\"features\": 5, \"score\": 35.9}})

Buscar (Python):
  requests.post(\"http://localhost:8006/memory/search\",
    headers={\"Authorization\": \"***\"},
    json={\"query\": \"gitcore requirements\", \"limit\": 5})

MCP tools relevantes:
  sync_gitcore, codegraph_explore, xavier_context_save,
  xavier_context_restore, xavier_context_search,
  get_src_context, search_src_documents, get_module_spec,
  list_project_src

---

## 8. Sandbox Rules

BUG: $_, $?, $LASTEXITCODE perdidos en PowerShell -Command strings.

Fix: Backtick escape ($_ -> `$_) o usar Python para comandos con pipes.

| Contexto | Hacer | NO |
|----------|-------|----|
| PowerShell simple | cmd1 ; cmd2 | cmd1 && cmd2 |
| Where-Object | `$_ -> `$`_ | $_.Extension crudo |
| Pipes + ForEach | Python script | PowerShell heredoc |

Documentado en: .cursorrules, .windsurfrules, .gitcore/SHELL-LESSONS.md

---

## 9. Quick Start

  cd E:\scripts-python\GitCore
  cat .gitcore/features.json              # Estado actual
  cat .gitcore/harness/scan-report.json   # Ultimo scan
  python .gitcore/harness/orionhealth-scan.py   # Scan manual
  python scripts/sync-to-xavier.py sync         # Sync Xavier
  gh issue list --state open                    # Issues
  git log --oneline -10                         # Commits

---

## 10. Error Handling

| Error | Causa | Accion |
|-------|-------|--------|
| Xavier 401 | Token incorrecto | Verificar .env o Credential Manager |
| embedding unhealthy | Service down | curl localhost:8006/health |
| GH Action fail | Path incorrecto en YAML | Corregir workflow |
| scan-report.json empty | Scanner no corrio | python orionhealth-scan.py |
| PowerShell $_ bug | Sandbox interpreta $ | Python en vez de PS |

---

*OrionHealth Harness v3.7.1 | 2026-07-09*
