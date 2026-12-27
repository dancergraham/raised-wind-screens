"""Do the headline claims survive a finer mesh and a second closure?   python3 robust.py [workers]"""
import sys, time
from multiprocessing import Pool
from foilcase import run
from sweep import mid_height
F = lambda c, a, g=2.2: dict(foil_def=dict(chord=c, angle=a, height=mid_height(c, a, g)))
S = lambda g, h: dict(fence=dict(y0=g, H=g+h, kr=2.4))
R, K = "RNGkEpsilon", "kOmegaSST"
J = [("rng_foil_c2_a-15_L1", R, 1, F(2., -15)), ("rng_foil_c2_a+60_L1", R, 1, F(2., 60)), ("rng_foil_c1_a-15_L1", R, 1, F(1., -15)),
     ("sst_foil_c2_a-15_L0", K, 0, F(2., -15)), ("sst_foil_c1_a-15_L0", K, 0, F(1., -15)),
     ("rng_scr_g3.7_h2_k2.4_L1", R, 1, S(3.7, 2.)), ("sst_scr_g3.7_h2_k2.4_L0", K, 0, S(3.7, 2.)), ("rng_ground_h2_k2.4_L1", R, 1, S(0., 2.)), ("rng_scr_g3.7_h2_k2.4_L2", R, 2, S(3.7, 2.)), ("rng_empty_L2", R, 2, {})]
def go(j):
    n, m, lv, kw = j; t = time.time()
    try: run("runs/"+n, level=lv, model=m, **kw); print(n, "ok", round(time.time()-t), flush=True)
    except Exception as e: print(n, "FAILED", e, flush=True)
if __name__ == "__main__":
    print(len(J), "cases", flush=True)
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as p: list(p.imap_unordered(go, J, 1))
