"""Raw solver output (sim/runs, sim/runs3d) -> tidy CSV in data/ and compact JSON for the web page.
Needs the raw fields: run the simulations, or unpack the archive attached to the GitHub release (see README)."""
import base64
import csv
import json
import os
import re
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT/"sim")); os.chdir(ROOT/"sim")
import collect, finite_post as FP
from post import Res, BAND
from scipy.interpolate import LinearNDInterpolator as LN
TURB = {"rng": "RNG k-epsilon", "sst": "k-omega SST"}
COLS = "case dimension turbulence mesh family section size_m tilt_deg headroom_m length_m resistance_kr lid_m reversed_wind shelter_5m shelter_10m shelter_15m shelter_30m speedup_under drag_N_per_m uplift_N_per_m moment_Nm_per_m load_note".split()
r3 = lambda v: "" if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), 4)
cases, prof = [], []
for tag, lv in (("rng", 0), ("rng", 1), ("rng", 2), ("sst", 0)):
    for o in collect.table(tag, lv):
        n = o["case"]; q = re.search(r"_prof_(\w+?)(rev)?_c", n); k500 = o.get("kr") == 500
        cases.append(dict(case=n, dimension="2D unsteady", turbulence=TURB[tag], mesh=("coarse", "medium", "fine")[lv], family={"foil": "foil", "screen": "raised porous screen", "ground": "ground fence"}[o["kind"]] if not k500 else "raised solid screen",
            section=(q[1] if q else "4412") if o["kind"] == "foil" else "", size_m=round(o["size"], 2), tilt_deg=o.get("angle", ""), headroom_m=round(o["low"], 2), length_m="endless", resistance_kr=o.get("kr", ""), lid_m=30, reversed_wind=int("rev" in n),
            shelter_5m=r3(o["S5"]), shelter_10m=r3(o["S10"]), shelter_15m=r3(o["S15"]), shelter_30m=r3(o["prof"][29]), speedup_under="" if o["kind"] == "ground" else r3(o["under"]),
            drag_N_per_m="" if k500 else r3(o["drag"]), uplift_N_per_m=r3(o.get("lift")), moment_Nm_per_m="" if k500 else r3(o["moment"]), load_note="load not reliable for a near-solid momentum sink" if k500 else ""))
        prof += [(n, x+1, "endless", v) for x, v in enumerate(o["prof"])]
ux = np.meshgrid(np.arange(-1.2, 1.21, .2), BAND)
for d in sorted(Path("runs3d").glob("*/result.npz")):
    n = d.parent.name
    if "empty" in n or n.startswith("chk"): continue
    z = np.load(d); foil = "foil" in n; o = FP.one(n); y0 = float(z["y0"]); lid = re.match(r"lid(\d+)", n)
    if float(z["span"]) == 0:
        base = re.sub(r"_inf$", "", n) if not foil else "raised_g2.2_h2"; e = np.load(f"runs3d/{base}_empty/result.npz"); f, E = (LN(a["C"][:, :2], np.linalg.norm(a["U"], axis=1)) for a in (z, e)); o["under"] = float(np.nanmax((f(*ux)/E(*ux)).mean(0))-1)
    X = list(FP.XS); g = lambda x: o["mid"][X.index(x)]
    c = 1. if "c1" in n else 2.
    cases.append(dict(case=n, dimension="3D steady" if o["span"] else "2D steady", turbulence=TURB["sst" if n.startswith("sst") else "rng"], mesh="coarse", family="foil as body force" if foil else ("ground fence" if y0 == 0 else "raised porous screen"), section="4412" if foil else "",
        size_m=c if foil else round(float(z["y1"])-y0, 2), tilt_deg=-15 if foil else "", headroom_m=y0, length_m=o["span"] or "endless", resistance_kr="" if foil else 2.4, lid_m=int(lid[1]) if lid else 30, reversed_wind=0,
        shelter_5m=g(5), shelter_10m=g(10), shelter_15m=g(15), shelter_30m=g(30), speedup_under="" if y0 == 0 else r3(o["under"]), drag_N_per_m="" if foil else r3(float(z["drag"])), uplift_N_per_m="", moment_Nm_per_m="" if foil else r3(float(z["moment"])), load_note="forces prescribed from the 2D foil"+(", lift x 0.75" if "q75" in n else "") if foil else ""))
    prof += [(n, x, "middle" if o["span"] else "endless", v) for x, v in zip(X, o["mid"])]+([(n, x, "whole length", v) for x, v in zip(X, o["avg"])] if "avg" in o else [])
with open(ROOT/"data/cases.csv", "w", newline="") as f: w = csv.DictWriter(f, COLS, lineterminator="\n"); w.writeheader(); w.writerows(cases)
with open(ROOT/"data/profiles.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["case", "distance_m", "position", "shelter"]); w.writerows([(a, float(b), c, round(float(v), 4)) for a, b, c, v in prof])
# Short foil: the real 2D foil plus the end effect seen in the body-force model. 10 m assumes 25% lift loss, 20 m none.
e = Res("runs/rng_empty_L0"); r = Res("runs/rng_foil_c2_a-15_L0"); real = 1-np.nanmean(r.grid(FP.XS, BAND)/e.grid(FP.XS, BAND), 0)
by = {c["case"]: c for c in cases}; inf = FP.one("foil_c2_inf"); un = by["rng_foil_c2_a-15_L0"]["speedup_under"]; rows = [("endless", "endless", float(x), round(float(v), 4), un) for x, v in zip(FP.XS, real)]
for L, n in ((20, "foil_c2_s20"), (10, "foil_c2q75_s10")):
    o = FP.one(n)
    for k, lab in (("mid", "middle"), ("avg", "whole length")): rows += [(L, lab, float(x), round(float(v), 4), round(un+o["under"]-by["foil_c2_inf"]["speedup_under"], 4)) for x, v in zip(FP.XS, real+np.array(o[k])-np.array(inf["mid"]))]
with open(ROOT/"data/short_foil_estimate.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["length_m", "position", "distance_m", "shelter", "speedup_under"]); w.writerows(rows)
# compact fields for the explorer: speed ratio, 0..2 -> 0..250
x = np.arange(-6, 40.01, .25); y = np.arange(.1, 7.01, .1); ref = e.grid(x, y); F = {}
for n in ("ground_h2_k2.4", "ground_h1_k2.4", "screen_h1_k2.4", "screen_h2_k2.4", "scr_g3.7_h2_k2.4", "scr_g5.5_h1_k2.4", "foil_c2_a-15", "rev_g2.2_c2_a-15", "prof_arc1208_c2_a+0", "prof_4412_c2_a+0", "foil_g3.7_c2_a-15", "foil_c2_a+60", "foil_c1_a+90"):
    r = Res(f"runs/rng_{n}_L0"); q = r.grid(x, y)/ref; z = np.load(f"runs/rng_{n}_L0/result.npz")
    F[n] = dict(v=base64.b64encode(np.where(np.isnan(q), 255, np.clip(np.round(q*125), 0, 250)).astype("u1").tobytes()).decode(), shape=r.foil[::4].round(3).tolist() if r.foil is not None else None, screen=z["screen"][:2].tolist() if "screen" in z else None)
with open(ROOT/"docs/data/fields.js", "w") as f: f.write("window.RWS_FIELDS="); json.dump(dict(x0=-6, dx=.25, nx=len(x), y0=.1, dy=.1, ny=len(y), fields=F), f)
print(len(cases), "cases", len(prof), "profile points")
