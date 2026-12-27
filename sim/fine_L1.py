"""Medium-mesh screens, ground fence and empty reference with the shorter time step."""
import time
from multiprocessing import Pool
from foilcase import run
S = lambda g, h: dict(fence=dict(y0=g, H=g+h, kr=2.4))
J = [("rng_empty_L1", {}), ("rng_screen_h1_k2.4_L1", S(2.2, 1.)), ("rng_screen_h2_k2.4_L1", S(2.2, 2.)), ("rng_scr_g3.7_h2_k2.4_L1", S(3.7, 2.)), ("rng_ground_h2_k2.4_L1", S(0., 2.)), ("rng_empty_L0dt", {})]
def go(j):
    t = time.time()
    try: run("runs/"+j[0], level=0 if j[0].endswith("dt") else 1, model="RNGkEpsilon", dt=0.004, **j[1]); print(j[0], "ok", round(time.time()-t), flush=True)
    except Exception as e: print(j[0], "FAILED", e, flush=True)
if __name__ == "__main__":
    with Pool(6) as p: p.map(go, J, 1)
