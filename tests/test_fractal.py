import pathlib
import sys
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import aggregation as agg


def test_fractal_dimension_default_matches_solid_sphere():
    p3 = agg.ModelParams(alpha=1.0, G=100.0, C0=1e-2)
    p_default = agg.ModelParams(alpha=1.0, G=100.0, C0=1e-2, fractal_dimension=3.0)
    r = np.array([5e-9, 1e-7, 1e-6])
    assert np.allclose(agg.settling_velocity(r, p3), agg.settling_velocity(r, p_default))


def test_fractal_floc_settles_slower_and_scales_with_df():
    r = np.array([5e-9, 1e-7, 1e-6])
    p3 = agg.ModelParams(alpha=1.0, G=100.0, C0=1e-2, rho_p=7200.0, rho_f=934.0, r0=5e-9)
    p2 = agg.ModelParams(alpha=1.0, G=100.0, C0=1e-2, rho_p=7200.0, rho_f=934.0, r0=5e-9,
                         fractal_dimension=2.0)
    v3 = agg.settling_velocity(r, p3)
    v2 = agg.settling_velocity(r, p2)
    assert np.isclose(v2[0], v3[0])  # at r = r0
    assert v2[1] < v3[1] and v2[2] < v3[2]
    # D_f=2 gives v_s ~ r (instead of r^2): ratio v(1um)/v(100nm) ~ 10
    assert abs((v2[2] / v2[1]) - 10.0) / 10.0 < 1e-9
