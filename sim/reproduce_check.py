"""Run three real cases from scratch and compare them with the shared data. Two minutes on a 14-core laptop, longer on fewer cores.
Refuses to run where results already exist, because finished cases are skipped and the check would prove nothing."""
import csv, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import finite as FI, finite_foil as FF, foilcase as F
from sweep import mid_height
def steady(j): FI.case(*j[:4], empty=j[4], ranks=j[5])
def foil2d(j): F.run(j[0], level=0, **j[1])
def body(_): F.write_case = FF.patched(2., -15., 2.2, 5.); FI.case("foil_c2_s10", 2.2, 2.87, 10., ranks=3)
def call(j): return j[0](j[1])
if __name__ == "__main__":
    if os.path.exists("runs") or os.path.exists("runs3d"): sys.exit("sim/runs or sim/runs3d already exists: use a fresh clone")
    os.makedirs("runs3d"); t = time.time(); f = dict(foil_def=dict(chord=2., angle=-15, height=mid_height(2., -15)))
    J = [(steady, ("raised_g2.2_h2_empty", 2.2, 4.2, None, True, 1)), (steady, ("raised_g2.2_h2_inf", 2.2, 4.2, None, False, 1)), (foil2d, ("runs/rng_empty_L0", {})), (foil2d, ("runs/rng_foil_c2_a-15_L0", f)), (body, None)]
    with Pool(4, maxtasksperchild=1) as p: p.map(call, J, 1)
    import collect, finite_post as FP
    ref = {r["case"]: r for r in csv.DictReader(open(Path(__file__).parents[1]/"data/cases.csv"))}; bad = 0
    got = {"rng_foil_c2_a-15_L0": collect.table("rng", 0)[0]}
    got["rng_foil_c2_a-15_L0"] = {"shelter_10m": got["rng_foil_c2_a-15_L0"]["S10"], "speedup_under": got["rng_foil_c2_a-15_L0"]["under"], "drag_N_per_m": got["rng_foil_c2_a-15_L0"]["drag"]}
    for n in ("raised_g2.2_h2_inf", "foil_c2_s10"):
        o = FP.one(n); got[n] = {"shelter_10m": o["mid"][2], "shelter_30m": o["mid"][5]}
        if n.startswith("raised"): got[n]["drag_N_per_m"] = o["drag"]
        else: assert np.isnan(o["drag"]), "a foil case must not report a screen load"
    for n, d in got.items():
        for k, v in d.items():
            r = float(ref[n][k]); tol = .02 if "drag" not in k else .03*abs(r); ok = abs(v-r) <= tol; bad += not ok; print(f"{n:22s} {k:14s} shared {r:9.4f}  rerun {v:9.4f}  {'ok' if ok else 'DIFFERENT'}")
    print(round(time.time()-t), "s"); sys.exit(bool(bad))
