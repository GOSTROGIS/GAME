"""Run Blender -b -t 1 -P this_file -- sarette-plash.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("e2a026d1eefb450820c4d08f3ab7d10326d3d74c3447e549abdfb564699b4986")

slip = material("River clay", (0.249, 0.106, 0.058))
chalk = material("White marl", (0.571, 0.483, 0.343))
leaf = material("River reed", (0.147, 0.164, 0.059))
barley = material("Dry barley", (0.479, 0.307, 0.103))
hemp = material("Hemp sack", (0.278, 0.198, 0.107))
bronze = material("Bronze twine", (0.521, 0.271, 0.091), 0.723, 0.299)
mud = material("Fresh silt", (0.077, 0.036, 0.021), 0.104, 0.291)
glaze = material("Blue glaze", (0.031, 0.112, 0.169), 0.132, 0.188)


def grain(p, c, x, y, z, r):
    p.bar(c - y * r * 0.997, c + y * r * 0.703, 0.028 * r, leaf)
    for i in range(7):
        s = (-1) ** i
        at = c + y * r * (i * 0.117 - 0.181) + x * s * r * 0.081
        p.gem(
            at,
            x * 0.078 * r,
            y * 0.161 * r + x * s * 0.051 * r,
            z * 0.074 * r,
            barley,
            7,
        )
        p.bar(at, at + y * r * 0.328 + x * 0.092 * r * s, r * 0.011, barley)


def stamp(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * 0.178 * r, glaze, 19)
    p.ring(c + z * 0.162 * r, x * 0.889 * r, y * 0.889 * r, 0.047 * r, bronze, 21)
    foot = c - y * r * 0.29 + z * 0.203 * r
    for j in (-1, 0, 1):
        p.bar(
            foot,
            c + x * 0.528 * j * r + y * (0.216 if j else 0.61) * r + z * 0.191 * r,
            0.069 * r,
            chalk,
        )
    p.bead(foot, 0.093 * r, chalk)


def deed(p, c, x, y, z, r):
    p.tile(c, x * 0.684 * r, y * 0.961 * r, z * 0.169 * r, slip)
    for i in (-1, 1):
        p.bar(
            c + x * 0.613 * i * r - y * 0.791 * r + z * 0.113 * r,
            c + x * 0.613 * i * r + y * 0.813 * r + z * 0.113 * r,
            0.072 * r,
            hemp,
        )
    for i in range(6):
        h = 0.738 - i * 0.173
        for j in range((5 + i * 3) % 4 + 4):
            at = c + r * (x * (j * 0.136 - 0.437) + y * h + z * 0.177)
            p.bar(at, at + y * 0.057 * r + x * 0.046 * r, 0.029 * r, mud)
    stamp(p, c - y * 0.511 * r + z * 0.197 * r, x, y, z, 0.298 * r)


q = Z * 2.072 + F * 0.141 - X * 0.051
for heavy in (False, True):
    p = Piece("vote" if heavy else "reed", "Head")
    band = p.crown(
        q,
        X * 0.199,
        F * 0.187,
        0.04,
        hemp,
        bronze,
        lambda u, v: (1 - 0.158 * v, v - 0.571 + 0.134 * cos(3 * tau * u)),
    )
    p.cord(lambda t: band(t, 0.581), 0.0083, barley, leaf, 32, Z)
    if heavy:
        for j in (-1, 0, 1):
            t = 0.143 * j
            x = X * cos(tau * t) - F * sin(tau * t)
            z = F * cos(tau * t) + X * sin(tau * t)
            stamp(
                p,
                band(t, 0.673) + z * 0.014 + Z * 0.023,
                x,
                Z,
                z,
                0.05 if j == 0 else 0.031,
            )
    else:
        for j in range(9):
            t = 0.221 + 0.071 * j
            x = X * cos(tau * t) - F * sin(tau * t)
            z = F * cos(tau * t) + X * sin(tau * t)
            grain(p, band(t, 0.806) + Z * 0.024, x, Z + x * 0.443, z, 0.072)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "deed" if heavy else "rush",
            -0.032,
            0.169,
            X * s * (0.054 if s < 0 else 0.093) + Z * 0.056 + F * 0.043,
            hemp,
            barley,
        )
        for i in range(7):
            t = i / 7
            z = X * s * cos(tau * t) + F * sin(tau * t)
            x = Z.cross(z)
            at = cap(t, 0.591)
            if heavy:
                deed(p, at + z * 0.011 - Z * 0.043, x, Z, z, 0.084)
                p.ring(at, x * 0.016, Z * 0.021, 0.0041, bronze, 11)
            else:
                for j in range(5):
                    k = at + x * 0.012 * (j - 2) + z * 0.018
                    p.bar(
                        k - Z * (0.089 + 0.017 * sin(j * 4)),
                        k + Z * 0.046,
                        0.0077,
                        leaf if j % 2 else barley,
                    )
                p.ring(at + z * 0.017, x * 0.038, z * 0.017, 0.006, bronze, 17)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "seal" if heavy else "grain",
            0.107,
            0.121 if heavy else 0.088,
            0.684,
            hemp,
            bronze,
        )
        if heavy:
            stamp(p, c + z * 0.007, x, y, z, 0.059)
        else:
            for j in (-1, 0, 1):
                grain(p, c + x * 0.023 * j + z * 0.009, x, y + x * 0.277 * j, z, 0.069)
            p.ring(c - y * 0.027 + z * 0.011, x * 0.027, z * 0.008, 0.0041, leaf, 14)
        p.done()
finish("sarette-gear.glb")
