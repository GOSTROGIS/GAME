"""Run Blender -b -t 1 -P this_file -- batty-latchford.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("3ba35d6a7395893a731bf9063293dd8e224e66e123451f9becc7e36c69c93fb5")

flour = material("Flour cloth", (0.614, 0.521, 0.392))
brick = material("Fired clay", (0.262, 0.059, 0.034))
mortar = material("White mortar", (0.314, 0.262, 0.189))
peel = material("Cherry wood", (0.184, 0.061, 0.027))
oven = material("Baker’s iron", (0.048, 0.037, 0.029), 0.688, 0.318)
gold = material("Bread seal", (0.517, 0.259, 0.062), 0.72, 0.284)
crust = material("Crust", (0.426, 0.172, 0.053))
linen = material("Kitchen twill", (0.204, 0.151, 0.101))


def letters(p, c, x, y, z, r):
    # Raised initials share a crossbar on the baker's stamps.
    p.bar(
        c - x * 0.653 * r - y * 0.4 * r,
        c - x * 0.653 * r + y * 0.4 * r,
        0.079 * r,
        flour,
    )
    for i in (-1, 1):
        p.line(
            lambda u: c
            + r
            * (
                x * (0.431 * sin(pi * u) - 0.653) + y * (0.19 * cos(pi * u) + i * 0.196)
            ),
            r * 0.062,
            flour,
            14,
            z,
        )
        q = c + x * r * (0.376 + i * 0.294)
        p.bar(q - y * r * 0.386, q + y * r * 0.386, 0.065 * r, flour)
    p.bar(
        c + x * 0.082 * r + y * 0.386 * r,
        c + x * 0.67 * r - y * 0.386 * r,
        0.061 * r,
        flour,
    )


def loaf(p, c, x, y, z, r):
    def top(u, v):
        h, w = section(
            v,
            [
                (-0.536, 0.009),
                (-0.514, 0.753),
                (-0.31, 0.976),
                (0.117, 1),
                (0.467, 0.748),
                (0.621, 0.379),
                (0.666, 0.013),
            ],
        )
        return c + r * (h * y + w * (x * cos(tau * u) + z * sin(tau * u) * 0.767))

    p.grid(top, 21, 12, crust)
    for j in range(-1, 2):
        p.line(
            lambda t: top(0.159 + 0.185 * t, 0.691 + 0.093 * j + 0.027 * t),
            0.043 * r,
            flour,
            17,
            z,
        )
    letters(p, c + z * 0.786 * r, x, y, z, 0.671 * r)


def door(p, c, x, y, z, r):
    p.gem(
        c,
        x * 0.882 * r + y * 0.816 * r,
        x * 0.882 * r - y * 0.816 * r,
        z * 0.182 * r,
        mortar,
        4,
    )
    p.gem(c - z * 0.017 * r, x * 1.039 * r, y * 1.073 * r, z * 0.213 * r, oven, 19)
    for i in range(9):
        t = (i + 0.5) * pi / 9
        d = x * cos(t) + y * sin(t)
        b = x * sin(t) - y * cos(t)
        p.gem(
            c + r * (d * 0.911 + z * 0.163),
            d * 0.211 * r + b * 0.134 * r,
            d * 0.211 * r - b * 0.134 * r,
            z * 0.163 * r,
            brick,
            4,
        )
    p.ring(c + z * 0.202 * r, x * 0.619 * r, y * 0.653 * r, 0.046 * r, gold)
    for i in range(-2, 3):
        k = c + z * 0.236 * r + x * 0.211 * i * r
        p.bar(k - y * 0.511 * r, k + y * 0.511 * r, 0.043 * r, oven)
    p.bar(
        c - y * 0.536 * r + z * 0.258 * r - x * 0.451 * r,
        c - y * 0.536 * r + z * 0.258 * r + x * 0.451 * r,
        0.064 * r,
        gold,
    )


for s in (-1, 1):
    a = "Ear." + str(s)
    root = joint(a)
    tangent = (
        X * (-10 if s < 0 else 17)
        + Z * (49 if s < 0 else 44)
        + Y * (17 if s < 0 else 11)
    ) / 537
    q = root + tangent * 1.111
    along = tangent.normalized()
    across = F.cross(along).normalized()
    front = along.cross(across)
    for heavy in (False, True):
        p = Mount("seal" if heavy else "flour", a)
        for j in (-1, 0, 1):
            p.ring(
                q + along * 0.013 * j,
                across * 0.058,
                front * 0.019,
                0.008,
                linen if j else flour,
                25,
            )
        at = q + front * 0.021
        if heavy:
            p.gem(at, X * 0.046, Z * 0.049, F * 0.011, peel, 17)
            p.ring(at + F * 0.011, X * 0.044, Z * 0.048, 0.0053, gold)
            letters(p, at + F * 0.012, X, Z, F, 0.044)
            for j in range(6):
                t = j * tau / 6
                p.bead(
                    at + F * 0.016 + X * 0.042 * sin(t) + Z * 0.046 * cos(t),
                    0.0054,
                    brick,
                )
        else:
            for i in (-1, 1):
                k = at + X * 0.029 * i
                p.ring(k, X * 0.032, (F * 0.011 + Z * 0.014), 0.0072, flour, 17)
                p.line(
                    lambda t: k
                    + X * i * (0.059 * t + 0.009 * sin(9 * t))
                    + F * 0.046 * t
                    - Z * 0.129 * t,
                    0.0087,
                    flour,
                    21,
                    X,
                )
            p.bead(at + F * 0.011, 0.016, gold)
        p.done()
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.043 + Z * 0.036
    for heavy in (False, True):
        p = Mount("oven" if heavy else "crust", a)
        cap = p.plate(q, X * s * 0.148, F * 0.161, Z * 0.107, oven if heavy else linen)
        for i in (0.382, 0.693):
            p.line(lambda t: cap(t, i), 0.0052, gold, 33)
        if heavy:
            z = (F + X * 0.527 * s).normalized()
            x = (X - F * 0.527 * s).normalized()
            door(p, q + z * 0.151, x, Z, z, 0.122)
        else:
            for i in range(8):
                t = i / 8
                x = F * cos(tau * t) - X * s * sin(tau * t)
                z = F * sin(tau * t) + X * s * cos(tau * t)
                at = cap(t, 0.661)
                loaf(p, at + z * 0.022, x, Z, z, 0.056)
        p.done()
    for heavy in (False, True):
        p = Mount("block" if heavy else "knot", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.054,
            0.109 if heavy else 0.088,
            0.678,
            s,
            linen,
            gold if heavy else flour,
        )
        if heavy:
            p.gem(c + z * 0.017, (x + y) * 0.052, (x - y) * 0.052, z * 0.031, peel, 4)
            letters(p, c + z * 0.051, x, y, z, 0.052)
            for j in (-1, 1):
                p.bar(
                    c - x * 0.046 + y * j * 0.042 + z * 0.039,
                    c + x * 0.046 + y * j * 0.042 + z * 0.039,
                    0.0042,
                    gold,
                )
        else:
            for j in (-1, 1):
                p.line(
                    lambda u: c
                    + x * 0.048 * sin(tau * u)
                    + y * 0.019 * j * cos(2 * tau * u)
                    + z * (0.009 + j * 0.006 * sin(tau * u)),
                    0.0059,
                    flour,
                    24,
                    z,
                )
            p.bead(c + z * 0.014, 0.014, brick)
        p.done()
finish("batty-gear.glb", 12)
