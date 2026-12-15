import csv
import json
import pathlib
from statistics import NormalDist

ROOT = pathlib.Path(__file__).resolve().parent.parent


def test_phase21_multipliers_formula_and_monotonic():
    rows = list(csv.DictReader((ROOT / "results" / "phase21_detection_multipliers.csv").open(encoding="utf-8")))
    nd = NormalDist()
    for r in rows:
        n = int(r["n_per_group"])
        power = float(r["power"])
        expected = (nd.inv_cdf(0.975) + nd.inv_cdf(power)) * (2.0 / n) ** 0.5
        assert abs(float(r["min_detectable_difference_over_sigma"]) - round(expected, 4)) < 1e-4
    for power in ["0.8", "0.9"]:
        sub = sorted([r for r in rows if r["power"] == power], key=lambda x: int(x["n_per_group"]))
        vals = [float(r["min_detectable_difference_over_sigma"]) for r in sub]
        assert vals == sorted(vals, reverse=True)


def test_phase21_no_measurements_and_design_steps():
    s = json.loads((ROOT / "results" / "phase21_summary.json").read_text(encoding="utf-8"))
    assert s["no_new_measurements"] is True
    assert s["design_steps"] == ["D1", "D2", "D3", "D4", "D5", "D6"]
    scen = list(csv.DictReader((ROOT / "results" / "phase21_scenario_thresholds.csv").open(encoding="utf-8")))
    assert scen
    assert all(r["status"] == "hypothetical_precision_scenario_not_measurement" for r in scen)
    design = list(csv.DictReader((ROOT / "results" / "phase21_t3_design_matrix.csv").open(encoding="utf-8")))
    assert [r["step_id"] for r in design] == ["D1", "D2", "D3", "D4", "D5", "D6"]
