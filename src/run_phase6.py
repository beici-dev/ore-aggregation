"""Phase 6: 2-D Darcy fault-valve forcing + low-duty particle-transport coupling.

Steps:
1. Reproduce the 2-D single-phase transient Darcy fault-valve base case and
   extract limit-cycle period, open duration, duty, surface flux and mid-fault
   Darcy flux.
2. Map the open-phase fault flux to an effective transit time T = L*phi/q for a
   range of effective porosities, giving a 2-D-derived P/T range.
3. Sweep the pulsed particle model over low duties (motivated by the 2-D valve
   duty ~0.08) at the illustrative micro-scale T = 562 s, plus alpha sensitivity
   and explicit coupled points at the 2-D-derived duty and P/T values.
4. Scan absolute transit time T from 10^2 to 10^10 s for steady and pulsed flow
   to quantify the gap between the particle-focusing window and the 2-D Darcy
   transit-time scale.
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
import darcy_valve as dv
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
DUTIES = [0.02, 0.05, 0.08, 0.15, 0.25]
PERIOD_RATIOS = [0.125, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0]
SCALE_TS = [1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10]
PHIS = [0.005, 0.01, 0.02, 0.05, 0.1]
PATH_LENGTH_M = 8000.0
ALPHAS = [0.1, 0.3, 1.0]


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time()

    # ------------------------------------------------------------------ 2-D valve
    g = dv.make_grid(h=100.0)  # h=100 m, 140 x 80
    darcy_rows, d_steps, d_tend = dv.run_valve(
        g, cycles=26, dt_seal=2.0, dt_open=0.05, p_init="linear")
    q0_mmyr = 0.5
    q0 = q0_mmyr / dv.MMYR
    for r in darcy_rows:
        per = r["period_yr"]
        r["pulse_share"] = (
            r["event_vol_m3_per_m"] / (q0 * g["W"] * per * dv.SEC_YR)
            if per == per and per > 0 else float("nan"))
    write_csv(RES / "phase6_darcy_cycles.csv", darcy_rows)
    late = [r for r in darcy_rows if r["cycle"] >= 19]
    per = np.array([r["period_yr"] for r in late], float)
    od = np.array([r["open_dur_yr"] for r in late], float)
    duty = np.array([r["duty"] for r in late], float)
    qmid = np.array([r["q_mid_mean_m_per_s"] for r in late], float)
    qmid_peak = np.array([r["q_mid_peak_m_per_s"] for r in late], float)
    peak_flux = np.array([r["peak_flux_mmyr"] for r in late], float)
    vol = np.array([r["event_vol_m3_per_m"] for r in late], float)
    share = np.array([r["pulse_share"] for r in late], float)
    darcy_summary = {
        "grid": {"W_m": g["W"], "D_m": g["D"], "h_m": g["h"],
                 "nx": g["nx"], "nz": g["nz"]},
        "cycles_total": len(darcy_rows),
        "summary_cycles": [19, len(darcy_rows)],
        "steps": d_steps,
        "t_end_yr": d_tend,
        "period_mean_yr": float(per.mean()),
        "period_sd_yr": float(per.std(ddof=1)),
        "open_dur_mean_yr": float(od.mean()),
        "open_dur_sd_yr": float(od.std(ddof=1)),
        "duty_mean": float(duty.mean()),
        "duty_sd": float(duty.std(ddof=1)),
        "peak_flux_mean_mmyr": float(peak_flux.mean()),
        "event_vol_mean_m3_per_m": float(vol.mean()),
        "pulse_share_mean": float(share.mean()),
        "q_mid_mean_m_per_s": float(qmid.mean()),
        "q_mid_mean_sd_m_per_s": float(qmid.std(ddof=1)),
        "q_mid_peak_mean_m_per_s": float(qmid_peak.mean()),
        "note": "2-D single-phase transient Darcy valve base case; illustrative parameters.",
    }
    (RES / "phase6_darcy_summary.json").write_text(
        json.dumps(darcy_summary, indent=2), encoding="utf-8")
    print("2-D valve done", json.dumps(darcy_summary, indent=2), flush=True)

    # ------------------------------------------------- transit-time mapping P/T
    P_mean_s = darcy_summary["period_mean_yr"] * dv.SEC_YR
    f2d = float(darcy_summary["duty_mean"])
    trans_rows = []
    for phi in PHIS:
        T_s_mean = PATH_LENGTH_M * phi / darcy_summary["q_mid_mean_m_per_s"]
        T_s_peak = PATH_LENGTH_M * phi / darcy_summary["q_mid_peak_mean_m_per_s"]
        trans_rows.append({
            "porosity": phi,
            "path_length_m": PATH_LENGTH_M,
            "q_mid_mean_m_per_s": darcy_summary["q_mid_mean_m_per_s"],
            "q_mid_peak_mean_m_per_s": darcy_summary["q_mid_peak_mean_m_per_s"],
            "T_s_meanflux": T_s_mean,
            "T_yr_meanflux": T_s_mean / dv.SEC_YR,
            "P_over_T_meanflux": P_mean_s / T_s_mean,
            "T_s_peakflux": T_s_peak,
            "T_yr_peakflux": T_s_peak / dv.SEC_YR,
            "P_over_T_peakflux": P_mean_s / T_s_peak,
        })
    write_csv(RES / "phase6_transit_mapping.csv", trans_rows)
    print("transit mapping", json.dumps(trans_rows, indent=2), flush=True)

    # ------------------------------------------------- low-duty particle sweep
    steady_out, _, _, _ = tr.run_transport(
        alpha=1.0, G=G_MEAN, C0=C0, transit_s=T_MICRO, capture_H_m=H, n_bins=N_BINS)
    steady = {
        "retained_fraction": steady_out["retained_fraction"],
        "downstream_half_fraction_of_deposit": steady_out["downstream_half_fraction_of_deposit"],
        "downstream_half_yield": (steady_out["retained_fraction"]
                                  * steady_out["downstream_half_fraction_of_deposit"]),
        "equivalent_first_order_downstream_fraction": steady_out["equivalent_first_order_downstream_fraction"],
    }
    steady["downstream_localization_advantage"] = (
        steady["downstream_half_fraction_of_deposit"]
        - steady["equivalent_first_order_downstream_fraction"])
    print("steady baseline", json.dumps(steady, indent=2), flush=True)

    grid = []
    for duty in DUTIES:
        for ratio in PERIOD_RATIOS:
            out, _, _ = valve.run_pulsed(
                alpha=1.0, G_mean=G_MEAN, C0=C0, T_mean=T_MICRO,
                period=ratio * T_MICRO, duty=duty, n_quad=N_QUAD,
                capture_H_m=H, n_bins=N_BINS, n_x=50)
            row = {
                "duty": duty, "period_ratio_P_over_T": ratio,
                "period_s": ratio * T_MICRO, "T_mean_s": T_MICRO,
                "alpha": 1.0, "G_mean": G_MEAN, "C0_mg_L": C0 * 1000.0,
                "n_quad_nodes": out["n_quad_nodes"],
            }
            row.update({k: out[k] for k in [
                "retained_fraction", "downstream_half_fraction_of_deposit",
                "downstream_half_yield", "equivalent_first_order_downstream_fraction",
                "downstream_localization_advantage", "mean_transit_s", "max_mass_error"]})
            row["delta_downstream_yield_vs_steady"] = (
                out["downstream_half_yield"] - steady["downstream_half_yield"])
            grid.append(row)
            print(f"lowduty f={duty:g} P/T={ratio:g} yield={out['downstream_half_yield']:.4f} "
                  f"ret={out['retained_fraction']:.4f} err={out['max_mass_error']:.1e}",
                  flush=True)
    write_csv(RES / "phase6_lowduty_grid.csv", grid)

    # Explicit coupled dimensionless points at the 2-D-derived duty/P/T mapping
    coupled_rows = []
    for tr_row in trans_rows:
        ratio = tr_row["P_over_T_meanflux"]
        out, _, _ = valve.run_pulsed(
            alpha=1.0, G_mean=G_MEAN, C0=C0, T_mean=T_MICRO,
            period=ratio * T_MICRO, duty=f2d, n_quad=N_QUAD,
            capture_H_m=H, n_bins=N_BINS, n_x=50)
        coupled_rows.append({
            "porosity": tr_row["porosity"],
            "duty_2d": f2d,
            "P_over_T_2d_meanflux": ratio,
            "T_2d_yr_meanflux": tr_row["T_yr_meanflux"],
            "T_micro_s": T_MICRO,
            "retained_fraction_at_T_micro": out["retained_fraction"],
            "downstream_half_fraction_of_deposit_at_T_micro": out["downstream_half_fraction_of_deposit"],
            "downstream_half_yield_at_T_micro": out["downstream_half_yield"],
            "max_mass_error": out["max_mass_error"],
        })
        print(f"coupled phi={tr_row['porosity']:g} P/T={ratio:.4g} "
              f"yield={out['downstream_half_yield']:.4f}", flush=True)
    write_csv(RES / "phase6_coupled_points.csv", coupled_rows)

    # ------------------------------------------------- alpha sensitivity at f=0.08
    alpha_rows = []
    for alpha in [0.1, 0.3]:
        st, _, _, _ = tr.run_transport(
            alpha=alpha, G=G_MEAN, C0=C0, transit_s=T_MICRO, capture_H_m=H, n_bins=N_BINS)
        st_ret = st["retained_fraction"]
        st_share = st["downstream_half_fraction_of_deposit"]
        st_yield = st_ret * st_share
        for ratio in [0.25, 1.0, 4.0]:
            out, _, _ = valve.run_pulsed(
                alpha=alpha, G_mean=G_MEAN, C0=C0, T_mean=T_MICRO,
                period=ratio * T_MICRO, duty=0.08, n_quad=N_QUAD,
                capture_H_m=H, n_bins=N_BINS, n_x=50)
            alpha_rows.append({
                "alpha": alpha, "duty": 0.08, "period_ratio_P_over_T": ratio,
                "pulsed_retained_fraction": out["retained_fraction"],
                "pulsed_downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
                "pulsed_downstream_half_yield": out["downstream_half_yield"],
                "steady_retained_fraction": st_ret,
                "steady_downstream_half_fraction_of_deposit": st_share,
                "steady_downstream_half_yield": st_yield,
                "delta_downstream_yield_vs_steady": out["downstream_half_yield"] - st_yield,
                "mean_transit_s": out["mean_transit_s"],
                "max_mass_error": out["max_mass_error"],
            })
            print(f"alpha={alpha} f=.08 P/T={ratio:g} "
                  f"yield={out['downstream_half_yield']:.4f} steady={st_yield:.4f}",
                  flush=True)
    for row in grid:
        if abs(row["duty"] - 0.08) < 1e-12 and row["period_ratio_P_over_T"] in (0.25, 1.0, 4.0):
            alpha_rows.append({
                "alpha": 1.0, "duty": 0.08,
                "period_ratio_P_over_T": row["period_ratio_P_over_T"],
                "pulsed_retained_fraction": row["retained_fraction"],
                "pulsed_downstream_half_fraction_of_deposit": row["downstream_half_fraction_of_deposit"],
                "pulsed_downstream_half_yield": row["downstream_half_yield"],
                "steady_retained_fraction": steady["retained_fraction"],
                "steady_downstream_half_fraction_of_deposit": steady["downstream_half_fraction_of_deposit"],
                "steady_downstream_half_yield": steady["downstream_half_yield"],
                "delta_downstream_yield_vs_steady": row["delta_downstream_yield_vs_steady"],
                "mean_transit_s": row["mean_transit_s"],
                "max_mass_error": row["max_mass_error"],
            })
    alpha_rows.sort(key=lambda r: (r["alpha"], r["period_ratio_P_over_T"]))
    write_csv(RES / "phase6_lowduty_alpha.csv", alpha_rows)

    # ------------------------------------------------- absolute transit-time gap
    scale_rows = []
    for T in SCALE_TS:
        st, _, _, _ = tr.run_transport(
            alpha=1.0, G=G_MEAN, C0=C0, transit_s=T, capture_H_m=H, n_bins=N_BINS)
        pu, _, _ = valve.run_pulsed(
            alpha=1.0, G_mean=G_MEAN, C0=C0, T_mean=T, period=T, duty=0.08,
            n_quad=N_QUAD, capture_H_m=H, n_bins=N_BINS, n_x=50)
        scale_rows.append({
            "transit_s": T,
            "transit_yr": T / dv.SEC_YR,
            "steady_retained_fraction": st["retained_fraction"],
            "steady_downstream_half_fraction_of_deposit": st["downstream_half_fraction_of_deposit"],
            "steady_downstream_half_yield": (st["retained_fraction"]
                                             * st["downstream_half_fraction_of_deposit"]),
            "pulsed_retained_fraction": pu["retained_fraction"],
            "pulsed_downstream_half_fraction_of_deposit": pu["downstream_half_fraction_of_deposit"],
            "pulsed_downstream_half_yield": pu["downstream_half_yield"],
            "steady_mass_error": st["mass_relative_error"],
            "pulsed_mass_error": pu["max_mass_error"],
            "pulsed_mean_transit_s": pu["mean_transit_s"],
        })
        print(f"scale T={T:.0e}s steady_yield="
              f"{scale_rows[-1]['steady_downstream_half_yield']:.4g} pulsed_yield="
              f"{scale_rows[-1]['pulsed_downstream_half_yield']:.4g}", flush=True)
    write_csv(RES / "phase6_transit_scale.csv", scale_rows)

    max_yield_row = max(grid, key=lambda r: r["downstream_half_yield"])
    max_dyield_row = max(grid, key=lambda r: r["delta_downstream_yield_vs_steady"])
    min_ret_row = min(grid, key=lambda r: r["retained_fraction"])
    n_above = int(sum(r["downstream_half_yield"] > steady["downstream_half_yield"] for r in grid))
    summary = {
        "T_micro_s": T_MICRO,
        "C0_mg_L": C0 * 1000.0,
        "G_mean_per_s": G_MEAN,
        "capture_H_m": H,
        "steady": steady,
        "darcy": darcy_summary,
        "transit_mapping": {
            "porosity_min": min(PHIS), "porosity_max": max(PHIS),
            "P_over_T_min_meanflux": min(r["P_over_T_meanflux"] for r in trans_rows),
            "P_over_T_max_meanflux": max(r["P_over_T_meanflux"] for r in trans_rows),
            "T_yr_min_meanflux": min(r["T_yr_meanflux"] for r in trans_rows),
            "T_yr_max_meanflux": max(r["T_yr_meanflux"] for r in trans_rows),
        },
        "n_lowduty_grid": len(grid),
        "max_lowduty_downstream_yield": {
            "value": max_yield_row["downstream_half_yield"],
            "duty": max_yield_row["duty"],
            "period_ratio_P_over_T": max_yield_row["period_ratio_P_over_T"],
            "retained_fraction": max_yield_row["retained_fraction"],
            "downstream_half_fraction_of_deposit": max_yield_row["downstream_half_fraction_of_deposit"],
        },
        "max_delta_yield_vs_steady": {
            "value": max_dyield_row["delta_downstream_yield_vs_steady"],
            "duty": max_dyield_row["duty"],
            "period_ratio_P_over_T": max_dyield_row["period_ratio_P_over_T"],
        },
        "min_retained_fraction": {
            "value": min_ret_row["retained_fraction"],
            "duty": min_ret_row["duty"],
            "period_ratio_P_over_T": min_ret_row["period_ratio_P_over_T"],
        },
        "n_lowduty_points_above_steady_yield": n_above,
        "max_mass_error": float(max(
            [r["max_mass_error"] for r in grid]
            + [r["max_mass_error"] for r in alpha_rows]
            + [r["max_mass_error"] for r in coupled_rows]
            + [r["pulsed_mass_error"] for r in scale_rows]
            + [r["steady_mass_error"] for r in scale_rows])),
        "max_coupled_yield_at_T_micro": float(max(
            r["downstream_half_yield_at_T_micro"] for r in coupled_rows)),
        "min_coupled_yield_at_T_micro": float(min(
            r["downstream_half_yield_at_T_micro"] for r in coupled_rows)),
        "scale_max_T_yield_gt_0.001_s": float(max(
            r["transit_s"] for r in scale_rows
            if r["pulsed_downstream_half_yield"] > 1e-3)),
        "scale_max_T_steady_yield_gt_0.001_s": float(max(
            r["transit_s"] for r in scale_rows
            if r["steady_downstream_half_yield"] > 1e-3)),
        "note": ("Offline 2-D Darcy valve -> dimensionless timing coupling plus an "
                 "absolute transit-time scale-gap test. 2-D continuum model does not "
                 "resolve fracture-aperture shear or channelized fast paths; all "
                 "parameters illustrative, not calibrated."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase6_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
