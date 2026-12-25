"""A linear finite element solver for a crank or a rod: second-order tetrahedra, one direct factorisation, many load cases.

    pip install numpy scipy meshio pypardiso

Lengths are in mm, forces in N, masses in tonnes, stresses in MPa. The part is elastic and has no contact: every load is a
pressure on a face or a force in the volume. model/checks/small_solve.py does the same for one static load case and meshes
the part itself; this one also takes acceleration loads and works out fatigue over a whole cycle.
"""
import gc
import time

import meshio
import numpy as np
import pypardiso
import scipy.sparse as sp

START = time.time()
EDGES = [(0, 1), (1, 2), (2, 0), (0, 3), (2, 3), (1, 3)]     # the order of gmsh's mid-side nodes
A, B = .5854101966249685, .1381966011250105
GAUSS = [(B, B, B), (A, B, B), (B, A, B), (B, B, A)]
TRIANGLE = ((2/3, 1/6, 1/6), (1/6, 2/3, 1/6), (1/6, 1/6, 2/3))


def log(*words):
    print("%5.0fs" % (time.time() - START), *words, flush=True)


def shape(r, s, t):
    """The ten shape functions at a point of the tetrahedron."""
    q = 1 - r - s - t
    return np.array([q*(2*q-1), r*(2*r-1), s*(2*s-1), t*(2*t-1), 4*q*r, 4*r*s, 4*q*s, 4*q*t, 4*s*t, 4*r*t])


def slope(r, s, t):
    """Their derivatives with respect to r, s and t."""
    q = 1 - r - s - t
    return np.array([[-(4*q-1)]*3, [4*r-1, 0, 0], [0, 4*s-1, 0], [0, 0, 4*t-1], [4*(q-r), -4*r, -4*r], [4*s, 4*r, 0],
                     [-4*s, 4*(q-s), -4*s], [-4*t, -4*t, 4*(q-t)], [0, 4*t, 4*s], [4*t, 0, 4*r]])


class Fem:
    def __init__(self, mesh, modulus, poisson):
        read = meshio.read(mesh)
        x = read.points
        # meshio may or may not swap the last two mid-side nodes, so the order is found from the coordinates
        tets = np.vstack([b.data for b in read.cells if b.type == "tetra10"]).astype(np.int64)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
        middle = (x[tets[:, [a for a, _ in EDGES]]] + x[tets[:, [b for _, b in EDGES]]]) / 2
        if np.abs(x[tets[:, 4:]] - middle).mean() > .5:
            tets = tets[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
        used = np.unique(tets)
        number = -np.ones(len(x), int)
        number[used] = np.arange(len(used))
        x, tets = x[used], number[tets]
        for _ in range(20):         # a curved element that is folded or nearly flat gets straight edges
            xt = x[tets]
            weight = np.stack([np.linalg.det(np.einsum("eia,ib->eab", xt, slope(*g))) for g in GAUSS], 1) / 24
            bad = weight.min(1) <= .15 * weight.max(1)
            if not bad.any():
                break
            for k, (i, j) in enumerate(EDGES):
                x[tets[bad][:, 4+k]] = (x[tets[bad][:, i]] + x[tets[bad][:, j]]) / 2
        assert weight.min() > 0
        n, count = len(tets), len(x)
        grad = np.empty((n, 4, 10, 3))
        for q, g in enumerate(GAUSS):
            d = slope(*g)
            grad[:, q] = np.einsum("ib,ebc->eic", d, np.linalg.inv(np.einsum("eia,ib->eab", xt, d)))
        self.X, self.T, self.B, self.W, self.N = x, tets, grad, weight, count
        self.lam, self.mu = modulus*poisson / ((1+poisson)*(1-2*poisson)), modulus / (2*(1+poisson))
        self.sign = 1               # 1 loads the inside of a hole, -1 the outside of a journal
        log("nodes", count, "tets", n, "volume", weight.sum().round(1))
        both = np.einsum("eqia,eqjb,eq->eijab", grad, grad, weight, optimize=True)
        trace = np.trace(both, axis1=3, axis2=4)
        k = self.lam*both + self.mu*both.transpose(0, 1, 2, 4, 3)
        for c in range(3):
            k[:, :, :, c, c] += self.mu*trace
        dof = (3*tets[:, :, None] + np.arange(3)).reshape(n, 30)
        k = k.transpose(0, 1, 3, 2, 4).reshape(n, 30, 30)
        self.K = sp.csr_matrix((k.ravel(), (np.repeat(dof, 30, 1).ravel(), np.tile(dof, (1, 30)).ravel())), shape=(3*count, 3*count))
        del k, both
        faces = tets[:, np.array([[0, 2, 1, 6, 5, 4], [0, 1, 3, 4, 9, 7], [0, 3, 2, 7, 8, 6], [1, 2, 3, 5, 8, 9]])].reshape(-1, 6)
        _, first, times = np.unique(np.sort(faces[:, :3], 1), axis=0, return_index=True, return_counts=True)
        self.faces = faces[first[times == 1]]
        p = x[self.faces[:, :3]]
        self.centre = p.mean(1)
        normal = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]) / 2
        self.area = np.linalg.norm(normal, axis=1)
        self.normal = normal / self.area[:, None]
        self.skin = np.unique(self.faces)

    def surface(self, chosen, traction):
        """Nodal forces of a traction, a function of position, on the chosen boundary faces."""
        f = np.zeros((self.N, 3))
        faces, area = self.faces[chosen], self.area[chosen]
        p = self.X[faces[:, :3]]
        for a, b, c in TRIANGLE:
            at = [a*(2*a-1), b*(2*b-1), c*(2*c-1), 4*a*b, 4*b*c, 4*c*a]
            t = traction(np.einsum("i,eic->ec", np.array((a, b, c)), p)) * area[:, None] / 3
            for nodes, value in zip(faces.T, at):
                for k in range(3):
                    f[:, k] += np.bincount(nodes, t[:, k]*value, self.N)
        return f

    def body(self, density, acceleration):
        """Nodal forces of the part's own mass, given its acceleration as a function of position."""
        f, xt = np.zeros((self.N, 3)), self.X[self.T]
        for q, g in enumerate(GAUSS):
            at = shape(*g)
            force = -density * acceleration(np.einsum("i,eic->ec", at, xt)) * self.W[:, q, None]
            for i in range(10):
                for k in range(3):
                    f[:, k] += np.bincount(self.T[:, i], force[:, k]*at[i], self.N)
        return f

    def bearing(self, chosen, direction, centre, axis):
        """A cosine pressure over half of a round face, pushing the part along `direction`, with a resultant of 1 N."""
        direction, centre, axis = (np.array(v, float) for v in (direction, centre, axis))

        def traction(p):
            r = p - centre
            r -= (r @ axis)[:, None]*axis
            r /= np.linalg.norm(r, axis=1)[:, None]
            w = r @ direction * self.sign
            return np.where(w > 0, w, 0)[:, None] * r * self.sign
        f = self.surface(chosen, traction)
        return f / (f.sum(0) @ direction)

    def solve(self, cases, pins):
        """The movement for each load case. `pins` are the degrees of freedom that stop the part drifting."""
        free = np.ones(3*self.N, bool)
        free[np.array(pins)] = False
        at = np.where(free)[0]
        self.B = self.B.astype("f4")
        upper = sp.triu(self.K[at][:, at], format="csr")
        self.K = None
        gc.collect()
        solver = pypardiso.PyPardisoSolver(mtype=2)
        solver.factorize(upper)
        log("factorised", len(at))
        moved = {}
        for name, f in cases.items():
            u = np.zeros(3*self.N)
            u[at] = solver.solve(upper, f.ravel()[at].copy())
            moved[name] = u.reshape(-1, 3).astype("f4")
        solver.free_memory(everything=True)
        log("solved", len(cases))
        return moved

    def stress(self, u, keep):
        """The stress at the kept nodes: xx, yy, zz, xy, yz, xz."""
        h = np.einsum("eqia,eib->eqab", self.B, u[self.T])
        e = (h + h.transpose(0, 1, 3, 2)) / 2
        s = 2*self.mu*e
        for c in range(3):
            s[:, :, c, c] += self.lam*np.trace(e, axis1=2, axis2=3)
        out_of = np.linalg.inv(np.array([[1-sum(g), *g] for g in GAUSS]))
        nodes = np.array(np.eye(4).tolist() + [[.5 if k in edge else 0 for k in range(4)] for edge in EDGES]) @ out_of
        at = np.einsum("iq,eqab->eiab", nodes, s)
        w = self.W.sum(1)
        total = np.bincount(self.T.ravel(), np.repeat(w, 10), self.N)
        out = np.empty((len(keep), 6))
        for k, (c, d) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (0, 2))):
            out[:, k] = (np.bincount(self.T.ravel(), (at[:, :, c, d]*w[:, None]).ravel(), self.N) / total)[keep]
        return out


def directions(count):
    """Directions spread evenly over half a sphere, as weights on xx, yy, zz, xy, yz, xz."""
    i = np.arange(count) + .5
    down, round_ = np.arccos(1 - i/count), np.pi*(1 + 5**.5)*i
    n = np.c_[np.cos(round_)*np.sin(down), np.sin(round_)*np.sin(down), np.cos(down)]
    return np.c_[n**2, 2*n[:, 0]*n[:, 1], 2*n[:, 1]*n[:, 2], 2*n[:, 0]*n[:, 2]]


def fatigue(stress, history, endurance, ultimate, steady=None, planes=directions(400)):
    """The Goodman factor on repeated and mean stress together, on the worst plane. Mean compression earns no credit.

    stress    (load case, node, 6), for a load of 1
    history   (load case, time), the size of each load
    steady    (node, 6), a stress that does not change
    Returns the factor, the highest and lowest stress on any plane, and the highest von Mises stress, at each node.
    """
    count = stress.shape[1]
    factor, high, low, mises = (np.zeros(count) for _ in range(4))
    for c in range(0, count, 1500):
        part = slice(c, c+1500)
        s6 = np.einsum("knj,kt->ntj", stress[:, part], history, optimize=True)
        if steady is not None:
            s6 = s6 + steady[part][:, None]
        x, y, z, xy, yz, xz = np.moveaxis(s6, 2, 0)
        mises[part] = np.sqrt(.5*((x-y)**2 + (y-z)**2 + (z-x)**2) + 3*(xy**2 + yz**2 + xz**2)).max(1)
        s = np.einsum("ntj,dj->ndt", s6, planes, optimize=True)
        most, least = s.max(2), s.min(2)
        used = (most-least)/2/endurance + np.maximum((most+least)/2, 0)/ultimate
        factor[part], high[part], low[part] = (1/np.maximum(used, 1e-9)).min(1), most.max(1), least.min(1)
    return factor, high, low, mises


def worst(points, factor, count=6, apart=6):
    """The nodes with the lowest factors, each at least `apart` mm from the others."""
    chosen = []
    for j in np.argsort(factor):
        if all(np.linalg.norm(points[j]-points[q]) > apart for q in chosen):
            chosen.append(j)
        if len(chosen) == count:
            break
    return chosen
