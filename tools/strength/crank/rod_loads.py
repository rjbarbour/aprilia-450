"""Loads on a connecting rod through the 720-degree cycle, for a pressure in its cylinder. mm, N, tonnes, seconds."""
import numpy as np


def rate(f):
    """The change per radian of a repeating 720-degree history."""
    return np.fft.ifft(np.fft.fft(f)*(1j*np.fft.fftfreq(720, 1/720)/2)).real


def histories(pressure, rpm, mass, middle, inertia, piston, length, throw, area):
    """The size of each unit load of rod.py at each degree, and the forces on the big end and the small end, N, in the rod's axes.

    `middle` is the centre of mass's distance from the big end, `inertia` is about the big end, `pressure` is absolute, in Pa.
    """
    t = np.radians(np.arange(720))
    lean = np.arcsin(throw*np.sin(t)/length)
    w, gas = rpm*np.pi/30, (pressure-101325)*1e-6*area
    travel = throw*np.cos(t) + length*np.cos(lean)
    up, along, speed, turning = rate(rate(travel))*w*w, np.c_[-np.sin(lean), np.cos(lean)], rate(lean)*w, rate(rate(lean))*w*w
    side = np.c_[np.cos(lean), np.sin(lean)]
    big = np.c_[-throw*w*w*np.sin(t), -throw*w*w*np.cos(t)]                    # the crankpin's acceleration, cylinder's axes
    ay, az = (big*side).sum(1), (big*along).sum(1)                              # the same in the rod's axes
    bore = -(piston*up + gas)                                                   # on the small end, along the bore
    sy = -(inertia*turning - mass*middle*ay)/length                             # from moments about the big end
    sz = (bore - sy*side[:, 1])/along[:, 1]
    by, bz = mass*(ay - middle*turning) - sy, mass*(az - middle*speed**2) - sz
    h = {"ay": ay, "az": az, "turn": turning, "spin": speed**2}
    for k, v in (("by", by), ("bz", bz), ("sy", sy), ("sz", sz)):
        h[k+"+"], h[k+"-"] = v.clip(0), (-v).clip(0)
    return h, (by, bz, sy, sz)
