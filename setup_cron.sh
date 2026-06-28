#!/bin/bash
# Installe le cron automatique pour lancer le digest chaque matin à 8h00
# Usage : bash setup_cron.sh

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON="$(which python3)"
LOG_FILE="$PROJECT_DIR/logs/opportunity.log"

mkdir -p "$PROJECT_DIR/logs"

CRON_JOB="0 0 * * * $PYTHON $PROJECT_DIR/run.py >> $LOG_FILE 2>&1"

# Vérifie si le cron existe déjà
if crontab -l 2>/dev/null | grep -qF "run.py"; then
    echo "[INFO] Cron déjà installé. Aucun changement."
else
    (crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -
    echo "[OK] Cron installé : tous les jours à 00h00 (minuit)"
    echo "     Commande : $CRON_JOB"
fi

echo ""
echo "Pour vérifier : crontab -l"
echo "Pour supprimer : crontab -e  (puis efface la ligne run.py)"
echo "Logs : tail -f $LOG_FILE"
