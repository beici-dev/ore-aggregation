"""2D single-phase transient Darcy fault-valve model (reduced-order coupling module).

Adapted from the author's earlier local 2-D Darcy fault-valve study
(``tectonics/code/valve_study.py``) for Project AGGREGATE. Domain is a vertical
section W x D with a dipping fault zone of high/low permeability; top p'=0,
sides no-flow, bottom fed by a Darcy influx q0. The valve switches between
sealed (low fault permeability) and open (high fault permeability) when the
monitored overpressure crosses p_fail / p_close.

This module supplies valve-cycle timing (period, open duration, duty) and
fault-scale Darcy flux for the particle transport model. It is isothermal,
single-phase and does not resolve fracture-aperture shear.
"""
from __future__ import annotations

import math
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

MU = 2.0e-4
K_BG = 1.0e-18
SEC_YR = 365.25 * 86400.0
MMYR = 1000.0 * SEC_YR
MPA = 1.0e6


def make_grid(W=14000.0, D=8000.0, h=100.0):
    nx = int(round(W / h))
    nz = int(round(D / h))
    xc = (np.arange(nx) + 0.5) * h
    zc = (np.arange(nz) + 0.5) * h
    X, Z = np.meshgrid(xc, zc)
    return dict(W=float(W), D=float(D), h=float(h), nx=nx, nz=nz, X=X, Z=Z)


def fault_mask(g, dip=60.0, width=300.0, tip=0.0):
    th = np.deg2rad(dip)
    x_line = g["W"] / 2.0 + (g["Z"] - g["D"] / 2.0) / np.tan(th)
    d = np.abs(g["X"] - x_line) * np.sin(th)
    return (d <= width / 2.0) & (g["Z"] >= tip)


def harm(a, b):
    return 2.0 * a * b / (a + b)


def assemble(g, k, extra_diag=None):
    nz, nx, h = g["nz"], g["nx"], g["h"]
    N = nx * nz
    idx = np.arange(N).reshape(nz, nx)
    rows, cols, vals = [], [], []
    diag = np.zeros((nz, nx))
    kh = harm(k[:, :-1], k[:, 1:]) / MU
    rows += [idx[:, :-1].ravel(), idx[:, 1:].ravel()]
    cols += [idx[:, 1:].ravel(), idx[:, :-1].ravel()]
    vals += [-kh.ravel(), -kh.ravel()]
    diag[:, :-1] += kh
    diag[:, 1:] += kh
    kv = harm(k[:-1, :], k[1:, :]) / MU
    rows += [idx[:-1, :].ravel(), idx[1:, :].ravel()]
    cols += [idx[1:, :].ravel(), idx[:-1, :].ravel()]
    vals += [-kv.ravel(), -kv.ravel()]
    diag[:-1, :] += kv
    diag[1:, :] += kv
    diag[0, :] += 2.0 * k[0, :] / MU
    if extra_diag is not None:
        diag += extra_diag
    rows.append(idx.ravel())
    cols.append(idx.ravel())
    vals.append(diag.ravel())
    A = sp.coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                      shape=(N, N)).tocsr()
    return A, idx


def transient_lu(g, k, dt_yr, S_s, q0, k_bg=K_BG):
    h = g["h"]
    cap = S_s * h * h / (dt_yr * SEC_YR)
    A, _ = assemble(g, k, extra_diag=cap)
    src = np.zeros((g["nz"], g["nx"]))
    src[-1, :] = q0 * h
    return spla.splu(A.tocsc()), cap, src.ravel()


def surface_flux(g, P, k):
    return (k[0, :] / MU) * P[0, :] / (g["h"] / 2.0)


def run_valve(g, *, S_s=1.0e-10, R_open=1000.0, R_seal=0.01, q0_mmyr=0.5,
              p_fail=15.0, p_close=5.0, dip=60.0, width=300.0, cycles=26,
              dt_seal=2.0, dt_open=0.05, monitor_depth=1000.0, k_bg=K_BG,
              max_steps=400000, t_cap_yr=5.0e6, p_init="linear"):
    q0 = q0_mmyr / MMYR
    m = fault_mask(g, dip=dip, width=width)
    k_seal = np.full(m.shape, k_bg)
    k_seal[m] = R_seal * k_bg
    k_open = np.full(m.shape, k_bg)
    k_open[m] = R_open * k_bg
    lu_s, cap_s, src_s = transient_lu(g, k_seal, dt_seal, S_s, q0, k_bg)
    lu_o, cap_o, src_o = transient_lu(g, k_open, dt_open, S_s, q0, k_bg)
    mon = (m & (g["Z"] >= g["D"] - monitor_depth)).ravel()
    out_m = m[0, :]
    if p_init == "linear":
        P0 = p_fail * MPA * (g["D"] - g["Z"]) / g["D"]
    else:
        P0 = np.zeros((g["nz"], g["nx"]))
    p = P0.ravel().copy()
    jm = g["nz"] // 2
    mid_cols = m[jm - 1, :] | m[jm, :]
    kv_mid = harm(k_open[jm - 1, :], k_open[jm, :]) / MU
    t = 0.0
    state = "sealed"
    t_open0 = None
    p_peak = None
    vol_acc = 0.0
    flux_peak = 0.0
    qmid_acc = 0.0
    qmid_peak = 0.0
    events = []
    steps = 0
    while len(events) < cycles and steps < max_steps and t < t_cap_yr:
        steps += 1
        if state == "sealed":
            p = lu_s.solve(cap_s * p + src_s)
            t += dt_seal
            pv = float(p[mon].mean())
            if pv >= p_fail * MPA:
                state = "open"
                t_open0 = t
                p_peak = pv
                vol_acc = 0.0
                flux_peak = 0.0
                qmid_acc = 0.0
                qmid_peak = 0.0
        else:
            p = lu_o.solve(cap_o * p + src_o)
            t += dt_open
            P = p.reshape(g["nz"], g["nx"])
            qtop = surface_flux(g, P, k_open)
            flux = float(qtop[out_m].sum() * g["h"])
            vol_acc += flux * dt_open * SEC_YR
            flux_peak = max(flux_peak, float(qtop.max() * MMYR))
            qz_mid = kv_mid * (P[jm, :] - P[jm - 1, :]) / g["h"]
            qmid = abs(float(qz_mid[mid_cols].mean()))
            qmid_acc += qmid * dt_open * SEC_YR
            qmid_peak = max(qmid_peak, qmid)
            pv = float(p[mon].mean())
            if pv <= p_close * MPA:
                state = "sealed"
                od = t - t_open0
                qmid_mean = qmid_acc / (od * SEC_YR) if od > 0 else float("nan")
                events.append(dict(
                    cycle=len(events) + 1, t_open_yr=t_open0, open_dur_yr=od,
                    p_peak_MPa=p_peak / MPA, event_vol_m3_per_m=vol_acc,
                    peak_flux_mmyr=flux_peak, q_mid_mean_m_per_s=qmid_mean,
                    q_mid_peak_m_per_s=qmid_peak,
                ))
    rows = []
    for i, ev in enumerate(events):
        period = (ev["t_open_yr"] - events[i - 1]["t_open_yr"]) if i > 0 else float("nan")
        row = dict(ev)
        row["period_yr"] = period
        row["duty"] = ev["open_dur_yr"] / period if period == period else float("nan")
        rows.append(row)
    return rows, steps, t
