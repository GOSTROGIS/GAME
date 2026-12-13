"""Run Blender -b -t 1 -P this_file -- aven-tongueless.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("ec4a7c39426939d59b887b7bc14bbd6325340ac3c8bb031d03c70d4f2f078775")

black = material("Waxed ink", (0.019, 0.017, 0.014))
slate = material("Charcoal slate", (0.051, 0.057, 0.066), 0.102, 0.327)
chalk = material("Dust", (0.493, 0.451, 0.345))
bone = material("Horn case", (0.289, 0.191, 0.092))
pewter = material("Worn pewter", (0.248, 0.237, 0.212), 0.712, 0.314)
brass = material("Chapel fittings", (0.426, 0.259, 0.088), 0.653, 0.381)


def board(p, c, x, y, z, r):
    p.gem(c, x * r * 0.71 + y * r, x * r * 0.71 - y * r, z * r * 0.143, bone, 4)
    p.gem(
        c + z * r * 0.061,
        x * r * 0.649 + y * r * 0.895,
        x * r * 0.649 - y * r * 0.895,
        z * r * 0.113,
        slate,
        4,
    )
    for i in (-1, 1):
        for j in (-1, 1):
            p.bead(
                c + r * (x * 0.608 * i + y * 0.823 * j + z * 0.119), r * 0.07, pewter
            )
    for j in range(4):
        a = c + z * r * 0.178 + y * (j - 1.5) * r * 0.257
        p.line(
            lambda t: a
            + r
            * (x * (t - 0.49) * (0.819 + 0.075 * j) + y * 0.063 * sin(t * 19 + j * 2)),
            0.021 * r,
            chalk,
            13,
            z,
        )
    p.bar(
        c + x * r * 0.711 - y * 0.669 * r + z * r * 0.156,
        c + x * r * 0.635 + y * 0.58 * r + z * r * 0.168,
        0.073 * r,
        brass,
    )


def closed(p, c, x, y, z, r):
    # Each lancet is blank where the bell would have hung.
    def arch(u):
        a = pi * u
        return c + r * (x * 0.641 * cos(a) + y * (sin(a) - 0.159 * abs(cos(a))))

    p.line(arch, r * 0.067, brass, 15, z)
    for j in (-1, 1):
        p.bar(
            c + x * j * r * 0.641 - y * r * 0.719,
            c + x * j * r * 0.641 - y * r * 0.146,
            r * 0.074,
            pewter,
        )
        p.bead(c + x * j * r * 0.641 - y * r * 0.154, r * 0.121, brass)
    for k in range(5):
        q = c + x * r * (k - 2) * 0.247
        p.bar(
            q - y * r * 0.619,
            q + y * r * (0.905 - 0.256 * abs(k - 2)),
            0.108 * r,
            black,
        )
    p.bar(
        c - x * r * 0.649 - y * r * 0.304,
        c + x * r * 0.649 - y * r * 0.304,
        r * 0.066,
        brass,
    )


q = Z * 2.058 + F * 0.039
for heavy in (False, True):
    p = Mount("shut" if heavy else "echo", "Head")
    band = p.crown(
        q,
        X * 0.117,
        F * 0.131,
        0.049 if heavy else 0.032,
        black,
        pewter,
        lambda u, v: (1 - 0.108 * v, v - 0.57 - 0.112 * sin(u * tau)),
    )
    for j in range(3):
        p.line(
            lambda t: band(t, 0.25 + 0.251 * j + 0.108 * sin(t * 9 * tau + 2 * j)),
            0.0039,
            brass if j == 1 else bone,
            113,
        )
    if heavy:
        for i in range(10):
            t = i / 10
            x = X * cos(tau * t) - F * sin(tau * t)
            z = F * cos(tau * t) + X * sin(tau * t)
            closed(p, band(t, 0.772) + z * 0.008, x, Z, z, 0.043 if i % 2 else 0.054)
    else:
        for k in range(3):
            at = band(-0.118, 0.455) + F * 0.006
            p.ring(
                at - X * 0.009 * k - Z * 0.006 * k,
                (X + F) * 0.008,
                Z * (0.009 + 0.006 * k),
                0.0032,
                brass,
                15,
            )
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.044 + Z * 0.064
    for heavy in (False, True):
        p = Mount("slate" if heavy else "mark", a)
        cap = p.plate(q, X * s * 0.154, F * 0.161, Z * 0.084, slate)
        for i in (0.32, 0.582):
            p.line(lambda t: cap(t, i), 0.0061, pewter, 33)
        for j in range(9):
            t = j / 9
            x = F * cos(tau * t) - X * s * sin(tau * t)
            z = F * sin(tau * t) + X * s * cos(tau * t)
            k = cap(t, 0.611) + z * 0.012
            p.ring(k, x * 0.019, Z * 0.023, 0.006, brass, 15)
            if heavy:
                board(p, k - Z * 0.042 + z * 0.007, x, Z, z, 0.064)
            else:
                p.gem(
                    k - Z * 0.023,
                    x * 0.032 + Z * 0.035,
                    x * 0.032 - Z * 0.035,
                    z * 0.009,
                    black,
                    4,
                )
                for i in range(1 + j % 4):
                    c = k + z * 0.011 - Z * 0.021 + x * 0.011 * (i - 0.5 * (j % 4))
                    p.bar(c - Z * 0.019, c + Z * 0.013, 0.0035, chalk)
        p.done()
    for heavy in (False, True):
        p = Mount("stylus" if heavy else "loop", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.082,
            0.109 if heavy else 0.073,
            0.671,
            s,
            black,
            pewter,
        )
        if heavy:
            for j in (-1, 0, 1):
                k = c + x * 0.028 * j + z * 0.013
                p.bar(k - y * 0.059, k + y * 0.052, 0.015, bone)
                p.bar(k + y * 0.052, k + y * (0.077 + 0.012 * j), 0.0097, chalk)
                for i in (-1, 1):
                    p.ring(k + y * i * 0.041, x * 0.016, z * 0.016, 0.003, brass, 13)
        else:
            p.bar(c - x * 0.049, c + x * 0.049, 0.007, pewter)
            for j in range(4):
                k = c + x * 0.024 * (j - 1.5) + z * 0.006
                p.ring(k + y * 0.014, x * 0.011, y * 0.024, 0.0031, bone, 16)
                p.bead(k - y * 0.01, 0.006, brass)
        p.done()
finish("aven-gear.glb")
