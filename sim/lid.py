"""Effect of the lid height on endless screens (steady, one cell across)."""
import numpy as np, foilcase as F, finite as FI
from multiprocessing import Pool
S = {"ground_h2": (0., 2.), "raised_g2.2_h2": (2.2, 4.2), "raised_g3.7_h2": (3.7, 5.7), "raised_g2.2_h1": (2.2, 3.2)}
J = [(n, top, e) for top in (60, 120, 240) for n in S for e in (0, 1)]
def go(j):
    n, top, e = j; F.YTOP = FI.YTOP = float(top)
    try: FI.case(f"lid{top}_{n}_{'empty' if e else 'inf'}", *S[n], None, empty=bool(e), iters=3000)
    except Exception as x: print(j, "FAILED", repr(x), flush=True)
if __name__ == "__main__":
    with Pool(6, maxtasksperchild=1) as p: p.map(go, J, 1)
    from scipy.interpolate import LinearNDInterpolator as L
    from post import BAND
    X = np.array([2, 5, 10, 15, 20, 30, 40.]); G = np.meshgrid(X, BAND); ux = np.meshgrid(np.arange(-1.2, 1.21, .2), BAND)
    for n in S:
        for top in (30, 60, 120, 240):
            f = []
            for q in ("inf", "empty"):
                z = np.load(f"runs3d/{'' if top == 30 else f'lid{top}_'}{n}_{q}/result.npz"); f.append(L(z["C"][:, :2], np.linalg.norm(z["U"], axis=1)))
                if q == "inf": D, it = float(z["drag"]), int(z["iters"])
            print(f"{n:15s} lid {top:3d} m  S={(1-(f[0](*G)/f[1](*G)).mean(0)).round(3)} under={np.nanmax((f[0](*ux)/f[1](*ux)).mean(0))-1:+.3f} D={D:.1f} it={it}")
