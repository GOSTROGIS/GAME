"""Run Blender -b -t 1 -P this_file -- marn-upland.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("eb3b0807822d7739b55db4233c2dec8229d30b823b95b928d3a8bfac2fff0e5c")

flint = material("Veined flint", (0.117, 0.112, 0.103))
chalk = material("Chalkstone", (0.39, 0.318, 0.221))
mica = material("Silver mica", (0.28, 0.296, 0.284), 0.232, 0.31)
amber = material("Stone heat", (0.567, 0.131, 0.022), 0.311, 0.243)
wire = material("Bronze cage", (0.437, 0.229, 0.071), 0.689, 0.287)
moss = material("Mossed wool", (0.073, 0.067, 0.038))
twine = material("Weathered twine", (0.241, 0.156, 0.076))
ink = material("Peat ink", (0.032, 0.022, 0.014))


def stone(p, c, x, y, z, r, seed, mat):
    def skin(u, v):
        a = u * tau
        w, h = section(
            v,
            [
                (0.02, -0.58),
                (0.674, -0.46),
                (0.94, -0.237),
                (1, 0.188),
                (0.73, 0.451),
                (0.01, 0.53),
            ],
        )
        w *= 1 + 0.062 * sin(a * 4 + v + seed) + 0.038 * cos(7 * a + seed * 2)
        return c + r * (
            w * (x * cos(a) + z * sin(a)) + y * (h + 0.067 * cos(a + seed) * w)
        )

    p.grid(skin, 13, 10, mat)
    p.line(
        lambda t: skin(
            t, 0.503 + 0.141 * sin(tau * t + seed) + 0.047 * cos(7 * tau * t)
        ),
        0.028 * r,
        amber if seed % 3 == 0 else chalk,
        32,
        y,
    )


def cairn(p, c, x, y, z, r):
    for j in range(4):
        n = ((j * 3) % 5 - 1) * 0.038
        at = c + y * r * (j * 0.581 - j * j * 0.048) + x * r * n
        stone(
            p,
            at,
            x,
            y * 0.651,
            z * 0.764,
            r * (0.972 - 0.167 * j),
            j,
            (flint, mica, flint, chalk)[j],
        )


def tablet(p, c, x, y, z, r):
    p.tile(c, x * r * 0.619, y * r * 0.849, z * r * 0.157, flint)
    for j in (-1, 1):
        p.bar(
            c + x * r * j * 0.483 - y * 0.688 * r + z * 0.138 * r,
            c + x * r * j * 0.483 + y * 0.701 * r + z * 0.138 * r,
            0.041 * r,
            mica,
        )
    for i in range(5):
        at = c + z * r * 0.168 + y * r * (i * 0.164 - 0.529)
        p.line(
            lambda t: at
            + x * r * (t - 0.5) * (0.663 + 0.051 * (i % 2))
            + y * 0.032 * r * sin(t * 19 + 4 * i),
            0.024 * r,
            chalk,
            14,
            z,
        )
    p.ring(
        c + y * r * 0.413 + z * r * 0.154,
        x * r * 0.248,
        y * r * 0.244,
        0.042 * r,
        wire,
        13,
    )
    p.bead(c + y * r * 0.413 + z * r * 0.186, 0.139 * r, amber, 9)


q = Z * 2.054 + F * 0.037
for heavy in (False, True):
    p = Piece("stack" if heavy else "coal", "Head")
    band = p.crown(
        q,
        X * 0.122,
        F * 0.132,
        0.04,
        moss,
        twine,
        lambda u, v: (1 - 0.097 * v, v - 0.553 + 0.181 * cos(tau * u)),
    )
    if heavy:
        for j in range(7):
            t = 0.229 + j * 0.089
            k = band(t, 0.661)
            x = X * cos(tau * t) - F * sin(tau * t)
            z = F * cos(tau * t) + X * sin(tau * t)
            cairn(p, k, x, Z, z, 0.059 if j == 3 else 0.037)
        p.cord(lambda u: band(u, 0.27), 0.005, moss, wire, 31, Z)
    else:
        for j in range(11):
            u = j / 11
            x = X * cos(tau * u) - F * sin(tau * u)
            z = F * cos(tau * u) + X * sin(tau * u)
            stone(p, band(u, 0.397) + z * 0.006, x, Z, z * 0.481, 0.031, j * 3, flint)
            p.bead(band(u, 0.557) + z * 0.019, 0.006, wire)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "grave" if heavy else "flake",
            -0.032,
            0.134,
            X * s * 0.039 + Z * 0.019,
            moss,
            twine,
        )
        for j in range(9):
            t = j / 9
            at = cap(t, 0.611)
            z = X * s * cos(t * tau) + F * sin(t * tau)
            x = Z.cross(z)
            if heavy:
                tablet(p, at - Z * 0.049 + z * 0.014, x, Z, z, 0.077)
                p.ring(at, x * 0.014, Z * 0.029, 0.0051, wire, 14)
            else:
                for i in range(2):
                    k = at - Z * 0.031 * i + z * 0.009 * i
                    stone(
                        p,
                        k,
                        x,
                        Z * 0.951,
                        z * 0.286,
                        0.049,
                        i + j,
                        flint if i else mica,
                    )
                    p.bead(k + z * 0.014 + Z * 0.007, 0.0061, wire)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "heat" if heavy else "name",
            0.081,
            0.119 if heavy else 0.069,
            0.677,
            moss,
            wire if heavy else twine,
        )
        if heavy:
            stone(p, c + z * 0.026, x, y * 1.294, z * 0.744, 0.056, 9, amber)
            for i in (-1, 0, 1):
                p.line(
                    lambda t: c
                    + x * 0.062 * cos(pi * t)
                    + z * 0.078 * sin(pi * t)
                    + y * 0.043 * i,
                    0.0054,
                    wire,
                    13,
                    y,
                )
                p.line(
                    lambda t: c
                    + y * 0.059 * cos(pi * t)
                    + z * 0.081 * sin(pi * t)
                    + x * 0.042 * i,
                    0.0034,
                    wire,
                    13,
                    x,
                )
        else:
            p.cord(
                lambda u: c
                + x * (u - 0.5) * 0.089
                + z * (0.018 - 0.014 * cos(tau * u)),
                0.007,
                twine,
                chalk,
                13,
                y,
            )
            p.tile(c + z * 0.039, x * 0.031, y * 0.022, z * 0.007, chalk)
            for i in (-1, 0, 1):
                p.bar(
                    c + z * 0.046 + x * 0.015 * i - y * 0.014,
                    c + z * 0.046 + x * (0.015 * i + 0.006) + y * 0.013,
                    0.0023,
                    ink,
                )
        p.done()
finish("marn-gear.glb")
