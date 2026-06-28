"""
Filtre et score les opportunités.
Toute la logique de scoring vient de config.py — ne touche pas ce fichier.
"""

from dataclasses import dataclass
from scrapers import Opportunity
from config import (
    PROFILE,
    GEO_EXCLUDE, GEO_BOOST_HIGH, GEO_BOOST_MED, GEO_BOOST_LOW,
    TOPIC_BOOST, TOPIC_PENALIZE,
    MIN_SCORE_TO_SEND,
)


@dataclass
class ScoredOpportunity:
    op:       Opportunity
    score:    int
    verdict:  str       # "TOP" | "BON" | "MOYEN" | "SKIP"
    analyse:  str
    eligible: bool

    # Proxies pour compatibilité template email
    @property
    def title(self):    return self.op.title
    @property
    def url(self):      return self.op.url
    @property
    def category(self): return self.op.category
    @property
    def source(self):   return self.op.source
    @property
    def deadline(self): return self.op.deadline
    @property
    def location(self): return self.op.location
    @property
    def summary(self):  return self.op.summary


def _text(op: Opportunity) -> str:
    return " ".join([
        op.title, op.summary or "", op.location or "", " ".join(op.tags)
    ]).lower()


def score_opportunity(op: Opportunity) -> ScoredOpportunity:
    text  = _text(op)
    score = 45
    notes: list[str] = []

    # ── 1. Exclusion pays ────────────────────────────────────────────────────
    if any(kw in text for kw in GEO_EXCLUDE):
        return ScoredOpportunity(
            op=op, score=0, verdict="SKIP",
            analyse="Réservé à un pays spécifique — non éligible pour le Bénin.",
            eligible=False
        )

    # ── 2. Score géographique ────────────────────────────────────────────────
    geo_note = ""
    if any(kw in text for kw in GEO_BOOST_HIGH):
        score += 30
        geo_note = "Accessible depuis le Bénin / CEDEAO."
    elif any(kw in text for kw in GEO_BOOST_MED):
        score += 15
        geo_note = "Ouvert à l'Afrique — tu es éligible."
    elif any(kw in text for kw in GEO_BOOST_LOW):
        score += 8
        geo_note = "Ouvert au monde entier."
    else:
        geo_note = "Vérifie les pays éligibles avant de postuler."

    # ── 3. Score thématique ──────────────────────────────────────────────────
    tech_hits = [kw for kw in TOPIC_BOOST if kw in text]
    score += min(len(tech_hits) * 5, 25)

    penal_hits = [kw for kw in TOPIC_PENALIZE if kw in text]
    score -= min(len(penal_hits) * 10, 30)

    # ── 4. Bonus catégorie ───────────────────────────────────────────────────
    cat_bonus = {"stage": 12, "bourse": 8, "emploi": 8, "master": 5, "formation": 3}
    score += cat_bonus.get(op.category, 0)

    # ── 5. Bonus deadline présente ───────────────────────────────────────────
    if op.deadline:
        score += 5

    score = max(0, min(100, score))

    # ── Verdict ──────────────────────────────────────────────────────────────
    if score >= 80:
        verdict = "TOP"
    elif score >= 65:
        verdict = "BON"
    elif score >= MIN_SCORE_TO_SEND:
        verdict = "MOYEN"
    else:
        verdict = "SKIP"

    # ── Analyse lisible ──────────────────────────────────────────────────────
    parts = [geo_note]

    if tech_hits:
        parts.append(f"Correspond à ton profil ({', '.join(tech_hits[:3])}).")
    elif op.category in ("bourse", "stage", "emploi"):
        parts.append("Vérifie si les profils informatique sont acceptés.")

    if "fully funded" in text or "financement complet" in text:
        parts.append("Financement complet — zéro frais requis.")

    if op.category == "stage":
        parts.append("Idéal pour un junior en recherche active.")
    elif op.category == "emploi":
        parts.append("Poste concret — postule directement.")

    if penal_hits:
        parts.append(f"Attention : contenu hors profil ({', '.join(penal_hits[:2])}).")

    analyse = " ".join(parts)

    return ScoredOpportunity(
        op=op, score=score, verdict=verdict,
        analyse=analyse, eligible=(verdict != "SKIP")
    )


def filter_and_score(opportunities: list[Opportunity]) -> list[ScoredOpportunity]:
    scored = [score_opportunity(op) for op in opportunities]
    scored = [s for s in scored if s.verdict != "SKIP"]
    scored.sort(key=lambda s: s.score, reverse=True)
    return scored
