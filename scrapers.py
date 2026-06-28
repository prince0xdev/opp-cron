"""
Scrapers — lit les sources depuis config.py, ne contient que la logique technique.
Pour ajouter/enlever des sources : édite RSS_SOURCES dans config.py.
"""

import re
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Optional

import requests
from config import RSS_SOURCES


@dataclass
class Opportunity:
    title:    str
    url:      str
    category: str
    source:   str
    deadline: Optional[str] = None
    location: Optional[str] = None
    summary:  Optional[str] = None
    tags:     list[str]     = field(default_factory=list)


def _fetch(url: str, timeout: int = 12) -> Optional[str]:
    try:
        resp = requests.get(url, timeout=timeout, headers={
            "User-Agent": "Mozilla/5.0 (compatible; OpportunityBot/2.0)"
        })
        if resp.status_code == 200:
            return resp.text
    except Exception as e:
        print(f"  [WARN] {url.split('/')[2]} inaccessible : {e.__class__.__name__}")
    return None


def _parse_rss(xml_text: str, category: str, source: str) -> list[Opportunity]:
    ops = []
    try:
        root = ET.fromstring(xml_text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}

        # RSS 2.0
        for item in root.findall(".//item"):
            title = item.findtext("title", "").strip()
            link  = item.findtext("link", "").strip()
            desc  = re.sub(r"<[^>]+>", " ", item.findtext("description", "")).strip()[:400]
            if title and link:
                ops.append(Opportunity(
                    title=title, url=link,
                    category=category, source=source,
                    summary=desc or None
                ))

        # Atom
        for entry in root.findall("atom:entry", ns):
            title   = entry.findtext("atom:title", "", ns).strip()
            link_el = entry.find("atom:link", ns)
            link    = (link_el.get("href", "") if link_el is not None else "").strip()
            summ    = entry.findtext("atom:summary", "", ns).strip()[:400]
            if title and link:
                ops.append(Opportunity(
                    title=title, url=link,
                    category=category, source=source,
                    summary=summ or None
                ))
    except ET.ParseError:
        pass
    return ops


def scrape_rss_sources() -> list[Opportunity]:
    """Scrape toutes les sources définies dans config.RSS_SOURCES."""
    results = []
    for src in RSS_SOURCES:
        html = _fetch(src["url"])
        if html:
            ops = _parse_rss(html, src["category"], src["source"])
            if ops:
                print(f"  [{src['source']}] {len(ops)} trouvées")
            results.extend(ops)
    return results


def scrape_daad() -> list[Opportunity]:
    """Bourses DAAD Allemagne — JSON public."""
    results = []
    html = _fetch("https://www2.daad.de/medien/deutschland/stipendien/datenbank/json/daad_scholarships.json")
    if html:
        try:
            data = json.loads(html)
            items = data if isinstance(data, list) else data.get("scholarships", [])
            for s in items[:15]:
                name = s.get("name", s.get("title", ""))
                link = s.get("link", s.get("url", "https://www2.daad.de"))
                if name:
                    results.append(Opportunity(
                        title=name, url=link,
                        category="bourse", source="DAAD",
                        location="Allemagne",
                        summary=(s.get("description", "") or "")[:400] or None
                    ))
            if results:
                print(f"  [DAAD] {len(results)} bourses trouvées")
        except Exception:
            pass
    return results


def scrape_devpost_hackathons() -> list[Opportunity]:
    """Hackathons DevPost ouverts — atom feed."""
    html = _fetch("https://devpost.com/hackathons.atom")
    if not html:
        return []
    ops = _parse_rss(html, "formation", "DevPost")
    if ops:
        print(f"  [DevPost] {len(ops)} hackathons")
    return ops


def collect_all() -> list[Opportunity]:
    print("Collecte des opportunités...")
    all_ops: list[Opportunity] = []
    all_ops.extend(scrape_rss_sources())
    all_ops.extend(scrape_daad())

    # Déduplique par URL
    seen, unique = set(), []
    for op in all_ops:
        if op.url not in seen:
            seen.add(op.url)
            unique.append(op)

    print(f"  → {len(unique)} opportunités uniques collectées.\n")
    return unique


if __name__ == "__main__":
    ops = collect_all()
    for o in ops[:5]:
        print(f"[{o.category}] {o.title[:80]} ({o.source})")
