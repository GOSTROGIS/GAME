"""Run Blender -b -t 1 -P this_file -- bera-claymother.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("f020a940c50a3f11c1abfda131bd05946cebcf2f09d361f47d775469079bfc64")
clay = material("Fired red", (0.356, 0.086, 0.039))
blue = material("Deep glaze", (0.017, 0.124, 0.128), 0.14, 0.193)
cream = material("White slip", (0.684, 0.487, 0.278), 0.217, 0.386)
black = material("Char", (0.046, 0.019, 0.014))
gold = material("Gold repair", (0.627, 0.345, 0.072), 0.773, 0.299)
ochre = material("Ochre", (0.58, 0.217, 0.043), 0.155, 0.317)


def seal(p, c, x, y, z, r, m):
    p.gem(c, x * r, y * r, z * 0.39 * r, m, 12)
    p.ring(c + z * 0.39 * r, x * r * 0.744, y * r * 0.744, 0.075 * r, gold, 16)
    p.flare(c + z * 0.41 * r, x * r * 0.631, y * r * 0.631, z * 0.128 * r, cream, 6)


q = X * 0.004 + Z * 2.095 - F * 0.006
for heavy in (False, True):
    p = Mount("kiln" if heavy else "tile", "Head")
    if heavy:
        shape = p.crown(
            q,
            X * 0.16,
            F * 0.176,
            0.104,
            clay,
            black,
            lambda u, v: (1 - 0.106 * v, v - 0.36 + 0.078 * cos(tau * u * 12)),
        )
        for i in range(12):
            u = i / 12
            x = X * cos(tau * u) - F * sin(tau * u)
            y = F * cos(tau * u) + X * sin(tau * u)
            c = shape(u, 0.513)
            p.line(lambda t: shape(u - 0.042, t), 0.004, cream, 6)
            p.gem(c, x * 0.032, Z * 0.053, y * 0.016, blue, 4)
            seal(p, c + y * 0.016, x, Z, y, 0.021, ochre)
    else:
        for j in range(3):

            def rope(t):
                a = tau * t
                return (
                    q
                    + (X * 0.156 * sin(a) + F * 0.169 * cos(a))
                    * (1 + 0.036 * cos(19 * a + j * tau / 3))
                    + Z * (0.012 * sin(19 * a + j * tau / 3) - 0.014 * cos(a))
                )

            p.line(rope, 0.0089, [blue, cream, clay][j], 142)
        for j in range(8):
            a = tau * j / 8
            x = X * cos(a) - F * sin(a)
            y = F * cos(a) + X * sin(a)
            seal(p, rope(j / 8) + y * 0.005, x, Z, y, 0.034 if j == 0 else 0.022, clay)
    p.done()
for side in (-1, 1):
    a = "Arm." + str(side)
    b = "Forearm." + str(side)
    c = "Hand." + str(side)
    q = joint(a) + side * 0.044 * X + Z * 0.039 + F * 0.022
    for heavy in (False, True):
        p = Mount("shard" if heavy else "coil", a)
        shape = p.plate(
            q, X * side * 0.178, F * 0.162, Z * 0.121, clay if not heavy else blue, 48
        )
        if heavy:
            p.line(lambda t: shape(t, 0.745), 0.009, gold, 52)
            for i in range(12):
                u = i / 12
                x = side * X * cos(tau * u) + F * sin(tau * u)
                y = F * cos(tau * u) - side * X * sin(tau * u)
                # Alternate the lengths of the scallops below the shoulder.
                p.gem(
                    shape(u, 0.685) + x * 0.005,
                    y * 0.049,
                    Z * (0.056 + 0.019 * (i % 2)),
                    x * 0.022,
                    blue if i % 2 else ochre,
                    6,
                )
                seal(p, shape(u, 0.742) + x * 0.027, y, Z, x, 0.023, clay)
                p.line(
                    lambda t: shape(
                        u + 0.068 * t + 0.007 * sin(17 * t + i), 0.04 + 0.597 * t
                    ),
                    0.0039,
                    gold,
                    15,
                    y,
                )
        else:
            p.line(lambda t: shape(t * 6, 0.065 + 0.679 * t), 0.014, cream, 154)
            p.line(lambda t: shape(t * 6, 0.079 + 0.679 * t), 0.006, blue, 154)
            for j in range(9):
                u = j / 9
                p.bead(shape(u, 0.769), 0.017, ochre)
        p.done()
    for heavy in (False, True):
        p = Mount("stamp" if heavy else "slip", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.087,
            0.108 if heavy else 0.077,
            0.655,
            side,
            clay if heavy else cream,
            gold if heavy else blue,
        )
        if heavy:
            seal(p, at + z * 0.011, x, y, z, 0.053, blue)
        else:
            for i in range(-3, 4):
                p.gem(
                    at + x * 0.018 * i - z * 0.002 * i * i,
                    x * 0.011,
                    y * 0.029,
                    z * 0.012,
                    blue if i % 2 else ochre,
                    4,
                )
        p.done()
finish("bera-gear.glb")
