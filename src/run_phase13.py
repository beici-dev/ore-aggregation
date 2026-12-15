"""Phase 13: Ag-first (Poshan-like) benchmark update using Phase 12 constraints.

Updates temperature/viscosity/fluid-density/particle-density to a ~130 C acanthite
(Ag2S) benchmark, checks natural salinities against classical DLVO validity,
and reruns aggregation, 1-D transport, sensitivity and channelized open-pass
bounds. All parameters remain illustrative; no new experimental calibration.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import aggregation as agg
import dlvo
import transport as tr
from scipy.integrate import solve_ivp

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

T_C = 130.0
T_K = T_C + 273.15
RHO_F = 934.0          # kg/m3, approximate water density at 130 C
RHO_P = 7200.0         # kg/m3, approximate solid acanthite density
F2D = 0.07968392076727052
G_MEAN = 100.0


def mu_water(Tk: float) -> float:
    # Common liquid-water correlation, Pa s.
    return 2.414e-5 * 10.0 ** (247.8 / (Tk - 140.0))


def eps_water(Tc: float) -> float:
    # Malmberg-Maryott-type empirical correlation for liquid water (approx.).
    return 87.740 - 0.40008 * Tc + 9.398e-4 * Tc**2 - 1.410e-6 * Tc**3


MU = mu_water(T_K)
EPS_R = eps_water(T_C)


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def transport_robust(**kwargs):
    try:
        out, _, _, _ = tr.run_transport(method="LSODA", **kwargs)
        if out["mass_relative_error"] < 1e-6:
            return out, "LSODA"
    except Exception:
        pass
    out, _, _, _ = tr.run_transport(
        method="Radau", rtol=1e-8, atol=1e-12, max_step=0.02, **kwargs)
    return out, "Radau"


def aggregate_robust(p: agg.ModelParams, t_end: float = 1800.0):
    # BDF and Radau agree; LSODA produced spurious negative states at the extreme
    # 30 mg/L alpha=1 point and is not used here. Remaining mass deficit at that
    # point is upper-bin (r_max) truncation in the fixed-pivot aggregation model.
    model = agg.AggregationModel(p)
    y0 = model.initial()
    best = None
    for method, rtol, atol in [("BDF", 1e-7, 1e-11), ("Radau", 1e-8, 1e-12)]:
        try:
            sol = solve_ivp(model.rhs, (0.0, t_end), y0, method=method,
                            t_eval=[t_end], rtol=rtol, atol=atol)
            if not sol.success or sol.y[:, -1].min() < -1e-6:
                continue
            out = model.summarize(sol.y[:, -1])
            if best is None or out["mass_relative_error"] < best["mass_relative_error"]:
                best = out
        except Exception:
            continue
    if best is None:
        raise RuntimeError("aggregation solve failed")
    return best


def main():
    t0 = time.time()

    # ------------------------------------------------ salinity / DLVO validity
    with (RES / "phase12_parameter_table.csv").open(encoding="utf-8") as f:
        p12 = list(csv.DictReader(f))
    def wt_to_molality(wt):
        return (wt / 58.44) * 1000.0 / (100.0 - wt)
    sal_rows = []
    for name, wt, note in [
        ("Poshan_early_max", 5.1, "Poshan early stage salinity upper bound"),
        ("ElHilo_13.9", 13.9, "El Hilo fluid inclusion lower salinity"),
        ("ElHilo_18.7", 18.7, "El Hilo fluid inclusion upper salinity"),
        ("au2025_14", 14.0, "El Hilo 2025 sample lower salinity"),
        ("au2025_19", 19.0, "El Hilo 2025 sample upper salinity"),
    ]:
        m = wt_to_molality(wt)
        sal_rows.append({
            "case": name, "salinity_wt_percent_NaCl_equiv": wt,
            "approx_mol_per_kg_water": m, "dlvo_validity_M": 0.2,
            "ratio_to_dlvo_bound": m / 0.2,
            "outside_classical_DLVO": int(m > 0.2), "note": note,
        })
    write_csv(RES / "phase13_salinity_validity.csv", sal_rows)

    # DLVO at 130 C with updated water properties; flag I > 0.2 M invalid.
    dlvo_rows = []
    for psi in [0.0, 20.0, 40.0, 60.0, 80.0]:
        for I in [0.001, 0.01, 0.05, 0.1, 0.2, 0.61054, 0.92, 2.76, 3.94]:
            p = dlvo.DLVOParams(T=T_K, eps_r=EPS_R, mu=MU, a=5e-9,
                                A_H=1e-20, psi_mV=psi, ionic_strength_M=I)
            dlvo_rows.append({
                "T_C": T_C, "eps_r": EPS_R, "mu_Pa_s": MU, "a_nm": 5.0,
                "psi_mV": psi, "ionic_strength_M": I,
                "valid_classical_DLVO": int(I <= 0.2),
                "barrier_kT": dlvo.barrier_kT(p),
                "alpha": dlvo.alpha_from_barrier(p),
            })
    write_csv(RES / "phase13_dlvo_130C.csv", dlvo_rows)

    # ------------------------------------------------ aggregation at 130 C
    agg_rows = []
    c0_mg_values = [0.001, 0.01, 0.1, 1.0, 10.0, 30.0]
    for c0_mg in c0_mg_values:
        for alpha in [0.01, 0.1, 0.3, 1.0]:
            p = agg.ModelParams(alpha=alpha, G=100.0, C0=c0_mg / 1000.0, n_bins=48,
                                T=T_K, mu=MU, rho_p=RHO_P, rho_f=RHO_F, r0=5e-9)
            out = aggregate_robust(p, t_end=1800.0)
            agg_rows.append({
                "C0_mg_L": c0_mg, "alpha": alpha, "G": 100.0, "t_end_s": 1800.0,
                "mass_fraction_gt1um": out["mass_fraction_gt1um"],
                "mass_fraction_gt10um": out["mass_fraction_gt10um"],
                "median_mass_radius_um": out["median_mass_radius_um"],
                "mass_weighted_settling_m_per_s": out["mass_weighted_settling_m_per_s"],
                "mass_relative_error": out["mass_relative_error"],
            })
    write_csv(RES / "phase13_aggregation_ag.csv", agg_rows)
    print("aggregation done", flush=True)

    # ------------------------------------------------ transport baseline scan
    t_grid = np.logspace(1.0, 5.0, 21)
    base_kw = dict(alpha=1.0, G=100.0, C0=0.01, capture_H_m=1e-3,
                   n_bins=96, T=T_K, mu=MU, rho_p=RHO_P, rho_f=RHO_F, r0=5e-9)
    scan_rows = []
    solvers = []
    max_err = 0.0
    for T in t_grid:
        out, solver = transport_robust(transit_s=float(T), **base_kw)
        solvers.append(solver)
        max_err = max(max_err, out["mass_relative_error"])
        ret = out["retained_fraction"]
        share = out["downstream_half_fraction_of_deposit"]
        eq = out["equivalent_first_order_downstream_fraction"]
        adv = share - eq if eq == eq else float("nan")
        scan_rows.append({
            "case": "baseline_Ag_130C", "transit_s": float(T),
            "retained_fraction": ret,
            "downstream_half_fraction_of_deposit": share,
            "downstream_half_yield": ret * share,
            "downstream_localization_advantage": adv,
            "outlet_median_radius_um": out["outlet_median_radius_um"],
            "mass_relative_error": out["mass_relative_error"],
            "solver": solver,
        })
    write_csv(RES / "phase13_transport_ag_scan.csv", scan_rows)
    best_scan = max(scan_rows, key=lambda r: r["downstream_half_yield"])
    best_adv = max(
        [r for r in scan_rows if r["downstream_localization_advantage"] == r["downstream_localization_advantage"]],
        key=lambda r: r["downstream_localization_advantage"])
    print("baseline transport done", best_scan["transit_s"], best_scan["downstream_half_yield"], flush=True)

    # ------------------------------------------------ transport sensitivity cases
    cases = [
        ("baseline", dict()),
        ("C0_1mgL", dict(C0=1e-3)),
        ("C0_30mgL", dict(C0=3e-2)),
        ("r0_15nm", dict(r0=15e-9)),
        ("r0_25nm", dict(r0=25e-9)),
        ("rho_p_3500", dict(rho_p=3500.0)),
    ]
    sens_rows = []
    sens_best = []
    for name, over in cases:
        kw = dict(base_kw)
        kw.update(over)
        kw["n_bins"] = 64
        best = None
        case_err = 0.0
        for T in t_grid:
            out, solver = transport_robust(transit_s=float(T), **kw)
            case_err = max(case_err, out["mass_relative_error"])
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            row = {
                "case": name, "transit_s": float(T),
                "C0_mg_L": kw["C0"] * 1000.0, "r0_nm": kw["r0"] * 1e9,
                "rho_p": kw["rho_p"], "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": y,
                "outlet_median_radius_um": out["outlet_median_radius_um"],
                "mass_relative_error": out["mass_relative_error"],
            }
            sens_rows.append(row)
            if best is None or y > best["downstream_half_yield"]:
                best = row
        sens_best.append({
            "case": name, "C0_mg_L": kw["C0"] * 1000.0, "r0_nm": kw["r0"] * 1e9,
            "rho_p": kw["rho_p"], "best_transit_s": best["transit_s"],
            "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "max_mass_relative_error": case_err,
        })
    write_csv(RES / "phase13_transport_sensitivity.csv", sens_rows)
    write_csv(RES / "phase13_transport_sensitivity_optima.csv", sens_best)
    print("sensitivity done", flush=True)

    # ------------------------------------------------ channelized open-pass (Ag params)
    with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
        tmap = list(csv.DictReader(f))
    T2D = [float(r["T_s_meanflux"]) for r in tmap]
    T2D_lo, T2D_hi = min(T2D), max(T2D)
    open_rows = []
    open_best = []
    t_open_grid = np.logspace(1.0, 5.0, 31)
    for alpha in [0.1, 0.3, 1.0]:
        best = None
        for t_open in t_open_grid:
            out, solver = transport_robust(
                alpha=alpha, G=G_MEAN / F2D, C0=0.01, transit_s=float(t_open),
                capture_H_m=1e-3, n_bins=96, T=T_K, mu=MU,
                rho_p=RHO_P, rho_f=RHO_F, r0=5e-9)
            ret = out["retained_fraction"]
            share = out["downstream_half_fraction_of_deposit"]
            y = ret * share
            row = {
                "alpha": alpha, "t_open_s": float(t_open), "T_eff_s": float(t_open) / F2D,
                "retained_fraction": ret,
                "downstream_half_fraction_of_deposit": share,
                "downstream_half_yield": y,
                "mass_relative_error": out["mass_relative_error"],
                "solver": solver,
            }
            open_rows.append(row)
            if best is None or y > best["downstream_half_yield"]:
                best = row
        open_best.append({
            "alpha": alpha, "best_t_open_s": best["t_open_s"],
            "best_T_eff_s": best["T_eff_s"], "max_yield": best["downstream_half_yield"],
            "retained_fraction": best["retained_fraction"],
            "downstream_half_fraction_of_deposit": best["downstream_half_fraction_of_deposit"],
            "acceleration_min": T2D_lo / best["T_eff_s"],
            "acceleration_max": T2D_hi / best["T_eff_s"],
        })
    write_csv(RES / "phase13_open_pass_ag.csv", open_rows)
    write_csv(RES / "phase13_open_pass_ag_optima.csv", open_best)

    # Summary numbers
    base_agg_10 = next(r for r in agg_rows if r["C0_mg_L"] == 10.0 and r["alpha"] == 1.0)
    base_agg_30 = next(r for r in agg_rows if r["C0_mg_L"] == 30.0 and r["alpha"] == 1.0)
    open_a1 = next(r for r in open_best if r["alpha"] == 1.0)
    dlvo_sel = {}
    for psi in [40.0, 60.0, 80.0]:
        row = next(r for r in dlvo_rows if r["psi_mV"] == psi and abs(r["ionic_strength_M"] - 0.1) < 1e-12)
        dlvo_sel[str(psi)] = row["alpha"]
    summary = {
        "benchmark": {
            "T_C": T_C, "T_K": T_K, "mu_Pa_s": MU, "eps_r": EPS_R,
            "rho_f_kg_m3": RHO_F, "rho_p_kg_m3": RHO_P, "r0_nm": 5.0,
            "note": "Illustrative Poshan-like Ag2S benchmark; water properties from correlations, acanthite density approximate; not calibrated."
        },
        "salinity_validity": {
            "dlvo_upper_M": 0.2,
            "poshan_early_max_wt_percent": 5.1,
            "poshan_early_mol_per_kg": wt_to_molality(5.1),
            "elhilo_13.9_mol_per_kg": wt_to_molality(13.9),
            "elhilo_18.7_mol_per_kg": wt_to_molality(18.7),
            "all_natural_salinities_outside_classical_DLVO": True,
        },
        "aggregation_10mgL": {
            "gt1um_alpha1": base_agg_10["mass_fraction_gt1um"],
            "median_um_alpha1": base_agg_10["median_mass_radius_um"],
        },
        "aggregation_30mgL": {
            "gt1um_alpha1": base_agg_30["mass_fraction_gt1um"],
            "median_um_alpha1": base_agg_30["median_mass_radius_um"],
        },
        "transport_baseline": {
            "max_yield": best_scan["downstream_half_yield"],
            "best_transit_s": best_scan["transit_s"],
            "retained_fraction": best_scan["retained_fraction"],
            "downstream_half_fraction_of_deposit": best_scan["downstream_half_fraction_of_deposit"],
            "max_localization_advantage": best_adv["downstream_localization_advantage"],
            "max_localization_advantage_transit_s": best_adv["transit_s"],
            "max_mass_relative_error": max_err,
            "radau_fallbacks": sum(1 for s in solvers if s != "LSODA"),
        },
        "transport_sensitivity": {
            "max_yield_min": float(min(r["max_yield"] for r in sens_best)),
            "max_yield_max": float(max(r["max_yield"] for r in sens_best)),
            "best_transit_min_s": float(min(r["best_transit_s"] for r in sens_best)),
            "best_transit_max_s": float(max(r["best_transit_s"] for r in sens_best)),
            "optima": sens_best,
        },
        "open_pass_ag": {
            "alpha1_max_yield": open_a1["max_yield"],
            "alpha1_best_T_eff_s": open_a1["best_T_eff_s"],
            "alpha1_best_t_open_s": open_a1["best_t_open_s"],
            "alpha1_acceleration_min": open_a1["acceleration_min"],
            "alpha1_acceleration_max": open_a1["acceleration_max"],
            "all_alpha_optima": open_best,
        },
        "dlvo_130C_alpha_at_0.1M": dlvo_sel,
        "max_mass_relative_error_all": float(max(
            [r["mass_relative_error"] for r in agg_rows]
            + [r["mass_relative_error"] for r in scan_rows]
            + [r["mass_relative_error"] for r in sens_rows]
            + [r["mass_relative_error"] for r in open_rows])),
        "note": "Post-v0.7 Phase 13 benchmark update; exploratory, not calibrated, no new experimental data.",
        "runtime_s": time.time() - t0,
    }
    (RES / "phase13_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2)[:5000])
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
