import numpy as np
import pytest
from foilcase import foil_points, naca4412, section
from post import loglaw
def test_naca_4412():
    up, lo = naca4412(n=400, te=0); assert max(up[:, 1]-np.interp(up[:, 0], lo[:, 0], lo[:, 1])) == pytest.approx(.12, abs=.003); assert ((up+lo)/2)[:, 1].max() == pytest.approx(.04, abs=1e-3)
def test_arch_is_symmetric_and_thick_enough():
    up, lo = section("arc1208", n=201, te=0)
    for q in (up, lo): assert np.allclose(q[::-1]*[-1, 1]+[1, 0], q, atol=1e-9)
    assert (up-lo)[100, 1] == pytest.approx(.08, abs=1e-6) and (up+lo)[100, 1]/2 == pytest.approx(.12, abs=1e-6)
def test_tilt_sign():
    p = foil_points(2., -15, 3.); assert p[p[:, 0].argmax(), 1] < p[p[:, 0].argmin(), 1]
def test_reference_wind(): assert loglaw(10.) == pytest.approx(10.) and loglaw(1.) < loglaw(2.)
