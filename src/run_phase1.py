"""Run Phase 1 exploratory sweeps of the sectional aggregation model."""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import aggregation as agg

RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)

T_END = 1800.0  # s, illustrative fluid residence time in a fault/fracture zone
ALPHAS = np.logspace(-4, 0, 9)
GS = np.logspace(-2, 2, 5)
C0_VALUES = [1e-3, 1e-2]  # kg/m3 = 1 and 10 mg/L suspended particle mass


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    t0 = time.time()
    rows = []
    for C0 in C0_VALUES:
        for alpha in ALPHAS:
            for G in GS:
                out, _, _ = agg.run_point(float(alpha), float(G), t_end=T_END, C0=C0, n_bins=48, r_max=1e-3)
                out["C0_mg_L"] = C0 * 1000.0
                rows.append(out)
            print(f"C0={C0*1000:g} mg/L alpha={alpha:.0e} done", flush=True)
    fields = ["C0_mg_L", "alpha", "G", "t_end", "mass_fraction_gt1um", "mass_fraction_gt10um",
              "median_mass_radius_um", "mass_weighted_settling_m_per_s",
              "settling_time_1mm_s", "mass_relative_error", "C0", "r0_nm", "T_K"]
    with (RESULTS / "phase1_grid.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # Concentration sensitivity at maximum attachment efficiency, two shear levels.
    conc = []
    c0_list = np.logspace(-5, -2, 9)  # 0.01 to 10 mg/L
    for G in [1.0, 100.0]:
        for C0 in c0_list:
            out, _, _ = agg.run_point(1.0, G, t_end=T_END, C0=float(C0), n_bins=48, r_max=1e-3)
            out["C0_mg_L"] = float(C0) * 1000.0
            conc.append(out)
    with (RESULTS / "phase1_concentration_sweep.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(conc[0].keys()))
        w.writeheader()
        w.writerows(conc)

    # Selected time histories at 10 mg/L
    curves = []
    reps = [
        ("alpha=0.01, G=1", 0.01, 1.0),
        ("alpha=0.1, G=1", 0.1, 1.0),
        ("alpha=1, G=1", 1.0, 1.0),
        ("alpha=1, G=10", 1.0, 10.0),
        ("alpha=1, G=100", 1.0, 100.0),
    ]
    for label, alpha, G in reps:
        p = agg.ModelParams(alpha=alpha, G=G, C0=1e-2)
        model = agg.AggregationModel(p)
        times = np.unique(np.r_[0.0, np.logspace(0, np.log10(T_END), 45)])
        sol = model.simulate(T_END, t_eval=times)
        for t, y in zip(sol.t, sol.y.T):
            s = model.summarize(y)
            curves.append({"label": label, "alpha": alpha, "G": G, "t_s": float(t), **s})
    with (RESULTS / "phase1_time_curves.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(curves[0].keys()))
        w.writeheader()
        w.writerows(curves)

    # Summary derived only from the emitted CSV values.
    max_err = max(float(r["mass_relative_error"]) for r in rows)
    max_frac = max(float(r["mass_fraction_gt1um"]) for r in rows)
    n_gt1 = sum(1 for r in rows if float(r["mass_fraction_gt1um"]) > 0.01)
    summary = {
        "t_end_s": T_END,
        "n_grid_points": len(rows),
        "max_mass_relative_error": max_err,
        "max_mass_fraction_gt1um": max_frac,
        "grid_points_with_frac_gt1um_above_0.01": n_gt1,
        "note": "Exploratory sweep; numeric defaults are illustrative hydrothermal values, not site-calibrated.",
    }
    meta = {
        "model": "sectional Smoluchowski aggregation (Brownian + shear + differential settling)",
        "t_end_s": T_END,
        "alphas": ALPHAS.tolist(),
        "G_s-1": GS.tolist(),
        "C0_kg_m3": C0_VALUES,
        "default_params": agg.ModelParams().__dict__,
        "code_sha256": sha256(ROOT / "src" / "aggregation.py"),
        "runtime_s": round(time.time() - t0, 2),
        "summary": summary,
    }
    (RESULTS / "phase1_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (RESULTS / "phase1_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"wrote {len(rows)} grid points, {len(conc)} concentration points, {len(curves)} curves in {time.time()-t0:.1f}s")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
