"""Phase 7: bridge mechanisms for the Phase 6 absolute time-scale gap.

Three candidate bridge mechanisms are tested quantitatively:
A. Channelized fast path inside the long (1168 yr) regional valve cycle:
   since open episodes (93 yr) are much longer than the candidate fast-path
   transit time, most parcels exit in the same open episode; the limit is an
   open-pass plug-flow transport with G_open = G_mean / f_2d and duration
   t_open = f_2d * T_eff.
B. Local short-period valve: the Phase 5 pulsed model with period P_local = T_eff
   and duty f_2d, to find what local period would be required.
C. Settling suppression / large effective capture height H: steady transport at
   the 2-D Darcy transit times with H scaled up to 1 m (1000x baseline).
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
import aggregation
import transport as tr
import valve

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_MICRO = 561.7740362082047
C0 = 1e-2
G_MEAN = 100.0
H = 1e-3
N_BINS = 48
N_QUAD = 8


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time()
    # Read Phase 6 outputs (must exist; run_phase6.py generates them).
    darc = json.loads((RES / "phase6_darcy_summary.json").read_text(encoding="utf-8"))
    f2d = float(darc["duty_mean"])
    P2D_s = float(darc["period_mean_yr"]) * 365.25 * 86400.0
    G_open = G_MEAN / f2d
    with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
        transit = list(csv.DictReader(f))
    T2D_values = [float(r["T_s_meanflux"]) for r in transit]

    # ------------------------------------------------------------------ A open-pass
    open_rows = []
    for alpha, n_grid in [(1.0, 41), (0.3, 21), (0.1, 21)]:
        for t_open in np.logspace(0.0, 6.0, n_grid):
            out, _, _, _ = tr.run_transport(
                alpha=alpha, G=G_open, C0=C0, transit_s=float(t_open),
                capture_H_m=H, n_bins=N_BINS, method="LSODA")
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            open_rows.append({
                "alpha": alpha,
                "t_open_s": float(t_open),
                "T_eff_s": float(t_open) / f2d,
                "G_open_per_s": G_open,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": ret * share,
                "outlet_median_radius_um": out["outlet_median_radius_um"],
                "mass_relative_error": out["mass_relative_error"],
            })
        print(f"open-pass alpha={alpha} done", flush=True)
    write_csv(RES / "phase7_channelized_pass.csv", open_rows)
    a1 = [r for r in open_rows if r["alpha"] == 1.0]
    best_open = max(a1, key=lambda r: r["downstream_half_yield"])
    win_open = [r for r in a1 if r["downstream_half_yield"] > 0.1]
    open_win_lo = min(r["T_eff_s"] for r in win_open)
    open_win_hi = max(r["T_eff_s"] for r in win_open)
    A_at_best = [t / best_open["T_eff_s"] for t in T2D_values]

    # Solver verification: LSODA vs Radau (tight tolerance/max_step) at representative points.
    solver_rows = []
    for t_chk in [177.82794100389228, 354.8133892335753, 1000.0, 3000.0]:
        for method, rtol, atol, max_step in [
            ("LSODA", 1e-7, 1e-11, float("inf")),
            ("Radau", 1e-8, 1e-12, 0.02),
        ]:
            out, _, _, _ = tr.run_transport(
                alpha=1.0, G=G_open, C0=C0, transit_s=t_chk, capture_H_m=H,
                n_bins=N_BINS, method=method, rtol=rtol, atol=atol, max_step=max_step)
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            solver_rows.append({
                "method": method, "t_open_s": t_chk, "T_eff_s": t_chk / f2d,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": ret * share,
                "mass_relative_error": out["mass_relative_error"],
            })
    # Diagnostic only: default BDF at the sensitive transition point (rejected for production).
    t_sens = 177.82794100389228
    out_bdf, _, _, _ = tr.run_transport(
        alpha=1.0, G=G_open, C0=C0, transit_s=t_sens, capture_H_m=H,
        n_bins=N_BINS, method="BDF")
    bdf_diag = {
        "method": "BDF_diagnostic", "t_open_s": t_sens, "T_eff_s": t_sens / f2d,
        "retained_fraction": out_bdf["retained_fraction"],
        "downstream_half_fraction_of_deposit": out_bdf["downstream_half_fraction_of_deposit"],
        "downstream_half_yield": (out_bdf["retained_fraction"]
                                  * out_bdf["downstream_half_fraction_of_deposit"]),
        "mass_relative_error": out_bdf["mass_relative_error"],
    }
    solver_rows.append(bdf_diag)
    write_csv(RES / "phase7_solver_check.csv", solver_rows)
    solver_diffs = []
    for t_chk in [177.82794100389228, 354.8133892335753, 1000.0, 3000.0]:
        pair = {r["method"]: r for r in solver_rows if r["t_open_s"] == t_chk}
        solver_diffs.append(abs(pair["LSODA"]["downstream_half_yield"]
                                - pair["Radau"]["downstream_half_yield"]))
        solver_diffs.append(abs(pair["LSODA"]["downstream_half_fraction_of_deposit"]
                                - pair["Radau"]["downstream_half_fraction_of_deposit"]))

    # ------------------------------------------------------------------ B local valve
    local_rows = []
    for T in np.logspace(2.0, math.log10(2.0e4), 13):
        out, _, _ = valve.run_pulsed(
            alpha=1.0, G_mean=G_MEAN, C0=C0, T_mean=float(T),
            period=float(T), duty=f2d, n_quad=N_QUAD, capture_H_m=H,
            n_bins=N_BINS, n_x=50)
        local_rows.append({
            "alpha": 1.0, "T_eff_s": float(T), "period_s": float(T),
            "P_over_T": 1.0, "duty": f2d,
            "retained_fraction": out["retained_fraction"],
            "downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
            "downstream_half_yield": out["downstream_half_yield"],
            "downstream_localization_advantage": out["downstream_localization_advantage"],
            "mean_transit_s": out["mean_transit_s"],
            "max_mass_error": out["max_mass_error"],
        })
    for alpha in [0.1, 0.3]:
        for T in [1000.0, 2000.0]:
            out, _, _ = valve.run_pulsed(
                alpha=alpha, G_mean=G_MEAN, C0=C0, T_mean=T,
                period=T, duty=f2d, n_quad=N_QUAD, capture_H_m=H,
                n_bins=N_BINS, n_x=50)
            local_rows.append({
                "alpha": alpha, "T_eff_s": T, "period_s": T,
                "P_over_T": 1.0, "duty": f2d,
                "retained_fraction": out["retained_fraction"],
                "downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
                "downstream_half_yield": out["downstream_half_yield"],
                "downstream_localization_advantage": out["downstream_localization_advantage"],
                "mean_transit_s": out["mean_transit_s"],
                "max_mass_error": out["max_mass_error"],
            })
    local_rows.sort(key=lambda r: (r["alpha"], r["T_eff_s"]))
    write_csv(RES / "phase7_local_valve.csv", local_rows)
    l1 = [r for r in local_rows if r["alpha"] == 1.0]
    best_local = max(l1, key=lambda r: r["downstream_half_yield"])
    local_win = [r for r in l1 if r["downstream_half_yield"] > 0.1]
    print("local valve best", best_local, flush=True)

    # ------------------------------------------------------------------ C capture height
    pmodel = aggregation.ModelParams(alpha=1.0, G=G_MEAN, C0=C0, n_bins=N_BINS)
    cap_rows = []
    # Use two representative 2-D-derived physical transit times (phi=0.01 and 0.1, mean flux).
    phi_rows = {round(float(r["porosity"]), 4): r for r in transit}
    for phi in [0.01, 0.1]:
        T_s = float(phi_rows[phi]["T_s_meanflux"])
        for H_eff in [1e-3, 1e-2, 0.1, 1.0]:
            out, _, _, _ = tr.run_transport(
                alpha=1.0, G=G_MEAN, C0=C0, transit_s=T_s,
                capture_H_m=H_eff, n_bins=N_BINS, method="LSODA")
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            r_med = out["outlet_median_radius_um"] * 1e-6
            vs = float(aggregation.settling_velocity(np.array([r_med]), pmodel)[0])
            cap_rows.append({
                "porosity": phi, "T_2d_s": T_s, "T_2d_yr": T_s / (365.25 * 86400.0),
                "H_eff_m": H_eff, "H_over_baseline": H_eff / H,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": ret * share,
                "outlet_median_radius_um": out["outlet_median_radius_um"],
                "v_s_at_outlet_median_m_per_s": vs,
                "settling_displacement_m": vs * T_s,
                "mass_relative_error": out["mass_relative_error"],
            })
            print(f"H sweep phi={phi} H={H_eff} share={share:.3g} "
                  f"rmed={out['outlet_median_radius_um']:.3g}", flush=True)
    write_csv(RES / "phase7_capture_height.csv", cap_rows)

    max_mass_error = float(max(
        [r["mass_relative_error"] for r in open_rows]
        + [r["mass_relative_error"] for r in solver_rows if r["method"] != "BDF_diagnostic"]
        + [r["max_mass_error"] for r in local_rows]
        + [r["mass_relative_error"] for r in cap_rows]))
    summary = {
        "duty_2d": f2d,
        "period_2d_s": P2D_s,
        "G_open_per_s": G_open,
        "open_pass_best": {
            "value": best_open["downstream_half_yield"],
            "t_open_s": best_open["t_open_s"],
            "T_eff_s": best_open["T_eff_s"],
            "retained_fraction": best_open["retained_fraction"],
            "downstream_half_fraction_of_deposit":
                best_open["downstream_half_fraction_of_deposit"],
        },
        "open_pass_yield_gt_0.1_T_eff_range_s": [open_win_lo, open_win_hi],
        "acceleration_factor_at_open_best_min": float(min(A_at_best)),
        "acceleration_factor_at_open_best_max": float(max(A_at_best)),
        "local_valve_best": {
            "value": best_local["downstream_half_yield"],
            "T_eff_s": best_local["T_eff_s"],
            "period_s": best_local["period_s"],
            "retained_fraction": best_local["retained_fraction"],
            "downstream_half_fraction_of_deposit":
                best_local["downstream_half_fraction_of_deposit"],
        },
        "local_valve_period_reduction_vs_2d": P2D_s / best_local["period_s"],
        "local_valve_yield_gt_0.1_T_eff_range_s": [
            min(r["T_eff_s"] for r in local_win), max(r["T_eff_s"] for r in local_win)],
        "local_alpha_0.1_at_T1000": next(
            r["downstream_half_yield"] for r in local_rows
            if r["alpha"] == 0.1 and r["T_eff_s"] == 1000.0),
        "local_alpha_0.3_at_T1000": next(
            r["downstream_half_yield"] for r in local_rows
            if r["alpha"] == 0.3 and r["T_eff_s"] == 1000.0),
        "capture_height": {
            "max_H_tested_m": 1.0,
            "max_share_across_rows": float(max(r["downstream_half_fraction_of_deposit"] for r in cap_rows)),
            "min_retained_fraction": float(min(r["retained_fraction"] for r in cap_rows)),
            "max_outlet_median_radius_um": float(max(r["outlet_median_radius_um"] for r in cap_rows)),
            "max_settling_displacement_m": float(max(r["settling_displacement_m"] for r in cap_rows)),
        },
        "solver_check_max_yield_or_share_diff": float(max(solver_diffs)),
        "bdf_diagnostic_at_sensitive_point": {
            "t_open_s": bdf_diag["t_open_s"],
            "retained_fraction": bdf_diag["retained_fraction"],
            "downstream_half_yield": bdf_diag["downstream_half_yield"],
            "mass_relative_error": bdf_diag["mass_relative_error"],
        },
        "max_mass_error": max_mass_error,
        "note": ("Bridge-mechanism screening from Phase 6 scale gap. Channelized "
                 "open-pass and local-valve runs are reduced 1-D models; capture-height "
                 "test uses the steady 1-D transport at 2-D-derived T. All illustrative, "
                 "uncalibrated."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase7_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
