---
name: gitcore-jules-issues
description: "TEMPLATE CANÓNICO UNIFICADO para crear GitHub Issues profesionales delegables a agentes autónomos (Jules). Unifica: gitcore-jules-issues, issue-creation-protocol, agent-issue-delegation, jules, wave-operations, swal-wave-execution. Versión 3.0 — Julio 2026."
version: 3.0.0
author: Hermes Agent + BELA
tags: [gitcore, jules, issues, template, canonical, unified, wave]
---

# GitCore Jules Issues — Template Canónico Unificado v3.0

> **Unifica**: `gitcore-jules-issues` + `issue-creation-protocol` + `agent-issue-delegation` + `jules` + `wave-operations` + `swal-wave-execution`
>
> **Propósito**: Crear issues que **agentes autónomos (Jules)** puedan ejecutar sin supervisión.
> Diseñado para **Sprints multi-agente**: 15 Jules concurrentes con file islands disjuntos.
>
> **Idioma**: Issues, PRs, docs, commits → SIEMPRE en inglés. Solo conversación con el usuario puede ser en español.

---

## ⚠️ Regla de Platino: Crear → Verificar → Releer → SOLO ENTONCES → Label jules

**Error histórico (Ola 2, Jul 2026):** Se aplicó label `jules` ANTES de verificar los bodies. Jules tomó issues incompletos. Corregirlos después no tuvo efecto.

### Protocolo Correcto (4 fases)

```
Fase 1: PLANIFICACIÓN (offline)
├── Definir 14-15 issues con file islands disjuntos
├── NO aplicar label jules
└── NO crear issues todavía

Fase 2: CREACIÓN (sin label jules)
├── Escribir bodies COMPLETOS en .hermes/olaN/body-XX.md
├── gh issue create --body-file body-XX.md --label olaN,wave-N
├── TODOS sin --add-label jules
└── Verificar que cada issue tiene TODAS las secciones del template

Fase 3: VERIFICACIÓN PRE-DISPATCH
├── python3 scripts/harness-file-islands.py  ← 0 conflictos
├── gh issue view <NUM> --json body | head -30  ← releer cada uno
├── Verificar: Current State (datos duros), ACs (comandos),
│   Files to Modify (con Risk), DO NOT touch, Merge Order
└── Si incompleto → gh issue edit <NUM> --body-file body-XX.md

Fase 4: DISPATCH (solo después de Fase 3)
├── for issue in N1 N2 N3; do
│     gh issue edit $issue --add-label jules
│   done
└── Jules los toma a TODOS simultáneamente
```

---

## 📦 PR Delivery Guard (Anti-Empty-PR) — OBLIGATORIO en TODO issue

**Error histórico (Wave-J, Ago 2026):** 4 issues (E2E tests) abrieron PRs con **0 archivos** — Jules no entregó código. Causa raíz: rutas relativas (`tests/foo.spec.ts`) que no existen desde la raíz del repo + sin verificación de entrega en los ACs.

### Reglas en el body del issue (TODAS obligatorias)

1. **Rutas ABSOLUTAS desde la raíz del monorepo**: SIEMPRE `apps/<app>/tests/...` o `packages/<pkg>/src/...`, NUNCA `tests/...` ni `lib/...` solos.
2. **Sección "PR Delivery Requirements"** (nueva sección obligatoria del template):
   ```
   ## PR Delivery Requirements (ANTI-EMPTY-PR)
   - [ ] `git status --porcelain` muestra los archivos nuevos/modificados ANTES de abrir el PR
   - [ ] `git diff --stat HEAD` lista los archivos (NO vacío)
   - [ ] El PR DEBE contener ≥1 archivo: verificar con `git ls-files` antes de push
   - [ ] SI el trabajo no se pudo completar: NO abrir PR — comentar el blocker en el issue
   ```
3. **AC de entrega verificable**: agregar al Acceptance Criteria:
   - [ ] `gh pr view <NUM> --json files --jq '.files | length'` — >= 1 (el PR contiene archivos)
   - [ ] `grep -c "test(" apps/shelf-inventory/tests/<file>.spec.ts` — >= N
4. **Anti-Hallucination Guard extra**:
   - "Crear el archivo en la ruta ABSOLUTA `apps/shelf-inventory/tests/<file>.spec.ts` (mkdir -p si hace falta). Verificar `ls -la apps/shelf-inventory/tests/<file>.spec.ts` antes de commitear."
   - "NUNCA abrir un PR vacío. Si hay un error que no puedes resolver, comenta en el issue en vez de abrir PR sin archivos."

### Verificación de entrega (harness, post-dispatch)

```bash
# 24h después del dispatch, verificar que cada issue tiene PR con archivos
for issue in N1 N2 N3; do
  pr=$(gh pr list --head "*" --json number,headRefName --jq ".[] | select(.headRefName | test(\"$issue\"))" | head -1)
  files=$(gh pr view $pr --json files --jq '.files | length' 2>/dev/null || echo "NO_PR")
  echo "#$issue → PR $pr: $files archivos"
done
# Si files = 0 o NO_PR → el issue falló → relaunch con label toggle (remove+add jules)
```

### Guard anti-falso-positivo (VERIFIED 2026-08-03, NIDO wave 1, PR #22)

**Síntoma:** PR con mensaje de commit que DESCRIBE el trabajo ("feat: implement 3D viewer — configured Scene3D.svelte, extruded walls...") pero `git show HEAD --name-only` solo lista `package.json`/`package-lock.json`. El código fuente NUNCA se commiteó (sesión falló a mitad, solo los package files staged se guardaron).

**Regla OBLIGATORIA en todo issue con código fuente:**
1. AC adicional: `git show HEAD --name-only | grep -cE "src/|lib/"` >= 1 (archivos fuente reales, no solo package.json)
2. AC adicional: el archivo CLAVE del feature debe estar modificado — ej. `git diff HEAD^ HEAD --name-only | grep -c "Scene3D.svelte"` >= 1
3. En PR Delivery Requirements añadir: "Verificar que `git show HEAD --name-only` lista LOS MISMOS archivos fuente que el título del PR describe. Si solo hay package.json/lock → el trabajo NO está entregado: NO abrir PR, seguir trabajando."
4. En Anti-Hallucination Guard: "El mensaje del commit debe reflejar archivos REALMENTE modificados — verificar con git status antes de commitear. Un commit cuyo mensaje describe cambios que el diff no contiene es un FALSE POSITIVE."

### Guard test-vacío (VERIFIED 2026-08-03, NIDO wave 1, issue #11)

**Síntoma:** PR mergeado donde los archivos de test entregados tienen **0 líneas** (archivos vacíos creados pero nunca llenados). El código del feature existe, los tests no.

**Regla OBLIGATORIA en todo issue que pide tests:**
1. AC adicional: `wc -l test/unit/<feature>.test.ts` >= 20 (archivo de test NO vacío)
2. AC adicional: `grep -c "describe(\|it(" test/unit/<feature>.test.ts` >= 3 (casos reales)
3. En Anti-Hallucination Guard: "Un archivo de test vacío NO cumple el AC. Si el archivo existe pero tiene 0 líneas, NO marcar la tarea como completa."

### Guard core-local (VERIFIED 2026-08-03, NIDO wave 1, issues #5/#7/#8)

**Síntoma:** 3 issues fallaron porque el body decía `npm install @swal/ui` pero @swal/ui es un paquete del MONOREPO local (no publicado en npm). El sandbox de Jules solo tiene el repo clonado → el install falla → el agente intenta FORKAR el core (`src/lib/swal-ui/`), lo que viola la regla de cores unificados.

**Regla OBLIGATORIA para issues que usan cores del monorepo (UI/mesh/memoria):**
1. ANTES de despachar: vender (copiar) el core dentro del repo (`packages/<core>/` o `src/lib/vendor/<core>/`) o añadir dep `file:../<core>` + commit de la copia
2. En el body: "El core <name> está vendored en <path> — importar desde ahí. PROHIBIDO crear una copia propia."
3. AC: `grep -c "swal-ui" package.json` >= 1 Y `ls src/lib/swal-ui/` NO existe (no fork)
4. En DO NOT touch: "No crear directorios de componentes UI propios; usar el vendored @swal/ui"

---

## Template Canónico — Secciones Obligatorias

Cada issue DEBE tener TODAS las secciones siguientes en ESTE orden exacto. Sin excepciones.

```
# [Ola N.XX] feat-feature-name — Human-Readable Title

> Ola N — [Foundation/Infra/Core/Biz/Polish].
> Labels: `ola{N}`, `wave-{N}` (sin `jules` todavía)

---

## Current State (MEDIBLE)
[Datos DUROS del estado actual — líneas, %, archivos, tests]
- File: `path/to/file.dart` (N lines, key functions: fn_a, fn_b)
- Feature: `feat-xyz` at N% in `.gitcore/features.json`
- Tests: N existing, N passing in `test/path/to/test.dart`
- Riverpod provider: `providerName` (file: path, line: XX)

## Desired State (DELTA)
[Cambios SECCIÓN POR SECCIÓN con líneas exactas]
- **Section A** (lines XX-YY): Add [specific class/function]
- **Section B** (lines ZZ-WW): Modify [specific behavior]
- **New file**: `path/to/new.dart` with [purpose and main class]
- **New test**: `test/path/to/new_test.dart` with [scenarios]

## 🌐 Web Research Required
**MANDATORY — 4-6 queries. El agente DEBE investigar antes de implementar.**
1. search: "[API/paquete Flutter/Dart específico 2026]"
2. search: "[patrón/alternativa de implementación]"
3. search: "[Riverpod/Drift/Flutter pattern específico]"
4. search: "[solución de error común para este tema]"

## 🔬 Agent Session Prompt
[INSTRUCCIÓN DIRECTA para el agente — qué explorar antes de codificar]
"Before implementing, please:
1. Research [topic X] — search the web for current best practices
2. Read and understand these existing files:
   - `path/to/existing.dart` — note the pattern used
   - `test/path/to/existing_test.dart` — understand the test setup
3. Check for any API changes in [package/crate] since the project was created
4. Document your findings before writing any code"

## Existing Code Patterns (DEBES seguir estos)
[Patrones EXACTOS del codebase que el agente DEBE imitar]
- `lib/vault/service.dart` → Riverpod Provider pattern + VaultService class
- `lib/bridge/cd_bridge.dart` → abstract class + Stub + Provider pattern
- `lib/core/crypto.dart` → VaultCrypto class with static factory methods
- `test/bridge/xavier_clavis_test.dart` → MockClient + ProviderScope test pattern

## Acceptance Criteria (VERIFICABLES POR COMANDO)
[Cada checkbox DEBE ser validable por comando, no por opinión]
- [ ] `dart analyze lib/path/to/file.dart` — 0 errors
- [ ] `grep -c "class TargetClass\|expected_pattern" lib/path/to/file.dart` >= 1
- [ ] `flutter test test/path/to/test.dart 2>&1 | grep "All tests passed"` — 1 match
- [ ] `flutter test 2>&1 | grep "Some tests failed"` — 0 matches (no regressions)

## Files to Modify
| File | Current State | Change | Risk |
|------|--------------|--------|------|
| `path/to/file.dart` | N lines, N functions | [specific change] | LOW/MED/HIGH |
| `test/path/to/test.dart` | N tests | Add N new test cases | LOW |

## DO NOT touch (Anti-Regression)
- `lib/vault/service.dart` — unless explicitly listed above
- `lib/core/crypto.dart` — unless explicitly listed above
- `.gitcore/features.json` — reconciled at wave end
- NO modificar `pubspec.yaml` a menos que se especifique
- NO crear archivos fuera de `lib/` o `test/` a menos que se especifique

## Anti-Hallucination Guard ⚠️
[Previene errores comunes — ≥4 puntos]
1. **READ before write**: Leer el archivo COMPLETO antes de modificarlo
2. **Match existing patterns**: Usar el mismo estilo que el código existente
3. **No inventar imports**: Verificar que los paquetes existen en pubspec.yaml
4. **Test patterns**: Usar `NativeDatabase.memory()` para Drift, `MockClient` para HTTP
5. **Dart analyze gate**: `dart analyze lib/` debe mantener 0 errors

## Verification
```bash
# Dart analyze
dart analyze lib/path/to/file.dart

# Tests específicos
LD_LIBRARY_PATH=/nix/store/*sqlite*/lib:$LD_LIBRARY_PATH flutter test test/path/to/test.dart

# Sin regresiones
LD_LIBRARY_PATH=/nix/store/*sqlite*/lib:$LD_LIBRARY_PATH flutter test 2>&1 | tail -3
```

## Dependencies & Merge Order
- **Depends on:** #N (reason)
- **Blocked by:** #M (reason)
- **Parallel with:** #P (different file islands)
- **Merge order within wave:** [1-14]
- **Expected effort:** [Small <1h / Medium 1-4h / Large 4h+]

## Failure Recovery
| If this happens | Action |
|----------------|--------|
| `dart analyze` fails | Fix errors, do NOT commit broken code |
| `flutter test` fails on sqlite3 | Try LD_LIBRARY_PATH; if still fails, it's env not code |
| File doesn't exist | Run `find . -name "filename" 2>/dev/null` |
| Test fails on new code | Fix test logic or implementation |
| PR conflicts with parallel work | Rebase on main, re-run verification |
| Riverpod provider type error | Check return types match overrides |
```

---

## Variante Foundry / Solidity (VERIFIED 2026-08-14, wave token core)

Cuando los issues son de smart contracts (Foundry), usar estos comandos en ACs/Verification en vez de dart/flutter:

```bash
# Build + tests
forge build                                   # 0 errores (warnings OK si son de params sin usar)
forge test                                    # "N passed, 0 failed" en la suite
forge test --match-path test/<File>.t.sol     # suite específica

# ACs típicos (verificables por comando)
grep -c "function setDEXPair" src/SWALToken.sol              >= 1
grep -c "Pausable" src/SWALToken.sol                          >= 1
wc -l test/<File>.t.sol                                       >= 20 (test no vacío)
grep -c "function test_" test/<File>.t.sol                    >= 3 (casos reales)
forge test 2>&1 | grep "0 failed"                             — 1 match (sin regresiones)

# Gas (no romper presupuesto)
forge test --gas-report | grep -A2 "Deployment Cost"          — reportar números

# ⚠️ Entorno NixOS: los comandos forge van con nix-shell
nix-shell -p foundry --run "forge test"
# ⚠️ Unicode: SOLIDITY NO acepta ñ/á/é en string literals — usar solo ASCII en mensajes
# ⚠️ forge-std: si no está en lib/, clonar: git clone --depth 1 https://github.com/foundry-rs/forge-std lib/forge-std
# ⚠️ NO commitear out/ ni cache/ (ya en .gitignore)
```

Reglas extra para contratos:
- **Estructura de archivos**: `src/<Contract>.sol` + `test/<Contract>.t.sol` (Foundry convention).
- **Current State**: citar líneas y funciones reales (`src/EmissionController.sol` ~230 lines, fn: claim/withdraw/...).
- **AC anti-falso-positivo**: `git show HEAD --name-only | grep -cE "src/|test/"` >= 1.
- **DO NOT touch**: no cambiar firmas de funciones usadas por otros contratos sin actualizar el caller; no tocar `foundry.toml` salvo que el issue lo diga.

---

## File Islands Disjuntos = Paralelismo Seguro

Dos issues son paralelizables SOLO si tocan conjuntos disjuntos de archivos. Verificar con:

```python
from hermes_tools import terminal
issues = {'#N1': ['src/file_a.rs'], '#N2': ['src/file_b.rs']}
for i1,f1 in issues.items():
    for i2,f2 in issues.items():
        if i1 < i2 and set(f1) & set(f2):
            print(f'❌ CONFLICT: {i1} y {i2} comparten archivos!')
print('✅ File islands verified')
```

## Merge Order Estratégico
1. Bug fixes / stubs (sin dependencias) → merge primero
2. Core infraestructura (bloquea a otros)
3. Features que dependen de core
4. Tests (pueden ir con features si mismo PR)
5. Docs / config (nunca rompen build)
6. features.json → SIEMPRE al final (after ALL PRs merged)
