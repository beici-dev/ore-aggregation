import csv
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase25_counts_and_feedback_sign():
    s = json.loads((ROOT / "results" / "phase25_summary.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader((ROOT / "results" / "phase25_two_way_regime.csv").open(encoding="utf-8")))
    agg = list(csv.DictReader((ROOT / "results" / "phase25_aggregation_grid.csv").open(encoding="utf-8")))
    assert s["no_new_measurements"] is True
    assert s["n_regime_rows"] == len(rows) == 160
    assert len(agg) == 64
    assert abs(s["max_aggregation_mass_relative_error"] - 0.0012404995437745145) < 1e-12
    assert s["grid"]["evaluated_C0_mg_L"] == [1.0, 3.0, 10.0, 30.0]
    # feedback always <= no_feedback deposited fraction in this grid
    d = {}
    for r in rows:
        key = (float(r["Df"]), float(r["alpha"]), float(r["C0_mg_L"]), float(r["u_m_per_s"]))
        d.setdefault(key, {})[r["mode"]] = float(r["deposited_fraction"])
    for k, v in d.items():
        assert v["feedback"] <= v["no_feedback"] + 1e-9
    assert s["feedback_minus_no_feedback_deposited_fraction_range"][0] < 0
    # distance = u * t50 when defined
    for r in rows:
        if r["mode"] == "feedback" and r["distance_50pct_deposition_m"] != "":
            u = float(r["u_m_per_s"])
            t50 = float(r["t50_s"])
            dist = float(r["distance_50pct_deposition_m"])
            assert abs(dist - u * t50) / dist < 1e-9


def test_phase25_examples():
    s = json.loads((ROOT / "results" / "phase25_summary.json").read_text(encoding="utf-8"))
    ex = s["examples"]
    a = ex["Df2_C0_10_a1_u1e-5"]
    assert abs(a["feedback_deposited_fraction"] - 0.6464933244559014) < 1e-12
    assert abs(a["no_feedback_deposited_fraction"] - 0.7237665240306461) < 1e-12
    assert abs(a["feedback_distance_50pct_m"] - 619.9462425801989) < 1e-9
    b = ex["Df3_C0_10_a1_u1e-5"]
    assert b["feedback_deposited_fraction"] > 0.999
    assert b["feedback_distance_50pct_m"] < 10.0
