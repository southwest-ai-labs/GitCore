# HANDOFF — GitCore + WorldExams: integración a main y limpieza de ramas

**Fecha:** 2026-09-17 · **Estado:** reconocimiento hecho, trabajo NO iniciado
**Objetivo:** dejar ambos repos con todo integrado en `main` y solo las ramas `main` + `develop`.
**Ejecutor:** sesión nueva, rol orquestador + subagentes.

> Este archivo es estado interno. GitCore es PRIVADO; no publicar.

---

## 1. GitCore (PRIVADO, default=`main`)

### Estado verificado
| Dato | Valor |
|---|---|
| Commit sin pushear | `1392f76 feat(protocol): unified anti-leak gate + public repo hardening` |
| Ramas locales | 3 → `main`, `feat/features-v2-schema-and-migration-3656937224942937906`, `pr-257` |
| Ramas remotas | 20 (dependabot ×9, jules/docs/fix/refactor ×5, `living-context/main`, más) |
| `develop` | **NO existe** → hay que crearla |
| Sin commitear | **58 archivos**: 21 borrados, 10 modificados, 27 untracked |

### Los 58 sin commitear — interpretación
- **21 borrados = migración INTENCIONAL a protocolo 3.9.** Los 20 workflows de
  `.github/workflows/` se movieron a `.github/workflows.disabled/` (que ya existe,
  con 20 archivos, y está untracked). El protocolo 3.9 dice literalmente:
  *"GitHub Actions disabled by default (workflows live in `.github/workflows.disabled/`)"*.
  También se borró `.gitcore/features.json` (reemplazado por `.gitcore/features/`, 1 JSON por feature).
  **NO revertir esto: es el estado objetivo.** Falta commitearlo.
- **10 modificados:** `.cursorrules`, `.git-core-protocol-version`, `.gitcore/planning/{PLANNING,TASK}.md`,
  `.windsurfrules`, `CHANGELOG.md`, `README.md`, `SRC.md`, `VERSION`, `scripts/check-protocol-update.ps1`.
- **27 untracked** (a integrar): `.agents/skills/gitcore-{jules-issues,swal-workflow}/`, `.atl/`,
  `.gitcore/{MANIFEST.json,PROTOCOL_REFERENCE.md,docs/,features/,implementation-score.json,planning/tasks.json,scripts/,skill-registry.json}`,
  `.github/workflows.disabled/`, `.github/issues/`, `docs/SWAL*`, `package/`, `templates/{SRC,SRS,features}/`,
  y 5 scripts `swal-*.ps1|py`.

### Trampa
`.atl/` y `.gitcore/skill-registry.json` son cachés de runtime con rutas absolutas. En un repo
**privado** el gate no los bloquea, pero conviene ignorarlos igual (están en la plantilla).

---

## 2. WorldExams (PÚBLICO)

### Estado verificado
| Dato | Valor |
|---|---|
| Ramas locales | **93** (31 `bundle-*`, 29 `feat/*`, 4 `integration/wave-*`, 4 `feat/c7-*`, 4 `preserve/*`, `fix/latex`, `main`) |
| Ramas remotas | **100** (57 ya mergeadas en `main`) |
| `develop` | **SÍ existe** (local + `origin/develop` + `org-origin/develop`) |
| Remotos | `origin` = iberi22/worldexams · `org-origin` = world-exams/world-exams.github.io |
| PRs abiertos | **5**, todos `MERGEABLE`: #1372/#1371/#1370/#1369 (DRAFT, bundle/jules) + #1300 (dependabot, no draft) |
| Sin upstream | 27 ramas locales |
| HEAD | `main` en `53d5a6bd2 chore(security): untrack nested .jules/ agent memory` |
| Sin commitear | **22 untracked**: 10 bundles (W30-W34 CO G5) + 12 packs generados (`co-week-30..34-*`) + `apps/swal-lab/` |

### Trampa crítica
**Hay automation activa.** Crea ramas `bundle-batch-<timestamp>` y cambia el checkout solo.
En esta sesión creó `bundle-batch-20260917-113125` y movió HEAD tres veces. Ya se perdió trabajo
una vez (mis commits quedaron en una rama y el checkout saltó a otra). **Pausar el pipeline antes de tocar ramas.**

### Trampa 2
Los 10 bundles + 12 packs del working tree son **contenido del automation**, no basura. La política
del repo exige que los bundles entren por PR con sus packs. Backup ya hecho en
`/tmp/opencode/wx-bundles-backup/` (10 `.md`).

### Trampa 3
`org-origin` es otro repo (`world-exams/world-exams.github.io`). Sus ramas cuentan en los conteos.
Decidir si se limpia también o queda fuera de alcance.

---

## 3. Orden obligatorio (no negociable)

```
1. PAUSAR automation de worldexams
2. GitCore: cerrar los 58 cambios → push del commit 1392f76 + integración
3. GitCore: crear develop desde main
4. WorldExams: resolver los 5 PRs (mergear o cerrar con evidencia)
5. WorldExams: integrar lo que falte a main
6. WorldExams: borrar ramas (locales + remotas), conservar main + develop
7. Verificar gate + remoto en ambos
```

**Por qué este orden:** borrar la rama de un PR abierto lo deja huérfano. Los PRs se resuelven ANTES
de la limpieza. Y no se borra nada hasta que `main` tenga todo lo que valga.

---

## 4. Criterios de aceptación

- [ ] GitCore: `git status` limpio, 0 commits sin pushear, solo `main` + `develop` (local y remoto).
- [ ] GitCore: `develop` creada desde `main` y pusheada; default branch sigue siendo `main`.
- [ ] WorldExams: `git status` limpio en `main`, 0 commits sin pushear.
- [ ] WorldExams: los 5 PRs resueltos (mergeados o cerrados con motivo documentado).
- [ ] WorldExams: solo `main` + `develop` local y en `origin` (y `org-origin` si entra en alcance).
- [ ] Ambos: `node $SWAL_ROOT/periferia/GitCore/scripts/swal-leak-gate.mjs --all` → `Zero leaks`.
- [ ] Ningún contenido válido perdido: bundles y features preservados vía su flujo.
- [ ] Backup verificable antes de cualquier borrado destructivo.

---

## 5. Estrategia de subagentes (orquestador + N)

| Fase | Subagente | Tarea | Paralelizable |
|---|---|---|---|
| A | — | Pausar automation; inventariar ramas por antigüedad/merge | No |
| B | `general` | GitCore: clasificar los 58 cambios (intencional vs accidental) y agrupar en commits coherentes | No |
| C | `general` | WorldExams: analizar los 5 PRs (diff, CI, si aportan valor) y recomendar merge/close | Sí, con D |
| D | `general` | WorldExams: clasificar las 193 ramas (merged / unmerged-con-valor / descartable) | Sí, con C |
| E | — | Ejecutar merges y borrados (secuencial, requiere confirmación) | No |
| F | `general` | Verificación independiente: gate + remoto + integridad de contenido | No |

**Regla anti-conflicto:** B y C/D no tocan los mismos archivos (repos distintos) → paralelo OK.
Los borrados de ramas NO se paralelizan: un `git branch -D` erróneo es irreversible.

---

## 6. Comandos de verificación

```sh
# Gate canónico
SWAL_ROOT="${SWAL_ROOT:-$HOME/proyectosSWAL}"
node "$SWAL_ROOT/periferia/GitCore/scripts/swal-leak-gate.mjs" --all

# Estado de ramas
git for-each-ref --format='%(refname:short) %(upstream:short)' refs/heads | awk '$2==""'
git branch -r --merged origin/main | grep -v 'origin/HEAD\|origin/main'
gh pr list --state open --json number,title,isDraft,mergeable

# Backup antes de borrar
git bundle create /tmp/opencode/<repo>-$(date +%F).bundle --all
```

---

## 7. Contexto de la sesión anterior (2026-09-16/17)

Se limpió la superficie pública de fuga interna: **634 hallazgos / 17 repos → 0**, con remoto y local
limpios y 0 commits pendientes. El gate canónico vive en `scripts/swal-leak-gate.mjs` y reemplaza dos
gates divergentes. Se arreglaron 6 bugs de infraestructura, entre ellos hooks no ejecutables (GOS,
shelf, tiktboost, gara-g) y CRLF en el pre-commit de GitCore que impedía que la validación de
atomicidad corriera en Linux.

**Decisión tomada:** NO purgar historial. Evidencia: 0 credenciales reales, 0 emails personales,
0 dinero, 0 datos de clientes en el historial auditado.

**Intocables:** `clientes/`, `archivo/`, `externos/`, y **VeedurIA** (instrucción explícita de BELA).

Detalle completo en Xavier: `projects/swal/security/limpieza-superficie-publica-completada-2026-09-17`
