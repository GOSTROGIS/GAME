"""Run Blender -b -t 1 -P this_file -- the-lord-of-the-minute.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("99432002ff09d46fd37dabd952ea163c0c74b7ba4b1e27d7ac457db079c76e51")
gold = material("Fiftieth year gold", (0.547, 0.289, 0.079), 0.752, 0.292)
iron = material("Dial iron", (0.061, 0.043, 0.028), 0.711, 0.379)
night = material("Black plumage", (0.014, 0.011, 0.021), 0.412, 0.249)
blue = material("Blue plumage", (0.027, 0.067, 0.104), 0.481, 0.288)
chalk = material("Sun bone", (0.618, 0.551, 0.414))
red = material("Last dusk", (0.291, 0.027, 0.011))
balm = material("Dark sealing wax", (0.059, 0.012, 0.006))
silver = material("Old spring", (0.307, 0.334, 0.347), 0.719, 0.268)


def wing(p, c, x, y, z, r, tone):
    # Flight feathers, each vane swept back from a stiff quill.
    def surface(u, v):
        h = 2 * u - 1
        b = (1 - 0.19 * h) * sin(v * pi) ** 0.663
        notch = 0.209 * max(0, cos(37 * v + 4 * h)) ** 5 * 0.728
        return c + r * (
            x * (h * 0.238 * b * (1 - notch) - 0.161 * v * v)
            + y * v
            + z * (0.121 * sin(pi * v) - 0.039 * h * h * b)
        )

    p.grid(surface, 8, 19, tone, False)
    p.line(lambda t: surface(0.5, t) + z * 0.013 * r, 0.014 * r, silver, 13, z)
    for j in range(4):
        for h in (0, 1):
            p.line(
                lambda t: surface(0.5 + (h - 0.5) * t, 0.18 + 0.151 * j + 0.143 * t)
                + z * 0.011 * r,
                0.007 * r,
                iron,
                6,
                z,
            )


def swallow(p, c, x, y, z, r):
    p.gem(c, x * 0.196 * r, y * 0.477 * r, z * 0.212 * r, night, 13)
    p.gem(c + z * 0.088 * r, x * 0.174 * r, y * 0.39 * r, z * 0.159 * r, chalk, 11)
    p.bead(c + y * r * 0.427, 0.216 * r, night)
    p.gem(c + y * r * 0.631, x * 0.117 * r, z * 0.093 * r, y * 0.211 * r, gold, 5)
    for s in (-1, 1):
        p.bead(c + r * (x * s * 0.143 + y * 0.473 + z * 0.151), r * 0.034, red)
        d = (x * s * 0.317 - y).normalized()
        p.gem(c + d * r * 0.614, x * r * 0.105, z * r * 0.064, d * r * 0.417, blue, 6)
        for j in range(3):
            t = (x * s + y * (0.54 - 0.312 * j)).normalized()
            wing(
                p,
                c + x * s * r * 0.106 + y * r * 0.164,
                t.cross(z),
                t,
                z,
                r * (0.981 - 0.11 * j),
                blue if j == 0 else night,
            )


def cage(p, c, r):
    p.plate(c - Z * 0.54 * r, X * 0.524 * r, F * 0.524 * r, Z * 0.112 * r, iron, 22)
    for j in range(11):
        d = X * cos(tau * j / 11) + F * sin(tau * j / 11)
        p.line(
            lambda t: c
            + r
            * (d * 0.489 * cos(0.5 * pi * max(0, t * 2 - 1)) + Z * (1.09 * t - 0.55)),
            r * 0.024,
            gold,
            12,
            d.cross(Z),
        )
    for h in (-0.519, -0.422, 0.039, 0.188):
        p.ring(
            c + Z * h * r,
            X * 0.491 * r,
            F * 0.491 * r,
            r * 0.033,
            iron if h > 0 else gold,
            18,
        )
    p.bead(c + Z * 0.537 * r, 0.113 * r, gold)
    p.ring(c + Z * 0.718 * r, X * 0.123 * r, Z * 0.148 * r, 0.041 * r, gold, 13)
    p.bar(
        c - X * 0.479 * r - Z * 0.172 * r,
        c + X * 0.479 * r - Z * 0.172 * r,
        0.031 * r,
        iron,
    )
    p.bead(c - Z * 0.009 * r, 0.177 * r, night)
    p.bead(c + Z * 0.132 * r - X * 0.049 * r, 0.127 * r, blue)
    p.gem(
        c + Z * 0.113 * r - X * 0.137 * r,
        X * 0.14 * r,
        F * 0.053 * r,
        Z * 0.049 * r,
        chalk,
        5,
    )


def watch(p, c, x, y, z, r):
    p.gem(c, x * r, y * r, z * r * 0.153, gold, 22)
    p.gem(c + z * 0.117 * r, x * 0.876 * r, y * 0.876 * r, z * r * 0.11, night, 24)
    for j in range(12):
        t = tau * j / 12
        d = x * cos(t) + y * sin(t)
        p.bar(
            c + d * 0.753 * r + z * 0.233 * r,
            c + d * r * 0.853 + z * 0.233 * r,
            0.034 * r,
            chalk,
        )
    p.bar(
        c + x * 0.584 * r + z * 0.262 * r,
        c - x * 0.081 * r + z * 0.262 * r,
        0.047 * r,
        red,
    )
    p.bar(c + z * 0.261 * r, c + y * 0.713 * r + z * 0.261 * r, 0.029 * r, gold)
    p.bead(c + z * 0.278 * r, 0.099 * r, gold)
    p.ring(c + y * r * 1.159, x * 0.215 * r, y * 0.192 * r, 0.054 * r, gold, 15)


q = joint("Dial")
for heavy in (False, True):
    p = Mount("cage" if heavy else "noon", "Dial")
    for j in ((-1, 0, 1) if heavy else range(12)):
        t = tau * j / 12
        d = X * sin(t) + Z * cos(t)
        x = X * cos(t) - Z * sin(t)
        c = q + X * (214 / 540) * sin(t) + Z * (183 / 540) * cos(t) + d * 0.047
        p.gem(c, x * 0.025, F * 0.021, d * 0.021, iron)
        if heavy:
            at = c + Z * 0.081
            cage(p, at, 0.113)
            p.bar(c, at - Z * 0.058, 0.014, gold)
        else:
            p.flare(
                c + d * 0.042,
                x * 0.036,
                F * 0.027,
                d * (0.086 if not j % 3 else 0.052),
                gold,
                5,
            )
            p.gem(c + d * 0.041 + F * 0.021, x * 0.017, d * 0.027, F * 0.013, red, 4)
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    for heavy in (False, True):
        p = Mount("bird" if heavy else "feather", a)
        q = joint(a) + X * 0.047 * s + F * 0.119
        p.plate(q, X * 0.121, Z * 0.098, F * 0.047, iron)
        for j in (-1, 1):
            p.ring(
                q + F * 0.022,
                X * (0.104 + j * 0.007),
                Z * (0.082 + j * 0.007),
                0.004,
                gold,
            )
        if heavy:
            swallow(p, q + F * 0.051, X, Z, F, 0.129)
        else:
            for j in range(6):
                d = (X * (0.219 * j - 0.47) - Z).normalized()
                wing(
                    p,
                    q + F * 0.043 + X * (j - 2.5) * 0.023,
                    d.cross(F),
                    d,
                    F,
                    0.151 + 0.034 * cos(j * 2.49),
                    blue if j % 2 else night,
                )
            p.gem(q + F * 0.071, X * 0.029, Z * 0.024, F * 0.013, gold, 7)
        p.done()
    for heavy in (False, True):
        p = Mount("clock" if heavy else "chain", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.057,
            0.096 if heavy else 0.056,
            0.717,
            s,
            balm,
            gold,
        )
        if heavy:
            watch(p, c + z * 0.011, x, y, z, 0.051)
        else:
            for j in range(9):
                t = (j - 4) * 0.213
                d = z * cos(t) + x * sin(t)
                u = x * cos(t) - z * sin(t)
                p.ring(
                    c - z * 0.054 + d * 0.063 + y * 0.009 * sin(j * 1.511),
                    u * 0.014,
                    (y + d * (j % 2)) * 0.01,
                    0.003,
                    gold if j % 2 else silver,
                    11,
                )
        p.done()
finish("minute-gear.glb")
