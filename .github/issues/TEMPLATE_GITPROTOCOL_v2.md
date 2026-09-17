---
# GitProtocol Issue Template v2 — Features-Driven
# Type: FEAT | BUG | TASK | DOCS | REFACTOR | TEST | CHORE | ECONOMICS | PROTOCOL
type: FEAT
title: ""
labels:
  - ai-plan
  - needs-analysis
assignees: []
protocol_version: "3.8.0"

# === CONEXIÓN OBLIGATORIA ===
# Todo issue DEBE linkear a:
# 1. Feature ID (features.json)
# 2. REQ-IDs (mapa-tecnico.json / SRS)
# 3. SRC file references
# 4. Lógica de negocio afectada

feature_id: ""          # Ej: protocol_docs_minimal_core
srs_req_ids: []         # Ej: ["REQ-001", "REQ-003"]
src_files: []           # Ej: [".gitcore/scripts/feature-verify.ps1"]
business_logic: false   # true si afecta modelo de negocio
business_impact: ""     # Descripción del impacto si business_logic=true
---

## Descripción

Describe el issue aquí...

## Feature Reference

**Feature:** `[feature_id]`
**Estado actual:** passing | failing
**Score:** XX%

## SRS Requirements Afectados

| REQ-ID | Título | Impacto |
|--------|--------|---------|
| REQ-XXX | Título | Alto/Medio/Bajo |

## Business Logic Impact

<!-- Solo si business_logic=true -->
[Describir cómo afecta esto al modelo de negocio: $SWAL, $KARMA, pricing, etc.]

## Criterios de Aceptación

- [ ] Criterio 1
- [ ] Criterio 2
- [ ] Features actualizadas (features.json)
- [ ] SRS actualizado (mapa-tecnico.json)
- [ ] Docs generadas automáticamente

## Archivos a Modificar

- `path/to/file1` (SRC: SCRIPT-001)
- `path/to/file2` (SRC: SCRIPT-002)

## Issues Relacionados

- #issue_number

## Análisis de Kimi

<!-- Kimi K3 llena esto después del análisis -->
**Veredicto:** 
**Suggested Score:** XX%
**Dependencias:** 
**Plan de Implementación:**
```
1. Paso 1
2. Paso 2
```

## Notas de Implementación

<!-- Jules o agente local llena esto -->
**Estado:** pending | in-progress | done | blocked
**PR:** #XXX
**Docs actualizadas:** yes | no
**Xavier sync:** yes | no
