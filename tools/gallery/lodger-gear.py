"""Run Blender -b -t 1 -P this_file -- the-lodger-in-brass.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("3b4040dd2f2eb30b8166db8967fb08fbcbdbdaa48284430d53a3a0c8ba9f4818")
gold = material("Burnished brass", (0.553, 0.287, 0.063), 0.79, 0.241)
iron = material("Jamb iron", (0.075, 0.053, 0.036), 0.68, 0.419)
ash = material("Black ash", (0.072, 0.031, 0.014))
verdigris = material("Crusted copper", (0.045, 0.111, 0.084), 0.392, 0.392)
lamp = material("Light behind glass", (0.901, 0.381, 0.092), 0.291, 0.219)
black = material("Shadow", (0.013, 0.007, 0.004))
felt = material("Blue velvet", (0.022, 0.031, 0.089))


def escutcheon(p, c, x, y, z, r):
    for j, m in enumerate((gold, iron)):
        k = r * (1 - 0.213 * j)
        p.gem(c + z * r * 0.093 * j, x * 0.736 * k, y * 0.988 * k, z * k * 0.16, m, 8)
    p.gem(
        c + y * 0.166 * r + z * 0.256 * r,
        x * 0.241 * r,
        y * 0.241 * r,
        z * 0.04 * r,
        black,
        12,
    )
    p.gem(
        c - y * r * 0.217 + z * 0.256 * r,
        x * r * 0.124,
        y * r * 0.292,
        z * r * 0.039,
        black,
        4,
    )
    for h in (-1, 1):
        p.bead(c + x * r * 0.537 * h + z * r * 0.144, 0.069 * r, gold)


def house(p, c, s):
    # A lit upstairs window, a blind door and an empty socket for the handle.
    def block(center, x, y, z, m):
        p.gem(center, (X * x + F * y) * 1.28, (X * x - F * y) * 1.28, Z * z, m, 4)

    block(c, 0.046, 0.047, 0.062, ash)
    for j in (-1, 1):
        d = c + X * 0.048 * j
        p.bar(d + F * 0.055 - Z * 0.064, d + F * 0.055 + Z * 0.059, 0.005, gold)
        p.bar(d + F * 0.054 + Z * 0.059, c + Z * 0.114 + F * 0.054, 0.006, gold)

    def roof(u, v):
        f = 1.32 * (1 - v * 0.933)
        return (
            c
            + (
                X * 0.054 * sin(u * tau + pi * 0.25)
                + F * 0.053 * cos(u * tau + pi * 0.25)
            )
            * f
            + Z * (0.053 + v * 0.061)
        )

    p.grid(roof, 4, 9, verdigris)
    for k in range(4):
        p.line(lambda t: roof(t, 0.218 * k), 0.0033, iron, 8)
    block(c + X * s * 0.026 + Z * 0.086, 0.01, 0.012, 0.038, iron)
    for i in (-1, 1):
        for j in (-1, 1):
            p.gem(
                c + F * 0.061 + Z * (0.028 + 0.007 * j) + X * 0.007 * i,
                (X + Z) * 0.007,
                (X - Z) * 0.007,
                F * 0.004,
                lamp,
                4,
            )
    at = c + F * 0.061 - Z * 0.027
    p.gem(at, (X * 0.023 + Z * 0.034), (X * 0.023 - Z * 0.034), F * 0.004, black, 4)
    p.ring(at + X * 0.009 + F * 0.006, X * 0.004, Z * 0.004, 0.0013, gold, 12)
    p.bar(
        c + F * 0.061 - Z * 0.061 - X * 0.062,
        c + F * 0.061 - Z * 0.061 + X * 0.062,
        0.005,
        gold,
    )


for heavy in (False, True):
    p = Mount("latches" if heavy else "bolts", "Head")
    for s in (-1, 1):
        q = X * s * 59 / 545 + Z * 1104 / 545 + F * 173 / 545
        x = (X * s - Z * 0.651).normalized()
        y = (Z + X * 0.652 * s + F * 0.371).normalized()
        z = y.cross(x).normalized()
        if z.dot(F) < 0:
            z = -z
        for j in (-1, 1):
            p.ring(q + y * 0.014 * j, x * 0.031, z * 0.032, 0.0049, gold, 21)
        if heavy:
            c = q + z * 0.034 + x * 0.01
            p.ring(c, x * 0.022, y * 0.027, 0.006, gold, 17)
            p.bar(c + y * 0.022, c + y * 0.137, 0.007, gold)
            for j in (0, 1, 2):
                a = c + y * (0.096 + 0.019 * j)
                p.bar(a, a + x * (0.032 - 0.009 * (j % 2)), 0.006, gold)
            p.bead(c - y * 0.027, 0.008, lamp)
        else:
            escutcheon(p, q + z * 0.035, x, y, z, 0.043)
    p.done()
for s in (-1, 1):
    a = "Post." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    q = X * ((220 if s < 0 else 571) - 400) / 545 + F * 164 / 545 + Z * 1064 / 545
    for heavy in (False, True):
        p = Mount("home" if heavy else "sill", a)
        p.plate(q - Z * 0.021, X * 0.056, F * 0.055, Z * 0.037, iron, 24)
        for j in (-1, 1):
            p.ring(q - Z * (0.019 + 0.009 * j), X * 0.054, F * 0.054, 0.0042, gold, 25)
        if heavy:
            # Seat the reliquary around the old brass sphere.
            for i in (-1, 0, 1):
                p.ring(q + Z * 0.007 * i, X * 0.025, F * 0.025, 0.004, gold, 24)
            house(p, q + Z * 0.067, s)
        else:
            c = q + Z * 0.045
            p.ring(c, X * 0.058, Z * 0.058, 0.009, gold, 31)
            p.ring(c, X * 0.04, Z * 0.04, 0.005, verdigris)
            for i in range(12):
                d = X * sin(tau * i / 12) + Z * cos(tau * i / 12)
                p.bar(c + d * 0.041, c + d * 0.058, 0.004, iron)
                p.bead(c + d * 0.057 + F * 0.008, 0.0045, gold)
            p.bar(c - Z * 0.036, c + Z * 0.036, 0.004, gold)
            p.gem(c + F * 0.005, X * 0.011, Z * 0.023, F * 0.011, lamp, 6)
        p.done()
    for heavy in (False, True):
        p = Mount("shut" if heavy else "hook", b)
        at, x, y, z = p.sleeve(
            joint(b) - X * s * 0.012,
            joint(hand),
            0.078,
            0.107 if heavy else 0.065,
            0.715,
            s,
            iron if heavy else felt,
            gold,
        )
        if heavy:
            for h in (-1, 1):
                root = at + x * h * 0.044
                p.gem(root, (x + y) * 0.023, (x - y) * 0.023, z * 0.023, verdigris, 4)
                p.bead(root + z * 0.021, 0.006, gold)
            p.bar(at - x * 0.073 + z * 0.013, at + x * 0.073 + z * 0.013, 0.012, gold)
            escutcheon(p, at + z * 0.021, x, y, z, 0.047)
        else:
            for h in (-1, 0, 1):
                p.bar(
                    at + x * 0.023 * h - y * 0.035,
                    at + x * 0.023 * h + y * 0.035,
                    0.009,
                    iron if h else gold,
                )
                p.bead(at + x * 0.023 * h + y * 0.036, 0.009, gold)
        p.done()
finish("lodger-gear.glb")
