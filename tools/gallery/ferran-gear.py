"""Run Blender -b -t 1 -P this_file -- ferran-wheal.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("890f948cfc9c6aa3f721a1d62390336c1b9cf6812b3b8be42cbae1e1287329ec")

brass = material("Carriage brass", (0.524, 0.292, 0.083), 0.781, 0.279)
iron = material("Quenched iron", (0.073, 0.052, 0.039), 0.749, 0.324)
oak = material("Turned oak", (0.23, 0.096, 0.043))
vellum = material("Marriage leaves", (0.558, 0.414, 0.211))
leather = material("Oiled hide", (0.114, 0.031, 0.014))
wax = material("Garnet wax", (0.348, 0.011, 0.008), 0.159, 0.29)
nail = material("Square nail", (0.31, 0.256, 0.184), 0.767, 0.288)
oil = material("Oil under glass", (0.301, 0.101, 0.016), 0.417, 0.123)


def hub(p, c, x, y, z, r):
    def axle(u, v):
        h, w = section(
            v,
            [
                (-0.8, 0.14),
                (-0.61, 0.593),
                (-0.21, 0.512),
                (0.07, 0.409),
                (0.37, 0.445),
                (0.49, 0.583),
                (0.534, 0.327),
                (-0.141, 0.302),
                (-0.143, 0),
            ],
        )
        return c + r * (h * z + w * (x * cos(tau * u) + y * sin(tau * u)))

    p.grid(axle, 21, 16, oak)
    for j in (1, 3, 5):
        p.line(lambda t: axle(t, j / 8), 0.058 * r, brass, 21, z)
    for j in range(8):
        p.bead(axle(j / 8, 0.683) + z * r * 0.025, r * 0.051, nail)
    p.gem(c - z * 0.069 * r, x * 0.329 * r, y * 0.329 * r, z * 0.039 * r, iron, 13)


def leaf(p, c, x, y, z, r):
    def page(u, v):
        return c + r * (
            (u - 0.5) * x
            + y * (v - 0.5) * 1.4
            + z * (0.087 * sin((u - v) * pi) + 0.047 * cos(tau * v))
        )

    p.grid(page, 8, 13, vellum, False)
    for j in range(5):
        p.line(
            lambda t: page(
                0.137 + 0.727 * t, 0.436 + 0.096 * j + 0.014 * sin(t * 27 + j)
            )
            + z * 0.013 * r,
            r * 0.013,
            iron,
            17,
            z,
        )
    p.line(lambda t: page(t, 0.267) + z * 0.021 * r, r * 0.035, leather, 11, z)
    q = page(0.371, 0.253) + z * 0.048 * r
    p.gem(q, x * 0.189 * r, y * 0.16 * r, z * 0.065 * r, wax, 11)
    p.ring(q + z * 0.063 * r, x * 0.096 * r, y * 0.096 * r, r * 0.026, brass, 11)


for heavy in (False, True):
    p = Mount("leaf" if heavy else "brass", "Head")
    for s in (-1, 1):
        # The collar follows the outer bend of each horn.
        c = X * s * 0.277 + F * 0.176 + Z * 1.925
        a = (X * s + Y * 0.149 - Z * 0.19).normalized()
        b = a.cross(Z).normalized()
        d = a.cross(b)

        def collar(u, v):
            h, w = section(
                v,
                [
                    (-0.043, 0.032),
                    (-0.046, 0.052),
                    (-0.021, 0.046),
                    (0.02, 0.043),
                    (0.042, 0.045),
                    (0.042, 0.028),
                ],
            )
            return c + h * a + w * (b * cos(tau * u) + d * sin(tau * u))

        p.grid(collar, 27, 15, brass)
        for i in (0.214, 0.78):
            p.line(lambda t: collar(t, i), 0.004, iron, 26, a)
        for i in range(9):
            p.bead(collar(i / 9, 0.514), 0.0051, nail)
        at = c - Z * 0.051
        p.ring(at, X * 0.019, Z * 0.024, 0.0046, iron, 15)
        if heavy:
            leaf(p, at - Z * 0.079 + F * 0.014, X * s, Z, F, 0.103)
            p.bar(at - X * 0.055 - Z * 0.017, at + X * 0.055 - Z * 0.017, 0.006, brass)
        else:
            p.ring(at - Z * 0.035, X * 0.016, Z * 0.023, 0.0048, brass, 17)
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + Z * 0.059 + X * s * 0.047
    for heavy in (False, True):
        p = Mount("hub" if heavy else "oak", a)
        cap = p.plate(q, X * 0.189, F * 0.173, Z * 0.106, leather)
        for v in (0.346, 0.594):
            p.line(lambda t: cap(t, v), 0.008, brass if heavy else nail, 34)
        x = (X - F * s * 0.436).normalized()
        z = (F + X * s * 0.436).normalized()
        c = q + z * 0.188
        p.ring(c, x * 0.147, Z * 0.147, 0.027, oak, 31)
        p.ring(c, x * 0.173, Z * 0.173, 0.008, iron, 31)
        for j in range(12):
            t = tau * j / 12
            d = x * cos(t) + Z * sin(t)
            p.bar(c + d * 0.033, c + d * 0.14, 0.009, brass if heavy else oak)
            p.bead(c + d * 0.148 + z * 0.026, 0.0079, nail)
        hub(p, c + z * (0.054 if heavy else 0.014), x, Z, z, 0.141 if heavy else 0.078)
        p.done()
    for heavy in (False, True):
        p = Mount("oil" if heavy else "pin", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.106,
            0.156 if heavy else 0.104,
            0.673,
            s,
            leather,
            brass,
        )
        if heavy:
            p.gem(c + z * 0.028, (x + y) * 0.058, (x - y) * 0.058, z * 0.049, oil, 4)
            for j in (-1, 1):
                p.bar(
                    c + x * j * 0.041 + z * 0.061 - y * 0.056,
                    c + x * j * 0.041 + z * 0.061 + y * 0.056,
                    0.008,
                    iron,
                )
            p.gem(c - y * 0.064 + z * 0.026, x * 0.027, z * 0.027, y * 0.019, brass, 9)
            p.ring(c + z * 0.074, x * 0.027, y * 0.027, 0.005, brass)
        else:
            for j in (-1, 1):
                k = c + y * 0.023 * j + z * 0.012
                p.bar(k - x * 0.053, k + x * 0.057, 0.012, iron)
                p.gem(k - x * 0.051, y * 0.018, z * 0.018, x * 0.011, brass, 6)
                p.ring(k + x * 0.042, y * 0.019, z * 0.019, 0.0046, nail, 15)
        p.done()
finish("ferran-gear.glb")
