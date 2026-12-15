"""Phase 20: rapid Crossref metadata screen for isotope-geochemistry + sedimentology
+ ore-deposit research opportunities tailored to the user's specialty.

Metadata screen only; not a systematic review. (OpenAlex search returned HTTP 429
during this run, so Crossref's public works API is used instead.)
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "literature"
OUT.mkdir(exist_ok=True)

QUERIES = {
    "T1_sediment_hosted_colloid": [
        "sulfide nanoparticles sediment-hosted base metal deposit",
        "colloidal transport sedimentary exhalative ore genesis",
        "Kupferschiefer silver copper sulfide nanoparticles",
        "Mississippi Valley type sulfide nanoparticles",
    ],
    "T2_sulfide_isotope_attachment": [
        "sulfur isotope fractionation pyrite nanoparticle aggregation",
        "isotope fractionation nanoparticle attachment crystal growth sulfide",
        "in situ sulfur isotope pyrite framboid nanoparticle",
        "crystallization by particle attachment sulfide",
    ],
    "T3_carbonate_clumped_attachment": [
        "clumped isotope particle attachment calcite",
        "nonclassical crystallization clumped isotope carbonate",
        "particle attachment calcite isotope fractionation",
        "crystallization by particle attachment calcite",
    ],
    "T4_ag2s_diagenesis_isotopes": [
        "silver sulfide nanoparticles diagenesis sediment",
        "silver isotope black shale redox",
        "silver nanoparticle sulfidation organic matter sediment",
        "silver isotope composition ore minerals fractionation",
    ],
    "T5_ree_claystone_aggregation": [
        "rare earth element nanoparticles claystone enrichment isotope",
        "ion adsorption rare earth deposit nanoparticles aggregation",
        "rare earth elements phyllosilicates isotope",
    ],
    "T6_lacustrine_geothermal_archive": [
        "geothermal sinter metal nanoparticles record",
        "lacustrine hydrothermal sediments metal anomaly isotope",
        "hydrothermal lake sediments metal nanoparticles isotope",
        "hot spring sediments trace metals isotope",
    ],
    "T7_metal_isotope_particulate_shuttle": [
        "metal isotope particulate shuttle euxinic sediment",
        "zinc cadmium isotope black shale sulfide",
        "silver isotope marine sediment redox",
        "trace metal authigenic enrichment reducing sediments",
    ],
}

UA = "ore-aggregation-literature/0.3 (mailto:open-science@example.org)"


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:
            if attempt == 3:
                raise
            wait = 3 * (attempt + 1)
            print(f"retry after {wait}s ({exc})", flush=True)
            time.sleep(wait)
    raise RuntimeError("unreachable")


def year_of(item):
    for key in ["published-print", "published-online", "issued", "created"]:
        dp = (item.get(key) or {}).get("date-parts")
        if dp and dp[0] and dp[0][0]:
            return dp[0][0]
    return ""


def clean_abstract(text):
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()[:1200]


rows = []
for idea_id, qs in QUERIES.items():
    for q in qs:
        params = urllib.parse.urlencode({"query": q, "rows": 6})
        data = fetch_json("https://api.crossref.org/works?" + params)
        for rank, item in enumerate(data["message"]["items"], start=1):
            title = (item.get("title") or [""])[0]
            venue = (item.get("container-title") or [""])[0]
            doi = item.get("DOI") or ""
            rows.append({
                "idea_id": idea_id,
                "query": q,
                "rank": rank,
                "title": title,
                "year": year_of(item),
                "venue": venue,
                "doi": doi,
                "type": item.get("type") or "",
                "publisher": item.get("publisher") or "",
                "url": item.get("URL") or (f"https://doi.org/{doi}" if doi else ""),
                "abstract": clean_abstract(item.get("abstract")),
            })
        time.sleep(0.55)

(OUT / "phase20_crossref_screen.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
fields = ["idea_id", "query", "rank", "title", "year", "venue", "doi", "type", "publisher", "url", "abstract"]
with (OUT / "phase20_crossref_screen.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print(f"saved {len(rows)} records / {len(QUERIES)} ideas / {sum(len(v) for v in QUERIES.values())} queries -> literature/phase20_crossref_screen.csv")
for iid in QUERIES:
    print(iid, sum(1 for r in rows if r["idea_id"] == iid), "records")
