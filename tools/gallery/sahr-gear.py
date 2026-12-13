"""Run Blender -b -t 1 -P this_file -- sahr-the-red.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("39c01a115c7dc250a7692d1c378349dc099333ca83cab2716b26053171ba6dc7")
jet = material("Printer’s black", (0.014, 0.011, 0.022), 0.357, 0.286)
lead = material("Type metal", (0.098, 0.118, 0.129), 0.74, 0.314)
paper = material("Ledger", (0.673, 0.463, 0.218))
mercury = material("Stained silver", (0.422, 0.399, 0.369), 0.742, 0.331)
gold = material("Engraving", (0.637, 0.329, 0.087), 0.704, 0.344)
red = material("Sealing wax", (0.267, 0.006, 0.009), 0.201, 0.392)
rose = material("Fresh impression", (0.581, 0.046, 0.017))
purple = material("Aubergine", (0.066, 0.011, 0.032))


def seal(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.016, red, 13)
    p.ring(c + z * 0.012, x * r * 0.716, y * r * 0.716, 0.0038, rose)
    for k in range(4):
        d = x * sin(k * pi / 2) + y * cos(k * pi / 2)
        p.bar(c + z * 0.014, c + d * r * 0.521 + z * 0.014, 0.0034, gold)
    p.bead(c + z * 0.014, 0.0051, gold)


c = X * 0.089 + F * 0.186 + Z * 1.778
side = X * 0.517 - F * 0.856
ahead = X * 0.856 + F * 0.517
p = Mount("scribe", "Head")


def crown(t):
    a = tau * t
    return c + 0.094 * sin(a) * side + ahead * 0.126 * cos(a) - Z * 0.013 * cos(a)


p.line(crown, 0.0086, purple, 57)
for j in (-1, 1):
    h = crown(0.191 * j)
    seal(p, h, side, Z, ahead, 0.021)
    for k in range(3):
        base = h - side * 0.021 * j * k

        def plume(t):
            return (
                base
                + Z * (0.139 - 0.023 * k) * t
                - ahead * (0.116 + 0.026 * k) * t * t
                + side * j * (0.039 + 0.019 * k) * t
            )

        p.line(plume, lambda t: 0.0043 - 0.002 * t, gold, 18)

        def feather(u, v):
            t = 0.17 + 0.83 * v
            w = 0.019 * sin(pi * v) ** 0.594 * (1 + 0.156 * sin(29 * v))
            return plume(t) + side * w * cos(tau * u) + ahead * w * 0.263 * sin(tau * u)

        p.grid(feather, 8, 19, paper if k != 1 else mercury)
p.done()
p = Mount("press", "Head")
band = p.crown(
    c,
    side * 0.096,
    ahead * 0.127,
    0.052,
    jet,
    mercury,
    lambda u, v: (1 + 0.081 * v, v - 0.077 * cos(tau * u)),
)
for j in range(12):
    a = tau * j / 12
    x = side * cos(a) - ahead * sin(a)
    z = side * sin(a) + ahead * cos(a)
    h = band(j / 12, 0.876)
    r = 0.036 + 0.031 * (j % 3)
    p.gem(h + Z * 0.42 * r, x * 0.023, z * 0.014, Z * r * 0.551, lead, 4)
    p.bar(h + x * 0.019 + Z * r, h - x * 0.019 + Z * r, 0.0054, gold)
    p.bead(h + Z * 0.014 + z * 0.016, 0.0067, red)
seal(p, band(0, 0.637) + ahead * 0.013, side, Z, ahead, 0.026)
p.done()
for sign in (-1, 1):
    a = joint("Arm." + str(sign))
    q = a + X * sign * 0.077 + Z * 0.033
    p = Mount("wax", "Arm." + str(sign))
    shelf = p.plate(q, X * 0.117, F * 0.121, Z * 0.073, purple)
    p.rim(lambda t: shelf(t, 0.68), 0.0043, gold)
    for i in range(9):
        d = X * cos(i * tau / 9) + F * sin(i * tau / 9)
        h = shelf(i / 9, 0.613)
        p.bar(h, h - Z * 0.046, 0.0091, paper)
        seal(p, h - Z * 0.061, d.cross(Z), Z, d, 0.017)
    p.done()
    p = Mount("edict", "Arm." + str(sign))
    for k in range(2):
        top = p.plate(
            q - Z * k * 0.041 + X * sign * k * 0.019,
            X * 0.143,
            F * 0.133,
            Z * 0.102,
            lead,
        )
        p.rim(lambda t: top(t, 0.672), 0.0053, mercury)
    for j in range(5):
        h = q + X * j * sign * 0.021 + F * 0.119 - Z * 0.017
        p.bar(h - Z * 0.052, h + Z * 0.047, 0.0147, paper)
        for i in (-1, 1):
            p.ring(h + Z * i * 0.026, X * 0.014, F * 0.014, 0.0039, jet)
    seal(p, q + F * 0.147 + X * sign * 0.041, X, Z, F, 0.036)
    p.done()
    # Both items clasp all four wrists. Keep the lower row shorter
    # to read separately beneath the writing hand in profile.
    for prefix in ("", "Lower "):
        wrist = prefix + "Forearm." + str(sign)
        b = joint(wrist)
        d = joint(prefix + "Hand." + str(sign))
        p = Mount("ink", wrist)
        h, x, y, z = p.sleeve(
            b, d, 0.036, 0.082 if prefix else 0.096, 0.671, sign, jet, gold
        )
        for i in range(3):
            p.bead(h + y * 0.019 * (i - 1), 0.0069, paper)
        p.done()
        p = Mount("scar", wrist)
        h, x, y, z = p.sleeve(
            b, d, 0.039, 0.119 if prefix else 0.144, 0.552, sign, lead, mercury
        )
        for k in (-1, 1):
            p.bar(
                h + x * k * 0.021 - y * 0.048,
                h + x * k * 0.021 + y * 0.048,
                0.0037,
                gold,
            )
        seal(p, h + z * 0.006, x, y, z, 0.022)
        p.done()
finish("sahr-gear.glb", mounts=14)
