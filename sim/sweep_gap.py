"""The decisive comparison: foils and raised screens, all with their lowest edge at 2.2 m, same closure, same mesh level.
  python3 sweep_gap.py [workers] [model] [level] [only-regex]      resumable: finished cases are skipped"""
import re, sys, time
from multiprocessing import Pool
from foilcase import run
from sweep import mid_height
GAP = 2.2
TAG = {"RNGkEpsilon": "rng", "kOmegaSST": "sst", "realizableKE": "rke"}
FOILS = [(2., a) for a in (60, 90, -60, 40, -40, 25, 15, -15)] + [(1., a) for a in (90, 60, -60, 40, -40, 25, -25, 15, -15)] + [(3., a) for a in (-40, -25, 25)] + [(.5, 90), (.5, 60)]
SCREENS = [(h, 2.4) for h in (.5, 1., 1.5, 2.)] + [(1., 1.), (2., 1.), (1., 5.), (1., 500.)]      # height, resistance kr
def jobs(tag, lv):
    J = [(f"{tag}_foil_c{c:g}_a{a:+g}_L{lv}", dict(foil_def=dict(chord=c, angle=a, height=mid_height(c, a, GAP)))) for c, a in FOILS]
    J += [(f"{tag}_screen_h{h:g}_k{k:g}_L{lv}", dict(fence=dict(y0=GAP, H=GAP+h, kr=k))) for h, k in SCREENS]
    J += [(f"{tag}_ground_h{h:g}_k2.4_L{lv}", dict(fence=dict(y0=0., H=h, kr=2.4))) for h in (1., 2.)]
    return J + [(f"{tag}_empty_L{lv}", {})]
def go(j):
    n, model, lv, kw = j; t = time.time()
    try: run("runs/"+n, level=lv, model=model, **kw); print(time.strftime("%H:%M"), n, "ok", round(time.time()-t), flush=True)
    except Exception as e: print(time.strftime("%H:%M"), n, "FAILED", e, flush=True)
if __name__ == "__main__":
    A = sys.argv[1:] + ["8", "RNGkEpsilon", "0", "."][len(sys.argv)-1:]
    J = [(n, A[1], int(A[2]), k) for n, k in jobs(TAG[A[1]], int(A[2])) if re.search(A[3], n)]
    print(len(J), "cases", flush=True)
    with Pool(int(A[0])) as p: list(p.imap_unordered(go, J, 1))
