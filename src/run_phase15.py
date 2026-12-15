"""Phase 15: porous/floc fractal-dimension sensitivity at the Ag 130 C benchmark.

Adds an effective-density settling proxy for fractal flocs:
  rho_eff - rho_f = (rho_p - rho_f) * (r/r0)^(D_f - 3),
so v_s scales as r^(D_f - 1) instead of compact-sphere r^2. The mass grid
remains compact-sphere labelled; this is a settling sensitivity, not a full
fractal mass-radius aggregation model.
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import time

import numpy as np
from scipy.integrate import solve_ivp

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import aggregation as agg
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

DF_VALUES = [2.0, 2.3, 2.5, 2.8, 3.0]
T_C = 130.0
T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_F = 934.0
RHO_P = 7200.0
F2D = 0.07968392076727052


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


def aggregate_robust(p):
    model = agg.AggregationModel(p)
    y0 = model.initial()
    best = None
    for method, rtol, atol in [("BDF", 1e-7, 1e-11), ("Radau", 1e-8, 1e-12)]:
        try:
            sol = solve_ivp(model.rhs, (0.0, 1800.0), y0, method=method,
                            t_eval=[1800.0], rtol=rtol, atol=atol)
            if not sol.success or sol.y[:, -1].min() < -1e-6:
                continue
            out = model.summarize(sol.y[:, -1])
            if best is None or out["mass_relative_error"] < best["mass_relative_error"]:
                best = out
        except Exception:
            continue
    if best is None:
        raise RuntimeError("aggregation failed")
    return best


def main():
    t0 = time.time()
    # 1. settling scaling table
    radii = np.array([5e-9, 25e-9, 100e-9, 1e-6, 1e-5])
    settling_rows = []
    for df in DF_VALUES:
        p = agg.ModelParams(alpha=1.0, G=100.0, C0=0.01, T=T_K, mu=MU,
                            rho_p=RHO_P, rho_f=RHO_F, r0=5e-9,
                            fractal_dimension=df)
        rho_eff = RHO_F + (RHO_P - RHO_F) * (radii / p.r0) ** (df - 3.0)
        vs = agg.settling_velocity(radii, p)
        for r, re, v in zip(radii, rho_eff, vs):
            settling_rows.append({
                "Df": df, "r_nm": float(r) * 1e9,
                "rho_eff_kg_m3": float(re),
                "settling_velocity_m_per_s": float(v),
            })
    write_csv(RES / "phase15_settling_scaling.csv", settling_rows)

    # 2. aggregation sensitivity
    agg_rows = []
    for df in DF_VALUES:
        p = agg.ModelParams(alpha=1.0, G=100.0, C0=0.01, n_bins=48, T=T_K,
                            mu=MU, rho_p=RHO_P, rho_f=RHO_F, r0=5e-9,
                            fractal_dimension=df)
        out = aggregate_robust(p)
        agg_rows.append({
            "Df": df, "C0_mg_L": 10.0, "alpha": 1.0, "G": 100.0,
            "mass_fraction_gt1um": out["mass_fraction_gt1um"],
            "mass_fraction_gt10um": out["mass_fraction_gt10um"],
            "median_mass_radius_um": out["median_mass_radius_um"],
            "mass_weighted_settling_m_per_s": out["mass_weighted_settling_m_per_s"],
            "mass_relative_error": out["mass_relative_error"],
        })
    write_csv(RES / "phase15_fractal_aggregation.csv", agg_rows)

    # 3. steady transport scan
    t_grid = np.logspace(1.0, 5.0, 21)
    transport_rows = []
    transport_opt = []
    for df in DF_VALUES:
        best = None
        best_adv = None
        err = 0.0
        fallbacks = 0
        for T in t_grid:
            out, solver = transport_robust(
                alpha=1.0, G=100.0, C0=0.01, transit_s=float(T),
                capture_H_m=1e-3, n_bins=96, T=T_K, mu=MU,
                rho_p=RHO_P, rho_f=RHO_F, r0=5e-9, fractal_dimension=df)
            if solver != "LSODA":
                fallbacks += 1
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            eq = out["equivalent_first_order_downstream_fraction"]
            adv = share - eq if eq == eq else float("nan")
            err = max(err, out["mass_relative_error"])
            row = {
                "Df": df, "transit_s": float(T),
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": ret * share,
                "downstream_localization_advantage": adv,
                "outlet_median_radius_um": out["outlet_median_radius_um"],
                "mass_relative_error": out["mass_relative_error"],
                "solver": solver,
            }
            transport_rows.append(row)
            if best is None or row["downstream_half_yield"] > best["downstream_half_yield"]:
                best = row
            if adv == adv and (best_adv is None or adv > best_adv["downstream_localization_advantage"]):
                best_adv = row
        transport_opt.append({
            "Df": df, "best_transit_s": best["transit_s"],
            "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "max_localization_advantage": best_adv["downstream_localization_advantage"],
            "max_adv_transit_s": best_adv["transit_s"],
            "max_mass_relative_error": err, "radau_fallbacks": fallbacks,
        })
        print("transport Df", df, best["transit_s"], round(best["downstream_half_yield"], 4), flush=True)
    write_csv(RES / "phase15_fractal_transport.csv", transport_rows)
    write_csv(RES / "phase15_fractal_transport_optima.csv", transport_opt)

    # 4. channelized open-pass scan
    with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
        tmap = list(csv.DictReader(f))
    T2D = [float(r["T_s_meanflux"]) for r in tmap]
    T2D_lo, T2D_hi = min(T2D), max(T2D)
    t_open_grid = np.logspace(1.0, 5.0, 31)
    open_rows = []
    open_opt = []
    for df in DF_VALUES:
        best = None
        err = 0.0
        for t_open in t_open_grid:
            out, solver = transport_robust(
                alpha=1.0, G=100.0 / F2D, C0=0.01, transit_s=float(t_open),
                capture_H_m=1e-3, n_bins=96, T=T_K, mu=MU,
                rho_p=RHO_P, rho_f=RHO_F, r0=5e-9, fractal_dimension=df)
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            err = max(err, out["mass_relative_error"])
            row = {
                "Df": df, "t_open_s": float(t_open), "T_eff_s": float(t_open) / F2D,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": y,
                "mass_relative_error": out["mass_relative_error"],
                "solver": solver,
            }
            open_rows.append(row)
            if best is None or y > best["downstream_half_yield"]:
                best = row
        open_opt.append({
            "Df": df, "best_t_open_s": best["t_open_s"],
            "best_T_eff_s": best["T_eff_s"],
            "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "acceleration_min": T2D_lo / best["T_eff_s"],
            "acceleration_max": T2D_hi / best["T_eff_s"],
            "max_mass_relative_error": err,
        })
        print("open Df", df, best["T_eff_s"], round(best["downstream_half_yield"], 4), flush=True)
    write_csv(RES / "phase15_fractal_open_pass.csv", open_rows)
    write_csv(RES / "phase15_fractal_open_pass_optima.csv", open_opt)

    summary = {
        "Df_values": DF_VALUES,
        "benchmark": {"T_C": T_C, "mu_Pa_s": MU, "rho_f": RHO_F, "rho_p": RHO_P},
        "aggregation_10mgL": {
            "gt1um_min": min(r["mass_fraction_gt1um"] for r in agg_rows),
            "gt1um_max": max(r["mass_fraction_gt1um"] for r in agg_rows),
            "median_um_min": min(r["median_mass_radius_um"] for r in agg_rows),
            "median_um_max": max(r["median_mass_radius_um"] for r in agg_rows),
            "rows": agg_rows,
        },
        "transport_optima": transport_opt,
        "transport_ranges": {
            "max_yield_min": min(r["max_yield"] for r in transport_opt),
            "max_yield_max": max(r["max_yield"] for r in transport_opt),
            "best_transit_min_s": min(r["best_transit_s"] for r in transport_opt),
            "best_transit_max_s": max(r["best_transit_s"] for r in transport_opt),
        },
        "open_pass_optima": open_opt,
        "open_pass_ranges": {
            "max_yield_min": min(r["max_yield"] for r in open_opt),
            "max_yield_max": max(r["max_yield"] for r in open_opt),
            "acceleration_min_low": min(r["acceleration_min"] for r in open_opt),
            "acceleration_max_high": max(r["acceleration_max"] for r in open_opt),
        },
        "max_mass_relative_error": float(max(
            [r["mass_relative_error"] for r in agg_rows]
            + [r["mass_relative_error"] for r in transport_rows]
            + [r["mass_relative_error"] for r in open_rows])),
        "note": ("Effective-density fractal-floc settling sensitivity; mass grid remains "
                 "compact-sphere labelled. Exploratory, not calibrated."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase15_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ["aggregation_10mgL", "transport_ranges", "open_pass_ranges", "max_mass_relative_error"]}, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
