"""Run Blender -b -t 1 -P this_file -- esh-of-the-last-amen.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("cfdaf1bb731373453824ef6525bbf920da7be4a8abce1a4a20b49d6883f754ed")
wax = material("Witness wax", (0.29, 0.023, 0.009), 0.233, 0.283)
rose = material("Red silk", (0.541, 0.101, 0.046))
paper = material("Watermarked vellum", (0.586, 0.429, 0.291))
ivory = material("Fresh leaf", (0.728, 0.607, 0.426))
ink = material("Dried plea", (0.023, 0.011, 0.008))
tin = material("Ink-blackened tin", (0.068, 0.059, 0.049), 0.674, 0.419)
reed = material("Smoked reed", (0.187, 0.079, 0.022))
gold = material("Court gilt", (0.513, 0.306, 0.089), 0.731, 0.273)


def seal(p, c, x, y, z, r):
    def rim(u, v):
        a = tau * u
        k, h = section(
            v,
            [
                (0.011, -0.194),
                (0.874, -0.169),
                (1, 0.082),
                (0.884, 0.212),
                (0.007, 0.151),
            ],
        )
        return c + r * (
            z * h
            + (x * cos(a) + y * sin(a))
            * k
            * (0.997 + 0.079 * cos(7 * a) + 0.046 * sin(9 * a))
        )

    p.grid(rim, 31, 8, wax)
    p.ring(c + z * 0.211 * r, x * 0.734 * r, y * 0.734 * r, 0.044 * r, rose, 27)
    for h in (-1, 1):
        p.line(
            lambda t: c
            + r * (z * 0.224 + y * h * 0.182 * sin(pi * t) + x * (t - 0.5) * 1.091),
            0.038 * r,
            gold,
            13,
            z,
        )
    p.bead(c + z * 0.221 * r, 0.124 * r, gold)


def petition(p, c, x, y, z, r):
    p.gem(
        c,
        x * r * 0.428 + y * r * 0.761,
        x * r * 0.428 - y * r * 0.761,
        z * r * 0.096,
        paper,
        4,
    )
    for i in range(6):
        t = c + y * r * (0.401 - 0.133 * i) + z * 0.102 * r
        p.bar(t - x * 0.338 * r, t + x * (0.267 - 0.061 * (i % 3)) * r, r * 0.018, ink)
    for j in (-1, 1):
        q = c + y * r * 0.673 * j
        p.bar(q - x * r * 0.487, q + x * r * 0.487, r * 0.094, ivory)
        p.bead(q - x * r * 0.49, r * 0.061, reed)
        p.bead(q + x * r * 0.49, r * 0.061, reed)
    seal(p, c - y * 0.356 * r + z * 0.122 * r, x, y, z, r * 0.273)


def pleat(p, c, x, y, z, r):
    def fan(u, v):
        t = (u - 0.5) * 2.517
        return c + r * (
            (x * sin(t) + y * cos(t)) * (0.258 + 0.861 * v)
            + z * (0.124 + 0.089 * cos(14 * u * pi) + 0.061 * v)
        )

    p.grid(fan, 28, 9, lambda u, v: paper if int(14 * u) % 2 else ivory, False)
    for i in range(8):
        q = fan(i / 7, 1)
        p.bar(c, q, 0.016 * r, reed)
        p.bead(q, 0.028 * r, gold)
    for j in (0.119, 0.893):
        p.line(lambda t: fan(t, j) + z * 0.014 * r, 0.017 * r, gold, 31, z)
    seal(p, c + z * 0.134 * r, x, y, z, 0.232 * r)


def tip(p, c, x, y, z, r):
    p.gem(c, x * r * 0.193, y * r * 0.969, z * r * 0.177, gold, 7)
    p.gem(c + z * r * 0.082, x * r * 0.174, y * r * 0.621, z * r * 0.177, tin, 6)
    p.bar(
        c - y * r * 0.437 + z * r * 0.203,
        c + y * r * 0.716 + z * r * 0.203,
        r * 0.031,
        ivory,
    )
    p.ring(c - y * r * 0.609, x * r * 0.183, z * r * 0.194, 0.057 * r, rose, 11)


for s in (-1, 1):
    # Follow the outer leaves as the paper opens and closes.
    for heavy in (False, True):
        p = Mount("red" if heavy else "reed", "Fold." + str(s))
        for i in range(4):
            a = s * (0.918 + 0.169 * i)
            x = X * cos(a) - Z * sin(a)
            y = X * sin(a) + Z * cos(a)
            w = sin(127 * a) * 4 + sin(31 * a) * 2.11
            depth = -43 + 12 * cos(a * 16 * pi) + 4 * sin(13 + a * 8)
            c = joint("Fold." + str(s)) + (y * (275 + w) + F * depth) / 556
            p.bar(c - y * 0.054, c + y * 0.028, 0.0056, reed)
            if heavy:
                at = c + F * 0.018 - y * 0.019
                for h in (-1, 1):
                    p.line(
                        lambda t: at
                        + x * h * 0.019 * t
                        - y * 0.083 * t
                        + F * 0.008 * sin(t * pi),
                        0.005,
                        rose,
                        8,
                        x,
                    )
                seal(p, at, x, y, F, 0.036)
            else:
                tip(p, c + y * 0.018, x, y, F, 0.047)
        p.done()
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = joint(a).lerp(joint(b), 0.236) + F * 0.112
    for heavy in (False, True):
        p = Mount("script" if heavy else "fold", a)
        x = (X - F * s * 0.26).normalized()
        z = (F + X * s * 0.26).normalized()
        p.plate(c, x * 0.115, Z * 0.104, z * 0.058, tin)
        p.ring(c + z * 0.031, x * 0.106, Z * 0.091, 0.0057, gold)
        if heavy:
            pleat(p, c + z * 0.058 - Z * 0.054, x, Z, z, 0.161)
        else:
            for j in (-1, 0, 1):
                petition(
                    p,
                    c + z * 0.063 + x * 0.066 * j - Z * 0.04,
                    (x + Z * 0.128 * j).normalized(),
                    Z,
                    z,
                    0.077,
                )
        p.done()
    for heavy in (False, True):
        p = Mount("plea" if heavy else "wax", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.046,
            0.094 if heavy else 0.069,
            0.712,
            s,
            tin,
            gold,
        )
        if heavy:
            petition(p, c + z * 0.014, x, y, z, 0.083)
            p.bar(c + x * 0.04, c - x * 0.04, 0.009, reed)
        else:
            for j in (-1, 0, 1):
                seal(
                    p,
                    c + x * 0.034 * j + z * (0.008 - 0.007 * abs(j)),
                    x,
                    y,
                    z,
                    0.017 if j else 0.021,
                )
        p.done()
finish("esh-gear.glb", 12)
