import sys
import pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import valve
import transport as tr


def test_steady_equals_duty1_consistency():
    # With duty=1 and open-only, the parcel model should resemble plug flow: mass conserved
    out, xmid, prof = valve.run_pulsed(alpha=1.0, G_mean=100.0, C0=1e-2,
                                       T_mean=300.0, period=300.0, duty=1.0,
                                       n_quad=4, n_bins=32)
    assert out["max_mass_error"] < 1e-4
    assert 0.0 <= out["retained_fraction"] <= 1.0
    assert np.isclose(out["mean_transit_s"], 300.0, rtol=1e-3)
    assert len(prof) == 50


def test_pulsed_mass_conservation():
    out, xmid, prof = valve.run_pulsed(alpha=1.0, G_mean=100.0, C0=1e-2,
                                       T_mean=300.0, period=150.0, duty=0.5,
                                       n_quad=4, n_bins=32)
    assert out["max_mass_error"] < 1e-4
    assert 0.0 <= out["retained_fraction"] <= 1.0


def test_quadrature_splits_wait_jump():
    # T/P = 0.25 has a change in the number of closed waits at u = 0.75.
    nodes, weights = valve._phase_quadrature(0.25, n_quad=4)
    assert len(nodes) == 8
    assert np.isclose(weights.sum(), 1.0)
    assert np.any((nodes > 0.75) & (nodes < 1.0))
    assert np.any((nodes > 0.0) & (nodes < 0.75))


def test_flux_weighted_mean_transit_equals_T_mean():
    out, _, _ = valve.run_pulsed(alpha=1.0, G_mean=100.0, C0=1e-2,
                                 T_mean=300.0, period=1200.0, duty=0.5,
                                 n_quad=4, n_bins=24)
    assert abs(out["mean_transit_s"] - 300.0) < 1e-4


def test_duty_one_matches_steady_transport():
    out, _, _ = valve.run_pulsed(alpha=0.5, G_mean=100.0, C0=1e-2,
                                 T_mean=300.0, period=300.0, duty=1.0,
                                 n_quad=4, n_bins=48)
    steady, _, _, _ = tr.run_transport(alpha=0.5, G=100.0, C0=1e-2,
                                       transit_s=300.0, n_bins=48)
    assert abs(out["retained_fraction"] - steady["retained_fraction"]) < 1e-3
    assert abs(out["downstream_half_fraction_of_deposit"]
               - steady["downstream_half_fraction_of_deposit"]) < 2e-3
