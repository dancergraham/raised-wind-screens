"""Parametric 2D OpenFOAM (pimpleFoam, URANS k-omega SST) case: a single aerofoil, or a
reference fence, standing in a neutral atmospheric boundary layer.

x = downwind, y = up, ground at y = 0, object centred on x = 0.

Angle convention:  angle > 0 : rear edge higher, wind deflected UP   (downforce)
                   angle < 0 : rear edge lower,  wind deflected DOWN (lift)
The foil is a cambered NACA 4412, always mounted so that its camber helps the
deflection it is meant to give (mirrored for angle > 0; at 0 'camber' decides).
"""
import glob, hashlib, os, re, subprocess, math, shutil
import numpy as np

UREF, ZREF, Z0, KAPPA, CMU, NU = 10.0, 10.0, 0.01, 0.41, 0.09, 1.5e-5
XIN, XOUT, YTOP = -25.0, 60.0, 30.0
BOX = (-3.5, 4.0, 0.3, 7.0)      # unstructured region round the foil
LEVELS = {0: 1.5, 1: 1.0, 2: 0.65}   # mesh scale factors: coarse, base, fine
MODEL = "RNGkEpsilon"      # or kOmegaSST, kEpsilon, realizableKE (see HANDOVER: closure choice)
MAXCO = 40                 # the smallest foil cells limit the step; k-epsilon foils blow up without this
DT, END, AVG = 0.01, 30, 15           # time step, end time, averaging window (s)


def section(name="4412", n=60, te=0.004):
    """'mptt' = NACA four-digit; 'arcMMTT' = fore-aft symmetric: MM% parabolic arc camber, TT% elliptical thickness"""
    if name.startswith("arc"):
        m, t = int(name[3:5])/100, int(name[5:7])/100
        x = 0.5 * (1 - np.cos(np.linspace(0, math.pi, n))); yt = t*np.sqrt(np.maximum(x*(1-x), 0)) + te*x; yc = 4*m*x*(1-x); th = np.arctan(4*m*(1-2*x))
        return np.c_[x - yt*np.sin(th), yc + yt*np.cos(th)], np.c_[x + yt*np.sin(th), yc - yt*np.cos(th)]
    return naca4412(n, te, int(name[0])/100, int(name[1])/10 or .4, int(name[2:])/100)


def naca4412(n=60, te=0.004, m=0.04, p=0.4, t=0.12):
    x = 0.5 * (1 - np.cos(np.linspace(0, math.pi, n)))
    yt = 5 * t * (0.2969*np.sqrt(x) - 0.126*x - 0.3516*x**2 + 0.2843*x**3 - 0.1015*x**4)
    yc = np.where(x < p, m/p**2*(2*p*x - x*x), m/(1-p)**2*((1-2*p) + 2*p*x - x*x))
    th = np.arctan(np.where(x < p, 2*m/p**2*(p-x), 2*m/(1-p)**2*(p-x)))
    yt = yt + te * x
    up = np.c_[x - yt*np.sin(th), yc + yt*np.cos(th)]
    lo = np.c_[x + yt*np.sin(th), yc - yt*np.cos(th)]
    return up, lo                       # both run nose -> tail


def foil_points(chord, angle, height, camber=None, mirror=False, profile="4412"):
    """Closed outline: lower tail -> nose -> upper tail. height = mid-chord height."""
    up, lo = section(profile)
    inverted = (angle > 0) if camber is None else (camber > 0)
    if inverted:
        up, lo = lo * [1, -1], up * [1, -1]
    pts = np.vstack([lo[::-1], up[1:]]) - [0.5, 0.0]
    a = math.radians(angle)
    R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
    out = pts @ R * chord + [0, height]
    return out*[-1, 1] if mirror else out      # mirror: the same fixed foil met by wind from the other side


def make_mesh(path, foil=None, chord=1.0, level=1, screen=None):
    """screen = (y0, y1): put mesh lines exactly on the lower and upper edge of a raised screen"""
    import gmsh
    s = LEVELS[level]
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    g = gmsh.model.geo
    x1, x2, y1, y2 = BOX
    if screen: y2 = max(y2, screen[1]+2.5)      # keep the fine band above tall or high screens
    xs = [XIN, x1, x2, XOUT]; ys = [0.0, y1, 4.0, y2, YTOP]
    if screen: ys = [0.0, screen[0], screen[1], y2, YTOP]
    P = {(i, j): g.addPoint(x, y, 0) for i, x in enumerate(xs) for j, y in enumerate(ys)}
    def n_geo(L, d0, r):                 # cells needed for first size d0, growth r
        return max(2, round(math.log(1 + L*(r-1)/d0)/math.log(r)))
    gr = lambda r: 1 + (r-1)*s
    d = 0.1 * s
    nx = [(n_geo(x1-XIN, .12*s, gr(1.05)), -gr(1.05)), (round((x2-x1)/(.12*s)), 1),
          (n_geo(XOUT-x2, .12*s, gr(1.03)), gr(1.03))]
    ny = [(max(2, round(y1/d)), 1), (round((4-y1)/d), 1),
          (n_geo(y2-4, d, gr(1.05)), gr(1.05)), (n_geo(YTOP-y2, .22*s, gr(1.12)), gr(1.12))]
    if screen:
        ny = [(max(2, round(screen[0]/d)), 1), (max(3, round((screen[1]-screen[0])/d)), 1), (n_geo(y2-screen[1], d, gr(1.05)), gr(1.05)), ny[3]]
    H, V = {}, {}
    def line(a, b, n, r):
        l = g.addLine(a, b)
        g.mesh.setTransfiniteCurve(l, n+1, "Progression", r if r > 0 else 1/(-r)); return l
    for j in range(5):
        for i in range(3): H[i, j] = line(P[i, j], P[i+1, j], *nx[i])
    for i in range(4):
        for j in range(4): V[i, j] = line(P[i, j], P[i, j+1], *ny[j])
    surfs, foil_curves = [], []
    for i in range(3):
        for j in range(4):
            if foil is not None and i == 1 and j in (1, 2): continue
            cl = g.addCurveLoop([H[i, j], V[i+1, j], -H[i, j+1], -V[i, j]])
            sf = g.addPlaneSurface([cl]); g.mesh.setTransfiniteSurface(sf); g.mesh.setRecombine(2, sf)
            surfs.append(sf)
    if foil is not None:
        # the inner horizontal line at y=4 is not used in the unstructured region
        g.remove([(1, H[1, 2])])
        nn = (len(foil)-1)//2
        lc = 0.02*chord
        fp = [g.addPoint(x, y, 0, lc) for x, y in foil]
        lo = g.addSpline(fp[:nn+1]); up = g.addSpline(fp[nn:]); te = g.addLine(fp[-1], fp[0])
        ns = round(70/s)
        # clustered to nose and tail
        for c in (lo, up): g.mesh.setTransfiniteCurve(c, ns, "Bump", 0.15)
        g.mesh.setTransfiniteCurve(te, 3)
        foil_curves = [lo, up, te]
        out = g.addCurveLoop([H[1, 1], V[2, 1], V[2, 2], -H[1, 3], -V[1, 2], -V[1, 1]])
        inn = g.addCurveLoop([lo, up, te])
        sf = g.addPlaneSurface([out, inn]); g.mesh.setRecombine(2, sf); surfs.append(sf)
        g.synchronize()
        f = gmsh.model.mesh.field
        D = f.add("Distance"); f.setNumbers(D, "CurvesList", foil_curves); f.setNumber(D, "Sampling", 300)
        T = f.add("Threshold"); f.setNumber(T, "InField", D)
        f.setNumber(T, "SizeMin", 0.025*chord*s); f.setNumber(T, "SizeMax", 0.12*s)
        f.setNumber(T, "DistMin", 0.05*chord); f.setNumber(T, "DistMax", 0.05*chord+0.8)
        f.setAsBackgroundMesh(T)
        B = f.add("BoundaryLayer"); f.setNumbers(B, "CurvesList", foil_curves)
        f.setNumber(B, "Size", 0.0025); f.setNumber(B, "Ratio", 1.25)
        f.setNumber(B, "Thickness", 0.02*max(chord, .6)); f.setNumber(B, "Quads", 1)
        f.setNumbers(B, "FanPointsList", [fp[0], fp[-1]]); f.setNumbers(B, "FanPointsSizesList", [4, 4])
        f.setAsBoundaryLayer(B)
        for k in ("FromPoints", "FromCurvature", "ExtendFromBoundary"):
            gmsh.option.setNumber("Mesh.MeshSize"+k, 0)
    ext = g.extrude([(2, q) for q in surfs], 0, 0, 1, numElements=[1], recombine=True)
    g.synchronize()
    vols = [t for dm, t in ext if dm == 3]
    groups = dict(inlet=[], outlet=[], ground=[], top=[], foil=[], frontAndBack=[])
    for dm, t in gmsh.model.getBoundary([(3, v) for v in vols], combined=True, oriented=False):
        bb = gmsh.model.getBoundingBox(dm, t); e = 1e-3
        if bb[5]-bb[2] < e: k = "frontAndBack"
        elif bb[3]-bb[0] < e and abs(bb[0]-XIN) < e: k = "inlet"
        elif bb[3]-bb[0] < e and abs(bb[0]-XOUT) < e: k = "outlet"
        elif bb[4] < e: k = "ground"
        elif bb[1] > YTOP-e: k = "top"
        else: k = "foil"
        groups[k].append(t)
    for k, v in groups.items():
        if v: gmsh.model.setPhysicalName(2, gmsh.model.addPhysicalGroup(2, v), k)
    gmsh.model.setPhysicalName(3, gmsh.model.addPhysicalGroup(3, vols), "air")
    gmsh.option.setNumber("Mesh.Algorithm", 6); gmsh.option.setNumber("Mesh.RecombinationAlgorithm", 1)
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    gmsh.write(path); gmsh.finalize()


def hdr(cls, obj): return ("FoamFile { version 2.0; format ascii; class %s; object %s; }\n" % (cls, obj))


def write_case(d, foil=None, fence=None, z0=Z0, end=END, avg=AVG, dt=DT, model=MODEL):
    """fence = dict(H=height, kr=pressure-loss coefficient, dp = kr*rho*U^2)"""
    for s in ("0", "constant", "system"): os.makedirs(f"{d}/{s}", exist_ok=True)
    def w(f, cls, body):
        open(f"{d}/{f}", "w").write(hdr(cls, os.path.basename(f)) + body)
    us = KAPPA*UREF/math.log((ZREF+z0)/z0)
    k0 = us*us/math.sqrt(CMU)
    # inlet and top values follow the neutral log law
    abl = ("flowDir (1 0 0); zDir (0 1 0); Uref %g; Zref %g; z0 uniform %g; "
           "d uniform 0; ppMin (0 0 0); kappa %g; Cmu %g;" % (UREF, ZREF, z0, KAPPA, CMU))
    ut = us/KAPPA*math.log((YTOP+z0)/z0); ot = us/(math.sqrt(CMU)*KAPPA*(YTOP+z0))
    fb = "frontAndBack { type empty; }\n"
    F = lambda t: ("foil { %s }\n" % t) if foil is not None else ""
    w("0/U", "volVectorField", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform ({UREF} 0 0);
boundaryField {{ inlet {{ type atmBoundaryLayerInletVelocity; {abl} value uniform ({UREF} 0 0); }}
outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform ({UREF} 0 0); }}
ground {{ type noSlip; }} top {{ type fixedValue; value uniform ({ut:.6g} 0 0); }} {F('type noSlip;')} {fb} }}""")
    w("0/p", "volScalarField", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField {{ inlet {{ type zeroGradient; }} outlet {{ type fixedValue; value uniform 0; }}
ground {{ type zeroGradient; }} top {{ type zeroGradient; }} {F('type zeroGradient;')} {fb} }}""")
    w("0/k", "volScalarField", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform {k0:.6g};
boundaryField {{ inlet {{ type fixedValue; value uniform {k0:.6g}; }}
outlet {{ type zeroGradient; }} ground {{ type kqRWallFunction; value uniform {k0:.6g}; }}
top {{ type fixedValue; value uniform {k0:.6g}; }} {F('type kqRWallFunction; value uniform %.6g;' % k0)} {fb} }}""")
    w("0/omega", "volScalarField", f"""dimensions [0 0 -1 0 0 0 0]; internalField uniform 2;
boundaryField {{ inlet {{ type atmBoundaryLayerInletOmega; {abl} value uniform 2; }}
outlet {{ type zeroGradient; }} ground {{ type atmOmegaWallFunction; z0 uniform {z0}; d uniform 0; kappa {KAPPA}; Cmu {CMU}; value uniform 2; }}
top {{ type fixedValue; value uniform {ot:.6g}; }} {F('type omegaWallFunction; value uniform 2;')} {fb} }}""")
    et = us**3/(KAPPA*(YTOP+z0))
    w("0/epsilon", "volScalarField", f"""dimensions [0 2 -3 0 0 0 0]; internalField uniform 0.11;
boundaryField {{ inlet {{ type atmBoundaryLayerInletEpsilon; {abl} value uniform 0.1; }}
outlet {{ type zeroGradient; }} ground {{ type atmEpsilonWallFunction; z0 uniform {z0}; d uniform 0; kappa {KAPPA}; Cmu {CMU}; value uniform 0.1; }}
top {{ type fixedValue; value uniform {et:.6g}; }} {F('type epsilonWallFunction; value uniform 0.1;')} {fb} }}""")
    w("0/nut", "volScalarField", f"""dimensions [0 2 -1 0 0 0 0]; internalField uniform 0.3;
boundaryField {{ inlet {{ type calculated; value uniform 0; }} outlet {{ type calculated; value uniform 0; }}
ground {{ type atmNutkWallFunction; z0 uniform {z0}; boundNut false; kappa {KAPPA}; Cmu {CMU}; value uniform 0; }}
top {{ type calculated; value uniform 0; }} {F('type nutUSpaldingWallFunction; value uniform 0;')} {fb} }}""")
    w("constant/transportProperties", "dictionary", f"transportModel Newtonian; nu {NU};\n")
    w("constant/turbulenceProperties", "dictionary",
      "simulationType RAS; RAS { RASModel %s; turbulence on; printCoeffs off; }\n" % model)
    if fence:
        w("system/topoSetDict", "dictionary", f"""actions ( {{ name fenceSet; type cellSet; action new; source boxToCell;
 box ({fence.get('xa', -0.06)} {fence.get('y0', -1)} -1) ({fence.get('xb', 0.06)} {fence['H']} 2); }} {{ name fence; type cellZoneSet; action new; source setToCellZone; set fenceSet; }} );""")
        # one cell thick: dp/rho = 0.5 f L U^2 = kr U^2
        f = 2*fence["kr"]/fence["L"]
        w("constant/fvOptions", "dictionary", f"""fence {{ type explicitPorositySource; explicitPorositySourceCoeffs {{
 selectionMode cellZone; cellZone fence; type DarcyForchheimer; d (0 0 0); f ({f:.6g} 0 0);
 coordinateSystem {{ origin (0 0 0); e1 (1 0 0); e2 (0 1 0); }} }} }}""")
    forces = "" if foil is None else """
 forces { type forces; libs (forces); patches (foil); rho rhoInf; rhoInf 1.225; CofR (0 0 0); writeControl timeStep; writeInterval 10; }"""
    w("system/controlDict", "dictionary", f"""application pimpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime {end};
deltaT 0.0002; adjustTimeStep yes; maxCo {MAXCO}; maxDeltaT {dt}; writeControl adjustableRunTime; writeInterval {end-4:g}; purgeWrite 1; writeFormat ascii; writePrecision 7; timeFormat general;
runTimeModifiable false; libs (atmosphericModels);
functions {{ avg {{ type fieldAverage; libs (fieldFunctionObjects); timeStart {end-avg}; writeControl writeTime;
 fields ( U {{ mean on; prime2Mean on; base time; }} k {{ mean on; prime2Mean off; base time; }} ); }}
 centres {{ type writeCellCentres; libs (fieldFunctionObjects); writeControl writeTime; }}{forces} }}""")
    w("system/fvSchemes", "dictionary", """ddtSchemes { default backward; } gradSchemes { default cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) Gauss linearUpwind default; div(phi,k) Gauss upwind;
 div(phi,omega) Gauss upwind; div(phi,epsilon) Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; } interpolationSchemes { default linear; }
snGradSchemes { default limited 0.5; } wallDist { method meshWave; }""")
    w("system/fvSolution", "dictionary", """solvers { p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.05; }
 pFinal { $p; relTol 0.01; }
 "(U|k|omega|epsilon)(Final)?" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; } }
PIMPLE { nOuterCorrectors 2; nCorrectors 1; nNonOrthogonalCorrectors 0; consistent yes; }
relaxationFactors { equations { ".*" 1; } }""")


HOST_FILES = ("0/U", "0/p", "0/k", "0/omega", "0/epsilon", "0/nut", "system/*", "constant/*Properties", "constant/fvOptions", "constant/polyMesh/boundary", "m.msh")
def sync_to_container(box, work, d):
    """Docker's file sharing sometimes keeps showing the container an old copy of a file rewritten on the host
    (seen on Docker Desktop for Mac with a newly created folder). Compare checksums, copy any stale file in
    directly, and refuse to go on if the container still disagrees, so no solver starts from stale input."""
    files = [os.path.relpath(f, d) for g in HOST_FILES for f in glob.glob(f"{d}/{g}") if os.path.isfile(f)]
    sums = "".join(f"{hashlib.md5(open(f'{d}/{f}', 'rb').read()).hexdigest()}  {f}\n" for f in files).encode()
    inside = lambda *c, data: subprocess.run(["docker", "exec", "-i", "-w", work, box, *c], input=data, capture_output=True)
    stale = lambda: [l.rsplit(": ", 1)[0] for l in inside("md5sum", "-c", "--quiet", data=sums).stdout.decode().splitlines()]
    if not files: return
    old = stale()
    for f in old: inside("sh", "-c", 'cat > "$1.new" && mv "$1.new" "$1"', "sh", f, data=open(f"{d}/{f}", "rb").read())
    if old: print(f"{d}: container had stale {', '.join(old)}; copied in", flush=True)
    if inside("md5sum", "-c", "--status", data=sums).returncode: raise RuntimeError(f"container {box} does not see the current files in {d}")


def sh(cmd, d, log):
    """Run an OpenFOAM command in case directory d. Three ways to find OpenFOAM:
    already on PATH; FOAM_ACTIVATE='source .../etc/bashrc'; or FOAM_DOCKER=<container> with
    this directory mounted at /work (see run_mac.sh)."""
    box, pre = os.environ.get("FOAM_DOCKER"), os.environ.get("FOAM_ACTIVATE", "")
    line = (pre + " >/dev/null 2>&1; " if pre else "") + cmd
    argv = ["bash", "-c", line]
    if box:
        here = os.path.dirname(os.path.abspath(__file__))
        work = "/work/" + os.path.relpath(os.path.abspath(d), here); sync_to_container(box, work, d)
        argv = ["docker", "exec", "-w", work, box] + argv
    with open(f"{d}/{log}", "w") as f:
        r = subprocess.run(argv, cwd=d, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode: raise RuntimeError(f"{cmd} failed in {d}, see {log}")


def read_field(fn):
    t = open(fn).read()
    m = re.search(r"internalField\s+nonuniform List<(\w+)>\s*(\d+)\s*\(", t)
    n = int(m[2]); body = t[m.end():]
    if m[1] == "vector":
        body = body[:body.index("\n)")].replace("(", " ").replace(")", " ")
        return np.array(body.split(), float).reshape(n, 3)
    return np.array(body[:body.index("\n)")].split(), float)


def init_loglaw(d, z0):
    """start from the undisturbed boundary layer instead of a uniform stream"""
    sh("postProcess -func writeCellCentres -time 0", d, "log.centres")
    y = np.maximum(read_field(d+"/0/C")[:, 1], 0); us = KAPPA*UREF/math.log((ZREF+z0)/z0)
    u = us/KAPPA*np.log((y+z0)/z0); o = us/(math.sqrt(CMU)*KAPPA*(y+z0))
    for f, old, new in (("epsilon", "uniform 0.11", "List<scalar> %d\n(\n%s\n)" % (len(y), "\n".join("%.6g" % v for v in us**3/(KAPPA*(y+z0))))), ("U", f"uniform ({UREF} 0 0)", "List<vector> %d\n(\n%s\n)" % (len(y), "\n".join("(%.6g 0 0)" % v for v in u))),
                        ("omega", "uniform 2", "List<scalar> %d\n(\n%s\n)" % (len(y), "\n".join("%.6g" % v for v in o)))):
        t = open(f"{d}/0/{f}").read()
        open(f"{d}/0/{f}", "w").write(t.replace("internalField "+old, "internalField nonuniform "+new, 1))


def read_symm(fn):
    t = open(fn).read(); m = re.search(r"internalField\s+nonuniform List<symmTensor>\s*(\d+)\s*\(", t); b = t[m.end():]
    return np.array(b[:b.index("\n)")].replace("(", " ").replace(")", " ").split(), float).reshape(-1, 6)


def screen_zone(fence, level, thick=0.36):
    """raised or ground screen, `thick` metres deep, snapped to whole cells of the middle block"""
    n = round((BOX[1]-BOX[0])/(.12*LEVELS[level])); dx = (BOX[1]-BOX[0])/n
    m = max(1, round(thick/dx)); i0 = round((0-BOX[0])/dx - m/2)
    xa, xb = BOX[0]+i0*dx, BOX[0]+(i0+m)*dx
    return dict(fence, xa=round(xa+1e-3, 5), xb=round(xb-1e-3, 5), L=m*dx, dx=dx)


def run(d, foil_def=None, fence=None, level=1, z0=Z0, end=END, avg=AVG, dt=DT, keep=False, model=MODEL):
    """foil_def = dict(chord, angle, height[, camber]).  Leaves result.npz in d."""
    if os.path.exists(f"{d}/result.npz"): return
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    foil = foil_points(**foil_def) if foil_def else None
    raised = bool(fence and "y0" in fence)
    if fence: fence = screen_zone(fence, level) if raised else dict(fence, L=0.12*LEVELS[level])
    write_case(d, foil, fence, z0, end, avg, dt, model)
    make_mesh(f"{d}/m.msh", foil, foil_def["chord"] if foil_def else 1, level,
              (fence["y0"], fence["H"]) if raised and fence["y0"] > 0 else None)
    sh("gmshToFoam m.msh", d, "log.mesh")
    b = open(f"{d}/constant/polyMesh/boundary").read()
    b = re.sub(r"(frontAndBack\s*\{\s*type\s+)patch", r"\1empty", b)
    for q in ("ground", "foil"): b = re.sub(r"(\b%s\s*\{\s*type\s+)patch" % q, r"\1wall", b)
    open(f"{d}/constant/polyMesh/boundary", "w").write(b)
    if fence: sh("topoSet", d, "log.topo")
    sh("checkMesh", d, "log.check")
    init_loglaw(d, z0)
    # soft start: 4 s with first-order time stepping gets past the impulsive start, then second order
    def sub(f, *pairs):
        t = open(f"{d}/system/{f}").read()
        for a, b in pairs:
            assert a in t; t = t.replace(a, b)
        open(f"{d}/system/{f}", "w").write(t)
    A = (("fvSchemes", ("default backward", "default Euler")), ("fvSolution", ("nCorrectors 1; ", "nCorrectors 2; "), ("consistent yes", "consistent no")),
         ("controlDict", (f"endTime {end};", "endTime 4;"), (f"writeInterval {end-4:g};", "writeInterval 4;")))
    for f, *p in A: sub(f, *p)
    sh("pimpleFoam", d, "log.start")
    for f, *p in A: sub(f, *[(b, a) for a, b in p])
    sub("controlDict", ("startFrom startTime", "startFrom latestTime"))
    sh("pimpleFoam", d, "log.solve")
    T = f"{d}/{end}"
    out = dict(C=read_field(T+"/C")[:, :2], U=read_field(T+"/UMean")[:, :2], Uinst=read_field(T+"/U")[:, :2],
               k=read_field(T+"/kMean"), R=read_symm(T+"/UPrime2Mean"))
    if raised:       # loads from the momentum sink itself, per metre of span
        C, U = out["C"], out["U"]; q = (C[:, 0] > fence["xa"]) & (C[:, 0] < fence["xb"]) & (C[:, 1] > fence["y0"]) & (C[:, 1] < fence["H"])
        ny = len(np.unique(np.round(C[q, 1], 4))); dy = (fence["H"]-fence["y0"])/ny
        f = 1.225*fence["kr"]/fence["L"]*np.hypot(*U[q].T)*U[q, 0]*fence["dx"]*dy
        out["screen"] = np.array([fence["y0"], fence["H"], fence["kr"], f.sum(), (f*C[q, 1]).sum(), q.sum(), fence["L"]])
    if foil is not None:
        out["foil"] = foil
        fr = [[float(x) for x in re.sub(r"[()]", " ", l).split()] for l in
              open(f"{d}/postProcessing/forces/4/force.dat") if l[0] != "#"]
        out["force"] = np.array(fr)      # time, total(xyz), pressure, viscous
    np.savez_compressed(f"{d}/result.npz", **out)
    if not keep:
        for q in ("m.msh", "constant/polyMesh", str(end), "0", "4", "dynamicCode"):
            p = f"{d}/{q}"; shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else (os.path.exists(p) and os.remove(p))
