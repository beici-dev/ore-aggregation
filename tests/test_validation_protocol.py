import json
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import run_phase18 as p18


def test_phase18_counts_and_statuses():
    s = json.loads((ROOT / "results" / "phase18_summary.json").read_text(encoding="utf-8"))
    gaps = pd.read_csv(ROOT / "results" / "phase18_evidence_gap_matrix.csv")
    prot = pd.read_csv(ROOT / "results" / "phase18_validation_protocol.csv")
    crit = pd.read_csv(ROOT / "results" / "phase18_falsification_criteria.csv")
    src = pd.read_csv(ROOT / "results" / "phase18_source_register.csv")
    assert s["n_sources"] == len(src) == 9
    assert s["n_gaps"] == len(gaps) == 8
    assert s["n_protocols"] == len(prot) == 8
    assert s["n_falsification_criteria"] == len(crit) == 10
    assert s["n_quote_mismatches"] == 0
    assert s["all_protocols_not_started"] is True
    assert set(gaps.protocol_id) == set(prot.protocol_id)
    assert set(gaps.priority) <= {"P1", "P2", "P3"}


def test_phase18_quotes_are_verbatim():
    gaps = pd.read_csv(ROOT / "results" / "phase18_evidence_gap_matrix.csv")
    sources = {}
    for fn in ["fulltext_evidence_excerpts.json", "web_evidence_excerpts.json"]:
        for item in json.loads((ROOT / "literature" / fn).read_text(encoding="utf-8")):
            sources[item["id"]] = item["excerpts"]
    checks = 0
    for _, row in gaps.iterrows():
        for part in row["verified_quotes"].split(" || "):
            marker, quote = part.split("] ", 1)
            sid, idx = marker[1:].rsplit("#", 1)
            assert quote in sources[sid][int(idx)]
            checks += 1
    assert checks >= 20


def test_phase18_derived_ratios_match_inputs():
    s = json.loads((ROOT / "results" / "phase18_summary.json").read_text(encoding="utf-8"))
    a = s["model_anchors"]
    t2d_min, t2d_max = a["phase6_T2D_range_s"]
    teff_min, teff_max = a["phase17_joint_T_eff_range_s"]
    assert abs(a["derived_acceleration_range"][0] - t2d_min / teff_max) < 1e-9
    assert abs(a["derived_acceleration_range"][1] - t2d_max / teff_min) < 1e-9
    assert 0 < a["derived_T_eff_over_Darcy_ratio_range"][0] < a["derived_T_eff_over_Darcy_ratio_range"][1] < 1
