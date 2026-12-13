"""Run Blender -b -t 1 -P this_file -- etty-glasswick.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("79a338d160b27728e7656ebf9384ee93f0a5ce8dbadb337d0cc3895e7f56b5bf")
star = material("White star", (0.747, 0.611, 0.398))
green = material("Bottle green", (0.029, 0.149, 0.103), 0.403, 0.108)
blue = material("Cobalt glass", (0.022, 0.069, 0.171), 0.429, 0.115)
glass = material("Amber glass", (0.403, 0.073, 0.012), 0.294, 0.147)
coal = material("Burnished carbon", (0.027, 0.023, 0.02), 0.43, 0.34)
copper = material("Annealing wire", (0.57, 0.193, 0.047), 0.749, 0.217)
apron = material("Scorched hide", (0.159, 0.042, 0.015))
brass = material("Stamp brass", (0.581, 0.328, 0.114), 0.781, 0.231)


def bubble(p, c, x, y, z, r, mat):
    p.bead(c, r, mat, 13)
    p.line(
        lambda u: c
        + r
        * (
            x * 0.853 * cos(pi * (u * 0.402 + 0.359))
            + y * 0.833 * sin(pi * (u * 0.402 + 0.359))
            + z * 0.529
        ),
        0.047 * r,
        star,
        13,
        z,
    )
    p.bead(c + r * (z * 0.776 - y * 0.372 + x * 0.433), 0.139 * r, star)
    p.ring(c, x * r, y * r, 0.053 * r, copper, 19)


def bottle(p, c, x, y, z, r, dye):
    surface = p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.01, -0.94),
            (0.346, -0.911),
            (0.409, -0.806),
            (0.423, 0.017),
            (0.399, 0.146),
            (0.171, 0.393),
            (0.117, 0.731),
            (0.19, 0.767),
            (0.181, 0.86),
            (0.083, 0.851),
            (0.031, 0.409),
        ],
        dye,
        21,
    )
    for v in (0.104, 0.347, 0.792):
        p.line(lambda t: surface(t, v), 0.029 * r, copper, 21, y)
    p.line(lambda u: surface(0.306, 0.136 + u * 0.231), 0.031 * r, star, 12, x)
    bubble(p, surface(0.221, 0.24), x, y, z, 0.112 * r, blue if dye == green else green)
    p.gem(c + y * 0.883 * r, x * 0.126 * r, z * 0.126 * r, y * 0.123 * r, apron, 9)
    p.ring(c + y * 1.046 * r, x * 0.116 * r, y * 0.174 * r, 0.032 * r, brass, 13)


def screen(p, c, x, y, z, r):
    for i in range(13):
        u = i / 12
        a = (u - 0.5) * 2.413
        top = c + r * (x * sin(a) + y * cos(a) + z * 0.117)
        p.bar(c, top, 0.027 * r, coal)
        p.bead(top, 0.043 * r, glass if i % 2 else brass)
    for i in range(4):
        p.line(
            lambda t: c
            + r
            * (x * sin((t - 0.5) * 2.413) + y * cos((t - 0.5) * 2.413) + z * 0.117)
            * (0.373 + 0.207 * i),
            r * 0.03,
            copper,
            31,
            z,
        )
    p.flare(c + z * 0.037 * r, x * 0.204 * r, y * 0.217 * r, z * 0.079 * r, star, 5)


q = Z * 1.886 + F * 0.079
for heavy in (False, True):
    p = Piece("fire" if heavy else "coal", "Head")
    band = p.crown(
        q,
        X * 0.125,
        F * 0.126,
        0.039,
        apron,
        copper,
        lambda u, v: (1 - 0.091 * v, v - 0.572 - 0.233 * cos(tau * u)),
    )
    for i in range(8):
        t = (i + 0.5) / 8
        x = X * cos(t * tau) - F * sin(t * tau)
        z = F * cos(t * tau) + X * sin(t * tau)
        at = band(t, 0.577)
        if heavy:
            screen(p, at + z * 0.007, x, Z, z, 0.061)
        else:
            bubble(p, at + z * 0.009, x, Z, z, 0.016, glass)
            p.bar(at, at + Z * 0.041 + x * 0.017, 0.0031, brass)
            p.bead(at + Z * 0.041 + x * 0.017, 0.005, star)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "voice" if heavy else "bubbles",
            -0.036,
            0.127,
            X * s * 0.047 + Z * 0.035,
            apron,
            copper,
        )
        for i in range(9):
            t = i / 9
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = Z.cross(z)
            at = cap(t, 0.629)
            if heavy:
                p.ring(at, x * 0.013, Z * 0.019, 0.0041, brass, 13)
                bottle(
                    p,
                    at + z * 0.014 - Z * 0.063,
                    x,
                    Z,
                    z,
                    0.068,
                    (green, blue, glass)[i % 3],
                )
            else:
                bubble(p, at + z * 0.014, x, Z, z, 0.036, (green, blue, glass)[i % 3])
                p.bead(at + Z * 0.034 + z * 0.016, 0.008, brass)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "stamp" if heavy else "rod",
            0.053,
            0.090 if heavy else 0.067,
            0.673,
            coal,
            copper,
        )
        if heavy:
            p.gem(c + z * 0.014, x * 0.053, y * 0.053, z * 0.029, brass, 11)
            p.gem(c + z * 0.041, x * 0.041, y * 0.041, z * 0.009, green, 11)
            p.flare(c + z * 0.052, x * 0.037, y * 0.037, z * 0.007, star, 5)
        else:
            for i in (-1, 0, 1):
                at = c + x * 0.021 * i + z * 0.009
                p.bar(at - y * 0.046, at + y * 0.046, 0.009, (green, glass, blue)[i])
                for j in (-1, 1):
                    p.bead(at + y * 0.043 * j, 0.011, brass)
        p.done()
finish("etty-gear.glb")
