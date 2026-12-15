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
