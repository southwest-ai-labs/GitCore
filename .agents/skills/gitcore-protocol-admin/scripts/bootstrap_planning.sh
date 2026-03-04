#!/usr/bin/env bash
set -euo pipefail

planning_dir=".gitcore/planning"
planning_file="$planning_dir/PLANNING.md"
task_file="$planning_dir/TASK.md"

mkdir -p "$planning_dir"

if [[ ! -f "$planning_file" ]]; then
cat > "$planning_file" <<'EOF'
# PLANNING.md

Gestión de Planificación: Git-Core Protocol
Última actualización: YYYY-MM-DD

## Visión y Alcance

## Restricciones y Decisiones

## Fases

## Criterios de Éxito
EOF
fi

if [[ ! -f "$task_file" ]]; then
cat > "$task_file" <<'EOF'
# TASK.md

Gestión de Tareas: Git-Core Protocol
Última actualización: YYYY-MM-DD

## 🎯 Resumen Ejecutivo y Estado Actual

## 🚀 Fase Actual

| ID | Tarea | Prioridad | Estado | Responsable | Issue | Commit |
|----|-------|-----------|--------|-------------|-------|--------|
EOF
fi

echo "Planning bootstrap complete."

