import json
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase22_t8_screen_saved_and_in_portfolio():
    s = json.loads((ROOT / "results" / "phase22_t8_screen_summary.json").read_text(encoding="utf-8"))
    rows = pd.read_csv(ROOT / "literature" / "phase22_t8_screen.csv")
    closest = json.loads((ROOT / "literature" / "phase22_closest_works.json").read_text(encoding="utf-8"))
    p = pd.read_csv(ROOT / "results" / "phase20_opportunity_portfolio.csv")
    assert s["n_queries"] == 6
    assert s["n_records"] == len(rows) == 36
    assert s["n_closest_doi_resolved"] == len(closest) == 6
    assert "T8" in set(p["idea_id"])
    t8 = p[p.idea_id == "T8"].iloc[0]
    assert t8["fit_to_profile_1to5"] == 5
    assert t8["standalone_paper_candidate"] == "yes"
    for doi in ["10.1139/cjes-2021-0035", "10.4095/296333", "10.1038/s41467-024-54726-9"]:
        assert doi.lower() in closest
        assert doi.lower() in t8["closest_prior_work"].lower()
