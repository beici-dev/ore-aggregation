"""Round 4: 2-D Darcy open-valve flow field + particle transport/resuspension pilot.

Purpose
-------
Test the core I6 falsification condition: can a 2-D Darcy fault-valve flow field
with resuspension suppress enough upstream retention to yield >0.10 of the
injected particle mass in the downstream half of the flow path at natural
transit times, without adding sub-grid channelization?

Model overview
--------------
1. Re-solve the Phase 6 steady single-phase 2-D Darcy open-valve field on its
   140 x 80 grid (h = 100 m) with open-fault permeability 1000*k_bg. Because
   Phase 6 saved cycle statistics rather than transient open-phase pressure
   snapshots, the steady field is linearly scaled so its mid-fault Darcy flux
   equals the Phase 6 late-cycle open-phase mean (2.5064866686e-9 m/s). This is
   a representative open-valve flow geometry, not an exact transient average.
2. Trace a bundle of streamlines from the bottom fault inlet to the top exit
   and record their transit time and half-path time (pore velocity = q/phi).
3. Along each streamline, use the same 48-bin sectional Smoluchowski
   aggregation model and fractal settling-velocity proxy as Phase 15/17, with
   a mass-conserving capped top bin (products >= r_max are retained at r_max
   instead of being lost numerically).
4. Deposition / resuspension / permanent burial are represented by a
   quasi-steady local balance between mobile, reversibly deposited and
   permanently buried mass:
       mobile sink   k_eff,i = f_perm * v_s(r_i) / H,
       f_perm = k_b / (k_r + k_b),
   where k_r is the resuspension rate and k_b the permanent-burial/cementation
   rate. Because f_perm and H enter only through lambda = f_perm/H, the scan is
   performed over lambda and converted to f_perm = lambda*H afterwards.
5. Downstream-half yield for one streamline is B(T) - B(tau_half), where B is
   cumulative permanent burial along the parcel path. Results are averaged
   over streamlines for each porosity phi.

This is an exploratory, uncalibrated reduced-order model, not a natural-deposit
prediction. It treats a steady continuous plume along streamlines and does not
resolve transient pulse arrival, fracture-scale shear, 2-D dispersion, or
size-dependent resuspension.
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import sys
import time

import numpy as np
import pandas as pd
import scipy.sparse.linalg as spla
from scipy.integrate import solve_ivp
from scipy.interpolate import RegularGridInterpolator

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
HERE = pathlib.Path(__file__).resolve().parent
RES = HERE / "results"
RES.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
import aggregation as agg  # noqa: E402
import darcy_valve as dv  # noqa: E402

# Base physical constants (Ag 130 C baseline, same as Phase 17 / rounds 1-3)
KB = 1.380649e-23
T_K = 403.15
MU = 2.414e-5 * 10.0 ** (247.8 / (T_K - 140.0))
RHO_P, RHO_F, GRAV, R0 = 7200.0, 934.0, 9.81, 5e-9
C0 = 0.01  # kg/m3 = 10 mg/L
G_SHEAR = 100.0  # s^-1, Phase 6 illustrative mean shear
N_BINS = 48
R_MAX = 1e-3
ALPHAS = [2.26e-4, 0.0705, 0.3, 1.0]
DFS = [2.0, 3.0]
PHIS = [0.005, 0.01, 0.02, 0.05, 0.1]
PHI_REF = 0.05
Q_MID_TARGET = 2.506486668609249e-9  # Phase 6 late-cycle open-phase mean


def write_csv(path: pathlib.Path, rows: list[dict]) -> None:
    if not rows:
        return
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def build_field_and_streamlines() -> tuple[pd.DataFrame, dict]:
    g = dv.make_grid(h=100.0)
    m = dv.fault_mask(g, dip=60.0, width=300.0)
    k_open = np.full(m.shape, dv.K_BG)
    k_open[m] = 1000.0 * dv.K_BG
    A, _ = dv.assemble(g, k_open)
    q0 = 0.5 / dv.MMYR
    src = np.zeros((g["nz"], g["nx"]))
    src[-1, :] = q0 * g["h"]
    p = spla.spsolve(A.tocsc(), src.ravel()).reshape(g["nz"], g["nx"])
    qtop = (k_open[0, :] / dv.MU) * p[0, :] / (g["h"] / 2.0)
    mass_balance = float(qtop.sum() * g["h"] / (q0 * g["W"]))
    h, nx, nz = g["h"], g["nx"], g["nz"]
    qh = dv.harm(k_open[:, :-1], k_open[:, 1:]) / dv.MU
    qv = dv.harm(k_open[:-1, :], k_open[1:, :]) / dv.MU
    qx = qh * (p[:, :-1] - p[:, 1:]) / h
    wz = qv * (p[1:, :] - p[:-1, :]) / h
    jm = nz // 2
    mid_cols = m[jm - 1, :] | m[jm, :]
    qmid0 = float(np.abs(qv[jm - 1, mid_cols] *
                          (p[jm, mid_cols] - p[jm - 1, mid_cols]) / h).mean())
    scale = Q_MID_TARGET / qmid0
    ux = np.zeros((nz, nx))
    uy = np.zeros((nz, nx))
    ux[:, 1:-1] = 0.5 * (qx[:, :-1] + qx[:, 1:])
    ux[:, 0], ux[:, -1] = qx[:, 0], qx[:, -1]
    uy[1:-1, :] = 0.5 * (wz[:-1, :] + wz[1:, :])
    uy[0, :], uy[-1, :] = wz[0, :], wz[-1, :]
    ux *= scale
    uy *= scale
    xc = (np.arange(nx) + 0.5) * h
    yc = g["D"] - (np.arange(nz) + 0.5) * h
    fx = RegularGridInterpolator((yc[::-1], xc), ux[::-1, :],
                                 bounds_error=False, fill_value=np.nan)
    fy = RegularGridInterpolator((yc[::-1], xc), uy[::-1, :],
                                 bounds_error=False, fill_value=np.nan)

    def vel(x, y):
        return (float(fx(np.array([[y, x]]))[0] / PHI_REF),
                float(fy(np.array([[y, x]]))[0] / PHI_REF))

    rows = []
    for x0 in np.linspace(9160.0, 9400.0, 11):
        x, y, t, arc = float(x0), 100.0, 0.0, 0.0
        pts = [(x, y, t, arc)]
        steps = 0
        for steps in range(200000):
            vx, vy = vel(x, y)
            if not (math.isfinite(vx) and math.isfinite(vy)):
                break
            vm = math.hypot(vx, vy)
            if vm <= 0:
                break
            dt = min(0.15 * h / vm, 5.0e9)
            vx2, vy2 = vel(x + 0.5 * vx * dt, y + 0.5 * vy * dt)
            xn, yn = x + vx2 * dt, y + vy2 * dt
            arc += math.hypot(xn - x, yn - y)
            x, y, t = xn, yn, t + dt
            if y >= 7900.0 or x <= 0.0 or x >= 14000.0:
                pts.append((x, y, t, arc))
                break
            if steps % 5 == 0:
                pts.append((x, y, t, arc))
        th = float("nan")
        for i in range(1, len(pts)):
            if pts[i][3] >= 0.5 * arc:
                f0 = (pts[i][3] - 0.5 * arc) / max(pts[i][3] - pts[i - 1][3], 1e-12)
                th = pts[i - 1][2] + f0 * (pts[i][2] - pts[i - 1][2])
                break
        rows.append({
            "streamline": len(rows), "start_x_m": float(x0),
            "end_x_m": float(x), "end_y_m": float(y),
            "path_length_m": float(arc), "T_ref_s_phi0.05": float(t),
            "T_ref_yr_phi0.05": float(t / dv.SEC_YR),
            "tau_half_ref_s_phi0.05": th, "half_time_fraction": th / t,
            "steps": steps,
        })
    df = pd.DataFrame(rows)
    df.to_csv(RES / "round4_streamlines_2d.csv", index=False, encoding="utf-8")
    info = {
        "grid": {"W_m": g["W"], "D_m": g["D"], "h_m": h,
                 "nx": nx, "nz": nz},
        "steady_qmid_m_s": qmid0, "scale_to_phase6_qmid": scale,
        "mass_balance_out_in": mass_balance,
        "n_streamlines": len(df),
        "T_ref_yr_range": [float(df["T_ref_yr_phi0.05"].min()),
                           float(df["T_ref_yr_phi0.05"].max())],
        "path_length_m_range": [float(df.path_length_m.min()),
                                float(df.path_length_m.max())],
        "half_fraction_range": [float(df.half_time_fraction.min()),
                                float(df.half_time_fraction.max())],
        "T_range_s_all_phi": [float(df["T_ref_s_phi0.05"].min() * PHIS[0] / PHI_REF),
                              float(df["T_ref_s_phi0.05"].max() * PHIS[-1] / PHI_REF)],
        "shear_rate_s-1": float(G_SHEAR),
        "note": "representative steady open-valve field scaled to Phase 6 q_mid_mean",
    }
    return df, info


class CappedAggregation:
    """48-bin aggregation model with mass-conserving cap into the top bin."""

    def __init__(self, alpha: float, df: float):
        p = agg.ModelParams(
            alpha=alpha, G=G_SHEAR, C0=C0, n_bins=N_BINS, r_max=R_MAX,
            fractal_dimension=df, T=T_K, mu=MU, rho_p=RHO_P, rho_f=RHO_F, r0=R0)
        self.p = p
        self.model = agg.AggregationModel(p)
        self.r_mass = self.model.m / self.model.m[0]
        self.vs = agg.settling_velocity(self.model.r, p)
        m = self.model.m
        beta = self.model.beta
        n0 = self.model.n0
        N = len(m)
        I, J, fac = [], [], []
        for i in range(N):
            for j in range(i, N):
                v = m[i] + m[j]
                if v >= m[-1]:
                    I.append(i); J.append(j)
                    fac.append(beta[i, j] * (0.5 if i == j else 1.0) *
                               (v / m[-1]) * n0)
        self.I = np.array(I)
        self.J = np.array(J)
        self.fac = np.array(fac)

    def rhs(self, t: float, y: np.ndarray) -> np.ndarray:
        n = np.maximum(y, 0.0)
        out = self.model.rhs(t, y)
        out[-1] += float(np.sum(self.fac * n[self.I] * n[self.J]))
        return out


def solve_lambda(cap: CappedAggregation, lam: float, t_eval: np.ndarray):
    """Integrate mobile bins + cumulative permanent burial B(t)."""
    r_mass = cap.r_mass
    keff = lam * cap.vs

    def rhs(t, state):
        w = np.maximum(state[:-1], 0.0)
        y = w / r_mass
        agg_dw = r_mass * cap.rhs(t, y)
        sink = keff * w
        return np.r_[agg_dw - sink, float(np.sum(sink))]

    y0 = np.zeros(N_BINS + 1)
    y0[0] = 1.0
    sol = solve_ivp(rhs, (0.0, float(t_eval[-1])), y0, method="LSODA",
                    t_eval=t_eval, rtol=1e-7, atol=1e-10)
    if not sol.success:
        raise RuntimeError(sol.message)
    B = sol.y[-1]
    mobile = sol.y[:-1].sum(axis=0)
    mass_err = float(np.max(np.abs(mobile + B - 1.0)))
    return B, mass_err


def evaluate_yields(stream: pd.DataFrame, cap: CappedAggregation,
                    lam: float, times_by_phi: dict):
    T_arr = []
    H_arr = []
    meta = []
    for phi in PHIS:
        scale = phi / PHI_REF
        for _, r in stream.iterrows():
            T = float(r["T_ref_s_phi0.05"]) * scale
            H = float(r["tau_half_ref_s_phi0.05"]) * scale
            T_arr.append(T); H_arr.append(H)
            meta.append((phi, int(r["streamline"]), T, H))
    T_arr = np.array(T_arr); H_arr = np.array(H_arr)
    times = np.unique(np.r_[T_arr, H_arr])
    B, mass_err = solve_lambda(cap, lam, times)
    bmap = dict(zip(times.tolist(), B.tolist()))
    rows = []
    for phi in PHIS:
        vals = []
        Btot = []
        for (p_, sid, T, H) in meta:
            if p_ != phi:
                continue
            bT = bmap[T]; bh = bmap[H]
            vals.append(bT - bh)
            Btot.append(bT)
        rows.append({
            "phi": phi, "mean_y_down": float(np.mean(vals)),
            "min_y_down": float(np.min(vals)), "max_y_down": float(np.max(vals)),
            "mean_B_total": float(np.mean(Btot)),
            "mass_error": mass_err,
        })
    return rows


def main():
    t0 = time.time()
    stream, field_info = build_field_and_streamlines()
    print("streamlines", len(stream), field_info, flush=True)

    # lambda scan: effective permanent-retention parameter lambda = f_perm / H
    lam_coarse = np.unique(np.r_[np.logspace(-12, -2, 41),
                                 [0.1, 1.0, 10.0, 100.0, 1000.0]])
    scan_rows = []
    summary_by_series = {}
    for alpha in ALPHAS:
        for df in DFS:
            cap = CappedAggregation(alpha, df)
            best = {}
            for lam in lam_coarse:
                vals = evaluate_yields(stream, cap, lam, None)
                for r in vals:
                    row = {"alpha": alpha, "Df": df, "lambda_m-1": float(lam)}
                    row.update(r)
                    row["stage"] = "coarse"
                    scan_rows.append(row)
                for r in vals:
                    phi = r["phi"]
                    if phi not in best or r["mean_y_down"] > best[phi][0]:
                        best[phi] = (r["mean_y_down"], float(lam), r["mean_B_total"])
            print("coarse done", alpha, df, "best", {k: round(v[0], 3) for k, v in best.items()},
                  "sec", round(time.time() - t0, 1), flush=True)
            summary_by_series[(alpha, df)] = best
            # local refinement around the best lambda for each phi
            fine_lams = set()
            for phi, (_, lam_b, _) in best.items():
                if lam_b > 0:
                    fine_lams.update(np.logspace(math.log10(lam_b) - 0.45,
                                                 math.log10(lam_b) + 0.45, 13).tolist())
            for lam in sorted(fine_lams):
                vals = evaluate_yields(stream, cap, lam, None)
                for r in vals:
                    row = {"alpha": alpha, "Df": df, "lambda_m-1": float(lam)}
                    row.update(r)
                    row["stage"] = "refine"
                    scan_rows.append(row)
            print("refine done", alpha, df, "sec", round(time.time() - t0, 1), flush=True)

    scan = pd.DataFrame(scan_rows)
    scan.to_csv(RES / "round4_lambda_scan.csv", index=False, encoding="utf-8")

    # Optima and no-resuspension H table
    optima = []
    for alpha in ALPHAS:
        for df in DFS:
            for phi in PHIS:
                sub = scan[(scan.alpha == alpha) & (scan.Df == df) & (scan.phi == phi)]
                if len(sub) == 0:
                    continue
                i = sub["mean_y_down"].idxmax()
                row = sub.loc[i]
                optima.append({
                    "alpha": alpha, "Df": df, "phi": phi,
                    "lambda_opt_m-1": float(row["lambda_m-1"]),
                    "max_mean_y_down": float(row["mean_y_down"]),
                    "min_y_down_at_opt": float(row["min_y_down"]),
                    "max_y_down_at_opt": float(row["max_y_down"]),
                    "mean_B_total_at_opt": float(row["mean_B_total"]),
                })
    optima = pd.DataFrame(optima)
    optima.to_csv(RES / "round4_optima.csv", index=False, encoding="utf-8")

    H_list = [1e-3, 1e-2, 1e-1, 1.0, 10.0]
    no_res = []
    for alpha in ALPHAS:
        for df in DFS:
            for phi in PHIS:
                sub = scan[(scan.alpha == alpha) & (scan.Df == df) & (scan.phi == phi)]
                for H in H_list:
                    lam = 1.0 / H  # f_perm = 1 (no resuspension)
                    j = (sub["lambda_m-1"] - lam).abs().idxmin()
                    row = sub.loc[j]
                    no_res.append({
                        "alpha": alpha, "Df": df, "phi": phi, "H_m": H,
                        "lambda_1_per_H": lam,
                        "mean_y_down": float(row["mean_y_down"]),
                        "mean_B_total": float(row["mean_B_total"]),
                        "lambda_matched": float(row["lambda_m-1"]),
                    })
    no_res = pd.DataFrame(no_res)
    no_res.to_csv(RES / "round4_no_resuspension_H.csv", index=False, encoding="utf-8")

    # Feasibility summary using f_perm = lambda * H <= 1 constraint
    feas = []
    for alpha in ALPHAS:
        for df in DFS:
            for phi in PHIS:
                sub = scan[(scan.alpha == alpha) & (scan.Df == df) & (scan.phi == phi)]
                for H in H_list:
                    s = sub[sub["lambda_m-1"] <= 1.0 / H + 1e-15]
                    if len(s) == 0:
                        continue
                    i = s["mean_y_down"].idxmax()
                    r = s.loc[i]
                    fperm = float(r["lambda_m-1"] * H)
                    feas.append({
                        "alpha": alpha, "Df": df, "phi": phi, "H_m": H,
                        "max_y_down_fperm_le1": float(r["mean_y_down"]),
                        "lambda_opt_m-1": float(r["lambda_m-1"]),
                        "f_perm_at_opt": fperm,
                        "mean_B_total_at_opt": float(r["mean_B_total"]),
                        "tau_b_given_taur_1day_yr": (
                            float((1.0 - fperm) / max(fperm, 1e-300) * 86400.0 / dv.SEC_YR)
                            if fperm > 0 else float("inf")),
                        "tau_b_given_taur_1yr_yr": (
                            float((1.0 - fperm) / max(fperm, 1e-300))
                            if fperm > 0 else float("inf")),
                    })
    feas = pd.DataFrame(feas)
    feas.to_csv(RES / "round4_resuspension_feasibility.csv", index=False, encoding="utf-8")

    global_best = optima.loc[optima["max_mean_y_down"].idxmax()]
    nores_best = no_res.loc[no_res["mean_y_down"].idxmax()]
    feas_best = feas.loc[feas["max_y_down_fperm_le1"].idxmax()]
    summary = {
        "status": "exploratory_2d_resuspension_pilot_not_natural_calibration",
        "field": field_info,
        "grid": {"alpha": ALPHAS, "Df": DFS, "phi": PHIS,
                 "H_m": H_list, "G_s-1": G_SHEAR, "C0_mg_L": C0 * 1000,
                 "n_bins": N_BINS, "r_max_m": R_MAX},
        "best_resuspended_yield": {
            "alpha": float(global_best.alpha), "Df": float(global_best.Df),
            "phi": float(global_best.phi),
            "lambda_m-1": float(global_best["lambda_opt_m-1"]),
            "mean_y_down": float(global_best["max_mean_y_down"]),
            "min_y_down": float(global_best["min_y_down_at_opt"]),
            "max_y_down": float(global_best["max_y_down_at_opt"]),
        },
        "best_no_resuspension_yield": {
            "alpha": float(nores_best.alpha), "Df": float(nores_best.Df),
            "phi": float(nores_best.phi), "H_m": float(nores_best.H_m),
            "mean_y_down": float(nores_best["mean_y_down"]),
        },
        "best_yield_with_fperm_le1": {
            "alpha": float(feas_best.alpha), "Df": float(feas_best.Df),
            "phi": float(feas_best.phi), "H_m": float(feas_best.H_m),
            "max_y_down": float(feas_best["max_y_down_fperm_le1"]),
            "lambda_m-1": float(feas_best["lambda_opt_m-1"]),
            "f_perm": float(feas_best["f_perm_at_opt"]),
            "tau_b_given_taur_1day_yr": float(feas_best["tau_b_given_taur_1day_yr"]),
        },
        "n_scan_rows": int(len(scan)),
        "max_mass_error": float(scan["mass_error"].max()),
        "runtime_s": time.time() - t0,
    }
    (RES / "round4_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
