"""Run Blender -b -t 1 -P this_file -- sister-orra.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("e054705c032944f0303826a93088e81e7984178f79a1376bdbbc09dcef9fbd8c")
coal = material("Choir black", (0.016, 0.011, 0.021), 0.376, 0.398)
iron = material("Chancel rail", (0.061, 0.056, 0.066), 0.659, 0.313)
pewter = material("Battered pewter", (0.377, 0.366, 0.326), 0.707, 0.267)
gold = material("Faded gilt", (0.528, 0.302, 0.109), 0.693, 0.342)
bone = material("Stopped ivory", (0.632, 0.531, 0.371), 0.191, 0.392)
red = material("Bellows", (0.297, 0.014, 0.023), 0.129, 0.386)
fold = material("Shadowed pleats", (0.081, 0.003, 0.011))
void = material("Hollow", (0.002, 0.002, 0.003))


def pipe(p, c, x, y, z, r, h):
    # Open pipe with rolled lip, a slit above the foot and a dark bore.
    def tube(u, v):
        w, t = section(
            v,
            [
                (0.14, 0),
                (0.89, 0.188),
                (1, 0.216),
                (1, 0.974),
                (1.14, 1),
                (0.734, 1),
                (0.677, 0.821),
                (0.001, 0.804),
            ],
        )
        return c + z * t * h + w * r * (x * cos(tau * u) + y * sin(tau * u))

    p.grid(tube, 12, 14, lambda u, v: void if v >= 0.716 else pewter)
    for t in (0.227, 0.917):
        p.ring(c + z * t * h, x * r, y * r, 0.161 * r, gold, 13)
    p.gem(
        c + z * 0.317 * h + y * r, x * r * 0.672, z * r * 0.372, y * 0.093 * r, void, 6
    )


def arch(p, c, x, y, z, w):
    def shape(t):
        d, h = section(
            t,
            [
                (-1, -1),
                (-1, 0.32),
                (-0.89, 0.674),
                (-0.641, 1.07),
                (0, 1.7),
                (0.641, 1.07),
                (0.89, 0.674),
                (1, 0.32),
                (1, -1),
            ],
        )
        return c + x * d * w + y * h * w

    p.line(shape, 0.113 * w, gold, 20, z)
    p.bar(shape(0), shape(1), 0.147 * w, iron)
    p.ring(c + y * w * 0.681, x * w * 0.342, y * w * 0.342, 0.07 * w, bone, 17)
    for j in (-1, 1):
        h = c + x * w * 0.394 * j
        p.bar(h - y * w, h + y * w * 0.35, 0.086 * w, pewter)


# The mask leans to her right, leaving a gap behind the brow.
# Follow the fabric back diagonally so the band cradles the hood.
c = joint("Head") - 0.034 * X + 0.021 * F + 0.123 * Z
p = Mount("breath", "Head")


def pleat(u, v):
    a = tau * u
    r = 0.0038 * cos(33 * a) + 0.007 * sin(pi * v)
    return (
        c
        + (X * (0.095 + r) * sin(a) + F * (0.171 + r) * cos(a)) * (1 - 0.303 * v)
        + Z * (0.052 * (v - 0.3) + 0.009 * cos(a))
        - 0.009 * X * v
    )


p.grid(pleat, 132, 9, lambda u, v: red if cos(u * tau * 33) > 0.0 else fold)
for v in (0.013, 0.992):
    p.rim(lambda t: pleat(t, v), 0.0031, gold, 106)
for sign in (-1, 1):
    q = pleat(0.192 * sign, 0.238)
    p.gem(q, X * 0.013, F * 0.02, Z * 0.026, bone)
    for k in range(4):
        a = q + X * sign * 0.004 * k

        def tab(u, t):
            return (
                a
                + F * 0.008 * (u - 0.5)
                + X * sign * (0.033 * t + 0.006 * sin(t * 8 + k))
                - Z * t * (0.193 - 0.027 * k)
            )

        p.grid(tab, 3, 13, fold if k % 2 == 0 else red, False)
        p.line(lambda t: tab(0.5, t), 0.0016, gold, 13, F)
        p.bead(tab(0.5, 1), 0.0049, pewter)
p.done()
p = Mount("loft", "Head")
top = p.crown(
    c,
    X * 0.095,
    F * 0.172,
    0.069,
    iron,
    pewter,
    lambda u, v: (1 - 0.138 * v, v - 0.217 + 0.155 * cos(tau * u)),
)
for j in range(12):
    a = j * tau / 12
    normal = X * sin(a) + F * cos(a)
    side = Z.cross(normal)
    h = top(j / 12, 0.641) + normal * 0.007
    arch(p, h, side, Z, normal, 0.022)
    p.bead(h + Z * 0.041, 0.0053, bone)
p.done()
for sign in (-1, 1):
    a = "Arm." + str(sign)
    w = "Forearm." + str(sign)
    b, d = joint(w), joint("Hand." + str(sign))
    q = joint(a) + X * sign * 0.047 + F * 0.029 + Z * 0.013
    p = Mount("choral", a)
    top = p.plate(q, X * 0.129, F * 0.119, Z * 0.091, fold)
    p.rim(lambda t: top(t, 0.618), 0.003, gold)
    for j in range(11):
        h = top(j / 11, 0.517)
        normal = X * cos(j * tau / 11) + F * sin(j * tau / 11)
        x = Z.cross(normal)

        def ivory(u, v):
            return (
                h
                + x * 0.019 * (2 * u - 1) * (1 - 0.41 * v)
                + normal * (0.009 * v + 0.003 * cos(u * 6))
                + Z * (-v * (0.074 + 0.023 * (j % 2)) + 0.009 * v * abs(2 * u - 1))
            )

        p.grid(ivory, 6, 11, bone if j % 2 == 0 else coal, False)
        p.bead(h, 0.0064, gold)
        p.bar(ivory(0.073, 0.83), ivory(0.923, 0.83), 0.0021, red)
    p.done()
    p = Mount("pipes", a)
    top = p.plate(q, X * 0.137, F * 0.124, Z * 0.102, coal)
    for v in (0.446, 0.67):
        p.rim(lambda t: top(t, v), 0.0049, gold)
    for j in range(7):
        t = 0.25 + sign * (j - 3) / 15
        normal = X * cos(tau * t) + F * sin(tau * t)
        x = Z.cross(normal)
        h = top(t, 0.603) + normal * 0.011 - Z * 0.043
        pipe(p, h, x, normal, Z, 0.0167, 0.092 + 0.016 * j)
    p.done()
    p = Mount("reeds", w)
    h, x, y, z = p.sleeve(b, d, 0.035, 0.069, 0.711, sign, red, gold)
    for i in (-1, 0, 1):
        q = h + x * i * 0.012
        p.bar(q - y * 0.021, q + y * 0.021, 0.0031, bone)
    p.done()
    p = Mount("wind", w)
    h, x, y, z = p.sleeve(b, d, 0.038, 0.103, 0.676, sign, coal, pewter)
    p.gem(h, x * 0.031, y * 0.042, z * 0.014, fold, 7)
    arch(p, h + z * 0.015, x, y, z, 0.021)
    p.done()
finish("orra-gear.glb")
