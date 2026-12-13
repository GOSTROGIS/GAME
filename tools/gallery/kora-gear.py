"""Run Blender -b -t 1 -P this_file -- kora-path.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("8932ff61ce01f87075c9c6970ca5b9d9eb2f0e5d13f37c68c1b999f4bc0fd44a")

hide = material("Worn road leather", (0.116, 0.055, 0.027))
brass = material("Polished fox brass", (0.52, 0.269, 0.071), 0.738, 0.239)
steel = material("Boot steel", (0.169, 0.178, 0.174), 0.652, 0.361)
gold = material("Mustard wool", (0.406, 0.209, 0.047))
red = material("Painted trail mark", (0.467, 0.063, 0.025))
ivory = material("Faded milestone", (0.511, 0.433, 0.292))
coal = material("Cart grease", (0.02, 0.017, 0.013))


def whistle(p, c, x, y, z, r):
    p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.023, -0.951),
            (0.291, -0.83),
            (0.284, 0.336),
            (0.178, 0.528),
            (0.229, 0.916),
            (0.161, 0.919),
            (0.131, 0.611),
            (0.012, 0.571),
        ],
        brass,
        14,
    )
    p.tile(
        c + z * r * 0.28 + y * r * 0.198,
        x * r * 0.117,
        y * r * 0.108,
        z * r * 0.022,
        coal,
    )
    for i in (-1, 1):
        p.ring(
            c + y * r * i * 0.394, x * 0.289 * r, z * 0.289 * r, r * 0.042, steel, 15
        )
    p.ring(c - y * r * 0.976, x * r * 0.195, y * r * 0.237, 0.047 * r, brass, 13)


def marker(p, c, x, y, z, r, dye):
    p.tile(c, x * r * 0.717, y * r * 0.247, z * r * 0.067, dye)
    p.gem(c + x * 0.714 * r, x * r * 0.323, y * 0.257 * r, z * 0.068 * r, dye, 4)
    p.bead(c - x * 0.523 * r + z * 0.073 * r, r * 0.069, brass)
    for j in range(3):
        a = c + x * r * (j - 1) * 0.231 + z * r * 0.073
        p.bar(a - y * r * 0.129, a + y * r * 0.143 + x * 0.101 * r, r * 0.029, ivory)


def stripes(p, c, x, y, z, r):
    def strip(u, v):
        return c + r * (
            x * (u - 0.5) * 0.641 - y * v + z * (0.11 * sin(6 * v) + 0.04 * cos(u * 4))
        )

    p.grid(
        strip,
        6,
        20,
        lambda u, v: red if 0.239 < v < 0.423 else ivory if 0.581 < v < 0.716 else hide,
        False,
    )
    for i in (0.061, 0.94):
        p.line(lambda t: strip(i, t), 0.019 * r, gold, 16, x)
    p.bar(strip(0.5, 0.814), strip(0.5, 0.944), r * 0.051, steel)
    p.bead(strip(0.5, 0.061), r * 0.074, brass)


q = Z * 2.047 + F * 0.044
for heavy in (False, True):
    p = Piece("turn" if heavy else "whistle", "Head")
    band = p.crown(
        q,
        X * 0.116,
        F * 0.128,
        0.038,
        hide,
        gold,
        lambda u, v: (1 - 0.119 * v, v - 0.467 + 0.287 * sin(tau * u)),
    )
    p.cord(lambda t: band(t, 0.561), 0.0048, ivory, gold, 28, Z)
    for s in (-1, 1):
        t = 0.209 * s
        k = band(t, 0.579) + X * s * 0.007
        if heavy:
            p.bar(k - Z * 0.026, k + Z * 0.107, 0.006, steel)
            marker(p, k + Z * 0.034, F, Z, X * s, 0.049, red)
            marker(p, k + Z * 0.077, -F, Z, X * s, 0.058, hide)
            p.bead(k + Z * 0.11, 0.011, brass)
        else:
            whistle(p, k + X * s * 0.009, F, Z, X * s, 0.044)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "sign" if heavy else "mark",
            -0.026,
            0.132,
            X * s * 0.033 + Z * 0.026,
            hide,
            brass,
        )
        for i in range(9):
            u = i / 9
            z = X * s * cos(tau * u) + F * sin(tau * u)
            x = Z.cross(z)
            at = cap(u, 0.637)
            stripes(p, at, x, Z, z, 0.099 + 0.021 * sin(i))
        if heavy:
            x = (X * s - F * 0.441).normalized()
            z = (F + X * s * 0.441).normalized()
            at = c + z * 0.167
            p.bar(at - Z * 0.101, at + Z * 0.092, 0.012, steel)
            for i in range(3):
                marker(
                    p,
                    at + Z * (i - 1) * 0.057,
                    x * (-1) ** i,
                    Z,
                    z,
                    0.103,
                    hide if i % 2 else red,
                )
            p.chain(at + Z * 0.087, c + Z * 0.059, -Z * 0.076, 0.0034, brass, 13)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "heel" if heavy else "lead",
            0.077,
            0.111 if heavy else 0.061,
            0.671,
            hide,
            steel if heavy else gold,
        )
        if heavy:
            for i in (-1, 1):

                def heel(t):
                    return (
                        c
                        + y * i * 0.019
                        + z * 0.011
                        + x * 0.039 * cos(pi * t)
                        + y * i * 0.031 * sin(pi * t)
                    )

                p.line(heel, 0.011, steel, 16, z)
                for j in range(5):
                    p.bead(heel(j / 4) + z * 0.009, 0.006, brass)
            p.tile(c + z * 0.016, x * 0.033, y * 0.013, z * 0.008, red)
        else:
            p.cord(
                lambda u: c
                + x * 0.046 * sin(tau * u)
                + y * 0.024 * cos(2 * tau * u)
                + z * (0.01 + 0.009 * cos(tau * u)),
                0.0065,
                gold,
                red,
                13,
                z,
            )
            p.ring(c + z * 0.013, x * 0.017, y * 0.017, 0.0047, brass)
        p.done()
finish("kora-gear.glb")
