"""Phase 14: empirical CCC-proxy colloid stability beyond classical DLVO.

Anchors a screening logistic attachment-efficiency model to the ambient AuNP
CCC (0.075 M NaNO3, Pamies et al. 2014) and explores silica-stabilization and
temperature factors at natural fluid salinities (Poshan ~0.92 mol/kg; El Hilo
2.76-3.94 mol/kg). Also maps alpha to the Ag-first 130 C transport focusing
window. This is a screening proxy, not a calibrated high-T model.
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
import transport as tr

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

CCC_BASE = 0.075  # M NaNO3, Pamies et al. 2014 ambient
SILICA_FACTORS = [1.0, 10.0, 50.0, 100.0]
TEMP_FACTORS = [0.5, 1.0, 2.0]
P_EXPONENTS = [3.0, 4.0, 6.0]
NATURAL_I = {
    "Poshan_early_max": 0.9195889761837274,
    "ElHilo_low": 2.7624946240662176,
    "ElHilo_high": 3.9358709808864,
}
T_C = 130.0
T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_F = 934.0
RHO_P = 7200.0


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def alpha_ccc(I: float, ccc: float = CCC_BASE, p: float = 4.0,
              silica_factor: float = 1.0, temp_factor: float = 1.0) -> float:
    if I <= 0:
        return 0.0
    ccc_eff = ccc * silica_factor * temp_factor
    if ccc_eff <= 0:
        return 1.0
    x = (ccc_eff / I) ** p
    return float(1.0 / (1.0 + x))


def main():
    t0 = time.time()

    # 1. Proxy validation against qualitative Pamies regimes (ambient).
    val_rows = []
    for I in [0.0, 0.01, 0.02, 0.05, 0.075, 0.1, 0.5, 1.0]:
        val_rows.append({
            "I_M": I, "alpha_p3": alpha_ccc(I, p=3.0),
            "alpha_p4": alpha_ccc(I, p=4.0),
            "alpha_p6": alpha_ccc(I, p=6.0),
        })
    write_csv(RES / "phase14_ccc_proxy_validation.csv", val_rows)

    # 2. Natural salinity scenarios: protection/temperature/p sensitivity.
    scen_rows = []
    for name, I in NATURAL_I.items():
        for prot in SILICA_FACTORS:
            for tf in TEMP_FACTORS:
                a4 = alpha_ccc(I, p=4.0, silica_factor=prot, temp_factor=tf)
                scen_rows.append({
                    "salinity_case": name, "ionic_strength_mol_per_kg": I,
                    "silica_factor": prot, "temp_factor": tf,
                    "p_exp": 4.0, "alpha": a4,
                    "p3_alpha": alpha_ccc(I, p=3.0, silica_factor=prot, temp_factor=tf),
                    "p6_alpha": alpha_ccc(I, p=6.0, silica_factor=prot, temp_factor=tf),
                })
    write_csv(RES / "phase14_natural_scenarios.csv", scen_rows)

    # 3. Transport alpha scan at Ag-first 130 C benchmark.
    t_grid = np.logspace(1.0, 5.0, 21)
    alphas = [1e-5, 1e-4, 1e-3, 1e-2, 0.1, 1.0]
    rows = []
    opt_rows = []
    for alpha in alphas:
        best = None
        for T in t_grid:
            out, _, _, _ = tr.run_transport(
                alpha=alpha, G=100.0, C0=0.01, transit_s=float(T),
                capture_H_m=1e-3, n_bins=64, method="LSODA",
                T=T_K, mu=MU, rho_p=RHO_P, rho_f=RHO_F, r0=5e-9)
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            row = {
                "alpha": alpha, "transit_s": float(T),
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": y,
                "mass_relative_error": out["mass_relative_error"],
            }
            rows.append(row)
            if best is None or y > best["downstream_half_yield"]:
                best = row
        opt_rows.append({
            "alpha": alpha, "best_transit_s": best["transit_s"],
            "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "max_mass_relative_error": max(r["mass_relative_error"] for r in rows if r["alpha"] == alpha),
        })
    write_csv(RES / "phase14_transport_alpha_scan.csv", rows)
    write_csv(RES / "phase14_transport_alpha_optima.csv", opt_rows)

    # Interpolate max yield vs alpha from the scan (monotone log-alpha interpolation).
    a_arr = np.array([r["alpha"] for r in opt_rows], float)
    y_arr = np.array([r["max_yield"] for r in opt_rows], float)
    def interp_y(alpha):
        la = np.log(a_arr)
        return float(np.interp(np.log(np.clip(alpha, a_arr[0], a_arr[-1])), la, y_arr))

    for r in scen_rows:
        r["approx_max_transport_yield"] = interp_y(r["alpha"])
    write_csv(RES / "phase14_natural_scenarios.csv", scen_rows)

    max_yield_row = max(opt_rows, key=lambda r: r["max_yield"])
    min_yield_row = min(opt_rows, key=lambda r: r["max_yield"])
    # Find alpha threshold where max yield crosses 0.30 (linear interpolation on scan)
    cross = None
    for i in range(len(opt_rows) - 1):
        a0, a1 = opt_rows[i]["alpha"], opt_rows[i + 1]["alpha"]
        y0, y1 = opt_rows[i]["max_yield"], opt_rows[i + 1]["max_yield"]
        if (y0 - 0.30) * (y1 - 0.30) <= 0 and y0 != y1:
            cross = a0 + (0.30 - y0) * (a1 - a0) / (y1 - y0)
            break
    # Summary of natural scenarios at temp_factor=1, p=4
    scen_base = [r for r in scen_rows if r["temp_factor"] == 1.0]
    summary = {
        "ccc_base_M_NaNO3": CCC_BASE,
        "proxy_model": "alpha = 1 / (1 + (CCC*silica_factor*temp_factor / I)^p)",
        "proxy_validation": {
            "I_0.02M_alpha_p4": alpha_ccc(0.02, p=4.0),
            "I_0.075M_alpha_p4": alpha_ccc(0.075, p=4.0),
            "I_0.1M_alpha_p4": alpha_ccc(0.1, p=4.0),
            "I_1.0M_alpha_p4": alpha_ccc(1.0, p=4.0),
        },
        "natural_scenarios_temp_factor1_p4": [
            {"salinity_case": r["salinity_case"], "silica_factor": r["silica_factor"],
             "alpha": r["alpha"], "approx_max_transport_yield": r["approx_max_transport_yield"]}
            for r in scen_base
        ],
        "transport_alpha_scan": {
            "max_yield_at_alpha1": max_yield_row["max_yield"],
            "best_transit_alpha1_s": max_yield_row["best_transit_s"],
            "max_yield_at_alpha_min": min_yield_row["max_yield"],
            "alpha_min": min_yield_row["alpha"],
            "alpha_interp_for_yield_0.30": cross,
            "note": "Interpolation uses n_bins=64 Ag-130C transport scans; screening only.",
        },
        "max_mass_relative_error": float(max(
            [r["mass_relative_error"] for r in rows]
            + [r["max_mass_relative_error"] for r in opt_rows])),
        "note": ("Empirical CCC-proxy screening outside classical DLVO validity. "
                 "CCC anchor is ambient AuNP in NaNO3; silica/temperature factors and "
                 "linear alpha interpolation are illustrative, not calibrated."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase14_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2)[:6000])
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
