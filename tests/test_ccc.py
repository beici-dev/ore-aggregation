import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import run_phase14 as p14


def test_ccc_proxy_half_at_ccc_and_increasing_with_salinity():
    assert abs(p14.alpha_ccc(0.075, ccc=0.075, p=4.0) - 0.5) < 1e-12
    assert p14.alpha_ccc(0.02, p=4.0) < p14.alpha_ccc(0.075, p=4.0) < p14.alpha_ccc(0.1, p=4.0)


def test_silica_protection_lowers_alpha_at_fixed_salinity():
    a_no = p14.alpha_ccc(0.92, p=4.0, silica_factor=1.0)
    a_prot = p14.alpha_ccc(0.92, p=4.0, silica_factor=50.0)
    assert 0.0 <= a_prot < a_no <= 1.0
    assert p14.alpha_ccc(0.0) == 0.0
