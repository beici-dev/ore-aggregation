"""Phase 5 exploratory pulsed-flow (kinematic fault-valve proxy) sweeps.

Flux-weighted parcels are injected during open phases of a periodic square wave
and tracked through aggregation + size-dependent settling deposition. The sweep
maps duty cycle and period/transit-time ratio at the Phase 2 downstream-focusing
transit time, plus alpha sensitivity and quadrature convergence.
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
import valve
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_TRANSIT = 561.7740362082047  # Phase 2 downstream-yield maximum at alpha=1
C0 = 1e-2                      # 10 mg/L
G_MEAN = 100.0                 # s^-1
ALPHA = 1.0
H = 1e-3                       # 1 mm
N_BINS = 48
N_QUAD = 8
DUTIES = [0.25, 0.5, 0.75]
PERIOD_RATIOS = [0.125, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0]
ALPHA_SENS_DUTIES = [0.25, 0.5, 0.75]
ALPHA_SENS_RATIOS = [0.25, 1.0, 4.0]
ALPHAS = [0.1, 0.3, 1.0]


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time()
    # Steady baseline at the same mean transit time, shear, and concentration.
    steady_out, _, _, _ = tr.run_transport(
        alpha=ALPHA, G=G_MEAN, C0=C0, transit_s=T_TRANSIT, capture_H_m=H, n_bins=N_BINS)
    steady = {
        "retained_fraction": steady_out["retained_fraction"],
        "downstream_half_fraction_of_deposit": steady_out["downstream_half_fraction_of_deposit"],
        "downstream_half_yield": steady_out["retained_fraction"] * steady_out["downstream_half_fraction_of_deposit"],
        "equivalent_first_order_downstream_fraction": steady_out["equivalent_first_order_downstream_fraction"],
        "downstream_localization_advantage": (
            steady_out["downstream_half_fraction_of_deposit"]
            - steady_out["equivalent_first_order_downstream_fraction"]),
        "mass_relative_error": steady_out["mass_relative_error"],
    }
    print("steady baseline", json.dumps(steady, indent=2), flush=True)

    grid = []
    for duty in DUTIES:
        for ratio in PERIOD_RATIOS:
            period = ratio * T_TRANSIT
            out, _, _ = valve.run_pulsed(
                alpha=ALPHA, G_mean=G_MEAN, C0=C0, T_mean=T_TRANSIT,
                period=period, duty=duty, n_quad=N_QUAD, capture_H_m=H,
                n_bins=N_BINS, n_x=50)
            row = {
                "duty": duty,
                "period_ratio_P_over_T": ratio,
                "period_s": period,
                "T_mean_s": T_TRANSIT,
                "alpha": ALPHA,
                "G_mean": G_MEAN,
                "C0_mg_L": C0 * 1000.0,
                "n_quad_nodes": out["n_quad_nodes"],
            }
            row.update({k: out[k] for k in [
                "retained_fraction", "downstream_half_fraction_of_deposit",
                "downstream_half_yield", "equivalent_first_order_downstream_fraction",
                "downstream_localization_advantage", "mean_transit_s", "max_mass_error"]})
            row["delta_retained_vs_steady"] = out["retained_fraction"] - steady["retained_fraction"]
            row["delta_downstream_yield_vs_steady"] = out["downstream_half_yield"] - steady["downstream_half_yield"]
            row["delta_localization_advantage_vs_steady"] = (
                out["downstream_localization_advantage"] - steady["downstream_localization_advantage"])
            grid.append(row)
            print(f"grid duty={duty:g} P/T={ratio:g} ret={out['retained_fraction']:.4f} "
                  f"down={out['downstream_half_fraction_of_deposit']:.3f} "
                  f"yield={out['downstream_half_yield']:.4f} "
                  f"err={out['max_mass_error']:.1e}", flush=True)
    write_csv(RES / "phase5_valve_grid.csv", grid)

    # Alpha sensitivity: compare pulsed to steady at the same alpha.
    alpha_rows = []
    for alpha in [0.1, 0.3]:
        st, _, _, _ = tr.run_transport(
            alpha=alpha, G=G_MEAN, C0=C0, transit_s=T_TRANSIT, capture_H_m=H, n_bins=N_BINS)
        st_ret = st["retained_fraction"]
        st_down = st["downstream_half_fraction_of_deposit"]
        st_yield = st_ret * st_down
        for duty in ALPHA_SENS_DUTIES:
            for ratio in ALPHA_SENS_RATIOS:
                out, _, _ = valve.run_pulsed(
                    alpha=alpha, G_mean=G_MEAN, C0=C0, T_mean=T_TRANSIT,
                    period=ratio * T_TRANSIT, duty=duty, n_quad=N_QUAD,
                    capture_H_m=H, n_bins=N_BINS, n_x=50)
                alpha_rows.append({
                    "alpha": alpha, "duty": duty, "period_ratio_P_over_T": ratio,
                    "period_s": ratio * T_TRANSIT,
                    "pulsed_retained_fraction": out["retained_fraction"],
                    "pulsed_downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
                    "pulsed_downstream_half_yield": out["downstream_half_yield"],
                    "steady_retained_fraction": st_ret,
                    "steady_downstream_half_fraction_of_deposit": st_down,
                    "steady_downstream_half_yield": st_yield,
                    "delta_downstream_yield_vs_steady": out["downstream_half_yield"] - st_yield,
                    "mean_transit_s": out["mean_transit_s"],
                    "max_mass_error": out["max_mass_error"],
                })
                print(f"alpha={alpha} duty={duty:g} P/T={ratio:g} "
                      f"yield={out['downstream_half_yield']:.4f} steady={st_yield:.4f}",
                      flush=True)
    # Add alpha=1 rows from the main grid for the same subset.
    for row in grid:
        if row["duty"] in ALPHA_SENS_DUTIES and row["period_ratio_P_over_T"] in ALPHA_SENS_RATIOS:
            alpha_rows.append({
                "alpha": ALPHA, "duty": row["duty"],
                "period_ratio_P_over_T": row["period_ratio_P_over_T"],
                "period_s": row["period_s"],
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
    alpha_rows.sort(key=lambda r: (r["alpha"], r["duty"], r["period_ratio_P_over_T"]))
    write_csv(RES / "phase5_alpha_sensitivity.csv", alpha_rows)

    # Quadrature convergence on representative pulsed cases.
    conv_rows = []
    conv_cases = [(0.25, 1.0), (0.5, 4.0), (0.75, 4.0)]
    for duty, ratio in conv_cases:
        for nq in [4, 6, 8, 10]:
            out, _, _ = valve.run_pulsed(
                alpha=ALPHA, G_mean=G_MEAN, C0=C0, T_mean=T_TRANSIT,
                period=ratio * T_TRANSIT, duty=duty, n_quad=nq,
                capture_H_m=H, n_bins=N_BINS, n_x=50)
            conv_rows.append({
                "duty": duty, "period_ratio_P_over_T": ratio, "n_quad": nq,
                "n_quad_nodes": out["n_quad_nodes"],
                "retained_fraction": out["retained_fraction"],
                "downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
                "downstream_half_yield": out["downstream_half_yield"],
                "mean_transit_s": out["mean_transit_s"],
                "max_mass_error": out["max_mass_error"],
            })
            print(f"conv duty={duty:g} P/T={ratio:g} nq={nq} yield={out['downstream_half_yield']:.4f}",
                  flush=True)
    write_csv(RES / "phase5_quadrature_convergence.csv", conv_rows)

    max_yield_row = max(grid, key=lambda r: r["downstream_half_yield"])
    max_share_row = max(grid, key=lambda r: r["downstream_half_fraction_of_deposit"])
    max_adv_row = max(grid, key=lambda r: r["downstream_localization_advantage"])
    max_dyield_row = max(grid, key=lambda r: r["delta_downstream_yield_vs_steady"])
    min_ret_row = min(grid, key=lambda r: r["retained_fraction"])
    max_ret_row = max(grid, key=lambda r: r["retained_fraction"])
    max_conv_diff_8_10 = 0.0
    for duty, ratio in conv_cases:
        vals = {r["n_quad"]: r["downstream_half_fraction_of_deposit"]
                for r in conv_rows if r["duty"] == duty and r["period_ratio_P_over_T"] == ratio}
        max_conv_diff_8_10 = max(max_conv_diff_8_10, abs(vals[8] - vals[10]))
    summary = {
        "n_grid": len(grid),
        "n_alpha_rows": len(alpha_rows),
        "T_mean_s": T_TRANSIT,
        "C0_mg_L": C0 * 1000.0,
        "G_mean_per_s": G_MEAN,
        "capture_H_m": H,
        "steady": steady,
        "max_downstream_half_yield": {
            "value": max_yield_row["downstream_half_yield"],
            "duty": max_yield_row["duty"],
            "period_ratio_P_over_T": max_yield_row["period_ratio_P_over_T"],
            "retained_fraction": max_yield_row["retained_fraction"],
            "downstream_half_fraction_of_deposit": max_yield_row["downstream_half_fraction_of_deposit"],
        },
        "max_downstream_half_fraction_of_deposit": {
            "value": max_share_row["downstream_half_fraction_of_deposit"],
            "duty": max_share_row["duty"],
            "period_ratio_P_over_T": max_share_row["period_ratio_P_over_T"],
        },
        "max_downstream_localization_advantage": {
            "value": max_adv_row["downstream_localization_advantage"],
            "duty": max_adv_row["duty"],
            "period_ratio_P_over_T": max_adv_row["period_ratio_P_over_T"],
        },
        "max_delta_downstream_yield_vs_steady": {
            "value": max_dyield_row["delta_downstream_yield_vs_steady"],
            "duty": max_dyield_row["duty"],
            "period_ratio_P_over_T": max_dyield_row["period_ratio_P_over_T"],
        },
        "min_retained_fraction": {
            "value": min_ret_row["retained_fraction"],
            "duty": min_ret_row["duty"],
            "period_ratio_P_over_T": min_ret_row["period_ratio_P_over_T"],
        },
        "max_retained_fraction": {
            "value": max_ret_row["retained_fraction"],
            "duty": max_ret_row["duty"],
            "period_ratio_P_over_T": max_ret_row["period_ratio_P_over_T"],
        },
        "n_points_yield_above_steady": int(sum(
            r["downstream_half_yield"] > steady["downstream_half_yield"] for r in grid)),
        "n_points_downstream_share_above_steady": int(sum(
            r["downstream_half_fraction_of_deposit"] > steady["downstream_half_fraction_of_deposit"]
            for r in grid)),
        "n_points_retention_below_steady": int(sum(
            r["retained_fraction"] < steady["retained_fraction"] for r in grid)),
        "max_mass_error": float(max(r["max_mass_error"] for r in grid + alpha_rows + conv_rows)),
        "max_transit_time_deviation_s": float(max(
            abs(r["mean_transit_s"] - T_TRANSIT) for r in grid + alpha_rows + conv_rows)),
        "max_quadrature_share_diff_8_vs_10": float(max_conv_diff_8_10),
        "note": ("Kinematic square-wave fault-valve proxy; DLVO/chemistry and 2-D Darcy "
                 "pressure geometry not included. Parameters illustrative, not calibrated."),
    }
    (RES / "phase5_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
