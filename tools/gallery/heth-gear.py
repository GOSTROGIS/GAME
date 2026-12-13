"""Run Blender -b -t 1 -P this_file -- heth-ninefingers.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("ac482d42393cec8a88507113739b44d18fb8270a3d0ba52b2fca1313c3e66791")
red = material("Choir thread", (0.356, 0.023, 0.016))
gold = material("Beaten gold", (0.657, 0.372, 0.124), 0.8, 0.268)
brass = material("Pinion", (0.264, 0.128, 0.049), 0.585, 0.381)
black = material("Oiled oak", (0.046, 0.016, 0.012))
ivory = material("Ivory shuttle", (0.613, 0.462, 0.273))
blue = material("Dyed indigo", (0.039, 0.043, 0.081))


def spool(p, c, x, y, z, r, color):
    def shape(u, v):
        k, h = section(
            v,
            [
                (0.01, -1),
                (0.618, -1),
                (0.618, -0.772),
                (0.467, -0.764),
                (0.454, 0.76),
                (0.618, 0.769),
                (0.618, 1),
                (0.012, 1),
            ],
        )
        return c + r * (z * h + k * (x * cos(tau * u) + y * sin(tau * u)))

    p.grid(shape, 13, 14, lambda u, v: black if v < 0.42 or v > 0.593 else color)
    for sign in (-1, 1):
        p.ring(
            c + z * r * 0.908 * sign, x * 0.609 * r, y * 0.609 * r, r * 0.093, gold, 14
        )
    p.line(
        lambda t: c
        + z * r * (t - 0.5) * 1.492
        + r * 0.452 * (x * cos(t * 6 * tau) + y * sin(t * 6 * tau)),
        r * 0.116,
        color,
        59,
        z,
    )


def tuft(p, c, r):
    p.bead(c, r * 0.194, gold)
    for i in range(10):
        x = X * cos(i * tau / 10) + F * sin(i * tau / 10)
        p.line(
            lambda t: c
            - Z * r * t
            + x * (0.079 + 0.181 * t) * r
            + X * 0.063 * sin(t * 5) * r,
            lambda t: r * 0.067 * (1 - 0.818 * t),
            red if i % 3 else ivory,
            8,
            x,
        )


# Leave the grin, eye and trailing beard clear below the narrow band.
q = joint("Head") - X * 0.079 + Z * 0.067 + F * 0.07
tilt = (X * 0.928 + Z * 0.374).normalized()
up = (-X * 0.374 + Z * 0.928).normalized()
for heavy in (False, True):
    p = Mount("spindle" if heavy else "silk", "Head")
    band = p.crown(
        q,
        tilt * 0.086,
        F * 0.093,
        0.046,
        black if heavy else red,
        gold,
        lambda u, v: (1 - 0.064 * v, v - 0.483 + 0.1 * cos(u * tau)),
    )
    if heavy:
        for j in range(11):
            u = j / 11
            x = tilt * cos(tau * u) - F * sin(tau * u)
            y = F * cos(tau * u) + tilt * sin(tau * u)
            h = 0.063 + 0.025 * (1 + cos(u * tau * 3))
            c = band(u, 0.552)
            p.bar(c, c + up * h + y * 0.019, 0.008, brass)
            spool(
                p,
                c + up * 0.033 + y * 0.013,
                x,
                y,
                up - y * 0.125,
                0.022,
                red if j % 2 else ivory,
            )
            p.gem(c + up * h + y * 0.019, x * 0.016, y * 0.016, up * 0.033, gold, 6)
    else:
        for j in range(4):
            p.line(
                lambda t: band(t, 0.49 + 0.292 * sin(t * 13 * tau + j * pi * 0.5)),
                0.0032,
                ivory if j % 2 else blue,
                116,
            )
        for j in range(12):
            p.bead(band(j / 12, 0.5), 0.009, gold)
    p.done()

for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    c = "Hand." + str(s)
    q = joint(a) + s * X * 0.043 + F * 0.021 + Z * 0.038
    for heavy in (False, True):
        p = Mount("loom" if heavy else "tassel", a)
        shape = p.plate(q, X * s * 0.137, F * 0.142, Z * 0.09, black if heavy else blue)
        for v in (0.511, 0.648, 0.781):
            p.line(lambda t: shape(t, v), 0.004, gold, 42)
        if not heavy:
            for j in range(10):
                u = j / 10
                p.line(
                    lambda t: shape(u + t / 10, 0.697) - Z * 0.052 * sin(t * pi),
                    0.004,
                    ivory,
                    14,
                )
                tuft(p, shape(u, 0.718), 0.081 + 0.027 * (j % 2))
        else:
            # The weft passes alternately above and below each warp.
            x = (X * s - F).normalized()
            z = (X * s + F).normalized()
            y = (Z + z * 0.228).normalized()
            middle = q + Z * 0.113
            for sign in (-1, 1):
                p.bar(
                    middle + x * sign * 0.084 - y * 0.111,
                    middle + x * sign * 0.084 + y * 0.101,
                    0.012,
                    brass,
                )
                p.bar(
                    middle - x * 0.098 + y * 0.084 * sign,
                    middle + x * 0.098 + y * 0.084 * sign,
                    0.014,
                    brass,
                )
                p.bead(middle + x * 0.084 * sign + y * 0.102, 0.017, gold)
            for i in range(-4, 5):
                pos = middle + x * 0.016 * i
                p.bar(pos - y * 0.088, pos + y * 0.088, 0.004, ivory)
                p.line(
                    lambda t: middle
                    + y * 0.013 * i
                    + x * 0.144 * (t - 0.5)
                    + z * 0.0065 * cos((9 * t - 4.5 + i) * pi),
                    0.0056,
                    red,
                    28,
                    x,
                )
            p.gem(middle + z * 0.008, x * 0.071, y * 0.016, z * 0.012, gold, 4)
        p.done()
    for heavy in (False, True):
        p = Mount("spool" if heavy else "thimble", b)
        at, x, y, z = p.sleeve(
            joint(b),
            joint(c),
            0.061,
            0.086 if heavy else 0.05,
            0.662,
            s,
            brass if heavy else red,
            gold,
        )
        if heavy:
            spool(p, at + z * 0.024, x, z, y, 0.049, red)
            p.bar(at - z * 0.006, at + z * 0.018, 0.011, black)
        else:
            p.plate(at, x * 0.024, y * 0.024, z * 0.033, brass)
            for j in range(6):
                p.bead(
                    at
                    + z * 0.022
                    + 0.015 * (x * cos(tau * j / 6) + y * sin(tau * j / 6)),
                    0.005,
                    gold,
                )
        p.done()
finish("heth-gear.glb")
