"""Pulsed-flow (fault-valve proxy) parcel model for aggregation + settling deposition.

Each parcel starts as 5 nm primary particles and enters at the inlet during an
open phase of a periodic square-wave flow (open fraction f; mean transit time
T_mean across the normalized path). Injection phases are sampled uniformly over
the open interval (flux-weighted boundary feed). During open phases velocity is
1/(f*T_mean) and shear is G_mean/f; during closed phases velocity=0 and shear=0.
Time-averaged shear is G_mean. Deposition (v_s/H) acts in both phases, and
aggregation continues in trapped parcels while flow is stopped. This is a
kinematic proxy for episodic fault-valve flow, not a 2-D Darcy simulation.
"""
from __future__ import annotations

import math
import numpy as np
from scipy.integrate import solve_ivp
from aggregation import AggregationModel, ModelParams, settling_velocity


class PulsedParcel:
    def __init__(self, alpha: float, G_mean: float, C0: float, T_mean: float,
                 period: float, duty: float, capture_H_m: float = 1e-3,
                 n_bins: int = 48, r_max: float = 1e-3):
        self.T = float(T_mean)
        self.period = float(period)
        self.duty = float(duty)
        self.f = self.duty
        self.G_mean = G_mean
        self.H = float(capture_H_m)
        if not (0 < self.f <= 1):
            raise ValueError("duty must be in (0, 1]")
        p_open = ModelParams(alpha=alpha, G=G_mean / self.f, C0=C0, n_bins=n_bins, r_max=r_max)
        p_closed = ModelParams(alpha=alpha, G=0.0, C0=C0, n_bins=n_bins, r_max=r_max)
        self.m_open = AggregationModel(p_open)
        self.m_closed = AggregationModel(p_closed)
        self.r_mass = self.m_open.m / self.m_open.m[0]
        self.vs = settling_velocity(self.m_open.r, self.m_open.p)
        self.dep_rate = self.vs / self.H
        self.w0 = np.zeros(n_bins); self.w0[0] = 1.0
        self.u_open = 1.0 / (self.f * self.T) if self.f > 0 else 0.0
        self.open_len = self.f * self.period
        self.closed_len = (1.0 - self.f) * self.period

    def is_open(self, phase: float) -> bool:
        return (phase % self.period) < self.open_len

    def next_switch(self, phase: float):
        phase_mod = phase % self.period
        if phase_mod < self.open_len:
            return self.open_len - phase_mod, True  # currently open -> switch to closed
        return self.period - phase_mod, False

    def _rhs_segment(self, state, model):
        w = np.maximum(state[:-1], 0.0)
        y = w / self.r_mass
        agg_dw = self.r_mass * model.rhs(0.0, y)
        dep = self.dep_rate * w
        dD = float(np.sum(dep))
        return np.r_[agg_dw - dep, dD]

    def simulate_parcel(self, phase_offset: float, n_x: int = 50):
        w = self.w0.copy()
        D = 0.0
        D_down = 0.0
        x = 0.0
        t_local = 0.0
        phase = phase_offset % self.period
        open_now = phase < self.open_len - 1e-12 or self.closed_len <= 0.0
        if open_now and self.closed_len <= 0.0:
            phase = 0.0
        deposit_x = np.zeros(n_x)
        max_iter = 5000
        while x < 1.0 - 1e-12 and max_iter > 0:
            max_iter -= 1
            if open_now:
                rem = (self.open_len - phase) if self.closed_len > 0.0 else float("inf")
                rem_to_exit = max(0.0, (1.0 - x) / self.u_open)
                rem_to_half = ((0.5 - x) / self.u_open
                               if x < 0.5 - 1e-12 else float("inf"))
                dt = min(rem, rem_to_exit, rem_to_half)
                if dt <= 1e-12:
                    if rem <= 1e-9 and self.closed_len > 0.0:
                        open_now = False
                        phase = self.open_len
                        continue
                    if rem_to_half <= 1e-12:
                        x = 0.5
                        continue
                    if rem_to_exit <= 1e-12:
                        x = 1.0
                        break
            else:
                rem = self.period - phase
                dt = rem
                if dt <= 1e-12:
                    open_now = True
                    phase = 0.0
                    continue
            model = self.m_open if open_now else self.m_closed
            n_sub = max(4, int(min(30, math.ceil(dt / max(self.T / 200.0, 0.1)))))
            ts = np.linspace(0.0, dt, n_sub + 1)
            state0 = np.r_[w, D]
            sol = solve_ivp(lambda tt, ss: self._rhs_segment(ss, model), (0.0, dt), state0,
                            method="BDF", t_eval=ts, rtol=1e-7, atol=1e-11)
            if not sol.success:
                raise RuntimeError(sol.message)
            x_start = x
            D_vals = sol.y[-1, :]
            D_seg = float(D_vals[-1] - D_vals[0])
            if x_start >= 0.5 - 1e-12:
                D_down += D_seg
            for j in range(n_sub):
                dD = float(D_vals[j + 1] - D_vals[j])
                ddt = ts[j + 1] - ts[j]
                xm = x_start + (self.u_open * (ts[j] + 0.5 * ddt) if open_now else 0.0)
                # Linear (cloud-in-cell) histogram: smooth response to injection phase.
                pos = min(max(xm, 0.0), 1.0) * n_x
                i0 = int(math.floor(pos))
                frac = pos - i0
                if i0 >= n_x - 1:
                    deposit_x[n_x - 1] += dD
                else:
                    deposit_x[i0] += dD * (1.0 - frac)
                    deposit_x[i0 + 1] += dD * frac
            w = np.maximum(sol.y[:-1, -1], 0.0)
            D = float(sol.y[-1, -1])
            t_local += dt
            if open_now:
                x += self.u_open * dt
                phase += dt
                if abs(x - 0.5) < 1e-9:
                    x = 0.5
                if x >= 1.0 - 1e-12:
                    x = 1.0
                    break
                if self.closed_len > 0.0 and phase >= self.open_len - 1e-9:
                    phase = self.open_len
                    open_now = False
            else:
                phase = 0.0
                open_now = True
        if x < 1.0 - 1e-9:
            raise RuntimeError("parcel did not reach outlet within max_iter")
        mass_check = float(w.sum() + D)
        return dict(w_exit=w, x=x, t=t_local, deposit_x=deposit_x,
                    deposit_total=float(D), downstream_deposit_total=float(D_down),
                    mass_check=mass_check)


def _phase_quadrature(r_cycles: float, n_quad: int = 8):
    """Gauss-Legendre nodes/weights on the open-phase interval [0, 1] in u=phase/open_len.

    The number of closed waits changes only where r_cycles - 1 + u is an integer.
    Splitting at that point gives smooth sub-intervals; at most two occur.
    """
    breaks = [0.0]
    m = int(math.ceil(r_cycles - 1.0))
    if r_cycles - 1.0 < m < r_cycles:
        u = m - r_cycles + 1.0
        if 1e-12 < u < 1.0 - 1e-12:
            breaks.append(u)
    breaks.append(1.0)
    xs, ws = np.polynomial.legendre.leggauss(n_quad)
    nodes = []
    weights = []
    for a, b in zip(breaks[:-1], breaks[1:]):
        mid = 0.5 * (a + b)
        half = 0.5 * (b - a)
        nodes.extend(mid + half * xs)
        weights.extend(half * ws)
    return np.array(nodes), np.array(weights)


def run_pulsed(alpha: float, G_mean: float, C0: float, T_mean: float,
               period: float, duty: float, n_quad: int = 8,
               capture_H_m: float = 1e-3, n_bins: int = 48, n_x: int = 50):
    pp = PulsedParcel(alpha=alpha, G_mean=G_mean, C0=C0, T_mean=T_mean,
                      period=period, duty=duty, capture_H_m=capture_H_m, n_bins=n_bins)
    # Flux-weighted inlet feed: particles enter only while the valve is open.
    # Quadrature over injection phase resolves jump points (changes in wait count).
    if pp.closed_len <= 0.0:
        u_nodes, u_weights = np.array([0.5]), np.array([1.0])
    else:
        r_cycles = T_mean / period
        u_nodes, u_weights = _phase_quadrature(r_cycles, n_quad=n_quad)
        u_weights = u_weights / u_weights.sum()
    dep_profiles = []
    checks = []
    times = []
    down_terms = []
    for u, wt in zip(u_nodes, u_weights):
        out = pp.simulate_parcel(float(u * pp.open_len), n_x=n_x)
        dep_profiles.append(wt * out["deposit_x"])
        down_terms.append(wt * out["downstream_deposit_total"])
        checks.append(out["mass_check"])
        times.append(out["t"])
    profile = np.sum(dep_profiles, axis=0)
    edges = np.linspace(0.0, 1.0, len(profile) + 1)
    xmid = 0.5 * (edges[:-1] + edges[1:])
    total_dep = float(profile.sum())
    total_down = float(np.sum(down_terms))
    downstream = total_down / total_dep if total_dep > 0 else 0.0
    if 1e-12 < total_dep < 1.0 - 1e-12:
        da = -math.log(1.0 - total_dep)
        equiv_down = (math.exp(-da / 2.0) - math.exp(-da)) / (1.0 - math.exp(-da))
    else:
        equiv_down = float("nan")
    return {
        "retained_fraction": total_dep,
        "downstream_half_fraction_of_deposit": downstream,
        "downstream_half_yield": total_dep * downstream,
        "equivalent_first_order_downstream_fraction": equiv_down,
        "downstream_localization_advantage": (downstream - equiv_down
                                               if equiv_down == equiv_down else float("nan")),
        "max_mass_error": float(max(abs(c - 1.0) for c in checks)),
        "mean_transit_s": float(np.sum(u_weights * np.array(times))),
        "n_quad_nodes": int(len(u_nodes)),
        "alpha": alpha, "G_mean": G_mean, "C0_mg_L": C0 * 1000.0,
        "T_mean_s": T_mean, "period_s": period, "duty": duty,
    }, xmid, profile
