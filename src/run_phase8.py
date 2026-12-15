"""Phase 8: one-at-a-time sensitivity and resolution audit of the Phase 7 bounds.

Scans the channelized open-pass optimum over uncertain parameters (alpha, C0,
capture height H, mean shear G) and sectional bin resolution n_bins, holding
the other parameters at the Phase 7 baseline. Records optimal T_eff, maximum
downstream yield and the implied acceleration factor range.
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_OPEN_GRID = np.logspace(1.5, 4.5, 25)  # 31.6 s to 31623 s
BASE = dict(alpha=1.0, C0=1e-2, G_mean=100.0, H=1e-3, n_bins=48)
F2D = 0.07968392076727052
G_OPEN_BASE = BASE["G_mean"] / F2D


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time()
    darc = json.loads((RES / "phase6_darcy_summary.json").read_text(encoding="utf-8"))
    with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
        transit = list(csv.DictReader(f))
    T2D = [float(r["T_s_meanflux"]) for r in transit]
    T2D_lo, T2D_hi = min(T2D), max(T2D)

    cases = [
        ("baseline", "baseline", 1.0, BASE),
        ("alpha_0.1", "alpha", 0.1, {**BASE, "alpha": 0.1}),
        ("alpha_0.3", "alpha", 0.3, {**BASE, "alpha": 0.3}),
        ("C0_1mgL", "C0_mg_L", 1.0, {**BASE, "C0": 1e-3}),
        ("C0_3mgL", "C0_mg_L", 3.0, {**BASE, "C0": 3e-3}),
        ("C0_30mgL", "C0_mg_L", 30.0, {**BASE, "C0": 3e-2}),
        ("H_0.1mm", "H_m", 1e-4, {**BASE, "H": 1e-4}),
        ("H_10mm", "H_m", 1e-2, {**BASE, "H": 1e-2}),
        ("G_10", "G_mean_s-1", 10.0, {**BASE, "G_mean": 10.0}),
        ("G_1000", "G_mean_s-1", 1000.0, {**BASE, "G_mean": 1000.0}),
        ("n_bins_24", "n_bins", 24, {**BASE, "n_bins": 24}),
        ("n_bins_32", "n_bins", 32, {**BASE, "n_bins": 32}),
        ("n_bins_64", "n_bins", 64, {**BASE, "n_bins": 64}),
    ]

    all_rows = []
    best_rows = []
    for name, pname, pval, cfg in cases:
        best = None
        for t_open in T_OPEN_GRID:
            G_open = cfg["G_mean"] / F2D
            out, _, _, _ = tr.run_transport(
                alpha=cfg["alpha"], G=G_open, C0=cfg["C0"],
                transit_s=float(t_open), capture_H_m=cfg["H"],
                n_bins=cfg["n_bins"], method="LSODA")
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            row = {
                "case": name, "parameter": pname, "parameter_value": pval,
                "alpha": cfg["alpha"], "C0_mg_L": cfg["C0"] * 1000.0,
                "G_mean_per_s": cfg["G_mean"], "H_m": cfg["H"],
                "n_bins": cfg["n_bins"],
                "t_open_s": float(t_open), "T_eff_s": float(t_open) / F2D,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": y,
                "mass_relative_error": out["mass_relative_error"],
            }
            all_rows.append(row)
            if best is None or y > best["downstream_half_yield"]:
                best = row
        T_eff_best = best["T_eff_s"]
        best_rows.append({
            "case": name, "parameter": pname, "parameter_value": pval,
            "alpha": cfg["alpha"], "C0_mg_L": cfg["C0"] * 1000.0,
            "G_mean_per_s": cfg["G_mean"], "H_m": cfg["H"],
            "n_bins": cfg["n_bins"],
            "best_t_open_s": best["t_open_s"],
            "best_T_eff_s": T_eff_best,
            "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "acceleration_min": T2D_lo / T_eff_best,
            "acceleration_max": T2D_hi / T_eff_best,
            "max_mass_relative_error": max(
                r["mass_relative_error"] for r in all_rows if r["case"] == name),
        })
        print(f"{name}: best t_open={best['t_open_s']:.1f}s T_eff={T_eff_best:.0f}s "
              f"yield={best['downstream_half_yield']:.4f}", flush=True)
    write_csv(RES / "phase8_open_pass_sensitivity.csv", all_rows)
    write_csv(RES / "phase8_optima.csv", best_rows)

    # Resolution convergence at the baseline optimum point (fixed t_open).
    t_fixed = 354.8133892335753
    conv_rows = []
    for nb in [16, 24, 32, 48, 64]:
        out, _, _, _ = tr.run_transport(
            alpha=1.0, G=G_OPEN_BASE, C0=1e-2, transit_s=t_fixed,
            capture_H_m=1e-3, n_bins=nb, method="LSODA")
        conv_rows.append({
            "n_bins": nb, "t_open_s": t_fixed, "T_eff_s": t_fixed / F2D,
            "retained_fraction": out["retained_fraction"],
            "downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
            "downstream_half_yield": (out["retained_fraction"]
                                      * out["downstream_half_fraction_of_deposit"]),
            "mass_relative_error": out["mass_relative_error"],
        })
        print("resolution", nb, round(conv_rows[-1]["downstream_half_yield"], 4), flush=True)
    write_csv(RES / "phase8_resolution_convergence.csv", conv_rows)

    base = next(r for r in best_rows if r["case"] == "baseline")
    non_res = [r for r in best_rows if not r["case"].startswith("n_bins_")
               and r["case"] != "baseline"]
    c48 = next(r for r in conv_rows if r["n_bins"] == 48)
    c64 = next(r for r in conv_rows if r["n_bins"] == 64)
    summary = {
        "n_cases": len(cases),
        "n_rows": len(all_rows),
        "T_open_grid_s": [float(T_OPEN_GRID[0]), float(T_OPEN_GRID[-1])],
        "baseline": {
            "best_t_open_s": base["best_t_open_s"],
            "best_T_eff_s": base["best_T_eff_s"],
            "max_yield": base["max_yield"],
            "acceleration_min": base["acceleration_min"],
            "acceleration_max": base["acceleration_max"],
        },
        "oat_parameter_ranges": {
            "T_eff_min_s": float(min(r["best_T_eff_s"] for r in non_res)),
            "T_eff_max_s": float(max(r["best_T_eff_s"] for r in non_res)),
            "max_yield_min": float(min(r["max_yield"] for r in non_res)),
            "max_yield_max": float(max(r["max_yield"] for r in non_res)),
            "acceleration_min": float(min(r["acceleration_min"] for r in non_res)),
            "acceleration_max": float(max(r["acceleration_max"] for r in non_res)),
        },
        "resolution_48_vs_64": {
            "yield_48": c48["downstream_half_yield"],
            "yield_64": c64["downstream_half_yield"],
            "relative_yield_change": (c64["downstream_half_yield"]
                                      - c48["downstream_half_yield"])
            / c48["downstream_half_yield"],
            "share_48": c48["downstream_half_fraction_of_deposit"],
            "share_64": c64["downstream_half_fraction_of_deposit"],
            "relative_share_change": (c64["downstream_half_fraction_of_deposit"]
                                      - c48["downstream_half_fraction_of_deposit"])
            / c48["downstream_half_fraction_of_deposit"],
        },
        "max_mass_relative_error": float(max(
            [r["mass_relative_error"] for r in all_rows]
            + [r["mass_relative_error"] for r in conv_rows])),
        "note": ("One-at-a-time sensitivity of the 1-D channelized open-pass optimum; "
                 "not a probabilistic uncertainty analysis. All parameters illustrative."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase8_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
