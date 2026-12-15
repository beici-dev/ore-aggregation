import math
import sys
import pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import aggregation as agg


def test_brownian_equal_size_kernel():
    p = agg.ModelParams(alpha=1.0, G=0.0, include_settling_kernel=False)
    m = agg.AggregationModel(p)
    i = 0
    expected = 8.0 * agg.KB * p.T / (3.0 * p.mu)
    got = m.b_brown[i, i]
    assert math.isclose(got, expected, rel_tol=1e-12)


def test_no_aggregation_alpha_zero():
    p = agg.ModelParams(alpha=0.0, G=10.0)
    m = agg.AggregationModel(p)
    sol = m.simulate(100.0, t_eval=[0.0, 100.0])
    assert np.allclose(sol.y[:, -1], m.initial(), atol=1e-12)
    s = m.summarize(sol.y[:, -1])
    assert s["mass_relative_error"] < 1e-12
    assert s["mass_fraction_gt1um"] == 0.0


def test_mass_conservation_with_aggregation():
    p = agg.ModelParams(alpha=0.05, G=1.0)
    m = agg.AggregationModel(p)
    sol = m.simulate(300.0, t_eval=[0.0, 300.0])
    s = m.summarize(sol.y[:, -1])
    assert s["mass_relative_error"] < 1e-6
    # aggregation should move mass to larger bins
    assert s["mass_fraction_gt1um"] > 0.0 or s["median_mass_radius_um"] > p.r0 * 1e6


def test_fixed_pivot_mass_conservation():
    p = agg.ModelParams()
    m = agg.AggregationModel(p)
    pr = m.pairs
    for idx in range(min(100, len(pr["I"]))):
        i, j = pr["I"][idx], pr["J"][idx]
        rebuilt = pr["W1"][idx] * m.m[pr["K1"][idx]] + pr["W2"][idx] * m.m[pr["K2"][idx]]
        assert math.isclose(rebuilt, m.m[i] + m.m[j], rel_tol=1e-10)
