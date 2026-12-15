"""Phase 17: joint alpha (CCC-proxy scenarios) x heterogeneous travel-time ensemble.

Runs Ag 130 C channelized open-pass transport for selected alpha values spanning
the Phase 14 natural-salinity silica-protection scenarios (2.26e-4, 0.0181,
0.0705, 0.3, 1) and two end-member fractal dimensions (Df=2, 3), then applies
the Phase 16 lognormal travel-time ensemble and two-population fast-flow
fraction bounds.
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
sys.path.insert(0, str(ROOT / "src"))
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_C = 130.0
T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_F = 934.0
RHO_P = 7200.0
F2D = 0.07968392076727052
ALPHAS = [2.26e-4, 0.0181, 0.0705, 0.3, 1.0]
DFS = [2.0, 3.0]
SIGMAS = [0.0, 0.5, 1.0, 1.5, 2.0]


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def transport_robust(**kwargs):
    try:
        out, _, _, _ = tr.run_transport(method="LSODA", **kwargs)
        if out["mass_relative_error"] < 1e-6:
            return out, "LSODA"
    except Exception:
        pass
    out, _, _, _ = tr.run_transport(
        method="Radau", rtol=1e-8, atol=1e-12, max_step=0.02, **kwargs)
    return out, "Radau"


def main():
    t0 = time.time()
    t_grid = np.logspace(1.0, 5.0, 31)
    rows = []
    max_err = 0.0
    for df in DFS:
        for alpha in ALPHAS:
            for t_open in t_grid:
                out, solver = transport_robust(
                    alpha=alpha, G=100.0 / F2D, C0=0.01, transit_s=float(t_open),
                    capture_H_m=1e-3, n_bins=64, T=T_K, mu=MU,
                    rho_p=RHO_P, rho_f=RHO_F, r0=5e-9, fractal_dimension=df)
                ret = out["retained_fraction"]
                share = out["downstream_half_fraction_of_deposit"]
                max_err = max(max_err, out["mass_relative_error"])
                rows.append({
                    "Df": df, "alpha": alpha, "t_open_s": float(t_open),
                    "T_eff_s": float(t_open) / F2D,
                    "retained_fraction": ret,
                    "downstream_half_fraction_of_deposit": share,
                    "downstream_half_yield": ret * share,
                    "mass_relative_error": out["mass_relative_error"],
                    "solver": solver,
                })
            print(f"open-pass Df={df} alpha={alpha:g} done", flush=True)
    write_csv(RES / "phase17_joint_open_pass.csv", rows)

    curves = {}
    for df in DFS:
        for alpha in ALPHAS:
            sub = sorted([r for r in rows if r["Df"] == df and abs(r["alpha"] - alpha) < 1e-12],
                         key=lambda r: r["T_eff_s"])
            x = np.log(np.array([r["T_eff_s"] for r in sub]))
            y = np.array([r["downstream_half_yield"] for r in sub])
            ret = np.array([r["retained_fraction"] for r in sub])
            curves[(df, alpha)] = (x, y, ret)

    z, w = np.polynomial.hermite.hermgauss(41)
    w = w / math.sqrt(math.pi)
    med_grid = np.logspace(2.0, 9.0, 201)

    def expect(df, alpha, med, sigma):
        x, y, ret = curves[(df, alpha)]
        logt = math.log(med) + math.sqrt(2.0) * sigma * z
        return (float(np.sum(w * np.interp(logt, x, y, left=0.0, right=0.0))),
                float(np.sum(w * np.interp(logt, x, ret, left=0.0, right=0.0))))

    best_rows = []
    for df in DFS:
        for alpha in ALPHAS:
            # include uniform peak medians in grid
            x, y, _ = curves[(df, alpha)]
            peak_t = float(np.exp(x[int(np.argmax(y))]))
            mg = np.unique(np.r_[med_grid, peak_t])
            for sigma in SIGMAS:
                best = None
                for med in mg:
                    ey, er = expect(df, alpha, float(med), sigma)
                    row = {
                        "Df": df, "alpha": alpha, "sigma_ln": sigma,
                        "median_T_eff_s": float(med),
                        "expected_downstream_yield": ey,
                        "expected_retained_fraction": er,
                        "expected_downstream_share": ey / er if er > 1e-15 else 0.0,
                    }
                    if best is None or ey > best["expected_downstream_yield"]:
                        best = row
                best_rows.append(best)
    write_csv(RES / "phase17_joint_ensemble_optima.csv", best_rows)

    frac_rows = []
    for df in DFS:
        for alpha in ALPHAS:
            x, y, _ = curves[(df, alpha)]
            ymax = float(np.max(y))
            for thresh in [0.01, 0.05, 0.10]:
                frac_rows.append({
                    "Df": df, "alpha": alpha, "uniform_open_pass_max_yield": ymax,
                    "target_downstream_yield": thresh,
                    "min_fast_flow_fraction": (thresh / ymax if ymax >= thresh else float("nan")),
                    "possible": int(ymax >= thresh),
                })
    write_csv(RES / "phase17_joint_fastflow_fraction.csv", frac_rows)

    def best_for(df, alpha, sigma):
        return next(r for r in best_rows if r["Df"] == df and abs(r["alpha"] - alpha) < 1e-12
                    and r["sigma_ln"] == sigma)

    examples = {}
    for df in DFS:
        for alpha in [ALPHAS[0], 0.0705, 1.0]:
            for sigma in [0.0, 1.0, 2.0]:
                r = best_for(df, alpha, sigma)
                key = f"Df{df:g}_alpha{alpha:g}_sigma{sigma:g}"
                examples[key] = {
                    "median_T_eff_s": r["median_T_eff_s"],
                    "expected_downstream_yield": r["expected_downstream_yield"],
                    "expected_retained_fraction": r["expected_retained_fraction"],
                }
    # Threshold feasibility summary
    t01 = [r for r in frac_rows if r["target_downstream_yield"] == 0.01]
    t05 = [r for r in frac_rows if r["target_downstream_yield"] == 0.05]
    t10 = [r for r in frac_rows if r["target_downstream_yield"] == 0.10]
    summary = {
        "n_open_pass_rows": len(rows),
        "alphas": ALPHAS, "Df_values": DFS, "sigma_values": SIGMAS,
        "union_max_yield_range": [
            min(r["expected_downstream_yield"] for r in best_rows),
            max(r["expected_downstream_yield"] for r in best_rows),
        ],
        "union_median_T_eff_range_s": [
            min(r["median_T_eff_s"] for r in best_rows),
            max(r["median_T_eff_s"] for r in best_rows),
        ],
        "examples": examples,
        "fastflow_targets_possible_fraction": {
            "target_0.01_possible_combos": f"{sum(r['possible'] for r in t01)}/{len(t01)}",
            "target_0.05_possible_combos": f"{sum(r['possible'] for r in t05)}/{len(t05)}",
            "target_0.10_possible_combos": f"{sum(r['possible'] for r in t10)}/{len(t10)}",
        },
        "min_fastflow_fraction_target_0.1_range_possible": [
            min(r["min_fast_flow_fraction"] for r in t10 if r["possible"]),
            max(r["min_fast_flow_fraction"] for r in t10 if r["possible"]),
        ],
        "max_mass_relative_error": max_err,
        "note": ("Joint alpha x fractal-Df x lognormal travel-time screening at Ag 130 C; "
                 "transport scans at n_bins=64; exploratory and uncalibrated."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase17_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2)[:7000])
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
