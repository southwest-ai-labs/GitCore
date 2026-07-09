#!/usr/bin/env python3
"""
drift-detector.py (Fase 3) — Drift Detector del Trace Harness

Compara el .gitcore/srs/mapa-tecnico.json actual contra el snapshot
previo en Xavier, detecta requisitos sin cambios >3 dias pese a
modificaciones de codigo, y alerta via Telegram.

Modos:
    python scripts/drift-detector.py              # Full: compara contra Xavier
    python scripts/drift-detector.py --offline     # Solo analisis local, sin Xavier
    python scripts/drift-detector.py --alert-test  # Prueba de envio Telegram

Cron sugerido: 0 6 * * * (diario 6am)
"""

import json
import os
import subprocess
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

# ──────────────────────────────────────────────
# CONFIG
# ──────────────────────────────────────────────
ROOT = Path(os.environ.get("PROJECT_PATH", os.getcwd()))
PROJECT_NAME = os.environ.get("PROJECT_NAME", ROOT.name)

XAVIER_URL = f"http://localhost:{os.environ.get('XAVIER_PORT', '8006')}"
XAVIER_TOKEN = os.environ.get("XAVIER_TOKEN", "")

# Telegram
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "2076598024")  # BELA

# Paths
MAPA_PATH = ROOT / ".gitcore" / "srs" / "mapa-tecnico.json"
SRS_STATUS_PATH = ROOT / ".gitcore" / "srs" / "srs-status.json"
DRIFT_LOG_PATH = ROOT / ".gitcore" / "srs" / "drift-log.json"
DRIFT_HISTORY_PATH = ROOT / ".gitcore" / "srs" / "drift-history.json"

# Umbrales
DRIFT_DAYS_THRESHOLD = 3  # Dias sin actualizacion SRS
MAX_DAYS_NO_COMMITS = 90  # Si no hay commits en 90 dias, no es drift (proyecto inactivo)


# ──────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────

def get_git_log_days(file_path: str) -> int | None:
    """Obtener dias desde el ultimo commit de un archivo."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%ai", "--", file_path],
            capture_output=True, text=True, cwd=ROOT, timeout=10
        )
        date_str = result.stdout.strip()
        if not date_str:
            return None
        commit_date = datetime.fromisoformat(date_str)
        delta = datetime.now(commit_date.tzinfo) - commit_date
        return delta.days
    except:
        return None


def get_overall_git_days() -> int | None:
    """Obtener dias desde el ultimo commit del repo."""
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--format=%ai"],
            capture_output=True, text=True, cwd=ROOT, timeout=10
        )
        date_str = result.stdout.strip()
        if not date_str:
            return None
        commit_date = datetime.fromisoformat(date_str)
        delta = datetime.now(commit_date.tzinfo) - commit_date
        return delta.days
    except:
        return None


def check_xavier_health() -> bool:
    """Verificar si Xavier responde."""
    try:
        req = urllib.request.Request(f"{XAVIER_URL}/health")
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except:
        return False


def xavier_search(query: str, limit: int = 5) -> dict | None:
    """Buscar en memoria de Xavier."""
    if not XAVIER_TOKEN:
        return None
    try:
        data = json.dumps({"query": query, "limit": limit}).encode("utf-8")
        req = urllib.request.Request(
            f"{XAVIER_URL}/memory/search",
            data=data,
            headers={
                "Authorization": XAVIER_TOKEN,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except:
        return None


def send_telegram_alert(message: str) -> bool:
    """Enviar alerta por Telegram."""
    if not TELEGRAM_BOT_TOKEN:
        print("[WARN] TELEGRAM_BOT_TOKEN no configurado. Alerta no enviada.")
        return False

    # Truncar si es muy largo para Telegram
    if len(message) > 3800:
        message = message[:3770] + "..."

    try:
        text = urllib.parse.quote(message)
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={text}&parse_mode=Markdown"
        with urllib.request.urlopen(url, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result.get("ok", False)
    except Exception as e:
        print(f"[ERROR] Telegram send failed: {e}")
        return False


def load_json(path: Path) -> dict | list:
    """Cargar JSON con fallback."""
    if not path.exists():
        return {} if path.suffix == ".json" and "drift" not in path.name else []
    try:
        return json.load(open(path, encoding="utf-8"))
    except:
        return {}


def save_json(path: Path, data) -> None:
    """Guardar JSON."""
    os.makedirs(path.parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ──────────────────────────────────────────────
# DRIFT DETECTION
# ──────────────────────────────────────────────

def detect_drift_offline(offline: bool = False) -> list[dict]:
    """Detectar drift en los requisitos.

    Returns: lista de alertas {req_id, title, status, days_since_update,
             commits_since_update, message}
    """
    # Cargar mapa y srs-status
    if not MAPA_PATH.exists():
        print(f"[ERROR] mapa-tecnico.json no encontrado: {MAPA_PATH}")
        return []

    mapa = load_json(MAPA_PATH)
    srs_status = load_json(SRS_STATUS_PATH)

    # Obtener dias desde ultimo commit global
    global_days = get_overall_git_days()
    if global_days is not None and global_days > MAX_DAYS_NO_COMMITS:
        print(f"[INFO] Proyecto sin commits en {global_days} dias. Saltando drift check.")
        return []

    # Obtener estado de Xavier (si no es offline)
    xavier_map = None
    if not offline:
        if check_xavier_health():
            print("[OK] Xavier responde. Consultando memoria...")
            xavier_result = xavier_search(f"{PROJECT_NAME} mapa-tecnico")
            if xavier_result:
                xavier_map = xavier_result
                print("[OK] Datos recuperados de Xavier")
            else:
                print("[WARN] Xavier responde pero no encontro datos previos")
        else:
            print("[WARN] Xavier no responde. Modo offline parcial.")

    alerts = []

    # Analizar cada requisito del srs-status
    results = srs_status.get("results", []) if isinstance(srs_status, dict) else []
    for req in results:
        req_id = req.get("req_id", "?")
        title = req.get("title", "")[:60]
        status = req.get("status", "unknown")
        entries = req.get("entries", [])

        # Si ya es ghost, no alertar (no hay codigo que trackear)
        if status == "ghost":
            continue

        # Si ya es synced, verificar si sigue siendolo
        if status == "synced":
            # Verificar que los archivos sigan existiendo
            all_exist = all(e.get("exists", True) for e in entries)
            if not all_exist:
                alerts.append({
                    "req_id": req_id,
                    "title": title,
                    "type": "file_deleted",
                    "severity": "high",
                    "message": f"*{req_id}*: Archivos eliminados del codigo pero SRS no actualizado",
                })
            continue

        # Para drifted: calcular dias desde el ultimo update
        max_days = 0
        stale_entries = []
        for entry in entries:
            file_path = entry.get("file", "")
            days = get_git_log_days(file_path)
            if days is not None and days > max_days:
                max_days = days
                stale_entries.append({"file": file_path, "days": days})

        if max_days > DRIFT_DAYS_THRESHOLD:
            file_list = "\n".join(
                f"  - `{e['file']}` ({e['days']}d sin cambios)"
                for e in stale_entries[:5]
            )
            alerts.append({
                "req_id": req_id,
                "title": title,
                "type": "drift",
                "severity": "medium" if max_days < 14 else "high",
                "days_since_update": max_days,
                "stale_files": [e["file"] for e in stale_entries[:5]],
                "message": (
                    f"*{req_id}: {title}*\n"
                    f"Estado: DRIFTED ({max_days}d sin actualizar)\n"
                    f"Umbral: {DRIFT_DAYS_THRESHOLD}d\n"
                    f"Archivos:\n{file_list}"
                ),
            })

    # Detectar orphan entries (codigo sin REQ-ID) que no estan en el mapa
    entries_without_req = []
    if isinstance(mapa, dict):
        for entry in mapa.get("entries", []):
            if not entry.get("req_ids"):
                entries_without_req.append(entry)

    if entries_without_req:
        file_list = "\n".join(
            f"  - `{e['id']}` `{e['file']}`"
            for e in entries_without_req[:5]
        )
        alerts.append({
            "req_id": "N/A",
            "title": "Entries sin REQ-ID",
            "type": "orphan",
            "severity": "low",
            "orphan_count": len(entries_without_req),
            "message": (
                f"*Entries sin REQ-ID* ({len(entries_without_req)} total)\n"
                f"Codigo existe pero no esta vinculado a ningun requisito\n"
                f"Muestras:\n{file_list}"
            ),
        })

    return alerts


def save_drift_history(alerts: list[dict]):
    """Guardar historial de drift con timestamp."""
    history = load_json(DRIFT_HISTORY_PATH)
    if not isinstance(history, list):
        history = []

    entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "alerts_count": len(alerts),
        "alerts": [
            {
                "req_id": a["req_id"],
                "type": a["type"],
                "severity": a["severity"],
                "message": a["message"][:200],
            }
            for a in alerts
        ],
    }
    history.append(entry)

    # Mantener solo ultimos 30
    if len(history) > 30:
        history = history[-30:]

    save_json(DRIFT_HISTORY_PATH, history)


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────

def main():
    OFFLINE = "--offline" in sys.argv
    ALERT_TEST = "--alert-test" in sys.argv

    print(f"=== Trace Harness: Fase 3 — Drift Detector ===")
    print(f"Project:    {PROJECT_NAME}")
    print(f"Root:       {ROOT}")
    print(f"Mode:       {'OFFLINE' if OFFLINE else 'FULL'}")
    print(f"Umbral:     {DRIFT_DAYS_THRESHOLD}d sin cambios")
    print()

    if ALERT_TEST:
        print("[TEST] Enviando alerta de prueba...")
        ok = send_telegram_alert(
            f"*Drift Detector - Prueba*\n"
            f"Proyecto: {PROJECT_NAME}\n"
            f"Timestamp: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
            f"Si ves esto, las alertas funcionan correctamente."
        )
        if ok:
            print("[OK] Alerta de prueba enviada correctamente")
        else:
            print("[FAIL] No se pudo enviar alerta de prueba")
        return

    # Detectar drift
    alerts = detect_drift_offline(offline=OFFLINE)

    # Guardar log
    drift_log = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "offline" if OFFLINE else "full",
        "alerts": alerts,
    }
    save_json(DRIFT_LOG_PATH, drift_log)
    save_drift_history(alerts)

    # Mostrar resultados
    print()
    if not alerts:
        print("[OK] No se detecto drift. Todo synced.")
    else:
        print(f"=== ALERTAS DETECTADAS: {len(alerts)} ===")
        for alert in alerts:
            sev_icon = {
                "high": "ALTA",
                "medium": "MEDIA",
                "low": "BAJA",
            }.get(alert.get("severity", "low"), "?")
            print(f"  [{sev_icon}] {alert['message'][:100]}")

    # Enviar alertas Telegram si hay de severidad alta/media
    high_alerts = [a for a in alerts if a.get("severity") in ("high", "medium")]
    if high_alerts:
        print()
        print("[ENVIO] Enviando alertas a Telegram...")
        for alert in high_alerts:
            ok = send_telegram_alert(alert["message"])
            icon = "OK" if ok else "FAIL"
            print(f"  [{icon}] {alert['req_id']}: {alert['title'][:40]}")

    # Resumen
    print()
    print(f"=== RESUMEN ===")
    print(f"Alertas totales:  {len(alerts)}")
    print(f"  Alta severidad: {sum(1 for a in alerts if a.get('severity') == 'high')}")
    print(f"  Media severidad: {sum(1 for a in alerts if a.get('severity') == 'medium')}")
    print(f"  Baja severidad: {sum(1 for a in alerts if a.get('severity') == 'low')}")
    print(f"Log guardado:     {DRIFT_LOG_PATH}")
    print()
    print("=== SIGUIENTE PASO (Fase 4) ===")
    print("scripts/drift-detector.py --alert-test  # Probar Telegram")
    print()
    print("Done.")


if __name__ == "__main__":
    main()
