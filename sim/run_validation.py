"""Porous ground fence with the roughness of Wilson's (2004) field test, four turbulence models. Writes runs_baseline/val_*; score with validate_wilson.py."""
import sys
from multiprocessing import Pool
from foilcase import run
def go(m):
    try: run(f"runs_baseline/val_{m}_fence", level=0, z0=.0304, model=m, fence=dict(H=2., kr=2.4)); print(m, "ok", flush=True)
    except Exception as e: print(m, "FAILED", e, flush=True)
if __name__ == "__main__":
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as p: p.map(go, ["kOmegaSST", "RNGkEpsilon", "realizableKE", "kEpsilon"], 1)
