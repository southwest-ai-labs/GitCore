# PLANNING.md

Gestión de Planificación: Git-Core Protocol
Última actualización: 2026-03-03

## Visión y Alcance

Objetivo: simplificar el protocolo y operar GitCore con menor fricción, máxima trazabilidad y uso inteligente de servicios/herramientas.

## Restricciones y Decisiones

1. Estado de largo plazo: GitHub Issues.
2. Estado de planificación/sesión: `.gitcore/planning/PLANNING.md` y `.gitcore/planning/TASK.md`.
3. Interfaz primaria para agentes: `git` y `gh` CLI.
4. Scripts PowerShell/Bash: herramientas de soporte y automatización.
5. Arquitectura manda sobre ambigüedad de issues.

## Servicios y Herramientas

| Capa | Herramienta | Uso |
|------|-------------|-----|
| Protocolo | `git/gh` | Gestión de tareas, ramas y cambios |
| Integración GitHub | `gh` | Operaciones directas de issues/PR/workflows |
| Control de versión | `git` | Branching, commits, historial |
| Compatibilidad | `scripts/*` | Wrappers y migraciones |

## Fases

| Fase | Nombre | Objetivo | Estado |
|------|--------|----------|--------|
| F1 | Núcleo Minimalista | Reducir contradicciones y tamaño de reglas | En progreso |
| F2 | Contrato Planning/Task | Institucionalizar PLANNING y TASK en `.gitcore/planning/` | En progreso |
| F3 | Skill Multi-Agente | Encapsular instalación, uso y directrices del protocolo | Pendiente |
| F4 | Reducción de Complejidad Operativa | Afinar workflows y controles automáticos | Pendiente |

## Criterios de Éxito

1. Reglas de protocolo coherentes y sin contradicciones.
2. `TASK.md` actualizado con referencias a issue + commit.
3. `gh auth status` operativo y utilizado por defecto para verificar salud.
4. Skill reutilizable y validada para agentes.

## Riesgos y Mitigación

| Riesgo | Mitigación |
|--------|------------|
| Saturación de workflows | Mover flujos secundarios a `workflow_dispatch` |
| Inconsistencia documental | Validaciones de consistencia en CI |
| Drift entre planes y ejecución | Actualización obligatoria de `TASK.md` por hito |

