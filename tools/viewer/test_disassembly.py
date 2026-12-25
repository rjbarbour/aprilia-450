"""Checks on the take-apart planner with shapes whose answer is known.

    python3 -m unittest discover tools/viewer     (needs numpy, scipy, python-fcl, trimesh, rtree)
"""
import unittest

import numpy as np

import disassembly


def box(low, high):
    """A closed box as (vertices, normals, faces), with its own corners for each face."""
    low, high = np.array(low, float), np.array(high, float)
    vertices, normals, faces = [], [], []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        for end, sign in ((low, -1), (high, 1)):
            start = len(vertices)
            normal = np.zeros(3)
            normal[axis] = sign
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = np.zeros(3)
                p[axis] = end[axis]
                p[u] = (low, high)[a][u]
                p[v] = (low, high)[b][v]
                vertices.append(p)
                normals.append(normal)
            faces += [[start, start + 1, start + 2], [start, start + 2, start + 3]]
    return np.array(vertices), np.array(normals), np.array(faces)


def together(*meshes):
    offset, out = 0, ([], [], [])
    for v, n, f in meshes:
        out[0].append(v)
        out[1].append(n)
        out[2].append(f + offset)
        offset += len(v)
    return tuple(np.concatenate(x) for x in out)


X = np.array([1.0, 0, 0])


def plan(meshes, moves, **kw):
    return disassembly.plan(meshes, moves, list(meshes), kw.get("on", {}), kw.get("flexible", set()))


class Planner(unittest.TestCase):
    def test_takes_another_way_when_the_stated_way_is_blocked(self):
        meshes = {"block": box((0, 0, 0), (10, 10, 10)), "wall": box((20, -20, -20), (25, 30, 30))}
        out = plan(meshes, [("a", ["wall"], None), ("b", ["block"], -X * -1)])
        first = out["units"][0]
        self.assertEqual(first["parts"], ["block"])
        self.assertLessEqual(first["by"][0], 0)
        self.assertEqual(out["blocked"], [])

    def test_waits_for_the_part_in_the_way(self):
        # A pin in a closed-ended socket with a lid over its open end.
        socket = together(box((0, -10, -10), (5, 10, 10)), box((5, 6, -10), (30, 10, 10)),
                          box((5, -10, -10), (30, -6, 10)), box((5, -6, 6), (30, 6, 10)),
                          box((5, -6, -10), (30, 6, -6)))
        meshes = {"socket": socket, "pin": box((6, -4, -4), (28, 4, 4)), "lid": box((31, -10, -10), (34, 10, 10))}
        # Build it lists the lid before the pin, so the pin is tried first and has to wait.
        out = plan(meshes, [("a", ["socket"], None), ("b", ["lid"], X), ("c", ["pin"], X)])
        order = [u["parts"][0] for u in out["units"]]
        self.assertLess(order.index("lid"), order.index("pin"))
        self.assertEqual(out["blocked"], [])

    def test_reports_a_part_with_no_way_out(self):
        cage = together(box((-10, -10, -10), (-6, 10, 10)), box((6, -10, -10), (10, 10, 10)),
                        box((-6, -10, -10), (6, -6, 10)), box((-6, 6, -10), (6, 10, 10)),
                        box((-6, -6, -10), (6, 6, -6)), box((-6, -6, 6), (6, 6, 10)))
        meshes = {"cage": cage, "ball": box((-3, -3, -3), (3, 3, 3))}
        out = disassembly.plan(meshes, [("a", ["cage"], None), ("b", ["ball"], X)], list(meshes), {}, set())
        self.assertTrue(out["blocked"])

    def test_a_part_built_on_to_another_leaves_with_it(self):
        meshes = {"base": box((-20, -20, -20), (0, 20, 20)), "head": box((0, -10, -10), (10, 10, 10)),
                  "valve": box((10, -2, -2), (14, 2, 2))}
        out = plan(meshes, [("a", ["base"], None), ("b", ["valve"], X), ("c", ["head"], X)],
                   on={"valve": "head"})
        self.assertEqual([u["parts"] for u in out["units"]], [["head", "valve"], ["base"], ["valve"]])

    def test_a_rider_still_fitted_is_in_the_way(self):
        # The valve stands clear of the head's outline and is on the cap's stated way out.
        meshes = {"base": box((-20, -10, -10), (0, 10, 10)), "head": box((0, -10, -10), (10, 10, 10)),
                  "valve": box((10, 12, -2), (14, 16, 2)), "cap": box((20, 12, -2), (24, 16, 2))}
        out = plan(meshes, [("a", ["base"], None), ("b", ["valve"], X), ("c", ["head"], X), ("d", ["cap"], -X)],
                   on={"valve": "head"})
        first = out["units"][0]
        self.assertEqual(first["parts"], ["cap"])
        self.assertGreaterEqual(first["by"][0], 0)

    def test_no_part_passes_through_one_already_set_down(self):
        meshes = {"a": box((0, -52, 0), (10, -47, 10)), "b": box((20, 20, 0), (30, 30, 10)),
                  "c": box((100, -500, 0), (110, -490, 10))}
        out = plan(meshes, [("c", ["c"], X), ("b", ["b"], np.array([0.8, -0.6, 0])), ("a", ["a"], X)])
        first, second = out["units"][:2]
        self.assertEqual((first["parts"], second["parts"]), (["a"], ["b"]))
        low, high = meshes["b"][0].min(0), meshes["b"][0].max(0)
        parked = meshes["a"][0] + first["by"]
        for s in np.linspace(0, 1, 2000):
            off = s * np.array(second["by"])
            self.assertFalse(disassembly.boxes_meet(low + off + 0.5, high + off - 0.5, parked.min(0), parked.max(0)))

    def test_a_thin_wall_that_touches_nothing_is_not_in_the_way(self):
        # A cap with 0.4 mm walls goes over a boss with 0.1 mm to spare. Shrinking
        # the cap carries its outer face past the boss's side, which on its own
        # reads as a clash.
        cap = together(box((9, -5.6, -5.6), (9.4, 5.6, 5.6)), box((0, 5.2, -5.6), (9, 5.6, 5.6)),
                       box((0, -5.6, -5.6), (9, -5.2, 5.6)), box((0, -5.2, 5.2), (9, 5.2, 5.6)),
                       box((0, -5.2, -5.6), (9, 5.2, -5.2)))
        solids = {n: disassembly.Solid(*m) for n, m in
                  {"cap": cap, "boss": box((-10, -5.1, -5.1), (8.9, 5.1, 5.1))}.items()}
        found, _ = disassembly.blockers(solids, ["cap"], ["boss"], X, set())
        self.assertEqual(found, [])

    def test_an_overlap_deeper_than_the_allowance_is_in_the_way(self):
        solids = {"block": disassembly.Solid(*box((0, 0, 0), (10, 10, 10))),
                  "rib": disassembly.Solid(*box((20, 9.3, -5), (25, 20, 15)))}
        found, _ = disassembly.blockers(solids, ["block"], ["rib"], X, set())
        self.assertEqual(found, ["rib"])

    def test_a_part_on_a_part_of_a_loose_sub_assembly_leaves_with_the_sub_assembly(self):
        # A seal on a guide that is already in a head which has not yet gone on.
        moves = [("a", ["base"], None), ("b", ["guide"], X), ("c", ["seal"], X), ("d", ["head"], X)]
        on = {"guide": "head", "seal": "guide", "head": "base"}
        self.assertEqual(disassembly.riding(moves, {"base", "guide", "seal", "head"}, on),
                         {"head": ["guide", "seal"]})

    def test_a_part_added_once_its_carrier_is_fitted_belongs_to_what_holds_the_carrier(self):
        # An impeller screwed on to a shaft that is already in a loose pump.
        moves = [("a", ["cover"], None), ("b", ["shaft"], X), ("c", ["impeller"], X), ("d", ["pump"], X)]
        on = {"shaft": "pump", "impeller": "shaft", "pump": "cover"}
        self.assertEqual(disassembly.riding(moves, {"cover", "shaft", "impeller", "pump"}, on),
                         {"pump": ["shaft", "impeller"]})

    def test_a_sub_assembly_inside_another_comes_apart_after_it(self):
        # The child is built up before the parent, so its own riders are listed first.
        meshes = {"base": box((-20, -20, -20), (-10, 20, 20)), "grandchild": box((0, 0, 0), (2, 2, 2)),
                  "child": box((10, 0, 0), (12, 2, 2)), "parent": box((20, 0, 0), (22, 2, 2))}
        moves = [("a", ["base"], None), ("b", ["grandchild"], X), ("c", ["child"], X), ("d", ["parent"], X)]
        out = plan(meshes, moves, on={"grandchild": "child", "child": "parent", "parent": "base"})
        self.assertEqual([sorted(u["parts"]) for u in out["units"]],
                         [["child", "grandchild", "parent"], ["base"], ["child", "grandchild"], ["grandchild"]])


if __name__ == "__main__":
    unittest.main()
