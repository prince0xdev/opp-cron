"""
=============================================================
  OPPORTUNITY TRACKER — CONFIGURATION COMPLÈTE
  Tout se passe ici. Ne touche JAMAIS aux autres fichiers.
=============================================================
"""

# ── Mailzeet ─────────────────────────────────────────────────────────────────
# Les valeurs sont lues depuis les variables d'environnement si présentes
# (GitHub Actions Secrets), sinon fallback sur les valeurs locales.
import os as _os

MAILZEET_API_KEY = _os.getenv("MAILZEET_API_KEY", "lz97im6jqpf8:01KD1268HXFEHZR5EJA6J0HQNB")
SENDER_EMAIL     = _os.getenv("SENDER_EMAIL",     "princeekpinse97@gmail.com")
SENDER_NAME      = "Opportunity Tracker"

# ── Moi ──────────────────────────────────────────────────────────────────────
MY_EMAIL = _os.getenv("MY_EMAIL", "princeekpinse97@gmail.com")
MY_NAME  = "Prince"

# ── Mon profil (utilisé pour le scoring et l'analyse) ────────────────────────
PROFILE = {
    "nom":       "Prince",
    "pays":      "Bénin",                          # Ton pays — utilisé pour filtrer
    "region":    "Afrique de l'Ouest / CEDEAO",
    "niveau":    "Licence Bac+3",
    "domaines":  [                                  # Mots-clés de ton profil tech
        "informatique", "développement web", "fullstack",
        "javascript", "python", "react", "node",
        "cybersécurité", "intelligence artificielle",
        "digital", "numérique", "tech", "startup",
    ],
    "langues":   ["français", "anglais"],
    "age":       20,
    "recherche": ["bourse", "stage", "master", "formation", "emploi"],  # Tout
}

# ── Digest ───────────────────────────────────────────────────────────────────
DIGEST_FREQUENCY  = "daily"   # "daily" ou "weekly"
DIGEST_HOUR       = 0         # Heure d'envoi (0 = minuit)
MAX_PER_CATEGORY  = 10        # Max par catégorie dans l'email
MIN_SCORE_TO_SEND = 50        # Score minimum pour apparaître dans l'email (0–100)

# ── Sources RSS ───────────────────────────────────────────────────────────────
# Ajoute/supprime des sources ici sans toucher au code.
# Format : {"url": "...", "category": "...", "source": "..."}
# Catégories : "bourse" | "stage" | "master" | "formation" | "emploi"
RSS_SOURCES = [

    # ── Bourses Afrique (globales) ─────────────────────────────────────────
    {"url": "https://opportunitiesforafricans.com/feed/",       "category": "bourse",    "source": "OpportunitiesForAfricans"},
    {"url": "https://www.afterschoolafrica.com/feed/",          "category": "bourse",    "source": "AfterSchoolAfrica"},
    {"url": "https://scholarshipscorner.website/feed/",         "category": "bourse",    "source": "ScholarshipsCorner"},
    {"url": "https://www.scholars4dev.com/feed/",               "category": "bourse",    "source": "Scholars4Dev"},
    {"url": "https://www.scholarshipfellowships.com/feed/",     "category": "bourse",    "source": "ScholarshipFellowships"},
    {"url": "https://www.youthop.com/feed",                     "category": "bourse",    "source": "YouthOp"},
    {"url": "https://www.afrcanopportunity.com/feed/",          "category": "bourse",    "source": "AfricanOpportunity"},

    # ── Bourses Afrique francophone / Bénin ───────────────────────────────
    {"url": "https://www.bourses.ma/feed/",                     "category": "bourse",    "source": "BoursesMa"},
    {"url": "https://www.boursesafrique.com/feed/",             "category": "bourse",    "source": "BoursesAfrique"},
    {"url": "https://www.campusen.com/feed/",                   "category": "bourse",    "source": "CampusEn"},
    {"url": "https://www.beninemploi.com/feed",                 "category": "emploi",    "source": "BeninEmploi"},
    {"url": "https://afrikajom.com/feed/",                      "category": "bourse",    "source": "AfrikaJom"},
    {"url": "https://www.abidjan.net/rss/",                     "category": "emploi",    "source": "AbidjanNet"},
    {"url": "https://www.jobafrica.be/fr/rss/jobs.xml",         "category": "emploi",    "source": "JobAfrica"},
    {"url": "https://www.jobartis.com/rss/offres-emploi-benin", "category": "emploi",    "source": "JobArtis Bénin"},
    {"url": "https://www.emploi.bj/rss",                        "category": "emploi",    "source": "Emploi.bj"},

    # ── Masters & formations diplômantes ──────────────────────────────────
    {"url": "https://www.findamasters.com/rss/masters.aspx?Keywords=computer+science", "category": "master", "source": "FindAMasters"},
    {"url": "https://www.master-recherche.fr/feed/",            "category": "master",    "source": "MasterRecherche"},

    # ── Stages tech ───────────────────────────────────────────────────────
    {"url": "https://emploi.campusen.com/rss/offres-emploi-informatique-afrique", "category": "stage", "source": "CampusEn Stages"},
    {"url": "https://www.fij.ci/rss",                           "category": "stage",     "source": "FIJ Côte d'Ivoire"},

    # ── Formations gratuites ──────────────────────────────────────────────
    {"url": "https://www.classcentral.com/report/feed/",        "category": "formation", "source": "ClassCentral"},
    {"url": "https://www.mooc-list.com/rss.xml",                "category": "formation", "source": "MOOC-List"},
    {"url": "https://devpost.com/hackathons.atom",              "category": "formation", "source": "DevPost Hackathons"},
]

# ── Filtres géographiques ─────────────────────────────────────────────────────
# Mots qui EXCLUENT une opportunité (réservée à un pays que tu n'es pas)
GEO_EXCLUDE = [
    "nigerian only", "nigerians only",
    "ghanaian only", "ghanaians only",
    "kenyan only", "kenyans only",
    "south african only", "rwandan only",
    "ugandan only", "tanzanian only",
    "ethiopian only", "zambian only",
    "cameroonian only", "cameroon only",
    "open to nigerians", "open to ghanaians", "open to kenyans",
    "citizens of nigeria", "citizens of ghana", "citizens of kenya",
    "residents of nigeria", "residents of ghana",
    "north africa only", "east africa only", "southern africa only",
]

# Mots qui BOOSTENT le score (géo favorable)
GEO_BOOST_HIGH = [         # +30 pts — Bénin / CEDEAO explicite
    "benin", "bénin", "beninese", "béninois",
    "ecowas", "cedeao", "west africa", "west african",
    "afrique de l'ouest", "afrique occidentale",
    "afrique francophone", "francophone africa",
]
GEO_BOOST_MED = [          # +15 pts — toute l'Afrique sub-saharienne
    "all african", "all africa", "sub-saharan", "subsaharan",
    "africa", "afrique",
    "developing countries", "pays en développement",
    "low income", "lmic",
]
GEO_BOOST_LOW = [          # +8 pts — ouvert au monde
    "worldwide", "international", "global",
    "all nationalities", "all countries", "any country",
    "open to all",
]

# ── Filtres thématiques ───────────────────────────────────────────────────────
# Mots qui BOOSTENT le score (pertinents pour ton profil tech)
TOPIC_BOOST = [
    "fullstack", "full stack", "full-stack",
    "web developer", "web development", "développeur web",
    "frontend", "front-end", "backend", "back-end",
    "javascript", "python", "react", "node", "nodejs",
    "typescript", "vue", "angular", "django", "fastapi",
    "software engineer", "software development", "génie logiciel",
    "informatique", "computer science",
    "digital", "numérique", "ict", "ntic",
    "programming", "programmation", "coding",
    "ai", "artificial intelligence", "machine learning", "intelligence artificielle",
    "cybersecurity", "cybersécurité", "data science", "data",
    "open source", "startup", "innovation", "tech",
    "hackathon", "fellowship", "grant", "scholarship", "bourse",
    "youth", "jeunesse", "young professional", "jeune professionnel",
    "emerging", "graduate", "étudiant", "student", "junior",
]

# Mots qui RÉDUISENT le score (hors profil)
TOPIC_PENALIZE = [
    "phd", "doctoral", "postdoc", "professor", "faculty",
    "senior researcher", "10 years experience", "15 years",
    "oceanography", "chemistry", "solidworks", "logo design",
    "prolog", "medical", "nursing", "agriculture",
    "law", "droit", "legal", "juridique", "finance uniquement",
]
