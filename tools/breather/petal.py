"""The petal as a flat spring clamped at one end: its natural frequencies, stiffness and bending stress. SI units.

A petal is a dictionary: length (free), arm (width at the clamp), head (diameter of the round end), port
(diameter of the hole it covers), thick, modulus and density.
"""
import numpy as np
from scipy.linalg import eigh


def width_at(s, p):
    """The petal's width at distance s from its clamp."""
    radius = p["head"] / 2
    centre = p["length"] - radius
    head = 2 * np.sqrt(np.maximum(radius ** 2 - (s - centre) ** 2, 0))
    return p["arm"] if s <= centre and head < p["arm"] else float(head)


def build(p, n):
    """Stiffness, mass, and the load from 1 Pa over the port, for n beam elements. The clamped end is removed."""
    step = p["length"] / n
    size = 2 * n + 2
    stiffness, mass, load = np.zeros((size, size)), np.zeros((size, size)), np.zeros(size)
    port_at = p["length"] - p["head"] / 2
    a, b = 6 * step, step * step
    bend = np.array([[12, a, -12, a], [a, 4 * b, -a, 2 * b], [-12, -a, 12, -a], [a, 2 * b, -a, 4 * b]])
    c, d = 22 * step, 13 * step
    move = np.array([[156, c, 54, -d], [c, 4 * b, d, -3 * b], [54, d, 156, -c], [-d, -3 * b, -c, 4 * b]])
    for e in range(n):
        s = (e + 0.5) * step
        width = width_at(s, p)
        at = slice(2 * e, 2 * e + 4)
        stiffness[at, at] += p["modulus"] * width * p["thick"] ** 3 / 12 / step ** 3 * bend
        mass[at, at] += p["density"] * width * p["thick"] * step / 420 * move
        chord = 2 * np.sqrt(max((p["port"] / 2) ** 2 - (s - port_at) ** 2, 0))
        load[at] += chord * np.array([step / 2, b / 12, step / 2, -b / 12])
    return stiffness[2:, 2:], mass[2:, 2:], load[2:], step


def study(p, n=120):
    """Natural frequencies, and the petal as one mass on one spring at its tip, with the shape that the gas gives it."""
    stiffness, mass, load, step = build(p, n)
    squares, _ = eigh(stiffness, mass, subset_by_index=[0, 2])
    shape = np.linalg.solve(stiffness, load)
    tip = shape[-2]
    y, slope = np.concatenate([[0, 0], shape]).reshape(-1, 2).T
    curve = (6 * (y[1:] - y[:-1]) - step * (4 * slope[:-1] + 2 * slope[1:])) / step ** 2      # at each element's inner end
    at_port = np.interp(p["length"] - p["head"] / 2, np.linspace(0, p["length"], n + 1), y)
    return {"f": np.sqrt(squares) / 2 / np.pi, "k": shape @ stiffness @ shape / tip ** 2, "m": shape @ mass @ shape / tip ** 2,
            "area": load @ shape / tip, "tip_per_pa": tip, "port_ratio": at_port / tip, "curve_per_tip": np.abs(curve).max() / tip}
