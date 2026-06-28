"""
Envoi du digest d'opportunités via Mailzeet API.
"""

import requests
from datetime import date
from config import MAILZEET_API_KEY, SENDER_EMAIL, SENDER_NAME, MY_EMAIL, MY_NAME


MAILZEET_ENDPOINT = "https://api.mailzeet.com/v1/mails"

CATEGORY_LABELS = {
    "bourse":    "Bourses & Financements",
    "stage":     "Stages & Internships",
    "master":    "Masters & Formations Diplômantes",
    "formation": "Formations Gratuites & Hackathons",
    "emploi":    "Emplois Tech",
}

CATEGORY_ICONS = {
    "bourse":    "🎓",
    "stage":     "💼",
    "master":    "📚",
    "formation": "🛠️",
    "emploi":    "💻",
}

VERDICT_STYLE = {
    "TOP":   {"bg": "#eafaf1", "border": "#27ae60", "badge_bg": "#27ae60", "label": "TOP ⭐"},
    "BON":   {"bg": "#eaf4fb", "border": "#3498db", "badge_bg": "#3498db", "label": "BON"},
    "MOYEN": {"bg": "#fef9e7", "border": "#f39c12", "badge_bg": "#f39c12", "label": "MOYEN"},
}


def _build_html(scored_opps: list) -> str:
    today = date.today().strftime("%d %B %Y")

    # Groupe par catégorie (ordre : bourse → stage → master → emploi → formation)
    cat_order = ["bourse", "stage", "master", "emploi", "formation"]
    by_cat: dict[str, list] = {}
    for s in scored_opps:
        by_cat.setdefault(s.category, []).append(s)

    # Stats
    top_count = sum(1 for s in scored_opps if s.verdict == "TOP")
    bon_count = sum(1 for s in scored_opps if s.verdict == "BON")

    sections_html = ""
    for cat in cat_order + [c for c in by_cat if c not in cat_order]:
        ops = by_cat.get(cat)
        if not ops:
            continue
        label = CATEGORY_LABELS.get(cat, cat.capitalize())
        icon  = CATEGORY_ICONS.get(cat, "•")
        items_html = ""

        for s in ops:
            style = VERDICT_STYLE.get(s.verdict, VERDICT_STYLE["MOYEN"])
            deadline_html = (
                f'<span style="color:#e67e22;font-size:12px;">⏰ Deadline : {s.deadline}</span><br>'
                if s.deadline else ""
            )
            location_html = (
                f'<span style="color:#7f8c8d;font-size:12px;">📍 {s.location}</span><br>'
                if s.location else ""
            )
            summary_html = (
                f'<p style="color:#555;font-size:13px;margin:6px 0 4px 0;font-style:italic;">{s.summary}</p>'
                if s.summary else ""
            )
            analyse_html = (
                f'<div style="background:#f0f4ff;border-radius:4px;padding:7px 10px;margin:6px 0 4px 0;">'
                f'<span style="font-size:11px;color:#2c3e50;font-weight:bold;">Analyse pour toi :</span> '
                f'<span style="font-size:12px;color:#34495e;">{s.analyse}</span>'
                f'</div>'
            )

            items_html += f"""
            <div style="border-left:4px solid {style['border']};padding:12px 14px;margin:12px 0;background:{style['bg']};border-radius:0 6px 6px 0;">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:4px;">
                    <a href="{s.url}" style="font-size:15px;font-weight:bold;color:#2c3e50;text-decoration:none;flex:1;margin-right:8px;">
                        {s.title}
                    </a>
                    <span style="background:{style['badge_bg']};color:#fff;font-size:10px;font-weight:bold;padding:2px 7px;border-radius:10px;white-space:nowrap;">
                        {style['label']}
                    </span>
                </div>
                <span style="color:#95a5a6;font-size:11px;">Source : {s.source}</span>
                &nbsp;·&nbsp;
                <span style="color:#95a5a6;font-size:11px;">Score : {s.score}/100</span><br>
                {deadline_html}
                {location_html}
                {summary_html}
                {analyse_html}
                <a href="{s.url}" style="display:inline-block;margin-top:6px;padding:5px 14px;background:{style['badge_bg']};color:#fff;border-radius:4px;font-size:12px;text-decoration:none;font-weight:bold;">
                    Voir l'opportunité →
                </a>
            </div>"""

        sections_html += f"""
        <div style="margin-bottom:32px;">
            <h2 style="color:#2c3e50;border-bottom:2px solid {VERDICT_STYLE['BON']['border']};padding-bottom:6px;">
                {icon} {label} <span style="font-size:14px;color:#7f8c8d;">({len(ops)})</span>
            </h2>
            {items_html}
        </div>"""

    total = len(scored_opps)
    html = f"""<!DOCTYPE html>
<html lang="fr">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"></head>
<body style="font-family:'Segoe UI',Arial,sans-serif;max-width:700px;margin:0 auto;padding:0;background:#ecf0f1;">

<div style="background:linear-gradient(135deg,#1a252f,#2980b9);padding:30px;text-align:center;">
    <h1 style="color:#fff;margin:0;font-size:26px;">🚀 Opportunity Tracker</h1>
    <p style="color:#aed6f1;margin:8px 0 0 0;font-size:14px;">{today} · Digest personnalisé pour Prince 🇧🇯</p>
</div>

<div style="background:#fff;padding:20px 24px 8px 24px;">
    <div style="background:#f8f9fa;border-radius:8px;padding:14px 18px;margin-bottom:20px;">
        <p style="margin:0;color:#2c3e50;font-size:14px;">
            Bonjour <strong>Prince</strong> 👋 — voici ta sélection filtrée et analysée du jour.<br>
            <strong style="color:#27ae60;">{top_count} TOP</strong> &nbsp;·&nbsp;
            <strong style="color:#3498db;">{bon_count} BONS</strong> &nbsp;·&nbsp;
            <strong style="color:#7f8c8d;">{total} au total</strong>
            &nbsp;— pertinents pour un dev fullstack junior béninois.
        </p>
    </div>
    {sections_html}
</div>

<div style="background:#1a252f;padding:16px;text-align:center;">
    <p style="color:#566573;font-size:11px;margin:0;">
        Opportunity Tracker · Digest automatique quotidien<br>
        Profil : Dev Fullstack Junior · Bénin · Bac+3<br>
        Pour modifier : <code style="color:#aaa;">config.py</code> · Pour arrêter : <code style="color:#aaa;">crontab -e</code>
    </p>
</div>

</body>
</html>"""
    return html


def _build_text(scored_opps: list) -> str:
    today = date.today().strftime("%d/%m/%Y")
    lines = [f"=== Opportunity Tracker — {today} ===", f"Digest pour Prince (Dev Fullstack Junior, Bénin)\n"]
    by_cat: dict[str, list] = {}
    for s in scored_opps:
        by_cat.setdefault(s.category, []).append(s)
    for cat, ops in by_cat.items():
        label = CATEGORY_LABELS.get(cat, cat.capitalize())
        lines.append(f"\n[ {label} ] ({len(ops)} résultats)")
        lines.append("-" * 50)
        for s in ops:
            lines.append(f"• [{s.verdict} {s.score}/100] {s.title}")
            lines.append(f"  Source: {s.source}")
            if s.deadline:
                lines.append(f"  Deadline: {s.deadline}")
            if s.location:
                lines.append(f"  Lieu: {s.location}")
            lines.append(f"  Analyse: {s.analyse}")
            lines.append(f"  Lien: {s.url}\n")
    return "\n".join(lines)


def send_digest(scored_opps: list) -> bool:
    if not scored_opps:
        print("[mailer] Aucune opportunité à envoyer.")
        return False

    today = date.today().strftime("%d/%m/%Y")
    top_count = sum(1 for s in scored_opps if s.verdict == "TOP")
    subject = f"[Opportunities] {len(scored_opps)} offres · {top_count} TOP pour toi · {today}"

    payload = {
        "sender":     {"email": SENDER_EMAIL, "name": SENDER_NAME},
        "recipients": [{"email": MY_EMAIL, "name": MY_NAME}],
        "subject":    subject,
        "html":       _build_html(scored_opps),
        "text":       _build_text(scored_opps),
    }

    headers = {
        "Authorization": f"Bearer {MAILZEET_API_KEY}",
        "Content-Type":  "application/json",
    }

    try:
        resp = requests.post(MAILZEET_ENDPOINT, json=payload, headers=headers, timeout=30)
        if resp.status_code in (200, 201, 202):
            print(f"[mailer] ✓ Email envoyé ({len(scored_opps)} opportunités, {top_count} TOP) → {MY_EMAIL}")
            return True
        else:
            print(f"[mailer] ✗ Erreur {resp.status_code}: {resp.text}")
            return False
    except Exception as e:
        print(f"[mailer] ✗ Exception: {e}")
        return False
