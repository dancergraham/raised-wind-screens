"""Headroom as a design variable: porous screens, bottom edge 2.2-5.5 m, 1-4 m tall.  python3 sweep_headroom.py [workers]"""
import sys, time
from multiprocessing import Pool
from foilcase import run
GAPS, HS = (3., 3.7, 4.5, 5.5), (1., 2., 3., 4.)
J = [(f"rng_scr_g{g:g}_h{h:g}_k2.4_L0", dict(y0=g, H=g+h, kr=2.4)) for h in HS for g in GAPS] + [(f"rng_scr_g2.2_h{h:g}_k2.4_L0", dict(y0=2.2, H=2.2+h, kr=2.4)) for h in (3., 4.)] \
  + [(f"rng_scr_g{g:g}_h2_k{k:g}_L0", dict(y0=g, H=g+2, kr=k)) for g in (2.2, 3.7) for k in (1., 5.) if not (g == 2.2 and k == 1.)]
def go(j):
    t = time.time()
    try: run("runs/"+j[0], level=0, model="RNGkEpsilon", fence=j[1]); print(j[0], "ok", round(time.time()-t), flush=True)
    except Exception as e: print(j[0], "FAILED", e, flush=True)
if __name__ == "__main__":
    print(len(J), "cases", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p: list(p.imap_unordered(go, J, 1))
