"""Run Blender -b -t 1 -P this_file -- nelle-latchford.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("8cb3ed72947c39cbfd7eeb4c0067609ecae967a8c9ca2b4a131806d6a506fc28")

rose = material("Fading rose", (0.361, 0.082, 0.056))
lace = material("Unbleached lace", (0.526, 0.375, 0.214))
enamel = material("Glazed bone china", (0.627, 0.539, 0.417), 0.116, 0.203)
brass = material("Kettle brass", (0.536, 0.281, 0.067), 0.729, 0.258)
stove = material("Soot", (0.037, 0.029, 0.021), 0.621, 0.367)
slip = material("Blue slip", (0.032, 0.115, 0.136), 0.17, 0.221)
copper = material("Wedding rings", (0.636, 0.19, 0.058), 0.673, 0.251)


def pot(p, c, x, y, z, r, kettle):
    def vessel(u, v):
        shape = (
            [
                (-0.741, 0.01),
                (-0.729, 0.531),
                (-0.253, 0.942),
                (0.131, 0.921),
                (0.46, 0.681),
                (0.501, 0.489),
                (0.634, 0.461),
                (0.704, 0.011),
            ]
            if kettle
            else [
                (-0.736, 0.017),
                (-0.694, 0.414),
                (-0.521, 0.443),
                (-0.113, 0.774),
                (0.582, 0.957),
                (0.57, 0.841),
                (-0.244, 0.589),
                (-0.372, 0.013),
            ]
        )
        h, w = section(v, shape)
        return c + r * (h * y + w * (x * cos(tau * u) + z * sin(tau * u)))

    p.grid(vessel, 19, 14, stove if kettle else enamel)
    if kettle:
        p.line(
            lambda t: c
            + r * (x * cos(pi * t) * 0.913 + y * (0.126 + 1.019 * sin(pi * t))),
            0.079 * r,
            brass,
            18,
            z,
        )
        p.bead(c + y * r * 0.766, r * 0.162, copper)
        p.line(
            lambda t: c + r * (x * (0.753 + 0.59 * t) + y * (t * t - 0.173)),
            lambda t: (0.309 - 0.183 * t) * r,
            stove,
            11,
            z,
        )
        p.ring(
            c + r * (x * 1.343 + y * 0.827),
            x * 0.122 * r,
            z * 0.122 * r,
            0.043 * r,
            copper,
        )
        for v in (0.368, 0.721):
            p.line(lambda t: vessel(t, v), 0.041 * r, brass, 17, y)
    else:
        p.ring(c + x * r * 0.921, x * 0.346 * r, y * 0.379 * r, 0.086 * r, enamel, 16)
        for v in (0.288, 0.567):
            p.line(lambda t: vessel(t, v), 0.043 * r, slip, 17, y)
        p.flare(c + z * 0.846 * r, x * 0.248 * r, y * 0.203 * r, z * 0.048 * r, rose, 5)
        p.bead(c + z * 0.892 * r, 0.116 * r, brass)


def tile(p, c, x, y, z, r):
    p.gem(c, (x + y) * r, (x - y) * r, z * 0.17 * r, stove, 4)
    p.gem(
        c + z * 0.123 * r,
        (x + y) * r * 0.852,
        (x - y) * r * 0.852,
        z * 0.083 * r,
        slip,
        4,
    )
    for j in range(4):
        d = x * sin(j * pi / 2) + y * cos(j * pi / 2)
        p.ring(
            c + z * r * 0.215 + d * r * 0.418,
            d * r * 0.33,
            d.cross(z) * r * 0.189,
            r * 0.047,
            enamel,
            13,
        )
    p.flare(c + z * 0.224 * r, x * 0.391 * r, y * 0.391 * r, z * 0.123 * r, copper, 5)


for s in (-1, 1):
    a = "Ear." + str(s)
    # Seat each loop around the lower third, below the moving ear tip.
    root = joint(a)
    radius = (
        X * (-9 if s < 0 else 41)
        + Z * (43 if s < 0 else 53)
        + Y * (16 if s < 0 else 26)
    ) / 548
    q = root + radius * 0.81
    along = radius.normalized()
    across = F.cross(along).normalized()
    front = along.cross(across)
    width = 0.033 if s < 0 else 0.028
    for heavy in (False, True):
        p = Mount("ring" if heavy else "ribbon", a)
        for j in (-1, 1):
            p.ring(
                q + along * j * 0.007,
                across * width,
                front * 0.016,
                0.0073,
                brass if heavy else rose,
                25,
            )
        at = q + front * 0.017
        if heavy:
            for j in (-1, 1):
                p.ring(
                    at + X * j * 0.015 - Z * 0.026 + F * 0.002 * j,
                    (X - F * j * 0.47) * 0.027,
                    Z * 0.028,
                    0.0066,
                    copper if j < 0 else brass,
                    23,
                )
            p.gem(at + F * 0.011, X * 0.013, Z * 0.017, F * 0.009, enamel, 6)
        else:
            for j in (-1, 1):

                def bow(u, v):
                    return (
                        at
                        + X * j * (0.058 * sin(pi * u) ** 0.796)
                        + Z
                        * (
                            0.017 * sin(tau * u)
                            + 0.019 * (v - 0.5)
                            + 0.025 * sin(pi * u)
                        )
                        + F * (0.018 * cos(pi * u))
                    )

                p.grid(bow, 17, 4, rose, False)
                for i in (0.11, 0.881):
                    p.line(lambda t: bow(t, i), 0.0019, lace, 18, F)

                def ribbon(u, v):
                    return (
                        at
                        + X * j * (0.064 * v + 0.027 * (u - 0.5))
                        + F * (0.016 * sin(7 * v) + 0.047 * v)
                        + Z * (-0.133 * v + u * 0.013)
                    )

                p.grid(ribbon, 4, 13, rose, False)
                p.line(lambda t: ribbon(0.921, t), 0.0021, lace, 16, F)
            p.bead(at + F * 0.011, 0.018, brass)
        p.done()
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.027 + Z * 0.016
    for heavy in (False, True):
        p = Mount("stove" if heavy else "cup", a)
        cap = p.plate(
            q, X * s * 0.114 - Z * 0.023, F * 0.122, Z * 0.071, stove if heavy else rose
        )
        for v in (0.688, 0.776):
            p.ring(
                q + Z * 0.013,
                (X * s * 0.107 - Z * 0.021) * v,
                F * 0.114 * v,
                0.008,
                rose,
            )
        for v in (0.419, 0.582):
            p.line(lambda t: cap(t, v), 0.005, brass, 33)
        for i in range(8):
            t = i / 8
            x = F * cos(tau * t) - X * s * sin(tau * t)
            z = F * sin(tau * t) + X * s * cos(tau * t)
            at = cap(t, 0.581)
            if heavy:
                tile(p, at + z * 0.003 - Z * 0.042, x, Z, z, 0.054)
            else:
                k = at + z * 0.019
                p.bar(at, k, 0.011, brass)
                pot(p, k, x, Z, z, 0.034, False)
        p.done()
    for heavy in (False, True):
        p = Mount("kettle" if heavy else "lace", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.065,
            0.091 if heavy else 0.067,
            0.716,
            s,
            rose,
            brass if heavy else lace,
        )
        if heavy:
            pot(p, c + z * 0.036, x, y, z, 0.041, True)
        else:
            for j in range(-2, 3):
                k = c + x * j * 0.019 + z * (0.007 - 0.002 * j * j)
                p.ring(k, x * 0.01, y * 0.026, 0.0032, lace, 17)
                p.bead(k + y * 0.016, 0.0056, brass)
        p.done()
finish("nelle-gear.glb", 12)
