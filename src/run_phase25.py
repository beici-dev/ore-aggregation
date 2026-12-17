"""Phase 25: T1 reduced-order two-way coupled aggregation-settling transport.

Approach: precompute full Smoluchowski aggregation timeseries on a grid of
(Df, C0, alpha) using the existing Ag 130 C model, interpolate the effective
settling velocity v_eff(t, C_local), and integrate a reduced-order plug-flow
mass balance along a parcel trajectory:
    dm/dt = - [v_eff(t, C_local) / H] * m,  C_local = C0 * m
with deposition feedback on local concentration. A no-feedback control holds
C_local = C0. No new measurements; plateau extrapolation after t=1800 s and all
sediment-hosted L/H/u values are explicitly scenario assumptions.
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
from scipy.interpolate import PchipInterpolator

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
DF_GRID = [2.0, 3.0]
ALPHA_GRID = [0.0705, 1.0]
C0_GRID_MGL = [1.0, 3.0, 10.0, 30.0]
C0_GRID = [c / 1000.0 for c in C0_GRID_MGL]
TIME_GRID = [0.0, 60.0, 600.0, 1800.0]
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
            sol = solve_ivp(model.rhs, (0.0, max(TIME_GRID)), y0, method=method,
                            t_eval=TIME_GRID, rtol=rtol, atol=atol)
            if not sol.success or sol.y.min() < -1e-6:
                continue
            outs = [model.summarize(sol.y[:, i]) for i in range(len(TIME_GRID))]
            max_err = max(o["mass_relative_error"] for o in outs)
            if best is None or max_err < best[0]:
                best = (max_err, outs)
        except Exception:
            continue
    if best is None:
        raise RuntimeError(f"aggregation failed for Df={df}, C0={c0}, alpha={alpha}")
    return best[1]


def build_velocity_tables():
    """Return tables[(df, alpha)] -> list over C0 of PchipInterpolator(t -> v_eff)."""
    tables = {}
    rows = []
    max_err = 0.0
    for df in DF_GRID:
        for alpha in ALPHA_GRID:
            curves = {}
            for c0, cmg in zip(C0_GRID, C0_GRID_MGL):
                outs = run_aggregation(df, c0, alpha)
                v = [o["mass_weighted_settling_m_per_s"] for o in outs]
                max_err = max(max_err, max(o["mass_relative_error"] for o in outs))
                curves[cmg] = PchipInterpolator(np.array(TIME_GRID), np.array(v))
                for t, o in zip(TIME_GRID, outs):
                    rows.append({
                        "Df": df, "alpha": alpha, "C0_mg_L": cmg,
                        "t_s": t,
                        "v_eff_m_per_s": o["mass_weighted_settling_m_per_s"],
                        "mass_fraction_gt1um": o["mass_fraction_gt1um"],
                        "median_mass_radius_um": o["median_mass_radius_um"],
                        "mass_relative_error": o["mass_relative_error"],
                    })
            tables[(df, alpha)] = curves
    return tables, rows, max_err


def make_v_eff_fn(tables, df, alpha):
    curves = tables[(df, alpha)]
    logc = np.log10(np.array(C0_GRID_MGL))
    cvals = np.array(C0_GRID_MGL)

    def v_eff(t, c_mg):
        t_cl = float(min(max(t, 0.0), TIME_GRID[-1]))
        v_by_c = np.array([math.log10(max(curves[c](t_cl), 1e-30)) for c in cvals])
        c_cl = float(min(max(c_mg, C0_GRID_MGL[0]), C0_GRID_MGL[-1]))
        logv = float(np.interp(math.log10(c_cl), logc, v_by_c))
        return 10.0 ** logv
    return v_eff


def simulate_exit(v_fn, c0_kgm3, u):
    t_res = L_REF / u
    c0_mg = c0_kgm3 * 1000.0
    y0 = [1.0]

    def rhs(t, y):
        m = max(float(y[0]), 0.0)
        if m <= 1e-14:
            return [0.0]
        c_local = max(c0_mg * m, 0.0)
        v = v_fn(t, c_local)
        return [-v / H_REF * m]

    def ev50(t, y):
        return y[0] - 0.5

    def ev90(t, y):
        return y[0] - 0.1

    ev50.terminal = False
    ev50.direction = -1
    ev90.terminal = False
    ev90.direction = -1
    sol = solve_ivp(rhs, (0.0, t_res), y0, method="Radau",
                    events=[ev50, ev90], rtol=1e-7, atol=1e-10)
    if not sol.success:
        raise RuntimeError(f"solve_ivp failed: {sol.message}")
    m_exit = max(float(sol.y[0, -1]), 0.0)
    t50 = float(sol.t_events[0][0]) if len(sol.t_events[0]) > 0 else None
    t90 = float(sol.t_events[1][0]) if len(sol.t_events[1]) > 0 else None
    return {
        "t_res_s": t_res,
        "exported_fraction": m_exit,
        "deposited_fraction": 1.0 - m_exit,
        "t50_s": t50,
        "t90_s": t90,
        "distance_50pct_deposition_m": (u * t50 if t50 is not None else None),
        "distance_90pct_deposition_m": (u * t90 if t90 is not None else None),
        "mass_balance_error": abs((1.0 - m_exit) + m_exit - 1.0),
    }


def main():
    t0 = time.time()
    tables, agg_rows, max_agg_err = build_velocity_tables()
    write_csv(RES / "phase25_aggregation_grid.csv", agg_rows)

    rows = []
    for df in DF_GRID:
        for alpha in ALPHA_GRID:
            v_fn = make_v_eff_fn(tables, df, alpha)
            for c0, cmg in zip(C0_GRID, C0_GRID_MGL):
                for u in U_GRID:
                    r_fb = simulate_exit(v_fn, c0, u)
                    # no-feedback control: hold concentration at C0 (use v at y~1); implement via wrapper
                    def v_fixed(t, c_mg, vf=v_fn, cmg0=cmg):
                        return vf(t, cmg0)
                    r_nf = simulate_exit(v_fixed, c0, u)
                    for mode, r in [("feedback", r_fb), ("no_feedback", r_nf)]:
                        rows.append({
                            "Df": df, "alpha": alpha, "C0_mg_L": cmg,
                            "L_m": L_REF, "H_m": H_REF, "u_m_per_s": u,
                            "mode": mode,
                            "t_res_s": r["t_res_s"],
                            "deposited_fraction": r["deposited_fraction"],
                            "exported_fraction": r["exported_fraction"],
                            "t50_s": r["t50_s"] if r["t50_s"] is not None else "",
                            "distance_50pct_deposition_m": (r["distance_50pct_deposition_m"]
                                                            if r["distance_50pct_deposition_m"] is not None else ""),
                            "distance_90pct_deposition_m": (r["distance_90pct_deposition_m"]
                                                            if r["distance_90pct_deposition_m"] is not None else ""),
                        })
    write_csv(RES / "phase25_two_way_regime.csv", rows)

    def getrow(df, alpha, cmg, u, mode):
        return next(r for r in rows if r["Df"] == df and r["alpha"] == alpha
                    and r["C0_mg_L"] == cmg and r["u_m_per_s"] == u and r["mode"] == mode)

    # feedback effect summary at reference u values
    diffs = []
    for df in DF_GRID:
        for alpha in ALPHA_GRID:
            for cmg in C0_GRID_MGL:
                for u in U_GRID:
                    fb = getrow(df, alpha, cmg, u, "feedback")["deposited_fraction"]
                    nf = getrow(df, alpha, cmg, u, "no_feedback")["deposited_fraction"]
                    diffs.append(fb - nf)

    examples = {}
    for key, df, alpha, cmg, u in [
        ("Df2_C0_10_a1_u1e-7", 2.0, 1.0, 10.0, 1e-7),
        ("Df2_C0_10_a1_u1e-5", 2.0, 1.0, 10.0, 1e-5),
        ("Df2_C0_10_a1_u1e-4", 2.0, 1.0, 10.0, 1e-4),
        ("Df3_C0_10_a1_u1e-5", 3.0, 1.0, 10.0, 1e-5),
        ("Df2_C0_10_a0.0705_u1e-5", 2.0, 0.0705, 10.0, 1e-5),
    ]:
        f = getrow(df, alpha, cmg, u, "feedback")
        n = getrow(df, alpha, cmg, u, "no_feedback")
        examples[key] = {
            "feedback_deposited_fraction": f["deposited_fraction"],
            "no_feedback_deposited_fraction": n["deposited_fraction"],
            "feedback_distance_50pct_m": f["distance_50pct_deposition_m"],
            "no_feedback_distance_50pct_m": n["distance_50pct_deposition_m"],
        }

    summary = {
        "candidate": "T1 sediment-hosted colloidal sulfide fallout",
        "analysis_type": "reduced-order two-way coupled aggregation-settling transport; no new measurements",
        "no_new_measurements": True,
        "model_equations": {
            "mass_balance": "dm/dt = -v_eff(t, C_local)/H * m; C_local = C0*m",
            "control": "no_feedback holds C_local=C0",
            "geometry": "plug-flow parcel, path L_ref, layer thickness H_ref",
        },
        "grid": {
            "Df": DF_GRID, "alpha": ALPHA_GRID, "precompute_C0_mg_L": C0_GRID_MGL,
            "evaluated_C0_mg_L": C0_GRID_MGL, "times_s": TIME_GRID,
            "L_ref_m": L_REF, "H_ref_m": H_REF, "u_grid_m_per_s": U_GRID,
        },
        "n_aggregation_grid_runs": len(DF_GRID) * len(ALPHA_GRID) * len(C0_GRID),
        "n_regime_rows": len(rows),
        "max_aggregation_mass_relative_error": max_agg_err,
        "plateau_assumption": "v_eff held at t=1800 s value for t>1800 s; no aggregation beyond 1800 s",
        "feedback_minus_no_feedback_deposited_fraction_range": [min(diffs), max(diffs)],
        "examples": examples,
        "limitations": [
            "No new measurements; Ag 130 C benchmark and G=100 s^-1 are scenarios, not sediment-hosted brine calibration.",
            "Reduced-order model: aggregation precomputed independently; local concentration feedback applied through interpolated v_eff, not full size-resolved transport.",
            "Plateau extrapolation after 1800 s; interpolation outside 1-30 mg/L clamped; no breakup, resuspension, turbulence or chemical reaction.",
            "L/H/u values are illustrative; single C0 trajectory with plug flow, not 2-D Darcy flow.",
        ],
        "runtime_s": time.time() - t0,
    }
    (RES / "phase25_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote Phase 25: {summary['n_regime_rows']} regime rows; agg max err {max_agg_err:.3e}")
    print("feedback-no-feedback deposited range:", summary["feedback_minus_no_feedback_deposited_fraction_range"])
    print(json.dumps(examples, indent=1))


if __name__ == "__main__":
    main()
