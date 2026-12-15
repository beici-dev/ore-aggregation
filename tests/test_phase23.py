import csv
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase23_grid_and_stokes_number_relations():
    rows = list(csv.DictReader((ROOT / "results" / "phase23_settling_advection_grid.csv").open(encoding="utf-8")))
    assert len(rows) == 1125
    for r in rows[::37]:
        vs = float(r["Stokes_number_St"])  # not used; compute from particle table below
    part = list(csv.DictReader((ROOT / "results" / "phase23_particle_settling_scales.csv").open(encoding="utf-8")))
    assert len(part) == 25
    vs_map = {(float(x["Df"]), float(x["r_nm"])): float(x["settling_velocity_m_per_s"]) for x in part}
    for r in rows[::97]:
        df = float(r["Df"])
        rnm = float(r["r_nm"])
        L = float(r["L_m"])
        H = float(r["H_m"])
        u = float(r["u_m_per_s"])
        expected_st = vs_map[(df, rnm)] * L / (u * H)
        assert abs(float(r["Stokes_number_St"]) - expected_st) / max(expected_st, 1e-30) < 1e-9
        expected_f = 1.0 - math.exp(-expected_st)
        assert abs(float(r["deposited_fraction_over_L"]) - expected_f) < 1e-12


def test_phase23_thresholds_and_summary():
    s = json.loads((ROOT / "results" / "phase23_summary.json").read_text(encoding="utf-8"))
    assert s["no_new_measurements"] is True
    assert s["n_grid_rows"] == 1125
    assert s["n_particle_classes"] == 25
    assert len(s["stokes_warning_classes"]) == 2
    t = s["selected_thresholds_L1000m_H10m"]
    # Df=2 porous floc threshold is lower than Df=3 compact at 1 um
    assert t["Df2_r1000nm"]["u_50pct_deposition_m_per_s"] < t["Df3_r1000nm"]["u_50pct_deposition_m_per_s"]
    assert t["Df2_r5nm"]["u_50pct_deposition_m_per_s"] < t["Df2_r1000nm"]["u_50pct_deposition_m_per_s"]
    # u90 < u50 for 50%/90% deposition
    for k, v in t.items():
        assert v["u_90pct_deposition_m_per_s"] < v["u_50pct_deposition_m_per_s"]
