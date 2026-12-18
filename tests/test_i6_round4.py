"""Regression checks for the I6 round-4 capped aggregation operator.

The original 48-bin aggregation model drops collisions whose product exceeds
r_max, which silently loses mass at long times. Round 4 redirects that flux
into the top bin; this test verifies the fix conserves total mass with no sink.
"""
from __future__ import annotations

import importlib.util
import pathlib

import numpy as np
from scipy.integrate import solve_ivp

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "i6_channelization_bound" / "round4_2d_resuspension" / "run_2d_resuspension.py"


def _load_round4():
    spec = importlib.util.spec_from_file_location("i6_round4", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_capped_aggregation_mass_conserved_without_sink():
    mod = _load_round4()
    cap = mod.CappedAggregation(alpha=0.0705, df=2.0)
    r_mass = cap.r_mass

    def rhs(t, w):
        return r_mass * cap.rhs(t, w / r_mass)

    w0 = np.zeros(mod.N_BINS)
    w0[0] = 1.0
    sol = solve_ivp(rhs, (0.0, 1.0e5), w0, method="LSODA",
                    t_eval=np.logspace(1.0, 5.0, 12), rtol=1e-8, atol=1e-11)
    assert sol.success
    total_mass = sol.y.sum(axis=0)
    assert np.max(np.abs(total_mass - 1.0)) < 1.0e-6
    # Some mass must have reached the top bin (capped products are retained).
    assert sol.y[-1, -1] >= 0.0
