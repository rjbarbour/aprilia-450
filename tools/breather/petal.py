"""The petal as a flat spring clamped at one end: its natural frequencies, stiffness and bending stress."""
import numpy as np
from scipy.linalg import eigh

def width_at(s, p):
    """Width of the petal at distance s from its clamp. p: free length, arm width, head diameter."""
    r = p['head'] / 2; centre = p['length'] - r; d = s - centre
    head = 2 * np.sqrt(np.maximum(r * r - d * d, 0))
    return np.where((s <= centre) & (head < p['arm']), p['arm'], head)

def build(p, n=120):
    """Beam elements of varying width. SI units. Returns stiffness, mass, and the load that 1 Pa over the port puts on each freedom."""
    L = p['length'] / n; K = np.zeros((2 * n + 2,) * 2); M = K.copy(); F = np.zeros(2 * n + 2); t = p['thick']; port_at = p['length'] - p['head'] / 2
    for e in range(n):
        s = (e + .5) * L; w = float(width_at(s, p)); EI = p['modulus'] * w * t ** 3 / 12; m = p['density'] * w * t
        k = EI / L ** 3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
        g = m * L / 420 * np.array([[156, 22*L, 54, -13*L], [22*L, 4*L*L, 13*L, -3*L*L], [54, 13*L, 156, -22*L], [-13*L, -3*L*L, -22*L, 4*L*L]])
        i = slice(2 * e, 2 * e + 4); K[i, i] += k; M[i, i] += g
        q = 2 * np.sqrt(max((p['port'] / 2) ** 2 - (s - port_at) ** 2, 0)); F[i] += q * np.array([L / 2, L * L / 12, L / 2, -L * L / 12])
    return K[2:, 2:], M[2:, 2:], F[2:], L

def study(p, n=120):
    K, M, F, L = build(p, n); w2, V = eigh(K, M, subset_by_index=[0, 2]); f = np.sqrt(w2) / 2 / np.pi
    u = np.linalg.solve(K, F); tip = u[-2]; full = np.concatenate([[0, 0], u])
    s = np.linspace(0, p['length'], n + 1)
    curve = np.array([(-6 * full[2*e] - 4 * L * full[2*e+1] + 6 * full[2*e+2] - 2 * L * full[2*e+3]) / L ** 2 for e in range(n)])
    lift_port = np.interp(p['length'] - p['head'] / 2, s, full[::2])
    area = F @ u / tip                      # pressure area as felt at the tip
    k = (u @ K @ u) / tip ** 2; m = (u @ M @ u) / tip ** 2       # one mass on one spring, with the shape that the pressure gives
    return {'f': f, 'k': k, 'm': m, 'area': area, 'tip_per_pa': tip, 'port_ratio': lift_port / tip, 'curve_per_tip': np.abs(curve).max() / tip, 'f1dof': np.sqrt(k / m) / 2 / np.pi}
if __name__ == '__main__':
    for t in (.1, .15, .2, .25, .3):
        p = dict(length=16.75e-3, arm=9e-3, head=14.5e-3, port=12e-3, thick=t * 1e-3, modulus=210e9, density=7700)
        r = study(p); L = p['length']
        print(t, 'f', r['f'].round(0), '1dof', round(r['f1dof']), 'k N/m', round(r['k']), 'm mg', round(r['m'] * 1e6, 1), 'open Pa/mm', round(1e-3 / r['tip_per_pa']), 'port ratio', round(r['port_ratio'], 2),
              'stress MPa at tip 2, 2.5, 5 mm free', [round(210e9 * p['thick'] / 2 * r['curve_per_tip'] * x * 1e-3 / 1e6) for x in (2, 2.5, 5)], 'wrapped', [round(210e9 * p['thick'] * x * 1e-3 / L ** 2 / 1e6) for x in (2, 2.5, 3, 5)])
