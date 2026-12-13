"""Run Blender -b -t 1 -P this_file -- nima-reed.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("0df07e4d173ddc67ca612a3d99be7c42749526f20384eb1711af460388cce8a5")
thread = material("Lake blue", (0.016, 0.079, 0.09))
straw = material("Wick rush", (0.43, 0.259, 0.078))
birch = material("Split reed", (0.592, 0.391, 0.174))
glass = material("Voice glass", (0.043, 0.218, 0.224), 0.42, 0.143)
pearl = material("Noon clouds", (0.648, 0.605, 0.474))
bark = material("Black willow", (0.082, 0.041, 0.022))
gilt = material("Wren gold", (0.572, 0.281, 0.059), 0.815, 0.269)
red = material("Madder", (0.268, 0.036, 0.012))


def wren(p, c, x, y, z, r):
    p.gem(c, x * r * 0.56, y * r * 0.357, z * r * 0.33, straw, 11)
    p.gem(
        c + x * r * 0.405 + y * r * 0.318,
        x * r * 0.301,
        y * r * 0.292,
        z * r * 0.272,
        birch,
        10,
    )
    p.gem(
        c + x * r * 0.723 + y * r * 0.316,
        x * r * 0.26,
        y * r * 0.086,
        z * r * 0.083,
        gilt,
        5,
    )
    p.bead(c + x * r * 0.431 + y * r * 0.41 + z * r * 0.261, r * 0.074, bark)
    for k in range(4):
        v = (x - y * (0.42 + 0.274 * k)).normalized()
        p.gem(
            c - v * r * (0.431 - 0.043 * k) + z * r * (0.19 + 0.061 * k),
            v * r * (0.617 - 0.043 * k),
            y * r * 0.123,
            z * r * 0.089,
            gilt if k == 0 else thread,
            6,
        )
    for k in range(3):
        v = (x + y * (0.54 + 0.239 * k)).normalized()
        p.gem(
            c - v * r * 0.577,
            x * r * 0.383,
            v * r * 0.137,
            z * r * 0.062,
            red if k == 1 else bark,
            6,
        )


def jar(p, c, x, y, z, r, closed):
    p.gem(c, x * r * 0.622, y * r * 0.796, z * r * 0.622, glass, 12)
    p.ring(c + y * r * 0.661, x * r * 0.357, z * r * 0.357, r * 0.111, gilt, 16)
    if closed:
        p.gem(c + y * r * 0.834, x * r * 0.314, z * r * 0.314, y * r * 0.21, bark, 9)
    for j in range(6):
        d = x * cos(j * tau / 6) + z * sin(j * tau / 6)
        p.line(
            lambda t: c
            + y * r * 0.801 * sin((t - 0.5) * pi * 0.672)
            + d * r * 0.64 * cos((t - 0.5) * pi * 0.672),
            0.052 * r,
            gilt,
            10,
            x,
        )
    p.ring(c - y * r * 0.66, x * r * 0.337, z * r * 0.337, 0.046 * r, gilt, 16)
    p.bead(c + z * r * 0.552 + y * r * 0.273, 0.117 * r, pearl)


def cord(p, c, x, y, z, r):
    for h in (-1, 1):
        p.line(
            lambda t: c
            + x * r * sin(t * tau) * 0.65
            + y * r * (0.79 * cos(t * tau) + 0.55 * h)
            + z * r * sin(t * tau * 2) * 0.201,
            0.128 * r,
            gilt if h > 0 else red,
            18,
            z,
        )
    p.bead(c + z * r * 0.063, r * 0.324, glass)


q = X * 0.004 + Z * 2.046 + F * 0.041
for heavy in (False, True):
    p = Mount("flight" if heavy else "twist", "Head")
    if heavy:
        arc = p.crown(
            q,
            X * 0.137,
            F * 0.151,
            0.061,
            thread,
            gilt,
            lambda u, v: (1 - 0.093 * v, v - 0.37 + 0.23 * sin(u * tau * 3)),
        )
        for j in range(14):
            u = j / 14
            p.gem(arc(u, 0.57), X * 0.009, F * 0.009, Z * 0.016, birch, 6)
        for h in (-1, 1):
            z = (F + X * 0.43 * h).normalized()
            x = (F * 0.43 - X * h).normalized()
            wren(p, arc(h * 0.072, 0.57) + z * 0.008, x, Z, z, 0.055)
        p.ring(arc(0, 0.62), X * 0.027, Z * 0.027, 0.004, gilt)
    else:
        for j, m in enumerate((straw, thread, red)):
            a = j * tau / 3

            def braid(t):
                d = X * 0.135 * sin(t * tau) + F * 0.149 * cos(t * tau)
                return (
                    q
                    + d * (1 + 0.047 * sin(t * tau * 11 + a))
                    + Z * (0.008 * cos(t * tau * 11 + a) - 0.011 * cos(t * tau * 2))
                )

            p.line(braid, 0.006, m, 132)
        for j in (-1, 1):
            cord(p, braid(0.083 * j), X, Z, F, 0.029)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + X * 0.066 * s + Z * 0.077
    for heavy in (False, True):
        p = Mount("roost" if heavy else "ribbon", a)
        pad = p.plate(
            q, X * s * 0.185, F * 0.184, Z * 0.091, bark if heavy else thread, 40
        )
        # The radial warps duck under alternate turns of the weft.
        for j in range(12):
            u = j / 12
            p.line(
                lambda t: pad(u, 0.05 + 0.455 * t)
                + Z * 0.003 * cos(6 * pi * t + j * pi),
                0.0028,
                birch,
                22,
                X,
            )
        for j in range(4):
            p.line(
                lambda t: pad(t, 0.05 + 0.455 * j / 3)
                - Z * 0.002 * cos(12 * pi * t + j * pi),
                0.003,
                gilt if heavy else red,
                56,
            )
        p.bead(pad(0, 0.0), 0.016, gilt)
        for v in (0.62, 0.684, 0.744):
            p.line(lambda t: pad(t, v), 0.004, gilt if heavy else straw, 48)
        for j in range(7):
            u = (j - 3) / 10
            z = X * s * cos(u * tau) + F * sin(u * tau)
            x = F * cos(u * tau) - X * s * sin(u * tau)
            at = pad(u, 0.672)
            if heavy:
                ring = at + z * 0.019 + Z * 0.011
                p.ring(ring, x * 0.052, Z * 0.065, 0.005, gilt, 26)
                p.bar(
                    ring - Z * 0.015 - x * 0.048,
                    ring - Z * 0.015 + x * 0.048,
                    0.004,
                    birch,
                )
                wren(p, ring + z * 0.007, x, Z, z, 0.045)
                p.bead(ring - Z * 0.064, 0.011, glass)
            else:
                for h in (-1, 1):

                    def ribbon(t, v):
                        return (
                            at
                            + x * (0.044 * (t - 0.5) + h * 0.021 + 0.008 * sin(v * tau))
                            - Z * v * (0.078 + 0.01 * sin(pi * t) + 0.015 * cos(j * pi))
                            + z
                            * (
                                0.004
                                + 0.024 * sin(pi * v * 0.75)
                                + 0.006 * cos(t * tau)
                            )
                        )

                    p.grid(
                        ribbon,
                        7,
                        10,
                        red if (j + h) % 3 == 0 else birch if h > 0 else straw,
                    )
                    p.line(lambda t: ribbon(t, 0.827), 0.003, thread, 10, z)
                p.bead(at + z * 0.006, 0.009, gilt)
        p.done()
    for heavy in (False, True):
        p = Mount("cage" if heavy else "knot", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.084,
            0.096 if heavy else 0.067,
            0.694,
            s,
            thread if heavy else bark,
            gilt,
        )
        if heavy:
            jar(p, at + z * 0.022, x, y, z, 0.055, s == 1)
            for h in (-1, 1):
                cord(p, at + x * 0.049 * h, x, y, z, 0.016)
        else:
            for j in (-1, 0, 1):
                cord(p, at + x * 0.026 * j, x, y, z, 0.019)
        p.done()
finish("nimar-gear.glb")
