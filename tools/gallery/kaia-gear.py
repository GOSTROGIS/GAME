"""Run Blender -b -t 1 -P this_file -- kaia-whet.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper, cuff

actor("5af780023ad9be2a3308783dd4ee79938545e91db517bc52e9bc7b1ca278a40d")
charcoal = material("Cooling felt", (0.041, 0.037, 0.033))
ash = material("Soft ash", (0.328, 0.291, 0.231))
brick = material("Cooling arch brick", (0.291, 0.061, 0.024))
basalt = material("Pitted basalt", (0.085, 0.076, 0.061))
yellow = material("Sulphur glass", (0.651, 0.413, 0.023), 0.147, 0.202)
moss = material("Stream moss", (0.087, 0.119, 0.046))
copper = material("Kiln copper", (0.543, 0.214, 0.064), 0.716, 0.271)
water = material("Wet wool", (0.041, 0.073, 0.078), 0.07, 0.255)


def arch(p, c, x, y, z, r):
    for j in range(11):
        a = pi * (j + 0.5) / 11
        d = x * cos(a) + y * sin(a)
        t = x * sin(a) - y * cos(a)
        p.tile(
            c + d * 0.812 * r,
            d * (0.291 if j == 5 else 0.196) * r,
            t * 0.112 * r,
            z * 0.139 * r,
            yellow if j == 5 else brick,
        )
    p.line(
        lambda u: c + r * (x * cos(pi * u) + y * sin(pi * u)) * 0.761 - z * 0.131 * r,
        0.089 * r,
        basalt,
        23,
        z,
    )
    for j in (-1, 1):
        k = c + x * r * 0.809 * j
        p.tile(k - y * 0.217 * r, x * 0.213 * r, y * 0.274 * r, z * 0.134 * r, basalt)
        p.tile(k - y * 0.039 * r, x * 0.247 * r, y * 0.069 * r, z * 0.149 * r, copper)


def cot(p, c, x, y, z, r):
    # An empty stone cradle under a low arch.
    p.tile(c - y * r * 0.33, x * 0.977 * r, y * 0.084 * r, z * 0.513 * r, basalt)
    p.tile(c - y * r * 0.244, x * 0.867 * r, y * 0.063 * r, z * 0.447 * r, ash)
    for i in (-1, 1):
        q = c + x * 0.897 * r * i
        p.tile(q, x * 0.083 * r, y * 0.378 * r, z * 0.537 * r, basalt)
        p.bar(
            q - z * r * 0.416 + y * 0.314 * r,
            q + z * r * 0.416 + y * 0.314 * r,
            0.074 * r,
            copper,
        )
        p.tile(
            c + z * i * r * 0.428 - y * r * 0.261,
            x * r * 0.941,
            y * r * 0.161,
            z * r * 0.083,
            brick,
        )
    for j in (-1, 1):
        k = c + x * 0.672 * r * j
        p.line(
            lambda u: k
            + r * (z * 1.204 * (u - 0.5) + y * (0.727 * (u - 0.5) ** 2 - 0.611)),
            0.081 * r,
            basalt,
            14,
            x,
        )
        p.bar(
            k - z * r * 0.431 - y * 0.391 * r,
            k - z * r * 0.431 + y * 0.169 * r,
            0.061 * r,
            copper,
        )


def cooling(p, c, x, y, z, r):
    p.tile(c, x * r * 0.73, y * r * 0.998, z * r * 0.143, basalt)
    p.tile(c + z * 0.112 * r, x * r * 0.671, y * r * 0.886, z * r * 0.094, water)
    for j in (-1, 1):
        p.line(
            lambda t: c
            + r
            * (
                x * (j * 0.298 + 0.153 * cos(2 * tau * t))
                + y * (t - 0.477) * 1.271
                + z * 0.211
            ),
            r * 0.041,
            ash,
            17,
            z,
        )
    p.gem(c + z * 0.246 * r, x * 0.228 * r, y * 0.341 * r, z * 0.093 * r, yellow, 4)


q = Z * 2.072 + F * 0.132 + X * 0.017
for heavy in (False, True):
    p = Piece("arch" if heavy else "wick", "Head")
    band = p.crown(
        q,
        X * 0.185,
        F * 0.205,
        0.051,
        water,
        copper if heavy else ash,
        lambda u, v: (1 - 0.094 * v, v - 0.581 + 0.167 * cos(3 * tau * u)),
    )
    if heavy:
        for j in range(7):
            u = j / 7
            d = X * sin(tau * u) + F * cos(tau * u)
            t = X * cos(tau * u) - F * sin(tau * u)
            arch(p, band(u, 0.831) + d * 0.011, t, Z, d, 0.071)
    else:
        for i in range(12):
            u = i / 12
            k = band(u, 0.484)
            p.bead(k, 0.011, yellow)
            p.line(
                lambda t: band(u + t * 0.084, 0.621 + 0.192 * sin(tau * t)),
                0.005,
                moss,
                12,
            )
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "cot" if heavy else "tile",
            -0.059,
            0.164,
            X * s * 0.070 + Z * 0.070 + F * 0.025,
            charcoal,
            copper,
        )
        if heavy:
            x = (X - F * s * 0.511).normalized()
            z = (F + X * s * 0.511).normalized()
            at = c + z * 0.159
            arch(p, at, x, Z, z, 0.134)
            cot(p, at - Z * 0.024 + z * 0.019, x, Z, z, 0.116)
            p.chain(at - x * 0.121, c + Z * 0.028, -Z * 0.113, 0.0049, copper, 11)
            p.chain(at + x * 0.121, c + Z * 0.028, -Z * 0.113, 0.0049, copper, 11)
        else:
            for j in range(9):
                u = j / 9
                z = X * s * cos(tau * u) + F * sin(tau * u)
                cooling(p, cap(u, 0.617) - Z * 0.044, Z.cross(z), Z, z, 0.069)
        p.done()
    for heavy in (False, True):
        p, c, x, y, z = cuff(
            s,
            "glow" if heavy else "ash",
            0.129,
            0.121 if heavy else 0.074,
            0.644,
            water,
            copper,
        )
        if heavy:
            for i in (-1, 0, 1):
                p.ring(
                    c + z * 0.021 + y * 0.033 * i,
                    x * 0.049,
                    z * 0.027,
                    0.008,
                    copper,
                    21,
                )
                p.gem(
                    c + z * 0.046 + y * 0.033 * i,
                    x * 0.022,
                    y * 0.013,
                    z * 0.011,
                    yellow,
                    5,
                )
        else:
            for j in (-1, 1):
                p.cord(
                    lambda t: c
                    + x * 0.046 * cos(tau * t)
                    + y * j * 0.026 * sin(2 * tau * t)
                    + z * (0.012 + j * 0.007 * sin(tau * t)),
                    0.0051,
                    ash,
                    charcoal,
                    11,
                    z,
                )
            p.bead(c + z * 0.017, 0.011, yellow)
        p.done()
finish("kaia-gear.glb")
