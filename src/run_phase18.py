"""Phase 18: evidence-gap matrix and pre-registered validation protocol.

Compiles a quantitative evidence-gap / validation matrix from:
- verified saved source excerpts (literature/fulltext_evidence_excerpts.json,
  literature/web_evidence_excerpts.json),
- Phase 12 parameter table,
- saved Phase 6/13/14/15/16/17 results.

No new measurements or citations are introduced. Every documented quote is
pulled verbatim from the saved excerpt JSON and checked against it; every
numeric model anchor is read from results/ (a few ratios are computed from two
saved results and written to results/phase18_quantitative_anchors.csv).
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
LIT = ROOT / "literature"
RES.mkdir(exist_ok=True)


def read_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def write_csv(path, rows):
    if not rows:
        raise ValueError("no rows")
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def load_sources():
    sources = []
    for fn in ["fulltext_evidence_excerpts.json", "web_evidence_excerpts.json"]:
        sources.extend(read_json(LIT / fn))
    by_id = {s["id"]: s for s in sources}
    assert len(by_id) == len(sources), "duplicate source id"
    return sources, by_id


SOURCES, SOURCE_BY_ID = load_sources()
N_EXCERPTS = sum(len(s["excerpts"]) for s in SOURCES)


def quote_ref(sid, idx):
    ex = SOURCE_BY_ID[sid]["excerpts"][idx]
    assert ex in SOURCE_BY_ID[sid]["excerpts"]
    assert "\ufffd" not in ex
    return ex


def quotes_for(refs):
    parts = []
    for sid, idx in refs:
        parts.append(f"[{sid}#{idx}] {quote_ref(sid, idx)}")
    return " || ".join(parts)


# ---------------------------------------------------------------------------
# Saved model anchors (read from results only)
# ---------------------------------------------------------------------------
P6 = read_json(RES / "phase6_summary.json")
P13 = read_json(RES / "phase13_summary.json")
P14 = read_json(RES / "phase14_summary.json")
P15 = read_json(RES / "phase15_summary.json")
P16 = read_json(RES / "phase16_summary.json")
P17 = read_json(RES / "phase17_summary.json")
P10 = read_json(RES / "phase10_summary.json")

# Phase 15 settling velocity at r=1 um for Df=2 and Df=3
with (RES / "phase15_settling_scaling.csv").open(encoding="utf-8") as f:
    settling_rows = list(csv.DictReader(f))
with (RES / "phase15_fractal_open_pass_optima.csv").open(encoding="utf-8") as f:
    p15_open_opt = list(csv.DictReader(f))
P15_OPEN_TEFF_MIN = min(float(r["best_T_eff_s"]) for r in p15_open_opt)
P15_OPEN_TEFF_MAX = max(float(r["best_T_eff_s"]) for r in p15_open_opt)


def settling_v(df, r_nm=1000.0):
    hit = [r for r in settling_rows
           if abs(float(r["Df"]) - df) < 1e-9 and abs(float(r["r_nm"]) - r_nm) < 1e-9]
    assert len(hit) == 1
    return float(hit[0]["settling_velocity_m_per_s"]), float(hit[0]["rho_eff_kg_m3"])


VS_DF2, RHOEFF_DF2 = settling_v(2.0)
VS_DF3, RHOEFF_DF3 = settling_v(3.0)

# Phase 6 2-D Darcy mean-flux transit-time range
with (RES / "phase6_transit_mapping.csv").open(encoding="utf-8") as f:
    tmap = list(csv.DictReader(f))
T2D_VALUES = [float(r["T_s_meanflux"]) for r in tmap]
T2D_MIN, T2D_MAX = min(T2D_VALUES), max(T2D_VALUES)

# Phase 17 T_eff union span and derived acceleration ratios vs 2-D Darcy range
P17_TEFF_MIN = P17["union_median_T_eff_range_s"][0]
P17_TEFF_MAX = P17["union_median_T_eff_range_s"][1]
DERIVED_ACCEL_MIN = T2D_MIN / P17_TEFF_MAX
DERIVED_ACCEL_MAX = T2D_MAX / P17_TEFF_MIN
DERIVED_RATIO_MIN = P17_TEFF_MIN / T2D_MAX
DERIVED_RATIO_MAX = P17_TEFF_MAX / T2D_MIN
assert DERIVED_ACCEL_MIN < DERIVED_ACCEL_MAX

# Phase 17 fast-flow fraction for target downstream yield 0.10
with (RES / "phase17_joint_fastflow_fraction.csv").open(encoding="utf-8") as f:
    ff17 = list(csv.DictReader(f))
ff10 = [float(r["min_fast_flow_fraction"]) for r in ff17
        if abs(float(r["target_downstream_yield"]) - 0.10) < 1e-9 and int(r["possible"]) == 1]
FF10_MIN, FF10_MAX = min(ff10), max(ff10)
assert abs(FF10_MIN - P17["min_fastflow_fraction_target_0.1_range_possible"][0]) < 1e-12
assert abs(FF10_MAX - P17["min_fastflow_fraction_target_0.1_range_possible"][1]) < 1e-12

# Phase 14 natural salinity scenarios at p=4, S_T=1, silica factor 100
NAT_SCEN = P14["natural_scenarios_temp_factor1_p4"]
SILICA100_ALPHAS = [r["alpha"] for r in NAT_SCEN if abs(r["silica_factor"] - 100.0) < 1e-9]
ALPHA_SCEN_MIN = min(r["alpha"] for r in NAT_SCEN)
ALPHA_SCEN_MAX = max(r["alpha"] for r in NAT_SCEN)


# ---------------------------------------------------------------------------
# Quantitative anchor table
# ---------------------------------------------------------------------------
anchors = []


def add_anchor(aid, gap_ids, quantity, vmin, vmax, unit, source, note=""):
    anchors.append({
        "anchor_id": aid,
        "gap_ids": gap_ids,
        "quantity": quantity,
        "value_min": vmin,
        "value_max": vmax,
        "unit": unit,
        "source": source,
        "note": note,
    })


add_anchor("A01", "G1", "classical_DLVO_upper_limit_NaCl", P13["salinity_validity"]["dlvo_upper_M"],
           P13["salinity_validity"]["dlvo_upper_M"], "mol/L", "results/phase13_summary.json",
           "Barton 2019 probable upper limit for DLVO applicability")
add_anchor("A02", "G1", "poshan_early_max_salinity", P13["salinity_validity"]["poshan_early_mol_per_kg"],
           P13["salinity_validity"]["poshan_early_mol_per_kg"], "mol/kg",
           "results/phase13_summary.json", "5.1 wt% NaCl equivalent conversion")
add_anchor("A03", "G1", "elhilo_salinity_range", P13["salinity_validity"]["elhilo_13.9_mol_per_kg"],
           P13["salinity_validity"]["elhilo_18.7_mol_per_kg"], "mol/kg",
           "results/phase13_summary.json", "13.9-18.7 wt% NaCl equivalent conversion")
add_anchor("A04", "G1,G3", "ccc_anchor_roomT_citrate_AuNP_NaNO3", P14["ccc_base_M_NaNO3"],
           P14["ccc_base_M_NaNO3"], "mol/L", "results/phase14_summary.json",
           "Pamies 2014 room-temperature analogue; not Ag2S calibration")
add_anchor("A05", "G1,G3", "phase14_natural_scenario_alpha_p4_ST1", ALPHA_SCEN_MIN, ALPHA_SCEN_MAX,
           "1", "results/phase14_summary.json",
           "silica_factor 1-100, three natural salinity cases, p=4, S_T=1")
add_anchor("A06", "G1,G3", "phase14_alpha_at_silica_factor100_p4_ST1", min(SILICA100_ALPHAS),
           max(SILICA100_ALPHAS), "1", "results/phase14_summary.json",
           "Poshan early / El Hilo low / El Hilo high at S_silica=100")
add_anchor("A07", "G2", "phase15_fractal_dimension_scan", min(P15["Df_values"]), max(P15["Df_values"]),
           "1", "results/phase15_summary.json", "effective-density settling proxy only")
add_anchor("A08", "G2", "settling_velocity_at_r_1um_Df2_Df3", min(VS_DF2, VS_DF3), max(VS_DF2, VS_DF3),
           "m/s", "results/phase15_settling_scaling.csv", "Df=2 vs Df=3 endpoints")
add_anchor("A09", "G2", "effective_density_at_r_1um_Df2_Df3", min(RHOEFF_DF2, RHOEFF_DF3),
           max(RHOEFF_DF2, RHOEFF_DF3), "kg/m3", "results/phase15_settling_scaling.csv",
           "Df=2 vs Df=3 endpoints")
add_anchor("A10", "G2,G8", "aggregation_gt1um_10mgL_Df2_to_Df3", P15["aggregation_10mgL"]["gt1um_min"],
           P15["aggregation_10mgL"]["gt1um_max"], "mass_fraction", "results/phase15_summary.json",
           "C0=10 mg/L, 1800 s, G=100 s^-1, alpha=1, compact mass grid")
add_anchor("A11", "G2,G8", "aggregation_gt1um_30mgL_compact", P13["aggregation_30mgL"]["gt1um_alpha1"],
           P13["aggregation_30mgL"]["gt1um_alpha1"], "mass_fraction", "results/phase13_summary.json",
           "C0=30 mg/L, 1800 s, G=100 s^-1, alpha=1")
add_anchor("A12", "G2,G4", "steady_transport_max_yield_Df2_to_Df3",
           P15["transport_ranges"]["max_yield_min"], P15["transport_ranges"]["max_yield_max"],
           "downstream_half_yield", "results/phase15_summary.json",
           "best transit time 630.96-10000 s")
add_anchor("A13", "G4", "open_pass_T_eff_optima_Df2_to_Df3", P15_OPEN_TEFF_MIN, P15_OPEN_TEFF_MAX,
           "s", "results/phase15_fractal_open_pass_optima.csv", "Df=3 to Df=2 endpoints")
add_anchor("A14", "G4", "phase15_open_pass_acceleration_range",
           P15["open_pass_ranges"]["acceleration_min_low"],
           P15["open_pass_ranges"]["acceleration_max_high"], "factor",
           "results/phase15_summary.json", "relative to Phase 6 2-D mean-flux mapping")
add_anchor("A15", "G4", "phase16_ensemble_yield_range",
           P16["ensemble_optima_ranges"]["max_yield_min"],
           P16["ensemble_optima_ranges"]["max_yield_max"], "downstream_half_yield",
           "results/phase16_summary.json", "lognormal sigma_ln 0-2, Df 2-3")
add_anchor("A16", "G4", "phase16_ensemble_T_eff_range",
           P16["ensemble_optima_ranges"]["median_T_eff_min_s"],
           P16["ensemble_optima_ranges"]["median_T_eff_max_s"], "s",
           "results/phase16_summary.json", "optimal median T_eff")
add_anchor("A17", "G1,G4", "phase17_joint_yield_range", P17["union_max_yield_range"][0],
           P17["union_max_yield_range"][1], "downstream_half_yield",
           "results/phase17_summary.json", "alpha x Df x sigma_ln")
add_anchor("A18", "G1,G4", "phase17_joint_optimal_T_eff_range", P17_TEFF_MIN, P17_TEFF_MAX, "s",
           "results/phase17_summary.json", "alpha in {2.26e-4,...,1}, Df 2-3, sigma_ln 0-2")
add_anchor("A19", "G4,G5", "phase6_2D_Darcy_meanflux_transit_range", T2D_MIN, T2D_MAX, "s",
           "results/phase6_transit_mapping.csv", "porosity 0.005-0.1, L=8000 m")
add_anchor("A20", "G4", "derived_acceleration_phase17_T_eff_vs_Darcy", DERIVED_ACCEL_MIN,
           DERIVED_ACCEL_MAX, "factor", "results/phase18_summary.json",
           "computed as T2D_min/phase17_T_eff_max and T2D_max/phase17_T_eff_min")
add_anchor("A21", "G4", "derived_T_eff_over_Darcy_ratio", DERIVED_RATIO_MIN, DERIVED_RATIO_MAX, "1",
           "results/phase18_summary.json", "phase17 optimal T_eff divided by phase6 2-D Darcy T")
add_anchor("A22", "G4,G5", "phase6_fault_valve_period", P6["darcy"]["period_mean_yr"],
           P6["darcy"]["period_mean_yr"], "yr", "results/phase6_summary.json",
           "2-D single-phase transient Darcy model value; not natural measurement")
add_anchor("A23", "G4,G5", "phase6_fault_valve_open_duration", P6["darcy"]["open_dur_mean_yr"],
           P6["darcy"]["open_dur_mean_yr"], "yr", "results/phase6_summary.json",
           "2-D model value")
add_anchor("A24", "G5", "phase6_fault_valve_duty", P6["darcy"]["duty_mean"],
           P6["darcy"]["duty_mean"], "1", "results/phase6_summary.json", "2-D model value")
add_anchor("A25", "G5", "bhuyan_2026_modelled_rupture_interval", 58.3, 147.6, "yr",
           "literature/web_evidence_excerpts.json", "model result reported in source; not natural measurement")
add_anchor("A26", "G4,G6", "phase6_capture_height", P6["capture_H_m"], P6["capture_H_m"], "m",
           "results/phase6_summary.json", "model assumption H=1 mm")
add_anchor("A27", "G2,G4,G6", "phase6_shear_rate_assumption", P6["G_mean_per_s"],
           P6["G_mean_per_s"], "1/s", "results/phase6_summary.json", "model assumption G=100 s^-1")
add_anchor("A28", "G4", "phase17_fastflow_fraction_target_0.10", FF10_MIN, FF10_MAX, "flow_fraction",
           "results/phase17_joint_fastflow_fraction.csv",
           "two-population bound; all 10 (Df,alpha) combinations possible")
add_anchor("A29", "G8", "model_C0_baseline", P6["C0_mg_L"], P6["C0_mg_L"], "mg/L",
           "results/phase6_summary.json", "baseline")
add_anchor("A30", "G8", "model_C0_LHS_range", P10["conversions"]["model_C0_lhs_range_mg_per_L"][0],
           P10["conversions"]["model_C0_lhs_range_mg_per_L"][1], "mg/L",
           "results/phase10_summary.json", "LHS range")
add_anchor("A31", "G1,G8", "natural_fluid_Ag_range_upper_bound", "", 30.0, "mg/L_approx_ppm",
           "results/phase12_parameter_table.csv", "verified excerpt says ppb to <30 ppm; lower bound not resolved")
add_anchor("A32", "G3", "colloidal_silica_stabilization_AuNP_range", 0.5, 1.5, "wt_percent",
           "literature/web_evidence_excerpts.json", "Liu 2019 analogue experiment; not Ag2S")

write_csv(RES / "phase18_quantitative_anchors.csv", anchors)

# ---------------------------------------------------------------------------
# Evidence-gap matrix
# ---------------------------------------------------------------------------
gaps = [
    {
        "gap_id": "G1",
        "title": "Ag2S surface charge / CCC at natural hydrothermal salinity and 130-300 C",
        "targeted_model_parameter": "attachment efficiency alpha; CCC; zeta potential (replaces Phase 14 empirical proxy anchor)",
        "current_model_span": ("DLVO upper limit 0.2 mol/L; natural salinity 0.9196 mol/kg (Poshan early) and "
                               "2.762-3.936 mol/kg (El Hilo); Phase 14/17 scenario alpha 2.26e-4-1"),
        "existing_evidence_summary": ("Only analogue data: room-temperature citrate-coated AuNP in NaNO3 has CCC approx 0.075 M "
                                      "and rapid flocculation above 0.1 M; classical DLVO calculations limited to 0-0.2 M NaCl; "
                                      "no Ag2S zeta-potential or CCC measurement at 130 C or natural salinity."),
        "evidence_source_ids": "pamies2014;barton2019;ag2024",
        "quote_refs": [("pamies2014", 2), ("barton2019", 1), ("ag2024", 4)],
        "evidence_grade": "analogue_experiment; DLVO_model_limit; fluid_inclusion",
        "missing_measurement": ("Ag2S (synthetic or natural) zeta potential and CCC versus ionic strength, pH, Na2S, silica, "
                                "and temperature at 130 C and ionic strengths 0.92-3.94 mol/kg"),
        "protocol_id": "P1",
        "decision_rule": ("Replace 0.075 M AuNP anchor with measured effective CCC and rerun Phase 14/17. If measured alpha at "
                          "Poshan-like salinity lies outside the scanned values {2.26e-4, 0.0181, 0.0705, 0.3, 1}, extend the scan. "
                          "If silica-free natural-salinity alpha is approx 1, low-alpha scenarios are excluded; if alpha remains "
                          "<0.0705 even with silica, the aggregation bottleneck is stronger than the compact baseline (0.00310 >1 um at 10 mg/L)."),
        "priority": "P1",
    },
    {
        "gap_id": "G2",
        "title": "Ag2S aggregation kinetics, floc fractal dimension and effective density",
        "targeted_model_parameter": "fractal_dimension Df 2-3; effective density; settling velocity; time-resolved size distribution",
        "current_model_span": ("Df 2.0-3.0; settling velocity at 1 um 3.236e-7-6.472e-5 m/s; >1 um mass fraction "
                               "0.00123-0.00310 at 10 mg/L (1800 s); 0.275 at 30 mg/L (compact); mass grid remains compact-sphere r^3"),
        "existing_evidence_summary": ("HRTEM shows 5-25 nm Ag2S nanoparticles flocculating to colloidal aggregates and ~1 um "
                                      "silver sulfide microparticles at Poshan; El Hilo acanthite consists of aggregations of 10-25 nm NPs; "
                                      "no measured fractal dimension, effective density, or time-resolved aggregation kinetics at 130 C."),
        "evidence_source_ids": "ag2024;elhilo2023",
        "quote_refs": [("ag2024", 11), ("ag2024", 7), ("ag2024", 8), ("elhilo2023", 2)],
        "evidence_grade": "direct_natural_microscopy",
        "missing_measurement": ("time-resolved aggregate size distribution at 130 C (10 and 30 mg/L, shear approx 100 s^-1), "
                                "fractal dimension from scattering or image analysis, and effective aggregate density/settling velocity"),
        "protocol_id": "P2",
        "decision_rule": ("Compare measured Df and settling velocity at 1 um with the scanned ranges 2-3 and 3.236e-7-6.472e-5 m/s, "
                          "and >1 um mass fraction at 10 mg/L/1800 s with 0.00123-0.00310. If measured values fall outside these "
                          "ranges, the Phase 15 sensitivity bracket is not representative and the model must be re-calibrated."),
        "priority": "P2",
    },
    {
        "gap_id": "G3",
        "title": "Colloidal silica, sulfide ligands and temperature effects on Ag2S stability",
        "targeted_model_parameter": "silica stabilization factor S_silica 1-100; temperature factor S_T 0.5-2; effective CCC",
        "current_model_span": ("all factor combinations are scenarios: S_silica {1,10,50,100}, S_T {0.5,1,2}, p {3,4,6}; "
                               "natural-salinity alpha 2.26e-4-1"),
        "existing_evidence_summary": ("Colloidal gold in Na2S solutions is unstable at 150 C without silica but stable up to 300 C "
                                      "with 0.5-1.5 wt% colloidal silica; citrate-stabilized gold with or without silica is stable only "
                                      "to 225 C; increasing T generally diminishes colloid stability, while coexisting silica colloids "
                                      "stabilize gold; no Ag2S-specific experiments at 130-300 C."),
        "evidence_source_ids": "liu2019;barton2019",
        "quote_refs": [("liu2019", 0), ("barton2019", 4)],
        "evidence_grade": "analogue_experiment; review",
        "missing_measurement": ("Ag2S aggregation/CCC in NaCl-Na2S media with 0-1.5 wt% colloidal silica at 130 C and "
                                "273-397 C; direct silica concentration measurement in ore-forming fluids"),
        "protocol_id": "P3",
        "decision_rule": ("If measured effective CCC does not shift within the S_silica 1-100 scenario range, exclude silica-stabilization "
                          "scenarios; if a measurable shift exists, calibrate S_silica and S_T and rerun Phase 14/17. If no shift occurs "
                          "at 130 C, aggregation remains at the silica-free alpha end."),
        "priority": "P1",
    },
    {
        "gap_id": "G4",
        "title": "Fast-path geometry, transit-time distribution and flow-weighted heterogeneity",
        "targeted_model_parameter": "T_eff distribution (median 6791-923200 s; sigma_ln 0-2); acceleration factor; fast-flow fraction",
        "current_model_span": ("Phase 17 optimal median T_eff 6791.45-923200.37 s vs Phase 6 2-D Darcy 1.596e10-3.192e11 s; "
                               "derived acceleration 1.729e4-4.700e7; target yield 0.10 requires fast-flow fraction 0.22445-0.33395"),
        "existing_evidence_summary": ("No natural channel length, aperture, velocity or flow-weighted transit-time distribution; "
                                      "published numerical bounds are fluid ascent/flow <0.1 or <0.01 m/s; Phase 6 2-D mean-flux transit "
                                      "times 1.596e10-3.192e11 s."),
        "evidence_source_ids": "au2025",
        "quote_refs": [("au2025", 1), ("au2025", 6)],
        "evidence_grade": "numerical_model_bound; no field distribution",
        "missing_measurement": ("independent field/analogue measurements of fast-path length, aperture, velocity, flowing area fraction, "
                                "and flow-weighted transit-time distribution"),
        "protocol_id": "P4",
        "decision_rule": ("Compare independent fast-path T_eff and flowing fraction with 6791.45-923200.37 s and 0.22445-0.33395 "
                          "(target yield 0.10). If measured median T_eff >923200 s or fast-flow fraction <0.22445 with negligible slow-path "
                          "yield, the single-event channelized target 0.10 lies outside the tested envelope."),
        "priority": "P1",
    },
    {
        "gap_id": "G5",
        "title": "Natural fault-valve period, open duration and duty cycle",
        "targeted_model_parameter": "fault-valve period, open duration, duty cycle (Phase 6 values are model outputs)",
        "current_model_span": ("Phase 6 model: period 1168.38 yr, open duration 93.10 yr, duty 0.07968; Bhuyan & Panigrahi 2026 "
                               "model: rupture intervals 58.3-147.6 yr; all are numerical-model values"),
        "existing_evidence_summary": ("Both period ranges are numerical model outputs; Bhuyan & Panigrahi note continued sealing could "
                                      "halt the cycle; Sleeper records 100s of gold-deposition episodes; no direct natural measurement of "
                                      "fault-valve recurrence, open duration or duty."),
        "evidence_source_ids": "bhuyan2026;saunders2012",
        "quote_refs": [("bhuyan2026", 0), ("bhuyan2026", 4), ("saunders2012", 4)],
        "evidence_grade": "numerical_model; field_texture_review",
        "missing_measurement": ("geochronology and structural/fluid-inclusion constraints on recurrence interval, open duration, and duty cycle"),
        "protocol_id": "P5",
        "decision_rule": ("Replace model periods/duty with independently constrained intervals and rerun Phase 6/16/17. If no record of "
                          "episodic high-permeability events exists, the fault-valve driver is unsupported for that system."),
        "priority": "P2",
    },
    {
        "gap_id": "G6",
        "title": "Floc breakup, resuspension and effective capture/settling height",
        "targeted_model_parameter": "first-order settling sink at H=1 mm; no breakup or resuspension",
        "current_model_span": ("fixed capture H=1 mm and shear G=100 s^-1; no resuspension, breakup or re-entrainment terms"),
        "existing_evidence_summary": ("A numerical study states melt droplets smaller than a few micrometers could be fluidized at ascent "
                                      "rates <1e-2 m/s; natural electrum-rich bands are 50-70 vol% electrum and fractal dendrites span "
                                      "<0.1 mm to >10 cm; dendrites are preserved by infilling nanoparticles including silica; no Ag2S "
                                      "critical-shear, resuspension or effective-capture-height data."),
        "evidence_source_ids": "saunders2017;saunders2012;au2025",
        "quote_refs": [("saunders2017", 2), ("saunders2012", 2), ("au2025", 6)],
        "evidence_grade": "direct_natural_texture; numerical_model_bound",
        "missing_measurement": ("critical shear for floc breakup and resuspension, settling-column effective capture height, and natural "
                                "vein-size/density constraints"),
        "protocol_id": "P6",
        "decision_rule": ("If flocs break up or resuspend at G<=100 s^-1, or if effective capture height differs from 1 mm, replace the "
                          "constant sink term and rerun Phase 13/15/17."),
        "priority": "P3",
    },
    {
        "gap_id": "G7",
        "title": "Local deposition trigger and Ag2S colloid-to-acanthite transformation",
        "targeted_model_parameter": "local deposition trigger/sink; phase transformation and growth; model has passive settling only",
        "current_model_span": "passive first-order settling only; no boiling, mixing, surface growth, sintering or phase transformation",
        "existing_evidence_summary": ("Acanthite is stable below ~177 C; Poshan Late Miocene stage is ~130 C in 1-5 cm veins; El Hilo "
                                      "involves boiling of moderate-salinity hydrothermal fluids at 273-397 C; no measured threshold for "
                                      "Ag2S colloid destabilization, attachment or growth at the deposition site."),
        "evidence_source_ids": "ag2024;elhilo2023",
        "quote_refs": [("ag2024", 6), ("ag2024", 5), ("ag2024", 2), ("elhilo2023", 6)],
        "evidence_grade": "phase_stability; fluid_inclusion; natural_ore_texture",
        "missing_measurement": ("hydrothermal flow-cell deposition experiments at 130 C and 273-397 C with/without boiling or mixing; "
                                "time-resolved solid phase and natural vein microtexture transects"),
        "protocol_id": "P7",
        "decision_rule": ("If no deposition occurs at 130 C without boiling/mixing, the passive-settling-only model is incomplete and a "
                          "local trigger term is required; if deposition occurs, calibrate the local sink threshold."),
        "priority": "P3",
    },
    {
        "gap_id": "G8",
        "title": "Natural Ag concentration, particulate fraction, particle-size distribution and mass balance",
        "targeted_model_parameter": "C0 baseline 10 mg/L (LHS 1-100 mg/L); r0 5 nm; initial size distribution",
        "current_model_span": ("C0 baseline 10 mg/L, sensitivity range 1-100 mg/L; r0 5 nm; natural fluid Ag reported as ppb to <30 ppm "
                               "upper bound without particulate/dissolved separation"),
        "existing_evidence_summary": ("Fluid Ag ranges from ppb to <30 ppm; Poshan high-grade ores exceed 1000 g/t Ag (local wt% levels), "
                                      "resource 2533 t at 243 g/t, veins 1-5 cm; El Hilo grades up to 0.2 wt% Au and 3.1 wt% Ag; a "
                                      "thermodynamic estimate gives ~0.1 ppm Au and 50 ppm Ag2S at 10 wt% NaCl equiv; direct particulate Ag "
                                      "concentrations and size distributions in fluids are not reported."),
        "evidence_source_ids": "ag2024;elhilo2023;au2025",
        "quote_refs": [("ag2024", 0), ("ag2024", 3), ("ag2024", 1), ("elhilo2023", 0), ("au2025", 7)],
        "evidence_grade": "fluid_inclusion_literature; ore_assay; thermodynamic_estimate",
        "missing_measurement": ("total and particulate Ag in fluid inclusions/analogue fluids, particle-size distribution, and an "
                                "independent ore/vein mass balance separating dissolved from particulate transport"),
        "protocol_id": "P8",
        "decision_rule": ("If measured particulate Ag is below 1 mg/L (LHS lower bound) or lacks a 5-25 nm component, recalibrate C0 and r0; "
                          "mass balance must separate dissolved and particulate Ag."),
        "priority": "P2",
    },
]

for g in gaps:
    g["verified_quotes"] = quotes_for(g["quote_refs"])
    del g["quote_refs"]

# ---------------------------------------------------------------------------
# Protocol table
# ---------------------------------------------------------------------------
protocols = [
    {
        "protocol_id": "P1",
        "gap_ids": "G1",
        "activity_type": "hydrothermal batch + electrokinetic/light-scattering experiment",
        "sample_or_system": ("synthetic Ag2S nanoparticles (target 5-25 nm; verify by TEM/DLS) in NaCl/Na2S media; "
                             "natural Poshan/El Hilo samples as cross-check"),
        "conditions_to_cover": ("25 C and 130 C; ionic strength 0.01-4 mol/kg spanning 0.2 M DLVO limit, 0.9196 mol/kg Poshan early, "
                                "and 2.762-3.936 mol/kg El Hilo; pH and sulfide controlled; silica factorial deferred to P3"),
        "independent_variables": "ionic strength; temperature; pH; dissolved sulfide; silica (coupled with P3)",
        "primary_measurements": ("zeta potential / electrophoretic mobility; CCC by turbidity/UV-vis/DLS; time-resolved aggregation rate; "
                                 "particle size distribution"),
        "controls": ("particle-free blanks; room-temperature citrate AuNP NaNO3 CCC=0.075 M cross-check (analogue only, not Ag2S "
                     "calibration); replicate runs; matched ionic strength without sulfide"),
        "decision_rule": ("Replace empirical CCC anchor with measured Ag2S effective CCC; map to alpha(I,T) and rerun Phase 14/17; "
                          "flag any measurement outside scanned alpha {2.26e-4, 0.0181, 0.0705, 0.3, 1}"),
        "feeds_model_parameter": "alpha(I,T); CCC; zeta potential",
        "status": "not_started",
    },
    {
        "protocol_id": "P2",
        "gap_ids": "G2",
        "activity_type": "in-situ/time-series aggregation + morphology/effective-density measurement",
        "sample_or_system": "synthetic Ag2S nanoparticles (5-25 nm) aggregated at 130 C; 10 and 30 mg/L; shear approx 100 s^-1",
        "conditions_to_cover": ("130 C; 0, 10, 30 mg/L; shear approx 100 s^-1; time points 0-1800 s; pH/sulfide matched to P1"),
        "independent_variables": "concentration; shear rate; time; pH/sulfide",
        "primary_measurements": ("time-resolved DLS/SAXS or quenched cryo-TEM size distribution; fractal dimension from scattering slope "
                                 "or image analysis; effective density/settling velocity; >1 um mass fraction at 1800 s"),
        "controls": "no-shear blank; compact-sphere reference; replicate runs; mass-balance check",
        "decision_rule": ("Compare Df and v_s(1 um) with 2-3 and 3.236e-7-6.472e-5 m/s; compare >1 um fraction with 0.00123-0.00310; "
                          "re-calibrate Phase 15 if outside"),
        "feeds_model_parameter": "Df; effective density; settling velocity; initial PSD",
        "status": "not_started",
    },
    {
        "protocol_id": "P3",
        "gap_ids": "G3",
        "activity_type": "hydrothermal factorial stability experiment",
        "sample_or_system": "Ag2S nanoparticles in NaCl-Na2S media with colloidal silica; AuNP analogue cross-check",
        "conditions_to_cover": ("130 C and 273-397 C; silica 0-1.5 wt%; ionic strength spanning natural salinity; Na2S controlled"),
        "independent_variables": "colloidal silica wt%; temperature; ionic strength; sulfide",
        "primary_measurements": ("aggregation onset/CCC; zeta potential; particle size; silica particle size/aggregation state; visual/UV-vis "
                                 "stability as in Liu 2019 analogue"),
        "controls": "silica-free blank; silica-only blank; AuNP analogue; replicate runs",
        "decision_rule": ("Determine whether effective CCC shifts within S_silica 1-100 and S_T 0.5-2 scenario bracket; exclude "
                          "unobserved silica-stabilization scenarios; calibrate and rerun Phase 14/17 if a shift is measured"),
        "feeds_model_parameter": "S_silica; S_T; effective CCC; alpha",
        "status": "not_started",
    },
    {
        "protocol_id": "P4",
        "gap_ids": "G4",
        "activity_type": "field structural/tracer observation and flow-path characterization",
        "sample_or_system": "exposed fault-vein systems (Poshan-type 1-5 cm veins; El Hilo-type ~5 cm bonanza zone) and analogue geothermal/fault systems",
        "conditions_to_cover": ("map fault damage zone and vein network; measure vein thickness (1-5 cm reported for Poshan; ~5 cm El Hilo); "
                                "document boiling/vein generations; constrain flow-weighted transit times"),
        "independent_variables": "fault zone width; vein thickness; connectivity; depth; flow rate",
        "primary_measurements": ("channel length/aperture distribution; flowing area fraction; velocity/tracer or heat-transport constraints; "
                                 "flow-weighted T_eff distribution; fluid-inclusion assemblages"),
        "controls": "multiple independent faults/outcrops; uncertainty propagation; separation of fast and slow paths",
        "decision_rule": ("Compare measured T_eff and fast-flow fraction with 6791.45-923200.37 s and 0.22445-0.33395 (target yield 0.10); "
                          "if outside tested envelope, adjust model or reject single-event channelization"),
        "feeds_model_parameter": "T_eff distribution; sigma_lnT; fast-flow fraction",
        "status": "not_started",
    },
    {
        "protocol_id": "P5",
        "gap_ids": "G5",
        "activity_type": "geochronology + structural/fluid-inclusion episode reconstruction",
        "sample_or_system": "vein generations and fault rocks from target deposits/analogues",
        "conditions_to_cover": ("sample crosscutting vein generations; date suitable vein minerals; reconstruct fluid pressure/temperature cycles; "
                                "compare with model period 58.3-147.6 yr and 1168.38 yr"),
        "independent_variables": "vein generation; mineral assemblage; structural offset",
        "primary_measurements": ("isotopic ages with uncertainties; crosscutting relations; paleostress; fluid-inclusion stratigraphy; "
                                 "episode count/open-duration estimate"),
        "controls": "multiple dating methods/minerals where possible; geological consistency checks; propagate age uncertainties",
        "decision_rule": ("Replace model periods/duty with independently constrained intervals; if no episodic high-permeability record is found, "
                          "fault-valve amplification is unsupported for that system"),
        "feeds_model_parameter": "period; open duration; duty cycle",
        "status": "not_started",
    },
    {
        "protocol_id": "P6",
        "gap_ids": "G6",
        "activity_type": "laboratory floc breakup/resuspension column + natural texture observation",
        "sample_or_system": "Ag2S flocs; natural electrum/Ag2S vein textures",
        "conditions_to_cover": ("shear 1-100 s^-1; settling column; re-entrainment velocity; compare with H=1 mm and G=100 s^-1; "
                                "natural electrum-rich bands 50-70 vol% and dendrites <0.1 mm to >10 cm"),
        "independent_variables": "shear rate; floc size/Df; settling height; fluid velocity",
        "primary_measurements": ("critical shear for breakup; resuspension threshold; effective capture/settling height; texture/particle-size transects"),
        "controls": "quiescent settling control; replicate runs; mass balance; image-analysis cross-check",
        "decision_rule": ("If breakup/resuspension occurs at G<=100 s^-1 or H_eff differs from 1 mm, replace constant sink and rerun Phase 13/15/17"),
        "feeds_model_parameter": "capture height H; breakup/resuspension terms",
        "status": "not_started",
    },
    {
        "protocol_id": "P7",
        "gap_ids": "G7",
        "activity_type": "hydrothermal flow-cell deposition experiment + natural microtexture transect",
        "sample_or_system": "Ag2S colloids in synthetic hydrothermal fluid; natural vein samples from Poshan/El Hilo-type systems",
        "conditions_to_cover": ("130 C (Poshan) and 273-397 C (El Hilo); with/without boiling or fluid mixing; acanthite stability below ~177 C"),
        "independent_variables": "temperature; boiling/mixing state; pH/sulfide; substrate",
        "primary_measurements": ("time-resolved turbidity/Ag concentration; trapped solid phase by XRD/HRTEM; attachment/growth rates; "
                                 "vein microtexture from wall to center"),
        "controls": "no-boiling/no-mixing blank; fluid-only blank; substrate-only blank; mass balance",
        "decision_rule": ("If no deposition occurs at 130 C without boiling/mixing, add and calibrate a local trigger; if deposition occurs, "
                          "quantify local sink and update model"),
        "feeds_model_parameter": "local deposition trigger; settling/growth sink",
        "status": "not_started",
    },
    {
        "protocol_id": "P8",
        "gap_ids": "G8",
        "activity_type": "fluid-inclusion/analogue-fluid Ag speciation and ore mass balance",
        "sample_or_system": "fluid inclusions and ore/vein samples from Poshan/El Hilo-type deposits; analogue hydrothermal fluids",
        "conditions_to_cover": ("total Ag ppb to <30 ppm reported; Poshan >1000 g/t Ag, 2533 t at 243 g/t, 1-5 cm veins; "
                                "El Hilo up to 0.2 wt% Au and 3.1 wt% Ag; model C0 10 mg/L, LHS 1-100 mg/L"),
        "independent_variables": "deposit/vein; fluid inclusion assemblage; particle size fraction",
        "primary_measurements": ("total Ag; particulate vs dissolved Ag fraction; particle-size distribution; ore grade/tonnage and vein volume; "
                                 "mass-balance integration"),
        "controls": "standard reference materials; procedural blanks; replicate microanalyses; independent assay cross-check",
        "decision_rule": ("If particulate Ag is <1 mg/L or no 5-25 nm component is found, recalibrate C0/r0; mass balance must close "
                          "separately for dissolved and particulate Ag"),
        "feeds_model_parameter": "C0; r0; initial particle-size distribution",
        "status": "not_started",
    },
]

# ---------------------------------------------------------------------------
# Falsification / model-adequacy criteria
# ---------------------------------------------------------------------------
criteria = [
    {
        "criterion_id": "FC1",
        "gap_ids": "G1",
        "test_observable": "natural salinity vs classical DLVO validity",
        "model_span_or_threshold": "0.2 mol/L DLVO upper limit; natural 0.9196 and 2.762-3.936 mol/kg",
        "threshold_source": "results/phase13_summary.json; literature/web_evidence_excerpts.json (barton2019)",
        "falsifies_or_rejects_if": ("Any classical DLVO alpha at natural salinity is presented as quantitative prediction; natural salinities "
                                    "exceed the 0.2 mol/L applicability limit, so measured CCC/alpha at natural salinity is required"),
        "status": "already_limited_by_existing_evidence",
    },
    {
        "criterion_id": "FC2",
        "gap_ids": "G2",
        "test_observable": ">1 um mass fraction at 10 mg/L, 130 C, 1800 s",
        "model_span_or_threshold": "0.00123-0.00310 (Df 2-3); 0.275 at 30 mg/L compact",
        "threshold_source": "results/phase15_summary.json; results/phase13_summary.json",
        "falsifies_or_rejects_if": ("Measured value at matched conditions falls outside 0.00123-0.00310 (Phase 15 bracket) or 0.275 "
                                    "(compact 30 mg/L baseline), requiring recalibration before use"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC3",
        "gap_ids": "G2",
        "test_observable": "fractal dimension and settling velocity at 1 um",
        "model_span_or_threshold": "Df 2-3; v_s 3.236e-7-6.472e-5 m/s",
        "threshold_source": "results/phase15_summary.json; results/phase15_settling_scaling.csv",
        "falsifies_or_rejects_if": "Measured Df outside 2-3 or v_s(1 um) outside the scanned range",
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC4",
        "gap_ids": "G3",
        "test_observable": "silica-stabilization shift of effective CCC",
        "model_span_or_threshold": "S_silica 1-100; S_T 0.5-2; alpha 2.26e-4-1",
        "threshold_source": "results/phase14_summary.json; results/phase17_summary.json",
        "falsifies_or_rejects_if": ("Measured CCC shift falls outside the scenario factors 1-100, or no shift occurs while a "
                                    "stabilization scenario is assumed"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC5",
        "gap_ids": "G4",
        "test_observable": "fast-path median T_eff and acceleration vs 2-D Darcy",
        "model_span_or_threshold": ("optimal median T_eff 6791.45-923200.37 s vs Darcy 1.596e10-3.192e11 s; "
                                    "derived acceleration 1.729e4-4.700e7"),
        "threshold_source": "results/phase17_summary.json; results/phase6_transit_mapping.csv; results/phase18_summary.json",
        "falsifies_or_rejects_if": ("Independent median fast-path T_eff >923200 s or effective fast-path acceleration outside "
                                    "1.729e4-4.700e7 without an alternative mechanism; a measured T_eff inside the range keeps the "
                                    "channelized scenario viable and its acceleration requirement stands"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC6",
        "gap_ids": "G4",
        "test_observable": "fast-flow fraction for target downstream yield 0.10",
        "model_span_or_threshold": "minimum fast-flow fraction 0.22445-0.33395",
        "threshold_source": "results/phase17_joint_fastflow_fraction.csv; results/phase17_summary.json",
        "falsifies_or_rejects_if": ("Measured fast-flow fraction <0.22445 and slow flow contributes negligibly, so target 0.10 cannot be "
                                    "reached within the tested two-population envelope"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC7",
        "gap_ids": "G5",
        "test_observable": "natural fault-valve recurrence and open duration",
        "model_span_or_threshold": "model intervals 58.3-147.6 yr and 1168.38 yr; Phase 6 open duration 93.10 yr/duty 0.07968",
        "threshold_source": "results/phase6_summary.json; literature/web_evidence_excerpts.json (bhuyan2026)",
        "falsifies_or_rejects_if": ("Independently dated natural record shows no episodic high-permeability events or incompatible recurrence/duty; "
                                    "until measured, all listed periods remain model values"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC8",
        "gap_ids": "G6",
        "test_observable": "floc breakup/resuspension at model shear and capture height",
        "model_span_or_threshold": "G=100 s^-1; H=1 mm constant first-order sink",
        "threshold_source": "results/phase6_summary.json; results/phase18_quantitative_anchors.csv",
        "falsifies_or_rejects_if": ("Measured critical shear for breakup/resuspension <=100 s^-1 or effective H differs from 1 mm; constant sink "
                                    "assumption is invalid"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC9",
        "gap_ids": "G7",
        "test_observable": "deposition at 130 C without boiling/mixing",
        "model_span_or_threshold": "passive settling only; acanthite stable below ~177 C",
        "threshold_source": "results/phase18_evidence_gap_matrix.csv; literature/fulltext_evidence_excerpts.json (ag2024)",
        "falsifies_or_rejects_if": ("No deposition occurs without boiling/mixing, showing passive-settling-only model is incomplete for local trap"),
        "status": "awaiting_measurement",
    },
    {
        "criterion_id": "FC10",
        "gap_ids": "G8",
        "test_observable": "particulate Ag concentration and size distribution",
        "model_span_or_threshold": "baseline C0=10 mg/L; LHS 1-100 mg/L; r0=5 nm",
        "threshold_source": "results/phase10_summary.json; results/phase12_parameter_table.csv",
        "falsifies_or_rejects_if": ("Measured particulate Ag <1 mg/L (below LHS lower bound) or no 5-25 nm component; baseline C0/r0 must be recalibrated"),
        "status": "awaiting_measurement",
    },
]

# ---------------------------------------------------------------------------
# Source register and summary
# ---------------------------------------------------------------------------
gap_use = {}
for g in gaps:
    for sid in g["evidence_source_ids"].split(";"):
        gap_use.setdefault(sid, []).append(g["gap_id"])
source_rows = []
for s in SOURCES:
    source_rows.append({
        "source_id": s["id"],
        "title": s["title"],
        "year": s["year"],
        "doi": s.get("doi", ""),
        "source_type": s.get("source_type", ""),
        "n_saved_excerpts": len(s["excerpts"]),
        "used_in_gaps": ";".join(gap_use.get(s["id"], [])),
    })
write_csv(RES / "phase18_source_register.csv", source_rows)

gap_csv_rows = []
for g in gaps:
    row = dict(g)
    gap_csv_rows.append(row)
write_csv(RES / "phase18_evidence_gap_matrix.csv", gap_csv_rows)
write_csv(RES / "phase18_validation_protocol.csv", protocols)
write_csv(RES / "phase18_falsification_criteria.csv", criteria)

# Quote audit: ensure each verified_quotes entry is an exact substring of the corresponding saved excerpt.
quote_checks = 0
quote_mismatches = []
for g in gaps:
    for part in g["verified_quotes"].split(" || "):
        marker, quote = part.split("] ", 1)
        sid, idx = marker[1:].rsplit("#", 1)
        idx = int(idx)
        quote_checks += 1
        if quote not in SOURCE_BY_ID[sid]["excerpts"][idx]:
            quote_mismatches.append((g["gap_id"], sid, idx))
assert quote_checks > 0 and not quote_mismatches

summary = {
    "n_sources": len(SOURCES),
    "n_saved_excerpts": N_EXCERPTS,
    "n_gaps": len(gaps),
    "n_protocols": len(protocols),
    "n_falsification_criteria": len(criteria),
    "n_quote_checks": quote_checks,
    "n_quote_mismatches": len(quote_mismatches),
    "all_protocols_not_started": all(p["status"] == "not_started" for p in protocols),
    "priorities": {p: sum(1 for g in gaps if g["priority"] == p) for p in ["P1", "P2", "P3"]},
    "model_anchors": {
        "dlvo_upper_limit_M": P13["salinity_validity"]["dlvo_upper_M"],
        "poshan_early_salinity_mol_per_kg": P13["salinity_validity"]["poshan_early_mol_per_kg"],
        "elhilo_salinity_mol_per_kg": [P13["salinity_validity"]["elhilo_13.9_mol_per_kg"],
                                       P13["salinity_validity"]["elhilo_18.7_mol_per_kg"]],
        "phase14_ccc_anchor_M": P14["ccc_base_M_NaNO3"],
        "phase14_alpha_scenario_range": [ALPHA_SCEN_MIN, ALPHA_SCEN_MAX],
        "phase15_Df_range": [min(P15["Df_values"]), max(P15["Df_values"])],
        "phase15_settling_1um_m_per_s": [min(VS_DF2, VS_DF3), max(VS_DF2, VS_DF3)],
        "phase15_gt1um_10mgL_range": [P15["aggregation_10mgL"]["gt1um_min"], P15["aggregation_10mgL"]["gt1um_max"]],
        "phase13_gt1um_30mgL_compact": P13["aggregation_30mgL"]["gt1um_alpha1"],
        "phase17_joint_yield_range": P17["union_max_yield_range"],
        "phase17_joint_T_eff_range_s": P17["union_median_T_eff_range_s"],
        "phase6_T2D_range_s": [T2D_MIN, T2D_MAX],
        "derived_acceleration_range": [DERIVED_ACCEL_MIN, DERIVED_ACCEL_MAX],
        "derived_T_eff_over_Darcy_ratio_range": [DERIVED_RATIO_MIN, DERIVED_RATIO_MAX],
        "phase17_fastflow_fraction_target_0.10_range": [FF10_MIN, FF10_MAX],
        "phase6_period_yr": P6["darcy"]["period_mean_yr"],
        "phase6_open_duration_yr": P6["darcy"]["open_dur_mean_yr"],
        "phase6_duty": P6["darcy"]["duty_mean"],
        "bhuyan_period_range_yr": [58.3, 147.6],
        "model_C0_baseline_mg_L": P6["C0_mg_L"],
        "model_C0_LHS_range_mg_L": P10["conversions"]["model_C0_lhs_range_mg_per_L"],
        "capture_H_m": P6["capture_H_m"],
        "G_mean_per_s": P6["G_mean_per_s"],
    },
    "note": ("Evidence-gap matrix and pre-registered validation protocol compiled from verified saved excerpts and "
             "saved results; no new experiments, citations or measurements; all protocols not started."),
    "runtime_s": 0.0,
}
(RES / "phase18_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    t0 = time.time()
    summary["runtime_s"] = time.time() - t0
    (RES / "phase18_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in [
        "n_sources", "n_saved_excerpts", "n_gaps", "n_protocols",
        "n_falsification_criteria", "n_quote_checks", "n_quote_mismatches",
        "all_protocols_not_started", "priorities"]}, indent=2))
    print("wrote phase18 evidence-gap matrix, protocol, anchors, criteria, source register")
