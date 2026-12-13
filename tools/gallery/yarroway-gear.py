"""Run Blender -b -t 1 -P this_file -- hobb-yarroway.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("ec94b43ea7baeb38cf01307662bef6240890fe178daa71ee0689af72e8386b18")
rubber = material("Tarred hose", (0.037, 0.029, 0.017), 0.13, 0.281)
leather = material("Stiff oilskin", (0.167, 0.127, 0.045), 0.071, 0.226)
copper = material("Bellows copper", (0.481, 0.169, 0.054), 0.669, 0.248)
gold = material("Diving brass", (0.571, 0.32, 0.091), 0.711, 0.287)
green = material("Verdigris", (0.049, 0.167, 0.136))
lead = material("Diving weights", (0.13, 0.129, 0.124), 0.61, 0.402)
stone = material("Boundary stone", (0.188, 0.169, 0.121))
chalk = material("White lime", (0.554, 0.468, 0.306))


def tap(p, c, x, y, z, r):
    p.lathe(
        c,
        x,
        z,
        y,
        r,
        [
            (0.011, -0.612),
            (0.821, -0.428),
            (0.826, -0.316),
            (0.431, -0.141),
            (0.279, 0.041),
            (0.243, 0.319),
            (0.031, 0.321),
        ],
        gold,
        14,
    )
    p.ring(c + z * r * 0.258, x * 0.893 * r, y * 0.893 * r, r * 0.117, copper, 25)
    for i in range(6):
        d = x * cos(i * tau / 6) + y * sin(i * tau / 6)
        p.bar(c + z * 0.252 * r, c + r * (z * 0.252 + d * 0.836), 0.069 * r, lead)
        p.bead(c + r * (z * 0.267 + d * 0.921), 0.152 * r, copper)
    p.gem(c + z * 0.373 * r, x * 0.211 * r, y * 0.211 * r, z * 0.126 * r, gold, 6)


def hose(p, fn, r, n, axis):
    p.line(fn, r, rubber, n * 5, axis)
    for j in range(n + 1):
        t = j / n
        a = (fn(min(1, t + 0.004)) - fn(max(0, t - 0.004))).normalized()
        b = a.cross(axis).normalized()
        p.ring(fn(t), b * r, a.cross(b) * r, 0.156 * r, lead if j % 5 else copper, 10)


def weight(p, c, x, y, z, r):
    p.tile(c, x * 0.526 * r, y * 0.829 * r, z * 0.291 * r, stone)
    for j in (-1, 1):
        p.tile(c + y * 0.623 * j * r, x * 0.563 * r, y * 0.104 * r, z * 0.327 * r, lead)
        p.bead(c + y * 0.623 * j * r + z * 0.337 * r, 0.073 * r, copper)
    at = c + z * 0.316 * r
    p.bar(at + y * 0.438 * r, at - y * 0.452 * r, 0.057 * r, chalk)
    for j in (-1, 1):
        p.bar(
            at + y * 0.169 * r, at + x * j * 0.317 * r - y * 0.104 * r, 0.046 * r, chalk
        )


q = Z * 1.997 + F * 0.049
for heavy in (False, True):
    p = Piece("duct" if heavy else "rust", "Head")
    band = p.crown(
        q,
        X * 0.178,
        F * 0.149,
        0.032,
        leather,
        gold,
        lambda u, v: (1 - 0.086 * v, v - 0.53 + 0.157 * cos(2 * tau * u)),
    )
    if heavy:
        hose(p, lambda t: band(t, 0.637), 0.014, 33, Z)
        for s in (-1, 1):
            at = band(0.23 * s, 0.708)
            tap(p, at + X * s * 0.017, F, Z, X * s, 0.046)
            p.bar(at, at + Z * 0.115 + F * 0.037, 0.014, copper)
            p.ring(at + Z * 0.113 + F * 0.036, F * 0.018, X * 0.018, 0.005, gold, 13)
    else:
        p.cord(lambda u: band(u, 0.521), 0.0069, green, copper, 25, Z)
        for j in range(9):
            t = (j - 4) * 0.069
            c = band(t, 0.421)
            z = X * sin(tau * t) + F * cos(tau * t)
            p.gem(c + z * 0.008, Z.cross(z) * 0.014, Z * 0.018, z * 0.011, copper, 6)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "stone" if heavy else "hose",
            -0.037,
            0.146,
            X * s * 0.068 + Z * 0.054 + F * 0.013,
            leather,
            gold,
        )
        if heavy:
            for j in range(7):
                u = j / 7
                at = cap(u, 0.568)
                z = X * s * cos(tau * u) + F * sin(tau * u)
                x = Z.cross(z)
                p.ring(at, x * 0.024, Z * 0.029, 0.0041, copper, 14)
                weight(p, at + z * 0.014 - Z * 0.064, x, Z, z, 0.077)
        else:
            hose(p, lambda u: cap(u * 2, 0.443 + 0.413 * u), 0.017, 51, Z)
            for j in range(4):
                at = cap(j / 4, 0.638)
                p.chain(at, cap((j + 1) / 4, 0.638), -Z * 0.083, 0.004, copper, 12)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "valve" if heavy else "mark",
            0.111,
            0.111 if heavy else 0.071,
            0.621,
            rubber,
            gold,
        )
        if heavy:
            tap(p, c + z * 0.031, x, y, z, 0.057)
        else:
            p.tile(c, x * 0.041, y * 0.027, z * 0.009, green)
            for j in (-1, 0, 1):
                p.line(
                    lambda u: c
                    + x * 0.081 * (u - 0.5)
                    + y * (0.013 * j + 0.004 * sin(tau * 2 * u))
                    + z * 0.009,
                    0.0029,
                    chalk,
                    19,
                    z,
                )
        p.done()
finish("yarroway-gear.glb")
