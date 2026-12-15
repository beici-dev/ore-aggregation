"""Steady plug-flow transport with sectional aggregation and settling deposition.

Dimensionless path coordinate xi = x/L in [0, 1]. A fluid parcel has transit time
T = L/u. State is particle mass fraction per size bin relative to inlet total
suspended mass, plus cumulative deposited mass fraction D(xi). Aggregation uses
the same sectional Smoluchowski model as Phase 1. Deposition is a first-order
size-dependent sink v_s(r_i)/H, where H is an effective capture height.
"""
from __future__ import annotations

import math
import numpy as np
from scipy.integrate import solve_ivp

from aggregation import AggregationModel, ModelParams, settling_velocity


class PlugFlowTransport:
    def __init__(self, p: ModelParams, transit_s: float, capture_H_m: float = 1e-3):
        self.p = p
        self.T = float(transit_s)
        self.H = float(capture_H_m)
        self.model = AggregationModel(p)
        self.vs = settling_velocity(self.model.r, p)
        self.dep_rate = self.vs / self.H  # s^-1
        self.r_mass = self.model.m / self.model.m[0]  # dimensionless m_i/m_0
        self.n_bins = p.n_bins

    def rhs(self, xi: float, state: np.ndarray) -> np.ndarray:
        w = np.maximum(state[:-1], 0.0)
        # Convert mass fractions to scaled number concentrations y = n/n0 = w / (m_i/m0)
        y = w / self.r_mass
        agg_dy = self.model.rhs(xi, y)  # dy/dt from aggregation (mass-conserving)
        agg_dw = self.r_mass * agg_dy
        dep_dw = self.dep_rate * w
        dw_dxi = self.T * (agg_dw - dep_dw)
        dD_dxi = self.T * float(np.sum(dep_dw))
        return np.r_[dw_dxi, dD_dxi]

    def simulate(self, n_out: int = 121, method: str = "BDF",
                 rtol: float = 1e-7, atol: float = 1e-11, max_step: float = float("inf")):
        w0 = np.zeros(self.n_bins)
        w0[0] = 1.0
        state0 = np.r_[w0, 0.0]
        xis = np.linspace(0.0, 1.0, n_out)
        sol = solve_ivp(self.rhs, (0.0, 1.0), state0, method=method,
                        t_eval=xis, rtol=rtol, atol=atol, max_step=max_step)
        if not sol.success:
            raise RuntimeError(sol.message)
        return xis, sol.y

    def metrics(self, xis: np.ndarray, states: np.ndarray) -> dict:
        w_end = np.maximum(states[:-1, -1], 0.0)
        D_end = float(states[-1, -1])
        flow_mass_end = float(w_end.sum())
        mass_err = abs(D_end + flow_mass_end - 1.0)
        idx_half = int(np.argmin(np.abs(xis - 0.5)))
        D_half = float(states[-1, idx_half])
        downstream = (float((D_end - D_half) / D_end) if D_end > 1e-15 else 0.0)
        downstream = float(min(1.0, max(0.0, downstream)))
        local = np.diff(states[-1])
        peak_idx = int(np.argmax(local))
        peak_xi = float((xis[peak_idx] + xis[peak_idx + 1]) / 2.0)
        if D_end > 1e-15:
            med_idx = int(np.argmin(np.abs(states[-1, :-1] - 0.5 * D_end)))
            median_xi = float(xis[med_idx])
        else:
            median_xi = float("nan")
        if 1e-12 < D_end < 1 - 1e-12:
            Da = -math.log(1.0 - D_end)
            exp_down = (math.exp(-Da / 2) - math.exp(-Da)) / (1 - math.exp(-Da))
        else:
            exp_down = float("nan")
        y_end = w_end / self.r_mass
        y_summary = self.model.summarize(y_end)
        return {
            "retained_fraction": D_end,
            "flow_through_fraction": flow_mass_end,
            "mass_relative_error": mass_err,
            "downstream_half_fraction_of_deposit": downstream,
            "equivalent_first_order_downstream_fraction": exp_down,
            "median_deposition_xi": median_xi,
            "peak_deposition_xi": peak_xi,
            "outlet_median_radius_um": y_summary["median_mass_radius_um"],
            "outlet_mass_fraction_gt1um": y_summary["mass_fraction_gt1um"],
        }


def run_transport(alpha: float, G: float, C0: float, transit_s: float,
                  capture_H_m: float = 1e-3, n_bins: int = 48, r_max: float = 1e-3,
                  method: str = "BDF", rtol: float = 1e-7, atol: float = 1e-11,
                  max_step: float = float("inf"),
                  T: float = 523.15, mu: float = 1.5e-4,
                  rho_p: float = 3500.0, rho_f: float = 850.0, r0: float = 5e-9,
                  fractal_dimension: float = 3.0):
    p = ModelParams(alpha=alpha, G=G, C0=C0, n_bins=n_bins, r_max=r_max,
                    T=T, mu=mu, rho_p=rho_p, rho_f=rho_f, r0=r0,
                    fractal_dimension=fractal_dimension)
    tr = PlugFlowTransport(p, transit_s=transit_s, capture_H_m=capture_H_m)
    xis, states = tr.simulate(method=method, rtol=rtol, atol=atol, max_step=max_step)
    out = tr.metrics(xis, states)
    out.update({"alpha": alpha, "G": G, "C0_mg_L": C0 * 1000.0,
                "transit_s": transit_s, "capture_H_m": capture_H_m})
    return out, xis, states, tr
