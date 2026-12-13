"""Iri North's glasswood survey instruments. Blender -b -P this_file -- iri-north.glb."""

from math import tau, sin, cos, pi
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, F, Z, material
from garment_gear import Piece, upper, cuff

actor("05e7900ba26cc6cf502477fce38c2c2dd76220382dffa8c4f35ce5ce5d0d9fcd")
blue = material("Indigo bridle", (0.026, 0.053, 0.081), 0.112, 0.516)
gold = material("Worn orichalcum", (0.614, 0.345, 0.102), 0.754, 0.241)
silver = material("Backed glass", (0.446, 0.595, 0.702), 0.825, 0.117)
deep = material("Reflected road", (0.041, 0.174, 0.215), 0.553, 0.131)
pale = material("Tracing linen", (0.554, 0.484, 0.329))
ink = material("Fine ruling", (0.046, 0.025, 0.017))
red = material("North mark", (0.433, 0.043, 0.023))
edge = material("Bevel", (0.247, 0.277, 0.297), 0.601, 0.318)


def rose(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * r * 0.226, deep, 20)
    p.ring(c + z * 0.109 * r, x * r, y * r, 0.073 * r, gold)
    for i in range(8):
        a = tau * i / 8
        out = y * cos(a) + x * sin(a)
        across = x * cos(a) - y * sin(a)
        tip = (0.908 if i % 2 == 0 else 0.53) * r
        p.gem(
            c + z * 0.214 * r + out * tip * 0.46,
            across * 0.134 * r,
            out * tip * 0.49,
            z * 0.065 * r,
            red if i == 0 else silver,
            4,
        )
    p.bead(c + z * 0.262 * r, 0.142 * r, gold)


def quadrant(p, c, x, y, z, r):
    p.bar(c, c + y * r, 0.049 * r, gold)
    p.bar(c, c + x * r, 0.049 * r, gold)

    def limb(t):
        return x * cos(t * pi / 2) + y * sin(t * pi / 2)

    for b in (0.669, 0.931):
        p.line(lambda t: c + limb(t) * b * r, 0.042 * r, gold, 20, z)
    for j in range(13):
        d = limb(j / 12)
        p.bar(
            c + d * 0.948 * r,
            c + d * (0.662 if j % 3 == 0 else 0.804) * r,
            0.017 * r,
            silver,
        )
    p.bar(c + z * 0.041 * r, c + limb(0.58) * r + z * 0.041 * r, 0.027 * r, blue)
    p.bead(c + limb(0.58) * r + z * 0.041 * r, 0.066 * r, red)
    p.gem(c, x * 0.127 * r, y * 0.127 * r, z * 0.104 * r, silver)


def chart(p, c, x, y, z, r, side):
    def crease(u, v):
        return c + r * (
            x * (u - 0.5)
            + y * (v - 0.5) * 1.24
            + z * (0.067 * cos(4 * pi * u) + 0.046 * v * v)
        )

    p.grid(crease, 20, 6, pale, False)
    for i in range(3):
        p.line(
            lambda u: crease(u, 0.296 + i * 0.198) + z * 0.003 * r,
            0.008 * r,
            ink,
            22,
            y,
        )
    p.line(
        lambda t: crease(0.45 + 0.221 * cos(7 * t + side) + 0.07 * sin(18 * t), t)
        + z * 0.009 * r,
        0.017 * r,
        red,
        25,
        z,
    )
    for v in (0.029, 0.972):
        p.line(lambda u: crease(u, v), 0.025 * r, gold, 22, y)


for heavy in (False, True):
    p = Piece("arc" if heavy else "glint", "Head")
    band = p.crown(
        F * 0.045 + Z * 2.051,
        X * 0.109,
        F * 0.118,
        0.035,
        blue,
        gold,
        lambda u, v: (1 - 0.093 * v, v - 0.42 + 0.15 * cos(3 * tau * u)),
    )
    if heavy:
        quadrant(p, band(-0.068, 0.582) + F * 0.011, X, Z, F, 0.107)
        rose(
            p,
            band(0.133, 0.553) + F * 0.006,
            (X - F).normalized(),
            Z,
            (X + F).normalized(),
            0.027,
        )
    else:
        p.cord(lambda t: band(t, 0.563), 0.0054, silver, deep, 31, Z)
        for j in range(14):
            u = j / 14
            z = F * cos(tau * u) + X * sin(tau * u)
            p.gem(
                band(u, 0.591) + z * 0.006,
                Z.cross(z) * 0.014,
                Z * 0.011,
                z * 0.006,
                silver if j else red,
                4,
            )
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "meridian" if heavy else "atlas",
            -0.024,
            0.131,
            X * s * 0.039 + Z * 0.042,
            blue,
            gold,
            "Sleeve",
        )
        if heavy:
            for i in range(11):
                a = i * tau / 11
                z = F * sin(a) + X * s * cos(a)
                x = Z.cross(z)
                y = (Z - z * 0.218 + x * 0.19).normalized()
                at = cap(i / 11, 0.589) + z * 0.009 - Z * 0.035
                p.gem(at, x * 0.048, y * 0.074, z * 0.009, edge, 6)
                p.gem(
                    at + z * 0.011,
                    x * 0.042,
                    y * 0.064,
                    z * 0.006,
                    deep if i % 3 else silver,
                    6,
                )
                p.bar(
                    at - y * 0.05 + z * 0.016, at + y * 0.051 + z * 0.016, 0.0017, gold
                )
                p.bead(at + y * 0.044 + z * 0.015, 0.0052, gold)
        else:
            for i in range(9):
                a = i * tau / 9
                z = F * sin(a) + X * s * cos(a)
                at = cap(i / 9, 0.613) + z * 0.015 - Z * 0.032
                chart(p, at, Z.cross(z), Z, z, 0.079, i)
                p.bead(at + Z * 0.042 + z * 0.006, 0.006, gold)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "orbit" if heavy else "star",
            0.068,
            0.115 if heavy else 0.072,
            0.666,
            blue,
            gold,
        )
        if heavy:
            at = c + z * 0.035
            p.bar(c, at, 0.009, gold)
            p.gem(at, x * 0.024, y * 0.024, z * 0.024, deep, 14)
            for i in range(3):
                a = i * 1.04
                u = x * cos(a) + y * sin(a)
                v = (z * 0.55 + x * sin(a) - y * cos(a)).normalized()
                r = 0.039 + i * 0.007
                p.ring(at, u * r, v * r, 0.0029, silver if i == 1 else gold, 29)
                p.bead(at + u * r, 0.007, red if i == 0 else silver)
        else:
            rose(p, c + z * 0.008, x, y, z, 0.035)
        p.done()
finish("iri-gear.glb")
