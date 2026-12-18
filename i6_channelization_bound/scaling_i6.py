"""Dimensionless collapse analysis for the I6 minimum-channelization pilot.

Reads the 108 combination curves from results/combos/, estimates continuous
peak times/yields by local log-parabolic interpolation (validated against dense
model re-runs), derives the exact model dimensionless groups

    t_B  = pi * mu * r0^3 * rho_p / (2 * kB * T * alpha * C0)
    v0   = 2 * (rho_p - rho_f) * g * r0^2 / (9 * mu)
    Pi_H = H / (v0 * t_B)
    tau  = t / t_B

and fits per-Df master relations tau_opt(Pi_H) and Y_max(Pi_H). Also checks
invariance across combinations with identical (Df, Pi_H).

All numbers are model outputs; this remains an exploratory, uncalibrated scan.
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"

# Ag 130 C baseline, identical to run_pilot_i6.py / Phase 17
KB = 1.380649e-23
T = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T - 140.0))
RHO_P = 7200.0
RHO_F = 934.0
GRAV = 9.81
R0 = 5e-9

M0 = 4.0 / 3.0 * math.pi * R0 ** 3 * RHO_P
BETA_B = 8.0 * KB * T / (3.0 * MU)
V0 = 2.0 * (RHO_P - RHO_F) * GRAV * R0 ** 2 / (9.0 * MU)


def refined_peak(df: pd.DataFrame) -> tuple[float, float, str]:
    """Log-parabolic interpolation around the grid maximum of Y(t_open)."""
    df = df.sort_values("t_open_s").reset_index(drop=True)
    i = int(df["downstream_half_yield"].idxmax())
    if i == 0 or i == len(df) - 1:
        return (float(df["t_open_s"].iloc[i]),
                float(df["downstream_half_yield"].iloc[i]), "grid_boundary")
    xs = np.log(df["t_open_s"].to_numpy()[i - 1:i + 2])
    ys = np.log(df["downstream_half_yield"].to_numpy()[i - 1:i + 2])
    c = np.polyfit(xs, ys, 2)
    if c[0] >= 0:
        return (float(df["t_open_s"].iloc[i]),
                float(df["downstream_half_yield"].iloc[i]), "grid")
    xv = -c[1] / (2.0 * c[0])
    return (float(np.exp(xv)), float(np.exp(np.polyval(c, xv))), "log_parabolic")


def fit_metrics(y: np.ndarray, pred: np.ndarray) -> dict:
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    return {
        "R2": 1.0 - ss_res / ss_tot,
        "rmse_log": float(np.sqrt(np.mean((y - pred) ** 2))),
        "max_factor_error": float(np.exp(np.max(np.abs(y - pred)))),
    }


def main() -> None:
    summary = pd.read_csv(RES / "pilot_i6_summary.csv").sort_values("combo_idx")
    rows = []
    for r in summary.itertuples(index=False):
        combo = pd.read_csv(RES / "combos" / f"combo_{int(r.combo_idx):03d}.csv")
        t_opt, y_opt, method = refined_peak(combo)
        t_b = math.pi * MU * R0 ** 3 * RHO_P / (
            2.0 * KB * T * r.alpha * (r.C0_mg_L * 0.001))
        pi_h = r.H_m / (V0 * t_b)
        rows.append({
            "combo_idx": int(r.combo_idx),
            "alpha": float(r.alpha),
            "C0_mg_L": float(r.C0_mg_L),
            "Df": float(r.Df),
            "H_m": float(r.H_m),
            "t_B_s": t_b,
            "v0_m_s": V0,
            "Pi_H": pi_h,
            "t_opt_ref_s": t_opt,
            "tau_opt": t_opt / t_b,
            "y_max_ref": y_opt,
            "peak_method": method,
        })
    m = pd.DataFrame(rows)
    m["logPiH"] = np.log(m["Pi_H"])
    m["logtau"] = np.log(m["tau_opt"])
    m["logY"] = np.log(m["y_max_ref"])
    m.to_csv(RES / "pilot_i6_scaling_refined.csv", index=False, encoding="utf-8")

    fits = {
        "constants": {
            "mu_Pa_s": MU, "m0_kg": M0, "v0_m_s": V0, "beta_B_m3_s": BETA_B,
        },
        "definitions": {
            "t_B": "pi*mu*r0^3*rho_p/(2*kB*T*alpha*C0)",
            "Pi_H": "H/(v0*t_B)",
            "tau": "t/t_B",
        },
        "per_Df": {},
    }
    for df in sorted(m["Df"].unique()):
        sub = m[m["Df"] == df]
        x = sub["logPiH"].to_numpy()
        logtau = sub["logtau"].to_numpy()
        logy = sub["logY"].to_numpy()

        p1 = np.polyfit(x, logtau, 1)
        m1 = fit_metrics(logtau, np.polyval(p1, x))
        p2 = np.polyfit(x, logtau, 2)
        m2 = fit_metrics(logtau, np.polyval(p2, x))
        y2 = np.polyfit(x, logy, 2)
        my2 = fit_metrics(logy, np.polyval(y2, x))
        y3 = np.polyfit(x, logy, 3)
        my3 = fit_metrics(logy, np.polyval(y3, x))

        key = f"{df:g}"
        fits["per_Df"][key] = {
            "power_tau": {
                "A": float(np.exp(p1[1])), "e": float(p1[0]), **m1,
            },
            "quad_logtau": {
                "coeff_descending": [float(v) for v in p2], **m2,
            },
            "quad_logY": {
                "coeff_descending": [float(v) for v in y2], **my2,
            },
            "cubic_logY": {
                "coeff_descending": [float(v) for v in y3], **my3,
            },
        }

    # Combinations with the same nominal H*alpha*C0 share Pi_H up to
    # floating-point roundoff; group on the rounded log to test invariance.
    m["logPiH_key"] = m["logPiH"].round(8)
    grouped = m.groupby(["Df", "logPiH_key"]).agg(
        n=("tau_opt", "size"), tau_min=("tau_opt", "min"),
        tau_max=("tau_opt", "max"), y_min=("y_max_ref", "min"),
        y_max=("y_max_ref", "max")).reset_index()
    dup = grouped[grouped["n"] > 1]
    fits["duplicate_invariance"] = {
        "n_duplicate_groups": int(len(dup)),
        "max_tau_ratio": float((dup["tau_max"] / dup["tau_min"]).max()),
        "max_y_abs_spread": float((dup["y_max"] - dup["y_min"]).max()),
        "max_y_rel_spread": float(((dup["y_max"] - dup["y_min"]) / dup["y_min"]).max()),
    }
    fits["ranges"] = {
        "Pi_H": [float(m["Pi_H"].min()), float(m["Pi_H"].max())],
        "tau_opt": [float(m["tau_opt"].min()), float(m["tau_opt"].max())],
        "t_opt_ref_s": [float(m["t_opt_ref_s"].min()), float(m["t_opt_ref_s"].max())],
        "Y_ref": [float(m["y_max_ref"].min()), float(m["y_max_ref"].max())],
    }
    (RES / "pilot_i6_scaling_fits.json").write_text(
        json.dumps(fits, indent=2), encoding="utf-8")
    print(json.dumps(fits["per_Df"], indent=2))
    print(json.dumps(fits["duplicate_invariance"], indent=2))
    print("wrote", RES / "pilot_i6_scaling_refined.csv")


if __name__ == "__main__":
    main()
