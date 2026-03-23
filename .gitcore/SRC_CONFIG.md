# SRC Configuration - GitCore Protocol

**Versión:** 1.0  
**Fecha:** 2026-03-13  
**Protocolo:** GitCore 3.5.1

---

## 1. Propósito

Este archivo define la configuración del sistema SRC (Software Requirements Specification) dentro del protocolo GitCore, automatizando el ciclo de vida SDLC.

---

## 2. Estructura SRC

```
PROYECTO/
├── DOCS/
│   ├── SRC/
│   │   ├── index.md              ← Entry point
│   │   ├── REQUIREMENTS.md       ← Requisitos funcionales
│   │   ├── NON-FUNCTIONAL.md    ← Rendimiento, seguridad
│   │   ├── INTERFACES.md         ← APIs, integraciones
│   │   ├── DATABASE.md           ← Modelo de datos
│   │   └── GLOSSARY.md          ← Definiciones
│   ├── ARCHITECTURE/
│   ├── API/
│   └── DEPLOY/
└── .gitcore/
    └── (protocolo existente)
```

---

## 3. Agent Routing

| Trigger | Agent Asignado | Acción |
|---------|----------------|--------|
| `needs-src` | @src-generator | Genera nuevo SRC |
| `update-src` | @src-generator | Actualiza SRC existente |
| `validate-src` | @protocol-validator | Valida vs implementación |
| `architecture` | @architect | Consulta/happy path |

---

## 4. Comandos CLI (gc)

| Comando | Descripción |
|---------|-------------|
| `gc src init` | Inicializa estructura DOCS/SRC |
| `gc src scan` | Escanea código → requirements |
| `gc src validate` | Valida implementación vs SRC |
| `gc src diff` | Muestra gaps |
| `gc sdlc status` | Estado del SDLC |

---

## 5. Workflows

| Workflow | Trigger | Acción |
|----------|---------|--------|
| `src-validate.yml` | on PR | Valida SRC en PR |
| `src-generate.yml` | manual | Genera/actualiza SRC |

---

## 6. Convenciones de Requirements

### IDs de Requisitos

```
SRC-[TIPO]-[NÚMERO]

Ejemplos:
SRC-FUN-001  → Requisito funcional #1
SRC-NF-001   → Requisito no funcional #1
SRC-INT-001  → Interface #1
SRC-DB-001   → Entidad de base de datos #1
```

### Estados

| Estado | Descripción |
|--------|-------------|
| `draft` | Borrador |
| `review` | En revisión |
| `approved` | Aprobado |
| `implemented` | Implementado |
| `validated` | Validado |

---

## 7. Integración con Planning

Los requisitos SRC se linkean con `.gitcore/planning/TASK.md`:

```
| ID | Requirement | Status | Issue | Commit |
|----|-------------|--------|-------|--------|
| SRC-FUN-001 | Autenticación | implemented | #123 | abc123 |
```

---

## 8. Metadata

```yaml
src_version: "1.0"
protocol_version: "3.5.1"
created: "2026-03-13"
updated: "2026-03-13"
```

---

*Configuración SRC para GitCore Protocol*
