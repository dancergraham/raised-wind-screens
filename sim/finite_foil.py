"""Shallow foil at finite span: its 2D drag and lift applied to the air as a body force along the chord line (loading as sqrt((1-s)/s)).
Prescribed 2D lift is an upper bound at finite span. usage: finite_foil.py [workers] [ranks] [regex]"""
import math, re, sys, time
from multiprocessing import Pool
import numpy as np
import finite as FI, foilcase as F
from foilcase import hdr
T2D = {(2., -15.): (12.1, 122.0), (1., -15.): (7.0, 61.5)}       # N/m drag, uplift from the 2D runs
G = lambda s: math.asin(math.sqrt(s))+math.sqrt(s*(1-s))
def strips(c, a, gap, n=4):
    p = F.foil_points(c, a, 0.); p = p+[0, gap-p[:, 1].min()]; th = math.radians(-a); ym = gap+c/2*math.sin(th)
    out = []
    for i in range(n):
        s0, s1 = i/n, (i+1)/n; w = (G(s1)-G(s0))/G(1.); sm = (s0+s1)/2
        xa, xb = (s0-.5)*c*math.cos(th), (s1-.5)*c*math.cos(th); y = ym-(sm-.5)*c*math.sin(th); out.append((xa, xb, y-.15, y+.15, w))
    return out
orig = F.write_case
def patched(c, a, gap, half):
    D, Lf = T2D[(c, a)]; S = strips(c, a, gap); z = 9 if half is None else half; per = 1. if half is None else half
    def wc(d, foil=None, fence=None, **k):
        orig(d, None, fence, **k)
        ts = " ".join(f"{{ name s{i}; type cellSet; action new; source boxToCell; box ({xa:.4f} {ya:.4f} -1) ({xb:.4f} {yb:.4f} {z}); }} {{ name z{i}; type cellZoneSet; action new; source setToCellZone; set s{i}; }}" for i, (xa, xb, ya, yb, w) in enumerate(S))
        open(d+"/system/topoSetDict", "w").write(hdr("dictionary", "topoSetDict")+f"actions ( {ts} );")
        fv = " ".join(f"f{i} {{ type vectorSemiImplicitSource; active yes; selectionMode cellZone; cellZone z{i}; volumeMode absolute; sources {{ U (({-D/1.225*w*per:.6g} {-Lf/1.225*w*per:.6g} 0) 0); }} }}" for i, (*_, w) in enumerate(S))
        open(d+"/constant/fvOptions", "w").write(hdr("dictionary", "fvOptions")+fv)
    return wc
J = [(f"foil_c{c:g}_{'inf' if s is None else 's%g' % s}", c, s) for c in (2., 1.) for s in (None, 10., 20., 40.)]
RANKS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
def go(j):
    n, c, s = j; t = time.time(); a, gap = -15., 2.2; F.write_case = patched(c, a, gap, None if s is None else s/2)
    try:
        FI.case(n, gap, round(gap+c*math.sin(math.radians(15))+.15, 2), s, ranks=RANKS); r = np.load(f"runs3d/{n}/result.npz"); print(n, "ok", round(time.time()-t), "s iters", r["iters"], flush=True)
    except Exception as e: print(n, "FAILED", repr(e), flush=True)
if __name__ == "__main__":
    L = [j for j in J if re.search(sys.argv[3] if len(sys.argv) > 3 else ".", j[0])]
    with Pool(int(sys.argv[1])) as p: list(p.imap_unordered(go, L, 1))
