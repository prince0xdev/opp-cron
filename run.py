"""
Point d'entrée principal.
Usage :
    python3 run.py            # Collecte + filtre + envoi
    python3 run.py --dry      # Collecte + filtre + aperçu (sans envoi)
    python3 run.py --catchup  # Envoie seulement si pas encore envoyé aujourd'hui
"""

import sys
from scrapers import collect_all
from filter import filter_and_score
from mailer import send_digest
from config import MAX_PER_CATEGORY
import state


def limit_per_category(scored: list) -> list:
    by_cat: dict[str, list] = {}
    for s in scored:
        by_cat.setdefault(s.category, []).append(s)
    result = []
    for ops in by_cat.values():
        result.extend(ops[:MAX_PER_CATEGORY])
    result.sort(key=lambda s: s.score, reverse=True)
    return result


def main():
    args = sys.argv[1:]

    # Mode catchup : exécute seulement si le digest du jour n'a pas été envoyé
    if "--catchup" in args and not state.needs_catchup():
        print("[catchup] Digest déjà envoyé aujourd'hui. Rien à faire.")
        return

    print("=== Opportunity Tracker ===")
    try:
        opportunities = collect_all()

        if not opportunities:
            state.record_run(0, False, "Aucune opportunité collectée")
            return

        scored = filter_and_score(opportunities)
        scored = limit_per_category(scored)

        top   = sum(1 for s in scored if s.verdict == "TOP")
        bon   = sum(1 for s in scored if s.verdict == "BON")
        moyen = sum(1 for s in scored if s.verdict == "MOYEN")
        print(f"  {top} TOP  |  {bon} BONS  |  {moyen} MOYENS  →  {len(scored)} sélectionnées")

        if "--dry" in args:
            print("\n[DRY RUN] Aperçu (sans envoi) :\n")
            for s in scored:
                print(f"  [{s.verdict:5} {s.score:3}/100] [{s.category}] {s.title[:75]}")
                print(f"           {s.analyse}\n")
            return

        ok = send_digest(scored)
        state.record_run(len(scored), ok, None if ok else "Echec envoi Mailzeet")

    except Exception as e:
        state.record_run(0, False, str(e))
        raise


if __name__ == "__main__":
    main()
