"""Does the section matter? 2 m chord (one at 1 m), 2.2 m headroom."""
import sys, time
from multiprocessing import Pool
from foilcase import run, foil_points
J = [("0012", 2., -8, 0), ("0012", 2., -15, 0), ("6412", 2., -8, 0), ("6412", 2., -15, 0), ("arc0004", 2., -8, 0), ("arc0004", 2., -15, 0), ("arc0408", 2., 0, 0), ("arc0808", 2., 0, 0), ("arc1208", 2., 0, 0), ("arc0808", 1., 0, 0), ("4412", 2., 0, 0), ("4412", 2., 0, 1)]
def go(j):
    p, c, a, m = j; t = time.time(); n = f"rng_prof_{p}{'rev' if m else ''}_c{c:g}_a{a:+g}_L0"; kw = dict(chord=c, angle=a, profile=p, mirror=bool(m))
    try: run("runs/"+n, level=0, model="RNGkEpsilon", foil_def=dict(kw, height=round(2.2-foil_points(height=0., **kw)[:, 1].min(), 3))); print(n, "ok", round(time.time()-t), flush=True)
    except Exception as e: print(n, "FAILED", e, flush=True)
if __name__ == "__main__":
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 8) as p: list(p.imap_unordered(go, J, 1))
