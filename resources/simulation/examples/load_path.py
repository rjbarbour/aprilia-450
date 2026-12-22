"""Two synthetic combustion pulses, identical indicated work, different bearing loads.
SI unless stated. Requires NumPy. No prediction of service life or safe speed.
"""
import math
import numpy as np

# Illustrative square cylinder. No identified engine or oil.
BORE = STROKE = .086
AREA = math.pi * BORE**2 / 4
R, L = STROKE / 2, .145
M_REC, M_ROT = .45, .18
JOURNAL_RADIUS, WIDTH, CLEARANCE = .025, .020, 30.e-6


def equilibrium_film(force, speed, mu):
    """Instantaneous steady, short, half-film bearing. No squeeze history."""
    assert np.all(speed > 0) and mu > 0
    scale = mu * JOURNAL_RADIUS * speed * WIDTH**3 / (4 * CLEARANCE**2)
    lo, hi = np.zeros_like(force), np.ones_like(force)
    for _ in range(50):
        e = (lo + hi) / 2
        w = scale * e * np.sqrt(math.pi**2 * (1-e**2) + 16*e**2) / (1-e**2)**2
        lo, hi = np.where(w < force, e, lo), np.where(w < force, hi, e)
    return CLEARANCE*(1-(lo+hi)/2)


def cycle(centre, step=.25, rpm=4000., imep_bar=9., mu=.010):
    """One four-stroke cycle, 0 at firing TDC. Lumps equivalent rod masses at pins."""
    n = round(720/step)
    assert rpm > 0 and n >= 180 and math.isclose(n*step, 720)
    angle = np.arange(n)*step - 360
    theta = np.deg2rad(angle)
    omega = rpm*math.pi/30
    s, c = np.sin(theta), np.cos(theta)
    d = np.sqrt(L**2 - (R*s)**2)
    x = R*(1-c) + (R*s)**2/(L+d)
    dx = R*s + R**2*s*c/d
    ddx = R*c + R**2*(c*c-s*s)/d + R**4*(s*c)**2/d**3
    # Gauge pressure. Closed strokes use CR 10 and polytropic exponent 1.3.
    p0 = np.where(abs(angle)<180, 1e5*((10/(1+9*x/STROKE))**1.3-1), 0.)
    pulse = np.exp(-.5*((angle-centre)/24)**2)
    wanted = imep_bar*1e5*STROKE*AREA
    amp = wanted / (np.sum(pulse*dx)*AREA*math.radians(step))
    p = p0 + amp*pulse
    axial = p*AREA - M_REC*omega**2*ddx
    # Pin position (R sin, -R cos), positive y downwards.
    radial = M_ROT*omega**2*R
    fx = axial*R*s/d + radial*s
    fy = axial - radial*c
    force = np.hypot(fx, fy)
    relative = omega*(1+R*c/d)
    np.testing.assert_allclose(R*(c*fx+s*fy), axial*dx, atol=1.e-9)
    torque = np.mean(axial*dx)
    work = AREA*np.sum(p*(np.roll(x,-1)-np.roll(x,1))/2)
    assert abs(torque*4*math.pi - wanted) < 1.e-6
    assert abs(work-wanted) < max(.002*wanted,1.e-6)
    film = equilibrium_film(force,relative,mu)
    return torque, p.max()/1e5, force.max()/1000, film.min()*1.e6


if __name__ == '__main__':
    assert abs(cycle(20,imep_bar=0)[0]) < 1.e-7
    assert cycle(20,mu=.006)[-1] < cycle(20)[-1]
    assert cycle(15)[2] > cycle(35)[2]
    assert math.isclose(cycle(15)[0],cycle(35)[0])
    assert np.allclose(cycle(15),cycle(15,.0625),rtol=.001)
    print('centre_deg,step_deg,indicated_Nm,peak_gauge_bar,peak_kN,min_steady_um')
    for phase in (15,35):
        for step in (4,2,1,.5,.25,.125,.0625):
            print(phase,step,*[round(a,6) for a in cycle(phase,step)],sep=',')
