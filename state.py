"""
Gestion de l'état persistant du système (dernier envoi, stats, historique).
Stocké dans state.json — lu/écrit par run.py et monitor.py.
"""

import json
from datetime import datetime, date
from pathlib import Path

STATE_FILE = Path(__file__).parent / "state.json"


def _now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def load() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {
        "last_run":       None,
        "last_success":   None,
        "last_email_at":  None,
        "total_sent":     0,
        "total_runs":     0,
        "total_opps":     0,
        "history":        [],      # liste des 30 dernières exécutions
        "status":         "never", # "ok" | "error" | "never"
        "last_error":     None,
    }


def save(state: dict):
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2))


def record_run(n_opps: int, success: bool, error: str = None):
    s = load()
    now = _now_str()
    s["last_run"]   = now
    s["total_runs"] = s.get("total_runs", 0) + 1

    entry = {
        "at":      now,
        "opps":    n_opps,
        "success": success,
        "error":   error,
    }
    if success:
        s["last_success"]  = now
        s["last_email_at"] = now
        s["total_sent"]    = s.get("total_sent", 0) + 1
        s["total_opps"]    = s.get("total_opps", 0) + n_opps
        s["status"]        = "ok"
        s["last_error"]    = None
    else:
        s["status"]    = "error"
        s["last_error"] = error or "Erreur inconnue"

    history = s.get("history", [])
    history.insert(0, entry)
    s["history"] = history[:30]
    save(s)


def needs_catchup() -> bool:
    """Retourne True si le digest d'aujourd'hui n'a pas encore été envoyé."""
    s = load()
    last = s.get("last_success")
    if not last:
        return True
    try:
        last_date = datetime.strptime(last, "%Y-%m-%d %H:%M:%S").date()
        return last_date < date.today()
    except Exception:
        return True
