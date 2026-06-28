#!/bin/bash
# ═══════════════════════════════════════════════════════
#  Opportunity Tracker — Installation complète
#  Lance : bash install.sh
# ═══════════════════════════════════════════════════════

set -e
PROJECT="$(cd "$(dirname "$0")" && pwd)"
PYTHON="$(which python3)"
LOG="$PROJECT/logs/opportunity.log"
SERVICE_DIR="$HOME/.config/systemd/user"

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'; BOLD='\033[1m'
ok()   { echo -e "${GREEN}  ✓ $1${NC}"; }
warn() { echo -e "${YELLOW}  ⚠ $1${NC}"; }
info() { echo -e "${BOLD}  → $1${NC}"; }

echo ""
echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"
echo -e "${BOLD}   OPPORTUNITY TRACKER — INSTALLATION              ${NC}"
echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"
echo ""

# ── 1. Vérifications ────────────────────────────────────────────────────────
info "Vérification de l'environnement..."
$PYTHON -c "import requests" 2>/dev/null && ok "requests disponible" || { warn "requests manquant — pip install requests"; exit 1; }
$PYTHON -c "import curses"   2>/dev/null && ok "curses disponible"   || warn "curses indisponible — monitor.py limité"
ok "Python $($PYTHON --version)"

# ── 2. Dossier logs ─────────────────────────────────────────────────────────
mkdir -p "$PROJECT/logs"
ok "Dossier logs créé"

# ── 3. Cron minuit ──────────────────────────────────────────────────────────
info "Installation du cron (minuit)..."
CRON="0 0 * * * $PYTHON $PROJECT/run.py >> $LOG 2>&1"
if crontab -l 2>/dev/null | grep -qF "run.py"; then
    # Met à jour si déjà présent
    crontab -l | sed "s|.*run\.py.*|$CRON|" | crontab -
    ok "Cron mis à jour (00h00 chaque nuit)"
else
    (crontab -l 2>/dev/null; echo "$CRON") | crontab -
    ok "Cron installé (00h00 chaque nuit)"
fi

# ── 4. Service systemd (rattrapage au démarrage) ────────────────────────────
info "Installation du service de rattrapage au démarrage..."
mkdir -p "$SERVICE_DIR"
cat > "$SERVICE_DIR/opportunity-catchup.service" << EOF
[Unit]
Description=Opportunity Tracker — rattrapage digest manqué
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
ExecStart=$PYTHON $PROJECT/run.py --catchup
WorkingDirectory=$PROJECT
StandardOutput=append:$LOG
StandardError=append:$LOG

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable opportunity-catchup.service 2>/dev/null && ok "Service systemd activé au démarrage" || warn "systemd user non dispo — rattrapage via cron @reboot"

# Fallback @reboot si systemd ne marche pas
if ! systemctl --user is-enabled opportunity-catchup.service &>/dev/null; then
    REBOOT_CRON="@reboot sleep 30 && $PYTHON $PROJECT/run.py --catchup >> $LOG 2>&1"
    if ! crontab -l 2>/dev/null | grep -q "catchup"; then
        (crontab -l 2>/dev/null; echo "$REBOOT_CRON") | crontab -
        ok "Fallback @reboot ajouté au cron"
    fi
fi

# ── 5. Test syntaxe ─────────────────────────────────────────────────────────
info "Vérification des modules..."
$PYTHON -c "
import sys; sys.path.insert(0,'$PROJECT')
import config, scrapers, filter, mailer, state, run, monitor
print('  Tous les modules OK')
" && ok "Code Python valide" || { echo -e "${RED}  ✗ Erreur dans les modules${NC}"; exit 1; }

# ── 6. Résumé ───────────────────────────────────────────────────────────────
echo ""
echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"
echo -e "${GREEN}${BOLD}   INSTALLATION TERMINÉE ✓                         ${NC}"
echo -e "${BOLD}═══════════════════════════════════════════════════${NC}"
echo ""
echo -e "  ${BOLD}Cron :${NC}       chaque nuit à minuit → email automatique"
echo -e "  ${BOLD}Démarrage :${NC}  si PC éteint à minuit → envoi au prochain boot"
echo -e "  ${BOLD}Logs :${NC}       $LOG"
echo ""
echo -e "  ${BOLD}Commandes :${NC}"
echo -e "  ${CYAN:-$'\033[0;36m'}  python3 $PROJECT/monitor.py${NC}  ← Dashboard TUI"
echo -e "  ${CYAN:-$'\033[0;36m'}  python3 $PROJECT/run.py${NC}       ← Forcer un envoi"
echo -e "  ${CYAN:-$'\033[0;36m'}  python3 $PROJECT/run.py --dry${NC} ← Voir sans envoyer"
echo -e "  ${CYAN:-$'\033[0;36m'}  crontab -l${NC}                    ← Vérifier le cron"
echo ""
