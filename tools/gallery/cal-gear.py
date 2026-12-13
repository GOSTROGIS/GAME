"""Run Blender -b -t 1 -P this_file -- cal-harrow.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("7b69e89b871a962db5b7e78fcabec9de317d994981e4ffa77d2e9e821c5b5d5f")
salt = material("Milk salt", (0.728, 0.662, 0.509), 0.121, 0.336)
pure = material("Fresh halite", (0.423, 0.534, 0.575), 0.31, 0.177)
cord = material("Hemp", (0.381, 0.264, 0.141))
rush = material("Peeled rush", (0.253, 0.163, 0.073))
brass = material("Etched brass", (0.448, 0.24, 0.09), 0.723, 0.288)
ink = material("Depth marks", (0.018, 0.019, 0.023))
felt = material("Mourning blue", (0.036, 0.073, 0.081))
silver = material("Dried brine", (0.405, 0.429, 0.417), 0.717, 0.336)


def crystal(p, c, x, y, z, r):
    for j, k in enumerate((-0.47, 0.0, 0.41)):
        d = (y + x * k).normalized()
        a = (x - y * k).normalized()
        at = c + x * k * r + z * r * 0.095 * j
        length = r * (0.37 if j == 0 else 0.573 if j == 1 else 0.29)
        p.gem(
            at + d * length,
            a * r * 0.293,
            z * r * 0.283,
            d * length,
            pure if j == 0 else salt,
            4,
        )
        p.gem(
            at + d * length * 1.991,
            a * r * 0.163,
            z * r * 0.161,
            d * 0.024 * r,
            silver,
            4,
        )


def straw(p, c, x, y, z, r):
    p.ring(c, x * r, y * r, 0.064 * r, brass, 34)
    p.ring(c, x * r * 0.881, y * r * 0.881, 0.054 * r, rush, 31)
    for j in range(-4, 5):
        shift = 0.182 * j
        h = (0.868**2 - shift**2) ** 0.5
        for a, b, s in ((x, y, -1), (y, x, 1)):
            p.line(
                lambda t: c
                + r
                * (
                    a * shift
                    + b * h * (2 * t - 1)
                    + z * s * 0.025 * cos((shift + h * (2 * t - 1)) * pi / 0.182)
                ),
                0.026 * r,
                rush if s == 1 else cord,
                18,
                z,
            )


def pouch(p, c, x, y, z, r):
    def bag(u, v):
        w, h = section(
            v,
            [
                (0.01, -0.69),
                (0.57, -0.616),
                (0.749, -0.392),
                (0.473, 0.13),
                (0.19, 0.53),
                (0.374, 0.749),
                (0.01, 0.744),
            ],
        )
        return c + r * (
            y * h
            + (x * cos(u * tau) + z * sin(u * tau)) * w * (1 + 0.071 * cos(tau * 7 * u))
        )

    p.grid(bag, 21, 13, felt)
    for j in range(3):
        p.ring(
            c + y * r * (0.46 + j * 0.079),
            x * r * 0.231,
            z * r * 0.231,
            r * 0.056,
            cord,
            13,
        )
    crystal(p, c + z * 0.668 * r - y * 0.419 * r, x, y, z, 0.52 * r)


q = -X * 0.009 + F * 0.042 + Z * 2.044
for heavy in (False, True):
    p = Mount("salt" if heavy else "brine", "Head")
    if heavy:
        rim = p.crown(
            q,
            X * 0.14,
            F * 0.15,
            0.047,
            felt,
            brass,
            lambda u, v: (1 - 0.094 * v, v - 0.55 + 0.126 * cos(5 * tau * u)),
        )
        for j in range(17):
            u = j / 17
            x = X * cos(tau * u) - F * sin(tau * u)
            z = F * cos(tau * u) + X * sin(tau * u)
            crystal(
                p, rim(u, 0.35), x, Z, z, 0.051 if j == 0 else 0.031 if j % 2 else 0.04
            )
            p.bead(rim(u, 0.19), 0.006, brass)
    else:
        for j in range(3):

            def braid(t):
                a = t * tau
                h = j * tau / 3 + a * 15
                return (
                    q
                    + (F * 0.146 * cos(a) + X * 0.134 * sin(a)) * (1 + 0.047 * cos(h))
                    + Z * (0.007 * sin(h) - 0.013 * sin(2 * a))
                )

            p.line(braid, 0.0062, cord if j != 1 else rush, 160)
        for j in (-1, 1):
            crystal(p, braid(0.124 * j) - Z * 0.009, X, Z, F, 0.029)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * 0.049 * s + Z * 0.083
    for heavy in (False, True):
        p = Mount("pan" if heavy else "sieve", a)
        x = X * s
        y = F
        z = Z
        p.plate(q, x * 0.15, y * 0.15, Z * 0.06, felt)
        if heavy:
            # Brine dries in broad shallow pans with concentric whorls.
            def vessel(u, v):
                w, h = section(
                    v,
                    [
                        (0, 0),
                        (0.75, 0.006),
                        (1, 0.059),
                        (0.938, 0.069),
                        (0.71, 0.026),
                        (0.01, 0.024),
                    ],
                )
                return q + (x * cos(u * tau) + y * sin(u * tau)) * 0.183 * w + z * h

            p.grid(vessel, 46, 15, brass)
            p.ring(q + z * 0.065, x * 0.172, y * 0.172, 0.007, silver, 38)
            p.line(
                lambda t: q
                + z * 0.066
                + (x * cos(t * tau * 3) + y * sin(t * tau * 3)) * (0.014 + 0.123 * t),
                0.004,
                salt,
                88,
            )
        else:
            straw(p, q + z * 0.058, x, y, z, 0.169)
        for j in range(10):
            u = tau * j / 10
            d = x * cos(u) + y * sin(u)
            f = x * sin(u) - y * cos(u)
            at = q + d * 0.164 + Z * 0.049
            p.bar(at, at - d * 0.044 - Z * 0.024, 0.008, brass)
            p.bead(at, 0.009, brass)
            if heavy and j % 2 == 0:
                crystal(p, at, f, Z, d, 0.047)
            else:
                p.ring(at - Z * 0.029, f * 0.011, Z * 0.036, 0.004, cord, 16)
                p.gem(at - Z * 0.065, f * 0.013, d * 0.013, Z * 0.019, pure, 4)
        p.done()
    for heavy in (False, True):
        p = Mount("scale" if heavy else "bag", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.086,
            0.102 if heavy else 0.065,
            0.68,
            s,
            felt if heavy else rush,
            brass,
        )
        if heavy:
            p.bar(at - y * 0.043, at + y * 0.068, 0.006, silver)
            p.bar(at + y * 0.043 - x * 0.054, at + y * 0.043 + x * 0.054, 0.005, brass)
            for k in (-1, 1):
                center = at + x * k * 0.044 - y * 0.016 + z * 0.012
                for sign in (-1, 1):
                    p.bar(
                        center + x * sign * 0.021,
                        at + x * k * 0.044 + y * 0.043,
                        0.0026,
                        brass,
                    )
                p.plate(center, x * 0.027, z * 0.027, -y * 0.012, brass, 15)
                crystal(p, center, x, y, z, 0.018)
            p.bead(at + y * 0.044, 0.009, ink)
        else:
            pouch(p, at + z * 0.024, x, y, z, 0.059)
        p.done()
finish("cal-gear.glb")
