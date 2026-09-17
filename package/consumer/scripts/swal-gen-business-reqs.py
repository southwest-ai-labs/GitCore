#!/usr/bin/env python3
"""swal-gen-business-reqs.py — Conecta features.json ↔ SRS para todos los repos SWAL.

El arnés (feature-verify.ps1) linkea features a requirements SOLO si el SRS
tiene bloques `## REQ-NNN: Title` con `**Files:**`. La mayoría de los repos solo
tienen los 7 REQ de infraestructura (REQ-001..007) → las features de negocio
(SRC-FUN-*, feat-*) quedan sin linkear ("none auto-linked").

Este script genera los REQ de negocio faltantes por repo:
- Lee `.gitcore/features.json` (SSOT) + `.gitcore/features-details.json` (paths)
- Escribe en docs/SRS/REQUIREMENTS.md (o docs/src/REQUIREMENTS.md si no hay SRS)
- Cada REQ menciona el ID de la feature → el arnés linkea por body-id (+50)

Uso:
    python3 swal-gen-business-reqs.py                 # todos los repos
    python3 swal-gen-business-reqs.py shelf worldexams  # solo estos
    python3 swal-gen-business-reqs.py --dry-run       # no escribe
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path.home() / "proyectosSWAL"
DRY = "--dry-run" in sys.argv
TARGETS = [a for a in sys.argv[1:] if not a.startswith("--")]

# Categorías de infra que NO generan REQ de negocio (ya cubiertas por REQ-001..007)
INFRA_CATS = {"infra", "security", "testing", "ci", "devops", "protocol", "meta"}


def load_features(repo: Path) -> list:
    """Extrae features de negocio de features.json (formatos variados)."""
    fp = repo / ".gitcore" / "features.json"
    if not fp.exists():
        return []
    try:
        d = json.loads(fp.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    feats = d.get("features", []) if isinstance(d, dict) else d
    if not isinstance(feats, list):
        return []

    # paths detallados si existe features-details.json
    details = {}
    dp = repo / ".gitcore" / "features-details.json"
    if dp.exists():
        try:
            dd = json.loads(dp.read_text(encoding="utf-8"))
            for f in dd.get("features", []):
                details[f.get("id")] = f
        except (json.JSONDecodeError, OSError):
            pass

    out = []
    for f in feats:
        if not isinstance(f, dict) or not f.get("id"):
            continue
        cat = str(f.get("category", "")).lower()
        if cat in INFRA_CATS:
            continue
        fid = f["id"]
        name = f.get("name") or fid.replace("feat-", "").replace("-", " ").title()
        desc = f.get("description", "")
        # si el nombre derivado es débil (p.ej. "Oh 001"), usar descripción como nombre
        if not f.get("name") and desc and len(desc) > 8 and len(name) < 12:
            name = desc[:60].split(".")[0]
        detail = details.get(fid, {})
        paths = detail.get("paths", []) or f.get("paths", [])
        out.append({
            "id": fid, "name": name, "desc": desc,
            "paths": paths, "tests": detail.get("tests", []),
            "priority": f.get("priority", "P2"),
            "user_story": f.get("user_story", ""),
            "status": f.get("status", "pending"),
        })
    return out


def srs_path(repo: Path) -> Path:
    """docs/SRS/REQUIREMENTS.md preferido; fallback docs/src/REQUIREMENTS.md."""
    p1 = repo / "docs" / "SRS" / "REQUIREMENTS.md"
    if p1.exists():
        return p1
    p2 = repo / "docs" / "src" / "REQUIREMENTS.md"
    if p2.exists():
        return p2
    # crear en docs/SRS (estructura canónica)
    (repo / "docs" / "SRS").mkdir(parents=True, exist_ok=True)
    return p1


def next_req_num(text: str) -> int:
    nums = [int(m) for m in re.findall(r"##\s+REQ-(\d+)", text)]
    return (max(nums) + 1) if nums else 1


def gen_block(num: int, f: dict) -> str:
    """Genera un bloque ## REQ-NNN con el formato que el arnés parsea."""
    lines = [f"## REQ-{num:03d}: {f['name']} (feature {f['id']})"]
    lines.append("")
    lines.append(f"- **Category:** Functional")
    lines.append(f"- **Priority:** {f['priority']}")
    lines.append(f"- **SRS Status:** `active`")
    files_line = f"- **Files:** {', '.join('`' + p + '`' for p in f['paths'])}" if f["paths"] else f"- **Files:** *(see .gitcore/features.json feature {f['id']})*"
    lines.append(files_line)
    if f.get("user_story"):
        lines.append("")
        lines.append("### User story")
        lines.append(f"- **US:** {f['user_story']}")
    if f.get("desc"):
        lines.append("")
        lines.append("### Description")
        lines.append(f"{f['desc']}")
    lines.append("")
    lines.append(f"*Feature: `{f['id']}` · status: {f['status']}*")
    lines.append("")
    return "\n".join(lines)


def process_repo(repo: Path) -> tuple:
    feats = load_features(repo)
    if not feats:
        return (repo.name, "skip", "sin features de negocio")
    sp = srs_path(repo)
    original = sp.read_text(encoding="utf-8", errors="replace") if sp.exists() else ""

    # ya tiene REQ de negocio? (más de 7 = tiene algo de negocio)
    existing = re.findall(r"##\s+REQ-\d+", original)
    has_business = len(existing) > 7

    # features ya linkeadas (mencionadas en algún REQ)
    linked = set()
    for m in re.finditer(r"##\s+REQ-\d+.*?###\s|##\s+REQ-\d+.*?(?=\n##\s|$)", original, re.S):
        block = m.group(0)
        for f in feats:
            if f["id"] in block:
                linked.add(f["id"])

    todo = [f for f in feats if f["id"] not in linked]
    if not todo:
        return (repo.name, "ok", f"{len(feats)} features, todas linkeadas")
    if has_business:
        # ya tiene REQ de negocio pero faltan algunos → añadir solo los faltantes
        pass

    if DRY:
        return (repo.name, "dry", f"{len(todo)} REQ pendientes (num desde {next_req_num(original)})")

    num = next_req_num(original)
    blocks = []
    for f in todo:
        blocks.append(gen_block(num, f))
        num += 1

    if original.strip():
        new_text = original.rstrip() + "\n\n---\n\n" + "\n".join(blocks)
    else:
        new_text = (f"# {repo.name} - Functional Requirements\n\n"
                    f"> Generated by swal-gen-business-reqs.py from .gitcore/features.json\n\n"
                    f"---\n\n" + "\n".join(blocks))
    sp.write_text(new_text, encoding="utf-8")
    return (repo.name, "written", f"{len(todo)} REQ añadidos (REQ-{next_req_num(original)}..REQ-{num-1})")


def main():
    repos = [ROOT / t for t in TARGETS] if TARGETS else sorted([p for p in ROOT.iterdir() if p.is_dir()])
    results = []
    for repo in repos:
        if not (repo / ".gitcore" / "features.json").exists():
            continue
        results.append(process_repo(repo))
    print(f"{'REPO':32} {'ESTADO':8} DETALLE")
    print("-" * 70)
    for name, status, detail in results:
        print(f"{name:32} {status:8} {detail}")
    if DRY:
        print("\n[DRY-RUN] Nada escrito.")


if __name__ == "__main__":
    main()
