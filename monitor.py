#!/usr/bin/env python3
"""
Dashboard de monitoring — Opportunity Tracker
Lance : python3 monitor.py

Touches :
  r   → Forcer une collecte + envoi maintenant
  d   → Dry run (voir les opportunités sans envoyer)
  l   → Voir les logs complets
  q   → Quitter
"""

import curses
import subprocess
import sys
import time
import threading
from datetime import datetime
from pathlib import Path

import state as st
from config import MY_EMAIL, MIN_SCORE_TO_SEND, RSS_SOURCES

PROJECT = Path(__file__).parent
LOG_FILE = PROJECT / "logs" / "opportunity.log"


# ── Couleurs ──────────────────────────────────────────────────────────────────

def init_colors():
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1,  curses.COLOR_GREEN,   -1)  # OK / TOP
    curses.init_pair(2,  curses.COLOR_YELLOW,  -1)  # WARN / BON
    curses.init_pair(3,  curses.COLOR_RED,     -1)  # ERROR
    curses.init_pair(4,  curses.COLOR_CYAN,    -1)  # Titre / info
    curses.init_pair(5,  curses.COLOR_WHITE,   -1)  # Normal
    curses.init_pair(6,  curses.COLOR_MAGENTA, -1)  # Accent
    curses.init_pair(7,  curses.COLOR_BLACK,   curses.COLOR_CYAN)   # Header bar
    curses.init_pair(8,  curses.COLOR_BLACK,   curses.COLOR_GREEN)  # Badge OK
    curses.init_pair(9,  curses.COLOR_BLACK,   curses.COLOR_RED)    # Badge ERR

C_OK     = lambda: curses.color_pair(1) | curses.A_BOLD
C_WARN   = lambda: curses.color_pair(2) | curses.A_BOLD
C_ERR    = lambda: curses.color_pair(3) | curses.A_BOLD
C_TITLE  = lambda: curses.color_pair(4) | curses.A_BOLD
C_NORM   = lambda: curses.color_pair(5)
C_ACC    = lambda: curses.color_pair(6) | curses.A_BOLD
C_HDR    = lambda: curses.color_pair(7) | curses.A_BOLD
C_BADGE_OK  = lambda: curses.color_pair(8) | curses.A_BOLD
C_BADGE_ERR = lambda: curses.color_pair(9) | curses.A_BOLD


# ── Helpers d'affichage ───────────────────────────────────────────────────────

def safe_addstr(win, y, x, text, attr=0):
    h, w = win.getmaxyx()
    if y < 0 or y >= h or x < 0:
        return
    max_len = w - x - 1
    if max_len <= 0:
        return
    try:
        win.addstr(y, x, text[:max_len], attr)
    except curses.error:
        pass


def hline(win, y, char="─"):
    h, w = win.getmaxyx()
    if 0 <= y < h:
        try:
            win.addstr(y, 0, char * (w - 1))
        except curses.error:
            pass


def time_ago(ts_str: str) -> str:
    if not ts_str:
        return "jamais"
    try:
        dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
        diff = int((datetime.now() - dt).total_seconds())
        if diff < 60:
            return f"il y a {diff}s"
        if diff < 3600:
            return f"il y a {diff // 60}min"
        if diff < 86400:
            return f"il y a {diff // 3600}h"
        return f"il y a {diff // 86400}j"
    except Exception:
        return ts_str


# ── Thread de run en arrière-plan ────────────────────────────────────────────

_bg_status = {"running": False, "msg": ""}

def _run_bg(dry: bool = False):
    _bg_status["running"] = True
    _bg_status["msg"] = "Dry run en cours..." if dry else "Collecte en cours..."
    try:
        cmd = [sys.executable, str(PROJECT / "run.py")]
        if dry:
            cmd.append("--dry")
        result = subprocess.run(
            cmd, capture_output=True, text=True,
            cwd=str(PROJECT), timeout=120
        )
        _bg_status["msg"] = (
            "Dry run terminé — voir logs" if dry
            else ("Email envoyé !" if result.returncode == 0 else "Erreur — voir logs")
        )
    except subprocess.TimeoutExpired:
        _bg_status["msg"] = "Timeout (>120s)"
    except Exception as e:
        _bg_status["msg"] = f"Erreur : {e}"
    finally:
        _bg_status["running"] = False


def trigger_run(dry: bool = False):
    if not _bg_status["running"]:
        t = threading.Thread(target=_run_bg, args=(dry,), daemon=True)
        t.start()


# ── Vue : Dashboard principal ─────────────────────────────────────────────────

def draw_dashboard(win, s: dict):
    win.erase()
    h, w = win.getmaxyx()
    now = datetime.now().strftime("%H:%M:%S")

    # ── Header ────────────────────────────────────────────────────────────
    title = "  OPPORTUNITY TRACKER — DASHBOARD  "
    pad   = " " * ((w - len(title) - len(now) - 2) // 2)
    safe_addstr(win, 0, 0, " " * (w - 1), C_HDR())
    safe_addstr(win, 0, 0, f"{title}{pad}{now} ", C_HDR())

    # ── Statut global ─────────────────────────────────────────────────────
    status = s.get("status", "never")
    if status == "ok":
        badge, c = " OK ", C_BADGE_OK()
    elif status == "error":
        badge, c = " ERR", C_BADGE_ERR()
    else:
        badge, c = " --- ", C_WARN()

    safe_addstr(win, 2, 2, "Statut :", C_TITLE())
    safe_addstr(win, 2, 11, f"[{badge}]", c)
    if status == "error" and s.get("last_error"):
        safe_addstr(win, 2, 18, f"  {s['last_error'][:w-20]}", C_ERR())

    # ── Stats ─────────────────────────────────────────────────────────────
    safe_addstr(win, 4, 2, "━━ STATISTIQUES ━━━━━━━━━━━━━━━━━━━━━━━━━━", C_TITLE())

    stats = [
        ("Dernier envoi",       time_ago(s.get("last_success"))),
        ("Dernier run",         time_ago(s.get("last_run"))),
        ("Emails envoyés",      str(s.get("total_sent", 0))),
        ("Runs totaux",         str(s.get("total_runs", 0))),
        ("Opportunités totales",str(s.get("total_opps", 0))),
        ("Destinataire",        MY_EMAIL),
        ("Score minimum",       f"{MIN_SCORE_TO_SEND}/100"),
        ("Sources actives",     str(len(RSS_SOURCES))),
    ]
    for i, (label, val) in enumerate(stats):
        row = 5 + i
        safe_addstr(win, row, 4,  f"{label:<25}", C_NORM())
        safe_addstr(win, row, 29, val, C_ACC())

    # ── Historique ────────────────────────────────────────────────────────
    hrow = 5 + len(stats) + 1
    safe_addstr(win, hrow, 2, "━━ HISTORIQUE (30 derniers) ━━━━━━━━━━━━━━", C_TITLE())
    history = s.get("history", [])
    for i, entry in enumerate(history[:min(8, h - hrow - 5)]):
        row = hrow + 1 + i
        ts   = entry.get("at", "")[:16]
        ok   = entry.get("success", False)
        opps = entry.get("opps", 0)
        err  = entry.get("error", "")
        icon = "✓" if ok else "✗"
        col  = C_OK() if ok else C_ERR()
        safe_addstr(win, row, 4,  icon,                 col)
        safe_addstr(win, row, 6,  ts,                   C_NORM())
        safe_addstr(win, row, 23, f"{opps:>3} offres",  C_ACC() if ok else C_WARN())
        if not ok and err:
            safe_addstr(win, row, 34, err[:w-36], C_ERR())

    # ── BG status ─────────────────────────────────────────────────────────
    if _bg_status["running"] or _bg_status["msg"]:
        brow = h - 4
        hline(win, brow - 1)
        col = C_WARN() if _bg_status["running"] else C_OK()
        spinner = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        spin = spinner[int(time.time() * 4) % len(spinner)] if _bg_status["running"] else "✓"
        safe_addstr(win, brow, 2, f"{spin} {_bg_status['msg']}", col)

    # ── Footer touches ────────────────────────────────────────────────────
    hline(win, h - 2)
    keys = " [r] Envoyer maintenant   [d] Dry run   [l] Logs   [q] Quitter "
    safe_addstr(win, h - 1, 0, keys, C_HDR())

    win.refresh()


# ── Vue : Logs ────────────────────────────────────────────────────────────────

def draw_logs(win, scroll: int) -> int:
    win.erase()
    h, w = win.getmaxyx()

    safe_addstr(win, 0, 0, " " * (w - 1), C_HDR())
    safe_addstr(win, 0, 0, "  LOGS — opportunity.log ", C_HDR())

    if not LOG_FILE.exists():
        safe_addstr(win, 2, 2, "Aucun log disponible. Lance d'abord : python3 run.py", C_WARN())
    else:
        lines = LOG_FILE.read_text(errors="replace").splitlines()
        lines = lines[-(h * 4):]  # Garde les dernières lignes
        total = len(lines)
        scroll = max(0, min(scroll, max(0, total - (h - 3))))
        visible = lines[scroll: scroll + h - 3]
        for i, line in enumerate(visible):
            col = C_ERR() if "✗" in line or "ERROR" in line or "WARN" in line else C_NORM()
            col = C_OK()  if "✓" in line or "envoyé" in line.lower() else col
            safe_addstr(win, 1 + i, 1, line, col)

    hline(win, h - 2)
    safe_addstr(win, h - 1, 0, "  [↑↓] Scroll   [q/Echap] Retour ", C_HDR())
    win.refresh()
    return scroll


# ── Boucle principale ─────────────────────────────────────────────────────────

def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(500)
    init_colors()

    VIEW_DASH = "dashboard"
    VIEW_LOGS = "logs"
    view      = VIEW_DASH
    log_scroll = 0
    tick = 0

    while True:
        tick += 1
        s = st.load()

        if view == VIEW_DASH:
            draw_dashboard(stdscr, s)
        else:
            log_scroll = draw_logs(stdscr, log_scroll)

        key = stdscr.getch()

        if view == VIEW_DASH:
            if key in (ord("q"), ord("Q")):
                break
            elif key in (ord("r"), ord("R")):
                trigger_run(dry=False)
            elif key in (ord("d"), ord("D")):
                trigger_run(dry=True)
            elif key in (ord("l"), ord("L")):
                view = VIEW_LOGS
                log_scroll = 9999  # Scroll vers le bas

        elif view == VIEW_LOGS:
            if key in (ord("q"), ord("Q"), 27):  # q ou Echap
                view = VIEW_DASH
                _bg_status["msg"] = ""
            elif key == curses.KEY_UP:
                log_scroll = max(0, log_scroll - 1)
            elif key == curses.KEY_DOWN:
                log_scroll += 1
            elif key == curses.KEY_PPAGE:
                log_scroll = max(0, log_scroll - 20)
            elif key == curses.KEY_NPAGE:
                log_scroll += 20

        # Auto-refresh toutes les 2s
        time.sleep(0.1)


def run():
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    run()
