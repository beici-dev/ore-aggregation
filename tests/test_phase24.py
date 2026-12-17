import csv
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase24_counts_and_relations():
    s = json.loads((ROOT / "results" / "phase24_summary.json").read_text(encoding="utf-8"))
    ts = list(csv.DictReader((ROOT / "results" / "phase24_aggregation_timeseries.csv").open(encoding="utf-8")))
    u50 = list(csv.DictReader((ROOT / "results" / "phase24_u50_table.csv").open(encoding="utf-8")))
    reg = list(csv.DictReader((ROOT / "results" / "phase24_coupled_regime.csv").open(encoding="utf-8")))
    assert s["no_new_measurements"] is True
    assert s["n_scenarios"] == 18
    assert len(ts) == 72 and len(reg) == 360 and len(u50) == 72
    assert abs(s["max_mass_relative_error"] - 0.0012404995437745145) < 1e-12
    for r in u50[::7]:
        v = float(r["v_eff_m_per_s"])
        expected = v * 1000.0 / (10.0 * math.log(2.0))
        assert abs(float(r["u50_L1000m_H10m_m_per_s"]) - expected) / expected < 1e-9
    for r in reg[::11]:
        st = float(r["Stokes_number_St"])
        f = float(r["deposited_fraction"])
        assert abs(f - (1.0 - math.exp(-st))) < 1e-12


def test_phase24_trends_and_examples():
    ts = list(csv.DictReader((ROOT / "results" / "phase24_aggregation_timeseries.csv").open(encoding="utf-8")))
    # t=0 all same initial 5 nm settling velocity
    t0 = [float(r["mass_weighted_settling_m_per_s"]) for r in ts if float(r["t_s"]) == 0.0]
    assert len(t0) == 18 and all(abs(v - 1.6180106542226227e-09) < 1e-18 for v in t0)
    # Df=2 porous mass-weighted velocity lower than Df=3 compact at t=1800, C0=10, alpha=1
    def v(df):
        r = next(x for x in ts if float(x["t_s"]) == 1800.0 and float(x["Df"]) == df
                 and float(x["C0_mg_L"]) == 10.0 and float(x["alpha"]) == 1.0)
        return float(r["mass_weighted_settling_m_per_s"])
    assert v(2.0) < v(3.0)
    s = json.loads((ROOT / "results" / "phase24_summary.json").read_text(encoding="utf-8"))
    ex = s["examples_t1800"]
    assert abs(ex["Df2_C0_10_alpha1"]["v_eff_m_per_s"] - 1.2865150346101404e-07) < 1e-18
    assert abs(ex["Df3_C0_10_alpha1"]["u50_L1000m_H10m_m_per_s"] - 0.0017746031443385039) < 1e-15
