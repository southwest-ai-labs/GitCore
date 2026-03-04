$ErrorActionPreference = "Stop"

$planningDir = ".gitcore/planning"
$planningFile = Join-Path $planningDir "PLANNING.md"
$taskFile = Join-Path $planningDir "TASK.md"

New-Item -ItemType Directory -Path $planningDir -Force | Out-Null

if (-not (Test-Path $planningFile)) {
@"
# PLANNING.md

Gestión de Planificación: Git-Core Protocol
Última actualización: $(Get-Date -Format "yyyy-MM-dd")

## Visión y Alcance

## Restricciones y Decisiones

## Fases

## Criterios de Éxito
"@ | Set-Content -Path $planningFile -Encoding UTF8
}

if (-not (Test-Path $taskFile)) {
@"
# TASK.md

Gestión de Tareas: Git-Core Protocol
Última actualización: $(Get-Date -Format "yyyy-MM-dd")

## 🎯 Resumen Ejecutivo y Estado Actual

## 🚀 Fase Actual

| ID | Tarea | Prioridad | Estado | Responsable | Issue | Commit |
|----|-------|-----------|--------|-------------|-------|--------|

"@ | Set-Content -Path $taskFile -Encoding UTF8
}

Write-Host "Planning bootstrap complete."

