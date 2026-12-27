"""Raw solver results -> dist/raw-results.zip for the GitHub release. Only the result files and the moment histories; no logs, owners or paths."""
import hashlib
import io
import re
import zipfile
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; S = ROOT/"sim"; (ROOT/"dist").mkdir(exist_ok=True); out = ROOT/"dist/raw-results.zip"
F = [p for d in ("runs", "runs3d") for p in sorted((S/d).glob("*/result.npz"))]+sorted((S/"runs").glob("*/postProcessing/forces/*/moment.dat"))+sorted((S/"runs_baseline").glob("val_*_fence/result.npz"))
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in F:
        b = p.read_bytes()
        if re.match(r"foil_", p.parent.name) and p.parents[1].name == "runs3d":      # these carried a load for a screen that was not there
            d = dict(np.load(io.BytesIO(b))); d["drag"] = d["moment"] = np.nan; q = io.BytesIO(); np.savez_compressed(q, **d); b = q.getvalue()
        z.writestr(zipfile.ZipInfo("sim/"+p.relative_to(S).as_posix(), (2026, 12, 27, 0, 0, 0)), b, zipfile.ZIP_DEFLATED)
print(len(F), "files", round(out.stat().st_size/1e6, 1), "MB sha256", hashlib.sha256(out.read_bytes()).hexdigest())
