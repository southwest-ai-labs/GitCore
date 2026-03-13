# TASK.md

Gestión de Tareas: Git-Core Protocol
Última actualización: 2026-03-03

## 🎯 Resumen Ejecutivo y Estado Actual

Estado General: 65% - Foco en simplificación del protocolo y formalización del contrato PLANNING/TASK.

Resumen: Se consolidó el núcleo mínimo de reglas y se estableció la ruta canónica `.gitcore/planning/`. Pendiente cerrar skill multi-agente y validaciones finales de consistencia.

## Progreso por Componente

- [ ] 🏗 Protocolo Núcleo: 80%
- [ ] 🔗 Workflows & Automatización: 55%
- [ ] 🧪 Validación: 45%
- [ ] 📚 Documentación Operativa: 70%
- [ ] 🧠 Skill Multi-Agente: 40%

---

## 🚀 Fase Actual: Simplificación del Núcleo + Contrato Planning/Task

Objetivo: dejar protocolo operativo, trazable por commit/issue y con baja complejidad cognitiva para agentes.

| ID | Tarea | Prioridad | Estado | Responsable | Issue | Commit |
|----|-------|-----------|--------|-------------|-------|--------|
| F1-01 | Simplificar AGENTS.md y Copilot instructions | ALTA | Completado | Agent | N/A | PENDIENTE |
| F1-02 | Crear `.gitcore/planning/PLANNING.md` | ALTA | Completado | Agent | N/A | PENDIENTE |
| F1-03 | Crear `.gitcore/planning/TASK.md` con plantilla operativa | ALTA | Completado | Agent | N/A | PENDIENTE |
| F1-04 | Alinear reglas IDE (`.cursorrules`, `.windsurfrules`, `rule-0`) | ALTA | Completado | Agent | N/A | PENDIENTE |
| F1-05 | Actualizar `features.json` con estado real | MEDIA | Completado | Agent | N/A | PENDIENTE |
| F1-06 | Crear skill `gitcore-protocol-admin` | ALTA | Completado | Agent | N/A | PENDIENTE |
| F1-07 | Ejecutar validaciones de consistencia y salud | ALTA | Completado | Agent | N/A | PENDIENTE |
| F1-08 | Reducir triggers automáticos no críticos en workflows secundarios | MEDIA | Completado | Agent | N/A | PENDIENTE |

Leyenda de Estado:
- Pendiente
- En Progreso
- Completado
- Bloqueado

---

## ✅ Hitos Principales Completados

- Hito 1: Definición del contrato canónico de Planning & Task.
- Hito 2: Reducción del núcleo de reglas de protocolo.
- Hito 3: Priorización explícita de `gc` como interfaz principal.

---

## 👾 Deuda Técnica y Mejoras Pendientes

| ID | Tarea | Prioridad | Estado | Responsable | Issue | Commit |
|----|-------|-----------|--------|-------------|-------|--------|
| TD-01 | Consolidar set core/secundario de workflows en documentación técnica | MEDIA | En Progreso | Agent | N/A | N/A |
| TD-02 | Añadir chequeo CI para consistencia de protocolo | ALTA | Pendiente | Agent | N/A | N/A |
| TD-03 | Convertir scripts legacy en shims explícitos a `gc` | MEDIA | En Progreso | Agent | N/A | N/A |

---

## 📝 Tareas Descubiertas Durante el Desarrollo

| ID | Tarea | Prioridad | Estado | Responsable | Issue | Commit |
|----|-------|-----------|--------|-------------|-------|--------|
| AD-01 | Unificar referencias residuales de `.ai/.ai-core` en scripts | MEDIA | Completado | Agent | N/A | N/A |
| AD-02 | Revisar workflow `planner-agent` para acoplarse a TASK phase IDs | MEDIA | En Progreso | Agent | N/A | N/A |
