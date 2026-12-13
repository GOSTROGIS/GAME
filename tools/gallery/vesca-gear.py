"""Run Blender -b -t 1 -P this_file -- vesca-shortcloth.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("9808915d096b40ae30ed10f8b174e994c25fdd69789a5a3fc69912692bd24b38")
silk = material("Old linen", (0.497, 0.394, 0.297))
iron = material("Close iron", (0.067, 0.059, 0.052), 0.776, 0.332)
gold = material("Tarnished thread", (0.341, 0.205, 0.092), 0.663, 0.321)
jet = material("Carved jet", (0.014, 0.009, 0.013), 0.279, 0.16)
chalk = material("Tailor’s chalk", (0.623, 0.581, 0.45))
glass = material("Mourning glass", (0.117, 0.165, 0.177), 0.427, 0.143)
ash = material("Coffin lining", (0.064, 0.024, 0.029))
velvet = material("Black velvet", (0.019, 0.011, 0.021))


def rose(p, c, x, y, z, r):
    # Each petal turns over the tip of the previous one.
    for tier in range(2):
        for j in range(6):
            a = (j + 0.43 * tier) * tau / 6
            d = x * cos(a) + y * sin(a)
            t = y * cos(a) - x * sin(a)

            def petal(u, v):
                h = u * 2 - 1
                w = sin(pi * v) ** 0.619
                return c + r * (
                    (d * v + t * w * (0.467 * h + 0.269 * v)) * (1 - 0.31 * tier)
                    + z * (0.19 * tier + 0.218 * w + 0.113 * v - 0.091 * w * h * h)
                )

            p.grid(petal, 6, 7, jet if tier else ash)
            p.line(lambda t: petal(0.949, t), r * 0.018, gold, 7, z)
    p.bead(c + z * r * 0.414, r * 0.227, chalk)
    p.ring(c + z * r * 0.429, x * r * 0.2, y * r * 0.2, 0.041 * r, gold, 14)


def winding(p, c, x, y, z, r):
    # An ivory spindle traps the last of the shroud under a brass lip.
    for k in (-1, 1):
        end = c + y * r * 0.788 * k
        p.plate(end, x * r * 0.613, z * r * 0.613, y * r * 0.178 * k, iron, 20)
        p.ring(end, x * r * 0.594, z * r * 0.594, r * 0.047, gold, 22)

    def twist(u, v):
        d = x * cos(u * tau) + z * sin(u * tau)
        return c + r * (
            d * (0.511 + 0.031 * cos(17 * pi * v + u * tau)) + y * (v - 0.5) * 1.59
        )

    p.grid(twist, 22, 25, silk)
    p.line(lambda t: twist(t * 9, t), 0.029 * r, chalk, 124, y)
    p.line(lambda t: twist(1 - t * 2, 0.2 + 0.579 * t), 0.033 * r, ash, 37, y)


for heavy in (False, True):
    p = Mount("hours" if heavy else "bobbin", "Halo")
    q = joint("Halo") - F * (136 / 540) + Z * (62 / 540)
    p.ring(q, X * 0.029, F * 0.033, 0.007, gold, 28)
    p.bar(q - Z * 0.048, q + Z * 0.043, 0.013, iron)
    c = q + Z * 0.093
    if heavy:

        def vial(u, v):
            w, h = section(
                v,
                [
                    (0.003, -0.073),
                    (0.04, -0.071),
                    (0.044, -0.049),
                    (0.033, -0.031),
                    (0.006, 0),
                    (0.033, 0.031),
                    (0.044, 0.049),
                    (0.04, 0.071),
                    (0.003, 0.073),
                ],
            )
            return c + Z * h + w * (X * cos(u * tau) + F * sin(u * tau))

        p.grid(vial, 19, 20, glass)
        for j in range(4):
            a = (j + 0.5) * tau / 4
            d = F * cos(a) + X * sin(a)
            p.bar(c + d * 0.053 - Z * 0.081, c + d * 0.053 + Z * 0.081, 0.004, gold)
        for k in (-1, 1):
            e = c + Z * 0.075 * k
            p.plate(e, X * 0.064, F * 0.064, Z * 0.014 * k, iron, 23)
            p.ring(e, X * 0.063, F * 0.063, 0.0046, gold, 23)
        p.gem(c - Z * 0.053, X * 0.039, F * 0.045, Z * 0.019, silk, 17)
        p.bead(c + Z * 0.094, 0.009, chalk)
    else:
        winding(p, c - Z * 0.03, F, X, Z, 0.067)
        for k in (-1, 1):
            p.line(
                lambda t: c
                + X * 0.064 * k * (1 - t)
                + F * 0.006
                - Z * (0.029 + 0.055 * t + 0.008 * sin(pi * t)),
                0.005,
                gold,
                13,
            )
    p.done()

for s in (-1, 1):
    a = "Knee." + str(s)
    b = "Forearm." + str(s)
    hand = "Hand." + str(s)
    z = (F + X * s * 0.203).normalized()
    x = (X * s - F * 0.203).normalized()
    q = joint(a) + F * 0.124 + X * s * 0.009 - Z * 0.027
    for heavy in (False, True):
        p = Mount("frame" if heavy else "roses", a)
        field = p.plate(
            q, x * 0.101, Z * 0.112, z * 0.042, velvet if heavy else ash, 41
        )
        p.line(lambda u: field(u, 0.592), 0.004, gold if heavy else silk, 41, z)
        if heavy:
            # The frames follow a coffin lid with a narrow foot.
            contour = [
                (-0.041, 0.083),
                (0.041, 0.083),
                (0.074, 0.051),
                (0.043, -0.086),
                (-0.043, -0.086),
                (-0.074, 0.051),
            ]
            for j, (w, h) in enumerate(contour):
                u, v = contour[j - 1]
                at = q + x * w + Z * h + z * 0.049
                p.bar(at, q + x * u + Z * v + z * 0.049, 0.007, gold)
                p.bar(at, at - z * 0.038, 0.004, iron)
                p.bead(at + z * 0.007, 0.006, chalk)
            for j in range(7):
                pos = q + z * 0.045 + Z * (0.047 - 0.016 * j)
                p.line(
                    lambda t: pos
                    + x * (t - 0.5) * (0.076 - 0.002 * j)
                    + Z * 0.003 * sin(tau * (t * 5 + j * 0.34)),
                    0.0017,
                    silk,
                    30,
                    z,
                )
            rose(p, q + z * 0.058 - Z * 0.067, x, Z, z, 0.031)
        else:
            for j in range(14):
                v = j / 14
                at = field(v, 0.514)
                p.line(
                    lambda t: field(v + 0.055 * t, 0.509 + 0.159 * sin(pi * t)),
                    0.003,
                    jet,
                    12,
                    z,
                )
                p.bead(at, 0.005, silk)
            rose(p, q + z * 0.041, x, Z, z, 0.085)
        p.done()
    for heavy in (False, True):
        p = Mount("measure" if heavy else "thread", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint(hand),
            0.127,
            0.093 if heavy else 0.066,
            0.787,
            s,
            velvet if heavy else ash,
            gold,
        )
        if heavy:
            for j in (-1, 1):
                at = c + y * 0.018 * j + z * 0.007
                p.gem(
                    at, x * 0.073 + y * 0.014, x * 0.073 - y * 0.014, z * 0.008, silk, 4
                )
                for i in range(9):
                    t = at + x * (i - 4) * 0.012 + z * 0.008
                    p.bar(
                        t - y * 0.009,
                        t + y * (0.008 if i % 2 == 0 else 0.003),
                        0.0013,
                        jet,
                    )
            p.bead(c + x * 0.049 + z * 0.014, 0.007, gold)
        else:
            winding(p, c + z * 0.013, x, y, z, 0.034)
        p.done()
finish("vesca-gear.glb")
