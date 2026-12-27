"""The fixed shallow foils met by wind from the opposite side (sharp edge leading, tilted up)."""
import time
from multiprocessing import Pool
from foilcase import run
from sweep import mid_height
J = [(1., -15), (2., -15), (2., -8)]
def go(j):
    c, a = j; t = time.time(); n = f"rng_rev_g2.2_c{c:g}_a{a:+g}_L0"
    try: run("runs/"+n, level=0, model="RNGkEpsilon", foil_def=dict(chord=c, angle=a, height=mid_height(c, a, 2.2), mirror=True)); print(n, "ok", round(time.time()-t), flush=True)
    except Exception as e: print(n, "FAILED", e, flush=True)
if __name__ == "__main__":
    with Pool(3) as p: p.map(go, J, 1)
