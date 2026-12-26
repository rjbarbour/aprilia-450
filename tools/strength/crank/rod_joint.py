#!/usr/bin/env python3
"""Fatigue of the connecting rod and its cap as two parts, held together by the bolts.

    python3 tools/strength/crank/rod_joint.py ROD.msh PRESSURES.npz [--cases upper_9000,upper_6000*1.2] [--preload 32300]

ROD.msh comes from rod_joint_mesh.py and PRESSURES.npz from tools/strength/pressures.py. rod.py takes the rod and cap as one
piece and leaves out the bolts, so it cannot show the stress where a bolt head sits in the cap. Here the joint can open but does
not slide. The crankpin and the gudgeon pin sit in their bores with clearance and press only where they touch, without friction. The
bolts are tightened, and the shells and the bush press outward on the bores. The pressures between the parts are found from how much each part gives (a quadratic
program, solved by trying which patches touch).

A case is the name of a pressure history, with a factor on the pressure after a star. none_9900 is 9,900 rpm without gas pressure.
The stress at the threads in the rod is not reported: a plain hole stands in for them, and the figure there changes with the mesh.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pypardiso
import scipy.sparse as sp
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / "loadcases")]
import loadcases as lc  # noqa: E402
from fem import Fem, fatigue, log, worst  # noqa: E402
from rod import DENSITY, ENDURANCE, MODULUS, POISSON, ULTIMATE  # noqa: E402
from rod_loads import histories  # noqa: E402
from sizes import SIZE, parameter  # noqa: E402

BIG, SMALL, HALF_WIDTH = SIZE["big_end"]/2, SIZE["small_bush"]/2, 8.5     # bores' radii as drawn, and half the shell's width, mm
BOLT_Y, SEAT_Z = parameter("rod", "bolt_y"), parameter("rod", "seat_z")  # the bolts' axes and the seats of their heads, mm
TAPPED_FROM, TAPPED_TO, THREAD_RADIUS = 4, 18, 3.5                         # the tapped length in the rod, and the plain hole drawn for it, mm
HEAD_RADIUS, NECK_RADIUS = parameter("rod_bolt", "head_d")/2, parameter("rod_bolt", "neck_r")                # the bolt's head and its neck, mm
BOLT_THREAD, BOLT_LENGTH = parameter("rod_bolt", "thread_from"), parameter("rod_bolt", "under")              # from under the head to its thread and to its end, mm
THREAD_FROM, THREAD_TO = max(TAPPED_FROM, SEAT_Z+BOLT_THREAD), min(TAPPED_TO, SEAT_Z+BOLT_LENGTH)            # where the two threads engage, mm
PRELOAD, CRUSH = 32300., 15.5                                              # N a bolt (D-35); pressure of the shells and bush on the bores, MPa (assumed)
CLEAR_BIG, CLEAR_SMALL = .025, .01                                         # clearance on the radius, mm
LAYER = 5e4                                                                # how stiff a shell or bush and its oil film are, MPa per mm, assumed
STEEL, BOLT_MODULUS = 205000., 233000.                                     # MPa: the gudgeon pin (recalled), and the bolt as in rod_bolt.part
PIN_OUT, PIN_IN = SIZE["gudgeon"]/2, SIZE["gudgeon"]/2-3.5                         # gudgeon pin's radii, mm
BOSS_FROM, BOSS_TO = 10.3, 21.5                                            # where the piston's boss carries the gudgeon pin, mm from its middle
PATCH = 1.7                                                                # size of the patches of pressure along the bores and on the joint, mm


def patches(u, v, step_v, area, around=False):
    """Split nodes at (u, v) into overlapping patches. Returns the share of a patch's 1 N that each node carries, and each patch's area."""
    a, b = (u-u.min())/PATCH, (v if around else v-v.min())/step_v
    count = round(2*np.pi/step_v) if around else int(np.ceil(b.max())) + 2
    rows, columns, shares = [], [], []
    for i in (0, 1):
        for j in (0, 1):
            p, q = np.floor(a)+i, np.floor(b)+j
            rows.append(np.arange(len(u)))
            columns.append(p*count + (q % count if around else q))
            shares.append((1-abs(a-p))*(1-abs(b-q))*area)
    rows, columns, shares = map(np.concatenate, (rows, columns, shares))
    some = shares > 1e-9
    names, columns = np.unique(columns[some], return_inverse=True)
    share = sp.csc_matrix((shares[some], (rows[some], columns)), shape=(len(u), len(names)))
    total = np.asarray(share.sum(0)).ravel()
    keep = total > 1e-3
    return share[:, keep] @ sp.diags(1/total[keep]), total[keep]


def pin_bends(x, s):
    """How far half the gudgeon pin, held at its middle, moves at x under 1 N at s, mm."""
    bending, shear = STEEL*np.pi/4*(PIN_OUT**4-PIN_IN**4), .5*np.pi*(PIN_OUT**2-PIN_IN**2)*STEEL/2.6
    near, far = np.minimum(x, s), np.maximum(x, s)
    return near**2*(3*far-near)/(6*bending) + near/shear


class Rod:
    """The two halves, how much they give at each patch, and the loads on them."""

    def __init__(self, mesh, length, preload=PRELOAD):
        self.preload = preload
        self.F = F = Fem(mesh, MODULUS, POISSON)
        X, C = F.X, F.centre
        round_face, r_big, r_small = np.abs(F.normal[:, 0]) < .3, np.hypot(C[:, 1], C[:, 2]), np.hypot(C[:, 1], C[:, 2]-length)
        bore = round_face & (np.abs(r_big-BIG) < .12) & (C[:, 0] < HALF_WIDTH)
        big, area_big = self.area_of(bore)
        small, area_small = self.area_of(round_face & (np.abs(r_small-SMALL) < .12))
        out_big, out_small = X[big, 1:], X[small, 1:]-[0, length]
        out_big, out_small = (v/np.linalg.norm(v, axis=1)[:, None] for v in (out_big, out_small))

        # The joint: each node of the cap there and the rod's node at the same point. They move together sideways
        level = np.where(np.abs(X[:, 2]) < 1e-6)[0]
        in_cap = np.unique(F.T[X[F.T[:, :4]].mean(1)[:, 2] < 0])
        cap, rod = np.intersect1d(level, in_cap), np.setdiff1d(level, in_cap)
        gap, pair = cKDTree(X[rod]).query(X[cap])
        assert gap.max() < 1e-6, "the joint's nodes do not lie at the same points"
        rod = rod[pair]
        follows = np.arange(3*F.N)
        follows[3*cap], follows[3*cap+1] = 3*rod, 3*rod+1
        tie = sp.csr_matrix((np.ones(3*F.N), (np.arange(3*F.N), follows)), shape=(3*F.N, 3*F.N))
        face, area = self.area_of((F.normal[:, 2] < -.999) & (np.abs(C[:, 2]) < 1e-6))
        carries = np.isin(rod, face)            # only mid-side nodes carry an even pressure on these elements
        rod, cap, area_joint = rod[carries], cap[carries], area[np.searchsorted(face, rod[carries])]

        self.bolts = [self.bolt(s) for s in (1, -1)]
        # half a bolt, as in model/checks/rod_bolts.py: the flare under the head counts as 4 mm of full shank, then the neck, the free thread
        # and a third of the engaged thread on the thread's root area
        self.bolt_gives = BOLT_MODULUS/2/(4/(np.pi*4**2) + (BOLT_THREAD-4)/(np.pi*NECK_RADIUS**2)
                                          + (THREAD_FROM-SEAT_Z-BOLT_THREAD + (THREAD_TO-THREAD_FROM)/3)/(np.pi/4*(8-.9382)**2))
        K = F.K
        for b in self.bolts:
            v = sp.csr_matrix(b.ravel()[:, None])
            K = K + self.bolt_gives*(v @ v.T)
        K = (tie.T @ K @ tie).tocsr()

        def near(*p):
            return int(np.argmin(((X-np.array(p))**2).sum(1)))
        held = np.ones(3*F.N, bool)
        held[np.unique(follows)] = False
        held[3*np.where(np.abs(X[:, 0]) < 1e-6)[0]] = True
        one, two = near(0, 0, 30), near(0, 0, 80)
        held[[3*one+1, 3*one+2, 3*two+1]] = True
        self.free, self.tie, F.K = np.where(~held)[0], tie, None
        self.upper = sp.triu(K[self.free][:, self.free], format="csr")
        self.upper.sort_indices()
        del K
        self.solver = pypardiso.PyPardisoSolver(mtype=2)
        self.solver.factorize(self.upper)
        log("factorised", len(self.free))

        share_big, self.area_big = patches(X[big, 0], np.arctan2(out_big[:, 1], out_big[:, 0]) % (2*np.pi), 2*np.pi/60, area_big, True)
        share_small, self.area_small = patches(X[small, 0], np.arctan2(out_small[:, 1], out_small[:, 0]) % (2*np.pi), 2*np.pi/36, area_small, True)
        share_joint, area_joint = patches(X[rod, 0], X[rod, 1], PATCH, area_joint)
        nodes = [len(big), len(small), len(rod)]
        push = sp.csc_matrix((np.r_[out_big[:, 0], out_big[:, 1], out_small[:, 0], out_small[:, 1], np.ones(len(rod)), -np.ones(len(rod))],
                              (np.r_[3*big+1, 3*big+2, 3*small+1, 3*small+2, 3*rod+2, 3*cap+2],
                               np.r_[np.tile(np.arange(nodes[0]), 2), np.tile(nodes[0]+np.arange(nodes[1]), 2), np.tile(nodes[0]+nodes[1]+np.arange(nodes[2]), 2)])),
                             shape=(3*F.N, sum(nodes)))
        self.push = (push @ sp.block_diag([share_big, share_small, share_joint])).tocsc()
        self.count = nb, ns, nj = len(self.area_big), len(self.area_small), len(area_joint)
        self.total = m = nb+ns+nj
        self.big, self.small, self.joint = slice(0, nb), slice(nb, nb+ns), slice(nb+ns, m)
        out_big, out_small, x = share_big.T @ out_big, share_small.T @ out_small, share_small.T @ X[small, 0]

        gives = np.hstack([self.push.T @ self.solve(self.push[:, c:c+100].toarray()) for c in range(0, m, 100)])
        gives = (gives+gives.T)/2
        gives[range(nb+ns), range(nb+ns)] += 1/(LAYER*np.r_[self.area_big, self.area_small])
        gives[range(nb+ns, m), range(nb+ns, m)] += 1e-10
        gives[self.small, self.small] += pin_bends(x[:, None], x[None])*(out_small @ out_small.T)
        self.gives = gives
        # The piston's bosses push on the gudgeon pin, most at their inner ends (assumed: five times as much as at the outer ends)
        boss = np.linspace(BOSS_FROM, BOSS_TO, 40)
        weight = 1 - .8*(boss-BOSS_FROM)/(BOSS_TO-BOSS_FROM)
        self.boss_bends = pin_bends(x[:, None], boss[None]) @ weight/weight.sum()
        self.out_small, self.pull = out_small, np.zeros((m, 4))
        self.pull[self.big, :2], self.pull[self.small, 2:] = out_big, out_small
        log("patches on the crankpin, gudgeon pin and joint:", nb, ns, nj)

        self.body = {"ay": F.body(DENSITY, lambda p: p*0 + [0, 1, 0]), "az": F.body(DENSITY, lambda p: p*0 + [0, 0, 1]),
                     "turn": F.body(DENSITY, lambda p: np.c_[p[:, 0]*0, -p[:, 2], p[:, 1]]), "spin": F.body(DENSITY, lambda p: np.c_[p[:, 0]*0, -p[:, 1], -p[:, 2]])}
        self.mass = 2*DENSITY*F.W.sum()
        self.middle = self.body["spin"][:, 2].sum()*2/self.mass
        self.inertia = -2*(self.body["turn"]*np.c_[X[:, 0]*0, -X[:, 2], X[:, 1]]).sum()
        self.steady = F.surface(bore, lambda p: np.c_[p[:, 0]*0, p[:, 1:]/np.linalg.norm(p[:, 1:], axis=1)[:, None]])*CRUSH
        self.steady = self.steady + sum(self.bolts)*self.tighten()/2

    def tighten(self):
        """The pull to put on each bolt, N, so that the preload is left in it at rest.

        The bolts are springs in the equations, so a bolt that pulls the rod and cap together also slackens as they give."""
        both = sum(self.bolts)
        moved = self.solve(np.stack([self.steady.ravel(), both.ravel()], 1))
        gaps, shorter = self.push[:, self.joint].T @ moved, both.ravel() @ moved
        gives, pull = self.gives[self.joint, self.joint], self.preload
        for _ in range(20):
            gap, on = gaps @ [1, pull/2], np.ones(len(gaps), bool)
            for _ in range(60):
                size = np.zeros(len(gap))
                size[on] = np.linalg.solve(gives[np.ix_(on, on)], -gap[on])
                new = np.where(on, size > 0, gives @ size + gap < 0)
                if (new == on).all():
                    break
                on = new
            else:
                raise RuntimeError("the search for the patches of the joint that touch did not settle")
            # the two bolts together, in half the rod
            left = pull - self.bolt_gives*(shorter @ [1, pull/2] + gaps[:, 1] @ size)
            if abs(left-self.preload) < 1:
                log("each bolt is pulled with %.1f kN, which leaves %.1f kN in it; the shells and the bolts press the joint together with %.1f kN" % (pull/1e3, left/1e3, 2*size.sum()/1e3))
                return pull
            pull += self.preload-left
        raise RuntimeError("the pull on the bolts did not settle")

    def area_of(self, faces):
        """The nodes that carry an even pressure on these faces, and the area that each carries."""
        area = sum(np.bincount(self.F.faces[faces][:, k], self.F.area[faces]/3, self.F.N) for k in (3, 4, 5))
        nodes = np.where(area > 0)[0]
        return nodes, area[nodes]

    def bolt(self, side):
        """The forces of 1 N in the bolt at y = side*BOLT_Y: its head on the seat, and its thread in the rod, most at the first turns (assumed)."""
        F, C = self.F, self.F.centre
        across = np.hypot(C[:, 0], C[:, 1]-side*BOLT_Y)
        seat = (np.abs(C[:, 2]-SEAT_Z) < 1e-3) & (np.abs(F.normal[:, 2]) > .99) & (across < HEAD_RADIUS)
        thread = (np.abs(across-THREAD_RADIUS) < .2) & (C[:, 2] > THREAD_FROM) & (C[:, 2] < THREAD_TO)
        assert seat.any() and thread.any()
        head = F.surface(seat, lambda p: np.tile([0, 0, 1.], (len(p), 1)))

        def grip(p):
            out = np.c_[p[:, 0], p[:, 1]-side*BOLT_Y]
            out /= np.linalg.norm(out, axis=1)[:, None]
            share = np.exp(-(p[:, 2]-THREAD_FROM)/5)
            return np.c_[.577*out*share[:, None], -share]           # a 60 degree thread also pushes outward
        turns = F.surface(thread, grip)
        return head/head[:, 2].sum() - turns/turns[:, 2].sum()

    def solve(self, forces):
        """The movement of every node for each column of forces."""
        u = np.zeros((3*self.F.N, forces.shape[1]))
        u[self.free] = self.solver.solve(self.upper, np.asfortranarray((self.tie.T @ forces)[self.free])).reshape(len(self.free), -1)
        return self.tie @ u

    def touch(self, gap, force, on):
        """The force on each patch: none pulls, and none overlaps. gap is each patch's gap without them, and force the load on the two bores."""
        for _ in range(120):
            k = np.where(on)[0]
            left = np.block([[self.gives[np.ix_(k, k)], -self.pull[k]], [-self.pull[k].T, np.zeros((4, 4))]])
            found = np.linalg.solve(left, np.r_[-gap[k], -force])
            size = np.zeros(self.total)
            size[k] = found[:len(k)]
            new = np.where(on, size > 0, self.gives @ size + gap - self.pull @ found[len(k):] < 0)
            if (new == on).all():
                return size, on
            on = new
            for patch, axis in ((self.big, slice(0, 2)), (self.small, slice(2, 4))):
                if on[patch].sum() < 3:
                    on[patch] = self.pull[patch, axis] @ force[axis] > 0
        raise RuntimeError("the search for the patches that touch did not settle")

    def cycle(self, h, ends, at):
        """The movement of every node at the chosen degrees, and the forces on the patches."""
        outside = np.stack([(self.steady + sum(self.body[k]*h[k][i] for k in self.body)).ravel() for i in at], 1)
        moved, on, sizes = self.solve(outside), np.ones(self.total, bool), np.zeros((self.total, len(at)))
        gaps = self.push.T @ moved
        gaps[self.big] += CLEAR_BIG
        gaps[self.small] += CLEAR_SMALL
        for c, i in enumerate(at):
            force = np.array([e[i] for e in ends])/2
            for patch, axis in ((self.big, slice(0, 2)), (self.small, slice(2, 4))):
                on[patch] = self.pull[patch, axis] @ force[axis] > .3*np.hypot(*force[axis])
            gap = gaps[:, c]
            gap[self.small] -= self.boss_bends*(self.out_small @ force[2:])
            sizes[:, c], on = self.touch(gap, force, on.copy())
        return moved + self.solve(self.push @ sizes), sizes


def places(p, length):
    """The parts of the rod that are reported, by name, as a choice of the skin's nodes p."""
    across, r = np.hypot(p[:, 0], np.abs(p[:, 1])-BOLT_Y), np.hypot(p[:, 1], p[:, 2])
    threads = (np.abs(across-THREAD_RADIUS) < .6) & (p[:, 2] > TAPPED_FROM-.1)
    seat = (np.abs(p[:, 2]-SEAT_Z) < .01) & (across < HEAD_RADIUS+.05)
    named = {"small-end bore": np.abs(np.hypot(p[:, 1], p[:, 2]-length)-SMALL) < .05, "big-end bore": np.abs(r-BIG) < .05,
             "under the bolt heads": seat, "bolt pockets' corners": (p[:, 2] < SEAT_Z+.1) & (across < 9.5) & ~seat & (r > BIG+.2)}
    used = threads | np.any(list(named.values()), 0)
    return {**named, "shank and shoulders": (p[:, 2] > 10) & ~used, "cap and the joint's ears": (p[:, 2] <= 10) & ~used}


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("mesh")
    ask.add_argument("pressures")
    ask.add_argument("--cases", default="upper_9000")
    ask.add_argument("--preload", type=float, default=PRELOAD, help="force left in each tightened bolt at rest, N")
    a = ask.parse_args()
    spec = lc.json.loads((lc.ROOT/"tools/cranktrain/inputs.json").read_text())
    _, size = lc.custom_train()
    piston = lc.bl.value(spec["masses"]["piston_group"], "piston_group")/1e6       # g to tonnes
    rod, pressures = Rod(a.mesh, size["rod"], a.preload), np.load(a.pressures)
    log("rod with cap: %.1f g" % (rod.mass*1e6))
    F = rod.F
    # nearly flat elements give false stress, so their nodes are left out
    q = F.X[F.T[:, :4]]
    sides = np.linalg.norm(q[:, [1, 2, 3, 2, 3, 3]]-q[:, [0, 0, 0, 1, 1, 2]], axis=2)
    flat = np.unique(F.T[F.W.sum(1)*8.48/(sides**2).mean(1)**1.5 < .12])
    keep = F.skin[~np.isin(F.skin, flat)]
    p = F.X[keep]
    at = np.unique(np.r_[np.arange(0, 720, 20), np.arange(0, 45, 10), np.arange(340, 390, 10), np.arange(700, 720, 10)])        # degrees
    for case in a.cases.split(","):
        name, _, scale = case.partition("*")
        rpm = int(name.split("_")[1])
        pressure = np.full(720, 101325.) if name.startswith("none") else pressures[name]*float(scale or 1)
        h, ends = histories(pressure, rpm, rod.mass, rod.middle, rod.inertia, piston, size["rod"], size["stroke"]/2, np.pi/4*size["bore"]**2)
        moved, sizes = rod.cycle(h, ends, at)
        stress = np.stack([F.stress(moved[:, c].reshape(-1, 3), keep) for c in range(len(at))]).astype("f4")
        factor, high, low, mises = fatigue(stress, np.eye(len(at)), ENDURANCE, ULTIMATE)
        swing = 2*rod.bolt_gives*np.ptp(rod.bolts[0].ravel() @ moved)
        print("%s: crankpin %.1f kN, small end push %.1f kN, pull %.1f kN; least force on the joint %.1f kN; each bolt's force changes by %.1f kN" % (
            case, np.hypot(*ends[:2]).max()/1e3, -ends[3].min()/1e3, ends[3].max()/1e3, 2*sizes[rod.joint].sum(0).min()/1e3, swing/1e3))
        for place, chosen in places(p, size["rod"]).items():
            for j in np.where(chosen)[0][worst(p[chosen], factor[chosen], 2, 5)]:
                print("    %-26s factor %.2f at %s, up to %.0f, down to %.0f, von Mises %.0f MPa" % (place, factor[j], p[j].round(1).tolist(), high[j], low[j], mises[j]), flush=True)
