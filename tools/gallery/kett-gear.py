"""Run Blender -b -t 1 -P this_file -- kett-sable.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("963a07263cb530c2f42a250527b3a393299bd03e60328fb347f1fdb205423be4")
flax = material("Knot cord", (0.415, 0.236, 0.088))
ink = material("Fired oak", (0.066, 0.035, 0.018))
clay = material("Tally clay", (0.352, 0.089, 0.03))
ochre = material("Timer sand", (0.583, 0.331, 0.091))
brass = material("Postal brass", (0.481, 0.321, 0.113), 0.772, 0.331)
slate = material("Waxed hood", (0.034, 0.045, 0.074))
hide = material("Courier leather", (0.13, 0.063, 0.035))
glass = material("Dusk glass", (0.13, 0.228, 0.228), 0.45, 0.172)


def timer(p, c, x, y, z, r):
    for sign in (-1, 1):
        p.plate(
            c + y * r * sign, x * r * 0.61, z * r * 0.61, y * r * 0.202 * sign, ink, 14
        )
        p.ring(c + y * r * sign, x * r * 0.576, z * r * 0.576, r * 0.055, brass, 16)
        p.gem(
            c + y * r * 0.472 * sign,
            x * r * 0.39,
            y * r * 0.415,
            z * r * 0.406,
            glass,
            9,
        )
        p.gem(
            c + y * r * 0.729 * sign + z * r * 0.301,
            x * r * 0.249,
            y * r * 0.113,
            z * r * 0.126,
            ochre,
            7,
        )
        p.bar(
            c + x * r * 0.527 * sign + y * r,
            c + x * r * 0.527 * sign - y * r,
            r * 0.062,
            brass,
        )
    p.bar(c + y * r * 0.312, c - y * r * 0.331, r * 0.11, brass)


def knot(p, c, x, y, z, r):
    p.ring(c, x * r, y * r * 0.641, r * 0.203, flax, 14)
    p.ring(c + x * r * 0.172, y * r * 0.954, z * r * 0.478, r * 0.225, ink, 14)
    p.bead(c + z * r * 0.538, r * 0.359, clay)


q = X * 0.011 + Z * 2.05 + F * 0.037
for heavy in (False, True):
    p = Mount("timer" if heavy else "cord", "Head")
    if heavy:
        loop = p.crown(
            q,
            X * 0.148,
            F * 0.158,
            0.067,
            hide,
            brass,
            lambda u, v: (1 - 0.09 * v, v - 0.474 + 0.061 * sin(u * tau * 4)),
        )
        timer(p, loop(0, 0.55) + F * 0.014, X, Z, F, 0.049)
        for i in range(1, 16):
            p.bead(loop(i / 16, 0.51), 0.009, brass)
    else:
        for j in (-1, 1):

            def wrap(t):
                d = F * 0.155 * cos(tau * t) + X * 0.141 * sin(tau * t)
                return (
                    q
                    + d * (1 + 0.034 * sin(tau * t * 15) * j)
                    + Z * (0.008 * j * cos(tau * t * 15) - 0.022 * cos(tau * t))
                )

            p.line(wrap, 0.007, ink if j < 0 else flax, 143)
        for j in range(6):
            a = j * tau / 6
            knot(
                p,
                wrap(j / 6),
                X * cos(a) - F * sin(a),
                Z,
                F * cos(a) + X * sin(a),
                0.019,
            )
    p.done()

for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * 0.047 * s + Z * 0.067
    for heavy in (False, True):
        p = Mount("pouch" if heavy else "fold", a)
        plate = p.plate(
            q, X * s * 0.167, F * 0.166, Z * 0.094, hide if heavy else slate
        )
        p.line(lambda t: plate(t, 0.768), 0.004, brass, 48)
        for i in range(9):
            u = (i - 4) / 11
            x = X * s * cos(tau * u) + F * sin(tau * u)
            y = F * cos(tau * u) - X * s * sin(tau * u)
            at = plate(u, 0.657)
            if heavy:
                p.gem(
                    at + x * 0.014 - Z * 0.022,
                    (Z + y).normalized() * 0.061,
                    (Z - y).normalized() * 0.061,
                    x * 0.022,
                    ink,
                    4,
                )
                p.gem(
                    at + x * 0.024 - Z * 0.017,
                    (Z + y).normalized() * 0.054,
                    (Z - y).normalized() * 0.054,
                    x * 0.019,
                    clay,
                    4,
                )
                p.bar(
                    at + x * 0.046 + Z * 0.027, at + x * 0.046 - Z * 0.071, 0.004, flax
                )
                p.bead(at + x * 0.048 - Z * 0.017, 0.012, brass)
            else:

                def fold(t, v):
                    u0 = u + t / 11
                    return (
                        plate(u0, 0.639)
                        + x * 0.028 * sin(pi * t) * (1 - 0.546 * v)
                        - Z * (0.061 + 0.016 * sin(pi * t)) * v
                    )

                p.grid(fold, 10, 4, slate if i % 2 else ink)
                p.line(lambda t: fold(t, 1), 0.003, flax, 12, x)
                p.bead(at, 0.012, brass)
        p.done()
    for heavy in (False, True):
        p = Mount("seal" if heavy else "tally", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.083,
            0.096 if heavy else 0.059,
            0.692,
            s,
            hide if heavy else ink,
            brass,
        )
        if heavy:
            p.gem(at, (x + y) * 0.033, (x - y) * 0.033, z * 0.024, clay, 4)
            p.ring(at + z * 0.023, x * 0.013, y * 0.013, 0.003, ink, 16)
            p.bead(at + z * 0.021, 0.009, brass)
        else:
            for i in (-1, 0, 1):
                knot(p, at + x * 0.028 * i, x, y, z, 0.013)
        p.done()
finish("kett-gear.glb")
