import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase20_portfolio_structure_and_counts():
    s = json.loads((ROOT / "results" / "phase20_summary.json").read_text(encoding="utf-8"))
    p = pd.read_csv(ROOT / "results" / "phase20_opportunity_portfolio.csv")
    screen = pd.read_csv(ROOT / "literature" / "phase20_crossref_screen.csv")
    assert "同位素地球化学" in s["user_profile"] and "沉积学" in s["user_profile"]
    assert s["n_ideas"] == len(p) == 8
    assert "T8" in set(p["idea_id"])
    assert s["n_crossref_records"] == len(screen) == 162
    assert s["n_queries"] == 27
    assert p["idea_id"].is_unique
    assert set(p["standalone_paper_candidate"]) == {"yes"}
    assert p["minimal_publishable_unit"].notna().all()
    assert p["falsification_test"].notna().all()
    assert p["fit_to_profile_1to5"].between(1, 5).all()
    for col in ["score_novelty", "score_impact", "score_feasibility", "score_standalone"]:
        assert p[col].between(1, 5).all()
    assert set(p["tier"]) <= {"near_term_pilot", "high_risk_high_reward"}


def test_phase20_closest_dois_resolve():
    s = json.loads((ROOT / "results" / "phase20_summary.json").read_text(encoding="utf-8"))
    closest = json.loads((ROOT / "literature" / "phase20_closest_works.json").read_text(encoding="utf-8"))
    closest22 = json.loads((ROOT / "literature" / "phase22_closest_works.json").read_text(encoding="utf-8"))
    screen = json.loads((ROOT / "literature" / "phase20_crossref_screen.json").read_text(encoding="utf-8"))
    p19 = json.loads((ROOT / "literature" / "phase19_openalex_screen.json").read_text(encoding="utf-8"))
    known = set(closest) | set(closest22)
    for r in screen + p19:
        if r.get("doi"):
            known.add(r["doi"].lower())
    for fn in ["fulltext_evidence_excerpts.json", "web_evidence_excerpts.json"]:
        for item in json.loads((ROOT / "literature" / fn).read_text(encoding="utf-8")):
            if item.get("doi"):
                known.add(item["doi"].lower())
    for idea in s["portfolio"]:
        assert idea["closest_prior_work"]
        for w in idea["closest_prior_work"]:
            assert w["doi"].lower() in known
            assert w["title"]
    assert len(s["backlog_candidates_not_yet_screened"]) >= 3
