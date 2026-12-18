"""Pilot test of the I6 minimum-channelization bound across C0, alpha, Df and H.

Reuses the validated Phase 17 open-pass transport model (transport.py) without
modifying the original repository. All numbers are computed from the model;
this is an exploratory parametric pilot, not a natural calibration.

Each (alpha, C0, Df, H) parameter combo is run in an isolated subprocess with a
wall-clock timeout because LSODA can enter a convergence-failure loop for a few
stiff high-alpha/high-C0 points. The timeout is a numerical safeguard only; any
combo that times out is recorded as failed rather than silently fabricated.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent
RES = OUT / "results"
COMBOS = RES / "combos"
RES.mkdir(parents=True, exist_ok=True)
COMBOS.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
import aggregation as agg  # noqa: E402
import transport as tr  # noqa: E402

T_C = 130.0
T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_F = 934.0
RHO_P = 7200.0
F2D = 0.07968392076727052

ALPHAS = [2.26e-4, 0.0705, 0.3, 1.0]
C0_MG_L = [1.0, 10.0, 50.0]
DFS = [2.0, 2.5, 3.0]
HS = [1e-4, 1e-3, 1e-2]
T_GRID = np.logspace(1.0, 6.0, 25)
N_BINS = 64  # matches Phase 17 open-pass scan


def run_point(alpha: float, c0_mg: float, df: float, H: float, t_open: float):
    out, _, _, _ = tr.run_transport(
        alpha=alpha, G=100.0 / F2D, C0=c0_mg / 1000.0, transit_s=float(t_open),
        capture_H_m=H, n_bins=N_BINS, T=T_K, mu=MU, rho_p=RHO_P, rho_f=RHO_F,
        r0=5e-9, fractal_dimension=df, method="LSODA")
    return out


def combo_path(idx: int) -> pathlib.Path:
    return COMBOS / f"combo_{idx:03d}.csv"


def run_combo(idx: int, alpha: float, c0_mg: float, df: float, H: float) -> None:
    rows = []
    for t_open in T_GRID:
        out = run_point(alpha, c0_mg, df, H, float(t_open))
        ret = out["retained_fraction"]
        share = out["downstream_half_fraction_of_deposit"]
        rows.append({
            "alpha": alpha, "C0_mg_L": c0_mg, "Df": df, "H_m": H,
            "t_open_s": float(t_open), "T_eff_s": float(t_open) / F2D,
            "retained_fraction": ret,
            "downstream_half_fraction_of_deposit": share,
            "downstream_half_yield": ret * share,
            "mass_relative_error": out["mass_relative_error"],
        })
    pd.DataFrame(rows).to_csv(combo_path(idx), index=False, encoding="utf-8")


def summarize_combo(idx: int, alpha: float, c0_mg: float, df: float, H: float):
    p = combo_path(idx)
    if not p.exists():
        return None
    dfc = pd.read_csv(p)
    if len(dfc) < len(T_GRID):
        return None
    params = agg.ModelParams(alpha=alpha, G=100.0 / F2D, C0=c0_mg / 1000.0,
                             n_bins=N_BINS, T=T_K, mu=MU, rho_p=RHO_P, rho_f=RHO_F,
                             r0=5e-9, fractal_dimension=df)
    vs_1um = float(agg.settling_velocity(np.array([1e-6]), params)[0])
    best = dfc.loc[dfc["downstream_half_yield"].idxmax()]
    return {
        "combo_idx": idx, "alpha": alpha, "C0_mg_L": c0_mg, "Df": df, "H_m": H,
        "n_points": int(len(dfc)),
        "max_mass_relative_error": float(dfc["mass_relative_error"].max()),
        "v_settle_1um_m_per_s": vs_1um,
        "max_yield": float(best["downstream_half_yield"]),
        "best_t_open_s": float(best["t_open_s"]),
        "best_T_eff_s": float(best["T_eff_s"]),
        "peak_at_boundary": bool(
            abs(best["t_open_s"] - T_GRID[0]) < 1e-6 or
            abs(best["t_open_s"] - T_GRID[-1]) < 1e-6),
        "retained_fraction_at_peak": float(best["retained_fraction"]),
        "downstream_share_at_peak": float(best["downstream_half_fraction_of_deposit"]),
    }


def worker_mode(idx: int, alpha: float, c0_mg: float, df: float, H: float) -> None:
    run_combo(idx, alpha, c0_mg, df, H)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--idx", type=int)
    parser.add_argument("--alpha", type=float)
    parser.add_argument("--c0", type=float)
    parser.add_argument("--df", type=float)
    parser.add_argument("--h", type=float)
    args = parser.parse_args()
    if args.worker:
        worker_mode(args.idx, args.alpha, args.c0, args.df, args.h)
        return

    t0 = time.time()
    combos = [(a, c, d, h) for a in ALPHAS for c in C0_MG_L for d in DFS for h in HS]
    print("combos", len(combos), "t points", len(T_GRID), "n_bins", N_BINS, flush=True)
    failed = []
    for idx, (alpha, c0_mg, df, H) in enumerate(combos):
        p = combo_path(idx)
        if p.exists() and summarize_combo(idx, alpha, c0_mg, df, H) is not None:
            continue
        cmd = [sys.executable, str(pathlib.Path(__file__).resolve()),
               "--worker", "--idx", str(idx), "--alpha", repr(alpha),
               "--c0", repr(c0_mg), "--df", repr(df), "--h", repr(H)]
        try:
            subprocess.run(cmd, check=True, timeout=60,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as exc:
            failed.append({"combo_idx": idx, "alpha": alpha, "C0_mg_L": c0_mg,
                           "Df": df, "H_m": H, "error": str(exc)[:200]})
            p.unlink(missing_ok=True)
        if (idx + 1) % 12 == 0 or idx + 1 == len(combos):
            print(" done", idx + 1, "/", len(combos), "sec", round(time.time() - t0, 1),
                  "failed", len(failed), flush=True)

    rows = []
    summaries = []
    for idx, (alpha, c0_mg, df, H) in enumerate(combos):
        p = combo_path(idx)
        if p.exists():
            rows.extend(pd.read_csv(p).to_dict("records"))
        s = summarize_combo(idx, alpha, c0_mg, df, H)
        if s is not None:
            summaries.append(s)
    df_all = pd.DataFrame(rows)
    df_all.to_csv(RES / "pilot_i6_open_pass_scan.csv", index=False, encoding="utf-8")
    tmap = pd.read_csv(ROOT / "results" / "phase6_transit_mapping.csv")
    T2D_min = float(tmap["T_s_meanflux"].min())
    T2D_max = float(tmap["T_s_meanflux"].max())
    df_sum = pd.DataFrame(summaries)
    for target in [0.01, 0.05, 0.10]:
        df_sum[f"f_min_target_{target:.2f}"] = np.where(
            df_sum["max_yield"] >= target, target / df_sum["max_yield"], np.nan)
    df_sum["feasible_0.10"] = df_sum["max_yield"] >= 0.10
    df_sum["accel_min_at_peak"] = T2D_min / df_sum["best_T_eff_s"]
    df_sum["accel_max_at_peak"] = T2D_max / df_sum["best_T_eff_s"]
    df_sum["deposition_number_1um"] = (
        df_sum["v_settle_1um_m_per_s"] * df_sum["best_T_eff_s"] / df_sum["H_m"])
    df_sum.to_csv(RES / "pilot_i6_summary.csv", index=False, encoding="utf-8")
    summary = {
        "status": "pilot_computed_not_natural_calibration",
        "grid": {"alpha": ALPHAS, "C0_mg_L": C0_MG_L, "Df": DFS, "H_m": HS,
                 "t_open_s": [float(T_GRID[0]), float(T_GRID[-1]), len(T_GRID)],
                 "n_bins": N_BINS},
        "T2D_range_s": [T2D_min, T2D_max],
        "n_combos_expected": len(combos),
        "n_combos_completed": int(len(df_sum)),
        "n_scan_points": int(len(df_all)),
        "failed_combos": failed,
        "max_mass_relative_error": float(df_all["mass_relative_error"].max()),
        "n_peak_at_boundary": int(df_sum["peak_at_boundary"].sum()),
        "n_feasible_target_0.10": int(df_sum["feasible_0.10"].sum()),
        "fraction_feasible_target_0.10": float(df_sum["feasible_0.10"].mean()),
        "max_yield_range": [float(df_sum["max_yield"].min()), float(df_sum["max_yield"].max())],
        "f_min_0.10_range_when_feasible": [
            float(df_sum["f_min_target_0.10"].min()),
            float(df_sum["f_min_target_0.10"].max())],
        "accel_min_range_at_peak": [
            float(df_sum["accel_min_at_peak"].min()), float(df_sum["accel_min_at_peak"].max())],
        "runtime_s": time.time() - t0,
    }
    (RES / "pilot_i6_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
