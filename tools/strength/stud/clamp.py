#!/usr/bin/env python3
"""The clamp of one cylinder head: force in each stud, load left on the gasket, stud stress and thread factor.

    python3 tools/strength/stud/clamp.py JOINT.npz [--clamp 21000] [--share 0.5]

JOINT.npz comes from joint.py. Needs numpy; under a minute. Every result is calculated. The gasket is bought and its maker is
not chosen, so its stiffness and its share are assumed, and the maker must confirm them.
"""
import argparse
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
from sizes import MODEL, SIZE  # noqa: E402

GAS = 44e3                       # N, the strongest single cycle on the 77 mm opening of the gasket (calculated, docs/design-basis.md section 7)
STEEL, GROWS = 205e3, 12e-6      # MPa and for each K, 4340 steel: recalled
RING, BODY = 9e3, 27e3           # MPa/mm: how hard the gasket is to squeeze round the bore and elsewhere. Assumed; --stiff tries others
LOOSE = .85                      # assumed: the force left after 10% low tightening and 5% lost as the faces settle
TIGHT = 1.15                     # assumed: the highest force that a torque wrench gives, over the aim
NEED = 30.                       # N/mm to be left round the bore with the strongest cycle pushing: assumed, of the size of the 30 to 125 in US patent 9869271
LAG = 40.                        # K, assumed: studs cooler than the metal beside them in a warm-up at full throttle
YIELD, TENSILE = 1000., 1100.    # MPa, 4340 hardened and tempered: assumed
CASE_YIELD, CASE_TENSILE = 165., 234.        # MPa, A356-T6 sand cast, least values at room temperature: documented (D-47)
HOT_CASE = .9                    # recalled: share of that yield left at about 110 C
RUB = .12                        # friction at the nut's thread and under it, oiled: assumed
PITCH = 1.25
# Least distance from the axis of any of the eight studs to open space, mm, at 10, 15, 20, 25 and 30 mm below the deck:
# measured on the model by probes on 25 December 2026, with the breather passage of #260 out of the way
BOSS = {10: 8.7, 15: 9.7, 20: 9.5, 25: 8.4, 30: 8.2}


def stud():
    """Shank diameter and the distance from its lower end to the nut's underside less the nut's height, from stud.part.txt."""
    text = (MODEL/"source/stud.part.txt").read_text()
    r, low, high = map(float, re.search(r"\[([\d.]+), ([\d.]+)\], \[[\d.]+, nut_at - ([\d.]+)\]", text).groups())
    return 2*r, low, high


class Joint:
    def __init__(self, file, ring=RING, body=BODY):
        q = np.load(file)
        self.up, self.low, self.rigid, self.area, self.grip = q["up"], q["low"], q["rigid"], q["area"], q["grip"]
        self.n, self.sectors, self.names = int(q["patches"]), int(q["sectors"]), [str(k) for k in q["names"]]
        self.ring = np.arange(self.n) < self.sectors
        self.stiff = np.where(self.ring, ring, body)
        self.round = 2*math.pi*(SIZE["bore"]/2+3)/self.sectors          # mm of the bore's edge in one sector
        shank, start, stop = stud()
        self.shank = math.pi/4*shank**2
        nut = self.grip+3.75                                            # the gasket and the washer
        ends = (start+SIZE["stud_mouth"])/80 + .5*SIZE["stud_end_d"]/106 + (stop+4)/61.2
        self.give = ((nut-stop-start)/self.shank + ends)/STEEL + 3/(STEEL*290)      # mm/N, from the thread in the case to the nut
        self.long = nut + .5*SIZE["stud_end_d"] - 3
        same = {None: np.full(4, 20.)}
        self.metal = {**same, "full": q["column"][0], "cruise": q["column"][1], "even": np.full(4, 100.), "frost": np.full(4, -10.)}

    def solve(self, height, first=None, drawn=None, gas=0., heat=None, lag=0.):
        """Give either first, the force in each stud, or drawn, how far each nut was drawn down.
        Returns the force on each patch, the force in each stud, and drawn."""
        n, m = self.n, self.n+4
        sign = np.r_[np.ones(n), -np.ones(4)]                            # the gasket pushes the head up and the studs pull it down
        apart = self.up[:, :m]*sign + self.low[:, :m]*sign
        moved = self.up[:, m]*gas
        name, part = {"frost": ("even", -.3), "even": ("even", .8)}.get(heat, (heat, 1.))     # "even" was solved for 100 K
        if heat:
            i = self.names.index(name)
            moved = moved + (self.up[:, m+1+i]-self.low[:, m+i])*part
        grows = GROWS*(self.metal[heat]-lag-20)*self.long
        shut = np.ones(n, bool)
        for _ in range(60):
            a, b = np.zeros((m+3, m+3)), np.zeros(m+3)
            a[:n, :m], a[:n, m:], b[:n] = apart[:n], self.rigid[:n], height-moved[:n]
            a[range(n), range(n)] += 1/(self.stiff*self.area)
            a[np.where(~shut)[0]] = 0
            a[np.where(~shut)[0], np.where(~shut)[0]] = 1
            b[:n][~shut] = 0
            if first is not None:
                a[range(n, m), range(n, m)], b[n:m] = 1, first
            else:
                a[n:m, :m], a[n:m, m:] = -apart[n:], -self.rigid[n:m]
                a[range(n, m), range(n, m)] += self.give
                b[n:m] = drawn+moved[n:]-grows
            a[m:, :m], b[m:] = (self.rigid[:m]*sign[:, None]).T, -self.rigid[m]*gas
            x = np.linalg.solve(a, b)
            gap = apart@x[:m]+self.rigid[:m]@x[m:]+moved
            now = np.where(shut, x[:n] >= 0, (height-gap[:n]) > 0)
            if (now == shut).all():
                break
            shut = now
        if first is not None:
            drawn = self.give*x[n:m]-gap[n:]+grows
        return x[:n], x[n:m], drawn

    def gasket(self, clamp, share, even=True):
        """How much thicker the gasket is round the bore, so that the bore's edge carries this share of the cold clamp.
        even: the thickness varies round the bore until every sector carries the same."""
        low, high = -.5, .5
        for _ in range(45):
            h = (low+high)/2
            p = self.solve(np.where(self.ring, h, 0.), first=clamp)[0]
            low, high = (low, h) if p[self.ring].sum() > share*p.sum() else (h, high)
        height = np.where(self.ring, h, 0.)
        for _ in range(200 if even else 0):
            p = self.solve(height, first=clamp)[0]
            height[self.ring] += .5*min(1, RING/self.stiff[0])*(share*4*clamp/self.sectors-p[self.ring])/(RING*self.area[self.ring])*min(1, RING/self.stiff[0])
        return height

    def line(self, p):
        return p[self.ring]/self.round


CASES = (("20 C, as tightened", None), ("-10 C", "frost"), ("all metal at 100 C", "even"), ("70 mph cruise", "cruise"), ("9,000 rpm, full throttle", "full"))


def table(j, height, clamp):
    drawn = j.solve(height, first=clamp)[2]
    for said, heat in CASES:
        still, gas = j.solve(height, drawn=drawn, heat=heat), j.solve(height, drawn=drawn, heat=heat, gas=GAS)
        print("| %s | %.1f to %.1f | %.0f%% | %.0f to %.0f | %.1f | %.0f to %.0f |" % (
            said, still[1].min()/1e3, still[1].max()/1e3, 100*still[0][j.ring].sum()/still[0].sum(), j.line(still[0]).min(), j.line(still[0]).max(),
            gas[1].max()/1e3, j.line(gas[0]).min(), j.line(gas[0]).max()))
    return drawn


if __name__ == "__main__":
    ask = argparse.ArgumentParser()
    ask.add_argument("joint")
    ask.add_argument("--clamp", type=float, default=21000., help="N in each stud, cold")
    ask.add_argument("--share", type=float, default=.5, help="part of the cold clamp that the bore's edge carries")
    a = ask.parse_args()
    j = Joint(a.joint)
    head = "| Engine | Force in a stud, kN | Share at the bore's edge | Load there, N/mm | Highest stud force with the gas, kN | Load left at the bore's edge, N/mm |\n|---|---|---|---|---|---|"
    print("Shank %.1f mm. Each stud gives %.1f to %.1f micrometres for each kN.\n" % (stud()[0], *(1e6*np.sort(j.give)[[0, -1]])))
    height = j.gasket(a.clamp, a.share)
    print(f"{a.clamp/1e3:g} kN a stud, {a.share:.0%} of it at the bore's edge, gasket thickness varied round the bore\n\n{head}")
    drawn = table(j, height, a.clamp)
    print(f"\nThe same gasket at {LOOSE:g} of that clamp\n\n{head}")
    table(j, height, a.clamp*LOOSE)
    bump = 1e3*(height[j.ring]-height[j.ring].min())
    print("\nExtra thickness round the bore, micrometres, every %g degrees from +x: %s" % (360/j.sectors, np.round(bump).astype(int).tolist()))
    print(f"\nA gasket of one thickness round the bore, at the full clamp\n\n{head}")
    table(j, j.gasket(a.clamp, a.share, even=False), a.clamp)
    print("\nLeast load left at the bore's edge, N/mm, for other gasket stiffnesses (ring, rest, MPa/mm)")
    for ring, body in ((3e3, 27e3), (27e3, 27e3), (9e3, 9e3)):
        other = Joint(a.joint, ring, body)
        h = other.gasket(a.clamp, a.share)
        d = other.solve(h, first=LOOSE*a.clamp)[2]
        print("  %5.0f %5.0f:" % (ring, body), ", ".join("%s %.0f" % (said, other.line(other.solve(h, drawn=d, heat=k, gas=GAS)[0]).min()) for said, k in CASES))
    print("\nLeast load left at the bore's edge at %g of the clamp, N/mm, and the hot stud force, for other clamps and shares (needs %g N/mm)" % (LOOSE, NEED))
    for share in (.4, .5, .6):
        for clamp in (18e3, 20e3, 22e3, 24e3, 26.5e3):
            h = j.gasket(clamp, share)
            d, full = j.solve(h, first=LOOSE*clamp)[2], j.solve(h, drawn=j.solve(h, first=clamp)[2], heat="full")
            print("  %.0f%% %4.1f kN: %s; hot %.1f kN with %.0f%% at the bore's edge" % (100*share, clamp/1e3, ", ".join("%s %.0f" % (said, j.line(j.solve(h, drawn=d, heat=k, gas=GAS)[0]).min()) for said, k in CASES[:3]), full[1].max()/1e3, 100*full[0][j.ring].sum()/full[0].sum()))

    # the stud and its thread
    hot = j.solve(height, drawn=drawn, heat="full")[1].max()
    worst = j.solve(height, drawn=j.solve(height, first=TIGHT*a.clamp)[2], heat="full", gas=GAS, lag=LAG)[1].max()
    d_least, d2_most = SIZE["stud_end_d"]-.24, SIZE["stud_end_d"]-.6495*PITCH+.18           # 6g and 6H, to within 0.01 mm
    engaged = SIZE["stud_depth"]-SIZE["stud_mouth"]-.75-.5              # less the stud's bevel and half a millimetre at the start of the tapped thread (assumed)
    area = math.pi*d_least*engaged/PITCH*(PITCH/2+(d_least-d2_most)*math.tan(math.pi/6))

    def yields(r):                                                      # VDI 2230: the thread's metal spreads outward where the wall round it is thin
        s = 2*r/SIZE["stud_end_d"]
        return 1. if s >= 1.9 else 3.8*s-s*s-2.61
    thin = float(np.mean([yields(r) for r in BOSS.values()]))
    held = area*thin*.897                                                # .897: the stud's thread bends less than the case's (VDI 2230)
    print("\nThread in the case: %.2f mm engaged, %.0f mm2 in shear, %.2f for the wall round it, %.0f mm2 counted" % (engaged, area, thin, held))
    for said, force in (("cold", a.clamp), ("hot, full throttle", hot), ("%g tight, studs %g K cooler than the metal, strongest cycle" % (TIGHT, LAG), worst)):
        print("  %-60s %.1f kN: shank %.0f MPa, %.0f%% of its yield; thread factor on yield %.2f, or %.2f with the case at 110 C; under the washer %.0f MPa" % (
            said, force/1e3, force/j.shank, 100*force/j.shank/YIELD, .577*CASE_YIELD*held/force, .577*CASE_YIELD*HOT_CASE*held/force, force/(math.pi/4*(22**2-10.5**2))))
    print("  The shank breaks at about %.0f kN and the thread strips at about %.0f kN" % (j.shank*TENSILE/1e3, .6*CASE_TENSILE*held/1e3))
    turn = a.clamp*(PITCH/2/math.pi+RUB*(9.19/2/math.cos(math.pi/6)+7.9))/1e3
    print("Tightening for %.1f kN: about %.0f N m with friction %.2f (%.0f at 0.10, %.0f at 0.14), or %.0f degrees of nut turn once the faces touch" % (
        a.clamp/1e3, turn, RUB, *(a.clamp*(PITCH/2/math.pi+f*(9.19/2/math.cos(math.pi/6)+7.9))/1e3 for f in (.10, .14)), float(np.mean(drawn))/PITCH*360))
