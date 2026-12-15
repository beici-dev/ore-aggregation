"""Phase 21: T3 (clumped-isotope / particle-attachment carbonate) pilot
detection-power analysis and staged experimental design.

This is a statistical design calculation only: it uses no new measurements and
makes no claim about actual clumped-isotope precision or pathway offsets. All
detectable-offset scenarios are explicitly conditional on assumed precision
values.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
from statistics import NormalDist

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"
RES.mkdir(exist_ok=True)

ND = NormalDist()
ALPHA = 0.05
Z_CRIT = ND.inv_cdf(1.0 - ALPHA / 2.0)
POWERS = [0.8, 0.9]
NS = [3, 5, 8, 10, 15, 20]


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def multiplier(n, power, alpha=ALPHA):
    """Minimum detectable two-group difference in units of per-measurement SD.

    Two-sided normal test, equal n per group, known/assumed per-measurement SD
    sigma. MDS = (z_{1-alpha/2} + z_power) * sigma * sqrt(2/n).
    """
    zc = ND.inv_cdf(1.0 - alpha / 2.0)
    zp = ND.inv_cdf(power)
    return (zc + zp) * math.sqrt(2.0 / n)


def power_for_offset(n, delta_over_sigma, alpha=ALPHA):
    """Approximate power of two-sided two-group normal test."""
    zc = ND.inv_cdf(1.0 - alpha / 2.0)
    return ND.cdf(delta_over_sigma / math.sqrt(2.0 / n) - zc)


mult_rows = []
for power in POWERS:
    for n in NS:
        k = multiplier(n, power)
        mult_rows.append({
            "alpha_two_sided": ALPHA,
            "power": power,
            "n_per_group": n,
            "z_critical": round(Z_CRIT, 6),
            "z_power": round(ND.inv_cdf(power), 6),
            "min_detectable_difference_over_sigma": round(k, 4),
            "formula": "MDS/sigma = (z_{1-alpha/2}+z_power)*sqrt(2/n)",
        })
write_csv(RES / "phase21_detection_multipliers.csv", mult_rows)

# Illustrative precision scenarios ONLY (not measured laboratory precision).
SIGMA_SCENARIOS = [0.01, 0.02, 0.03]
scenario_rows = []
for sigma in SIGMA_SCENARIOS:
    for power in POWERS:
        for n in NS:
            k = multiplier(n, power)
            scenario_rows.append({
                "sigma_assumed_permil": sigma,
                "status": "hypothetical_precision_scenario_not_measurement",
                "alpha_two_sided": ALPHA,
                "power": power,
                "n_per_group": n,
                "min_detectable_offset_permil": round(k * sigma, 5),
            })
write_csv(RES / "phase21_scenario_thresholds.csv", scenario_rows)

# Heterogeneity penalty: sigma_total = sigma_analytical * sqrt(1 + r^2),
# r = sigma_between_sample / sigma_analytical.
hetero_rows = []
for r in [0.0, 0.5, 1.0, 2.0]:
    for n in [5, 10]:
        k = multiplier(n, 0.8)
        hetero_rows.append({
            "sigma_sample_over_sigma_analytical": r,
            "n_per_group": n,
            "power": 0.8,
            "min_detectable_offset_over_sigma_analytical": round(k * math.sqrt(1.0 + r * r), 4),
            "note": "extra sample/pathway heterogeneity inflates required offset",
        })
write_csv(RES / "phase21_heterogeneity_penalty.csv", hetero_rows)

# Power table for candidate standardized effects
power_rows = []
for n in [3, 5, 10]:
    for eff in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        power_rows.append({
            "n_per_group": n,
            "assumed_true_offset_over_sigma": eff,
            "approximate_power_alpha0.05_two_sided": round(power_for_offset(n, eff), 4),
            "minimum_offset_over_sigma_for_0.8_power": round(multiplier(n, 0.8), 4),
        })
write_csv(RES / "phase21_power_table.csv", power_rows)

# Staged pilot design (no measurements implied)
design = [
    {
        "step_id": "D1",
        "stage": "analytical_precision_calibration",
        "comparison": "homogeneous calcite standard replicates (measure lab sigma_analytical and drift)",
        "factors": "single standard; randomized measurement order across sessions",
        "n_replicates": 10,
        "primary_endpoints": "Delta47 (and Delta48 if available); replicate SD; session drift",
        "controls_blinding": "blind replicate IDs; include at least two analytical sessions",
        "decision_rule": ("Use measured sigma_analytical in phase21_detection_multipliers.csv. "
                          "Do not plug hypothetical values into experimental decisions."),
    },
    {
        "step_id": "D2",
        "stage": "pathway_synthesis_25C",
        "comparison": "classical ion-by-ion calcite growth vs ACC -> particle-attachment calcite at 25 C",
        "factors": "growth_pathway (2 levels); matched T, pH, solution composition and saturation state where possible",
        "n_replicates": 5,
        "primary_endpoints": "Delta47, delta18O, delta13C, Mg/Ca/Sr, SEM/EBSD texture, phase purity (no residual ACC)",
        "controls_blinding": "matched classical control; quenched ACC precursor control; randomized blind isotope run order",
        "decision_rule": ("Pre-register equivalence/negligibility margin MDS from D1 sigma and n=5. "
                          "Signal detected only if pathway difference > MDS with 95% CI excluding 0; "
                          "no detectable effect if 95% CI lies within +/-MDS."),
    },
    {
        "step_id": "D3",
        "stage": "pathway_synthesis_50C",
        "comparison": "same two pathways at 50 C (temperature interaction/replication)",
        "factors": "growth_pathway (2 levels); temperature 50 C; matched chemistry",
        "n_replicates": 5,
        "primary_endpoints": "Delta47, delta18O, delta13C, Mg/Ca/Sr, texture",
        "controls_blinding": "same as D2; include D2 batch as inter-run check",
        "decision_rule": "Pathway effect must persist across temperatures or show a pre-registered interaction; otherwise treat as temperature/kinetic artefact.",
    },
    {
        "step_id": "D4",
        "stage": "mixing_linearity_calibration",
        "comparison": "physical mixtures of ACC-derived and classical calcite at mass fractions 0, 0.25, 0.5, 0.75, 1.0",
        "factors": "mixture_fraction (5 levels); n=3 per level",
        "n_replicates": 3,
        "primary_endpoints": "Delta47 vs mixing fraction; linearity; endmember contrast",
        "controls_blinding": "independent gravimetric preparation; blind run order",
        "decision_rule": "If endmember offset is not recovered linearly above MDS, a simple mixing diagnostic fails and T3 needs a different observable or stops.",
    },
    {
        "step_id": "D5",
        "stage": "natural_archive_screening",
        "comparison": "texture-stratified natural carbonates (e.g., travertine/speleothem/micrite-cement transects)",
        "factors": "depositional setting and texture class; pilot n=3 per class",
        "n_replicates": 3,
        "primary_endpoints": "Delta47, delta18O, delta13C, trace elements, SEM/CL texture; estimate sample heterogeneity sigma_sample",
        "controls_blinding": "paired texture classes within same hand sample/transect; evaluate diagenetic screening before pathway attribution",
        "decision_rule": ("Only proceed to a pathway claim if natural offset exceeds laboratory MDS adjusted for measured sample heterogeneity "
                          "and survives diagenesis screening; otherwise report null/inconclusive result."),
    },
    {
        "step_id": "D6",
        "stage": "pre_registered_decision_gate",
        "comparison": "synthesis of D1-D5 according to pre-registered MDS/CI rules",
        "factors": "not applicable",
        "n_replicates": "fixed by D1-D5",
        "primary_endpoints": "effect size with 95% CI vs pre-registered MDS; robustness across T and textures",
        "controls_blinding": "analysis plan fixed before unblinding",
        "decision_rule": ("Pass to natural archive only if D2/D3 show pathway effect > MDS and D4 mixing linearity holds; "
                          "kill/reframe T3 if no pathway offset is detectable at feasible n or if natural heterogeneity/diagenesis swamps it."),
    },
]
write_csv(RES / "phase21_t3_design_matrix.csv", design)

# Summary
summary = {
    "candidate": "T3 clumped-isotope and trace-element biases of particle-attachment carbonate growth",
    "phase20_reference": "results/phase20_opportunity_portfolio.csv (idea_id T3)",
    "analysis_type": "statistical design / detection-power analysis only; no new measurements",
    "no_new_measurements": True,
    "assumptions": {
        "test": "two-sided two-group normal approximation (equal n per group)",
        "alpha": ALPHA,
        "powers": POWERS,
        "n_per_group_grid": NS,
        "per_measurement_sd": "sigma_analytical (to be measured in D1) or conditional scenario",
        "formula_mds": "MDS = (z_{1-alpha/2}+z_power)*sigma*sqrt(2/n)",
        "formula_power": "power = Phi(delta/(sigma*sqrt(2/n)) - z_{1-alpha/2})",
        "heterogeneity_extension": "sigma_total = sigma_analytical*sqrt(1+r^2), r=sigma_sample/sigma_analytical",
    },
    "key_multipliers": {
        f"n{n}_power{int(p*100)}": round(multiplier(n, p), 4)
        for n in [3, 5, 10] for p in POWERS
    },
    "scenario_sigma_permil": SIGMA_SCENARIOS,
    "scenario_label": "hypothetical precision scenarios only; not measured laboratory precision",
    "design_steps": [d["step_id"] for d in design],
    "decision_gate": ("Measure D1 sigma first; compute MDS for planned n; pathway effect must exceed MDS with 95% CI excluding 0; "
                      "natural archive must exceed MDS adjusted for sample heterogeneity and pass diagenesis screening."),
    "limitations": [
        "No measurements were made; sigma values and offsets are conditional scenarios, not data.",
        "Normal approximation ignores non-normal errors, heteroscedasticity and multiple-testing corrections.",
        "Statistical detectability does not establish a geochemical mechanism or publication-level novelty.",
        "Natural carbonate heterogeneity and diagenesis may dominate and require separate variance estimates (D5).",
    ],
}
(RES / "phase21_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"wrote Phase 21 T3 design: alpha={ALPHA}, multipliers n=3,5,10:")
for n in [3, 5, 10]:
    print(f"  n={n}: power0.8 k={multiplier(n, 0.8):.4f}, power0.9 k={multiplier(n, 0.9):.4f}")
print("scenario sigma (hypothetical, permil):", SIGMA_SCENARIOS)
