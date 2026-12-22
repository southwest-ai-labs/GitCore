# Git-Core Protocol v3.7.0

> Protocolo de workflow para desarrollo asistido por IA.  
> **Versión actual: 3.8.0** — SWAL private era (repos private, GH Actions off, SRS+SRC mandatory).  
> Política: [`docs/SWAL_PRIVATE_ERA.md`](docs/SWAL_PRIVATE_ERA.md)
> Sin CLI propietario. Solo git + gh. Memoria via xavier (localhost:8006).

## Quick Start

```bash
cd mi-proyecto
cp -r path/to/GitCore/.gitcore .
cp path/to/GitCore/.github/workflows .
git commit -m "chore: adopt GitCore v3.7.0"
```

## Core Principles
1. **Issues** = long-term state
2. **TASK.md** = session state
3. **git + gh** = primary interface
4. **xavier** = memory system
5. **Commits** = conventional (conventionalcommits.org)

## Version
**3.7.0** (2026-07-08)

## SWAL goal

Protocol consumers keep `.gitcore/docs/SWAL_GOAL.md`, which `gitcore-update.ps1` installs from `package/consumer/docs/`. See `docs/SWAL_PRIVATE_ERA.md`.

