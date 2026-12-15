"""Phase 9: high-resolution convergence and joint Latin-hypercube uncertainty audit.

1. Transport and local-valve resolution convergence up to n_bins=320 / 128.
2. Re-run the Phase 8 one-at-a-time cases at n_bins=192 to check whether the
   Phase 7/8 bridge bounds survive resolution convergence.
3. Joint Latin-hypercube sweep (n=64) over alpha, C0, H, G_mean, duty f with
   n_bins=128, optimizing the open-pass t_open grid for each sample and
   summarizing the distribution of optimal T_eff, maximum yield and required
   acceleration factor.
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
import valve

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

F2D = 0.07968392076727052
T_MICRO = 561.7740362082047
BASE = dict(alpha=1.0, C0=1e-2, G_mean=100.0, H=1e-3)
T_OPEN_FIXED = 354.8133892335753
T_OPEN_GRID = np.logspace(1.5, 4.5, 25)
UQ_T_GRID = np.logspace(1.0, 5.0, 17)
SEED = 20261215


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def transport_robust(**kwargs):
    """Run 1-D transport with LSODA, falling back to tight Radau on failure."""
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
    with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
        transit = list(csv.DictReader(f))
    T2D = [float(r["T_s_meanflux"]) for r in transit]
    T2D_lo, T2D_hi = min(T2D), max(T2D)

    # ------------------------------------------------ 1a. transport resolution
    res_tr = []
    G_open_base = BASE["G_mean"] / F2D
    for nb in [16, 24, 32, 48, 64, 80, 96, 128, 160, 192, 256, 320]:
        out, solver = transport_robust(
            alpha=1.0, G=G_open_base, C0=1e-2, transit_s=T_OPEN_FIXED,
            capture_H_m=1e-3, n_bins=nb)
        ret = out["retained_fraction"]
        share = out["downstream_half_fraction_of_deposit"]
        res_tr.append({
            "n_bins": nb, "solver": solver,
            "t_open_s": T_OPEN_FIXED, "T_eff_s": T_OPEN_FIXED / F2D,
            "retained_fraction": ret,
            "downstream_half_fraction_of_deposit": share,
            "downstream_half_yield": ret * share,
            "mass_relative_error": out["mass_relative_error"],
        })
    write_csv(RES / "phase9_resolution_transport.csv", res_tr)
    print("transport resolution done", flush=True)

    # ------------------------------------------------ 1b. local-valve resolution
    res_valve = []
    for nb in [48, 64, 96, 128]:
        out, _, _ = valve.run_pulsed(
            alpha=1.0, G_mean=100.0, C0=1e-2, T_mean=1414.213562373095,
            period=1414.213562373095, duty=F2D, n_quad=8,
            capture_H_m=1e-3, n_bins=nb, n_x=50)
        res_valve.append({
            "n_bins": nb, "T_eff_s": 1414.213562373095, "duty": F2D,
            "retained_fraction": out["retained_fraction"],
            "downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
            "downstream_half_yield": out["downstream_half_yield"],
            "max_mass_error": out["max_mass_error"],
        })
    write_csv(RES / "phase9_resolution_valve.csv", res_valve)
    print("valve resolution done", flush=True)

    # ------------------------------------------------ 2. high-res OAT (n_bins=192)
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
    ]
    oat_rows = []
    for name, pname, pval, cfg in cases:
        best = None
        for t_open in T_OPEN_GRID:
            out, solver = transport_robust(
                alpha=cfg["alpha"], G=cfg["G_mean"] / F2D, C0=cfg["C0"],
                transit_s=float(t_open), capture_H_m=cfg["H"],
                n_bins=192)
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            row = {
                "case": name, "parameter": pname, "parameter_value": pval,
                "alpha": cfg["alpha"], "C0_mg_L": cfg["C0"] * 1000.0,
                "G_mean_per_s": cfg["G_mean"], "H_m": cfg["H"],
                "n_bins": 192, "solver": solver, "t_open_s": float(t_open),
                "T_eff_s": float(t_open) / F2D,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": y,
                "mass_relative_error": out["mass_relative_error"],
            }
            oat_rows.append(row)
            if best is None or y > best["downstream_half_yield"]:
                best = row
        T_eff_best = best["T_eff_s"]
        print(f"OAT192 {name}: best t_open={best['t_open_s']:.1f}s "
              f"T_eff={T_eff_best:.0f}s yield={best['downstream_half_yield']:.4f}", flush=True)
    write_csv(RES / "phase9_open_pass_sensitivity_192.csv", oat_rows)
    oat_best = []
    for name, pname, pval, cfg in cases:
        rows = [r for r in oat_rows if r["case"] == name]
        best = max(rows, key=lambda r: r["downstream_half_yield"])
        T_eff_best = best["T_eff_s"]
        oat_best.append({
            "case": name, "parameter": pname, "parameter_value": pval,
            "alpha": cfg["alpha"], "C0_mg_L": cfg["C0"] * 1000.0,
            "G_mean_per_s": cfg["G_mean"], "H_m": cfg["H"],
            "best_t_open_s": best["t_open_s"], "best_T_eff_s": T_eff_best,
            "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "acceleration_min": T2D_lo / T_eff_best,
            "acceleration_max": T2D_hi / T_eff_best,
            "max_mass_relative_error": max(r["mass_relative_error"] for r in rows),
        })
    write_csv(RES / "phase9_optima_192.csv", oat_best)

    # ------------------------------------------------ 3. joint LHS uncertainty
    rng = np.random.default_rng(SEED)
    n_samples = 64
    dims = 5
    U = np.zeros((n_samples, dims))
    for j in range(dims):
        perm = rng.permutation(n_samples)
        U[:, j] = (perm + rng.random(n_samples)) / n_samples
    # log-uniform ranges
    lo = np.array([0.01, 1.0, 1e-4, 10.0, 0.04])
    hi = np.array([1.0, 100.0, 1e-2, 1000.0, 0.16])
    P = np.exp(np.log(lo) + U * (np.log(hi) - np.log(lo)))  # alpha,C0,H,G_mean,f
    uq_rows = []
    n_fallback = 0
    for i in range(n_samples):
        alpha, C0_mg_L, H, G_mean, duty = [float(x) for x in P[i]]
        C0 = C0_mg_L / 1000.0  # mg/L -> kg/m3
        G_open = G_mean / duty
        best = None
        max_err = 0.0
        for t_open in UQ_T_GRID:
            out, solver = transport_robust(
                alpha=alpha, G=G_open, C0=C0, transit_s=float(t_open),
                capture_H_m=H, n_bins=128)
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            max_err = max(max_err, out["mass_relative_error"])
            if solver != "LSODA":
                n_fallback += 1
            if best is None or y > best[0]:
                best = (y, float(t_open), ret, share)
        st, solver = transport_robust(
            alpha=alpha, G=G_mean, C0=C0, transit_s=T_MICRO,
            capture_H_m=H, n_bins=128)
        if solver != "LSODA":
            n_fallback += 1
        st_y = st["retained_fraction"] * st["downstream_half_fraction_of_deposit"]
        max_err = max(max_err, st["mass_relative_error"])
        y, t_open, ret, share = best
        T_eff = t_open / duty
        uq_rows.append({
            "sample": i, "alpha": alpha, "C0_mg_L": C0_mg_L,
            "H_m": H, "G_mean_per_s": G_mean, "duty": duty,
            "G_open_per_s": G_open, "n_bins": 128,
            "best_t_open_s": t_open, "best_T_eff_s": T_eff,
            "max_yield": y, "retained_fraction": ret,
            "downstream_half_fraction_of_deposit": share,
            "steady_yield_at_T_micro": st_y,
            "delta_vs_steady": y - st_y,
            "acceleration_min": T2D_lo / T_eff,
            "acceleration_max": T2D_hi / T_eff,
            "max_mass_relative_error": max_err,
            "at_t_grid_boundary": int(t_open <= UQ_T_GRID[0] * 1.0001
                                      or t_open >= UQ_T_GRID[-1] * 0.9999),
        })
        if (i + 1) % 8 == 0:
            print(f"LHS {i+1}/{n_samples} done", flush=True)
    write_csv(RES / "phase9_lhs_samples.csv", uq_rows)

    def q(vals, p):
        return float(np.quantile(np.array(vals, float), p))

    max_y = [r["max_yield"] for r in uq_rows]
    T_effs = [r["best_T_eff_s"] for r in uq_rows]
    amin = [r["acceleration_min"] for r in uq_rows]
    amax = [r["acceleration_max"] for r in uq_rows]
    deltas = [r["delta_vs_steady"] for r in uq_rows]
    non_base_oat = [r for r in oat_best if r["case"] != "baseline"]
    r48 = next(r for r in res_tr if r["n_bins"] == 48)
    r320 = next(r for r in res_tr if r["n_bins"] == 320)
    r48v = next(r for r in res_valve if r["n_bins"] == 48)
    r128v = next(r for r in res_valve if r["n_bins"] == 128)
    summary = {
        "seed": SEED,
        "n_samples": n_samples,
        "ranges": {
            "alpha": [float(lo[0]), float(hi[0])],
            "C0_mg_L": [float(lo[1]), float(hi[1])],
            "H_m": [float(lo[2]), float(hi[2])],
            "G_mean_per_s": [float(lo[3]), float(hi[3])],
            "duty": [float(lo[4]), float(hi[4])],
        },
        "uq": {
            "max_yield_q05": q(max_y, 0.05),
            "max_yield_q50": q(max_y, 0.50),
            "max_yield_q95": q(max_y, 0.95),
            "T_eff_s_q05": q(T_effs, 0.05),
            "T_eff_s_q50": q(T_effs, 0.50),
            "T_eff_s_q95": q(T_effs, 0.95),
            "acceleration_min_q05": q(amin, 0.05),
            "acceleration_min_q50": q(amin, 0.50),
            "acceleration_min_q95": q(amin, 0.95),
            "acceleration_max_q05": q(amax, 0.05),
            "acceleration_max_q50": q(amax, 0.50),
            "acceleration_max_q95": q(amax, 0.95),
            "delta_vs_steady_q05": q(deltas, 0.05),
            "delta_vs_steady_q50": q(deltas, 0.50),
            "delta_vs_steady_q95": q(deltas, 0.95),
            "fraction_max_yield_gt_0.1": float(np.mean(np.array(max_y) > 0.1)),
            "fraction_acceleration_min_gt_1e5": float(np.mean(np.array(amin) > 1e5)),
            "fraction_acceleration_min_gt_1e6": float(np.mean(np.array(amin) > 1e6)),
            "fraction_acceleration_min_gt_1e7": float(np.mean(np.array(amin) > 1e7)),
            "fraction_max_yield_above_steady": float(np.mean(np.array(deltas) > 0.0)),
            "n_boundary_optimum": int(sum(r["at_t_grid_boundary"] for r in uq_rows)),
            "n_radau_fallbacks": int(n_fallback),
        },
        "oat_nbins192": {
            "T_eff_min_s": float(min(r["best_T_eff_s"] for r in non_base_oat)),
            "T_eff_max_s": float(max(r["best_T_eff_s"] for r in non_base_oat)),
            "max_yield_min": float(min(r["max_yield"] for r in non_base_oat)),
            "max_yield_max": float(max(r["max_yield"] for r in non_base_oat)),
            "acceleration_min_abs": float(min(r["acceleration_min"] for r in non_base_oat)),
            "acceleration_max_abs": float(max(r["acceleration_max"] for r in non_base_oat)),
        },
        "resolution_transport": {
            "n_bins_48_yield": r48["downstream_half_yield"],
            "n_bins_320_yield": r320["downstream_half_yield"],
            "relative_yield_change_48_to_320": (
                (r320["downstream_half_yield"] - r48["downstream_half_yield"])
                / r48["downstream_half_yield"]),
            "n_bins_48_share": r48["downstream_half_fraction_of_deposit"],
            "n_bins_320_share": r320["downstream_half_fraction_of_deposit"],
            "relative_share_change_48_to_320": (
                (r320["downstream_half_fraction_of_deposit"]
                 - r48["downstream_half_fraction_of_deposit"])
                / r48["downstream_half_fraction_of_deposit"]),
        },
        "resolution_valve": {
            "n_bins_48_yield": r48v["downstream_half_yield"],
            "n_bins_128_yield": r128v["downstream_half_yield"],
            "relative_yield_change_48_to_128": (
                (r128v["downstream_half_yield"] - r48v["downstream_half_yield"])
                / r48v["downstream_half_yield"]),
            "n_bins_48_share": r48v["downstream_half_fraction_of_deposit"],
            "n_bins_128_share": r128v["downstream_half_fraction_of_deposit"],
            "relative_share_change_48_to_128": (
                (r128v["downstream_half_fraction_of_deposit"]
                 - r48v["downstream_half_fraction_of_deposit"])
                / r48v["downstream_half_fraction_of_deposit"]),
        },
        "max_mass_relative_error": float(max(
            [r["mass_relative_error"] for r in res_tr]
            + [r["max_mass_error"] for r in res_valve]
            + [r["mass_relative_error"] for r in oat_rows]
            + [r["max_mass_relative_error"] for r in uq_rows])),
        "note": ("High-resolution checks and 64-sample joint Latin-hypercube sweep "
                 "for the 1-D channelized open-pass approximation; deterministic "
                 "seed; parameter ranges illustrative, not calibrated to natural data."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase9_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
