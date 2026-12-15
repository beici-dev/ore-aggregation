"""Phase 2 exploratory 1D plug-flow aggregation + settling deposition sweeps."""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_GRID = np.logspace(1, np.log10(86400.0), 10)  # 10 s to 1 day transit time
ALPHAS = [0.01, 0.1, 0.3, 1.0]
GS = [0.01, 1.0, 100.0]
C0 = 1e-2  # kg/m3 = 10 mg/L
H = 1e-3   # 1 mm effective capture height


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    t0 = time.time()
    grid = []
    for alpha in ALPHAS:
        for T in T_GRID:
            out, _, _, _ = tr.run_transport(alpha=alpha, G=100.0, C0=C0, transit_s=float(T), capture_H_m=H)
            grid.append(out)
        print(f"alpha={alpha} done", flush=True)
    write_csv(RES / "phase2_transport_grid.csv", grid)

    g_grid = []
    for G in GS:
        for T in T_GRID:
            out, _, _, _ = tr.run_transport(alpha=1.0, G=G, C0=C0, transit_s=float(T), capture_H_m=H)
            g_grid.append(out)
    write_csv(RES / "phase2_shear_sweep.csv", g_grid)

    # Representative profiles for figure and report.
    profiles = []
    reps = [(1.0, 100.0, 60.0), (1.0, 100.0, 300.0), (1.0, 100.0, 1800.0), (0.1, 100.0, 300.0)]
    for alpha, G, T in reps:
        out, xis, states, model = tr.run_transport(alpha=alpha, G=G, C0=C0, transit_s=T, capture_H_m=H)
        for i, xi in enumerate(xis):
            w = np.maximum(states[:-1, i], 0.0)
            y = w / model.r_mass
            s = model.model.summarize(y)
            profiles.append({
                "label": f"alpha={alpha:g}, G={G:g}, T={T:g}s",
                "alpha": alpha, "G": G, "transit_s": T, "xi": float(xi),
                "flow_mass_fraction": float(w.sum()),
                "deposited_fraction": float(states[-1, i]),
                "median_mass_radius_um": s["median_mass_radius_um"],
                "mass_fraction_gt1um": s["mass_fraction_gt1um"],
            })
    write_csv(RES / "phase2_profiles.csv", profiles)

    max_err = max(float(r["mass_relative_error"]) for r in grid + g_grid)
    for r in grid:
        r["downstream_half_yield"] = r["retained_fraction"] * r["downstream_half_fraction_of_deposit"]
        r["downstream_localization_advantage"] = (
            r["downstream_half_fraction_of_deposit"] - r["equivalent_first_order_downstream_fraction"]
            if r["equivalent_first_order_downstream_fraction"] == r["equivalent_first_order_downstream_fraction"]
            else float("nan")
        )
    write_csv(RES / "phase2_transport_grid.csv", grid)
    max_yield = max(grid, key=lambda r: r["downstream_half_yield"])
    adv_rows = [r for r in grid if r["downstream_localization_advantage"] == r["downstream_localization_advantage"]]
    max_adv = max(adv_rows, key=lambda r: r["downstream_localization_advantage"])
    shear_groups = {}
    for r in g_grid:
        shear_groups.setdefault(r["transit_s"], []).append(r["retained_fraction"])
    max_shear_diff = max(max(v) - min(v) for v in shear_groups.values())
    summary = {
        "n_grid": len(grid),
        "n_shear_grid": len(g_grid),
        "max_mass_relative_error": max_err,
        "transit_s_range": [float(T_GRID[0]), float(T_GRID[-1])],
        "C0_mg_L": C0 * 1000.0,
        "capture_H_m": H,
        "max_downstream_half_yield": {
            "value": max_yield["downstream_half_yield"],
            "alpha": max_yield["alpha"],
            "G": max_yield["G"],
            "transit_s": max_yield["transit_s"],
            "retained_fraction": max_yield["retained_fraction"],
        },
        "max_downstream_localization_advantage": {
            "value": max_adv["downstream_localization_advantage"],
            "alpha": max_adv["alpha"],
            "G": max_adv["G"],
            "transit_s": max_adv["transit_s"],
            "retained_fraction": max_adv["retained_fraction"],
        },
        "max_shear_effect_on_retention": max_shear_diff,
    }
    (RES / "phase2_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
