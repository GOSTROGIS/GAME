"""Run Blender -b -t 1 -P this_file -- griff-thatcham.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper

actor("c730dd5ad235820a1eaad250ce40c576248a9b2c9ee5bb25d5facf2933cb5460")

blue = material("Bread guild silk", (0.064, 0.108, 0.191), 0.071, 0.443)
sky = material("Blue embroidery", (0.206, 0.323, 0.479))
brass = material("Warm brass", (0.481, 0.237, 0.059), 0.739, 0.29)
lead = material("Old lead", (0.109, 0.115, 0.127), 0.669, 0.299)
edge = material("Fresh lead", (0.348, 0.362, 0.397), 0.735, 0.238)
wood = material("Loaf stamp", (0.198, 0.078, 0.034))
twine = material("Hemp cord", (0.482, 0.339, 0.164))


def weight(p, c, x, y, z, r):
    shape = p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.021, -0.682),
            (0.704, -0.649),
            (0.753, -0.509),
            (0.612, 0.293),
            (0.251, 0.431),
            (0.297, 0.661),
            (0.015, 0.712),
        ],
        lead,
        12,
    )
    for i in (2, 3):
        p.line(lambda t: shape(t, i / 6), 0.041 * r, edge, 12, y)
    p.ring(c + y * 0.817 * r, x * 0.196 * r, y * 0.271 * r, 0.083 * r, brass, 11)
    for j in (-1, 1):
        p.bar(
            c + x * j * 0.127 * r + z * 0.716 * r - y * 0.382 * r,
            c + x * j * 0.127 * r + z * 0.663 * r + y * 0.143 * r,
            0.047 * r,
            brass,
        )


def pan(p, c, x, y, z, r):
    base = p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.017, -0.356),
            (0.539, -0.261),
            (0.918, -0.052),
            (1, 0.096),
            (0.977, 0.124),
            (0.601, -0.153),
            (0.034, -0.284),
        ],
        brass,
        23,
    )
    p.line(lambda u: base(u, 0.536), r * 0.044, edge, 21, y)
    for j in range(3):
        k = base(j / 3, 0.491)
        p.chain(k, c + y * 1.265 * r, -y * 0.081 * r, 0.023 * r, lead, 7)
    p.ring(c + y * 1.301 * r, x * 0.091 * r, y * 0.142 * r, 0.031 * r, brass, 14)


def scales(p, c, x, y, z, r):
    p.bar(c, c + y * 0.84 * r, 0.066 * r, brass)
    beam = x + y * 0.074
    axis = c + y * 0.687 * r
    p.bar(axis - beam * r, axis + beam * r, 0.047 * r, lead)
    for j in (-1, 1):
        q = axis + beam * 0.963 * j * r
        p.bead(q, r * 0.081, brass)
        pan(p, q - y * 0.481 * r, x, y, z, 0.369 * r)
    p.gem(axis, x * 0.106 * r, y * 0.201 * r, z * 0.113 * r, edge, 4)
    p.bead(axis + z * 0.113 * r, 0.067 * r, brass)


q = Z * 1.829 + F * 0.068
for heavy in (False, True):
    p = Piece("scale" if heavy else "blue", "Head")
    band = p.crown(
        q,
        X * 0.159,
        F * 0.137,
        0.051,
        blue,
        brass,
        lambda u, v: (1 - 0.083 * v, v - 0.494 + 0.082 * cos(7 * tau * u)),
    )
    p.cord(lambda t: band(t, 0.513), 0.006, sky, blue, 31, Z)
    at = band(0, 0.49) + F * 0.011
    if heavy:
        scales(p, at, X, Z, F, 0.176)
        p.gem(at, X * 0.039, Z * 0.032, F * 0.016, lead)
    else:
        for s in (-1, 1):
            p.line(
                lambda t: at
                + X * s * 0.069 * sin(t * pi)
                + Z * 0.025 * sin(t * tau)
                + F * 0.013 * t,
                0.011,
                sky,
                19,
                F,
            )
        p.flare(at + F * 0.019, X * 0.034, Z * 0.034, F * 0.018, brass, 7)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "pan" if heavy else "lead",
            -0.078,
            0.15,
            X * s * 0.039 + Z * 0.034,
            blue,
            edge,
        )
        for j in range(8):
            u = j / 8
            z = X * s * cos(tau * u) + F * sin(tau * u)
            x = Z.cross(z)
            at = cap(u, 0.614)
            if heavy:
                p.bar(at, at + z * 0.049, 0.009, brass)
                pan(p, at + z * 0.049 - Z * 0.085, x, Z, z, 0.065)
            else:
                p.ring(at, x * 0.017, Z * 0.024, 0.0043, edge, 14)
                weight(p, at + z * 0.014 - Z * 0.067, x, Z, z, 0.058)
        p.done()
    for heavy in (False, True):
        # Above the hanging weights to keep their full swing.
        a = "Cuff." + str(s)
        p = Piece("loaf" if heavy else "twine", a)
        c, x, y, z = p.sleeve(
            joint(a),
            joint("Hand." + str(s)),
            0.113,
            0.089 if heavy else 0.064,
            0.51,
            s,
            blue,
            brass if heavy else twine,
        )
        outward = X * s * 0.711 + F * 0.827
        z = (outward - y * outward.dot(y)).normalized()
        x = y.cross(z)
        c = joint(a).lerp(joint("Hand." + str(s)), 0.51) + z * 0.113
        if heavy:
            p.gem(c + z * 0.017, x * 0.058, y * 0.069, z * 0.023, wood, 12)
            p.ring(c + z * 0.036, x * 0.047, y * 0.055, 0.0042, lead)
            p.bar(c + z * 0.043 - y * 0.043, c + z * 0.043 + y * 0.041, 0.0039, brass)
            for i in (-1, 1):
                for j in range(4):
                    v = c + z * 0.044 + y * j * 0.016 - y * 0.031
                    p.gem(
                        v + x * 0.011 * i,
                        x * 0.005 - y * i * 0.007,
                        y * 0.008 + x * i * 0.008,
                        z * 0.007,
                        brass,
                        7,
                    )
        else:
            for j in range(-1, 2):
                p.cord(
                    lambda u: c
                    + y * j * 0.016
                    + x * (u - 0.5) * 0.101
                    + z * (0.014 - 0.069 * (u - 0.5) ** 2),
                    0.0062,
                    twine,
                    sky,
                    7,
                    y,
                )
        p.done()
finish("griff-gear.glb")
