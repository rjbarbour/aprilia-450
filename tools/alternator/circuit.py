"""A three-phase star winding that charges a battery through six diodes, followed against time until it repeats.

Each phase is a voltage from the turning magnets behind an inductance and a resistance. The battery holds the voltage. A phase that
carries current is held to one side of the battery by its diode, and a phase that carries none is free between them.
"""
import math

import numpy as np

SMALL = 0.02        # A: below this current a diode is taken to be opening or closing


def run(flux, pairs, rpm, inductance, resistance, volts, drop, steps=360, turns=24):
    """flux: amplitudes of the flux linkage in a phase, {harmonic: Wb}. All of the machine's values may be arrays of cases.

    Gives the mean current into the battery (A), the current in a phase (A rms) and its peak.
    """
    rpm, inductance, resistance = np.broadcast_arrays(np.asarray(rpm, float), inductance, resistance)
    omega = rpm * math.pi / 30 * pairs
    dt = 2 * math.pi / omega / steps
    lag = np.array([0, 2 * math.pi / 3, 4 * math.pi / 3])
    half = volts / 2 + drop
    i = np.zeros((3, *rpm.shape))
    charge, square, peak, whole = 0.0, 0.0, np.zeros(rpm.shape), None
    for n in range(1, steps * turns + 1):
        e = np.zeros_like(i)
        for order, size in flux.items():
            for p in range(3):
                e[p] -= order * omega * size * np.sin(order * (2 * math.pi * n / steps - lag[p]))
        # implicit step: L (i' - i)/dt + R i' + side(i') + neutral = e, with the three currents adding to nothing
        stiff = inductance / dt + resistance
        push = e + inductance / dt * i
        neutral = push.mean(0)
        for _ in range(40):
            j = _diode(push - neutral, stiff, half)
            gap = j[0].sum(0)
            if np.abs(gap).max() < 1e-9:
                break
            neutral = neutral + gap / j[1].sum(0)
        i = j[0]
        if n > steps * (turns - 1):
            charge = charge + np.maximum(i, 0).sum(0) / steps
            square = square + i[0] ** 2 / steps
            peak = np.maximum(peak, np.abs(i[0]))
    return charge, np.sqrt(square), peak


def _diode(push, stiff, half):
    """Current that a phase takes from the voltage left to it, and the slope of that current."""
    slope = half / SMALL
    size = np.abs(push)
    weak = size / (stiff + slope)
    closed = weak < SMALL
    return np.where(closed, np.sign(push) * weak, np.sign(push) * (size - half) / stiff), np.where(closed, 1 / (stiff + slope), 1 / stiff)
