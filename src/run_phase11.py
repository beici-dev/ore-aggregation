"""Phase 11: verified web-evidence update and DLVO/fault-valve consistency checks.

Extends Phase 10 with three web-verified sources (saved excerpts in
literature/web_evidence_excerpts.json):
  - Liu et al. 2019 experimental colloidal Au stability (up to ~95 ppm).
  - Barton 2019 pressure-temperature DLVO constraints for Au/silica colloids.
  - Bhuyan & Panigrahi 2026 2-D poroelastic fault-valve model cycles.

Also audits the Phase 3 DLVO grid against Barton's 0.2 M NaCl applicability
bound and compares fault-valve cycle scales with the Phase 6 illustrative model.
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RES.mkdir(exist_ok=True)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def main():
    t0 = time.time()
    sources = json.loads((ROOT / "literature" / "web_evidence_excerpts.json").read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in sources}

    curated = [
        # Liu 2019
        dict(source="liu2019", category="T_and_stability",
             quote="The citrate-based colloidal gold solutions, with or without colloidal silica in the solution, are only stable up to 225 °C.",
             value_min=None, value_max=225.0, value_unit="degC",
             implication="Citrate-stabilized Au colloids are not stable above 225 C."),
        dict(source="liu2019", category="T_and_stability",
             quote="the gold colloids in Na 2S solutions are not stable upon heating to 150 °C, but stable up to 300 °C when 0.5–1.5 wt% of colloidal silica is present in the solution.",
             value_min=None, value_max=300.0, value_unit="degC",
             implication="Sulfide Au colloids require silica stabilization to persist to ~300 C."),
        dict(source="liu2019", category="T_and_stability",
             quote="The colloidal gold particles started to aggregate and deposit from the solution with the aggregation and growth of silica particles at 350 °C.",
             value_min=350.0, value_max=None, value_unit="degC",
             implication="Aggregation/deposition observed with silica growth at 350 C."),
        dict(source="liu2019", category="colloidal_Au_concentration",
             quote="The concentrations of gold as colloids in the solutions are up to 0.5 mmol (∼95 ppm), more than three orders of magnitude higher than gold solubility as aqueous complexes",
             value_min=None, value_max=95.0, value_unit="mg_per_L_Au_ppm",
             implication="Far-from-equilibrium colloidal Au up to ~95 ppm is experimentally reported; C0=10 mg/L is within this experimental range, unlike black-smoker total Au."),
        dict(source="liu2019", category="silica_stabilization",
             quote="stable up to 300 °C when 0.5–1.5 wt% of colloidal silica is present in the solution.",
             value_min=0.5, value_max=1.5, value_unit="wt_percent_silica",
             implication="Silica colloids are a required stabilizer in this experimental sulfide system."),
        # Barton 2019
        dict(source="barton2019", category="DLVO_range",
             quote="Stability was calculated for aqueous NaCl concentrations from 0 to 0.2 M, the probable upper limit for the applicability of DLVO theory (Butt and others, 2005).",
             value_min=0.0, value_max=0.2, value_unit="mol_per_L_NaCl",
             implication="Classical DLVO used to 0.2 M NaCl; Phase 3 grid up to 1 M exceeds this applicability range."),
        dict(source="barton2019", category="salinity_context",
             quote="Geological waters are extremely saline by the standards of colloid science: a “dilute” hydrothermal fluid is 0.5 M NaCl equivalent, whereas a monovalent electrolyte of 0.1 M is considered a concentrated solution in most of the colloid literature.",
             value_min=None, value_max=None, value_unit="0.5_M_dilute_qualitative",
             implication="Typical dilute hydrothermal fluids (0.5 M) lie above the classical DLVO validity bound."),
        dict(source="barton2019", category="T_salinity_stability",
             quote="Frondel established that gold is stable as a colloid in solutions up to 0.075 M at high T (between 150 and 250 °C).",
             value_min=0.075, value_max=0.075, value_unit="mol_per_L_NaCl",
             implication="Early experiments report gold colloid stability only up to 0.075 M at 150-250 C."),
        dict(source="barton2019", category="silica_stabilization",
             quote="coexisting silica colloids stabilize colloidal gold with respect to both T and salinity.",
             value_min=None, value_max=None, value_unit="qualitative",
             implication="Silica colloids stabilize Au colloids against temperature and salinity; non-DLVO/steric effects likely."),
        dict(source="barton2019", category="model_upper_bound",
             quote="Thus, the Eelec calculated for each species represents its maximum possible stability at the P and T of interest.",
             value_min=None, value_max=None, value_unit="qualitative",
             implication="Because surface potential T-dependence was unknown, Barton's DLVO result is an upper bound on electrostatic stability."),
        dict(source="barton2019", category="Au_concentration_context",
             quote="the typical concentration of Au in most ore-forming fluids below 350 °C is estimated around 1 ppm (Hayashi and Ohmoto, 1991), although the actual solubility of Au can be much higher (> 100 ppm with excess HS; Seward, 1973).",
             value_min=1.0, value_max=100.0, value_unit="ppm_Au",
             implication="Literature estimates span ~1 ppm to >100 ppm; black-smoker total Au (0.0003-0.001 mg/L) is far below these."),
        # Bhuyan & Panigrahi 2026
        dict(source="bhuyan2026", category="fault_valve_period",
             quote="Yellow markers denote rupture events at 58.3, 62.2, 75.4, 92.3, and 147.6 year.",
             value_min=58.3, value_max=147.6, value_unit="yr",
             implication="Five-cycle 2-D poroelastic fault-valve model gives rupture intervals 58.3-147.6 yr (model-dependent)."),
        dict(source="bhuyan2026", category="fault_valve_period",
             quote="extending the time to rupture from ~ 58 to ~ 148 years.",
             value_min=58.0, value_max=148.0, value_unit="yr",
             implication="Progressive sealing lengthens rupture time across cycles in their model."),
        dict(source="bhuyan2026", category="fault_geometry_permeability",
             quote="The host rock, assumed to be a mid-crustal crystalline rock, is assigned low porosity (~ 1%) and permeability (10−22 m2), while the fault zone is modelled with a permeability enhancement factor of 10⁷",
             value_min=None, value_max=None, value_unit="qualitative_model_params",
             implication="Host k=1e-22 m2 and fault enhancement 1e7 differ from Phase 6 base (host 1e-18, enhancement 1e3)."),
        dict(source="bhuyan2026", category="fault_valve_sustainability",
             quote="Continued sealing under the same conditions would halt the MSP cycle, as fluid pressure would no longer surpass the reactivation threshold.",
             value_min=None, value_max=None, value_unit="qualitative",
             implication="Their model warns that repetitive fault-valve cycling may not be self-sustaining without extra fluid/heat/stress."),
    ]

    # Quote verification against saved source excerpts.
    rows = []
    mismatches = []
    for r in curated:
        src = by_id[r["source"]]
        all_text = norm(" ".join(src["excerpts"]))
        # normalize ligatures that may differ from extracted PDF text
        def canon(x):
            return (norm(x).replace("ﬂ", "fl").replace("ﬁ", "fi")
                    .replace("–", "-").replace("—", "-"))
        if canon(r["quote"]) not in canon(all_text):
            mismatches.append((r["source"], r["quote"]))
            continue
        rows.append({
            "source_id": r["source"], "doi": src["doi"], "title": src["title"],
            "year": src["year"], "category": r["category"],
            "quoted_sentence": r["quote"], "value_min": r["value_min"],
            "value_max": r["value_max"], "value_unit": r["value_unit"],
            "implication": r["implication"],
        })
    with (RES / "phase11_web_evidence.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # DLVO grid audit against 0.2 M applicability bound.
    with (RES / "phase3_dlvo_map.csv").open(encoding="utf-8") as f:
        dlvo = list(csv.DictReader(f))
    I_vals = sorted(set(float(r["ionic_strength_M"]) for r in dlvo))
    n_I_gt_02 = sum(1 for I in I_vals if I > 0.2)
    frac_points_gt_02 = sum(1 for r in dlvo if float(r["ionic_strength_M"]) > 0.2) / len(dlvo)
    nearest_01 = min(I_vals, key=lambda x: abs(x - 0.1))
    nearest_05 = min(I_vals, key=lambda x: abs(x - 0.5))

    def alpha_at_I(I_value):
        return {round(float(r["psi_mV"]), 1): float(r["alpha"])
                for r in dlvo if abs(float(r["ionic_strength_M"]) - I_value) < 1e-12
                and round(float(r["psi_mV"]), 1) in (40.0, 60.0, 80.0)}

    alpha_at_01 = alpha_at_I(nearest_01)
    alpha_at_05 = alpha_at_I(nearest_05)
    dlvo_rows = []
    for psi in (40.0, 60.0, 80.0):
        dlvo_rows.append({
            "psi_mV": psi,
            "I_nearest_0.1M": nearest_01,
            "alpha_nearest_0.1M": alpha_at_01.get(psi),
            "I_nearest_0.5M": nearest_05,
            "alpha_nearest_0.5M": alpha_at_05.get(psi),
            "delta_alpha_nearest_0.1_to_0.5M": (
                alpha_at_05[psi] - alpha_at_01[psi]
                if psi in alpha_at_01 and psi in alpha_at_05 else None),
        })
    with (RES / "phase11_dlvo_validity_check.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dlvo_rows[0].keys()))
        w.writeheader()
        w.writerows(dlvo_rows)

    # Fault-valve model scale comparison.
    p6 = json.loads((RES / "phase6_darcy_summary.json").read_text(encoding="utf-8"))
    p6_period = float(p6["period_mean_yr"])
    p6_open = float(p6["open_dur_mean_yr"])
    b_min, b_max = 58.3, 147.6
    comparison = {
        "our_phase6_period_yr": p6_period,
        "our_phase6_open_dur_yr": p6_open,
        "bhuyan2026_rupture_min_yr": b_min,
        "bhuyan2026_rupture_max_yr": b_max,
        "period_ratio_our_to_their_min": p6_period / b_max,
        "period_ratio_our_to_their_max": p6_period / b_min,
        "note": ("Order-of-magnitude model comparison only: geometries, boundary conditions and "
                 "permeabilities differ; neither is a natural recurrence measurement."),
    }
    summary = {
        "n_web_sources": len(sources),
        "n_curated_web_rows": len(rows),
        "n_quote_mismatches": len(mismatches),
        "quote_mismatches": mismatches,
        "sources": [{"id": s["id"], "doi": s["doi"], "url": s["url"],
                     "retrieved_date": s["retrieved_date"],
                     "source_type": s["source_type"]} for s in sources],
        "colloidal_Au_experimental_max_mg_per_L": 95.0,
        "our_C0_baseline_mg_per_L": 10.0,
        "ratio_Au95_to_baseline": 95.0 / 10.0,
        "dlvo_validity": {
            "barton_upper_NaCl_M": 0.2,
            "n_ionic_strength_levels_phase3": len(I_vals),
            "n_levels_gt_0.2M": n_I_gt_02,
            "fraction_points_gt_0.2M": frac_points_gt_02,
            "nearest_phase3_I_to_0.1M": nearest_01,
            "nearest_phase3_I_to_0.5M": nearest_05,
            "alpha_deltas_nearest_0.1_to_0.5M": {
                str(k): v for k, v in
                {psi: (alpha_at_05.get(psi, float("nan")) - alpha_at_01.get(psi, float("nan")))
                 for psi in (40.0, 60.0, 80.0)}.items()},
        },
        "fault_valve_comparison": comparison,
        "note": ("Web-verified evidence update using saved excerpts (retrieved 2026-12-16). "
                 "It is still not an experimental calibration of this model and not a substitute "
                 "for independent replication."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase11_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("mismatches:", mismatches)
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
