"""Analyze the round-3 shear/path-length scan of the I6 pilot.

Computes continuous peak estimates, dimensionless groups, shear-reduction fit
and same-Pi_H invariance check. All numbers come from the model curves in
results/shear_combos/.
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit

HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
COMBOS = RES / "shear_combos"

KB = 1.380649e-23
T = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T - 140.0))
RHO_P = 7200.0
RHO_F = 934.0
GRAV = 9.81
R0 = 5e-9
F2D = 0.07968392076727052
G_BASE = 100.0 / F2D

G_LIST = [0.1, 1.0, 10.0, 100.0, G_BASE, 10000.0]
ALPHAS = [2.26e-4, 0.0705, 1.0]
DFS = [2.0, 3.0]
PAIRS = [(10.0, 1e-3), (1.0, 1e-2), (10.0, 1e-2)]

M0 = 4.0 / 3.0 * math.pi * R0 ** 3 * RHO_P
BETA_B = 8.0 * KB * T / (3.0 * MU)
V0 = 2.0 * (RHO_P - RHO_F) * GRAV * R0 ** 2 / (9.0 * MU)


def combo_list():
    return [(G, a, df, c, h) for G in G_LIST for a in ALPHAS
            for df in DFS for c, h in PAIRS]


def refined_peak(df: pd.DataFrame):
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
    return (float(np.exp(xv)), float(np.exp(np.polyval(c, xv))),
            "log_parabolic")


def shear_factor(x, xc, q):
    return 1.0 / (1.0 + (x / xc) ** q)


def main() -> None:
    rows = []
    for idx, (G, a, df, c, h) in enumerate(combo_list()):
        dfc = pd.read_csv(COMBOS / f"shear_combo_{idx:03d}.csv")
        t_opt, y_opt, method = refined_peak(dfc)
        t_b = math.pi * MU * R0 ** 3 * RHO_P / (2.0 * KB * T * a * (c * 0.001))
        pi_h = h / (V0 * t_b)
        gamma = G * MU * R0 ** 3 / (KB * T)
        rows.append({
            "combo_idx": idx, "G_s-1": G, "alpha": a, "Df": df,
            "C0_mg_L": c, "H_m": h,
            "t_B_s": t_b, "Pi_H": pi_h, "Gamma": gamma,
            "t_opt_s": t_opt, "tau_opt": t_opt / t_b,
            "y_max": y_opt, "f_min_target_0.10": 0.10 / y_opt,
            "L_over_b": G * t_opt,
            "peak_method": method,
            "max_mass_relative_error": float(dfc["mass_relative_error"].max()),
        })
    m = pd.DataFrame(rows)
    m.to_csv(RES / "pilot_i6_shear_peaks.csv", index=False, encoding="utf-8")

    # Same-Pi_H invariance: baseline pair vs (C0=1, H=10 mm)
    a = m[(m["C0_mg_L"] == 10.0) & (m["H_m"] == 1e-3)]
    b = m[(m["C0_mg_L"] == 1.0) & (m["H_m"] == 1e-2)]
    d = pd.merge(a, b, on=["G_s-1", "alpha", "Df"],
                 suffixes=("_a", "_b"))
    tau_ratio = (d["tau_opt_a"] / d["tau_opt_b"]).to_numpy()
    y_abs = (d["y_max_a"] - d["y_max_b"]).abs().to_numpy()
    pi_rel = ((d["Pi_H_a"] - d["Pi_H_b"]).abs() / d["Pi_H_a"]).to_numpy()
    invariance = {
        "n_pairs": int(len(d)),
        "max_tau_ratio": float(max(tau_ratio.max(), (1.0 / tau_ratio).max())),
        "max_y_abs_diff": float(y_abs.max()),
        "max_Pi_H_rel_diff": float(pi_rel.max()),
    }

    # Shear reduction relative to the lowest-shear curve (G=0.1) for each
    # (Df, alpha, H) series; exclude duplicate pair to avoid double counting.
    base = m[~((m["C0_mg_L"] == 1.0) & (m["H_m"] == 1e-2))].copy()
    base["curve"] = (base["Df"].astype(str) + "_a" + base["alpha"].astype(str)
                     + "_H" + base["H_m"].astype(str))
    ref = base[np.isclose(base["G_s-1"], 0.1)].groupby("curve").agg(
        tau0=("tau_opt", "first"), y0=("y_max", "first"),
        PiH=("Pi_H", "first"), Df=("Df", "first"),
        alpha=("alpha", "first"), H=("H_m", "first")).reset_index()
    base = base.merge(ref, on="curve", suffixes=("", "_ref"))
    base["shear_ratio"] = base["tau_opt"] / base["tau0"]
    base["X"] = base["Gamma"] * base["tau0"]

    popt, _ = curve_fit(shear_factor, base["X"].to_numpy(),
                        base["shear_ratio"].to_numpy(), p0=[5.0, 0.9],
                        maxfev=20000)
    pred = shear_factor(base["X"].to_numpy(), *popt)
    ss_res = float(np.sum((base["shear_ratio"] - pred) ** 2))
    ss_tot = float(np.sum((base["shear_ratio"] - base["shear_ratio"].mean()) ** 2))
    shear_fit = {
        "form": "tau_opt(Γ)/tau_opt,0 = 1 / (1 + (X/Xc)^q), X = Γ * tau_opt,0",
        "Xc": float(popt[0]), "q": float(popt[1]),
        "R2": 1.0 - ss_res / ss_tot,
        "rmse": float(np.sqrt(np.mean((base["shear_ratio"] - pred) ** 2))),
        "max_abs_error": float(np.max(np.abs(base["shear_ratio"] - pred))),
        "n_points": int(len(base)),
        "n_curves": int(base["curve"].nunique()),
    }

    by_g = m.groupby("G_s-1").agg(
        n=("combo_idx", "size"), y_min=("y_max", "min"),
        y_max=("y_max", "max"), tau_min=("tau_opt", "min"),
        tau_max=("tau_opt", "max"), Lb_min=("L_over_b", "min"),
        Lb_max=("L_over_b", "max"), fmin_min=("f_min_target_0.10", "min"),
        fmin_max=("f_min_target_0.10", "max")).reset_index()
    by_g.to_csv(RES / "pilot_i6_shear_by_G.csv", index=False, encoding="utf-8")

    fits = {
        "constants": {"mu_Pa_s": MU, "v0_m_s": V0, "beta_B_m3_s": BETA_B,
                      "m0_kg": M0, "G_base_s-1": G_BASE},
        "definitions": {
            "Gamma": "G*mu*r0^3/(kB*T)",
            "Pi_H": "H/(v0*t_B)",
            "tau": "t/t_B",
            "L_over_b": "G*t_opt (assuming simple shear G = u/b)",
        },
        "shear_reduction": shear_fit,
        "same_PiH_invariance": invariance,
        "ranges": {
            "Gamma": [float(m["Gamma"].min()), float(m["Gamma"].max())],
            "Pi_H": [float(m["Pi_H"].min()), float(m["Pi_H"].max())],
            "y_max": [float(m["y_max"].min()), float(m["y_max"].max())],
            "tau_opt": [float(m["tau_opt"].min()), float(m["tau_opt"].max())],
            "L_over_b": [float(m["L_over_b"].min()), float(m["L_over_b"].max())],
            "f_min_0.10": [float(m["f_min_target_0.10"].min()),
                           float(m["f_min_target_0.10"].max())],
        },
        "max_mass_relative_error": float(m["max_mass_relative_error"].max()),
    }
    (RES / "pilot_i6_shear_fits.json").write_text(
        json.dumps(fits, indent=2), encoding="utf-8")
    print(json.dumps(fits, indent=2))
    print(by_g.to_string(index=False))


if __name__ == "__main__":
    main()
