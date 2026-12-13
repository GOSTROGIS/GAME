"""Run Blender -b -t 1 -P this_file -- mire-physicker.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("583d2751d74a1ded979887e70bb77098187f52127b1c465690ceae6c4fafa59f")
leaf = material("Leechwort", (0.072, 0.142, 0.036))
bud = material("Medicinal bud", (0.458, 0.505, 0.186))
thread = material("Twined stem", (0.216, 0.176, 0.063))
metal = material("Copper", (0.437, 0.168, 0.064), 0.714, 0.316)
gold = material("Gilt markings", (0.586, 0.374, 0.128), 0.77, 0.246)
bile = material("Eel tincture", (0.218, 0.386, 0.091), 0.252, 0.181)
glass = material("Bottle green", (0.021, 0.123, 0.086), 0.196, 0.138)
black = material("Rubber seal", (0.021, 0.018, 0.017))
white = material("Porcelain dial", (0.518, 0.537, 0.398), 0.147, 0.184)


def herb(p, c, x, y, z, r):
    p.bar(c, c + r * y, 0.023 * r, thread)
    for i in range(3):
        for side in (-1, 1):
            a = c + r * y * (0.105 + 0.256 * i)

            def lamina(t, v):
                return a + r * (
                    (x * side * 0.259 + y * 0.299) * v
                    + (y - x * side) * 0.08 * t * sin(v * pi)
                    + z * 0.054 * sin(t * pi) * sin(v * pi)
                )

            p.grid(lamina, 4, 5, leaf, False)
            p.line(lambda v: lamina(0.48, v), 0.013 * r, bud, 6, x)
    p.bead(c + r * y, 0.105 * r, bud)


def vial(p, c, x, y, z, r):
    def bottle(t, v):
        w, h = section(
            v,
            [
                (0.001, -1),
                (0.53, -1),
                (0.812, -0.438),
                (0.734, 0.117),
                (0.326, 0.463),
                (0.346, 0.811),
                (0.436, 0.817),
                (0.416, 1),
                (0.001, 1),
            ],
        )
        return c + r * (w * (x * cos(t * tau) + y * sin(t * tau)) + z * h)

    p.grid(bottle, 18, 16, lambda t, v: glass if v > 0.328 else bile)
    p.ring(c + z * r * 0.884, x * 0.41 * r, y * 0.41 * r, 0.091 * r, metal, 16)
    p.ring(c - z * r * 0.256, x * 0.787 * r, y * 0.787 * r, 0.062 * r, gold, 18)
    p.bar(c + z * r * 0.901, c + z * r * 1.171, 0.299 * r, black)
    p.gem(c + z * r * 1.171, x * 0.276 * r, y * 0.276 * r, z * r * 0.094, thread, 9)


q = X * 0.014 + F * 0.079 + Z * 2.118
for heavy in (False, True):
    p = Mount("still" if heavy else "bud", "Head")
    if heavy:
        shape = p.crown(
            q,
            X * 0.124,
            F * 0.149,
            0.059,
            black,
            metal,
            lambda u, v: (1 - 0.128 * v, v - 0.48 - 0.174 * cos(tau * u)),
        )
        for i in range(8):
            u = i / 8
            x = X * cos(tau * u) - F * sin(tau * u)
            y = F * cos(tau * u) + X * sin(tau * u)
            c = shape(u, 0.55) + y * 0.013
            p.bar(c - Z * 0.036, c + Z * 0.043, 0.016, metal)
            p.bead(c + Z * 0.046, 0.016, glass)
            p.line(
                lambda t: c
                + (x * cos(8 * t * pi) + y * sin(8 * t * pi)) * 0.021
                + Z * (0.081 * t - 0.033),
                0.004,
                gold,
                36,
                x,
            )
    else:
        for j in (-1, 1):
            p.line(
                lambda t: q
                + X * 0.121 * sin(t * tau)
                + F * 0.15 * cos(t * tau)
                + Z * (0.013 * j * sin(t * 7 * tau) - 0.009 * cos(t * tau)),
                0.006,
                thread,
                76,
            )
        for i in range(12):
            a = tau * i / 12
            x = X * cos(a) - F * sin(a)
            y = F * cos(a) + X * sin(a)
            herb(
                p,
                q + X * 0.121 * sin(a) + F * 0.15 * cos(a) - Z * 0.008,
                Z,
                x + 0.281 * Z,
                y,
                0.079,
            )
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + s * X * 0.048 + Z * 0.036 + F * 0.019
    for heavy in (False, True):
        p = Mount("flask" if heavy else "bunch", a)
        shape = p.plate(
            q, X * s * 0.126, F * 0.129, Z * 0.081, metal if heavy else leaf
        )
        p.line(lambda t: shape(t, 0.677), 0.006, gold, 32)
        for j in range(-2, 3):
            u = j / 8
            x = X * s * cos(u * tau) + F * sin(u * tau)
            y = F * cos(u * tau) - X * s * sin(u * tau)
            at = shape(u, 0.681) + x * 0.021
            if heavy:
                vial(p, at - Z * 0.038, x, y, Z, 0.052)
                p.bar(at - Z * 0.016, at - Z * 0.016 - x * 0.047, 0.007, metal)
            else:
                p.bar(at, at - x * 0.031, 0.008, thread)
                for k in (-1, 0, 1):
                    herb(p, at, y, -Z + y * 0.234 * k, x, 0.118 - 0.023 * abs(k))
        p.done()
    for heavy in (False, True):
        p = Mount("dial" if heavy else "draught", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.073,
            0.098 if heavy else 0.073,
            0.678,
            s,
            metal if heavy else black,
            gold,
        )
        if heavy:
            p.gem(at, x * 0.052, y * 0.052, z * 0.021, white, 24)
            at += z * 0.021
            p.ring(at, x * 0.048, y * 0.048, 0.005, gold, 26)
            for j in range(-4, 5):
                y1 = x * sin(j * 0.567) + y * cos(j * 0.567)
                p.bar(at + y1 * 0.033, at + y1 * 0.044, 0.002, black)
            p.bar(at, at + y * 0.014 + x * 0.031, 0.004, black)
            p.bead(at, 0.008, metal)
        else:
            for j in (-1, 1):
                vial(p, at + x * j * 0.019 + z * 0.017, x, z, y, 0.025)
        p.done()
finish("physicker-gear.glb")
