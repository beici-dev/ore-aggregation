"""Phase 22: rapid screening of candidate T8 (microbial vs colloidal Ag
enrichment in Burgess Shale-type black shales) via Crossref metadata.

Metadata screen only; not a systematic review. Saves nearest-work DOI metadata.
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
LIT = ROOT / "literature"
RES = ROOT / "results"
LIT.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

QUERIES = [
    "Burgess Shale silver enrichment",
    "microbial silver enrichment black shale",
    "silver sulfide nanoparticles black shale organic matter",
    "silver isotope black shale",
    "silver isotope organic matter sediment",
    "black shale base metal enrichment sedimentology isotope",
]

CLOSEST_DOIS = [
    "10.1139/cjes-2021-0035",   # Kimmig & Pratt 2022 microbially mediated Ag enrichment BST
    "10.4095/296333",           # Hess River Fm mid-Cambrian black shale base-metal enrichment
    "10.1038/s41467-024-54726-9",  # Chai 2024 Ag2S NP aggregation
    "10.1029/2020gc009097",     # Ag isotopes in ore minerals
    "10.1016/j.gca.2019.12.016",  # Se isotopes black shales
    "10.1016/j.oregeorev.2015.09.018",  # sulfide mineral chemistry sediment-hosted stratiform Cu
]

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
    return re.sub(r"\s+", " ", text).strip()[:1000]


rows = []
for q in QUERIES:
    params = urllib.parse.urlencode({"query": q, "rows": 6})
    data = fetch_json("https://api.crossref.org/works?" + params)
    for rank, item in enumerate(data["message"]["items"], start=1):
        rows.append({
            "query": q,
            "rank": rank,
            "title": (item.get("title") or [""])[0],
            "year": year_of(item),
            "venue": (item.get("container-title") or [""])[0],
            "doi": item.get("DOI") or "",
            "type": item.get("type") or "",
            "url": item.get("URL") or "",
            "abstract": clean_abstract(item.get("abstract")),
        })
    time.sleep(0.4)

(LIT / "phase22_t8_screen.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
with (LIT / "phase22_t8_screen.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

closest = {}
for doi in CLOSEST_DOIS:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    d = fetch_json(url)["message"]
    closest[doi.lower()] = {
        "doi": d.get("DOI", doi),
        "title": (d.get("title") or [""])[0],
        "year": year_of(d),
        "venue": (d.get("container-title") or [""])[0],
        "type": d.get("type", ""),
        "url": d.get("URL", f"https://doi.org/{doi}"),
    }
    time.sleep(0.35)
(LIT / "phase22_closest_works.json").write_text(json.dumps(closest, ensure_ascii=False, indent=2), encoding="utf-8")

summary = {
    "candidate": "T8 microbial templating versus colloidal silver sulfide aggregation in Burgess Shale-type black shales",
    "n_queries": len(QUERIES),
    "n_records": len(rows),
    "n_closest_doi_resolved": len(closest),
    "screen_scope_note": ("Rapid Crossref metadata screen on 2026-12-16; not systematic review; "
                          "novelty not certified and journal acceptance not guaranteed."),
    "queries": QUERIES,
    "closest_works": list(closest.values()),
}
(RES / "phase22_t8_screen_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"saved {len(rows)} T8 screen records / {len(QUERIES)} queries; {len(closest)} closest DOIs resolved")
