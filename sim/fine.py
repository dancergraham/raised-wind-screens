"""Finest-mesh retry with a shorter time step (the default blows up at start-up)."""
import time
from multiprocessing import Pool
from foilcase import run
J = [("rng_scr_g3.7_h2_k2.4_L2", dict(fence=dict(y0=3.7, H=5.7, kr=2.4))), ("rng_empty_L2", {})]
def go(j):
    t = time.time()
    try: run("runs/"+j[0], level=2, model="RNGkEpsilon", dt=0.003, **j[1]); print(j[0], "ok", round(time.time()-t), flush=True)
    except Exception as e: print(j[0], "FAILED", e, flush=True)
if __name__ == "__main__":
    with Pool(2) as p: p.map(go, J, 1)
