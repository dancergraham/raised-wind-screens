import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from matplotlib.path import Path
from foilcase import UREF, ZREF, Z0

def loglaw(y, z0=Z0): return UREF*np.log((y+z0)/z0)/np.log((ZREF+z0)/z0)

class Res:
    def __init__(s, d):
        r = np.load(f"{d}/result.npz"); s.C, s.U, s.k = r["C"], r["U"], r["k"]
        s.foil = r["foil"] if "foil" in r else None
        s.force = r["force"] if "force" in r else None
        s.Uinst = r["Uinst"]; s.rear = 0.0 if s.foil is None else s.foil[:, 0].max()
        m = (s.C[:, 0] > -16) & (s.C[:, 0] < 58) & (s.C[:, 1] < 14)
        s.tri = Delaunay(s.C[m]); s.m = m
        s.speed = LinearNDInterpolator(s.tri, np.hypot(*s.U[m].T))
        s.kk = LinearNDInterpolator(s.tri, s.k[m])
    def grid(s, x, y, f=None):
        X, Y = np.meshgrid(x, y); v = (f or s.speed)(X, Y)
        if s.foil is not None: v[Path(s.foil).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)] = np.nan
        return v

BAND = np.arange(0.5, 2.01, 0.1)        # pedestrian band, m above ground
def ratio(r, e, xoff, y=BAND):
    """speed / undisturbed speed at the same points; xoff measured from the object's rear edge"""
    return r.grid(r.rear+xoff, y)/e.grid(r.rear+xoff, y)
def metrics(r, e):
    x = np.arange(0.1, 20.01, 0.1); q = ratio(r, e, x); prof = 1-q.mean(0)
    o = dict(red10=prof[x <= 10].mean(), red20=prof.mean(), peak=prof.max(), len30=0.1*(prof >= .3).sum(),
             red_1p5=1-ratio(r, e, x[x <= 10], np.array([1.5])).mean(), red_low=1-ratio(r, e, x[x <= 10], np.arange(.5, 1.01, .1)).mean())
    # same thing below the object
    if r.force is not None:
        F = r.force[-50:, 1:3].mean(0); o.update(drag=F[0], lift=F[1], liftrms=r.force[-50:, 2].std())
    return o

def design(d, r, e):
    """shelter at set distances, speed-up underneath, and loads per metre of span"""
    f = np.loadtxt([l.replace("(", " ").replace(")", " ") for l in open(f"{d}/postProcessing/forces/%s/moment.dat" % MOMDIR(d)) if l[0] != "#"]) if r.force is not None else None
    at = lambda x: 1-ratio(r, e, np.linspace(x-1, x+1, 11)).mean()
    lo = 0.0 if r.foil is None else r.foil[:, 0].min()
    under = r.grid(np.arange(lo-1, r.rear+1.01, .1), BAND)/e.grid(np.arange(lo-1, r.rear+1.01, .1), BAND)
    o = dict(S5=at(5), S10=at(10), S15=at(15), under=np.nanmean(under, 0).max()-1)
    if f is not None:
        t = r.force[:, 0]; w = t > t[-1]-15
        o.update(drag=r.force[w, 1].mean(), lift=r.force[w, 2].mean(), moment=-f[-w.sum():, 3].mean())
    return o
def MOMDIR(d):
    import os; return "4" if os.path.isdir(f"{d}/postProcessing/forces/4") else "0"
