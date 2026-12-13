"""Run Blender -b -t 1 -P this_file -- perris-hake.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("2bd58ac1c0efbbfc0fd80f7a89b61d8eef017dcaca09a3455dfbde8de7e059dd")
slate = material("Heron grey", (0.118, 0.137, 0.154), 0.166, 0.377)
gild = material("Spectacle gold", (0.653, 0.363, 0.119), 0.781, 0.239)
oil = material("Lens oil", (0.073, 0.137, 0.146), 0.332, 0.131)
paper = material("Empty pages", (0.581, 0.459, 0.324))
wet = material("Flood stain", (0.272, 0.247, 0.181))
seal = material("Rent wax", (0.41, 0.033, 0.014), 0.154, 0.254)
black = material("Register ink", (0.019, 0.017, 0.016))
hide = material("Book board", (0.122, 0.061, 0.039))


def book(p, c, x, y, z, r, open_book):
    p.tile(c, x * r * 0.69, y * r * 0.939, z * r * 0.211, hide)
    p.tile(c + z * 0.173 * r, x * 0.629 * r, y * 0.886 * r, z * 0.159 * r, paper)
    for i in range(4):
        p.bar(
            c + x * r * 0.619 - y * r * 0.883 + z * (0.121 + i * 0.053) * r,
            c + x * r * 0.619 + y * r * 0.883 + z * (0.121 + i * 0.053) * r,
            0.018 * r,
            wet,
        )
    p.bar(
        c - x * 0.664 * r - y * 0.941 * r,
        c - x * 0.664 * r + y * 0.941 * r,
        0.138 * r,
        hide,
    )
    for i in range(4):
        p.ring(
            c - x * 0.646 * r + y * r * (i * 0.457 - 0.716),
            x * 0.137 * r,
            z * 0.183 * r,
            0.031 * r,
            gild,
            12,
        )
    if open_book:
        k = c + z * 0.328 * r
        p.tile(k - y * 0.431 * r, x * 0.627 * r, y * 0.388 * r, z * 0.023 * r, wet)
        for j in range(9):
            at = k + y * r * (0.617 - 0.147 * j) + z * 0.037 * r
            p.line(
                lambda t: at
                + x * r * (t - 0.486) * (0.841 + 0.076 * (j % 3))
                + y * 0.027 * r * sin(t * 18 + j),
                r * 0.016,
                black,
                15,
                z,
            )
        p.gem(
            k + x * 0.211 * r - y * 0.481 * r + z * 0.056 * r,
            x * 0.206 * r,
            y * 0.214 * r,
            z * 0.044 * r,
            seal,
            9,
        )
    else:
        front = c + z * 0.369 * r
        p.tile(front, x * r * 0.681, y * r * 0.944, z * 0.083 * r, hide)
        p.tile(front + z * 0.089 * r, x * 0.391 * r, y * 0.489 * r, z * 0.035 * r, gild)
        p.tile(
            front + z * 0.119 * r, x * 0.277 * r, y * 0.411 * r, z * 0.033 * r, slate
        )
        p.flare(
            front + z * 0.169 * r, x * 0.229 * r, y * 0.286 * r, z * 0.026 * r, gild, 6
        )


def money(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.114 * r, gild, 19)
    p.ring(c + z * 0.104 * r, x * 0.833 * r, y * 0.833 * r, 0.046 * r, hide, 21)
    for j in (-1, 0, 1):
        p.line(
            lambda u: c
            + z * 0.131 * r
            + x * 1.227 * r * (u - 0.5)
            + y * r * (0.298 * j + 0.096 * sin(3 * pi * u)),
            r * 0.054,
            oil,
            17,
            z,
        )


q = F * 0.084 + Z * 2.041
for heavy in (False, True):
    p = Piece("writ" if heavy else "pen", "Head")
    band = p.crown(
        q,
        X * 0.11,
        F * 0.124,
        0.029,
        slate,
        gild,
        lambda u, v: (1 - 0.079 * v, v - 0.511 + 0.307 * sin(tau * u)),
    )
    for s in (-1, 1):
        k = band(0.217 * s, 0.579)
        if heavy:
            book(p, k + X * s * 0.006, F, Z, X * s, 0.069, True)
        else:
            end = k + Y * 0.139 + Z * 0.117
            p.bar(k, end, 0.006, black)
            p.gem(end, F * 0.016 + Z * 0.019, X * 0.009, Y * 0.037 + Z * 0.037, gild, 4)
            p.ring(k, F * 0.017, Z * 0.017, 0.0042, gild, 15)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "roll" if heavy else "coin",
            -0.066,
            0.119,
            X * s * 0.039 + Z * 0.017,
            slate,
            gild,
        )
        for j in range(8):
            u = j / 8
            z = X * s * cos(tau * u) + F * sin(tau * u)
            x = Z.cross(z)
            at = cap(u, 0.627)
            if heavy:
                book(p, at - Z * 0.049, x, Z, z, 0.068, j % 2 == 0)
                p.ring(at, x * 0.019, Z * 0.024, 0.0041, gild, 13)
            else:
                p.chain(at, cap((j + 1) / 8, 0.627), -Z * 0.065, 0.0034, gild, 9)
                money(p, at + z * 0.016 - Z * 0.033, x, Z, z, 0.036)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "lens" if heavy else "rule",
            0.096,
            0.104 if heavy else 0.061,
            0.637,
            hide,
            gild,
        )
        if heavy:
            for j in (-1, 1):
                at = c + y * j * 0.029 + z * 0.017
                p.gem(at, x * 0.028, y * 0.027, z * 0.006, oil, 17)
                p.ring(at, x * 0.029, y * 0.029, 0.004, gild, 18)
                p.bar(
                    at - x * 0.014 + y * 0.012 + z * 0.006,
                    at - x * 0.009 + y * 0.017 + z * 0.006,
                    0.0021,
                    paper,
                )
            p.bar(c + y * 0.049 + x * 0.023, c - y * 0.062 + x * 0.039, 0.0043, gild)
        else:
            p.tile(c, x * 0.043, y * 0.019, z * 0.008, wet)
            for j in range(8):
                q = c + x * (j - 3.5) * 0.011 + z * 0.008
                p.bar(q - y * 0.017, q + y * (0.012 if j % 3 else 0.004), 0.0023, black)
        p.done()
finish("perris-gear.glb")
