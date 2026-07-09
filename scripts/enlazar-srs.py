#!/usr/bin/env python3
"""
enlazar-srs.py (Fase 2) — SRS Vivo con enlaces hipertextuales

Toma .gitcore/srs/mapa-tecnico.json + docs/SRS/REQUIREMENTS.md,
verifica rutas en disco, agrega enlaces [ver codigo](path#L12),
marca estado synced/drifted/orphan por REQ-ID.

Uso:
    python scripts/enlazar-srs.py
    python scripts/enlazar-srs.py --dry-run   # No escribe, solo reporta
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
SRS_ARCH_PATH = ROOT / "docs" / "SRS" / "ARCHITECTURE.md"
SRS_INDEX_PATH = ROOT / "docs" / "SRS" / "index.md"
OUTPUT_PATH = ROOT / "docs" / "SRS" / "REQUIREMENTS.md"  # mismo archivo, reescrito
REPORT_PATH = ROOT / ".gitcore" / "srs" / "srs-status.json"

DRY_RUN = "--dry-run" in sys.argv


def main():
    print(f"=== Trace Harness: Fase 2 — SRS Vivo ===")
    print(f"Project: {PROJECT_NAME}")
    print(f"Root:    {ROOT}")
    if DRY_RUN:
        print("[DRY-RUN] Solo reporte, no se escribe nada")
    print()

    # 1. Verificar que mapa existe
    if not MAPA_PATH.exists():
        print(f"[ERROR] mapa-tecnico.json no encontrado: {MAPA_PATH}")
        print("Ejecutar primero: python scripts/mapa-tecnico.py")
        sys.exit(1)

    mapa = json.load(open(MAPA_PATH, encoding="utf-8"))
    print(f"Mapa cargado: {len(mapa['entries'])} entries, HEAD: {mapa['git_head']}")

    # 2. Verificar SRS existe
    if not SRS_PATH.exists():
        print(f"[WARN] REQUIREMENTS.md no existe: {SRS_PATH}")
        print("Creando REQUIREMENTS.md basico desde mapa...")
        srs_sections = []
    else:
        srs_sections = parse_srs(SRS_PATH)
        print(f"SRS cargado: {len(srs_sections)} REQ-IDs encontrados")

    # 3. Indexar mapa por archivo para buscar correspondencias
    entries_by_req = index_entries_by_req(mapa["entries"])

    # 4. Estado por REQ-ID
    print()
    print("--- Estado por REQ-ID ---")
    results = []
    for section in srs_sections:
        req_id = section["id"]
        matched_entries = entries_by_req.get(req_id, [])
        has_entries = len(matched_entries) > 0

        # Verificar que las rutas existen en disco
        all_paths_exist = True
        valid_links = []
        for entry in matched_entries:
            full_path = ROOT / entry["file"]
            exists = full_path.exists()
            if not exists:
                all_paths_exist = False
            valid_links.append({
                "id": entry["id"],
                "file": entry["file"],
                "line": entry["line"],
                "exists": exists,
                "status": entry.get("status", "unknown"),
            })

        # Determinar estado SRS
        if not has_entries:
            srs_status = "ghost"  # docs existen pero nadie los implementa
        elif not all_paths_exist:
            srs_status = "orphan"  # rutas eliminadas
        elif any(e.get("status") == "drifted" for e in matched_entries):
            srs_status = "drifted"  # codigo cambio, SRS no
        else:
            srs_status = "synced"

        results.append({
            "req_id": req_id,
            "title": section["title"],
            "priority": section.get("priority", "?;"),
            "status": srs_status,
            "entries_count": len(matched_entries),
            "entries": valid_links,
        })

        # Mostrar
        icon = {"synced": "OK", "drifted": "DRIFTED", "orphan": "ORPHAN", "ghost": "GHOST"}
        print(f"  {icon.get(srs_status, '?'):8s} {req_id:10s} {section['title'][:50]:50s} ({len(matched_entries)} enlaces)")

    # 5. Detectar orphan en mapa (codigo sin REQ-ID)
    orphan_in_map = [e for e in mapa["entries"] if not e.get("req_ids")]
    print()
    print(f"--- Entries sin REQ-ID (orphan en mapa) ---")
    print(f"Total: {len(orphan_in_map)}")
    for e in orphan_in_map[:10]:
        print(f"  {e['id']:12s} {e['name']:30s} {e['file']}")
    if len(orphan_in_map) > 10:
        print(f"  ... y {len(orphan_in_map) - 10} mas")

    # 6. Escribir REQUIREMENTS.md actualizado
    if not DRY_RUN and srs_sections:
        write_updated_srs(SRS_PATH, srs_sections, results, mapa)
        print(f"[WRITE] REQUIREMENTS.md actualizado: {SRS_PATH}")

    # 7. Escribir reporte JSON
    report = {
        "project": PROJECT_NAME,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "git_head": mapa["git_head"],
        "stats": {
            "total_reqs": len(results),
            "synced": sum(1 for r in results if r["status"] == "synced"),
            "drifted": sum(1 for r in results if r["status"] == "drifted"),
            "orphan": sum(1 for r in results if r["status"] == "orphan"),
            "ghost": sum(1 for r in results if r["status"] == "ghost"),
            "entries_without_req": len(orphan_in_map),
        },
        "results": results,
    }

    if not DRY_RUN:
        os.makedirs(REPORT_PATH.parent, exist_ok=True)
        with open(REPORT_PATH, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"[WRITE] Reporte estado SRS: {REPORT_PATH}")

    # 8. Resumen
    print()
    print("=== RESUMEN ===")
    s = report["stats"]
    print(f"Requisitos totales:   {s['total_reqs']}")
    print(f"  Synced (OK):        {s['synced']}")
    print(f"  Drifted (cambio):   {s['drifted']}")
    print(f"  Orphan (sin ruta):  {s['orphan']}")
    print(f"  Ghost (sin codigo): {s['ghost']}")
    print(f"Entries sin REQ-ID:   {s['entries_without_req']}")
    print(f"Synced ratio: {round(s['synced'] / max(s['total_reqs'], 1) * 100, 1)}%")
    print()
    print("=== SIGUIENTE PASO (Fase 3) ===")
    print("python scripts/drift-detector.py")
    print()
    print("Done.")


def parse_srs(path: Path) -> list[dict]:
    """Parsear REQUIREMENTS.md y extraer secciones REQ-XXX."""
    content = open(path, encoding="utf-8").read()
    sections = []
    lines = content.split("\n")

    current_id = None
    current_title = None
    current_priority = None
    current_links = []
    current_start = 0
    current_end = 0

    for i, line in enumerate(lines):
        # Detectar REQ-XXX
        m = re.match(r"^##\s+(REQ-\d+):?\s*(.*)", line)
        if m:
            # Guardar seccion anterior
            if current_id:
                sections.append({
                    "id": current_id,
                    "title": (current_title or "").strip(),
                    "priority": current_priority,
                    "start_line": current_start,
                    "end_line": current_end,
                    "links": current_links,
                    "lines": lines[current_start:current_end],
                })

            current_id = m.group(1)
            current_title = m.group(2).strip()
            current_priority = None
            current_links = []
            current_start = i
            current_end = i + 1
            continue

        if current_id:
            current_end = i + 1

            # Detectar prioridad
            pm = re.match(r"-\s*\*?Prioridad\*?:?\s*(\w+)", line, re.IGNORECASE)
            if pm:
                current_priority = pm.group(1)

            # Detectar enlaces existentes [ver codigo](...)
            for link_m in re.finditer(r'\[ver codigo\]\(([^)]+)\)', line):
                current_links.append(link_m.group(1))

    # Guardar ultima seccion
    if current_id:
        sections.append({
            "id": current_id,
            "title": (current_title or "").strip(),
            "priority": current_priority,
            "start_line": current_start,
            "end_line": current_end,
            "links": current_links,
            "lines": lines[current_start:current_end],
        })

    return sections


def index_entries_by_req(entries: list[dict]) -> dict[str, list[dict]]:
    """Indexar entries por req_ids."""
    by_req = {}
    for e in entries:
        for req_id in e.get("req_ids", []):
            by_req.setdefault(req_id, []).append(e)
    return by_req


def write_updated_srs(path: Path, sections: list[dict], results: list[dict], mapa: dict):
    """Reescribir REQUIREMENTS.md con enlaces y estados actualizados."""
    content = open(path, encoding="utf-8").read()

    # Por cada seccion, agregar bloque de traceabilidad
    for result in results:
        req_id = result["req_id"]
        status = result["status"]
        entries = result["entries"]

        # Construir bloque de traceabilidad
        trace_lines = [
            "",
            f"### Traceabilidad: {req_id}",
            f"- **Estado:** {status.upper()}",
            f"- **Entries asociados:** {len(entries)}",
        ]

        for e in entries:
            file_path = e["file"]
            line_num = e["line"]
            entry_id = e["id"]
            exists = e["exists"]
            icon = "OK" if exists else "FALTA"

            if exists:
                trace_lines.append(f"  - `{entry_id}` [`{file_path}`]({file_path}#L{line_num}) ({icon})")
            else:
                trace_lines.append(f"  - `{entry_id}` ~~`{file_path}`~~ ({icon})")
            status_str = e.get("status", "?")
            trace_lines[-1] += f" [{status_str}]"

        trace_block = "\n".join(trace_lines)

        # Buscar la seccion y reemplazar/re-insertar
        section = next((s for s in sections if s["id"] == req_id), None)
        if not section:
            continue

        start = section["start_line"]
        end = section["end_line"]

        # Remover traceabilidad anterior si existe
        old_lines = content.split("\n")

        # Buscar bloque de traceabilidad previo en la seccion
        new_lines = []
        in_trace_block = False
        trace_inserted = False

        for i, line in enumerate(old_lines):
            if start <= i < end:
                if line.startswith("### Traceabilidad:"):
                    in_trace_block = True
                    continue
                if in_trace_block:
                    if line.strip() == "" or line.startswith("###") or line.startswith("##"):
                        in_trace_block = False
                    else:
                        continue
                    if line.startswith("##"):
                        in_trace_block = False

            if i == end - 1 and not trace_inserted and not DRY_RUN:
                # Insertar traceabilidad al final de la seccion
                if old_lines[i].strip() == "":
                    new_lines.append(trace_block)
                else:
                    new_lines.append(old_lines[i])
                    new_lines.append(trace_block)
                trace_inserted = True
                continue

            new_lines.append(line)

        if not trace_inserted and not DRY_RUN:
            # Insertar antes del siguiente ## o al final
            for i, line in enumerate(new_lines):
                if line.startswith("## ") and i > end:
                    new_lines.insert(i - 1, trace_block)
                    break
            else:
                new_lines.append(trace_block)

        content = "\n".join(new_lines)

    # Reemplazar status badge en el header si existe
    synced = sum(1 for r in results if r["status"] == "synced")
    total = len(results)
    header_badge = f"> **Estado SRS:** {synced}/{total} synced ({round(synced/max(total,1)*100,1)}%) | HEAD: {mapa['git_head']}"
    header_pattern = r"> \*\*Estado SRS:\*\*.*"
    if re.search(header_pattern, content):
        content = re.sub(header_pattern, header_badge, content)
    else:
        # Insertar despues del primer ## o del YAML frontmatter
        lines = content.split("\n")
        insert_at = 0
        for i, line in enumerate(lines):
            if line.startswith("## ") or line.startswith("# "):
                insert_at = i + 1
                break
        if insert_at > 0 and insert_at < len(lines):
            lines.insert(insert_at, header_badge)
            lines.insert(insert_at + 1, "")
        else:
            lines.append("")
            lines.append(header_badge)
        content = "\n".join(lines)

    if not DRY_RUN:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)


if __name__ == "__main__":
    main()
