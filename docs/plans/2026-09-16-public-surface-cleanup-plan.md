# Plan de limpieza y emparejamiento de la superficie pública

**Fecha:** 2026-09-16 · **Repo:** GitCore (PRIVADO) · **Estado:** propuesta para aprobación
**Origen:** hallazgos de `docs/audits/2026-09-16-leak-audit-public-surface.md`

> Este documento nombra rutas internas. No publicar.

---

## 0. Regla de visibilidad (fijada por BELA)

| Proyecto | Visibilidad | Hasta cuándo |
|---|---|---|
| `swal-econ` | **PRIVADA** | hasta el **lanzamiento del proyecto**, NO el de la red |
| Resto de cores/apps | según topología vigente | — |

**Consecuencia:** `swal-econ` puede trackear `.gitcore/planning/` con normalidad
(ya creado: `PLANNING.md`, `TASK.md`, `tasks.json`). La prohibición de publicar
planificación aplica a los **17 repos públicos**, no a `swal-econ`.

**Punto a confirmar:** "hasta el lanzamiento del proyecto" puede significar
(a) se vuelve público en ese hito, o (b) sigue privado y ese hito solo es la
referencia temporal. El plan asume **(b)** — seguir privado — hasta que BELA lo
diga explícitamente. Convertirlo en público antes de tiempo expone el diseño
económico y la estrategia de preventa.

---

## 1. Estado actual (medido, no estimado)

- **17 repos públicos**, **634 hallazgos**, **8 críticos**.
- **6 repos ya tienen material interno PUSHEADO** al remoto público.
- **0 secretos reales** en el historial auditado. Los matches de `gestalt` son un
  fixture de test (`assert!(contains_secret("sk-proj-…"))`).
- **`worldexams` YA remedió su incidente de secretos**: el commit `7560a81f4`
  ("clean exposed secrets, untrack env files…") hizo la purga. Hoy el historial
  devuelve **0 coincidencias** de `ghp_`, `sk-` largo y token de Telegram.
  Sus issues `ISSUE_196`/`ISSUE_221` quedaron como registro histórico.
  **Único cabo suelto:** si las credenciales de abril se rotaron de verdad. Eso no
  se puede verificar desde el repo.

### Tabla por repo

| # | Repo | Hallazgos | Crít. | Commits internos pusheados | Purga historial | Riesgo |
|---|---|---:|---:|---:|:--:|---|
| 1 | `worldexams` | 178 | 2 | **70** | Solo la de secretos (hecha); falta la de planning | 🔴 Alto |
| 2 | `swal-desktop` | 257 | 0 | **8** | Sí | 🔴 Alto |
| 3 | `gestalt` | 54 | 6 | **21** | Sí | 🔴 Alto |
| 4 | `OrionHealth` | 9 | 0 | **22** | Sí | 🟡 Medio |
| 5 | `swal-agent-rust` | 39 | 0 | **5** | Sí | 🟡 Medio |
| 6 | `swal-files` | 23 | 0 | **1** | No | 🟢 Bajo |
| 7 | `gastronomic-open-standard-GOS` | 21 | 0 | 0 | No | 🟢 Bajo |
| 8 | `nido` | 15 | 0 | 0 | No | 🟢 Bajo |
| 9 | `atlas-core` | 12 | 0 | 0 | No | 🟢 Bajo |
| 10 | `isar_agent_memory` | 8 | 0 | 0 | No | 🟢 Bajo |
| 11 | `portfolio-iberi22` | 5 | 0 | 0 | No | 🟢 Bajo |
| 12 | `github-sentinel-radar` | 4 | 0 | 0 | No | 🟢 Bajo |
| 13 | `swal-portal` | 3 | 0 | 0 | No | 🟢 Bajo |
| 14 | `iberi22` | 2 | 0 | 0 | No | 🟢 Bajo |
| 15 | `pisastyle` | 2 | 0 | 0 | No | 🟢 Bajo |
| 16 | `WebAuditMCP` | 1 | 0 | 0 | No | 🟢 Bajo |
| 17 | `edge-mesh` | 1 | 0 | 0 | No | 🟢 Bajo |

**Los 8 críticos** son journals SQLite (`.db-wal` / `.db-shm`) versionados:
`gestalt` (6, incluye `security.db-wal`) y `worldexams` (2, `.xavier/code_graph.db-*`).
Un WAL puede contener la memoria recién escrita: son datos, no solo un archivo de motor.

---

## 2. Principio de orden (no negociable)

```
1. CONTENER   → el gate ya bloquea; verificar que corre en todos lados
2. CLASIFICAR → interno real vs legítimo (evitar borrar lo que sí debe publicarse)
3. DESTRACKEAR→ dejar de publicar (local, reversible, sin reescribir historia)
4. PURGAR     → solo donde ya se pusheó Y el material lo justifica
5. ROTAR      → solo si hubo secreto real expuesto
6. VERIFICAR  → gate --all limpio + remoto confirmado
7. EMPAREJAR  → .gitignore, CI, protocolo, para que no vuelva
```

**Por qué este orden:** destrackear es reversible y barato; purgar historial es
destructivo (reescribe, exige force-push, rompe clones y puede invalidar PRs
abiertos). Nunca se purga antes de haber clasificado.

---

## 3. Fases

### Fase 0 — Contener (hecho) ✅
- Gate canónico `scripts/swal-leak-gate.mjs` activo.
- Hooks globales `~/.git-hooks/{pre-commit,pre-push}` apuntando al gate.
- `worldexams` `core.hooksPath` corregido; su pre-commit encadena gate + guard propio.
- GitCore `pre-commit` normalizado a LF y ahora corre el gate.

**Verificación pendiente:** confirmar que cada uno de los 17 repos ejecuta el gate.
Medido hoy: **14 usan el hooks global** (`/home/belal/.git-hooks`); **3 usan `.husky`
propio** (`worldexams`, `gastronomic-open-standard-GOS`, `pisastyle`) y hay que
revisarlos uno a uno (`pisastyle` tiene además `.husky/` local sin usar, porque su
`hooksPath` apunta al global).

### Fase 1 — Clasificar los 634 hallazgos
No todos son fuga. Tres categorías:

| Categoría | Ejemplo | Acción |
|---|---|---|
| **Interno real** | `.gitcore/planning/`, `.hermes/`, `.atl/`, `.jules/`, `.xavier/`, wave bodies | Destrackear |
| **Legítimo** | `docs/ROADMAP.md` de producto, `docs/SRS/**`, `.github/ISSUE_TEMPLATE/` | Mantener (ya allowlisted) |
| **PII accidental** | `/home/belal/...`, `C:\Users\belal\...` en scripts y tests | Corregir el archivo (usar rutas relativas), no solo ignorar |

Salida de la fase: lista por repo de *archivo → categoría → acción*, revisada a mano.
**La PII no se arregla ignorando**: un script con `/home/belal/...` hardcodeado está
roto para cualquier otro usuario además de filtrar. Se reescribe.

### Fase 2 — Destrackear (los 17, riesgo ascendente)
Empezar por los de menos riesgo para validar el procedimiento.

```sh
./scripts/harden-public-repo.sh --check --repo <ruta>   # ver qué está publicado
./scripts/harden-public-repo.sh --apply --repo <ruta>   # .gitignore + git rm --cached
# revisar diff → commit → push
```

Orden: 17→16→15→14→13→12→10→9→8→11→7→6→5→4→3→2→1.

**Ojo con `worldexams`:** tiene 160 archivos de planning y ramas de contenido activas
(`bundle-batch-20260914-213102`). Destrackear ahí puede chocar con el flujo de Jules.
Hacerlo en una rama propia y con el pipeline pausado.

### Fase 3 — Purga de historial (solo los 5 que la justifican)
Esta fase **la decide BELA repo por repo**. `worldexams` ya purgó su parte de
secretos; lo que le falta es la de planificación interna.

| Repo | ¿Purgar? | Razón |
|---|---|---|
| `gestalt` | **Sí** | 6 críticos: `security.db-wal` puede contener datos sensibles |
| `worldexams` | **Sí, segunda pasada** | 70 commits con 160 archivos de planning; la purga de secretos ya se hizo |
| `swal-desktop` | **Probable** | 257 hallazgos, incluye 1 email personal y **137 rutas en un solo archivo** (`eww/eww.yuck`) |
| `OrionHealth` | Sí | 22 commits con planning |
| `swal-agent-rust` | Sí | 36 archivos de `.hermes/` |
| `swal-files` | **No** | 1 commit; destrackear basta, el material es inocuo |

Método: `git filter-repo` (no `filter-branch`). Requiere:
1. Backup completo del repo (bundle) **antes**.
2. Ventana sin PRs abiertos — `worldexams` tiene **5 PRs abiertos y 100 ramas
   remotas**: purgar ahí en caliente rompe todo.
3. Coordinación si hay forks o clones: todos deben re-clonar.
4. `git push --force-with-lease`.
5. **Refrescar los objetos**: un force-push no borra los objetos del remoto de
   inmediato; hay que pedir a GitHub el *garbage collection* o recrear el repo.

**Advertencia honesta:** purgar no garantiza el olvido. Si alguien clonó o si hay
forks, el material persiste. Para material verdaderamente sensible, la única
respuesta completa es **rotar el secreto**, no borrarlo.

### Fase 4 — Rotación
El historial auditado está **limpio de credenciales reales** y `worldexams` ya
purgó lo suyo. Queda **una sola verificación humana**, que no se puede hacer desde
el repo: confirmar que las credenciales del incidente de abril (GitHub PAT, OpenAI
key, Telegram bot token, `SUPABASE_SERVICE_ROLE_KEY`) fueron **rotadas** en sus
paneles. Si no hay constancia de rotación, se rotan por precaución: el costo de
rotar es bajo comparado con el de una credencial viva.

### Fase 5 — Emparejar (que no vuelva)
1. `.gitignore`: `harden-public-repo.sh` ya inserta el fragmento marcado. Verificar
   que quedó en los 17.
2. **CI como red de seguridad:** los hooks son locales y bypasseables
   (`--no-verify`). Añadir un job que corra `node scripts/swal-leak-gate.mjs --all`
   en GitHub Actions de cada repo público. Sin esto, un agente o un clon sin hooks
   reintroduce la fuga.
3. `swal-set-repos-private.ps1` existe en GitCore pero está **sin trackear**: hay
   que revisarlo y decidir si entra al protocolo o se retira.
4. Documentar en `AGENTS.md` de cada repo público (ya hecho para GitCore) la regla
   y el comando de auditoría.

### Fase 6 — Estado del repo GitCore
GitCore acumula **67 cambios sin commitear**, casi todos preexistentes (workflows
borrados, `.gitcore/features.json` eliminado, `.cursorrules` modificado). No son
parte de esta tarea. **Decisión necesaria:** revisar y commitear lo correcto,
revertir lo accidental, antes de que un `git add -A` mezcle todo.

---

## 4. Decisiones que solo puede tomar BELA

| # | Decisión | Impacto |
|---|---|---|
| D-1 | ¿`swal-econ` se vuelve público en el lanzamiento del proyecto, o sigue privado? | Define si la planificación que acabo de crear será o no publicable |
| D-2 | ¿Se purga historial en `gestalt`, `swal-desktop`, `OrionHealth`, `swal-agent-rust` y la 2ª pasada de `worldexams`? | Purga = force-push, rompe clones y PRs; no purgar = el material queda recuperable |
| D-3 | ¿Se confirma la rotación de las credenciales del incidente de abril en `worldexams`? | No se puede verificar desde el repo; si no hay constancia, rotar por precaución |
| D-4 | ¿Se pausa el pipeline de `worldexams` durante su limpieza? | **100 ramas remotas y 5 PRs abiertos**: hacerlo en caliente puede romper la ola de contenido |
| D-5 | ¿CI anti-fuga obligatorio en los 17 repos? | Es la única defensa real contra `--no-verify` y clones sin hooks |
| D-6 | ¿Qué se hace con los 67 cambios de GitCore? | Evita mezclar trabajo ajeno con esta limpieza |

---

## 5. Estimación y secuencia

| Fase | Esfuerzo | Depende de |
|---|---|---|
| 0 Contener | hecho | — |
| 1 Clasificar | 1 sesión de revisión | — |
| 2 Destrackear | 17 commits (uno por repo) | D-4 |
| 3 Purga | 6 operaciones destructivas + backups | D-2 |
| 4 Rotación | 1 sesión de verificación | D-3 |
| 5 Emparejar | 17 PRs de CI + gitignore | D-5 |
| 6 GitCore | 1 sesión de triage | D-6 |

**Camino crítico:** Fase 1 → 2 → (3). La Fase 2 sola ya detiene la fuga hacia
adelante; la Fase 3 solo corrige el pasado.

---

## 6. Riesgos del propio plan

| Riesgo | Mitigación |
|---|---|
| `harden-public-repo.sh --apply` borra del índice algo que sí debía publicarse | Revisar el diff antes de cada commit; los allowlisted (`features.json`, `docs/SRS`) están excluidos |
| La purga rompe PRs abiertos de Jules | Ventana sin PRs; `--force-with-lease`; avisar antes |
| Un agente reintroduce la fuga con `--no-verify` | Fase 5.2 (CI), que es la defensa real |
| Corregir PII rompe scripts que dependen de rutas absolutas | Revisar cada archivo; usar `$HOME` o rutas relativas y probar |
| Tratar `docs/ROADMAP.md` como fuga y borrar documentación legítima | Ya está allowlisted; no tocar |
