"""Adiabatic compression, ideal-air properties. Run with Cantera 3.2.0 on Python 3.12.
Prescribed motion and no heat release. This is a solver test, not an engine rating.
"""
import math
import cantera as ct

P, T, V, CR = 100000., 300., 250.e-6, 10.
A = math.pi * .08**2 / 4
Vmin = V / CR
END = .01  # 180 degrees at 3000 rpm


def volume(t):
    return Vmin + (V-Vmin) * (1 + math.cos(math.pi*t/END)) / 2


def speed(t):
    return -(V-Vmin) * math.pi * math.sin(math.pi*t/END) / (2*A*END)


def air():
    g = ct.Solution('air.yaml')
    g.TPX = T, P, 'O2:0.21,N2:0.79'
    return g


def solve(n):
    g = air()
    env = ct.Reservoir(g, clone=True)
    r = ct.IdealGasReactor(g, clone=True, volume=V)
    r.chemistry_enabled = False
    wall = ct.Wall(r, env, A=A, velocity=speed)
    net = ct.ReactorNet([r])
    net.rtol, net.atol = 1.e-10, 1.e-17
    previous_v, previous_p, work, mass = V, P, 0., r.mass
    initial = mass * r.phase.int_energy_mass
    for i in range(1, n+1):
        t = END*i/n
        net.advance(t)
        assert math.isclose(r.volume, volume(t), rel_tol=1.e-6)
        work += (r.phase.P+previous_p)/2 * (previous_v-r.volume)
        previous_p, previous_v = r.phase.P, r.volume
    assert math.isclose(mass, r.mass, rel_tol=1.e-10)
    delta = mass*r.phase.int_energy_mass - initial
    return previous_p, r.T, work, delta, net.solver_stats['steps']


if __name__ == '__main__':
    gas = air()
    gas.SV = gas.entropy_mass, gas.volume_mass/CR
    print(f"Cantera {ct.__version__}, independent SV endpoint {gas.P:.2f} Pa")
    print(f"Fixed gamma=1.4 endpoint {P*CR**1.4:.2f} Pa")
    print("samples,internal_steps,final_Pa,final_K,work_in_J,delta_U_J,residual_pct")
    for k in (45, 90, 180, 360, 720):
        p, temp, w, du, steps = solve(k)
        print(f"{k},{steps},{p:.2f},{temp:.4f},{w:.6f},{du:.6f},{100*(w/du-1):.6f}")
        assert abs(p/gas.P-1)<1.e-6 and abs(w/du-1)<2.e-3
