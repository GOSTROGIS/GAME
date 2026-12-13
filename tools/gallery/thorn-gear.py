"""Run Blender -b -t 1 -P this_file -- thorn-poacher.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("2ebea6e11eb3049e115cd17dc1a72a287ec1c8bfc431817ec82f74ae42f67524")
leaf = material("Dark ivy", (0.031, 0.109, 0.071))
stem = material("Briar", (0.087, 0.039, 0.016))
gilt = material("Gilded leaf", (0.551, 0.287, 0.061), 0.728, 0.325)
lichen = material("Old lichen", (0.211, 0.274, 0.103))
bark = material("Pine bark", (0.231, 0.123, 0.054))
blood = material("Winter fruit", (0.357, 0.029, 0.015), 0.152, 0.203)
black = material("Forest iron", (0.036, 0.058, 0.053), 0.641, 0.396)


def ivy(p, c, x, y, z, h, mat):
    def lamina(u, v):
        r = 0.41 * sin(pi * v) ** 0.84 * (0.738 + 0.262 * cos(6 * pi * v))
        return c + h * (
            y * v
            + x * (2 * u - 1) * r
            + z * (0.13 * sin(u * pi) * sin(pi * v) - 0.157 * v * v)
        )

    p.grid(lamina, 8, 17, mat, False)
    p.line(lambda v: lamina(0.5, max(0, min(1, v))), 0.018 * h, gilt, 13, x)
    for j in (1, 2):
        for s in (-1, 1):
            p.line(
                lambda t: lamina(0.5 + 0.45 * t * s, j * 0.248 + 0.134 * t),
                0.009 * h,
                gilt,
                6,
                z,
            )


def fruit(p, c, x, y, z, h):
    for j in range(3):
        a = tau * j / 3
        u = c + h * 0.624 * (x * cos(a) + y * sin(a))
        p.bead(u, h * 0.61, blood)
        p.bead(u + z * 0.545 * h, 0.177 * h, stem)


q = F * 0.042 + Z * 2.04
for heavy in (False, True):
    p = Mount("briar" if heavy else "ivy", "Head")
    band = p.crown(
        q,
        X * 0.133,
        F * 0.148,
        0.052 if heavy else 0.037,
        stem,
        black,
        lambda u, v: (1 - 0.085 * v, v - 0.482 - 0.123 * cos(tau * u)),
    )
    for j in range(14):
        u = j / 14
        x = X * cos(u * tau) - F * sin(u * tau)
        y = F * cos(u * tau) + X * sin(u * tau)
        at = band(u, 0.507)
        # The inner leather cushions nest against the hair around the temples.
        p.gem(at - y * 0.009, x * 0.023, Z * 0.013, y * 0.013, stem, 9)
        if heavy:
            p.line(
                lambda t: at
                + y * (0.012 + 0.041 * t)
                + Z * (0.103 * t - 0.043 * t * t)
                + x * 0.019 * t * t,
                lambda t: 0.017 * (1 - 0.982 * t),
                gilt,
                12,
                x,
            )
            if j % 2 == 0:
                fruit(p, at + y * 0.024 - Z * 0.009, x, Z, y, 0.013)
        else:
            ivy(p, at, Z, x + Z * 0.261, y, 0.074, leaf if j % 3 else lichen)
            if j % 3 == 0:
                fruit(p, at + y * 0.014, x, Z, y, 0.013)
    p.done()

for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + s * 0.052 * X + F * 0.014 + Z * 0.068
    for heavy in (False, True):
        p = Mount("thorn" if heavy else "leaves", a)
        shape = p.plate(q, X * s * 0.143, F * 0.14, Z * 0.102, black if heavy else leaf)
        p.line(lambda t: shape(t, 0.717), 0.005, gilt, 34)
        for j in range(10):
            u = j / 10
            x = X * s * cos(tau * u) + F * sin(tau * u)
            y = F * cos(tau * u) - X * s * sin(tau * u)
            if heavy:
                at = shape(u, 0.416)
                p.line(
                    lambda t: at
                    + x * (0.048 * t + 0.017 * sin(t * pi))
                    + Z * 0.096 * t,
                    lambda t: 0.024 * (1 - 0.986 * t),
                    bark if j % 3 else gilt,
                    13,
                    y,
                )
                fruit(p, shape(u, 0.731) + x * 0.012, y, Z, x, 0.022)
            else:
                at = shape(u, 0.591)
                ivy(
                    p,
                    at,
                    y,
                    x * 0.311 - Z,
                    x,
                    0.129 + 0.023 * sin(j * 4),
                    lichen if j % 2 else leaf,
                )
                ivy(p, at + x * 0.008, y, x * 0.418 - Z, x, 0.082, gilt)
        p.done()
    for heavy in (False, True):
        p = Mount("pine" if heavy else "berry", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.086,
            0.095 if heavy else 0.056,
            0.678,
            s,
            black if heavy else stem,
            gilt,
        )
        if heavy:
            p.gem(at + z * 0.016, x * 0.032, y * 0.056, z * 0.032, bark)
            for row in range(4):
                for j in range(-1, 2):
                    pos = (
                        at
                        + z * (0.046 - 0.009 * j * j)
                        + y * (row - 1.5) * 0.019
                        + x * 0.018 * j
                    )
                    p.gem(
                        pos,
                        x * 0.016,
                        y * 0.019,
                        z * 0.009 - y * 0.007,
                        gilt if row == 1 else stem,
                        4,
                    )
        else:
            for sign in (-1, 1):
                ivy(p, at, y, x * sign, z, 0.042, leaf)
            fruit(p, at + z * 0.016, x, y, z, 0.019)
        p.done()
finish("thorn-gear.glb")
