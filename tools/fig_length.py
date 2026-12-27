"""Static figure for the article: wind 10 m behind the middle, by length."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]; C = {r["case"]: r for r in csv.DictReader(open(ROOT/"data/cases.csv"))}; E = list(csv.DictReader(open(ROOT/"data/short_foil_estimate.csv")))
L = [5, 10, 20, 40, "endless"]; fig, ax = plt.subplots(figsize=(7, 3.8))
for lab, b, col, mk, fill in (("Porous, 2.2 m up", "raised_g2.2_h2", "#1546c0", "s", 1), ("Porous, 3.7 m up", "raised_g3.7_h2", "#1546c0", "s", 0), ("Fence on the ground", "ground_h2", "#1c120c", "^", 1)):
    q = [(i, C.get(f"lid120_{b}_inf" if s == "endless" else f"{b}_s{s}")) for i, s in enumerate(L)]; q = [(i, -100*float(r["shelter_10m"])) for i, r in q if r]; ax.scatter(*zip(*q), s=60, marker=mk, facecolor=col if fill else "white", edgecolor=col, linewidth=1.8, label=lab, zorder=3)
q = [(L.index(int(r["length_m"]) if r["length_m"] != "endless" else "endless"), -100*float(r["shelter"])) for r in E if r["position"] in ("middle", "endless") and float(r["distance_m"]) == 10]
ax.scatter(*zip(*q), s=60, color="#c93a00", label="Foil, 15° down, 2.2 m up (short ones estimated)", zorder=3)
ax.axhline(0, color="#1c120c", lw=1); ax.set_xticks(range(5), ["5 m", "10 m", "20 m", "40 m", "endless"]); ax.set_xlabel("Length of the screen"); ax.set_ylabel("Change in mean wind, %"); ax.grid(axis="y", color="#e4d6cc", lw=.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(.5, 1.2), ncol=2); fig.savefig(ROOT/"docs/fig-length.png", dpi=180, bbox_inches="tight")
