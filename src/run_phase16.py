"""Phase 16: heterogeneous fast-path travel-time ensemble and partial-channelization bounds.

Uses the Phase 15 Ag-130C open-pass curves to ask:
(1) how a lognormal flow-weighted distribution of effective transit times changes the
    maximum downstream yield and the required median acceleration;
(2) what fraction of flow must occupy optimal fast paths if the rest behaves like
    slow regional flow (near-zero downstream yield).
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RES.mkdir(exist_ok=True)


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time()
    with (RES / "phase15_fractal_open_pass.csv").open(encoding="utf-8") as f:
        raw = list(csv.DictReader(f))
    with (RES / "phase15_fractal_open_pass_optima.csv").open(encoding="utf-8") as f:
        opt15 = list(csv.DictReader(f))
    with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
        tmap = list(csv.DictReader(f))
    T2D = [float(r["T_s_meanflux"]) for r in tmap]
    T2D_lo, T2D_hi = min(T2D), max(T2D)

    dfs = sorted(set(float(r["Df"]) for r in raw))
    sigmas = [0.0, 0.5, 1.0, 1.5, 2.0]
    med_grid = np.unique(np.r_[np.logspace(2.0, 9.0, 201),
                               [float(r["best_T_eff_s"]) for r in opt15]])
    z, w = np.polynomial.hermite.hermgauss(41)
    w = w / math.sqrt(math.pi)

    curves = {}
    for df in dfs:
        rows = sorted([r for r in raw if abs(float(r["Df"]) - df) < 1e-9],
                      key=lambda r: float(r["T_eff_s"]))
        x = np.log(np.array([float(r["T_eff_s"]) for r in rows]))
        y = np.array([float(r["downstream_half_yield"]) for r in rows])
        ret = np.array([float(r["retained_fraction"]) for r in rows])
        curves[df] = (x, y, ret)

    def expect_curve(df, med, sigma):
        x, y, ret = curves[df]
        logt = math.log(med) + math.sqrt(2.0) * sigma * z
        ye = np.interp(logt, x, y, left=0.0, right=0.0)
        re = np.interp(logt, x, ret, left=0.0, right=0.0)
        return float(np.sum(w * ye)), float(np.sum(w * re))

    ens_rows = []
    best_rows = []
    for df in dfs:
        for sigma in sigmas:
            best = None
            for med in med_grid:
                y, ret = expect_curve(df, med, sigma)
                share = y / ret if ret > 1e-15 else 0.0
                row = {
                    "Df": df, "sigma_ln": sigma, "median_T_eff_s": float(med),
                    "expected_downstream_yield": y,
                    "expected_retained_fraction": ret,
                    "expected_downstream_share": share,
                }
                ens_rows.append(row)
                if best is None or y > best["expected_downstream_yield"]:
                    best = row
            best_row = dict(best)
            best_row["acceleration_min"] = T2D_lo / best["median_T_eff_s"]
            best_row["acceleration_max"] = T2D_hi / best["median_T_eff_s"]
            best_rows.append(best_row)
    write_csv(RES / "phase16_lognormal_ensemble.csv", ens_rows)
    write_csv(RES / "phase16_lognormal_optima.csv", best_rows)

    # Partial-channelization fraction thresholds based on best uniform open-pass yields.
    frac_rows = []
    for r in opt15:
        df = float(r["Df"])
        ymax = float(r["max_yield"])
        for thresh in [0.01, 0.05, 0.10]:
            frac_rows.append({
                "Df": df, "uniform_open_pass_max_yield": ymax,
                "target_downstream_yield": thresh,
                "min_fast_flow_fraction": thresh / ymax,
            })
    write_csv(RES / "phase16_fastflow_fraction.csv", frac_rows)

    def vals(df, sigma, key):
        return next(r for r in best_rows if abs(r["Df"] - df) < 1e-9 and r["sigma_ln"] == sigma)

    summary = {
        "n_Df": len(dfs),
        "Df_values": dfs,
        "sigma_ln_values": sigmas,
        "ensemble_optima_ranges": {
            "max_yield_min": min(r["expected_downstream_yield"] for r in best_rows),
            "max_yield_max": max(r["expected_downstream_yield"] for r in best_rows),
            "median_T_eff_min_s": min(r["median_T_eff_s"] for r in best_rows),
            "median_T_eff_max_s": max(r["median_T_eff_s"] for r in best_rows),
            "acceleration_min_low": min(r["acceleration_min"] for r in best_rows),
            "acceleration_max_high": max(r["acceleration_max"] for r in best_rows),
        },
        "examples": {
            "Df2_sigma0": vals(2.0, 0.0, None),
            "Df2_sigma1": vals(2.0, 1.0, None),
            "Df2_sigma2": vals(2.0, 2.0, None),
            "Df3_sigma0": vals(3.0, 0.0, None),
            "Df3_sigma1": vals(3.0, 1.0, None),
            "Df3_sigma2": vals(3.0, 2.0, None),
        },
        "fastflow_fraction": {
            "target_0.01_min_fraction": min(r["min_fast_flow_fraction"] for r in frac_rows if r["target_downstream_yield"] == 0.01),
            "target_0.05_min_fraction": min(r["min_fast_flow_fraction"] for r in frac_rows if r["target_downstream_yield"] == 0.05),
            "target_0.10_min_fraction": min(r["min_fast_flow_fraction"] for r in frac_rows if r["target_downstream_yield"] == 0.10),
            "target_0.10_max_fraction": max(r["min_fast_flow_fraction"] for r in frac_rows if r["target_downstream_yield"] == 0.10),
        },
        "note": ("Lognormal ensemble of Phase 15 open-pass curves and two-population fast-flow "
                 "fraction bound; screening only, no natural path-length distribution calibrated."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase16_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2)[:5000])


if __name__ == "__main__":
    main()
