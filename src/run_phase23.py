"""Phase 23: T1 pilot scaling - sediment-hosted colloidal sulfide settling vs
advection regime screening.

Uses existing Phase 15 Ag2S fractal-floc settling velocities and Phase 13
Ag-benchmark fluid properties only. Flow velocity, path length and settling
depth grids are illustrative parameter scenarios, NOT natural measurements.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "results"

with (RES / "phase15_settling_scaling.csv").open(encoding="utf-8") as f:
    settling = list(csv.DictReader(f))
p13 = json.loads((RES / "phase13_summary.json").read_text(encoding="utf-8"))
rho_f = p13["benchmark"]["rho_f_kg_m3"]
mu = p13["benchmark"]["mu_Pa_s"]

L_GRID = [10.0, 100.0, 1000.0]
H_GRID = [0.1, 1.0, 10.0]
U_GRID = [1e-9, 1e-8, 1e-7, 1e-6, 1e-5]
SEC_PER_YR = 365.25 * 86400.0


def write_csv(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


particle_rows = []
threshold_rows = []
grid_rows = []

for s in settling:
    df = float(s["Df"])
    r_nm = float(s["r_nm"])
    r_m = r_nm * 1e-9
    vs = float(s["settling_velocity_m_per_s"])
    rho_eff = float(s["rho_eff_kg_m3"])
    re = rho_f * vs * (2.0 * r_m) / mu
    stokes_flag = re <= 0.1
    particle_rows.append({
        "Df": df,
        "r_nm": r_nm,
        "rho_eff_kg_m3": rho_eff,
        "settling_velocity_m_per_s": vs,
        "Re_at_Ag130C_benchmark": re,
        "within_stokes_Re_le_0.1": stokes_flag,
        "settling_timescale_H1m_s": 1.0 / vs,
        "settling_timescale_H1m_yr": (1.0 / vs) / SEC_PER_YR,
    })
    for L in L_GRID:
        for H in H_GRID:
            # C/C0 = exp(-St), St = v_s * L / (u * H)
            # F=0.5 at St=ln2; F=0.9 at St=ln10
            u50 = vs * L / (H * math.log(2.0))
            u90 = vs * L / (H * math.log(10.0))
            threshold_rows.append({
                "Df": df,
                "r_nm": r_nm,
                "L_m": L,
                "H_m": H,
                "settling_velocity_m_per_s": vs,
                "u_50pct_deposition_m_per_s": u50,
                "u_90pct_deposition_m_per_s": u90,
                "within_stokes_Re_le_0.1": stokes_flag,
            })
    for L in L_GRID:
        for H in H_GRID:
            for u in U_GRID:
                St = vs * L / (u * H)
                F = 1.0 - math.exp(-St)
                grid_rows.append({
                    "Df": df,
                    "r_nm": r_nm,
                    "L_m": L,
                    "H_m": H,
                    "u_m_per_s": u,
                    "Stokes_number_St": St,
                    "deposited_fraction_over_L": F,
                    "within_stokes_Re_le_0.1": stokes_flag,
                })

write_csv(RES / "phase23_particle_settling_scales.csv", particle_rows)
write_csv(RES / "phase23_threshold_velocities.csv", threshold_rows)
write_csv(RES / "phase23_settling_advection_grid.csv", grid_rows)

# Reference scenario summary: L=1000 m, H=10 m, u=1e-7 m/s (all illustrative)
ref = [r for r in grid_rows if r["L_m"] == 1000.0 and r["H_m"] == 10.0 and r["u_m_per_s"] == 1e-7]
ref_summary = {}
for r in ref:
    key = f"Df{r['Df']:g}_r{r['r_nm']:g}nm"
    ref_summary[key] = {
        "St": r["Stokes_number_St"],
        "deposited_fraction": r["deposited_fraction_over_L"],
    }

# Pick a few illustrative thresholds for summary
thresh_lookup = {(r["Df"], r["r_nm"], r["L_m"], r["H_m"]): r for r in threshold_rows}


def th(df, r, L, H):
    x = thresh_lookup[(df, r, L, H)]
    return {
        "u_50pct_deposition_m_per_s": x["u_50pct_deposition_m_per_s"],
        "u_90pct_deposition_m_per_s": x["u_90pct_deposition_m_per_s"],
    }


summary = {
    "candidate": "T1 sediment-hosted colloidal sulfide fallout",
    "analysis_type": "pilot settling-vs-advection scaling; no new measurements",
    "no_new_measurements": True,
    "source_data": {
        "settling_velocities": "results/phase15_settling_scaling.csv",
        "fluid_properties": "results/phase13_summary.json (Ag 130C benchmark; not sediment-hosted brine calibration)",
    },
    "assumptions": {
        "geometry": "plug-flow layer of thickness H; removal dC/dx = -(v_s/(u H)) C",
        "Stokes_number": "St = v_s * L / (u * H); deposited fraction = 1 - exp(-St)",
        "u50": "u for 50% deposition over L = v_s * L / (H * ln 2)",
        "u90": "u for 90% deposition over L = v_s * L / (H * ln 10)",
        "grid": {"L_m": L_GRID, "H_m": H_GRID, "u_m_per_s": U_GRID},
        "illustrative_not_natural": True,
    },
    "n_particle_classes": len(particle_rows),
    "n_grid_rows": len(grid_rows),
    "stokes_warning_classes": [
        {"Df": r["Df"], "r_nm": r["r_nm"], "Re": r["Re_at_Ag130C_benchmark"]}
        for r in particle_rows if not r["within_stokes_Re_le_0.1"]
    ],
    "reference_scenario_L1000m_H10m_u1e-7": ref_summary,
    "selected_thresholds_L1000m_H10m": {
        "Df2_r5nm": th(2.0, 5.0, 1000.0, 10.0),
        "Df2_r100nm": th(2.0, 100.0, 1000.0, 10.0),
        "Df2_r1000nm": th(2.0, 1000.0, 1000.0, 10.0),
        "Df3_r5nm": th(3.0, 5.0, 1000.0, 10.0),
        "Df3_r100nm": th(3.0, 100.0, 1000.0, 10.0),
        "Df3_r1000nm": th(3.0, 1000.0, 1000.0, 10.0),
    },
    "falsifiable_predictions": [
        "If colloidal fallout dominates a sediment-hosted deposit, coarse/compact flocs should deposit more proximally than fine/porous ones for a given flow/depth scenario.",
        "Measured fluid flow velocity, path length and depositional depth can be inserted into St = v_s L/(u H) to predict the deposited size/density class; if natural sorting contradicts this, a single passive-fallout mechanism is inadequate.",
        "If observed basinal flow velocities are far above u50 for all observed particle classes, particles remain suspended and local deposition requires aggregation/chemical trapping/flow stagnation.",
    ],
    "limitations": [
        "No natural flow velocity, path length or water depth measurements were added; grids are scenarios.",
        "Settling velocities come from the Ag2S 130 C fractal-floc proxy and compact mass grid, not sediment-hosted brine calibration.",
        "Large aggregates (Re > 0.1 in the Ag-benchmark fluid) are flagged; Stokes settling is not valid there.",
        "Plug-flow layer model ignores turbulence, resuspension, floc breakup, chemical reaction and variable permeability.",
    ],
}
(RES / "phase23_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

print(f"wrote Phase 23 T1 scaling: {len(particle_rows)} particle classes, {len(grid_rows)} grid rows")
print("Stokes warning classes:", summary["stokes_warning_classes"])
print("reference L=1000m H=10m u=1e-7:", json.dumps(ref_summary, indent=1))
