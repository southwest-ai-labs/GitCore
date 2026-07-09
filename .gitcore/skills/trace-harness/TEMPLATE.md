# Template de Adopción — Trace Harness

> Usa este template para adoptar el trace-harness en cualquier proyecto SWAL.

## Variables de Reemplazo

| Variable | Ejemplo | Descripción |
|----------|---------|-------------|
| `{{PROJECT_NAME}}` | `GitCore` | Nombre del proyecto |
| `{{PROJECT_PATH}}` | `E:\scripts-python\GitCore` | Ruta absoluta |
| `{{REPO}}` | `iberi22/GitCore` | Repo GitHub |
| `{{XAVIER_PORT}}` | `8006` | Puerto Xavier |

## Pipeline de Adopción

### Paso 1: Copiar estructura

```bash
cp -r .gitcore/skills/trace-harness/ .gitcore/skills/{{PROJECT_NAME}}-harness/
# Editar variables en SKILL.md
```

### Paso 2: Copiar scripts

```bash
cp scripts/mapa-tecnico.py scripts/enlazar-srs.py scripts/drift-detector.py scripts/auto-roles.py /nuevo/proyecto/scripts/
```

### Paso 3: Crear SRS

Crear `docs/SRS/REQUIREMENTS.md` con los requisitos del proyecto (mínimo 1, ideal 3-7).

### Paso 4: Configurar GH Action

```yaml
# .github/workflows/harness-scan.yml
name: Harness Scan
on:
  push:
    branches: [main]
  schedule:
    - cron: "0 6 * * *"
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python scripts/mapa-tecnico.py
      - run: python scripts/enlazar-srs.py
```

### Paso 5: Verificar

```bash
python scripts/mapa-tecnico.py
python scripts/enlazar-srs.py
python scripts/drift-detector.py --offline
python scripts/auto-roles.py --all
python .gitcore/harness/orionhealth-scan.py
```

## Métricas Esperadas

| Métrica | Baseline | Target |
|---------|----------|--------|
| Entries escaneadas | Depende del proyecto | — |
| Synced ratio | 80%+ | 100% |
| GH Action funcional | Sí | Sí |
| Xavier sync | Sí | Sí |

## Referencia: Pipeline GitCore (iberi22/GitCore, b997f8e)

- 161 entries escaneadas
- 7/7 REQ-IDs vinculados
- 100% synced ratio
- 4 scripts de harness
- GH Action post-merge + cron diario

---

*Trace Harness Template v3.7.1 | 2026-07-09*
