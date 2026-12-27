"""Shallow, downward-deflecting foils: small shelter, but low load and slower air underneath.  python3 sweep_shallow.py [workers]"""
import sys, time
from multiprocessing import Pool
from foilcase import run
from sweep import mid_height
J = [(2.2, 3., -8), (2.2, 3., -15), (3.7, 3., -15), (3.7, 3., -8), (2.2, 2., -8), (2.2, 2., -20), (3., 2., -15), (3.7, 2., -15), (2.2, 1., -8), (2.2, 1., -20), (3.7, 1., -15)]
def go(j):
    g, c, a = j; t = time.time(); n = f"rng_foil_g{g:g}_c{c:g}_a{a:+g}_L0"
    try: run("runs/"+n, level=0, model="RNGkEpsilon", foil_def=dict(chord=c, angle=a, height=mid_height(c, a, g))); print(n, "ok", round(time.time()-t), flush=True)
    except Exception as e: print(n, "FAILED", e, flush=True)
if __name__ == "__main__":
    print(len(J), "cases", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as p: list(p.imap_unordered(go, J, 1))
