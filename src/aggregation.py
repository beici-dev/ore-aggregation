"""Sectional Smoluchowski aggregation model for suspended ore-forming particles.

This is an exploratory, dimensionless-parameter screening model. It does NOT claim
to reproduce a specific deposit or fluid; parameter choices are explicit defaults
for hydrothermal conditions and are varied in sensitivity sweeps.

State: dimensionless number concentration n_i / n0 in geometric mass bins.
Collision kernels: Brownian (perikinetic), simple-shear (orthokinetic), and
differential gravitational settling. Attachment efficiency alpha multiplies all
kernels. Mass is conserved by fixed-pivot redistribution between adjacent bins.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import math
import numpy as np
from scipy.integrate import solve_ivp

KB = 1.380649e-23  # J/K
GRAV = 9.81       # m/s^2


@dataclass(frozen=True)
class ModelParams:
    # Hydrothermal illustrative defaults (not site-calibrated)
    T: float = 523.15          # K (250 C)
    mu: float = 1.5e-4         # Pa s, fluid dynamic viscosity
    rho_p: float = 3500.0      # kg/m3, particle density
    rho_f: float = 850.0       # kg/m3, fluid density
    r0: float = 5e-9           # m, primary particle radius
    r_max: float = 1e-3        # m, upper bin edge
    n_bins: int = 48
    C0: float = 1e-3           # kg/m3, total suspended particle mass (1 mg/L)
    alpha: float = 0.01        # attachment efficiency (0..1)
    G: float = 1.0             # s^-1, shear rate
    include_settling_kernel: bool = True
    fractal_dimension: float = 3.0  # 3 = solid sphere; <3 = porous-aggregate effective-density proxy


def make_grid(p: ModelParams):
    s = (p.r_max / p.r0) ** (1.0 / (p.n_bins - 1))
    r = p.r0 * s ** np.arange(p.n_bins)
    m0 = 4.0 / 3.0 * math.pi * p.r0 ** 3 * p.rho_p
    m = m0 * (r / p.r0) ** 3
    n0 = p.C0 / m0
    return r, m, n0


def settling_velocity(r: np.ndarray, p: ModelParams) -> np.ndarray:
    if p.fractal_dimension < 3.0:
        # Effective-density proxy for a porous floc: rho_eff - rho_f scales as
        # (r/r0)^(D_f - 3); the mass grid itself remains compact-sphere labelled.
        rho_eff = p.rho_f + (p.rho_p - p.rho_f) * (r / p.r0) ** (p.fractal_dimension - 3.0)
        return 2.0 * (rho_eff - p.rho_f) * GRAV * r ** 2 / (9.0 * p.mu)
    return 2.0 * (p.rho_p - p.rho_f) * GRAV * r ** 2 / (9.0 * p.mu)


def kernels(r: np.ndarray, p: ModelParams):
    ri, rj = np.meshgrid(r, r, indexing="ij")
    # Perikinetic (Brownian): collision rate for unequal spheres
    b_brown = (2.0 * KB * p.T / (3.0 * p.mu)) * (ri + rj) * (1.0 / ri + 1.0 / rj)
    # Orthokinetic (simple shear)
    b_shear = (4.0 / 3.0) * p.G * (ri + rj) ** 3
    if p.include_settling_kernel:
        vs = settling_velocity(r, p)
        b_settle = math.pi * (ri + rj) ** 2 * np.abs(vs[:, None] - vs[None, :])
    else:
        b_settle = np.zeros_like(b_brown)
    beta = p.alpha * (b_brown + b_shear + b_settle)
    return beta, b_brown, b_shear, b_settle


def build_pairs(m: np.ndarray):
    """Precompute pair lists and fixed-pivot target bins for mass-conserving collisions."""
    N = len(m)
    I = []
    J = []
    K1 = []
    K2 = []
    W1 = []
    W2 = []
    coeff = []
    for i in range(N):
        for j in range(i, N):
            v = m[i] + m[j]
            if v > m[-1]:
                continue
            k = int(np.searchsorted(m, v, side="right") - 1)
            if k >= N - 1:
                continue
            v0, v1 = m[k], m[k + 1]
            # Number fractions of new particles in adjacent bins, mass-conserving:
            # w0 + w1 = 1, and w0*m[k] + w1*m[k+1] = v
            w1 = (v - v0) / (v1 - v0)
            w0 = 1.0 - w1
            I.append(i); J.append(j)
            K1.append(k); K2.append(k + 1)
            W1.append(w0); W2.append(w1)
            coeff.append(0.5 if i == j else 1.0)
    return dict(I=np.array(I), J=np.array(J), K1=np.array(K1), K2=np.array(K2),
                W1=np.array(W1), W2=np.array(W2), coeff=np.array(coeff))


class AggregationModel:
    def __init__(self, p: ModelParams):
        self.p = p
        self.r, self.m, self.n0 = make_grid(p)
        self.beta, self.b_brown, self.b_shear, self.b_settle = kernels(self.r, p)
        self.pairs = build_pairs(self.m)
        self._pair_beta = self.beta[self.pairs["I"], self.pairs["J"]]

    def rhs(self, t: float, y: np.ndarray) -> np.ndarray:
        # y is scaled number concentration n/n0
        n = np.maximum(y, 0.0)
        # loss: n_i * sum_j beta_ij n_j ; note for i=j beta_ii n_i^2 is exactly
        # the factor-2 loss from 1/2 beta_ii n_i^2 self-collisions.
        loss = n * (self.beta @ n) * self.n0
        pairs = self.pairs
        rate = pairs["coeff"] * self._pair_beta * n[pairs["I"]] * n[pairs["J"]] * self.n0
        gain = np.zeros_like(n)
        np.add.at(gain, pairs["K1"], rate * pairs["W1"])
        np.add.at(gain, pairs["K2"], rate * pairs["W2"])
        return gain - loss

    def initial(self) -> np.ndarray:
        y = np.zeros(self.p.n_bins)
        y[0] = 1.0
        return y

    def simulate(self, t_end: float, t_eval=None, rtol=1e-7, atol=1e-11):
        y0 = self.initial()
        if t_eval is None:
            t_eval = np.linspace(0.0, t_end, 61)
        sol = solve_ivp(self.rhs, (0.0, t_end), y0, method="BDF",
                        t_eval=t_eval, rtol=rtol, atol=atol)
        if not sol.success:
            raise RuntimeError(f"ODE solver failed: {sol.message}")
        return sol

    def summarize(self, y: np.ndarray, r_thresh: float = 1e-6) -> dict:
        # y is scaled number concentration n/n0
        mass = self.m * y  # proportional to mass concentration (n0 cancels in fractions)
        total = mass.sum()
        frac = mass / total if total > 0 else mass * 0.0
        mass_mask = self.r >= r_thresh
        frac_gt = float(frac[mass_mask].sum())
        # mass-weighted median radius
        cdf = np.cumsum(frac)
        idx = int(np.searchsorted(cdf, 0.5))
        median_r = float(self.r[min(idx, len(self.r) - 1)])
        vs = settling_velocity(self.r, self.p)
        v_eff = float((frac * vs).sum())
        # mass relative error versus initial
        m0_total = self.m[0] * 1.0
        rel_err = float(abs(total - m0_total) / m0_total)
        return {
            "mass_fraction_gt1um": frac_gt,
            "mass_fraction_gt10um": float(frac[self.r >= 1e-5].sum()),
            "median_mass_radius_um": median_r * 1e6,
            "mass_weighted_settling_m_per_s": v_eff,
            "mass_relative_error": rel_err,
        }


def run_point(alpha: float, G: float, t_end: float = 1800.0, **overrides):
    p = ModelParams(alpha=alpha, G=G, **overrides)
    model = AggregationModel(p)
    sol = model.simulate(t_end, t_eval=[0.0, t_end])
    out = model.summarize(sol.y[:, -1])
    out.update({"alpha": alpha, "G": G, "t_end": t_end,
                "C0": p.C0, "r0_nm": p.r0 * 1e9, "T_K": p.T})
    # settling time across a 1 mm aperture for mass-weighted velocity
    out["settling_time_1mm_s"] = (1e-3 / out["mass_weighted_settling_m_per_s"]
                                   if out["mass_weighted_settling_m_per_s"] > 0 else float("inf"))
    return out, model, sol
