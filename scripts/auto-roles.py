#!/usr/bin/env python3
"""
auto-roles.py (Fase 4) — Agent Roles automatizados para el Trace Harness

Roles creados como GH Actions + label automator:
  @rastreador    -> detecta orphan functions + crea issues (label: needs-trace)
  @redactor      -> PR de actualizacion SRS (label: needs-srs-update)
  @arqueologo    -> resume commits recientes en comentario de issue (label: needs-summary)

Uso:
    python scripts/auto-roles.py --role rastreador     # Modo standalone
    python scripts/auto-roles.py --role redactor       # Actualiza SRS
    python scripts/auto-roles.py --role arqueologo     # Resume commits
    python scripts/auto-roles.py --all                  # Corre los 3 en secuencia
"""

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(os.environ.get("PROJECT_PATH", os.getcwd()))
PROJECT_NAME = os.environ.get("PROJECT_NAME", ROOT.name)

MAPA_PATH = ROOT / ".gitcore" / "srs" / "mapa-tecnico.json"
SRS_PATH = ROOT / "docs" / "SRS" / "REQUIREMENTS.md"
SRS_STATUS_PATH = ROOT / ".gitcore" / "srs" / "srs-status.json"


# ──────────────────────────────────────────────
# RASTREADOR — detecta orphan functions
# ──────────────────────────────────────────────

def role_rastreador():
    """Detectar entries orphan (codigo sin REQ-ID) y funciones sin referencias."""
    print("[@rastreador] Buscando orphan entries...")
    mapa = json.load(open(MAPA_PATH, encoding="utf-8"))
    entries = mapa["entries"]

    # 1. Entries sin REQ-ID
    orphan_by_req = [e for e in entries if not e.get("req_ids")]
    # 2. Entries orphan (status)  
    orphan_by_status = [e for e in entries if e.get("status") == "orphan"]

    results = {
        "role": "rastreador",
        "project": PROJECT_NAME,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "entries_sin_req_id": len(orphan_by_req),
        "entries_orphan_status": len(orphan_by_status),
        "top_orphan": [],
        "suggestions": [],
    }

    # Top 15 entries sin REQ-ID (mas relevantes)
    for e in orphan_by_req[:15]:
        results["top_orphan"].append({
            "id": e["id"],
            "name": e["name"],
            "file": e["file"],
            "type": e["type"],
        })

    # Sugerencias
    if orphan_by_req:
        results["suggestions"].append(
            f"{len(orphan_by_req)} entries sin REQ-ID. Sugerencia: crear issues con label 'needs-trace' para cada archivo sin traceabilidad."
        )
    if orphan_by_status:
        results["suggestions"].append(
            f"{len(orphan_by_status)} entries marcadas como 'orphan' (ruta no existe en disco). Sugerencia: revisar features.details/ y actualizar mapa."
        )

    # Crear issue via gh si es posible TODO masivo
    print(f"  Entries sin REQ-ID: {len(orphan_by_req)}")
    print(f"  Orphan status: {len(orphan_by_status)}")
    if orphan_by_req:
        top = orphan_by_req[0]
        print(f"  Muestra: {top['id']} {top['name']} ({top['file']})")

    return results


# ──────────────────────────────────────────────
# REDACTOR — actualiza SRS con nuevas features
# ──────────────────────────────────────────────

def role_redactor():
    """Actualizar el SRS con entries nuevas que deberian tener REQ-ID."""
    print("[@redactor] Revisando SRS para actualizacion...")
    mapa = json.load(open(MAPA_PATH, encoding="utf-8"))
    entries = mapa["entries"]

    # Detectar archivos que aparecieron recientemente y no tienen REQ-ID
    # (git diff contra la version anterior del mapa si existe)

    results = {
        "role": "redactor",
        "project": PROJECT_NAME,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files_sin_req": [],
        "suggested_req_updates": [],
    }

    # Agrupar entries por archivo
    files_without_req = {}
    for e in entries:
        if not e.get("req_ids"):
            f = e["file"]
            if f not in files_without_req:
                files_without_req[f] = {"entries": [], "count": 0}
            files_without_req[f]["entries"].append(e["id"])
            files_without_req[f]["count"] += 1

    # Top 5 archivos sin REQ-ID con mas entries
    sorted_files = sorted(files_without_req.items(), key=lambda x: -x[1]["count"])
    for fname, info in sorted_files[:5]:
        results["files_sin_req"].append({
            "file": fname,
            "entries_count": info["count"],
            "entry_ids": info["entries"],
        })
        results["suggested_req_updates"].append(
            f"Crear REQ-008+ para archivo {fname} ({info['count']} entries)"
        )

    if sorted_files:
        print(f"  Archivos sin REQ-ID: {len(files_without_req)}")
        print(f"  Mas critico: {sorted_files[0][0]} ({sorted_files[0][1]['count']} entries)")

    return results


# ──────────────────────────────────────────────
# ARQUEOLOGO — resume commits recientes
# ──────────────────────────────────────────────

def role_arqueologo(days: int = 7):
    """Resumir commits recientes y su impacto en el SRS."""
    print(f"[@arqueologo] Analizando commits de los ultimos {days} dias...")

    try:
        result = subprocess.run(
            ["git", "log", f"--since={days}.days", "--oneline", "--reverse"],
            capture_output=True, text=True, cwd=ROOT, timeout=15
        )
        commits = [l.strip() for l in result.stdout.strip().split(chr(10)) if l.strip()]
    except:
        commits = []

    # Agrupar por tipo de commit
    feat_count = sum(1 for c in commits if c.startswith("feat"))
    fix_count = sum(1 for c in commits if c.startswith("fix"))
    docs_count = sum(1 for c in commits if c.startswith("docs"))
    refactor_count = sum(1 for c in commits if c.startswith("refactor"))
    chore_count = sum(1 for c in commits if c.startswith("chore"))
    other_count = len(commits) - feat_count - fix_count - docs_count - refactor_count - chore_count

    results = {
        "role": "arqueologo",
        "project": PROJECT_NAME,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "days": days,
        "total_commits": len(commits),
        "categories": {
            "feat": feat_count,
            "fix": fix_count,
            "docs": docs_count,
            "refactor": refactor_count,
            "chore": chore_count,
            "other": other_count,
        },
        "recent_commits": commits[-10:] if len(commits) > 10 else commits,
        "summary": "",
    }

    # Resumen narrativo
    if feat_count > 0:
        results["summary"] += f"{feat_count} nuevas features implementadas. "
    if fix_count > 0:
        results["summary"] += f"{fix_count} bugs corregidos. "
    if docs_count > 0:
        results["summary"] += f"{docs_count} documentos actualizados. "
    if refactor_count > 0:
        results["summary"] += f"{refactor_count} refactors. "
    results["summary"] += f"Total: {len(commits)} commits en {days} dias."

    # Relacionar con SRS
    req_updated = set()
    for c in commits:
        for m in re.findall(r"REQ-\d+", c):
            req_updated.add(m)
    if req_updated:
        results["req_updated"] = sorted(req_updated)

    print(f"  Commits en {days}d: {len(commits)}")
    print(f"  Features: {feat_count} | Fixes: {fix_count} | Docs: {docs_count}")
    print(f"  REQ-IDs afectados: {list(req_updated) if req_updated else 'ninguno'}")
    print(f"  Resumen: {results['summary']}")

    return results


# ──────────────────────────────────────────────
# RESOLVER GHOST — agregar paths markdown al scan
# ──────────────────────────────────────────────

def fix_ghost_paths():
    """Agregar paths de markdown/docs a mapa-tecnico.py y re-scan."""
    print()
    print("[fix] Agregando paths markdown al scan para resolver GHOST...")
    print()

    script_path = ROOT / "scripts" / "mapa-tecnico.py"
    content = open(script_path, encoding="utf-8").read()

    # Agregar paths adicionales
    extra_paths = [
        "    \".gitcore/\",",
        "    \"docs/SRS/\",",
    ]

    old = 'SCAN_PATHS = ['
    new = 'SCAN_PATHS = [\n' + chr(10).join(extra_paths)
    if old not in content:
        print("  [WARN] SCAN_PATHS no encontrado en mapa-tecnico.py")
        return False

    content = content.replace(old, new)
    content = content.replace(
        'SCRIPT_EXTENSIONS = {".py", ".ps1", ".sh", ".yml", ".yaml", ".js", ".ts", ".rs"}',
        'SCRIPT_EXTENSIONS = {".py", ".ps1", ".sh", ".yml", ".yaml", ".js", ".ts", ".rs", ".md"}'
    )

    with open(script_path, "w", encoding="utf-8") as f:
        f.write(content)

    print("  [OK] SCAN_PATHS actualizado con .gitcore/ y docs/SRS/")
    print("  [OK] .md agregado a SCRIPT_EXTENSIONS")
    return True


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────

def main():
    roles = sys.argv[1:]
    run_all = "--all" in roles
    run_fix = "--fix-ghost" in roles

    print("=== Trace Harness: Fase 4 — Agent Roles ===")
    print()

    # Fix opcional: resolver GHOST
    if run_fix:
        fix_ghost_paths()
        print()

    # Roles
    results = {}
    if "--role" in roles or run_all:
        idx = roles.index("--role") if "--role" in roles else -1
        specific = roles[idx + 1] if idx >= 0 and idx + 1 < len(roles) else None

        if run_all or specific == "rastreador":
            results["rastreador"] = role_rastreador()
            print()
        if run_all or specific == "redactor":
            results["redactor"] = role_redactor()
            print()
        if run_all or specific == "arqueologo":
            results["arqueologo"] = role_arqueologo(days=7)
            print()

    # Mostrar resumen
    if results:
        print()
        print("=== RESUMEN FASE 4 ===")
        for role, data in results.items():
            print(f"  @{role}: {data.get('total_commits', '') or ''} {data.get('summary', '') or ''}")

    # Ayuda
    if not roles:
        print("Modos de uso:")
        print("  python scripts/auto-roles.py --all")
        print("  python scripts/auto-roles.py --role rastreador")
        print("  python scripts/auto-roles.py --role redactor")
        print("  python scripts/auto-roles.py --role arqueologo")
        print("  python scripts/auto-roles.py --fix-ghost")
        print("  python scripts/auto-roles.py --all --fix-ghost")

    print()
    print("Done.")


if __name__ == "__main__":
    main()
