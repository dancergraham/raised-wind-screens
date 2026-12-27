"""Speed ratio fields for the page: three designs, one scale."""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from post import Res
e = Res("runs/rng_empty_L0"); x = np.arange(-6, 30.01, .08); y = np.arange(.1, 6.5, .05)
S = [("rng_ground_h2_k2.4_L0", "2 m porous fence on the ground: calm where people are", (0, 2)), ("rng_screen_h2_k2.4_L0", "Same screen raised to 2.2 m: a jet beneath, calm air overhead", (2.2, 4.2)), ("rng_foil_c2_a-15_L0", "2 m foil tilted 15° down: slightly calmer at pedestrian height", None)]
plt.rcParams.update({"font.size": 13, "font.family": "Helvetica"})
fig, A = plt.subplots(3, 1, figsize=(12, 8.6), sharex=True, layout="constrained")
for a, (n, t, s) in zip(A, S):
    r = Res("runs/"+n); c = a.contourf(x, y, r.grid(x, y)/e.grid(x, y), np.arange(.3, 1.71, .1), cmap="RdBu_r", extend="both"); a.set_aspect("equal")
    a.set_title(t, loc="left", fontsize=15, fontweight="bold"); a.set_ylabel("height, m")
    if s: a.plot([0, 0], s, c="k", lw=5, solid_capstyle="butt")
    else: a.fill(*r.foil.T, "k")
    a.axhline(2, c="k", ls=":", lw=1)
A[0].text(29.8, 2.1, "2 m", ha="right"); A[-1].set_xlabel("distance downwind, m")
fig.colorbar(c, ax=A, label="wind speed ÷ undisturbed", shrink=.6, ticks=[.4, .6, .8, 1, 1.2, 1.4, 1.6]); fig.savefig("../docs/fields.png", dpi=110)
