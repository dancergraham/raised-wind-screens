"""Constrained sweep: every foil leaves GAP metres of headroom under its lowest edge.
RNG k-epsilon, unsteady. Resumable: finished cases are skipped.   python3 sweep.py [workers]"""
import sys, time
from multiprocessing import Pool
from foilcase import run, foil_points
MODEL, LV, GAP = "RNGkEpsilon", 0, 2.2
def mid_height(c, a, gap=GAP):                 # mid-chord height that gives exactly this headroom
    return round(gap - foil_points(c, a, 0.0)[:, 1].min(), 3)
def name(c, a, gap=GAP, lv=LV): return f"gap{gap:g}_c{c:g}_a{a:+g}_L{lv}"
points = [(2., a) for a in (60, -60, 90, 25, -25, -40, 40, -15, 15)] + \
         [(3., a) for a in (-15, 15, -25, 25, -40, 40, -60)] + [(1., a) for a in (-15, 15, -30, -60, 60, 90)]
jobs = [("rng_empty", {}), ("rng_porous_H2", dict(fence=dict(H=2., kr=2.4))), ("rng_solid_H2", dict(fence=dict(H=2., kr=500.)))]
jobs += [(name(c, a), dict(foil_def=dict(chord=c, angle=a, height=mid_height(c, a)))) for c, a in points]
def go(j):
    t = time.time()
    try: run("runs/"+j[0], level=LV, model=MODEL, **j[1]); print(time.strftime("%H:%M"), j[0], round(time.time()-t), flush=True)
    except Exception as e: print(j[0], "FAILED", e, flush=True)
if __name__ == "__main__":
    print(len(jobs), "cases", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p: p.map(go, jobs, 1)
