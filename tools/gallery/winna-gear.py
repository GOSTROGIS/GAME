"""Run Blender -b -t 1 -P this_file -- winna-chett.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("858a048e20f976fb3221fc81ca2f9a205c38ad012030426d80ac78e46e9eccc4")

linen = material("Pillow linen", (0.496, 0.391, 0.282))
silk = material("Veil edging", (0.698, 0.62, 0.468), 0.11, 0.331)
bone = material("Bleached bone", (0.609, 0.473, 0.298), 0.154, 0.298)
ribbon = material("Dyed thread", (0.159, 0.027, 0.013))
brass = material("Old thimble", (0.551, 0.316, 0.119), 0.641, 0.242)
grey = material("Slate taffeta", (0.091, 0.117, 0.149), 0.119, 0.378)
ink = material("Soot", (0.038, 0.033, 0.025))


def feather(p, c, x, y, z, r):
    def plume(u, v):
        return c + r * (
            x
            * (
                0.272 * v * v
                + 0.312
                * (u - 0.5)
                * sin(pi * v) ** 0.61
                * (1 + 0.31 * cos(tau * 11 * v + u))
            )
            + y * v
            + z * (0.082 * sin(pi * u) + 0.047 * sin(tau * v))
        )

    p.grid(plume, 6, 43, silk, False)
    p.line(lambda t: plume(0.5, t), lambda t: (0.037 - 0.028 * t) * r, bone, 31, z)
    for j in range(5):
        p.line(
            lambda t: plume(t, 0.181 + 0.147 * j + 0.112 * abs(t - 0.5)),
            r * 0.011,
            brass,
            9,
            z,
        )


def spool(p, c, x, y, z, r):
    p.gem(c, x * 0.513 * r, z * 0.513 * r, y * 0.729 * r, ribbon, 17)
    for j in (-1, 1):
        p.gem(
            c + y * j * r * 0.681, x * 0.658 * r, z * 0.658 * r, y * 0.092 * r, bone, 17
        )
        p.bead(c + y * j * r * 0.794, r * 0.174, brass)
    p.line(
        lambda t: c
        + r
        * (
            (x * cos(tau * 7 * t) + z * sin(tau * 7 * t)) * 0.502
            + y * (t - 0.5) * 1.134
        ),
        r * 0.038,
        linen,
        71,
        y,
    )
    p.bar(
        c + y * r * 0.471 - x * r * 0.591,
        c + r * (x * 0.617 - y * 0.674 + z * 0.377),
        r * 0.044,
        brass,
    )


def pillow(p, c, x, y, z, r):
    def sack(u, v):
        return c + r * (
            x * (u - 0.5) * (1.816 + 0.191 * cos(tau * v))
            + y * (v - 0.5) * (1.371 + 0.2 * cos(tau * u))
            + z * (0.121 + 0.319 * sin(pi * u) * sin(pi * v) + 0.032 * cos(31 * v))
        )

    p.grid(sack, 19, 15, linen, False)
    for j in (0.074, 0.911):
        p.line(lambda t: sack(t, j), r * 0.034, brass, 23, z)
        p.line(lambda t: sack(j, t), r * 0.034, brass, 23, z)
    for j in range(12):
        u = 0.127 + j * 0.064
        p.bar(sack(u, 0.193), sack(u + 0.031, 0.246), r * 0.029, ribbon)
    for j in range(2):
        p.ring(
            c + r * (x * j * 0.247 - x * 0.122 + z * 0.462 + y * 0.069),
            x * 0.239 * r,
            y * 0.217 * r,
            r * 0.039,
            ribbon,
            19,
        )


q = Z * 1.889 + F * 0.044
for heavy in (False, True):
    p = Mount("vow" if heavy else "bird", "Head")
    band = p.crown(
        q,
        X * 0.139,
        F * 0.147,
        0.044 if heavy else 0.031,
        grey,
        brass,
        lambda u, v: (1 - 0.142 * v, v - 0.503 + 0.196 * cos(3 * tau * u)),
    )
    for s in (-1, 1):
        t = 0.21 * s
        at = band(t, 0.509)
        if heavy:
            d = F - X * s * 0.184
            for i in range(-3, 4):
                c = at + d * i * 0.017 + X * s * 0.008
                p.line(
                    lambda u: c
                    + Z * (u - 0.203) * (0.141 - 0.0035 * i * i)
                    + X * s * (0.032 * sin(pi * u)),
                    lambda v: 0.006 + v * 0.003,
                    bone,
                    13,
                    F,
                )
                p.bead(c + Z * (0.141 - 0.0035 * i * i) * 0.797, 0.011, brass)
            p.ring(at + Z * 0.047, F * 0.069, Z * 0.045, 0.005, ribbon, 21)
        else:
            feather(p, at, -F, Z, X * s, 0.184)
            p.gem(at + X * s * 0.011, F * 0.027, Z * 0.032, X * s * 0.019, ribbon, 9)
            p.ring(at + X * s * 0.024, F * 0.022, Z * 0.024, 0.0042, brass)
    p.done()

for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.031 + Z * 0.026
    for heavy in (False, True):
        p = Mount("seam" if heavy else "hem", a)
        cap = p.plate(q, X * s * 0.119 - Z * 0.044, F * 0.124, Z * 0.086, grey)
        for v in (0.342, 0.637):
            p.line(lambda t: cap(t, v), 0.006, brass, 32)
        for i in range(13):
            p.line(
                lambda t: cap(i / 13 + 0.042 * t, 0.481 + 0.076 * sin(pi * t)),
                0.0029,
                silk,
                11,
            )
        for j in range(8):
            t = j / 8
            x = F * cos(tau * t) - X * s * sin(tau * t)
            z = F * sin(tau * t) + X * s * cos(tau * t)
            at = cap(t, 0.621)
            if heavy:
                pillow(p, at - Z * 0.024, x, Z, z, 0.053)
            else:
                at += z * 0.014
                p.gem(at, Z * 0.029, z * 0.027, x * 0.045, linen, 14)
                for i in (-1, 1):
                    p.ring(at + x * i * 0.024, Z * 0.028, z * 0.027, 0.004, ribbon, 13)
                    p.line(
                        lambda u: at
                        + x * i * 0.044
                        + (Z * cos(tau * 2 * u) + z * sin(tau * 2 * u))
                        * (0.004 + 0.019 * u),
                        0.0027,
                        silk,
                        19,
                        x,
                    )
        p.done()
    for heavy in (False, True):
        p = Mount("shear" if heavy else "spool", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.101,
            0.113 if heavy else 0.069,
            0.579,
            s,
            grey,
            brass,
        )
        # Move the sewing kit to the exposed outer edge of the wing.
        outward = X * s + F * 0.546
        z = (outward - y * outward.dot(y)).normalized()
        x = y.cross(z)
        root = joint(b).lerp(joint("Hand." + str(s)), 0.579)
        c = root + z * 0.132
        p.bar(root + z * 0.089, c, 0.021, brass)
        if heavy:
            pillow(p, c, x, y, z, 0.054)
            for j in (-1, 1):
                k = c + x * j * 0.017 + z * 0.027
                p.ring(k - y * 0.029, x * 0.013, y * 0.014, 0.004, brass, 14)
                p.bar(
                    k - y * 0.016,
                    c - x * j * 0.019 + y * 0.041 + z * 0.028,
                    0.004,
                    bone,
                )
            p.bead(c + z * 0.033 + y * 0.009, 0.007, ribbon)
        else:
            spool(p, c + z * 0.019, x, y, z, 0.041)
        p.done()
finish("winna-gear.glb")
