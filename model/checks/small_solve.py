"""A small linear stress solver for one part, used by piston_stress.py.

    pip install gmsh pypardiso scipy

Reads a STEP file, meshes it with ten-node tetrahedra, solves it, and returns the stress at the corner nodes.
Lengths are in mm, forces in N, stresses in MPa. Linear and elastic, with no contact: each load is a pressure on a face.
"""
import itertools
import math

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sparse

EDGES = [(0, 1), (1, 2), (2, 0), (0, 3), (2, 3), (1, 3)]     # the order of gmsh's mid-side nodes


class Solid:
    def __init__(self, step, modulus, poisson=0.33, size=2.0, per_turn=36, finest=0.4, half=None, fine_at=(), box=200, fine_edges=()):
        """half: 'x' keeps the metal at x > 0 only. fine_at: (x, y, z, radius, size) balls with a finer mesh.
        fine_edges: (x0, y0, z0, x1, y1, z1, size) boxes: every edge that lies inside a box gets a mesh of that size."""
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", 2)
        shape = gmsh.model.occ.importShapes(str(step))
        if half == "x":
            gmsh.model.occ.intersect(shape, [(3, gmsh.model.occ.addBox(0, -box, -box, box, 2 * box, 2 * box))])
        gmsh.model.occ.synchronize()
        for name, value in {"MeshSizeMax": size, "MeshSizeMin": finest, "MeshSizeFromCurvature": per_turn, "ElementOrder": 2, "Algorithm3D": 10}.items():
            gmsh.option.setNumber("Mesh." + name, value)
        balls = []
        for x, y, z, radius, local in fine_at:
            ball = gmsh.model.mesh.field.add("Ball")
            for key, value in {"XCenter": x, "YCenter": y, "ZCenter": z, "Radius": radius, "VIn": local, "VOut": size, "Thickness": radius}.items():
                gmsh.model.mesh.field.setNumber(ball, key, value)
            balls.append(ball)
        for edge_box in fine_edges:
            low, high, local = np.array(edge_box[:3]), np.array(edge_box[3:6]), edge_box[6]
            ends = {t: np.array(gmsh.model.getBoundingBox(1, t)) for _, t in gmsh.model.getEntities(1)}
            inside = [t for t, b in ends.items() if (b[:3] > low).all() and (b[3:] < high).all()]
            assert inside, "no edge lies inside the box"
            away, near = gmsh.model.mesh.field.add("Distance"), gmsh.model.mesh.field.add("Threshold")
            gmsh.model.mesh.field.setNumbers(away, "CurvesList", inside)
            gmsh.model.mesh.field.setNumber(away, "Sampling", 100)
            for key, value in {"InField": away, "SizeMin": local, "SizeMax": size, "DistMin": 1.5 * local, "DistMax": 1.5 * local + 3 * (size - local)}.items():
                gmsh.model.mesh.field.setNumber(near, key, value)
            balls.append(near)
        if balls:
            least = gmsh.model.mesh.field.add("Min")
            gmsh.model.mesh.field.setNumbers(least, "FieldsList", balls)
            gmsh.model.mesh.field.setAsBackgroundMesh(least)
        gmsh.model.mesh.generate(3)
        tags, points, _ = gmsh.model.mesh.getNodes()
        kinds, _, nodes = gmsh.model.mesh.getElements(3)
        lookup = np.zeros(int(tags.max()) + 1, int)
        lookup[tags.astype(int)] = np.arange(len(tags))
        tets = lookup[nodes[list(kinds).index(11)].astype(int).reshape(-1, 10)]
        gmsh.finalize()
        used, flat = np.unique(tets, return_inverse=True)
        self.points, self.tets = points.reshape(-1, 3)[used], flat.reshape(tets.shape)
        self.count = len(self.points)
        lame, shear = modulus * poisson / ((1 + poisson) * (1 - 2 * poisson)), modulus / 2 / (1 + poisson)
        self.elastic = np.diag([2 * shear] * 3 + [shear] * 3)
        self.elastic[:3, :3] += lame
        corners = np.concatenate([np.ones((len(self.tets), 4, 1)), self.points[self.tets[:, :4]]], 2)
        self.gradient = np.linalg.inv(corners)[:, 1:, :]
        self.volume = np.abs(np.linalg.det(corners)) / 6
        self.dof = (3 * self.tets[:, :, None] + np.arange(3)).reshape(len(self.tets), 30)
        self.stiffness = None                                # worked out by the first call of solve, because it needs most of the memory
        self._faces()
        self.solver = None
        self.trust = np.ones(len(self.tets))                 # each element's weight in the stress at its nodes
        self.held = np.zeros(3 * self.count, bool)
        if half == "x":
            self.held[3 * np.where(np.abs(self.points[:, 0]) < 1e-6)[0]] = True

    def _assemble(self, together=20000):
        """The stiffness matrix, from groups of elements so that the working memory stays small."""
        total = sparse.csr_matrix((3 * self.count,) * 2)
        for start in range(0, len(self.tets), together):
            some = slice(start, start + together)
            stiff, dof = 0, self.dof[some].astype(np.int32)
            for corner in range(4):
                at = [0.13819660] * 4
                at[corner] = 0.58541020
                strain = self._strain(at, some)
                stiff = stiff + np.einsum("eki,kl,elj,e->eij", strain, self.elastic, strain, self.volume[some] / 4, optimize=True)
            total = total + sparse.csr_matrix((stiff.ravel(), (np.repeat(dof, 30, 1).ravel(), np.tile(dof, (1, 30)).ravel())), shape=total.shape)
        return total

    def _strain(self, at, some=slice(None)):
        shape = np.zeros((10, 4))
        for i in range(4):
            shape[i, i] = 4 * at[i] - 1
        for k, (i, j) in enumerate(EDGES):
            shape[4 + k, i], shape[4 + k, j] = 4 * at[j], 4 * at[i]
        g = np.einsum("eij,nj->eni", self.gradient[some], shape)
        strain = np.zeros((len(g), 6, 30))
        for axis in range(3):
            strain[:, axis, axis::3] = g[:, :, axis]
        for row, (a, b) in zip((3, 4, 5), ((0, 1), (1, 2), (0, 2))):
            strain[:, row, a::3], strain[:, row, b::3] = g[:, :, b], g[:, :, a]
        return strain

    def _faces(self):
        """The outer faces: centres, outward normals times area, and unit normals."""
        t = self.tets
        faces = np.vstack([t[:, [0, 1, 2, 4, 5, 6]], t[:, [0, 3, 1, 7, 9, 4]], t[:, [1, 3, 2, 9, 8, 5]], t[:, [0, 2, 3, 6, 8, 7]]])
        _, first, times = np.unique(np.sort(faces[:, :3], 1), axis=0, return_index=True, return_counts=True)
        keep = first[times == 1]
        self.faces = faces[keep]
        p = self.points[self.faces[:, :3]]
        self.centres = p.mean(1)
        self.normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) / 2
        inside = self.points[np.vstack([t] * 4)[keep][:, :4]].mean(1)
        self.normals *= np.sign(((self.centres - inside) * self.normals).sum(1))[:, None]
        self.units = self.normals / np.linalg.norm(self.normals, axis=1)[:, None]

    def soften_flat(self, least=0.02):
        """Make nearly flat elements softer, in proportion to how flat they are. They hold almost no metal, but they slow a solver
        by repeated steps. Call it before anything is worked out from self.volume. Returns how many there are and their volume."""
        p = self.points[self.tets[:, :4]]
        longest = np.max([np.linalg.norm(p[:, i] - p[:, j], axis=1) for i, j in EDGES], axis=0)
        shape = 6 * 2 ** 0.5 * self.volume / longest ** 3       # 1 for a regular tetrahedron, 0 for a flat one
        flat = shape < least
        held = self.volume[flat].sum()
        self.volume = np.where(flat, self.volume * shape / least, self.volume)
        self.trust[shape < 5 * least] = 1e-9                 # their own stress means little
        self.beside_flat = np.unique(self.tets[flat])        # and the stress at their nodes is not to be trusted
        return int(flat.sum()), held

    def pressure(self, share):
        """Nodal forces for a pressure of share, one figure for each outer face, pushing into the metal."""
        force = np.zeros(3 * self.count)
        for j in range(3, 6):                                # a flat quadratic face passes all its load to its mid-side nodes
            np.add.at(force, 3 * self.faces[:, j, None] + np.arange(3), -self.normals * np.asarray(share)[:, None] / 3)
        return force

    def body(self, density, acceleration):
        """Nodal forces for a body force: density in g/mm3, acceleration in mm/s2 as three figures."""
        force = np.zeros((self.count, 3))
        weight = self.volume * density * 1e-6                # tonnes
        for nodes, part in ((self.tets[:, 4:], 1 / 5), (self.tets[:, :4], -1 / 20)):
            np.add.at(force, nodes, (weight * part)[:, None, None] * np.asarray(acceleration, float))
        return force.ravel()

    def hold(self, point, axes):
        """Hold the node nearest to point along the axes named, such as 'yz'."""
        node = np.argmin(np.linalg.norm(self.points - point, axis=1))
        for axis in axes:
            self.held[3 * node + "xyz".index(axis)] = True

    def hold_faces(self, chosen, axes):
        for node in np.unique(self.faces[chosen]):
            for axis in axes:
                self.held[3 * node + "xyz".index(axis)] = True

    def solve(self, force):
        """Hold every node before the first call. Returns (movement of each node, stress tensor at each node, reaction on the held nodes). Mid-side nodes have no stress."""
        free = ~self.held
        if self.stiffness is None:
            self.stiffness = self._assemble()
        if self.solver is None:                              # the upper half is enough for a symmetric matrix, and takes half the memory
            matrix = sparse.triu(self.stiffness[free][:, free], format="csr")
            matrix.sort_indices()
            self.matrix, self.solver = matrix, pypardiso.PyPardisoSolver(mtype=2)
            self.solver.factorize(matrix)
        moved = np.zeros(3 * self.count)
        moved[free] = self.solver.solve(self.matrix, force[free])
        left = (self.stiffness @ moved - force).reshape(-1, 3)
        return moved.reshape(-1, 3), self.stress(moved), (left * self.held.reshape(-1, 3)).sum(0)

    def stress(self, moved):
        """The stress tensor at each corner node, for the movement of every node in one row."""
        total, seen = np.zeros((self.count, 6)), np.zeros(self.count)
        for corner in range(4):
            at = [0.0] * 4
            at[corner] = 1.0
            stress = np.einsum("kl,elj,ej->ek", self.elastic, self._strain(at), moved[self.dof])
            np.add.at(total, self.tets[:, corner], stress * self.trust[:, None])
            np.add.at(seen, self.tets[:, corner], self.trust)
        s = total / np.where(seen > 0, seen, 1)[:, None]
        return s[:, [0, 3, 5, 3, 1, 4, 5, 4, 2]].reshape(-1, 3, 3)

    @staticmethod
    def factor(tensors, fatigue, tensile, directions=300):
        """The lowest fatigue factor at each node over a cycle that visits the stress tensors given: Goodman's line, on the
        stress square to each of many planes, with a compressive average counted as none."""
        i = np.arange(directions) + 0.5
        tilt, turn = np.arccos(1 - i / directions), math.pi * (1 + 5 ** 0.5) * i          # half a sphere, evenly covered
        normal = np.c_[np.cos(turn) * np.sin(tilt), np.sin(turn) * np.sin(tilt), np.cos(tilt)]
        pulls = np.stack([np.einsum("nab,da,db->nd", t, normal, normal, optimize=True) for t in tensors])
        top, bottom = pulls.max(0), pulls.min(0)
        used = ((top - bottom) / 2 / fatigue + np.maximum((top + bottom) / 2, 0) / tensile).max(1)
        return 1 / np.maximum(used, 1e-6)

    def highest(self, values, count=5, apart=4.0):
        """The highest values, each at least apart from the others: (value, place)."""
        found = []
        for node in itertools.islice(np.argsort(-values), 20000):
            if all(np.linalg.norm(self.points[node] - self.points[other]) > apart for other in found):
                found.append(node)
            if len(found) == count:
                break
        return [(float(values[n]), self.points[n].round(1).tolist()) for n in found]
