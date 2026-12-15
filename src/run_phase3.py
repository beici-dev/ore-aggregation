"""Phase 3 screening: DLVO barrier/alpha map versus ionic strength and surface potential."""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import dlvo

RES = ROOT / "results"
RES.mkdir(exist_ok=True)
FIG = ROOT / "figures"


def main():
    base = dlvo.DLVOParams(T=523.15, eps_r=30.0, mu=1.5e-4, a=5e-9, A_H=1e-20)
    I_values = np.logspace(-3, 0, 15)       # 0.001 to 1 M
    psi_values = np.linspace(0, 100, 11)    # mV
    rows = []
    for psi in psi_values:
        for I in I_values:
            p = dlvo.DLVOParams(**{**base.__dict__, "psi_mV": float(psi), "ionic_strength_M": float(I)})
            vmax = dlvo.barrier_kT(p)
            alpha = dlvo.alpha_from_barrier(p)
            rows.append({
                "psi_mV": float(psi),
                "ionic_strength_M": float(I),
                "kappa_inv_nm": dlvo.debye_length_m(p.T, p.eps_r, p.ionic_strength_M) * 1e9,
                "barrier_kT": vmax,
                "alpha": alpha,
            })
    with (RES / "phase3_dlvo_map.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # Selected energy profiles
    profiles = []
    h = np.geomspace(1.5e-10, 2e-7, 250)
    for I, psi in [(0.1, 0.0), (0.1, 40.0), (0.1, 60.0), (0.1, 80.0), (0.001, 80.0)]:
        p = dlvo.DLVOParams(**{**base.__dict__, "psi_mV": psi, "ionic_strength_M": I})
        v = dlvo.total_energy_kT(h, p)
        for hh, vv in zip(h, v):
            profiles.append({"ionic_strength_M": I, "psi_mV": psi, "h_nm": float(hh) * 1e9, "V_kT": float(vv)})
    with (RES / "phase3_energy_profiles.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(profiles[0].keys()))
        w.writeheader()
        w.writerows(profiles)

    alphas = np.array([r["alpha"] for r in rows])
    summary = {
        "n_points": len(rows),
        "alpha_ge_0.1": int((alphas >= 0.1).sum()),
        "alpha_ge_0.01": int((alphas >= 0.01).sum()),
        "max_alpha": float(alphas.max()),
        "min_alpha": float(alphas.min()),
        "note": "Screening DLVO only; parameters illustrative, not calibrated to a specific mineral/fluid.",
    }
    (RES / "phase3_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
