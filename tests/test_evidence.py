import csv
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def canon(s):
    s = (s.replace("ﬂ", "fl").replace("ﬁ", "fi")
         .replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
         .replace("–", "-").replace("—", "-").replace("−", "-").replace("≤", "<=")
         .replace("≥", ">=").replace("µ", "u").replace("μ", "u").replace("α", "alpha"))
    return re.sub(r"\s+", " ", s).strip()


def test_phase11_and_phase12_quotes_match_saved_excerpts():
    sources = {}
    for p in ["literature/web_evidence_excerpts.json", "literature/fulltext_evidence_excerpts.json"]:
        for s in json.loads((ROOT / p).read_text(encoding="utf-8")):
            sources[s["id"]] = canon(" ".join(s["excerpts"]))
    with (ROOT / "results" / "phase11_web_evidence.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            assert canon(row["quoted_sentence"]) in sources[row["source_id"]]
    with (ROOT / "results" / "phase12_parameter_table.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        assert len(rows) >= 40
        for row in rows:
            assert canon(row["quote"]) in sources[row["source_id"]]


def test_phase10_abstract_quotes_match_local_openalex_records():
    records = json.loads((ROOT / "literature" / "openalex_screening.json").read_text(encoding="utf-8"))
    by_doi = {r.get("doi", "").lower(): canon(r.get("abstract") or "") for r in records}
    with (ROOT / "results" / "phase10_evidence_constraints.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
        assert len(rows) >= 12
        for row in rows:
            assert canon(row["quoted_abstract_sentence"]) in by_doi[row["doi"].lower()]
