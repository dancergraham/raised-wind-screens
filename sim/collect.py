"""All finished runs/ cases -> table.json: shelter, gust-type shelter, underpass speed-up, loads, checks."""
import glob, json, os, re, sys
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from post import Res, BAND, loglaw, MOMDIR
RHO, G = 1.225, 3.0          # gust = mean + 3 sigma; sigma from resolved variance + modelled 2k/3
def field(r, d):
    z = np.load(d+"/result.npz"); s = np.sqrt(np.maximum((z["R"][:, 0]+z["R"][:, 3])/2 + 2/3*z["k"], 0))
    return LinearNDInterpolator(r.tri, np.hypot(*r.U[r.m].T)+G*s[r.m])
def one(d, e, ge):
    r = Res(d); z = np.load(d+"/result.npz"); n = os.path.basename(d); o = dict(case=n); g = field(r, d)
    scr = z["screen"] if "screen" in z else None
    if scr is not None: r.rear = float(scr[6]/2)
    at = lambda f, fe, x: float(1-(r.grid(np.linspace(r.rear+x-1, r.rear+x+1, 11), BAND, f)/e.grid(np.linspace(r.rear+x-1, r.rear+x+1, 11), BAND, fe)).mean())
    for x in (5, 10, 15): o[f"S{x}"] = at(None, None, x); o[f"G{x}"] = at(g, ge, x)
    front = r.foil[:, 0].min() if r.foil is not None else -r.rear
    X = np.arange(front-1, r.rear+1.01, .1); o["under"] = float(np.nanmean(r.grid(X, BAND)/e.grid(X, BAND), 0).max()-1)
    xs = np.arange(1, 41, 1.); f = lambda ff, fe: 1-np.nanmean(r.grid(r.rear+xs, BAND, ff)/e.grid(r.rear+xs, BAND, fe), 0)
    p, pg = f(None, None), f(g, ge); o.update(prof=[round(float(v), 3) for v in p], gprof=[round(float(v), 3) for v in pg], Smax=float(p.max()), xmax=float(xs[p.argmax()]), len30=int((p >= .3).sum()), Gmin=float(pg.min()))
    yy = np.arange(.3, 9, .1); hr = np.nanmax(r.grid(X, yy)/e.grid(X, yy), 1); o["gapmax"] = [round(float(v), 3) for v in hr]      # fastest ratio at each height, 1 m either side
    if r.foil is not None:
        q = re.search(r"_c([\d.]+)_a([+-]?[\d.]+)", n); c, a = float(q[1]), float(q[2]); t = r.force[:, 0]; w = t > t[-1]-15
        M = np.loadtxt([l.replace("(", " ").replace(")", " ") for l in open(f"{d}/postProcessing/forces/{MOMDIR(d)}/moment.dat") if l[0] != "#"])
        w1 = w & (t <= t[-1]-7.5); w2 = t > t[-1]-7.5
        o.update(kind="foil", size=c, angle=a, low=float(r.foil[:, 1].min()), top=float(r.foil[:, 1].max()), drag=float(np.average(r.force[w, 1])), lift=float(r.force[w, 2].mean()), moment=float(-M[-w.sum():, 3].mean()), drift=float(r.force[w2, 1].mean()/r.force[w1, 1].mean()-1))
    elif scr is not None: o.update(kind="ground" if scr[0] == 0 else "screen", size=float(scr[1]-scr[0]), kr=float(scr[2]), low=float(scr[0]), top=float(scr[1]), drag=float(scr[3]), moment=float(scr[4]))
    if "drag" in o: hm = (o["low"]+o["top"])/2; o["Cd"] = o["drag"]/(.5*RHO*loglaw(hm)**2*(o["top"]-o["low"]))
    return o
def table(tag="rng", lv=0):
    d0 = f"runs/{tag}_empty_L{lv}"
    if not os.path.exists(d0+"/result.npz"): return []
    e = Res(d0); ge = field(e, d0)
    return [one(d, e, ge) for d in sorted(glob.glob(f"runs/{tag}_*_L{lv}")) if os.path.exists(d+"/result.npz") and "empty" not in d]
if __name__ == "__main__":
    A = sys.argv[1:] or ["rng", "0"]; T = table(A[0], int(A[1])); json.dump(T, open(f"table_{A[0]}_L{A[1]}.json", "w"), indent=1)
    print(f"{'case':28s} S5   S10  S15 | G5   G10  G15 | under  drag  moment   Cd  S10/kNm")
    for o in sorted(T, key=lambda o: o.get("moment", 0)): print(f"{o['case']:28s}"+" ".join(f"{o[k]:4.2f}" for k in ("S5","S10","S15"))+" | "+" ".join(f"{o[k]:4.2f}" for k in ("G5","G10","G15"))+f" | {o['under']:+.2f} {o['drag']:6.1f} {o['moment']:7.1f} {o['Cd']:5.2f} {1000*o['S10']/o['moment']:6.2f} {o.get('drift',0):+.1%}")
