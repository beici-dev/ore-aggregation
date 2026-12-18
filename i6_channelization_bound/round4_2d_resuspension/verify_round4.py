"""Tight-tolerance validation and natural-geometry comparison tables for round 4."""
from __future__ import annotations
import sys, pathlib, math, json
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_2d_resuspension as r4

RES = HERE / "results"
stream = pd.read_csv(RES / "round4_streamlines_2d.csv")
T_arr = []
H_arr = []
meta = []
for phi in r4.PHIS:
    sc = phi / r4.PHI_REF
    for _, r in stream.iterrows():
        T = float(r["T_ref_s_phi0.05"]) * sc
        H = float(r["tau_half_ref_s_phi0.05"]) * sc
        T_arr.append(T); H_arr.append(H); meta.append((phi, int(r.streamline), T, H))

def tight_eval(alpha, df, lam):
    cap = r4.CappedAggregation(alpha, df)
    rmass = cap.r_mass; keff = lam * cap.vs
    def rhs(t, state):
        w = np.maximum(state[:-1], 0.0); y = w / rmass
        agg_dw = rmass * cap.rhs(t, y); sink = keff * w
        return np.r_[agg_dw - sink, float(np.sum(sink))]
    times = np.unique(np.r_[np.array(T_arr), np.array(H_arr)])
    y0 = np.zeros(r4.N_BINS + 1); y0[0] = 1.0
    sol = solve_ivp(rhs, (0.0, float(times[-1])), y0, method="LSODA",
                    t_eval=times, rtol=1e-8, atol=1e-11)
    B = sol.y[-1]; merr = float(np.max(np.abs(sol.y[:-1].sum(axis=0) + B - 1.0)))
    bmap = dict(zip(times.tolist(), B.tolist()))
    rows = {}
    for phi in r4.PHIS:
        vals = []
        Bt = []
        for p_, sid, T, H in meta:
            if p_ != phi: continue
            vals.append(bmap[T] - bmap[H]); Bt.append(bmap[T])
        rows[phi] = (float(np.mean(vals)), float(np.mean(Bt)))
    return rows, merr

opt = pd.read_csv(RES / "round4_optima.csv")
scan = pd.read_csv(RES / "round4_lambda_scan.csv")
cases = [
    ("global_best", 0.000226, 2.0, 2.1134890398366478e-07),
    ("df2_phi05", 0.0705, 2.0, 2.1134890398366478e-08),
    ("df3_phi05", 0.0705, 3.0, 3.548133892335753e-13),
    ("df3_phi005", 0.000226, 3.0, 1.0e-12),
    ("no_res_H1mm_phi05", 0.0705, 2.0, 1000.0),
]
out = []
for name, alpha, df, lam in cases:
    rows, merr = tight_eval(alpha, df, lam)
    for phi, (y, Bt) in rows.items():
        out.append({"case": name, "alpha": alpha, "Df": df, "lambda_m-1": lam,
                    "phi": phi, "mean_y_down_tight": y, "mean_B_total_tight": Bt,
                    "mass_error_tight": merr})
pd.DataFrame(out).to_csv(RES / "round4_tight_validation.csv", index=False, encoding="utf-8")
print(pd.DataFrame(out).groupby("case").agg(ymin=("mean_y_down_tight","min"),ymax=("mean_y_down_tight","max"),merr=("mass_error_tight","max")).to_string())

# Model L/b baseline table from round 3
sh = pd.read_csv(HERE.parent / "results" / "pilot_i6_shear_peaks.csv")
base = sh[(sh.C0_mg_L == 10.0) & (sh.H_m == 1e-3)]
rows = []
for G, sub in base.groupby("G_s-1"):
    rows.append({"G_s-1": float(G), "Lb_min": float(sub.L_over_b.min()),
                 "Lb_max": float(sub.L_over_b.max())})
pd.DataFrame(rows).to_csv(RES / "round4_L_over_b_model.csv", index=False, encoding="utf-8")

# Natural geometry comparison table (literature values)
nat = [
    {"case": "Poshan Ag-Pb-Zn veins", "L_m_min": 1000.0, "L_m_max": 5000.0,
     "b_m_min": 0.01, "b_m_max": 0.05, "Lb_min": 1000.0/0.05, "Lb_max": 5000.0/0.01,
     "source": "Chai et al. 2024, Nat Commun 15:10245, DOI 10.1038/s41467-024-54726-9 (vein thickness 1-5 cm; length not reported; L=1-5 km borrowed from published epithermal vein districts: Osilo 1-3 km, Kupol 1-5.5 km, Caylloma several km)"},
    {"case": "El Hilo bonanza zone", "L_m_min": 1000.0, "L_m_max": 5000.0,
     "b_m_min": 0.05, "b_m_max": 0.05, "Lb_min": 1000.0/0.05, "Lb_max": 5000.0/0.05,
     "source": "Cano et al. 2023, Sci Rep 13:14985, DOI 10.1038/s41598-023-41756-4 (bonanza ~5 cm wide; length not reported; L=1-5 km borrowed from published epithermal vein districts)"},
    {"case": "Caylloma epithermal veins", "L_m_min": 1000.0, "L_m_max": 5000.0,
     "b_m_min": 1.0, "b_m_max": 25.0, "Lb_min": 1000.0/25.0, "Lb_max": 5000.0/1.0,
     "source": "Echavarria et al. 2006, Econ Geol 101(4):843-863, DOI 10.2113/gsecongeo.101.4.843 (veins 1-25 m wide, several km long -> L=1-5 km numeric proxy; cyclic bands few mm-5 cm, ore bands up to 1 m)"},
    {"case": "Osilo epithermal veins", "L_m_min": 1000.0, "L_m_max": 3000.0,
     "b_m_min": 1.0, "b_m_max": 10.0, "Lb_min": 1000.0/10.0, "Lb_max": 3000.0/1.0,
     "source": "Simeone & Simmons 1999, Mineralium Deposita 34(7):705-717, DOI 10.1007/s001260050229 (veins extend 1-3 km, 1-10 m wide)"},
    {"case": "Kupol / Moroshka faults", "L_m_min": 1000.0, "L_m_max": 5500.0,
     "b_m_min": 0.01, "b_m_max": 0.05, "Lb_min": 1000.0/0.05, "Lb_max": 5500.0/0.01,
     "source": "Thomson et al. 2023, Econ Geol 118(1):93-122, DOI 10.5382/econgeo.4957 (Kupol fault 5.5 km long; shorter faults 1-2 km; widths not used; b column denotes narrow-vein proxy 1-5 cm)"},
]
pd.DataFrame(nat).to_csv(RES / "round4_natural_geometry.csv", index=False, encoding="utf-8")
print("saved validation and natural tables")
