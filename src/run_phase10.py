"""Phase 10: literature-evidence constraint audit and model parameter comparison.

Curates quantitative/qualitative constraints from the OpenAlex screening
abstracts already stored in literature/openalex_screening.json (no full-text or
fabricated data), verifies every quoted sentence is present verbatim, converts
reported units where unambiguous, and compares them with model parameters and
Phase 6-9 scale requirements. Also derives path-length bounds under the
reported hydrothermal flow-rate upper bound (<0.1 m/s).
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
AU_MOLAR_MASS = 196.96657  # g/mol


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def main():
    t0 = time.time()
    records = json.loads((ROOT / "literature" / "openalex_screening.json").read_text(encoding="utf-8"))
    by_doi = {r.get("doi", "").lower(): r for r in records}

    # Curated evidence rows: quote must match the stored OpenAlex abstract.
    raw = [
        dict(record=6, doi="10.1130/g39492.1", category="temperature_C",
             quote="varying in temperature from 250 °C to 325 °C",
             reported="250–325 °C black-smoker vents", value_min=250.0, value_max=325.0,
             unit="degC", model_reference="model default T = 250 degC (Phase 1-2)",
             implication="Default 250 C is within the observed vent range; 325 C boiling endmember exists."),
        dict(record=8, doi="10.1038/s41467-025-57740-7", category="temperature_C",
             quote="within epithermal fluids at <400 °C",
             reported="epithermal fluids <400 °C", value_min=None, value_max=400.0,
             unit="degC", model_reference="model default T = 250 degC",
             implication="Epithermal upper temperature bound is above the illustrative default."),
        dict(record=38, doi="10.1144/jgs2016-117", category="temperature_C",
             quote="The vein grew episodically at temperatures between 40 and 100°C.",
             reported="fault-hosted vein 40-100 °C", value_min=40.0, value_max=100.0,
             unit="degC", model_reference="model default T = 250 degC (Au-Ag epithermal orientation)",
             implication="This fault-vein example is much cooler than the illustrative 250 C model; system-specific."),
        dict(record=40, doi="10.5382/rev.14.02", category="temperature_C",
             quote="generally lies in the 300° to 450°C temperature range",
             reported="base of seismogenic zone 300-450 °C", value_min=300.0, value_max=450.0,
             unit="degC", model_reference="model default T = 250 degC",
             implication="Seismogenic-base faulting is higher-T than the default; not direct calibration."),
        dict(record=6, doi="10.1130/g39492.1", category="particle_size_nm",
             quote="Native gold particles ranging from <50 nm to 2 µm",
             reported="native Au particles <50 nm to 2 um", value_min=0.0, value_max=2000.0,
             unit="nm", model_reference="model r0 = 5 nm; r_max = 1e6 nm (1 mm)",
             implication="Model primary size 5 nm is at the small end; model upper bin 1 mm exceeds observations."),
        dict(record=8, doi="10.1038/s41467-025-57740-7", category="particle_size_nm",
             quote="5 nm to 40 µm in size",
             reported="metal-rich sulfide/sulfosalt inclusions 5 nm to 40 um",
             value_min=5.0, value_max=40000.0,
             unit="nm", model_reference="model r0 = 5 nm; r_max = 1e6 nm",
             implication="Observed inclusion sizes span 5 nm to 40 um; model upper end exceeds observed sizes."),
        dict(record=33, doi="10.7185/geochemlet.2318", category="particle_size_nm",
             quote="tabular precipitates (<150 nm), aggregates resembling microframboids (100–250 nm), octahedral (300–1500 nm) and rose-like particles (1000–3000 nm)",
             reported="experimental pyrite aggregates 100-3000 nm (various morphologies)",
             value_min=100.0, value_max=3000.0, unit="nm",
             model_reference="model aggregation output bin range 5 nm - 1 mm",
             implication="Experimental particle-attachment aggregates occur at 0.1-3 um; supports size range but not rates."),
        dict(record=6, doi="10.1130/g39492.1", category="metal_concentration_Au_nM",
             quote="Total gold concentrations (dissolved and particulate) in the fluid samples range from 1.6 to 5.4 nM",
             reported="focused-flow total Au 1.6-5.4 nM", value_min=1.6, value_max=5.4,
             unit="nM_Au", model_reference="model C0 = 10 mg/L total suspended particle mass (LHS 1-100 mg/L)",
             implication="Converted to mg/L Au this is ~3-5 orders below the model particle loading if C0 is gold mass."),
        dict(record=6, doi="10.1130/g39492.1", category="metal_concentration_Au_nM",
             quote="Gold concentrations reach 26.7 nM in the 250 °C diffuse flow sample",
             reported="250 C diffuse-flow total Au 26.7 nM", value_min=26.7, value_max=26.7,
             unit="nM_Au", model_reference="model C0 = 10 mg/L",
             implication="Even diffuse-flow Au remains ~0.0053 mg/L, far below 10 mg/L if treated as gold mass."),
        dict(record=35, doi="10.1038/s41467-024-54726-9", category="metal_concentration_Ag_ppm",
             quote="typically contain low silver contents of parts per million silver",
             reported="typical silver-deposit fluids: ppm-level Ag (no numeric range in abstract)",
             value_min=None, value_max=None, unit="ppm_Ag_qualitative",
             model_reference="model C0 = 10 mg/L = 10 ppm total particle mass",
             implication="If C0 is Ag-dominated particle mass, 10 mg/L is order-of-magnitude comparable to ppm Ag fluids."),
        dict(record=35, doi="10.1038/s41467-024-54726-9", category="ore_grade_Ag_wt_percent",
             quote="Ultra-high-grade silver ores have silver contents up to tens of weight-percent",
             reported="high-grade Ag ores tens of wt%", value_min=None, value_max=None,
             unit="wt_percent", model_reference="not a direct model input",
             implication="Requires strong local enrichment/concentration from ppm-level fluids."),
        dict(record=1, doi="10.5382/econgeo.2019.4636", category="sampling_size_filter",
             quote="gold nanoparticles (Au NPs) will mostly pass the 0.2-μm filters that are in common use",
             reported="Au NPs mostly <0.2 um filtrand", value_min=None, value_max=200.0,
             unit="nm_filter", model_reference="model has no sampling filter",
             implication="Conventional sampling undercounts particulate Au; sizes <200 nm dominate filtered fluids."),
        dict(record=8, doi="10.1038/s41467-025-57740-7", category="flow_rate_m_per_s",
             quote="fluid flow rates <10-1 m/s",
             reported="hydrothermal fluid flow rates <0.1 m/s", value_min=None, value_max=0.1,
             unit="m_per_s", model_reference="Phase 7-9 channelized open-pass / local-valve T_eff windows",
             implication="Provides an empirical upper bound for converting T_eff into effective fast-path length."),
        dict(record=9, doi="10.3390/min2030228", category="episodicity_qualitative",
             quote="episodically and often repeatedly deposited",
             reported="episodic/repeated bonanza vein deposition (no period numbers)",
             value_min=None, value_max=None, unit="qualitative",
             model_reference="Phase 5/6 period P = 1168 yr (illustrative)",
             implication="Qualitative support for episodicity; no quantitative recurrence interval in abstract."),
        dict(record=38, doi="10.1144/jgs2016-117", category="episodicity_qualitative",
             quote="flow must have been fast and restricted to short-lived pulses",
             reported="rapid short-lived fault-vein pulses (no duration numbers)",
             value_min=None, value_max=None, unit="qualitative",
             model_reference="Phase 5/6 duty cycle f = 0.08 (illustrative)",
             implication="Supports short-lived pulse concept but not an exact duty/period."),
        dict(record=37, doi="10.1029/me004p0593", category="fault_valve_concept",
             quote="Rising fluid pressure induces fault slip, creating a temporary fracture permeability",
             reported="fault-valve conceptual mechanism", value_min=None, value_max=None,
             unit="qualitative", model_reference="Phase 6 2-D Darcy valve switch model",
             implication="Supports model structure qualitatively; no parameters."),
    ]

    checked_rows = []
    mismatches = []
    for r in raw:
        rec = by_doi.get(r["doi"].lower())
        if rec is None:
            mismatches.append((r["doi"], "DOI not found in local screening"))
            continue
        abstract = rec.get("abstract") or ""
        if norm(r["quote"]) not in norm(abstract):
            mismatches.append((r["doi"], r["quote"]))
            continue
        row = {
            "record_index": r["record"], "theme": rec.get("theme"),
            "year": rec.get("year"), "doi": rec["doi"], "title": rec.get("title"),
            "category": r["category"], "quoted_abstract_sentence": r["quote"],
            "reported_value": r["reported"], "value_min": r["value_min"],
            "value_max": r["value_max"], "reported_unit": r["unit"],
            "model_reference": r["model_reference"], "implication": r["implication"],
            "converted_value_min": "", "converted_value_max": "", "converted_unit": "",
        }
        # Unambiguous unit conversions.
        if r["unit"] == "nM_Au":
            # nM * g/mol = 1e-9 mol/L * g/mol = 1e-9 g/L = 1e-6 mg/L
            row["converted_value_min"] = r["value_min"] * AU_MOLAR_MASS * 1e-6 if r["value_min"] is not None else ""
            row["converted_value_max"] = r["value_max"] * AU_MOLAR_MASS * 1e-6 if r["value_max"] is not None else ""
            row["converted_unit"] = "mg_per_L_Au"
        elif r["unit"] == "degC":
            row["converted_value_min"] = r["value_min"] if r["value_min"] is not None else ""
            row["converted_value_max"] = r["value_max"] if r["value_max"] is not None else ""
            row["converted_unit"] = "degC"
        elif r["unit"] in ("nm", "particle_size_nm_filter"):
            row["converted_value_min"] = r["value_min"] if r["value_min"] is not None else ""
            row["converted_value_max"] = r["value_max"] if r["value_max"] is not None else ""
            row["converted_unit"] = "nm"
        elif r["unit"] == "m_per_s":
            row["converted_value_min"] = r["value_min"] if r["value_min"] is not None else ""
            row["converted_value_max"] = r["value_max"] if r["value_max"] is not None else ""
            row["converted_unit"] = "m_per_s"
        checked_rows.append(row)

    with (RES / "phase10_evidence_constraints.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(checked_rows[0].keys()))
        w.writeheader()
        w.writerows(checked_rows)

    # Conversions and path-length bounds from the observed flow-rate upper bound.
    au_focus_min = 1.6 * AU_MOLAR_MASS * 1e-6
    au_focus_max = 5.4 * AU_MOLAR_MASS * 1e-6
    au_diffuse = 26.7 * AU_MOLAR_MASS * 1e-6
    v_max = 0.1  # m/s, from rec8 abstract
    p7 = json.loads((RES / "phase7_summary.json").read_text(encoding="utf-8"))
    p9 = json.loads((RES / "phase9_summary.json").read_text(encoding="utf-8"))
    cases = [
        ("open_pass_best_T_eff", float(p7["open_pass_best"]["T_eff_s"]), "Phase 7 open-pass optimum"),
        ("open_pass_window_lower", float(p7["open_pass_yield_gt_0.1_T_eff_range_s"][0]), "Phase 7 yield>0.1 lower T_eff"),
        ("open_pass_window_upper", float(p7["open_pass_yield_gt_0.1_T_eff_range_s"][1]), "Phase 7 yield>0.1 upper T_eff"),
        ("local_valve_best_T_eff", float(p7["local_valve_best"]["T_eff_s"]), "Phase 7 local-valve optimum"),
        ("lhs_median_T_eff", float(p9["uq"]["T_eff_s_q50"]), "Phase 9 LHS median"),
        ("lhs_q05_T_eff", float(p9["uq"]["T_eff_s_q05"]), "Phase 9 LHS 5%"),
        ("lhs_q95_T_eff", float(p9["uq"]["T_eff_s_q95"]), "Phase 9 LHS 95%"),
    ]
    path_rows = []
    for name, T_eff, desc in cases:
        path_rows.append({
            "case": name, "description": desc, "T_eff_s": T_eff,
            "v_max_m_per_s": v_max, "max_path_length_m": v_max * T_eff,
            "max_path_length_km": v_max * T_eff / 1000.0,
        })
    # Regional 8 km path at v_max.
    L_regional = 8000.0
    T_regional_at_vmax = L_regional / v_max
    path_rows.append({
        "case": "regional_8km_at_vmax", "description": "2-D Darcy path length at reported v_max",
        "T_eff_s": T_regional_at_vmax, "v_max_m_per_s": v_max,
        "max_path_length_m": L_regional, "max_path_length_km": L_regional / 1000.0,
    })
    with (RES / "phase10_pathlength_bounds.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(path_rows[0].keys()))
        w.writeheader()
        w.writerows(path_rows)

    summary = {
        "n_records_screened": len(records),
        "n_curated_evidence_rows": len(checked_rows),
        "n_quote_mismatches": len(mismatches),
        "quote_mismatches": mismatches,
        "conversions": {
            "Au_focused_min_mg_per_L": au_focus_min,
            "Au_focused_max_mg_per_L": au_focus_max,
            "Au_diffuse_mg_per_L": au_diffuse,
            "model_C0_baseline_mg_per_L": 10.0,
            "model_C0_lhs_range_mg_per_L": [1.0, 100.0],
            "ratio_baseline_to_Au_focused_max": 10.0 / au_focus_max,
            "ratio_baseline_to_Au_focused_min": 10.0 / au_focus_min,
            "note": "Conversion uses Au molar mass 196.96657 g/mol; only valid if C0 is interpreted as Au mass.",
        },
        "flow_rate_bound": {
            "v_max_m_per_s": v_max,
            "source_doi": "10.1038/s41467-025-57740-7",
            "open_best_max_path_m": v_max * float(p7["open_pass_best"]["T_eff_s"]),
            "open_window_upper_max_path_m": v_max * float(p7["open_pass_yield_gt_0.1_T_eff_range_s"][1]),
            "local_best_max_path_m": v_max * float(p7["local_valve_best"]["T_eff_s"]),
            "regional_path_m": L_regional,
            "regional_min_transit_at_vmax_s": T_regional_at_vmax,
            "regional_transit_over_open_window_upper": (
                T_regional_at_vmax / float(p7["open_pass_yield_gt_0.1_T_eff_range_s"][1])),
        },
        "evidence_gaps": [
            "No quantitative zeta-potential / surface potential or ionic strength table in screened abstracts for Au-Ag-S particles.",
            "No aggregation rate constants or attachment efficiencies in screened abstracts.",
            "No quantitative fault-valve period, open duration or duty cycle in screened abstracts.",
            "No direct measurement of channelized fracture-core velocity or effective fast-path length; <0.1 m/s is an upper bound from a numerical study abstract.",
            "No full-text extraction yet; all quotes are abstract-level and cannot substitute for calibrated experiments.",
        ],
        "note": ("Abstract-level evidence audit only; all external claims are quoted verbatim from "
                 "the local OpenAlex screening records. This is not an independent experimental validation."),
        "runtime_s": time.time() - t0,
    }
    (RES / "phase10_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("mismatches:", mismatches)
    print(json.dumps(summary, indent=2))
    print(f"runtime {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
