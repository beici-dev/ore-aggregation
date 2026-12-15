import math
import sys
import pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import transport as tr


def test_transport_mass_balance_and_zero_alpha_no_deposition():
    # Tiny settling (5 nm is slow) over short transit should lose almost nothing,
    # and aggregation off leaves only the weak primary-particle settling sink.
    out, xis, states, model = tr.run_transport(alpha=0.0, G=1.0, C0=1e-3, transit_s=10.0)
    assert out["mass_relative_error"] < 1e-6
    assert 0.0 <= out["retained_fraction"] <= 1.0


def test_transport_mass_conservation_with_aggregation():
    out, xis, states, model = tr.run_transport(alpha=1.0, G=100.0, C0=1e-2, transit_s=3600.0)
    assert out["mass_relative_error"] < 1e-5
    assert out["retained_fraction"] > 0.0
    assert 0.0 <= out["retained_fraction"] <= 1.0


def test_lsoda_robust_at_high_shear_transition():
    # Regression for a sharp transition where default BDF stalled with ~7% mass
    # error at t_open=5*sqrt(1264) ~ 177.8 s and G_open ~ 1255 s^-1.
    G_open = 100.0 / 0.07968392076727052
    out, _, _, _ = tr.run_transport(
        alpha=1.0, G=G_open, C0=1e-2, transit_s=177.82794100389228,
        capture_H_m=1e-3, n_bins=48, method="LSODA")
    assert out["mass_relative_error"] < 1e-8
    assert 0.0 <= out["downstream_half_fraction_of_deposit"] <= 1.0
    assert abs(out["retained_fraction"] - 0.3157) < 1e-3
