#!/usr/bin/env python3
"""
mapa-tecnico.py — Blueprint Scanner (Fase 1 del Trace Harness)

Escanea el proyecto, extrae funciones/clases/scripts, cruza con git log,
y genera .gitcore/srs/mapa-tecnico.json con IDs y estados Cairn-style.

Uso:
    python scripts/mapa-tecnico.py
    python scripts/mapa-tecnico.py --project MiProyecto --path E:\ruta

Dependencias: Python 3.14+ (built-in: ast, os, json, subprocess, glob)
"""

import ast
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# ──────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────
ROOT = Path(os.environ.get("PROJECT_PATH", os.getcwd()))
PROJECT_NAME = os.environ.get("PROJECT_NAME", ROOT.name)
XAVIER_PORT = int(os.environ.get("XAVIER_PORT", "8006"))
XAVIER_TOKEN = os.environ.get("XAVIER_TOKEN", "")

# Directorios a escanear (relativos a ROOT)
SCAN_PATHS = [
    ".gitcore/",
    "docs/SRS/",
    ".gitcore/harness/",
    ".gitcore/skills/",
    "scripts/",
    ".github/workflows/",
]

# Directorios a IGNORAR (completos)
IGNORE_DIRS = {"__pycache__", ".git", "node_modules", "target", "dist", "build", ".venv"}

# IDs por tipo
TYPE_COUNTERS = {"function": 0, "class": 0, "script": 0}
TYPE_PREFIX = {"function": "FUNC", "class": "CLS", "script": "SCRIPT"}

# Extensiones de script que procesamos
SCRIPT_EXTENSIONS = {".py", ".ps1", ".sh", ".yml", ".yaml", ".js", ".ts", ".rs", ".md"}


# ──────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────

def next_id(entry_type: str) -> str:
    TYPE_COUNTERS[entry_type] += 1
    prefix = TYPE_PREFIX.get(entry_type, "UNK")
    return f"{prefix}-{TYPE_COUNTERS[entry_type]:03d}"


def run_git_log(file_path: str, max_commits: int = 3) -> list[dict]:
    """Obtener commits recientes para un archivo."""
    try:
        result = subprocess.run(
            ["git", "log", "--oneline", "-n", str(max_commits), "--", file_path],
            capture_output=True, text=True, cwd=ROOT, timeout=10
        )
        commits = []
        for line in result.stdout.strip().split("\n"):
            line = line.strip()
            if not line:
                continue
            parts = line.split(" ", 1)
            hash_ = parts[0]
            msg = parts[1] if len(parts) > 1 else ""
            commits.append({"hash": hash_, "message": msg[:80]})

        # Tambien obtener fechas
        if commits:
            result2 = subprocess.run(
                ["git", "log", "-n", str(max_commits), "--format=%H|%ai", "--", file_path],
                capture_output=True, text=True, cwd=ROOT, timeout=10
            )
            for i, line in enumerate(result2.stdout.strip().split("\n")):
                if "|" in line and i < len(commits):
                    parts = line.split("|")
                    commits[i]["date"] = parts[1].strip() if len(parts) > 1 else ""

        return commits
    except Exception as e:
        return [{"hash": "N/A", "message": f"git error: {e}"}]


def has_recent_commits(commits: list[dict], days: int = 30) -> bool:
    """Verifica si hay commits en los ultimos N dias."""
    for c in commits:
        if "date" in c and c["date"]:
            try:
                d = datetime.fromisoformat(c["date"])
                delta = datetime.now(d.tzinfo) - d
                if delta.days <= days:
                    return True
            except:
                pass
    return len(commits) > 0 and commits[0]["hash"] != "N/A"


def determine_status(file_path: str, commits: list[dict]) -> str:
    """Determina synced | drifted | orphan."""
    full_path = ROOT / file_path
    if not full_path.exists():
        return "orphan"
    if has_recent_commits(commits, days=30):
        return "synced"
    return "drifted"


def get_relative_path(file_path: str) -> str:
    """Forzar path relativo con /."""
    p = Path(file_path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT)).replace("\\", "/")
        except ValueError:
            return str(p).replace("\\", "/")
    return str(p).replace("\\", "/")


# ──────────────────────────────────────────────
# SCANNERS
# ──────────────────────────────────────────────

def scan_python_file(file_path: str) -> list[dict]:
    """Extraer funciones y clases de un archivo Python usando AST."""
    entries = []
    full_path = ROOT / file_path
    if not full_path.exists():
        return entries

    try:
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            source = f.read()
        tree = ast.parse(source)
    except (SyntaxError, Exception) as e:
        # No es Python valido, intentar como script generico
        return entries

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            entry_id = next_id("function")
            entries.append({
                "id": entry_id,
                "type": "function",
                "name": node.name,
                "file": get_relative_path(file_path),
                "line": node.lineno,
            })
        elif isinstance(node, ast.ClassDef):
            entry_id = next_id("class")
            entries.append({
                "id": entry_id,
                "type": "class",
                "name": node.name,
                "file": get_relative_path(file_path),
                "line": node.lineno,
            })

    return entries


def scan_powershell_file(file_path: str) -> list[dict]:
    """Extraer funciones de un archivo PowerShell (regex simple)."""
    entries = []
    full_path = ROOT / file_path
    if not full_path.exists():
        return entries

    try:
        content = open(full_path, "r", encoding="utf-8", errors="ignore").read()
    except:
        return entries

    # Detectar funciones PowerShell: function <nombre>
    pattern = re.compile(r'^\s*function\s+([\w-]+)', re.MULTILINE | re.IGNORECASE)
    for match in pattern.finditer(content):
        entry_id = next_id("function")
        line_num = content[:match.start()].count("\n") + 1
        entries.append({
            "id": entry_id,
            "type": "function",
            "name": match.group(1),
            "file": get_relative_path(file_path),
            "line": line_num,
        })

    return entries


def scan_shell_file(file_path: str) -> list[dict]:
    """Extraer funciones de un archivo Shell/Bash."""
    entries = []
    full_path = ROOT / file_path
    if not full_path.exists():
        return entries

    try:
        content = open(full_path, "r", encoding="utf-8", errors="ignore").read()
    except:
        return entries

    # Detectar funciones: nombre() {
    pattern = re.compile(r'^\s*([a-zA-Z_][a-zA-Z0-9_-]*)\s*\(\)\s*{', re.MULTILINE)
    for match in pattern.finditer(content):
        entry_id = next_id("function")
        line_num = content[:match.start()].count("\n") + 1
        entries.append({
            "id": entry_id,
            "type": "function",
            "name": match.group(1),
            "file": get_relative_path(file_path),
            "line": line_num,
        })

    return entries


def scan_script_entry(file_path: str) -> list[dict]:
    """Registrar el archivo como SCRIPT entry si no se extrajeron funciones."""
    entries = []
    full_path = ROOT / file_path
    if not full_path.exists():
        return entries

    entry_id = next_id("script")
    entries.append({
        "id": entry_id,
        "type": "script",
        "name": Path(file_path).name,
        "file": get_relative_path(file_path),
        "line": 1,
    })
    return entries


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────

def main():
    print(f"=== Trace Harness: Mapa Tecnico ===")
    print(f"Project: {PROJECT_NAME}")
    print(f"Root:    {ROOT}")
    print()

    all_entries = []

    # Recorrer paths de scan
    for scan_path in SCAN_PATHS:
        full_scan = ROOT / scan_path
        if not full_scan.exists():
            print(f"  [SKIP] {scan_path}/ (no existe)")
            continue

        print(f"  [SCAN] {scan_path}/")
        for root_dir, dirs, files in os.walk(full_scan):
            # Ignorar directorios
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

            for fname in files:
                file_path = os.path.join(root_dir, fname)
                ext = Path(fname).suffix.lower()
                rel_path = get_relative_path(file_path)

                if ext not in SCRIPT_EXTENSIONS:
                    continue

                # Extraer funciones segun extension
                file_entries = []
                if ext == ".py":
                    file_entries = scan_python_file(rel_path)
                elif ext == ".ps1":
                    file_entries = scan_powershell_file(rel_path)
                elif ext == ".sh":
                    file_entries = scan_shell_file(rel_path)

                # Si no se extrajo nada, registrar como script
                if not file_entries:
                    file_entries = scan_script_entry(rel_path)

                # Agregar metadata por entry
                for entry in file_entries:
                    commits = run_git_log(entry["file"])
                    entry["commits"] = [c["hash"] for c in commits[:3]]
                    entry["status"] = determine_status(entry["file"], commits)
                    entry["last_modified"] = commits[0].get("date", "") if commits else ""
                    all_entries.append(entry)

        print(f"    -> {len([e for e in all_entries if e['file'].startswith(scan_path.rstrip('/'))])} entries")

    # Estadisticas finales
    synced_count = sum(1 for e in all_entries if e["status"] == "synced")
    drifted_count = sum(1 for e in all_entries if e["status"] == "drifted")
    orphan_count = sum(1 for e in all_entries if e["status"] == "orphan")
    func_count = sum(1 for e in all_entries if e["type"] == "function")
    cls_count = sum(1 for e in all_entries if e["type"] == "class")
    script_count = sum(1 for e in all_entries if e["type"] == "script")

    # Obtener HEAD
    git_head = "unknown"
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, cwd=ROOT, timeout=5
        )
        git_head = result.stdout.strip()
    except:
        pass

    # Construir JSON final
    mapa = {
        "project": PROJECT_NAME,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_head": git_head,
        "xavier_synced": False,
        "stats": {
            "total_entries": len(all_entries),
            "functions": func_count,
            "classes": cls_count,
            "scripts": script_count,
            "synced": synced_count,
            "drifted": drifted_count,
            "orphan": orphan_count,
            "synced_pct": round(synced_count / max(len(all_entries), 1) * 100, 1),
        },
        "entries": all_entries,
    }

    # Guardar
    output_path = ROOT / ".gitcore" / "srs" / "mapa-tecnico.json"
    os.makedirs(output_path.parent, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(mapa, f, indent=2, ensure_ascii=False)

    # Reporte
    print()
    print("=== RESULTADOS ===")
    print(f"Total entries:  {len(all_entries)}")
    print(f"  Functions:    {func_count}")
    print(f"  Classes:      {cls_count}")
    print(f"  Scripts:      {script_count}")
    print(f"  Synced:       {synced_count} ({mapa['stats']['synced_pct']}%)")
    print(f"  Drifted:      {drifted_count}")
    print(f"  Orphan:       {orphan_count}")
    print(f"Git HEAD:       {git_head}")
    print(f"Output:         {output_path}")
    print()

    # Detectar orphan (mas urgentes)
    orphans = [e for e in all_entries if e["status"] == "orphan"]
    if orphans:
        print("[WARNING]: Entries orphan (ruta no existe en disco):")
        for o in orphans[:10]:
            print(f"  {o['id']:12s} {o['name']:30s} {o['file']}")
        if len(orphans) > 10:
            print(f"  ... y {len(orphans) - 10} mas")

    drifted = [e for e in all_entries if e["status"] == "drifted"]
    if drifted:
        print("[DRIFTED] (sin commits recientes):")
        for d in drifted[:3]:
            print(f"  {d['id']:12s} {d['name']:30s} {d['file']}")

    print()
    print("=== SIGUIENTE PASO (Fase 2) ===")
    print("python scripts/sync-to-xavier.py sync   # Sincronizar con Xavier")
    print()
    print("Done.")


if __name__ == "__main__":
    main()
