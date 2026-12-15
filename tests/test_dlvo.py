import math
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import dlvo


def test_debye_length_standard_25C_1M():
    # Standard 1:1 electrolyte Debye length at 25 C, eps_r=78.5 is ~0.304 nm
    kappa_inv = dlvo.debye_length_m(298.15, 78.5, 1.0)
    assert abs(kappa_inv * 1e9 - 0.304) < 0.01


def test_zero_surface_potential_has_no_barrier():
    p = dlvo.DLVOParams(psi_mV=0.0)
    assert dlvo.barrier_kT(p) == 0.0
    assert dlvo.alpha_from_barrier(p) == 1.0


def test_higher_potential_reduces_alpha():
    low = dlvo.alpha_from_barrier(dlvo.DLVOParams(psi_mV=5.0, ionic_strength_M=0.1))
    high = dlvo.alpha_from_barrier(dlvo.DLVOParams(psi_mV=50.0, ionic_strength_M=0.1))
    assert 0.0 <= high < low <= 1.0
