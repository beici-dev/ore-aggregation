import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase19_portfolio_structure_and_screen_counts():
    s = json.loads((ROOT / "results" / "phase19_summary.json").read_text(encoding="utf-8"))
    p = pd.read_csv(ROOT / "results" / "phase19_opportunity_portfolio.csv")
    screen = pd.read_csv(ROOT / "literature" / "phase19_openalex_screen.csv")
    assert s["n_ideas"] == len(p) == 8
    assert s["n_openalex_records"] == len(screen) == 159
    assert s["n_queries"] == 27
    assert p["idea_id"].is_unique
    assert set(p["standalone_paper_candidate"]) == {"yes"}
    assert p["minimal_publishable_unit"].notna().all()
    assert p["falsification_test"].notna().all()
    for col in ["score_novelty", "score_impact", "score_feasibility", "score_standalone"]:
        assert p[col].between(1, 5).all()
    assert set(p["tier"]) <= {"near_term_pilot", "high_risk_high_reward"}


def test_phase19_closest_dois_resolve_to_saved_sources_or_screen():
    s = json.loads((ROOT / "results" / "phase19_summary.json").read_text(encoding="utf-8"))
    screen = json.loads((ROOT / "literature" / "phase19_openalex_screen.json").read_text(encoding="utf-8"))
    dofs = {r["doi"].lower() for r in screen if r.get("doi")}
    for fn in ["fulltext_evidence_excerpts.json", "web_evidence_excerpts.json"]:
        for item in json.loads((ROOT / "literature" / fn).read_text(encoding="utf-8")):
            if item.get("doi"):
                dofs.add(item["doi"].lower())
    for idea in s["portfolio"]:
        assert idea["closest_prior_work"], idea["idea_id"]
        for w in idea["closest_prior_work"]:
            assert w["doi"].lower() in dofs, w
            assert w["title"]
    assert len(s["backlog_candidates_not_yet_screened"]) >= 3
