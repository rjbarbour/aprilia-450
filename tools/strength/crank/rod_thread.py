#!/usr/bin/env python3
"""Would a crack at the root of the titanium rod's thread grow? The bolt and the rod round it, solved as a ring-shaped section.

    python3 tools/strength/crank/rod_thread.py [size of the elements at the roots, mm: 0.012] [outer radius of the ring: 8.1]

The first loaded turn yields when the bolt is tightened, so a factor on stress says nothing there. The question is then whether the
part of the load that comes and goes is large enough to make a crack grow. The script gives the change in stress intensity for a crack
of several depths at the root of each turn, square to the largest stress. It is to be compared with the growth threshold of the alloy.

The threads are rings, not a helix. The flanks touch without friction. The rod is a ring as large in section as the ear round the bolt,
it stands on the joint, and the pull of the piston leaves it as shear on its outer side. Bending of the ear is in the pull only.
Lengths in mm, forces in N, stress in MPa.
"""
import sys
from pathlib import Path

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sp
from matplotlib.tri import LinearTriInterpolator, Triangulation

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sizes import parameter, rod_thread  # noqa: E402

PRELOAD, BOLT_CHANGE, PULL_CHANGE = 28000., 1200., 8500.   # N on each bolt: decision D-60; rod_joint.txt, the largest change, at the lowest preload; and rod_bolts.py, which adds 30% for the bending of the cap
SIZE, PITCH, CLEAR, TAPPED_FROM, TAPPED_TO = rod_thread()    # the thread, the clearance hole below it, and the thread's ends above the joint, from rod.part
RADIUS = SIZE/2
SLOPE, SHARP = np.tan(np.pi/6), RADIUS + .8660254*PITCH/8   # a flank's slope, and the radius at which two flanks would meet
ROOT = .8660254*PITCH/8                                     # the tap's rounded crest, the largest that fits the thread's standard outline, assumed
INNER, OUTER = RADIUS - .5413*PITCH, RADIUS - .07         # the flanks touch between these radii
BOLT_ROOT, PLAY = 3.387, .05                                # the bolt's root, and the gap on the flank that carries nothing, assumed
SEAT, THREAD_FROM, LENGTH, NECK = [parameter(*p) for p in (("rod", "seat_z"), ("rod_bolt", "thread_from"), ("rod_bolt", "under"), ("rod_bolt", "neck_r"))]
TITANIUM, BOLT = (114000., .33), (233000., .3)              # MPa and Poisson's ratio: rod.part and rod_bolt.part; the ratios are recalled
DEPTHS = (.05, .1, .2, .4, .8)
STIFF = 3e7                                                 # MPa per mm between flanks that touch
SOLID = np.array([[1/6, 1/6], [2/3, 1/6], [1/6, 2/3]])      # points of integration in a triangle
CORNERS = ((0, 0), (1, 0), (0, 1), (.5, 0), (.5, .5), (0, .5))


def half(r):
    """Half the width of a thread's groove at radius r."""
    return (SHARP-r)*SLOPE


def draw(fine, outer):
    """Mesh the rod and the bolt. Returns the nodes, both parts' triangles, the turns, and the lines by name."""
    turns = np.arange(TAPPED_FROM + PITCH/2, TAPPED_TO, PITCH)
    engaged = turns[turns > SEAT + THREAD_FROM + .4]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    g, mesh = gmsh.model.geo, gmsh.model.mesh
    lines, named = [], {"rod flanks": [], "bolt flanks": [], "roots": []}

    def point(r, z, size):
        return g.addPoint(r, z, 0, size)

    def line(a, b):
        lines.append(g.addLine(a, b))
        return lines[-1]

    def face():
        made = g.addPlaneSurface([g.addCurveLoop(lines)])
        lines.clear()
        return made

    def near(z):
        """The first turns carry the most, so they get the smallest elements."""
        return fine if z < engaged[0]+3.1 else 4*fine
    foot = point(CLEAR/2, 0, .5)
    last = point(CLEAR/2, TAPPED_FROM-.1, .15)
    line(foot, last)
    low = SHARP - 1.5*ROOT                                  # where a flank meets the rounded root
    for z in turns:
        s = near(z)
        a, b, c = point(INNER, z-half(INNER), max(2*s, .03)), point(OUTER, z-half(OUTER), s), point(low, z-half(low), s)
        line(last, a)
        named["rod flanks"].append((line(a, b), z))
        line(b, c)
        middle, bottom, d = point(SHARP-2*ROOT, z, s), point(RADIUS, z, s), point(low, z+half(low), s)
        for p, q in ((c, bottom), (bottom, d)):
            lines.append(g.addCircleArc(p, middle, q))
            named["roots"].append(lines[-1])
        last = point(INNER, z+half(INNER), max(2*s, .03))
        line(d, last)
    top, side, below, edge = point(INNER, TAPPED_TO, .2), point(outer, TAPPED_TO, 1.), point(outer, 6, 1.), point(outer, 0, 1.)
    line(last, top)
    line(top, side)
    named["side"], _, named["joint"] = line(side, below), line(below, edge), line(edge, foot)
    rod = face()

    start, neck, last = point(0, 0, 1.), point(NECK, 0, .4), point(NECK, SEAT+THREAD_FROM-.4, .1)
    named["pulled"] = line(start, neck)
    line(neck, last)
    for z in engaged:
        a, b = point(BOLT_ROOT, z-half(BOLT_ROOT), .06), point(INNER, z-half(INNER), .03)
        c, d, e = point(OUTER, z-half(OUTER), near(z)), point(OUTER, z+half(OUTER)-PLAY, .04), point(BOLT_ROOT, z+half(BOLT_ROOT)-PLAY, .06)
        line(last, a)
        line(a, b)
        named["bolt flanks"].append((line(b, c), z))
        line(c, d)
        line(d, e)
        last = e
    a, b = point(BOLT_ROOT, SEAT+LENGTH, .3), point(0, SEAT+LENGTH, 1.)
    line(last, a)
    line(a, b)
    line(b, start)
    bolt = face()
    g.synchronize()
    for flank, z in named["rod flanks"] + named["bolt flanks"]:
        mesh.setTransfiniteCurve(flank, int(np.ceil((OUTER-INNER)/np.cos(np.pi/6)/(2*fine if z < engaged[0]+3.1 else .06))) + 1)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 1.)
    mesh.generate(2)
    mesh.setOrder(2)
    tags, X, _ = mesh.getNodes()
    place = np.zeros(int(tags.max())+1, int)
    place[tags.astype(int)] = np.arange(len(tags))

    def nodes(dimension, entity, count):
        return place[mesh.getElements(dimension, entity)[2][0].astype(int)].reshape(-1, count)
    found = {k: [(nodes(1, t, 3), z) for t, z in v] if "flanks" in k else np.vstack([nodes(1, t, 3) for t in (v if isinstance(v, list) else [v])]) for k, v in named.items()}
    return X.reshape(-1, 3)[:, :2], nodes(2, rod, 6), nodes(2, bolt, 6), engaged, found


def stiffness(modulus, ratio):
    shear = modulus/(2+2*ratio)
    d = np.diag([2*shear, 2*shear, 2*shear, shear])
    d[:3, :3] += modulus*ratio/((1+ratio)*(1-2*ratio))
    return d                                                # radial, axial, hoop, shear


def strain(X, T, a, b):
    """How each triangle's strain at (a, b) follows from its nodes' movement, and the volume that the point stands for."""
    c = 1-a-b
    n = np.array([c*(2*c-1), a*(2*a-1), b*(2*b-1), 4*c*a, 4*a*b, 4*b*c])
    dn = np.array([[1-4*c, 1-4*c], [4*a-1, 0], [0, 4*b-1], [4*(c-a), -4*a], [4*b, 4*a], [-4*b, 4*(c-b)]])
    J = np.einsum("eni,nj->eij", X[T], dn)
    d, r = np.einsum("nj,eji->eni", dn, np.linalg.inv(J)), np.maximum(X[T][:, :, 0] @ n, 1e-6)
    M = np.zeros((len(T), 4, 12))
    M[:, 0, 0::2], M[:, 1, 1::2], M[:, 2, 0::2] = d[:, :, 0], d[:, :, 1], n/r[:, None]
    M[:, 3, 0::2], M[:, 3, 1::2] = d[:, :, 1], d[:, :, 0]
    return M, r*np.abs(np.linalg.det(J))*2*np.pi/6


def both(T):
    return np.stack([2*T, 2*T+1], 2).reshape(len(T), 12)


def axial(X, edges, total):
    """An even axial load on a line, total N."""
    f = np.zeros(2*len(X))
    for e in edges:
        for s, w in ((-.7745966692, 5/9), (0, 8/9), (.7745966692, 5/9)):
            x, along = np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s]) @ X[e], np.array([s-.5, s+.5, -2*s]) @ X[e]
            f[2*e+1] += np.array([s*(s-1)/2, s*(s+1)/2, 1-s*s])*w*np.hypot(*along)*x[0]
    return f*total/f.sum()


def solve(X, rod, bolt, lines):
    """The movement of the nodes under 1 N in the bolt and under 1 N of pull, and the share of the bolt's force on each turn."""
    N = len(X)
    K = sp.csr_matrix((2*N, 2*N))
    for T, d in ((rod, stiffness(*TITANIUM)), (bolt, stiffness(*BOLT))):
        k = sum(np.einsum("eki,kl,elj,e->eij", M, d, M, w, optimize=True) for M, w in (strain(X, T, a, b) for a, b in SOLID))
        q = both(T)
        K = K + sp.coo_matrix((k.ravel(), (np.repeat(q, 12, 1).ravel(), np.tile(q, 12).ravel())), shape=K.shape).tocsr()
    touching = []
    engaged = [z for _, z in lines["bolt flanks"]]
    for (a, z), (b, _) in zip([f for f in lines["rod flanks"] if f[1] in engaged], lines["bolt flanks"]):
        area = np.zeros(N)
        for e in a:
            area[e] += np.array([1, 1, 4])/6*np.hypot(*(X[e[0]]-X[e[1]]))*2*np.pi*X[e, 0]
        others = np.unique(b)
        for i in np.unique(a):
            j = others[np.argmin(np.hypot(*(X[others]-X[i]).T))]
            assert np.hypot(*(X[i]-X[j])) < 1e-6, "the flanks' nodes do not lie at the same points"
            touching.append((i, j, area[i], z))
    out = np.array([-SLOPE, 1])/np.hypot(SLOPE, 1)          # square to the flank that carries the load, from the rod to the bolt
    out = out if (X[lines["rod flanks"][0][0][0, 1]]-X[lines["rod flanks"][0][0][0, 0]]) @ out < 1e-6 else out*[-1, 1]
    g = np.r_[out, -out]
    rows, columns, values = [], [], []
    for i, j, area, _ in touching:
        q = [2*i, 2*i+1, 2*j, 2*j+1]
        rows += list(np.repeat(q, 4))
        columns += q*4
        values += list((np.outer(g, g)*area*STIFF).ravel())
    held = np.ones(2*N, bool)
    held[both(np.vstack([rod, bolt])).ravel()] = False
    held[2*np.unique(lines["joint"])+1] = True
    held[2*np.where(X[:, 0] < 1e-9)[0]] = True
    free = np.where(~held)[0]
    F = np.stack([axial(X, lines["pulled"], -1.), axial(X, lines["side"], 1.)], 1)
    U = np.zeros((2*N, 2))
    U[free] = pypardiso.spsolve((K + sp.coo_matrix((values, (rows, columns)), shape=K.shape)).tocsr()[free][:, free], F[free])
    push = np.array([(U[2*i:2*i+2]-U[2*j:2*j+2]).T @ out*area*STIFF for i, j, area, _ in touching])
    carried = push @ [PRELOAD, 0]
    assert (carried > 0).all() or (carried < 0).all(), "a flank lifts off, which this solve does not allow"
    turn = np.array([t[3] for t in touching])
    share = np.array([np.abs(push[turn == z, 0].sum())*abs(out[1]) for z in engaged])
    assert abs(share.sum()-1) < .01, "the turns do not carry the bolt's force"
    return U, share


if __name__ == "__main__":
    fine, outer = [float(v) for v in sys.argv[1:]] + [.012, 8.1][len(sys.argv)-1:]
    X, rod, bolt, engaged, lines = draw(fine, outer)
    U, share = solve(X, rod, bolt, lines)
    stress, count = np.zeros((len(X), 4, 2)), np.maximum(np.bincount(rod.ravel(), minlength=len(X)), 1)
    for k, (a, b) in enumerate(CORNERS):
        np.add.at(stress, rod[:, k], np.einsum("kl,elj,ejc->ekc", stiffness(*TITANIUM), strain(X, rod, a, b)[0], U[both(rod)], optimize=True))
    stress /= count[:, None, None]
    shape = Triangulation(X[:, 0], X[:, 1], np.vstack([rod[:, [0, 3, 5]], rod[:, [3, 1, 4]], rod[:, [5, 4, 2]], rod[:, [3, 4, 5]]]))
    roots = np.unique(lines["roots"])
    points, weights = np.polynomial.legendre.leggauss(40)
    print(f"Elements of {fine:g} mm at the roots, ring of {outer:g} mm radius, {len(X)} nodes")
    print("Turn, mm above   Share of the   Stress at the root when   Change at the root, MPa      Change in stress intensity, MPa sqrt(m), for a crack")
    print("the joint        bolt's force   tightened, no yield, MPa   from the bolt  from the pull  " + "  ".join(f"{d:4g}" for d in DEPTHS) + "  mm deep")
    for z, part in zip(engaged, share):
        near = roots[np.abs(X[roots, 1]-z) < .2]
        s = stress[near, :, 0]*PRELOAD
        most = (s[:, 0]+s[:, 1])/2 + np.hypot((s[:, 0]-s[:, 1])/2, s[:, 3])
        at, s = near[np.argmax(most)], s[np.argmax(most)]
        turn = .5*np.arctan2(2*s[3], s[0]-s[1])
        across, along = np.array([np.cos(turn), np.sin(turn)]), np.array([-np.sin(turn), np.cos(turn)])
        along = along if along[0] > 0 else -along

        def opening(depth):
            """The stress that would open a crack, at depths along it, for the change in the bolt's force and for the change in the pull."""
            q = X[at] + np.outer(np.maximum(depth, 1e-3), along)
            rr, zz, rz = (np.array([LinearTriInterpolator(shape, stress[:, k, c])(q[:, 0], q[:, 1]).filled(0) for c in (0, 1)]) for k in (0, 1, 3))
            return (rr*across[0]**2 + zz*across[1]**2 + 2*rz*across[0]*across[1])*[[BOLT_CHANGE], [PULL_CHANGE]]
        change = []
        for depth in DEPTHS:                                # an edge crack by its weight function (Tada, recalled), loaded by the stress without the crack
            x = depth*np.sin((points+1)*np.pi/4)
            by = 2*np.sqrt(depth/np.pi)*(opening(x)*(1.3-.3*(x/depth)**1.25)*weights*np.pi/4).sum(1)/np.sqrt(1000)
            change.append(max(abs(by[0]), abs(by[1]), abs(by.sum())))
        one = opening(np.zeros(1))[:, 0]
        print(f"{z:14.1f}   {part:12.0%}   {most.max():24.0f}   {one[0]:13.0f}  {one[1]:13.0f}  " + "  ".join(f"{c:4.2f}" for c in change))
