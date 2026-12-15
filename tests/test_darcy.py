import sys
import pathlib
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import darcy_valve as dv


def test_grid_and_fault_mask():
    g = dv.make_grid(h=200.0)
    assert (g["nx"], g["nz"]) == (70, 40)
    m = dv.fault_mask(g)
    assert m.shape == (g["nz"], g["nx"])
    assert m.sum() > 0
    assert m[0, :].sum() > 0


def test_two_valve_cycles_produce_timing_and_flux():
    g = dv.make_grid(h=200.0)
    rows, steps, t_end = dv.run_valve(g, cycles=2, dt_seal=2.0, dt_open=0.05,
                                      p_init="linear")
    assert len(rows) == 2
    assert steps > 0 and t_end > 0
    r = rows[1]
    assert r["period_yr"] > 0
    assert 0.0 < r["duty"] < 1.0
    assert r["event_vol_m3_per_m"] > 0
    assert r["peak_flux_mmyr"] > 0
    assert r["q_mid_mean_m_per_s"] > 0
    assert np.isfinite(r["q_mid_peak_m_per_s"])
