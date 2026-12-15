"""Phase 19: rapid OpenAlex novelty screen for standalone research opportunities.

This is a metadata/abstract screening pass only, not a systematic review and not
proof that an idea is unstudied. Records are real OpenAlex metadata saved verbatim
(with reconstructed abstracts where available).
"""
from __future__ import annotations

import csv
import json
import pathlib
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "literature"
OUT.mkdir(exist_ok=True)

QUERIES = {
    "I1_colloidal_chronometry": [
        "nanoparticle aggregation hydrothermal vein duration",
        "colloidal texture geospeedometer ore deposit",
        "nanoparticle size distribution ore-forming duration",
        "hydrothermal vein geochronology duration ore deposition",
    ],
    "I2_self_clogging_valves": [
        "colloidal clogging fracture permeability hydrothermal",
        "nanoparticle deposition fracture aperture feedback permeability",
        "vein banding colloidal clogging ore shoot",
    ],
    "I3_porosity_paradox": [
        "fractal floc settling transport ore-forming particles",
        "fractal dimension aggregation settling hydrothermal nanoparticle",
        "porous floc focusing transport",
    ],
    "I4_ag_isotope_fingerprint": [
        "silver isotope fractionation silver sulfide nanoparticle",
        "silver isotope epithermal acanthite ore",
        "isotope fractionation colloidal aggregation ore deposit",
        "silver isotope composition ore minerals fractionation",
    ],
    "I5_boiling_bubble_flotation": [
        "boiling bubble nanoparticle aggregation hydrothermal ore",
        "bubble flotation nanoparticles hydrothermal fluid",
        "boiling-induced colloidal gold silver ore",
        "mineral nanoparticle bubble attachment flotation",
    ],
    "I6_channelization_bound": [
        "fault valve colloidal transport time scale ore genesis",
        "channelized fluid flow nanoparticle transport ore deposit",
        "Darcy fault valve particle focusing mineralization",
    ],
    "I7_fracture_size_sorting": [
        "colloid size exclusion fracture network transport",
        "hydrodynamic chromatography colloids fractures",
        "nanoparticle size sorting fracture ore vein",
    ],
    "I8_silica_armored_colloids": [
        "colloidal silica stabilization metal nanoparticles hydrothermal fluid",
        "silica nanoparticles gold colloid hydrothermal stability",
        "Ag2S nanoparticle stability high salinity silica",
    ],
}

MAILTO = "open-science@example.org"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "ore-aggregation-literature/0.2"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 + attempt * 2)
    raise RuntimeError("unreachable")


def abstract_from_inverted(inv):
    if not inv:
        return ""
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    pos.sort()
    return " ".join(w for _, w in pos)


rows = []
for idea_id, qs in QUERIES.items():
    for q in qs:
        params = urllib.parse.urlencode({
            "search": q,
            "per-page": "6",
            "sort": "relevance_score:desc",
            "mailto": MAILTO,
        })
        data = fetch_json("https://api.openalex.org/works?" + params)
        for rank, work in enumerate(data.get("results", []), start=1):
            loc = work.get("primary_location") or {}
            src = (loc.get("source") or {}).get("display_name") or ""
            rows.append({
                "idea_id": idea_id,
                "query": q,
                "rank": rank,
                "title": work.get("title") or "",
                "year": work.get("publication_year") or "",
                "venue": src,
                "doi": (work.get("doi") or "").replace("https://doi.org/", ""),
                "openalex_id": work.get("id") or "",
                "cited_by": work.get("cited_by_count") or 0,
                "is_retracted": bool(work.get("is_retracted")),
                "url": work.get("doi") or work.get("id") or "",
                "abstract": abstract_from_inverted(work.get("abstract_inverted_index"))[:1200],
            })
        time.sleep(0.25)

(OUT / "phase19_openalex_screen.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
fields = ["idea_id", "query", "rank", "title", "year", "venue", "doi", "openalex_id",
          "cited_by", "is_retracted", "url", "abstract"]
with (OUT / "phase19_openalex_screen.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"saved {len(rows)} records / {len(QUERIES)} idea queries -> literature/phase19_openalex_screen.csv")
for idea_id in QUERIES:
    sub = [r for r in rows if r["idea_id"] == idea_id]
    print(f"\n== {idea_id} ({len(sub)} records)")
    for r in sub[:6]:
        print(f"  [{r['rank']}] {r['year']} | {r['title'][:105]} | {r['venue'][:30]}")
