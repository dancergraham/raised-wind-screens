"""The shared data are complete and still support what the text says in words."""
import csv
from pathlib import Path
import numpy as np
import pytest
ROOT = Path(__file__).resolve().parents[1]
def read(n): return list(csv.DictReader(open(ROOT/"data"/n, encoding="utf-8")))
C = {r["case"]: r for r in read("cases.csv")}
def v(c, k): return float(C[c][k])
def test_unique_and_profiled():
    assert len(C) == len(read("cases.csv")) == 141 and set(C) == {r["case"] for r in read("profiles.csv")}
def test_ranges():
    for c in C:
        for k in ("shelter_5m", "shelter_10m", "shelter_15m", "shelter_30m"): assert -1 < v(c, k) < 1, (c, k)
def test_body_force_foils_report_no_load():
    assert all(not r["drag_N_per_m"] for r in C.values() if r["family"] == "foil as body force")
@pytest.mark.parametrize("ends,endless", [("raised_g2.2_h2_s10", "lid120_raised_g2.2_h2_inf"), ("sst_raised_g2.2_h2_s10", "sst_raised_g2.2_h2_inf"), ("raised_g3.7_h2_s10", "lid120_raised_g3.7_h2_inf"), ("raised_g2.2_h1_s10", "lid120_raised_g2.2_h1_inf")])
def test_short_porous_screens_shelter_better(ends, endless):
    assert v(ends, "shelter_10m") > v(endless, "shelter_10m")+.03 and v(ends, "speedup_under") < v(endless, "speedup_under")
def test_ground_fence_is_best():
    assert v("ground_h2_s10", "shelter_10m") > max(v(c, "shelter_10m") for c in C if C[c]["family"] in ("foil", "raised porous screen"))
def test_ceiling_converged():
    for s in ("ground_h2", "raised_g2.2_h2", "raised_g3.7_h2", "raised_g2.2_h1"): assert abs(v(f"lid120_{s}_inf", "shelter_30m")-v(f"lid240_{s}_inf", "shelter_30m")) < .002
def test_mesh_and_model_within_three_points():
    n = 0
    for c in C:
        if C[c]["dimension"] != "2D unsteady": continue
        b = "rng_"+c.split("_", 1)[1].rsplit("_L", 1)[0]+"_L0"
        if b != c and b in C: n += 1; assert abs(v(c, "shelter_10m")-v(b, "shelter_10m")) <= .035, c
    assert n >= 10
def test_foils_calm_and_tilted_ones_backfire():
    f = lambda k: v(f"rng_{k}_L0", "speedup_under")
    assert all(f(k) < 0 for k in ("foil_c2_a-15", "prof_4412_c2_a+0", "prof_4412rev_c2_a+0", "prof_arc1208_c2_a+0")) and all(f(k) > .09 for k in ("rev_g2.2_c1_a-15", "rev_g2.2_c2_a-15", "rev_g2.2_c2_a-8"))
def test_validation_error():
    W = read("validation_wilson.csv"); g = lambda s: np.array([float(r["speed_ratio"]) for r in W if r["source"] == s]); e = g("RNGkEpsilon")-g("measured")
    assert -.06 < e.mean() < -.045 and e.max() < 0
