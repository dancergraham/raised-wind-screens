"""Finite-length screens standing in open flat ground: steady 3D RANS on a hex mesh, half model (symmetry at mid-span).
  python3 finite.py [workers] [ranks per case] [regex]
span=None is the infinitely long screen on the identical x-y mesh (one cell across), so the only change is the span."""
import math, os, re, shutil, sys, time
from multiprocessing import Pool
import numpy as np
import foilcase as F
from foilcase import hdr, sh, read_field, XIN, XOUT, YTOP, BOX
ZOUT = 30.0                       # clear width beyond the screen end
D, DX = .15, .1785714             # cell height and length near the screen (coarse level of the 2D study)
def n_geo(L, d, r): return max(2, round(math.log(1+L*(r-1)/d)/math.log(r)))
def ratio(L, n, d):               # total expansion (last/first cell) so the first cell is d
    lo, hi = 1.0000001, 1.6
    for _ in range(80):
        r = (lo+hi)/2; s = d*(r**n-1)/(r-1); lo, hi = (r, hi) if s < L else (lo, r)
    return r**(n-1)
def mesh(d, y0, y1, half):
    xs = [XIN, BOX[0], BOX[1], XOUT]; ys = ([0, y0] if y0 > 0 else [0])+[y1, YTOP]; zs = [0, 1] if half is None else [0, half, half+ZOUT]
    nx = [(n_geo(21.5, DX, 1.075), -1), (42, 0), (n_geo(56, DX, 1.045), 1)]
    ny = ([(round(y0/D), 0)] if y0 > 0 else [])+[(round((y1-y0)/D), 0), (n_geo(YTOP-y1, D, 1.1), 1)]
    nz = [(1, 0)] if half is None else [(max(8, n_geo(half, .2, 1.12)), -1), (n_geo(ZOUT, .2, 1.14), 1)]
    def g(L, n, s, dd): return 1 if s == 0 else (ratio(L, n, dd) if s > 0 else 1/ratio(L, n, dd))
    gx = [g(xs[i+1]-xs[i], *nx[i], DX) for i in range(3)]; gy = [g(ys[i+1]-ys[i], *ny[i], D) for i in range(len(ny))]; gz = [g(zs[i+1]-zs[i], *nz[i], .2) for i in range(len(nz))]
    X, Y, Z = len(xs), len(ys), len(zs); I = lambda i, j, k: i+X*(j+Y*k)
    V = "\n".join(f"({x} {y} {z})" for z in zs for y in ys for x in xs)
    B = "\n".join(f"hex ({I(i,j,k)} {I(i+1,j,k)} {I(i+1,j+1,k)} {I(i,j+1,k)} {I(i,j,k+1)} {I(i+1,j,k+1)} {I(i+1,j+1,k+1)} {I(i,j+1,k+1)}) ({nx[i][0]} {ny[j][0]} {nz[k][0]}) simpleGrading ({gx[i]:.6g} {gy[j]:.6g} {gz[k]:.6g})" for k in range(Z-1) for j in range(Y-1) for i in range(X-1))
    f = lambda L: " ".join("(%d %d %d %d)" % q for q in L); R = range
    P = dict(inlet=("patch", [(I(0,j,k), I(0,j,k+1), I(0,j+1,k+1), I(0,j+1,k)) for j in R(Y-1) for k in R(Z-1)]), outlet=("patch", [(I(X-1,j,k), I(X-1,j+1,k), I(X-1,j+1,k+1), I(X-1,j,k+1)) for j in R(Y-1) for k in R(Z-1)]),
             ground=("wall", [(I(i,0,k), I(i+1,0,k), I(i+1,0,k+1), I(i,0,k+1)) for i in R(X-1) for k in R(Z-1)]), top=("patch", [(I(i,Y-1,k), I(i,Y-1,k+1), I(i+1,Y-1,k+1), I(i+1,Y-1,k)) for i in R(X-1) for k in R(Z-1)]))
    a = [(I(i,j,0), I(i,j+1,0), I(i+1,j+1,0), I(i+1,j,0)) for i in R(X-1) for j in R(Y-1)]; b = [(I(i,j,Z-1), I(i+1,j,Z-1), I(i+1,j+1,Z-1), I(i,j+1,Z-1)) for i in R(X-1) for j in R(Y-1)]
    P.update(dict(frontAndBack=("empty", a+b)) if half is None else dict(mid=("symmetryPlane", a), side=("symmetryPlane", b)))
    open(d+"/system/blockMeshDict", "w").write(hdr("dictionary", "blockMeshDict")+f"scale 1; vertices ({V}); blocks ({B}); edges (); boundary ("+" ".join(f"{n} {{ type {t}; faces ({f(q)}); }}" for n, (t, q) in P.items())+");")
def case(name, y0, y1, span, kr=2.4, ranks=3, iters=1500, model="RNGkEpsilon", empty=False):
    d = "runs3d/"+name
    if os.path.exists(d+"/result.npz"): return
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d); half = None if span is None else span/2
    fz = dict(y0=y0, H=y1, kr=kr, xa=-.10614, xb=.249, L=2*DX)
    F.write_case(d, None, None if empty else fz, model=model)
    if half is not None:
        for f in os.listdir(d+"/0"):
            t = open(f"{d}/0/{f}").read(); open(f"{d}/0/{f}", "w").write(t.replace("frontAndBack { type empty; }", "mid { type symmetryPlane; } side { type symmetryPlane; }"))
        if not empty and "source" in open(d+"/system/topoSetDict").read() and "fenceSet" in open(d+"/system/topoSetDict").read():
            t = open(d+"/system/topoSetDict").read(); t = re.sub(r"box \(([^)]*)\) \(([\d.]+) ([\d.]+) 2\)", lambda m: f"box ({m[1]}) ({m[2]} {m[3]} {half})", t); open(d+"/system/topoSetDict", "w").write(t)
    w = lambda f, b: open(f"{d}/system/{f}", "w").write(hdr("dictionary", f)+b)
    w("controlDict", f"application simpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime {iters}; deltaT 1; writeControl timeStep; writeInterval {iters}; writeFormat ascii; writePrecision 7; libs (atmosphericModels); functions {{ centres {{ type writeCellCentres; libs (fieldFunctionObjects); writeControl writeTime; }} vols {{ type writeCellVolumes; libs (fieldFunctionObjects); writeControl writeTime; }} }}")
    w("fvSchemes", """ddtSchemes { default steadyState; } gradSchemes { default cellLimited Gauss linear 1; } divSchemes { default none; div(phi,U) bounded Gauss linearUpwind default; div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div(phi,epsilon) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; } interpolationSchemes { default linear; } snGradSchemes { default limited 0.5; } wallDist { method meshWave; }""")
    w("fvSolution", """solvers { p { solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; } "(U|k|omega|epsilon)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-10; relTol 0.1; } }
SIMPLE { nNonOrthogonalCorrectors 0; consistent yes; residualControl { p 2e-5; U 2e-6; "(k|epsilon|omega)" 2e-6; } } relaxationFactors { equations { U 0.8; ".*" 0.7; } }""")
    mesh(d, y0, y1, half); sh("blockMesh", d, "log.block")
    if not empty: sh("topoSet", d, "log.topo")
    F.init_loglaw(d, F.Z0)
    if half is None or ranks == 1: sh("simpleFoam", d, "log.solve")
    else:
        w("decomposeParDict", f"numberOfSubdomains {ranks}; method scotch;"); sh("decomposePar", d, "log.dec"); sh(f"mpirun --allow-run-as-root -np {ranks} simpleFoam -parallel", d, "log.solve"); sh("reconstructPar -latestTime", d, "log.rec")
    T = max((t for t in os.listdir(d) if re.fullmatch(r"\d+", t)), key=int); q = f"{d}/{T}"
    C, U, V, k = read_field(q+"/C"), read_field(q+"/U"), read_field(q+"/V"), read_field(q+"/k")
    if half is None: V = V/1.0
    empty = empty or "foil" in name      # foil cases carry prescribed forces, not a screen: no screen load to integrate
    m = np.zeros(len(C), bool) if empty else (C[:, 0] > fz["xa"]) & (C[:, 0] < fz["xb"]) & (C[:, 1] > y0) & (C[:, 1] < y1) & (C[:, 2] < (half or 9))
    f = 1.225*kr/fz["L"]*np.linalg.norm(U[m], axis=1)*U[m, 0]*V[m]; per = half or 1.0
    keep = (C[:, 0] > -8) & (C[:, 0] < 45) & (C[:, 1] < 8)
    np.savez_compressed(d+"/result.npz", C=C[keep].astype("f4"), U=U[keep].astype("f4"), k=k[keep].astype("f4"), drag=f.sum()/per if m.any() else np.nan, moment=(f*C[m, 1]).sum()/per if m.any() else np.nan, ncell=len(C), nzone=m.sum(), iters=int(T), span=span or 0, y0=y0, y1=y1)
    for n in os.listdir(d):
        if n.startswith("processor") or n in ("0", T, "constant"): shutil.rmtree(f"{d}/{n}", ignore_errors=True)
SHAPES = {"ground_h2": (0., 2.), "raised_g2.2_h2": (2.2, 4.2), "raised_g2.2_h1": (2.2, 3.2), "raised_g3.7_h2": (3.7, 5.7)}
J = [(f"{n}_inf", y0, y1, None, False) for n, (y0, y1) in SHAPES.items()]+[(f"{n}_empty", y0, y1, None, True) for n, (y0, y1) in SHAPES.items()]
J += [(f"{n}_s{s}", *SHAPES[n], s, False) for s in (10, 20, 40, 5) for n in ("ground_h2", "raised_g2.2_h2")]+[(f"{n}_s{s}", *SHAPES[n], s, False) for n in ("raised_g2.2_h1", "raised_g3.7_h2") for s in (10, 20)]
RANKS = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 3
def go(j):
    t = time.time()
    try: case(*j[:4], empty=j[4], ranks=RANKS); r = np.load(f"runs3d/{j[0]}/result.npz"); print(j[0], "ok", round(time.time()-t), "s cells", r["ncell"], "zone", r["nzone"], "iters", r["iters"], "D %.1f M %.1f" % (r["drag"], r["moment"]), flush=True)
    except Exception as e: print(j[0], "FAILED", e, flush=True)
if __name__ == "__main__":
    os.makedirs("runs3d", exist_ok=True); L = [j for j in J if re.search(sys.argv[3] if len(sys.argv) > 3 else ".", j[0])]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as p: list(p.imap_unordered(go, L, 1))
