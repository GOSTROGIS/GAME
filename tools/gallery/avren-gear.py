"""Run Blender -b -t 1 -P this_file -- avren-doss.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("b901453255907dd49400731a296346379a085086a5a399a2bd4ccb5b27884ed6")
hide = material("Oxblood", (0.124, 0.025, 0.013))
ink = material("Midnight blue", (0.018, 0.037, 0.077))
gold = material("Old coin", (0.63, 0.316, 0.086), 0.819, 0.253)
bronze = material("Strongbox", (0.321, 0.138, 0.047), 0.68, 0.374)
silver = material("Clipped coin", (0.526, 0.538, 0.551), 0.811, 0.291)
iron = material("Cold iron", (0.082, 0.071, 0.067), 0.728, 0.387)
black = material("Keyhole", (0.004, 0.003, 0.006))


def coin(p, c, x, y, r, m):
    n = x.cross(y).normalized()
    p.gem(c, x * r, y * r, n * r * 0.122, m, 14)
    p.ring(c, x * r * 0.793, y * r * 0.793, 0.092 * r, m, 14)
    p.bar(c - x * r * 0.343, c + x * r * 0.343, r * 0.155, iron)
    p.bar(c - y * r * 0.441, c + y * r * 0.441, r * 0.163, iron)


def key(p, c, x, y, z, h):
    p.ring(c, y * 0.193 * h, x * 0.193 * h, 0.057 * h, gold, 16)
    p.bar(c - y * 0.162 * h, c - y * 0.887 * h, 0.067 * h, bronze)
    for k in (0.583, 0.812):
        p.bar(c - y * k * h, c - y * k * h + x * 0.247 * h, 0.065 * h, gold)


# Moving counters on an abacus following the hairline.
q = -X * 0.011 + F * 0.037 + Z * 2.052
for heavy in (False, True):
    p = Mount("bank" if heavy else "night", "Head")
    shape = p.crown(
        q,
        X * 0.134,
        F * 0.142,
        0.081 if heavy else 0.039,
        iron if heavy else ink,
        gold,
        lambda u, v: (1 - 0.138 * v, v - 0.571 - 0.128 * cos(u * tau)),
    )
    if heavy:
        for j in range(8):
            u = j / 8
            x = X * cos(tau * u) - F * sin(tau * u)
            y = X * sin(tau * u) + F * cos(tau * u)
            p.bar(shape(u - 0.0625, 0.058), shape(u - 0.0625, 0.93), 0.006, bronze)
            for row in range(3):
                a = shape(u, 0.242 + 0.257 * row) + y * 0.013
                p.bar(a - x * 0.043, a + x * 0.043, 0.0026, silver)
                for k in range(4):
                    shift = 0.024 if k >= ((j + row) % 5) else -0.024
                    p.bead(
                        a + x * (shift + (k - 1.5) * 0.011),
                        0.007,
                        gold if row % 2 else bronze,
                    )
    else:
        for j in range(20):
            a = j / 20 * tau
            coin(
                p,
                shape(j / 20, 0.502) + (F * cos(a) + X * sin(a)) * 0.006,
                X * cos(a) - F * sin(a),
                Z,
                0.025 if j % 5 == 0 else 0.012,
                gold if j % 2 == 0 else silver,
            )
    p.done()
for side in (-1, 1):
    arm = "Sleeve." + str(side)
    wrist = "Forearm." + str(side)
    hand = "Hand." + str(side)
    q = joint(arm) + X * 0.027 * side + Z * 0.059
    for heavy in (False, True):
        p = Mount("chest" if heavy else "purse", arm)
        shape = p.plate(
            q, X * side * 0.147, F * 0.141, Z * 0.096, iron if heavy else ink
        )
        for v in (0.717, 0.567, 0.285):
            p.line(lambda t: shape(t, v), 0.006, bronze, 36)
        for j in range(10):
            a = j / 10 * tau
            x = X * side * cos(a) + F * sin(a)
            y = F * cos(a) - X * side * sin(a)
            at = shape(j / 10, 0.691)
            if heavy:
                p.line(lambda t: shape(j / 10, t * 0.734), 0.009, bronze, 13, y)
                p.bead(at + x * 0.008, 0.008, silver)
                if j % 2 == 0:
                    pos = at + x * 0.018 - Z * 0.024
                    p.ring(at + x * 0.007, x * 0.019, Z * 0.028, 0.004, silver, 14)
                    key(p, pos, y, Z, x, 0.098)
            else:
                pos = at + x * 0.011 - Z * 0.057
                p.line(
                    lambda t: at - Z * (0.069 * t) + x * 0.024 * sin(t * pi),
                    0.004,
                    gold,
                    9,
                    y,
                )
                p.gem(pos, y * 0.034, Z * 0.035, x * 0.027, hide, 9)
                p.ring(pos + Z * 0.023, y * 0.024, x * 0.022, 0.005, bronze, 13)
                coin(p, pos + x * 0.028, y, Z, 0.016, gold)
        p.done()
    for heavy in (False, True):
        p = Mount("vault" if heavy else "rent", wrist)
        c, x, y, z = p.sleeve(
            joint(wrist),
            joint(hand),
            0.088,
            0.1 if heavy else 0.058,
            0.683,
            side,
            bronze if heavy else hide,
            silver,
        )
        if heavy:
            p.ring(c - y * 0.024, x * 0.032, y * 0.041, 0.009, silver)
            p.gem(c + z * 0.011, x * 0.05, y * 0.047, z * 0.025, gold, 6)
            p.bead(c + z * 0.036 - y * 0.007, 0.011, black)
            p.bar(c + z * 0.036 - y * 0.008, c + z * 0.036 + y * 0.019, 0.006, black)
        else:
            for i in range(-1, 2):
                coin(
                    p,
                    c + x * 0.039 * i + z * (0.009 - 0.01 * i * i),
                    x - z * 0.49 * i,
                    y,
                    0.023,
                    gold if i == 0 else silver,
                )
        p.done()
finish("avren-gear.glb")
