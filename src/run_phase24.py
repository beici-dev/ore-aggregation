"""Phase 24: T1 coupled aggregation-advection-settling phase diagram.

Sequential (one-way) coupling: the existing Ag 130 C Smoluchowski aggregation
model is run for a scenario grid to obtain time-dependent mass-weighted settling
velocities v_eff(t). Those v_eff values are then inserted into the Phase 23
plug-flow settling formula St = v_eff * L / (u * H) to map deposition regimes.

No new measurements; aggregation/deposition coupling is one-way and does not
include removal feedback on the size distribution, resuspension or breakup.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys
import time

import numpy as np
from scipy.integrate import solve_ivp

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import aggregation as agg

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_F = 934.0
RHO_P = 7200.0
G = 100.0
DF_VALUES = [2.0, 2.5, 3.0]
C0_VALUES = [0.01, 0.03]          # kg/m3 = 10, 30 mg/L
ALPHA_VALUES = [0.0705, 0.3, 1.0]
TIME_POINTS = [0.0, 60.0, 600.0, 1800.0]
L_REF = 1000.0
H_REF = 10.0
U_GRID = [1e-8, 1e-7, 1e-6, 1e-5, 1e-4]


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def run_aggregation(df, c0, alpha):
    p = agg.ModelParams(alpha=alpha, G=G, C0=c0, n_bins=48, T=T_K,
                        mu=MU, rho_p=RHO_P, rho_f=RHO_F, r0=5e-9,
                        fractal_dimension=df)
    model = agg.AggregationModel(p)
    y0 = model.initial()
    best = None
    for method, rtol, atol in [("BDF", 1e-7, 1e-11), ("Radau", 1e-8, 1e-12)]:
        try:
            sol = solve_ivp(model.rhs, (0.0, max(TIME_POINTS)), y0, method=method,
                            t_eval=TIME_POINTS, rtol=rtol, atol=atol)
            if not sol.success or sol.y.min() < -1e-6:
                continue
            outs = [model.summarize(sol.y[:, i]) for i in range(len(TIME_POINTS))]
            max_err = max(o["mass_relative_error"] for o in outs)
            if best is None or max_err < best[0]:
                best = (max_err, outs)
        except Exception:
            continue
    if best is None:
        raise RuntimeError(f"aggregation failed for Df={df}, C0={c0}, alpha={alpha}")
    return best[1]


def main():
    t0 = time.time()
    timeseries = []
    u50_rows = []
    regime_rows = []
    max_err = 0.0

    for df in DF_VALUES:
        for c0 in C0_VALUES:
            for alpha in ALPHA_VALUES:
                outs = run_aggregation(df, c0, alpha)
                for t, o in zip(TIME_POINTS, outs):
                    row = {
                        "Df": df,
                        "C0_mg_L": c0 * 1000.0,
                        "alpha": alpha,
                        "G_s-1": G,
                        "t_s": t,
                        "mass_fraction_gt1um": o["mass_fraction_gt1um"],
                        "median_mass_radius_um": o["median_mass_radius_um"],
                        "mass_weighted_settling_m_per_s": o["mass_weighted_settling_m_per_s"],
                        "mass_relative_error": o["mass_relative_error"],
                    }
                    timeseries.append(row)
                    max_err = max(max_err, o["mass_relative_error"])
                    v = o["mass_weighted_settling_m_per_s"]
                    u50 = v * L_REF / (H_REF * math.log(2.0))
                    u90 = v * L_REF / (H_REF * math.log(10.0))
                    u50_rows.append({
                        "Df": df, "C0_mg_L": c0 * 1000.0, "alpha": alpha,
                        "t_s": t,
                        "v_eff_m_per_s": v,
                        "u50_L1000m_H10m_m_per_s": u50,
                        "u90_L1000m_H10m_m_per_s": u90,
                        "mass_relative_error": o["mass_relative_error"],
                    })
                    # Deposition regime grid at each time
                    for u in U_GRID:
                        St = v * L_REF / (u * H_REF)
                        F = 1.0 - math.exp(-St)
                        regime_rows.append({
                            "Df": df, "C0_mg_L": c0 * 1000.0, "alpha": alpha,
                            "t_s": t, "u_m_per_s": u,
                            "v_eff_m_per_s": v,
                            "Stokes_number_St": St,
                            "deposited_fraction": F,
                        })

    write_csv(RES / "phase24_aggregation_timeseries.csv", timeseries)
    write_csv(RES / "phase24_u50_table.csv", u50_rows)
    write_csv(RES / "phase24_coupled_regime.csv", regime_rows)

    final_u50 = [r for r in u50_rows if r["t_s"] == TIME_POINTS[-1]]
    final_v = [r["v_eff_m_per_s"] for r in final_u50]
    final_u50_vals = [r["u50_L1000m_H10m_m_per_s"] for r in final_u50]
    # Selected examples
    def pick(df, c0mg, alpha):
        return next(r for r in final_u50 if r["Df"] == df and r["C0_mg_L"] == c0mg and r["alpha"] == alpha)

    examples = {
        "Df2_C0_10_alpha1": pick(2.0, 10.0, 1.0),
        "Df3_C0_10_alpha1": pick(3.0, 10.0, 1.0),
        "Df2_C0_30_alpha1": pick(2.0, 30.0, 1.0),
        "Df2_C0_10_alpha0.0705": pick(2.0, 10.0, 0.0705),
        "Df3_C0_10_alpha0.0705": pick(3.0, 10.0, 0.0705),
    }

    summary = {
        "candidate": "T1 sediment-hosted colloidal sulfide fallout",
        "analysis_type": "sequential aggregation + plug-flow settling phase diagram; no new measurements",
        "no_new_measurements": True,
        "coupling": "one-way: aggregation computed independently; v_eff(t) inserted into St = v_eff*L/(u*H)",
        "benchmark_conditions": {
            "T_K": T_K, "mu_Pa_s": MU, "rho_f_kg_m3": RHO_F,
            "rho_p_kg_m3": RHO_P, "r0_m": 5e-9, "G_s-1": G,
            "n_bins": 48, "r_max_m": 1e-3,
            "note": "Ag 130 C benchmark fluid/particle parameters used as scenario, not sediment-hosted brine calibration",
        },
        "grid": {
            "Df": DF_VALUES, "C0_mg_L": [c * 1000.0 for c in C0_VALUES],
            "alpha": ALPHA_VALUES, "times_s": TIME_POINTS,
            "L_ref_m": L_REF, "H_ref_m": H_REF, "u_grid_m_per_s": U_GRID,
        },
        "n_scenarios": len(DF_VALUES) * len(C0_VALUES) * len(ALPHA_VALUES),
        "n_timeseries_rows": len(timeseries),
        "n_regime_rows": len(regime_rows),
        "max_mass_relative_error": max_err,
        "v_eff_t1800_range_m_per_s": [min(final_v), max(final_v)],
        "u50_t1800_range_m_per_s": [min(final_u50_vals), max(final_u50_vals)],
        "examples_t1800": examples,
        "limitations": [
            "No measurements; Ag 130 C fluid parameters and G=100 s^-1 are scenario assumptions, not sediment-hosted brine calibration.",
            "One-way sequential coupling ignores feedback of deposition on aggregation/size distribution.",
            "Model uses compact mass grid with effective-density Df settling proxy; no breakup, resuspension, turbulence or chemical reaction.",
            "Large aggregate bins may have setup truncation; max_mass_relative_error is reported.",
        ],
        "runtime_s": time.time() - t0,
    }
    (RES / "phase24_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote Phase 24: {summary['n_scenarios']} scenarios, {summary['n_timeseries_rows']} time rows, {summary['n_regime_rows']} regime rows")
    print("max mass error:", max_err)
    print("examples:", json.dumps(examples, indent=1))


if __name__ == "__main__":
    main()
