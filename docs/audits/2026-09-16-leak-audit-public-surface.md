# Auditoría de fuga en la superficie pública — 2026-09-16

> **Repo:** GitCore (PRIVADO). Enumera rutas internas: no publicar.
> **Herramienta:** `scripts/swal-leak-gate.mjs --all --json` (gate canónico del protocolo)
> **Alcance:** repos `iberi22/*` PUBLIC con copia local en el workspace.

## Resultado

- **634 hallazgos** en **17 repos públicos** (8 críticos).
- Repos públicos auditados: **19**.
- 0 falsos positivos conocidos tras calibración (fixtures de test, plantillas de issues,
  roadmaps de producto y `.env*.example` quedaron excluidos).

## Por repositorio

| Repo público | Hallazgos | Críticos |
|---|---:|---:|
| `swal-desktop` | 257 | 0 |
| `worldexams` | 178 | 2 |
| `gestalt` | 54 | 6 |
| `swal-agent-rust` | 39 | 0 |
| `swal-files` | 23 | 0 |
| `gastronomic-open-standard-GOS` | 21 | 0 |
| `nido` | 15 | 0 |
| `atlas-core` | 12 | 0 |
| `OrionHealth` | 9 | 0 |
| `isar_agent_memory` | 8 | 0 |
| `portfolio-iberi22` | 5 | 0 |
| `github-sentinel-radar` | 4 | 0 |
| `swal-portal` | 3 | 0 |
| `iberi22` | 2 | 0 |
| `pisastyle` | 2 | 0 |
| `WebAuditMCP` | 1 | 0 |
| `edge-mesh` | 1 | 0 |

## Por causa

| Motivo | Casos |
|---|---:|
| Personal filesystem path | 189 |
| Internal Hermes harness state | 140 |
| Internal planning (PLANNING.md, TASK.md, tasks.json) must not be published | 108 |
| Internal wave issue bodies | 98 |
| Internal agent ledger cache | 19 |
| Runtime cache with absolute local paths | 11 |
| SQLite runtime journal | 8 |
| Internal agent routing map | 7 |
| Non-public architecture decisions | 7 |
| Internal multi-agent wave definitions | 7 |
| Internal feature detail ledger | 5 |
| Internal Jules agent memory | 5 |
| Xavier runtime cache (may hold agent memory) | 5 |
| Personal filesystem path (Windows) | 4 |
| Internal maturity scoring | 4 |
| Internal source reference | 3 |
| Internal token allocation | 3 |
| Internal session state | 2 |
| Internal task list | 2 |
| Local MCP config with absolute paths | 2 |
| Runtime database | 2 |
| Personal email | 1 |
| Ephemeral SDD specs are internal working state | 1 |
| Internal context log | 1 |

## Críticos

Journals SQLite de runtime y cachés de Xavier versionados en repos públicos.
Un WAL puede contener memoria recién escrita: tratarlos como material sensible.

| Repo | Archivo |
|---|---|
| `worldexams` | `.xavier/code_graph.db-shm` |
| `worldexams` | `.xavier/code_graph.db-wal` |
| `gestalt` | `.xavier/codebase.db-shm` |
| `gestalt` | `.xavier/codebase.db-wal` |
| `gestalt` | `.xavier/security.db-shm` |
| `gestalt` | `.xavier/security.db-wal` |
| `gestalt` | `metrics.db-shm` |
| `gestalt` | `metrics.db-wal` |

## Remediación por repo

```sh
./scripts/harden-public-repo.sh --check --repo <ruta>   # ver, no modifica
./scripts/harden-public-repo.sh --apply --repo <ruta>   # destrackear; NO commitea
# luego: revisar, commitear, pushear
```

## Consecuencias

1. Lo ya publicado sigue en el historial de git aunque se deje de trackear. Ignorar no despublica.
2. Toda credencial que haya estado expuesta necesita ROTACIÓN, no solo borrado.
3. La planificación interna vive en local (ignorada) o en el espejo privado: el protocolo
   exige `.gitcore/planning/` en todos los repos, así que en los públicos va ignorada, no ausente.

## Prevención (ya activa)

- Gate canónico `scripts/swal-leak-gate.mjs` (visibilidad-aware, fail-closed).
- Hook global `~/.git-hooks/{pre-commit,pre-push}` → `--staged` / `--push`.
- GitCore `scripts/hooks/pre-commit` corre el gate antes de atomicidad.
- `worldexams`: `core.hooksPath` apuntaba a una ruta Windows inexistente → sus hooks no corrían. Corregido.
- GitCore `pre-commit` e `install-hooks.sh` tenían CRLF → la atomicidad nunca se ejecutó. Normalizado a LF.

*Generado 2026-09-16 desde la corrida del gate.*
