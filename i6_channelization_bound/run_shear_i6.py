"""Round 3: shear-rate and path-length extension of the I6 pilot.

Reuses the Phase 17 1-D plug-flow transport model with a factorial subset:

  G (open-phase shear) = 0.1, 1, 10, 100, 1255.29 (baseline), 10000 s^-1
  alpha                = 2.26e-4, 0.0705, 1.0
  Df                   = 2.0, 3.0
  (C0, H) pairs        = (10 mg/L, 1 mm)  baseline
                         (1 mg/L, 10 mm)   same Pi_H as baseline
                         (10 mg/L, 10 mm)  10x Pi_H

This is still an exploratory, uncalibrated numerical scan. Each combo is run in
an isolated subprocess with a wall-clock timeout because LSODA can enter a
convergence-failure loop for some stiff parameter points.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import pathlib
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
COMBOS = RES / "shear_combos"
RES.mkdir(parents=True, exist_ok=True)
COMBOS.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
import transport as tr  # noqa: E402

T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_P = 7200.0
RHO_F = 934.0
F2D = 0.07968392076727052
G_BASE = 100.0 / F2D
G_LIST = [0.1, 1.0, 10.0, 100.0, G_BASE, 10000.0]
ALPHAS = [2.26e-4, 0.0705, 1.0]
DFS = [2.0, 3.0]
PAIRS = [
    (10.0, 1e-3),   # baseline
    (1.0, 1e-2),    # same Pi_H as baseline (nominal alpha*C0*H equal)
    (10.0, 1e-2),   # 10x Pi_H
]
T_GRID = np.logspace(1.0, 7.0, 29)
N_BINS = 64


def combo_list():
    combos = []
    for G in G_LIST:
        for alpha in ALPHAS:
            for df in DFS:
                for c0, h in PAIRS:
                    combos.append((G, alpha, c0, h, df))
    return combos


def combo_path(idx: int) -> pathlib.Path:
    return COMBOS / f"shear_combo_{idx:03d}.csv"


def run_combo(idx: int, G: float, alpha: float, c0: float, h: float, df: float,
              solver: str = "LSODA") -> None:
    rows = []
    for t in T_GRID:
        kwargs = dict(alpha=alpha, G=G, C0=c0 / 1000.0, transit_s=float(t),
                      capture_H_m=h, n_bins=N_BINS, T=T_K, mu=MU,
                      rho_p=RHO_P, rho_f=RHO_F, r0=5e-9,
                      fractal_dimension=df, method=solver)
        if solver == "BDF":
            # Tight BDF with a small max_step becomes very slow for the most
            # stiff high-G point; rtol=1e-6/atol=1e-10 is validated against
            # tight runs at the peak (yield agreement ~1e-6, mass error <1e-4).
            kwargs.update(rtol=1e-6, atol=1e-10)
        out, _, _, _ = tr.run_transport(**kwargs)
        ret = out["retained_fraction"]
        share = out["downstream_half_fraction_of_deposit"]
        rows.append({
            "G_s-1": G, "alpha": alpha, "C0_mg_L": c0, "H_m": h, "Df": df,
            "t_open_s": float(t),
            "retained_fraction": ret,
            "downstream_half_fraction_of_deposit": share,
            "downstream_half_yield": ret * share,
            "mass_relative_error": out["mass_relative_error"],
            "solver": solver,
        })
    pd.DataFrame(rows).to_csv(combo_path(idx), index=False, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--idx", type=int)
    parser.add_argument("--g", type=float)
    parser.add_argument("--alpha", type=float)
    parser.add_argument("--c0", type=float)
    parser.add_argument("--h", type=float)
    parser.add_argument("--df", type=float)
    parser.add_argument("--solver", default="LSODA")
    args = parser.parse_args()
    if args.worker:
        run_combo(args.idx, args.g, args.alpha, args.c0, args.h, args.df,
                  args.solver)
        return

    t0 = time.time()
    combos = combo_list()
    print("combos", len(combos), "t points", len(T_GRID), "n_bins", N_BINS,
          flush=True)
    todo = []
    for idx, combo in enumerate(combos):
        p = combo_path(idx)
        if p.exists() and len(pd.read_csv(p)) == len(T_GRID):
            continue
        todo.append((idx, combo))
    print("to run", len(todo), flush=True)

    def launch(job):
        idx, (G, alpha, c0, h, df) = job
        cmd = [sys.executable, str(pathlib.Path(__file__).resolve()),
               "--worker", "--idx", str(idx), "--g", repr(G),
               "--alpha", repr(alpha), "--c0", repr(c0), "--h", repr(h),
               "--df", repr(df)]
        try:
            subprocess.run(cmd, check=True, timeout=90,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return idx, None
        except Exception as exc:
            combo_path(idx).unlink(missing_ok=True)
            return idx, str(exc)[:200]

    failed = []
    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for idx, err in ex.map(launch, todo):
            done += 1
            if err:
                failed.append({"idx": idx, "error": err})
            if done % 12 == 0 or done == len(todo):
                print(" done", done, "/", len(todo), "sec",
                      round(time.time() - t0, 1), "failed", len(failed),
                      flush=True)

    # BDF fallback for any failed combo
    for item in list(failed):
        idx = item["idx"]
        G, alpha, c0, h, df = combos[idx]
        cmd = [sys.executable, str(pathlib.Path(__file__).resolve()),
               "--worker", "--idx", str(idx), "--g", repr(G),
               "--alpha", repr(alpha), "--c0", repr(c0), "--h", repr(h),
               "--df", repr(df), "--solver", "BDF"]
        try:
            subprocess.run(cmd, check=True, timeout=420,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            failed.remove(item)
            print(" BDF fallback ok", idx, flush=True)
        except Exception as exc:
            band = {"idx": idx, "error": "BDF fallback: " + str(exc)[:160]}
            item.update(band)

    done_files = [idx for idx in range(len(combos))
                  if combo_path(idx).exists() and
                  len(pd.read_csv(combo_path(idx))) == len(T_GRID)]
    summary = {
        "status": "exploratory_shear_scan_not_natural_calibration",
        "n_combos_expected": len(combos),
        "n_combos_completed": len(done_files),
        "n_points_per_combo": len(T_GRID),
        "total_points": int(len(T_GRID) * len(done_files)),
        "G_values_s-1": G_LIST,
        "alphas": ALPHAS,
        "Df_values": DFS,
        "C0_H_pairs": [{"C0_mg_L": c, "H_m": h} for c, h in PAIRS],
        "failed": failed,
        "runtime_s": time.time() - t0,
    }
    (RES / "pilot_i6_shear_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
