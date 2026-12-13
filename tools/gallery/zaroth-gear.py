"""Run Blender -b -t 1 -P this_file -- zaroth-the-gardener.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("55622cfed0eb7c7c6c57b759e08e1aaac9f636e08547049e92b2d6bfe2ed4f31")
iron = material("Orchard iron", (0.067, 0.047, 0.037), 0.758, 0.324)
gold = material("Gilt pollen", (0.599, 0.342, 0.089), 0.694, 0.241)
bronze = material("Oxidised bronze", (0.223, 0.118, 0.041), 0.614, 0.397)
red = material("Bitter blossom", (0.296, 0.028, 0.013))
sap = material("Root sap", (0.491, 0.106, 0.019), 0.333, 0.192)
chalk = material("Quarry stone", (0.301, 0.271, 0.243))
thorn = material("New thorn", (0.241, 0.157, 0.081))
moss = material("Crown leaf", (0.107, 0.117, 0.047))
black = material("Bark", (0.043, 0.024, 0.012))


def leaf(p, c, x, y, z, r, m):
    def form(u, v):
        h = 2 * u - 1
        return c + r * (
            x * (h * 0.287 * sin(v * pi) ** 0.61 + 0.116 * v * v)
            + y * v
            + z * (0.197 * sin(pi * v) - 0.094 * h * h)
        )

    p.grid(form, 6, 9, m, False)
    p.line(lambda t: form(0.5, t), r * 0.021, gold, 9, z)


def flower(p, c, x, y, z, r):
    for j in range(5):
        t = tau * j / 5
        d = x * cos(t) + y * sin(t)
        k = y * cos(t) - x * sin(t)
        leaf(p, c, k, d, z, r, red)
        p.bar(c, c + z * r * 0.359 + d * r * 0.253, 0.021 * r, gold)
        p.bead(c + z * r * 0.359 + d * r * 0.253, 0.059 * r, sap)
    p.gem(c + z * r * 0.174, x * 0.211 * r, y * 0.223 * r, z * 0.171 * r, gold, 6)


def fruit(p, c, x, y, z, r):
    def pear(u, v):
        h, w = section(
            v,
            [
                (-0.69, 0.011),
                (-0.746, 0.436),
                (-0.374, 0.738),
                (0.109, 0.633),
                (0.584, 0.366),
                (0.868, 0.158),
                (0.821, 0.001),
            ],
        )
        return c + r * (
            h * y
            + w
            * (0.937 + 0.063 * cos(5 * tau * u))
            * (x * cos(tau * u) + z * sin(tau * u))
        )

    p.grid(pear, 21, 14, iron)
    for j in range(5):
        p.line(lambda t: pear(j / 5, t), r * 0.033, bronze, 13, x)
    p.bar(c + y * 0.748 * r, c + y * 1.141 * r - x * r * 0.116, 0.067 * r, thorn)
    leaf(p, c + y * 0.931 * r, x, y * 0.416 + x * 0.911, z, 0.748 * r, moss)
    p.bead(c - y * 0.752 * r, 0.116 * r, sap)


def branch(p, c, x, y, z, r):
    def trunk(t):
        return c + r * (x * 0.132 * sin(6 * t) + y * t + z * 0.116 * sin(pi * t))

    p.line(trunk, lambda t: r * (0.089 - 0.073 * t), black, 18, z)
    for k in range(5):
        s = 1 if k % 2 else -1
        root = trunk(0.166 + k * 0.144)
        end = root + r * (x * s * (0.571 - k * 0.069) + y * 0.258)
        p.bar(root, end, r * 0.039, bronze)
        leaf(p, end, x, y * 0.582 + x * s * 0.749, z, r * 0.27, moss)
        fruit(p, end - y * r * 0.187, x, y, z, r * 0.163)
        a = root.lerp(end, 0.539)
        p.line(
            lambda t: a + y * t * r * 0.219,
            lambda t: r * 0.043 * (1 - t * 0.92),
            thorn,
            7,
            x,
        )


for heavy in (False, True):
    p = Mount("fruit" if heavy else "bloom", "Head")
    for s in (-1, 1):
        # Only the inner four horns are rigid to the skull.
        for dx, v, d in [(31, 69, 172), (95, 124, 158), (137, 81, 169)]:
            c = (X * (5 + s * dx) + F * d + Z * (1184 - v)) / 546
            p.ring(c, X * 0.018, F * 0.019, 0.0067, bronze, 17)
            p.bar(c, c + F * 0.031, 0.006, thorn)
            if heavy:
                fruit(p, c + F * 0.043 - Z * 0.028, X, Z, F, 0.041)
            else:
                flower(p, c + F * 0.029, X, Z, F, 0.052 if dx == 95 else 0.04)
    p.done()
for s in (-1, 1):
    a = "Arm." + str(s)
    b = "Forearm." + str(s)
    q = joint(a).lerp(joint(b), 0.361) + F * 0.143
    for heavy in (False, True):
        p = Mount("tree" if heavy else "twig", a)
        x = (X - F * s * 0.291).normalized()
        z = (F + X * s * 0.291).normalized()
        p.plate(q, x * 0.143, Z * 0.119, z * 0.068, black)
        for i in (-1, 1):
            p.ring(
                q + z * 0.032,
                x * (0.127 + i * 0.006),
                Z * (0.102 + i * 0.006),
                0.0053,
                bronze,
            )
        if heavy:
            branch(p, q - Z * 0.087 + z * 0.073, x, Z, z, 0.22)
            for i in (-1, 0, 1):
                p.gem(
                    q + x * 0.051 * i - Z * 0.097 + z * 0.051,
                    x * 0.048,
                    Z * 0.033,
                    z * 0.029,
                    chalk,
                    6,
                )
        else:
            for i in range(7):
                d = x * sin(tau * i / 7) + Z * cos(tau * i / 7)
                leaf(p, q + z * 0.06, d.cross(z), d, z, 0.121, moss)
            flower(p, q + z * 0.081, x, Z, z, 0.073)
        p.done()
    for heavy in (False, True):
        p = Mount("stone" if heavy else "seed", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.065,
            0.122 if heavy else 0.079,
            0.712,
            s,
            black,
            bronze,
        )
        if heavy:
            p.gem(c + z * 0.029, x * 0.056, y * 0.052, z * 0.037, chalk, 7)
            for j in (-1, 0, 1):
                p.line(
                    lambda t: c
                    + x * (j * 0.026 + 0.019 * sin(pi * 2 * t + j))
                    + y * 0.13 * (t - 0.5)
                    + z * 0.068 * sin(pi * t) ** 0.563,
                    0.0057,
                    thorn,
                    17,
                    x,
                )
        else:
            for j in (-1, 0, 1):
                k = c + x * j * 0.027 + z * 0.014
                p.gem(k, x * 0.014, y * 0.027, z * 0.019, sap, 6)
                p.ring(k, x * 0.015, y * 0.028, 0.003, gold, 12)
        p.done()
finish("zaroth-gear.glb")
