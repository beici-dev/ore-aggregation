"""Phase 4: DLVO-coupled transport viability map.

For each (ionic strength, surface potential), compute alpha from the Phase 3 DLVO
screen, then run the Phase 2 plug-flow transport at a selected transit time and
record retention + downstream focusing metrics.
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
import dlvo
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)


def main():
    t0 = time.time()
    base = dlvo.DLVOParams(T=523.15, eps_r=30.0, mu=1.5e-4, a=5e-9, A_H=1e-20)
    I_values = np.logspace(-3, 0, 9)
    psi_values = np.linspace(0, 100, 11)
    T_TRANSIT = 561.7740362082047  # s, phase-2 downstream-yield maximum for alpha=1
    C0 = 1e-2  # 10 mg/L
    rows = []
    for psi in psi_values:
        for I in I_values:
            p = dlvo.DLVOParams(**{**base.__dict__, "psi_mV": float(psi), "ionic_strength_M": float(I)})
            alpha = dlvo.alpha_from_barrier(p)
            out, _, _, _ = tr.run_transport(alpha=alpha, G=100.0, C0=C0,
                                            transit_s=T_TRANSIT, capture_H_m=1e-3)
            rows.append({
                "psi_mV": float(psi),
                "ionic_strength_M": float(I),
                "kappa_inv_nm": dlvo.debye_length_m(p.T, p.eps_r, float(I)) * 1e9,
                "barrier_kT": dlvo.barrier_kT(p),
                "alpha": alpha,
                "transit_s": T_TRANSIT,
                "retained_fraction": out["retained_fraction"],
                "downstream_half_fraction_of_deposit": out["downstream_half_fraction_of_deposit"],
                "downstream_half_yield": out["retained_fraction"] * out["downstream_half_fraction_of_deposit"],
                "equivalent_first_order_downstream_fraction": out["equivalent_first_order_downstream_fraction"],
                "mass_relative_error": out["mass_relative_error"],
            })
        print(f"psi={psi:g} mV done", flush=True)
    with (RES / "phase4_viability_map.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    yields = np.array([r["downstream_half_yield"] for r in rows])
    ret = np.array([r["retained_fraction"] for r in rows])
    max_row = max(rows, key=lambda r: r["downstream_half_yield"])
    summary = {
        "n_points": len(rows),
        "transit_s": T_TRANSIT,
        "C0_mg_L": 10.0,
        "max_downstream_half_yield": max_row["downstream_half_yield"],
        "max_downstream_half_yield_at": {
            "psi_mV": max_row["psi_mV"], "ionic_strength_M": max_row["ionic_strength_M"],
            "alpha": max_row["alpha"], "retained_fraction": max_row["retained_fraction"],
        },
        "points_downstream_yield_gt_0.1": int((yields > 0.1).sum()),
        "points_downstream_yield_gt_0.01": int((yields > 0.01).sum()),
        "points_retention_gt_0.5": int((ret > 0.5).sum()),
        "max_mass_relative_error": float(max(r["mass_relative_error"] for r in rows)),
        "note": "Phase 4 DLVO-coupled screening; no site/experimental calibration.",
    }
    (RES / "phase4_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
