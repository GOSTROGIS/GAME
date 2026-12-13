"""Run Blender -b -t 1 -P this_file -- joric-loam.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, X, Y, Z, F, joint, material, section
from garment_gear import Piece, upper

actor("27e69c15b3df422c2d945c59725e1b557e99f4179f5545fb190b57583d07da0b")

soot = material("Sweep black", (0.015, 0.016, 0.019))
slate = material("Roof slate", (0.078, 0.089, 0.109), 0.192, 0.341)
brick = material("Baked clay", (0.197, 0.049, 0.024))
gilt = material("Lantern brass", (0.511, 0.302, 0.093), 0.758, 0.287)
steel = material("Sooted wire", (0.181, 0.176, 0.168), 0.727, 0.373)
ice = material("Blue feather tips", (0.132, 0.276, 0.344), 0.149, 0.302)
sash = material("Dyed yellow cloth", (0.489, 0.246, 0.023))
wood = material("Broom handle", (0.18, 0.084, 0.041))


def chimney(p, c, x, y, z, r):
    body = p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.549, -0.85),
            (0.618, -0.641),
            (0.427, -0.511),
            (0.379, 0.099),
            (0.514, 0.251),
            (0.529, 0.326),
            (0.4, 0.331),
            (0.341, -0.231),
            (0.01, -0.226),
        ],
        brick,
    )
    for j in (1, 4, 6):
        p.line(lambda u: body(u, j / 8), 0.051 * r, steel, 19, y)
    for j in range(5):
        d = x * cos(j * tau / 5) + z * sin(j * tau / 5)
        p.bar(
            c + d * 0.454 * r + y * 0.237 * r,
            c + d * 0.471 * r + y * 0.767 * r,
            0.047 * r,
            steel,
        )
    p.lathe(
        c,
        x,
        y,
        z,
        r,
        [
            (0.01, 0.672),
            (0.662, 0.632),
            (0.667, 0.697),
            (0.346, 0.871),
            (0.119, 1.026),
            (0.012, 1.063),
        ],
        slate,
    )
    p.ring(c + y * 0.703 * r, x * 0.654 * r, z * 0.654 * r, 0.032 * r, gilt)
    p.bead(c + y * 1.039 * r, 0.081 * r, gilt)


def brush(p, c, x, y, z, r):
    p.bar(c - y * 0.92 * r, c + y * 0.577 * r, 0.097 * r, wood)
    for i in range(5):
        at = c + y * r * (0.091 + 0.176 * i)
        p.ring(at, x * 0.13 * r, z * 0.13 * r, 0.071 * r, gilt, 12)
        for k in range(12):
            u = tau * (k + i * 0.441) / 12
            d = x * cos(u) + z * sin(u)
            p.bar(
                at + d * 0.146 * r,
                at + r * (d * (0.427 + 0.073 * sin(11 * u)) + y * 0.139),
                0.048 * r,
                steel if k % 3 == 1 else soot,
            )


def quill(p, c, x, y, z, r):
    def vanes(u, v):
        return c + r * (
            x
            * (
                0.149 * v * v
                + 0.341
                * (u - 0.5)
                * sin(pi * v) ** 0.56
                * (1 + 0.16 * cos(17 * tau * v))
            )
            + y * (v - 0.5)
            + z * (0.131 * sin(0.74 * pi * u) + 0.062 * cos(pi * v))
        )

    p.grid(vanes, 7, 34, lambda u, v: ice if v > 0.749 + 0.091 * u else slate, False)
    p.line(lambda t: vanes(0.517, t), 0.027 * r, gilt, 24, z)
    p.bar(vanes(0.517, 0), c - y * 0.77 * r + z * 0.188 * r, 0.024 * r, gilt)


q = Z * 1.874 + F * 0.047
for heavy in (False, True):
    p = Piece("spark" if heavy else "ash", "Head")
    band = p.crown(
        q,
        X * 0.148,
        F * 0.127,
        0.042,
        soot,
        gilt,
        lambda u, v: (1 - 0.127 * v, v - 0.526 - 0.264 * cos(tau * u)),
    )
    if heavy:

        def screen(u, v):
            a = tau * u
            return (
                q
                + Z * (0.012 + 0.109 * v)
                + (X * sin(a) + F * cos(a)) * (0.134 - 0.085 * v * v)
            )

        for i in range(32):
            p.line(lambda t: screen((i + t * 4) / 32, t), 0.0027, steel, 17)
            p.line(lambda t: screen((i - t * 4) / 32, t), 0.0024, steel, 17)
        for h in (0, 0.919):
            p.line(lambda t: screen(t, h), 0.006, gilt, 41)
        p.plate(q + Z * 0.119, X * 0.071, F * 0.071, Z * 0.033, slate)
        p.bead(q + Z * 0.151, 0.011, gilt)
    else:
        for j in range(-6, 7):
            t = 0.5 + 0.031 * j
            v = band(t, 0.456)
            d = X * sin(t * tau) + F * cos(t * tau)
            p.bar(v, v + d * 0.068 + Z * (0.078 - 0.0013 * j * j), 0.008, steel)
            p.bead(v + d * 0.068 + Z * (0.078 - 0.0013 * j * j), 0.009, ice)
    p.done()
for s in (-1, 1):
    for heavy in (False, True):
        p, c, cap = upper(
            s,
            "flue" if heavy else "tile",
            -0.013,
            0.131,
            X * s * 0.042 + Z * 0.021,
            slate,
            gilt,
        )
        for i in range(11):
            a = tau * i / 11
            x = F * cos(a) - X * s * sin(a)
            z = F * sin(a) + X * s * cos(a)
            at = cap(i / 11, 0.641)
            p.tile(
                at + z * 0.006 - Z * 0.026,
                x * 0.031,
                Z * 0.055,
                z * 0.009,
                soot if i % 2 else slate,
            )
            p.bead(at + z * 0.019, 0.005, gilt)
        if heavy:
            for j in (-1, 0, 1):
                chimney(
                    p,
                    c + F * j * 0.073 + X * s * 0.043 + Z * 0.089,
                    X,
                    Z,
                    F,
                    0.081 if not j else 0.055,
                )
        else:
            for j in range(5):
                x = cap((j - 0.5) / 11, 0.641)
                y = cap((j + 0.5) / 11, 0.641)
                p.chain(x, y, -Z * 0.072, 0.003, gilt, 9)
        p.done()
    for heavy in (False, True):
        # The bell cuff has its own animation independent of the bare arm.
        a = "Cuff." + str(s)
        p = Piece("scrape" if heavy else "quill", a)
        c, x, y, z = p.sleeve(
            joint(a),
            joint("Hand." + str(s)),
            0.106,
            0.094 if heavy else 0.064,
            0.64,
            s,
            sash,
            steel,
        )
        outward = X * s + F * 0.391
        z = (outward - y * outward.dot(y)).normalized()
        x = y.cross(z)
        c = joint(a).lerp(joint("Hand." + str(s)), 0.64) + z * 0.106
        if heavy:
            brush(p, c + z * 0.031, x, y, z, 0.088)
        else:
            for j in (-1, 1):
                quill(p, c + x * 0.013 * j, x, y + x * 0.256 * j, z, 0.089)
        p.done()
finish("joric-gear.glb")
