"""Run Blender -b -t 1 -P this_file -- kethran.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("0efaf4fa34fdf789468cb9645a37481754fdfc2c1f44ea33f66c6759a6c1f05d")
oak = material("Cart oak", (0.163, 0.071, 0.019))
tar = material("Tarred wood", (0.037, 0.017, 0.009))
wood = material("Elm spokes", (0.319, 0.145, 0.047))
brass = material("Cart brass", (0.433, 0.223, 0.073), 0.669, 0.306)
gold = material("Wheel hub", (0.581, 0.35, 0.117), 0.749, 0.216)
iron = material("Worn iron", (0.091, 0.076, 0.061), 0.637, 0.424)
linen = material("Trace hemp", (0.398, 0.248, 0.124))
wax = material("Discharge wax", (0.321, 0.043, 0.016), 0.183, 0.341)
dark = material("Black hollow", (0.009, 0.006, 0.004))
bone = material("Horn", (0.523, 0.419, 0.297))


def wheel(p, c, x, y, z, r, n):
    p.ring(c, x * r, y * r, 0.097 * r, oak, 36)
    p.ring(c, x * 1.091 * r, y * 1.091 * r, 0.048 * r, iron, 37)
    for j in range(n):
        a = tau * j / n
        d = x * cos(a) + y * sin(a)
        p.bar(c, c + d * r, 0.043 * r, wood)
        p.bead(c + d * r + z * 0.091 * r, 0.044 * r, gold)
    p.gem(c, x * 0.216 * r, y * 0.216 * r, z * 0.176 * r, brass, 11)
    p.gem(c + z * 0.194 * r, x * 0.109 * r, y * 0.109 * r, z * 0.058 * r, iron, 6)


def knocker(p, c, x, y, z, r):
    # The brass striker hangs from the mouth of a tiny driver.
    p.gem(c, x * r * 0.568, y * r * 0.909, z * r * 0.136, iron, 8)
    p.gem(
        c + y * r * 0.288 + z * r * 0.193,
        x * r * 0.394,
        y * r * 0.425,
        z * r * 0.281,
        brass,
        11,
    )
    for h in (-1, 1):
        p.line(
            lambda t: c
            + r
            * (
                x * h * (0.297 + 0.174 * sin(t * pi))
                + y * (0.519 + 0.488 * t)
                + z * 0.149
            ),
            lambda t: r * (0.119 - 0.113 * t),
            bone,
            11,
            z,
        )
        d = c + r * (x * h * 0.178 + y * 0.342 + z * 0.441)
        p.gem(d, x * r * 0.093, y * r * 0.055, z * r * 0.04, dark, 5)
        p.bar(
            d - x * r * 0.109 + y * r * 0.041,
            d + x * r * 0.115 + y * r * 0.103,
            0.035 * r,
            gold,
        )
    p.gem(
        c + y * 0.192 * r + z * 0.461 * r,
        x * 0.071 * r,
        y * 0.169 * r,
        z * 0.134 * r,
        gold,
        5,
    )
    p.bar(
        c - x * 0.148 * r + z * 0.353 * r + y * 0.017 * r,
        c + x * 0.148 * r + z * 0.353 * r + y * 0.017 * r,
        0.058 * r,
        dark,
    )
    p.ring(
        c - y * 0.326 * r + z * 0.372 * r,
        x * 0.36 * r,
        y * 0.393 * r,
        0.084 * r,
        gold,
        21,
    )
    p.bead(c - y * 0.691 * r + z * 0.227 * r, 0.134 * r, brass)


def gate(p, c, x, y, z, r):
    for h in range(-2, 3):
        w = c + x * h * 0.218 * r
        p.gem(
            w,
            (x * 0.139 + y * 0.813) * r,
            (x * 0.139 - y * 0.813) * r,
            z * 0.102 * r,
            oak if h % 2 else tar,
            4,
        )
    for h in (-1, 1):
        d = c + y * 0.528 * r * h + z * 0.109 * r
        p.bar(d - x * r * 0.601, d + x * r * 0.601, 0.061 * r, iron)
        for j in (-1, 1):
            p.bead(d + x * j * r * 0.449 + z * 0.053 * r, 0.047 * r, gold)
    knocker(p, c + z * r * 0.147, x, y, z, 0.543 * r)


for heavy in (False, True):
    p = Mount("gate" if heavy else "fare", "Yoke")
    for s in (-1, 1):
        # Suspend each door from its own brass ring beneath the shared beam.
        dx = (291 if s < 0 else 552) - 400
        ring = joint("Yoke") + (X * dx + F * 145 - Z * (150 + 0.00045 * dx * dx)) / 535
        p.ring(ring - Z * 0.037, X * 0.021 + F * 0.008, Z * 0.021, 0.0056, iron, 17)
        c = ring - Z * (0.137 if heavy else 0.113) + F * (0.142 if s < 0 else 0.127)
        bend = ring - Z * 0.058 + F * (0.117 if s < 0 else 0.092)
        p.line(
            lambda t: ring - Z * 0.04 + (bend - ring + Z * 0.04) * t, 0.011, brass, 6, X
        )
        p.bar(bend, c, 0.009, iron)
        p.ring(bend, X * 0.026, Z * 0.026, 0.005, gold, 17)
        if heavy:
            gate(p, c + F * 0.014, X, Z, F, 0.094)
        else:
            for j in (-1, 1):
                p.gem(
                    c + X * j * 0.018 - Z * 0.059,
                    (X * 0.021 + Z * 0.069),
                    (X * 0.021 - Z * 0.069),
                    F * 0.007,
                    linen,
                    4,
                )
            p.gem(c + F * 0.017, X * 0.047, Z * 0.049, F * 0.014, wax, 13)
            wheel(p, c + F * 0.032, X, Z, F, 0.031, 7)
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = joint(a).lerp(joint(b), 0.39) + F * 0.128
    for heavy in (False, True):
        p = Mount("spoke" if heavy else "wood", a)
        x = (X - F * s * 0.41).normalized()
        z = (F + X * s * 0.41).normalized()
        p.plate(c, x * 0.117, Z * 0.117, z * 0.056, tar)
        if heavy:
            wheel(p, c + z * 0.061, x, Z, z, 0.109, 11)
            for j in range(4):
                d = x * cos(tau * j / 4) + Z * sin(tau * j / 4)
                p.bar(c + d * 0.093, c + d * 0.093 + z * 0.065, 0.009, iron)
        else:
            for i in range(5):

                def arc(t):
                    a = (i + 0.04 + 0.92 * t) * tau / 5
                    return c + z * 0.041 + (x * cos(a) + Z * sin(a)) * 0.103

                p.line(arc, 0.021, oak if i % 2 else wood, 11, z)
                p.line(lambda t: arc(t) + z * 0.021, 0.0043, iron, 11, z)
                for u in (0.121, 0.88):
                    p.bead(arc(u) + z * 0.026, 0.0084, brass)
        p.done()
    for heavy in (False, True):
        p = Mount("knock" if heavy else "cord", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.061,
            0.117 if heavy else 0.064,
            0.769,
            s,
            tar,
            brass,
        )
        if heavy:
            knocker(p, c + z * 0.009, x, y, z, 0.063)
        else:
            for j in range(2):
                p.line(
                    lambda t: c
                    + x * 0.042 * sin(t * tau)
                    + y * 0.024 * sin(2 * t * tau)
                    + z * (0.007 + 0.004 * cos(tau * t) + j * 0.008),
                    0.0053,
                    linen,
                    35,
                    z,
                )
            p.bar(c - y * 0.026 + z * 0.018, c + y * 0.027 + z * 0.018, 0.006, oak)
        p.done()
finish("kethran-gear.glb")
