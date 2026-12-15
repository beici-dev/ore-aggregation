"""Query OpenAlex for a first literature-screening list (metadata only).

This is a screening index, not a full-text review. Records are real OpenAlex metadata;
abstracts are reconstructed from OpenAlex inverted indexes where available.
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "literature"
OUT.mkdir(exist_ok=True)

QUERIES = {
    "hydrothermal_nanoparticles": "hydrothermal gold nanoparticles ore fluids",
    "metal_colloids": "metal nanoparticles colloids hydrothermal ore genesis",
    "aggregation_kinetics": "particle aggregation kinetics shear Brownian Smoluchowski",
    "colloid_transport": "colloid transport deposition porous media fracture",
    "ore_textures": "nanoparticle attachment growth ore minerals textures",
    "fault_valve": "fault valve hydrothermal fluid flow mineralization",
    "reaction_permeability": "fluid rock reaction permeability fault zone mineralization",
}

MAILTO = "open-science@example.org"

def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "ore-aggregation-literature/0.1"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 + attempt * 2)
    raise RuntimeError("unreachable")

def abstract_from_inverted(inv: dict | None) -> str:
    if not inv:
        return ""
    positions = []
    for word, idxs in inv.items():
        for i in idxs:
            positions.append((i, word))
    positions.sort()
    return " ".join(w for _, w in positions)

rows = []
seen = set()
for theme, query in QUERIES.items():
    params = urllib.parse.urlencode({
        "search": query,
        "per-page": "8",
        "sort": "relevance_score:desc",
        "mailto": MAILTO,
    })
    data = fetch_json("https://api.openalex.org/works?" + params)
    for work in data.get("results", []):
        oid = work.get("id")
        if oid in seen:
            continue
        seen.add(oid)
        loc = work.get("primary_location") or {}
        src = (loc.get("source") or {}).get("display_name") or ""
        doi = work.get("doi") or ""
        rows.append({
            "theme": theme,
            "query": query,
            "openalex_id": oid,
            "title": work.get("title") or "",
            "year": work.get("publication_year") or "",
            "doi": doi.replace("https://doi.org/", ""),
            "venue": src,
            "cited_by": work.get("cited_by_count") or 0,
            "is_retracted": bool(work.get("is_retracted")),
            "url": work.get("doi") or oid,
            "abstract": abstract_from_inverted(work.get("abstract_inverted_index"))[:1600],
        })
    time.sleep(0.4)

(OUT / "openalex_screening.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
fields = ["theme", "query", "openalex_id", "title", "year", "doi", "venue", "cited_by", "is_retracted", "url", "abstract"]
with (OUT / "literature_screen.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"saved {len(rows)} unique records -> {OUT / 'literature_screen.csv'}")
for theme in QUERIES:
    n = sum(1 for r in rows if r["theme"] == theme)
    print(f"  {theme:24s} {n}")
