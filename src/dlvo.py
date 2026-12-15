"""Screening DLVO model linking fluid chemistry to attachment efficiency alpha.

Classical Derjaguin/sphere-sphere DLVO with:
  - van der Waals attraction for two equal spheres (Hamaker A_H)
  - linearised constant-potential electrostatic repulsion (Debye-Huckel)
  - energy-barrier approximation alpha ~ exp(-V_max / kT), clipped to [0, 1]

This is a screening model: surface potential, Hamaker constant and dielectric
constant are uncertain input parameters and are swept explicitly.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np

KB = 1.380649e-23
E_CHARGE = 1.602176634e-19
EPS0 = 8.8541878128e-12
N_A = 6.02214076e23
GRAV = 9.81


@dataclass(frozen=True)
class DLVOParams:
    T: float = 523.15          # K
    eps_r: float = 30.0        # relative permittivity (illustrative at ~250 C)
    mu: float = 1.5e-4         # Pa s
    a: float = 5e-9            # m, equal-sphere radius
    A_H: float = 1e-20         # J, Hamaker constant
    psi_mV: float = 30.0       # mV, magnitude of surface potential
    ionic_strength_M: float = 0.1  # mol/L (1:1 electrolyte)


def debye_length_m(T: float, eps_r: float, ionic_strength_M: float) -> float:
    # kappa^2 = 2 N_A e^2 (1000 I_M) / (eps0 eps_r kB T), 1:1 electrolyte
    if ionic_strength_M <= 0:
        return float("inf")
    k2 = (2.0 * N_A * E_CHARGE ** 2 * 1000.0 * ionic_strength_M) / (EPS0 * eps_r * KB * T)
    return 1.0 / math.sqrt(k2)


def vdw_energy(h: np.ndarray, p: DLVOParams) -> np.ndarray:
    a = p.a
    r = 2.0 * a + h
    term = (2.0 * a ** 2) / (r ** 2 - 4.0 * a ** 2) + (2.0 * a ** 2) / (r ** 2) + np.log(
        (r ** 2 - 4.0 * a ** 2) / (r ** 2)
    )
    return -p.A_H / 6.0 * term


def edl_energy(h: np.ndarray, p: DLVOParams) -> np.ndarray:
    kappa = 1.0 / debye_length_m(p.T, p.eps_r, p.ionic_strength_M)
    psi = p.psi_mV * 1e-3
    eps = EPS0 * p.eps_r
    # Derjaguin / constant-potential linearised PB expression (equal spheres)
    return 2.0 * math.pi * eps * p.a * psi ** 2 * np.log(1.0 + np.exp(-kappa * h))


def total_energy_kT(h: np.ndarray, p: DLVOParams) -> np.ndarray:
    return (vdw_energy(h, p) + edl_energy(h, p)) / (KB * p.T)


def barrier_kT(p: DLVOParams) -> float:
    # Scan from 0.1 nm to 200 nm; primary minimum at contact excluded, barrier is max.
    h = np.geomspace(1e-10, 2e-7, 4000)
    v = total_energy_kT(h, p)
    # ignore numerical divergence within 0.15 nm
    v = v[h >= 1.5e-10]
    return float(max(0.0, np.max(v)))


def alpha_from_barrier(p: DLVOParams) -> float:
    vmax = barrier_kT(p)
    return float(min(1.0, math.exp(-vmax)))


def alpha_map(ionic_strengths, psi_values_mV, base: DLVOParams):
    alphas = np.zeros((len(psi_values_mV), len(ionic_strengths)))
    for i, psi in enumerate(psi_values_mV):
        for j, I in enumerate(ionic_strengths):
            p = DLVOParams(**{**base.__dict__, "psi_mV": float(psi), "ionic_strength_M": float(I)})
            alphas[i, j] = alpha_from_barrier(p)
    return alphas
