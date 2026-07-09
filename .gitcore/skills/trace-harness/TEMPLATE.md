# Trace Harness -- Template de Adopcion

> Instrucciones para adoptar el pipeline de traceabilidad SRS en un proyecto SWAL nuevo.

## Variables a Reemplazar

| Variable | Descripcion | Ejemplo |
|----------|-------------|---------|
| {{PROJECT_NAME}} | Nombre del proyecto | MiProyecto |
| {{PROJECT_PATH}} | Ruta absoluta local | E:\\scripts-python\\MiProyecto |
| {{REPO}} | Repo en GitHub | iberi22/mi-proyecto |
| {{XAVIER_PORT}} | Puerto de Xavier | 8006 |
| {{XAVIER_TOKEN}} | Token de Xavier | Desde .env |

## Pasos de Adopcion

### 1. Copiar template

```bash
cp -r .gitcore/skills/trace-harness/ {{PROJECT_PATH}}/.gitcore/skills/trace-harness/
```

### 2. Reemplazar variables

En todo `.gitcore/skills/trace-harness/`, reemplazar los {{VARIABLES}}.

```bash
python -c "
import os
for root, dirs, files in os.walk('.gitcore/skills/trace-harness'):
    for f in files:
        path = os.path.join(root, f)
        content = open(path).read()
        content = content.replace('{{PROJECT_NAME}}', 'MiProyecto')
        content = content.replace('{{PROJECT_PATH}}', 'E:\\scripts-python\\MiProyecto')
        content = content.replace('{{REPO}}', 'iberi22/mi-proyecto')
        open(path, 'w').write(content)
"
```

### 3. Crear estructura SRS (Fase 0)

```bash
mkdir -p docs/SRS
# Crear REQUIREMENTS.md con IEEE 830 reducido
# Copiar features.json desde GitCore, editar para el proyecto
```

### 4. Configurar .env

```bash
echo XAVIER_TOKEN=*** > .env
echo XAVIER_PORT=8006 >> .env
```

### 5. Primer scan

```bash
python .gitcore/harness/scan.py
```

### 6. GH Action (opcional)

Copiar `.github/workflows/harness-scan.yml` desde GitCore, reemplazar paths.

### 7. Verificar Xavier

```bash
curl -s http://localhost:8006/health
```

## Multi-Proyecto

Para adoptar en N proyectos:

```bash
PROYECTOS=("Gestalt" "ManteniApp" "WorldExams")
for proyecto in "${PROYECTOS[@]}"; do
    cp -r .gitcore/skills/trace-harness/ /ruta/$proyecto/.gitcore/skills/trace-harness/
    python scripts/adoptar-harness.py --proyecto "$proyecto" --ruta "/ruta/$proyecto"
done
```

## Verificacion

```bash
echo "SKILL: $(test -f .gitcore/skills/trace-harness/SKILL.md && echo OK || echo FALTA)"
echo "SRS: $(test -d docs/SRS && echo OK || echo FALTA)"
echo "features: $(test -f .gitcore/features.json && echo OK || echo FALTA)"
echo "scan: $(test -f .gitcore/harness/scan.py && echo OK || echo FALTA)"
echo "Xavier: $(curl -s -o /dev/null -w '%{http_code}' http://localhost:8006/health)"
```
