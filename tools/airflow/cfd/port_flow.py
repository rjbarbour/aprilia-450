#!/usr/bin/env python3
"""Steady air flow through one port of the custom head, valves open by a fixed lift, as on a flow bench (OpenFOAM).

    python3 tools/airflow/cfd/port_flow.py WORK_FOLDER [case ...]      runs the cases named in cases.json, or all of them
    python3 tools/airflow/cfd/port_flow.py WORK_FOLDER --collect       writes port_flow.csv and solved-from.json from the finished runs

Needs OpenFOAM (Ubuntu package `openfoam`, version 1912), NumPy and scikit-image. The flow is taken as incompressible, turbulent
(k-omega SST, wall functions) and steady. 28 inches of water (6.97 kPa) is applied between still air outside and the static pressure
in the cylinder. A case takes about 10 minutes on four cores. Nothing has been measured.
"""
import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")       # the grid is shared out between processes instead
import numpy as np

import shapes

HERE = Path(__file__).resolve().parent
RHO, NU, DP = 1.2, 1.5e-5, 6974.0
STAMP = "solved-from.json"


def openfoam():
    """The folder that holds etc/controlDict: WM_PROJECT_DIR if it is set, otherwise where the Ubuntu package put it."""
    if os.environ.get("WM_PROJECT_DIR"): return os.environ["WM_PROJECT_DIR"]
    if not shutil.which("dpkg"): return ""
    files = subprocess.run(["dpkg", "-L", "openfoam"], capture_output=True, text=True).stdout.splitlines()
    return next((f.removesuffix("/etc/controlDict") for f in files if f.endswith("/etc/controlDict")), "")


ENV = {**os.environ, "WM_PROJECT_DIR": openfoam()}
HEAD = 'FoamFile {{ version 2.0; format ascii; class {}; object {}; }}\n'


def put(path, text, kind="dictionary"):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(HEAD.format(kind, path.name) + text)


def setup(root, c):
    inlet = c["side"] == "inlet"
    tri, mark, end, n = shapes.surface(c["side"], c["lift"], c.get("stl_step", 0.4), c.get("body"), c.get("relief", 0.0))
    folder = root / "constant/triSurface"; folder.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(("walls", "port", "cylinder")):
        shapes.write_stl(folder / f"{name}.stl", tri[mark == i], name)
    base = c.get("base", 4.0)
    lo, hi = tri.reshape(-1, 3).min(0) - base * 1.01, tri.reshape(-1, 3).max(0) + base * 1.01
    if inlet: lo[0] = 0.0
    N = np.ceil((hi - lo) / base).astype(int); hi = lo + N * base
    v = [(lo[0], lo[1], lo[2]), (hi[0], lo[1], lo[2]), (hi[0], hi[1], lo[2]), (lo[0], hi[1], lo[2]), (lo[0], lo[1], hi[2]), (hi[0], lo[1], hi[2]), (hi[0], hi[1], hi[2]), (lo[0], hi[1], hi[2])]
    side = "symmetryPlane" if inlet else "patch"
    put(root / "system/blockMeshDict", "convertToMeters 0.001;\nvertices (" + " ".join("(%g %g %g)" % p for p in v) + ");\n"
        f"blocks (hex (0 1 2 3 4 5 6 7) ({N[0]} {N[1]} {N[2]}) simpleGrading (1 1 1));\nedges ();\nboundary (\n"
        f"middle {{ type {side}; faces ((0 4 7 3)); }}\nouter {{ type patch; faces ((1 2 6 5) (0 1 5 4) (3 7 6 2) (0 3 2 1) (4 5 6 7)); }}\n);\n")
    S = shapes.SIDE[c["side"]]; seat = np.array([S["x"], S["y"], shapes.SEAT_Z]) - c["lift"] / 2 * S["axis"]
    p = lambda q: "(%g %g %g)" % tuple(np.asarray(q) / 1000)
    balls = [("gap_a", seat, S["head"] / 2 + 4)] + ([] if inlet else [("gap_b", seat * [-1, 1, 1], S["head"] / 2 + 4)])
    geo = "".join(f"{b} {{ type searchableSphere; centre {p(q)}; radius {r / 1000}; }}\n" for b, q, r in balls)
    ref = "".join(f"{b} {{ mode inside; levels ((1 {c.get('gap_level', 3)})); }}\n" for b, *_ in balls)
    geo += f"below {{ type searchableBox; min (-0.045 -0.045 -0.05); max (0.045 0.045 0.01); }}\n"
    ref += "below { mode inside; levels ((1 1)); }\n"
    q0 = np.array(shapes.PORTS[c["side"]]["bore"][1]) - 8 * n + [0.37, 0, 0]
    put(root / "system/snappyHexMeshDict", f"""
castellatedMesh true; snap true; addLayers false;
geometry {{ walls.stl {{ type triSurfaceMesh; name walls; scale 0.001; }} port.stl {{ type triSurfaceMesh; name port; scale 0.001; }}
cylinder.stl {{ type triSurfaceMesh; name cylinder; scale 0.001; }} {geo} }}
castellatedMeshControls {{ maxLocalCells 4000000; maxGlobalCells 9000000; minRefinementCells 0; nCellsBetweenLevels 3; maxLoadUnbalance 0.1;
features (); refinementSurfaces {{ walls {{ level (1 {c.get('wall_level', 2)}); patchInfo {{ type wall; }} }} port {{ level (2 2); patchInfo {{ type patch; }} }} cylinder {{ level (0 0); patchInfo {{ type patch; }} }} }}
resolveFeatureAngle 25; refinementRegions {{ {ref} }} locationInMesh {p(q0)}; allowFreeStandingZoneFaces true; }}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 50; nRelaxIter 5; }}
addLayersControls {{ relativeSizes true; layers {{}} expansionRatio 1.2; finalLayerThickness 0.4; minThickness 0.1; nGrow 0; featureAngle 60; nRelaxIter 3; nSmoothSurfaceNormals 1; nSmoothNormals 3; nSmoothThickness 10; maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3; minMedianAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ maxNonOrtho 65; maxBoundarySkewness 20; maxInternalSkewness 4; maxConcave 80; minVol 1e-16; minTetQuality 1e-15; minArea -1; minTwist 0.02; minDeterminant 0.001; minFaceWeight 0.05; minVolRatio 0.01; minTriangleTwist -1; nSmoothScale 4; errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
    put(root / "system/controlDict", f"""application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {c.get('steps', 300)}; deltaT 1; writeControl timeStep; writeInterval 50;
purgeWrite 5; writeFormat ascii; writePrecision 7; runTimeModifiable false;
""")
    put(root / "system/fvSchemes", """ddtSchemes { default steadyState; } gradSchemes { default cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; } interpolationSchemes { default linear; } snGradSchemes { default limited 0.5; } wallDist { method meshWave; }
""")
    put(root / "system/fvSolution", """solvers { p { solver GAMG; smoother GaussSeidel; tolerance 1e-7; relTol 0.05; } Phi { $p; relTol 0.01; }
"(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; } }
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes; } potentialFlow { nNonOrthogonalCorrectors 5; }
relaxationFactors { equations { U 0.8; k 0.7; omega 0.7; } }
""")
    put(root / "system/decomposeParDict", "numberOfSubdomains 4; method hierarchical; hierarchicalCoeffs { n (1 2 2); delta 0.001; order zyx; }\n")
    put(root / "constant/transportProperties", f"transportModel Newtonian; nu {NU};\n")
    put(root / "constant/turbulenceProperties", "simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n")
    high, low = ("port", "cylinder") if inlet else ("cylinder", "port")
    mid = "middle { type symmetryPlane; }" if inlet else ""
    P0 = DP / RHO
    put(root / "0/p", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform 0; boundaryField {{ walls {{ type zeroGradient; }} {mid}
{high} {{ type totalPressure; p0 uniform {P0:.2f}; value uniform {P0:.2f}; }} {low} {{ type fixedValue; value uniform 0; }} }}\n""", "volScalarField")
    put(root / "0/U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0); boundaryField {{ walls {{ type noSlip; }} {mid}
{high} {{ type pressureInletOutletVelocity; value uniform (0 0 0); }} {low} {{ type pressureInletOutletVelocity; value uniform (0 0 0); }} }}\n""", "volVectorField")
    for f, dim, val, wall in (("k", "[0 2 -2 0 0 0 0]", 10.0, "kqRWallFunction"), ("omega", "[0 0 -1 0 0 0 0]", 3000.0, "omegaWallFunction")):
        put(root / f"0/{f}", f"""dimensions {dim}; internalField uniform {val}; boundaryField {{ walls {{ type {wall}; value uniform {val}; }} {mid}
port {{ type inletOutlet; inletValue uniform {val}; value uniform {val}; }} cylinder {{ type inletOutlet; inletValue uniform {val}; value uniform {val}; }} }}\n""", "volScalarField")
    put(root / "0/nut", f"dimensions [0 2 -1 0 0 0 0]; internalField uniform 0; boundaryField {{ walls {{ type nutkWallFunction; value uniform 0; }} {mid} \"(port|cylinder)\" {{ type calculated; value uniform 0; }} }}\n", "volScalarField")


def solve(root):
    steps = ["blockMesh", "decomposePar", "mpirun --allow-run-as-root --oversubscribe -np 4 snappyHexMesh -parallel -overwrite", "reconstructParMesh -constant -mergeTol 1e-6", "checkMesh",
             "rm -rf processor0 processor1 processor2 processor3", "decomposePar -force", "mpirun --allow-run-as-root --oversubscribe -np 4 potentialFoam -parallel",
             "mpirun --allow-run-as-root --oversubscribe -np 4 simpleFoam -parallel"]
    with open(root / "log", "w") as log:
        for s in steps:
            log.write(f"\n##### {s}\n"); log.flush()
            # snappy must not see the 0 folder's patches that do not exist yet
            if "snappy" in s or s == "blockMesh": (root / "0").rename(root / "0.keep") if (root / "0").exists() else None
            if s == "decomposePar -force" and (root / "0.keep").exists(): (root / "0.keep").rename(root / "0")
            if subprocess.run(s.split(), cwd=root, env=ENV, stdout=log, stderr=subprocess.STDOUT).returncode:
                raise SystemExit(f"{root.name}: '{s}' failed, see {root / 'log'}")


def port_flux(root):
    """Flow through the port's end (m3/s) at the last three written steps (200, 250 and 300). Read from the solver's own face fluxes, because
    the function objects that would report it stop with an error in Ubuntu's build of OpenFOAM."""
    flow = {}
    for f in root.glob("processor*/*/phi"):
        text = f.read_text(); text = text[text.index("boundaryField"):]
        block = re.search(r"^\s*port\s*\{(.*?)\}", text, re.S | re.M).group(1)
        m = re.search(r"nonuniform List<scalar>\s*(\d+)\s*\((.*?)\)", block, re.S)
        flow[int(f.parent.name)] = flow.get(int(f.parent.name), 0.0) + (sum(map(float, m.group(2).split())) if m else 0.0)
    return np.array([abs(flow[k]) for k in sorted(flow) if k][-3:])


def solved_from(cases):
    """The cases and the figures of the model that they are solved on. test_stored.py compares them with the model as it is."""
    return json.dumps({"cases": cases} | shapes.inputs(), indent=1) + "\n"


def collect(work, cases):
    rows = []
    for name, c in cases.items():
        if not (work / name / "done").exists(): continue
        q = port_flux(work / name) * (2 if c["side"] == "inlet" else 1)         # both valves; the inlet is half a model
        mean = q.mean()
        eff = mean / math.sqrt(2 * DP / RHO)
        D = shapes.SIDE[c["side"]]["head"] / 1000
        log = (work / name / "log").read_text(); cells = [w for w in log.splitlines() if w.strip().startswith("cells:")]
        rows.append(dict(case=name, port=c["side"], lift_mm=c["lift"], body=c.get("body", {}).get("joint", "none") if c.get("body") else "none", flow_l_s=round(1000 * mean, 2), cfm_at_28in=round(mean * 2118.88, 1),
                         effective_area_mm2=round(eff * 1e6, 1), curtain_coefficient=round(eff / (2 * math.pi * D * c["lift"] / 1000), 3), valve_area_coefficient=round(eff / (2 * math.pi / 4 * D * D), 3),
                         swing_percent=round(100 * (q.max() - q.min()) / mean / 2, 1), cells=int(cells[-1].split()[-1]) if cells else ""))
    with open(HERE / "port_flow.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    shutil.copy(work / STAMP, HERE / STAMP)
    for r in rows: print(r)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work", type=Path, help="folder outside the repository for the runs, about 200 MB a case"); ap.add_argument("case", nargs="*")
    ap.add_argument("--collect", action="store_true", help="only write port_flow.csv from the finished runs")
    a = ap.parse_args(); work = a.work.resolve(); cases = json.loads((HERE / "cases.json").read_text())["cases"]
    if not a.collect:
        work.mkdir(parents=True, exist_ok=True); stamp = work / STAMP
        if stamp.exists() and stamp.read_text() != solved_from(cases): raise SystemExit(f"{work} holds cases solved on other ports or settings: name an empty folder")
        if not stamp.exists() and any(work.glob("*/done")): raise SystemExit(f"{work} holds solved cases and no {STAMP} to say which ports they were solved on: name an empty folder")
        stamp.write_text(solved_from(cases))
        for name in a.case or cases:
            if (work / name / "done").exists(): continue
            subprocess.run(["rm", "-rf", str(work / name)]); setup(work / name, cases[name]); solve(work / name); (work / name / "done").touch(); print("done", name, flush=True)
    collect(work, cases)
