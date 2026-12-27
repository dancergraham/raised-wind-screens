"""Closures against Wilson's (2004) porous fence, z = h/2, perpendicular wind. Measured ratios as quoted by Pena et al. (2016)."""
import csv, numpy as np
from post import Res, loglaw
X = np.array([2, 4, 6, 10.]); M = np.array([.48, .44, .48, .64])
R = [("measured", x, float(m)) for x, m in zip(X, M)]
print("measured", M)
for m in ("kOmegaSST", "RNGkEpsilon", "realizableKE", "kEpsilon"):
    u = Res(f"runs_baseline/val_{m}_fence").grid(2*X, [1.])[0]/loglaw(1., .0304)
    print(f"{m:14s} {u.round(2)}  bias {np.mean(u-M):+.3f}  rms {np.sqrt(np.mean((u-M)**2)):.3f}")
    R += [(m, x, round(float(v), 4)) for x, v in zip(X, u)]
with open("../data/validation_wilson.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["source", "distance_over_height", "speed_ratio"]); w.writerows((a, float(b), c) for a, b, c in R)
