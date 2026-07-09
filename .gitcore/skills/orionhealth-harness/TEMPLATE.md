# OrionHealth Harness -- Template de Adopcion

> Instrucciones para adoptar el pipeline de traceabilidad SRS en un proyecto SWAL nuevo.

## Variables a Reemplazar

| Variable | Descripcion | Ejemplo |
|----------|-------------|---------|
| {{PROJECT_NAME}} | Nombre del proyecto | GitCore |
| {{PROJECT_PATH}} | Ruta absoluta local | E:\\scripts-python\\GitCore |
| {{REPO}} | Repo en GitHub | iberi22/GitCore |
| {{XAVIER_PORT}} | Puerto de Xavier | 8006 |
| {{XAVIER_TOKEN}} | Token de Xavier | Desde .env o Credential Manager |

## Pasos de Adopcion

### 1. Copiar template al proyecto destino

```bash
# Desde el repo GitCore (origen canonical), copiar al proyecto destino
cp -r .gitcore/skills/orionhealth-harness/ {{PROJECT_PATH}}/.gitcore/skills/orionhealth-harness/
```

### 2. Reemplazar variables

En todo el directorio `.gitcore/skills/orionhealth-harness/`, reemplazar:
- {{PROJECT_NAME}} -> nombre del proyecto
- {{PROJECT_PATH}} -> ruta absoluta
- {{REPO}} -> iberi22/<repo>
- {{XAVIER_PORT}} -> 8006 (default)
- {{XAVIER_TOKEN}} -> token real

```bash
# Ejemplo con sed (Linux/Unix) o Python (Windows):
python -c "
import os
for root, dirs, files in os.walk('.gitcore/skills/orionhealth-harness'):
    for f in files:
        path = os.path.join(root, f)
        content = open(path).read()
        content = content.replace('{{PROJECT_NAME}}', 'MiProyecto')
        content = content.replace('{{PROJECT_PATH}}', 'E:\\scripts-python\\MiProyecto')
        content = content.replace('{{REPO}}', 'iberi22/mi-proyecto')
        open(path, 'w').write(content)
"
```

### 3. Crear estructura SRS base (Fase 0)

```bash
# Crear docs/SRS/
mkdir -p docs/SRS

# Crear REQUIREMENTS.md con IEEE 830 reducido (7 requisitos minimos):
cat > docs/SRS/REQUIREMENTS.md << 'EOF'
# Software Requirements Specification -- {{PROJECT_NAME}}

## REQ-001: [Nombre del requisito]
- Estado: Synced/Drifted/Orphan/Ghost
- Prioridad: Alta/Media/Baja
- Categoria: Funcional/No-Funcional
- Archivos relacionados: [paths]
- Ultima actualizacion: YYYY-MM-DD
EOF

# Crear ARCHITECTURE.md con mapa ARQ<->REQ
cat > docs/SRS/ARCHITECTURE.md << 'EOF'
# Arquitectura del Sistema -- {{PROJECT_NAME}}

## Mapa Arquitectura <-> Requisitos
| Componente | Funcion | REQ-ID |
|------------|---------|--------|
EOF

# Copiar features.json template desde GitCore
cp ../GitCore/.gitcore/features.json .gitcore/features.json
# Editar features para el proyecto
```

### 4. Configurar variables de entorno

```bash
# .env en raiz del proyecto
echo "XAVIER_TOKEN=<token>" >> .env
echo "XAVIER_PORT=8006" >> .env
```

### 5. Ejecutar primer scan

```bash
python .gitcore/harness/orionhealth-scan.py
```

### 6. Crear GH Action (opcional, recomendado)

Copiar `.github/workflows/harness-scan.yml` desde GitCore, reemplazar paths.

### 7. Verificar integracion con Xavier

```bash
# Health check
curl -s http://localhost:8006/health

# Test de memoria
python scripts/sync-to-xavier.py test
```

## Integracion con el SDLC existente

### Si el proyecto YA tiene CI/CD:
- Agregar step post-merge: `python .gitcore/harness/orionhealth-scan.py`
- No reemplazar CI existente, solo agregar validacion

### Si el proyecto NO tiene CI/CD:
- Usar harness-scan.yml como CI inicial
- Extender gradualmente

### Si el proyecto usa otro lenguaje de scripting:
- El harness espera Python 3.14+
- Los agentes pueden invocar scripts en cualquier lenguaje via @protocol-codex
- Pero los scripts del harness (scanner, sync, drift) deben ser Python

## Multi-Proyecto

Para adoptar en N proyectos:

```bash
# Lista de proyectos
PROYECTOS=("Gestalt" "ManteniApp" "WorldExams" "Synapse")

for proyecto in "${PROYECTOS[@]}"; do
    echo "=== Adoptando $proyecto ==="
    # Copiar template
    cp -r .gitcore/skills/orionhealth-harness/ /ruta/a/$proyecto/.gitcore/skills/orionhealth-harness/
    # Reemplazar variables
    python scripts/adoptar-harness.py --proyecto "$proyecto" --ruta "/ruta/a/$proyecto"
done
```

## Verificacion Post-Adopcion

```bash
# Checklist
echo "1. SKILL.md existe: $(test -f .gitcore/skills/orionhealth-harness/SKILL.md && echo SI || echo NO)"
echo "2. docs/SRS/ existe: $(test -d docs/SRS && echo SI || echo NO)"
echo "3. features.json existe: $(test -f .gitcore/features.json && echo SI || echo NO)"
echo "4. harness existe: $(test -f .gitcore/harness/orionhealth-scan.py && echo SI || echo NO)"
echo "5. Xavier responde: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:8006/health)"
```

## Troubleshooting

| Problema | Causa | Solucion |
|----------|-------|----------|
| scan-report.json vacio | Scanner no ejecutado | python orionhealth-scan.py |
| Xavier 401 | Token invalido | Verificar .env y Credential Manager |
| GH Action falla | Paths incorrectos | Revisar paths en workflow YAML |
| features.json no se actualiza | Script no integrado en CI | Agregar step post-merge |
| PowerShell pipes rotos | Sandbox interpreta $ | Usar Python en vez de PS |
