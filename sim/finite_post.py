"""Finite spans: shelter at mid-span and averaged over the span, worst speed-up beyond the ends. -> finite.json"""
import glob, json, os, re, numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI, LinearNDInterpolator as LN
from post import BAND
XS = np.array([2, 5, 10, 15, 20, 30, 40.])
def grid(C, u):
    a = [np.unique(np.round(C[:, i], 3)) for i in range(3)]; a = [v[np.r_[True, np.diff(v) > .004]] for v in a]; i = [np.abs(C[:, j][:, None]-a[j]).argmin(1) if len(a[j]) < 400 else 0 for j in range(3)]
    G = np.full([len(v) for v in a], np.nan); G[tuple(i)] = u; assert not np.isnan(G).any(); return RGI(a, G, bounds_error=False, fill_value=None)
def one(n):
    z = np.load(f"runs3d/{n}/result.npz"); shape = re.sub(r"_(s\d+|inf)$", "", n); es = shape if not shape.startswith("foil") else "raised_g2.2_h2"
    e = np.load(f"runs3d/{es}_empty/result.npz"); E = LN(e["C"][:, :2], np.linalg.norm(e["U"], axis=1)); ref = E(*np.meshgrid(XS, BAND, indexing="ij"))
    sp = float(z["span"]); o = dict(case=n, span=sp, drag=float(z["drag"]), moment=float(z["moment"]), iters=int(z["iters"]))
    u = np.linalg.norm(z["U"], axis=1)
    if sp == 0:
        f = LN(z["C"][:, :2], u); o["mid"] = (1-(f(*np.meshgrid(XS, BAND, indexing="ij"))/ref).mean(1)).round(3).tolist(); return o
    f = grid(z["C"], u); Z = np.linspace(.1, sp/2+12, 80); P = np.stack(np.meshgrid(XS, BAND, Z, indexing="ij"), -1); S = 1-(f(P)/ref[:, :, None]).mean(1)
    ux = np.arange(-1.2, 1.21, .2); up = np.meshgrid(ux, BAND, indexing="ij"); o["under"] = float(((f(np.stack([*up, np.full(up[0].shape, .1)], -1))/E(*up)).mean(1).max()-1).round(3)); ins = Z <= sp/2; o["mid"] = S[:, 0].round(3).tolist(); o["avg"] = S[:, ins].mean(1).round(3).tolist(); k = np.unravel_index(S[:, ~ins].argmin(), S[:, ~ins].shape); o["end"] = float(S[:, ~ins].min().round(3)); o["endx"] = float(XS[k[0]]); o["endz"] = float((Z[~ins][k[1]]-sp/2).round(1)); return o
if __name__ == "__main__":
    O = [one(os.path.basename(os.path.dirname(p))) for p in sorted(glob.glob("runs3d/*/result.npz")) if "empty" not in p]; json.dump(O, open("finite.json", "w"), indent=1)
    print("x =", XS)
    for o in sorted(O, key=lambda o: (re.sub(r"_(s\d+|inf)$", "", o["case"]), -(o["span"] or 999))): print(f"{o['case']:22s} mid {o['mid']}"+(f"\n{'':22s} avg {o['avg']} beyond ends {o['end']:+.2f} at x={o['endx']:.0f}, {o['endz']} m out" if "avg" in o else "")+f"  D={o['drag']:.0f}")
