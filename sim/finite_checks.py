"""Is the finite-span gain real? 1) screen across the full width must equal the infinite case 2) empty 3D box must stay undisturbed 3) second closure."""
import time, numpy as np, re, finite as FI
from multiprocessing import Pool
ZO = FI.ZOUT
def go(j):
    n, y0, y1, span, kw = j; t = time.time(); full = kw.pop("full", False)
    if full:      # same 3D mesh as the 10 m case, porous zone taken to the side boundary
        real = FI.F.write_case
        def wc(d, foil, fz, **k):
            real(d, foil, fz, **k); p = d+"/system/topoSetDict"; s = open(p).read(); open(p, "w").write(re.sub(r"(box \([^)]*\) \([\d.]+ [\d.]+) 2\)", r"\1 99.5)", s))
        FI.F.write_case = wc
    try: FI.case(n, y0, y1, span, ranks=3, **kw); r = np.load(f"runs3d/{n}/result.npz"); print(n, "ok", round(time.time()-t), "zone", r["nzone"], "iters", r["iters"], flush=True)
    except Exception as e: print(n, "FAILED", repr(e), flush=True)
J = [("chkfull_s10", 2.2, 4.2, 10, dict(full=True)), ("chkempty_s10", 2.2, 4.2, 10, dict(empty=True)), ("sst_raised_g2.2_h2_s10", 2.2, 4.2, 10, dict(model="kOmegaSST")), ("sst_raised_g2.2_h2_inf", 2.2, 4.2, None, dict(model="kOmegaSST")), ("sst_raised_g2.2_h2_empty", 2.2, 4.2, None, dict(model="kOmegaSST", empty=True))]
if __name__ == "__main__":
    with Pool(3, maxtasksperchild=1) as p: p.map(go, J, 1)
