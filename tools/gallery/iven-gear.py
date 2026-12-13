"""Run Blender -b -t 1 -P this_file -- brother-iven.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("5051a8a0bfae1c0454aae4d744475aa365f301c962b5f81b187b2975451201a9")

gold = material("Polished brass", (0.617, 0.318, 0.087), 0.781, 0.226)
iron = material("Grey scale", (0.079, 0.076, 0.077), 0.677, 0.418)
coal = material("Coal dust", (0.014, 0.012, 0.009))
wool = material("Faded ember", (0.178, 0.032, 0.019))
copper = material("Quench copper", (0.541, 0.169, 0.063), 0.712, 0.296)
steel = material("Clean steel", (0.359, 0.372, 0.387), 0.816, 0.193)
leather = material("Tallow leather", (0.078, 0.043, 0.026))

linen = material("Unbleached linen", (0.459, 0.377, 0.261))
gauze = material("Clean dressing", (0.698, 0.612, 0.497))
water = material("Wash water", (0.081, 0.14, 0.131), 0.226, 0.142)


def chime(p, c, x, y, z, r):
    def bell(u, v):
        h, w = section(
            v,
            [
                (0.67, 0.01),
                (0.517, 0.281),
                (0.203, 0.356),
                (-0.21, 0.406),
                (-0.542, 0.663),
                (-0.611, 0.621),
                (-0.452, 0.457),
                (0.079, 0.138),
            ],
        )
        return c + r * (h * y + w * (x * cos(tau * u) + z * sin(tau * u)))

    p.grid(bell, 17, 14, steel)
    for v in (0.315, 0.593):
        p.line(lambda t: bell(t, v), 0.046 * r, gold, 17, y)
    p.bar(c + y * r * 0.477, c - y * r * 0.633, 0.081 * r, coal)
    p.bead(c - y * r * 0.66, 0.132 * r, gold)
    p.ring(c + y * r * 0.749, x * 0.116 * r, y * 0.189 * r, 0.047 * r, iron, 11)


def roll(p, c, x, y, z, r):
    p.gem(c, x * 0.473 * r, y * 0.473 * r, z * 0.712 * r, linen, 14)
    for t in (-1, 1):
        p.line(
            lambda u: c
            + r
            * (
                z * t * 0.674
                + (x * cos(3 * tau * u) + y * sin(3 * tau * u)) * (0.12 + 0.286 * u)
            ),
            0.061 * r,
            gauze,
            43,
            z,
        )
        p.ring(
            c + z * t * 0.333 * r, x * 0.498 * r, y * 0.498 * r, 0.06 * r, leather, 17
        )
    p.bar(
        c + x * 0.47 * r - z * 0.333 * r,
        c + x * 0.47 * r + z * 0.333 * r,
        0.071 * r,
        gold,
    )


def basin(p, c, x, y, z, r):
    def shape(u, v):
        h, w = section(
            v,
            [
                (-0.613, 0.02),
                (-0.517, 0.598),
                (-0.321, 0.832),
                (0.168, 1),
                (0.166, 0.917),
                (-0.391, 0.587),
                (-0.478, 0.02),
            ],
        )
        return c + r * (y * h + w * (x * cos(tau * u) + z * sin(tau * u)))

    p.grid(shape, 19, 12, steel)
    p.line(lambda t: shape(t, 0.535), 0.057 * r, gold, 18, y)
    p.plate(c - y * 0.06 * r, x * 0.871 * r, z * 0.871 * r, y * 0.103 * r, water, 17)
    p.ring(c + y * 0.052 * r, x * 0.417 * r, z * 0.417 * r, 0.023 * r, gauze, 19)


q = Z * 2.055 + F * 0.039
for heavy in (False, True):
    p = Mount("chime" if heavy else "linen", "Head")
    band = p.crown(
        q,
        X * 0.119,
        F * 0.131,
        0.043 if heavy else 0.037,
        linen,
        steel,
        lambda u, v: (1 - 0.131 * v, v - 0.49 + 0.513 * sin(tau * u)),
    )
    for j in range(3):
        p.line(
            lambda t: band(t, 0.284 + 0.21 * j + 0.12 * cos(tau * t * 3 + j)),
            0.0035,
            gauze,
            48,
        )
    if heavy:
        for i in range(7):
            u = 0.205 + i * 0.097
            x = X * cos(u * tau) - F * sin(u * tau)
            z = F * cos(u * tau) + X * sin(u * tau)
            c = band(u, 0.581)
            p.bar(c, c + z * 0.026, 0.005, gold)
            chime(p, c + z * 0.025 - Z * 0.028, x, Z, z, 0.033 if i % 2 else 0.042)
    else:
        at = band(-0.076, 0.41) + F * 0.004
        p.bar(at - X * 0.023, at + X * 0.023, 0.004, iron)
        p.bead(at + X * 0.026, 0.008, gold)
    p.done()
for s in (-1, 1):
    a = "Sleeve." + str(s)
    b = "Forearm." + str(s)
    q = joint(a) + X * s * 0.041 + Z * 0.058
    for heavy in (False, True):
        p = Mount("bowl" if heavy else "roll", a)
        cap = p.plate(q, X * s * 0.142, F * 0.149, Z * 0.081, linen)
        for v in (0.398, 0.588):
            p.line(lambda t: cap(t, v), 0.0053, leather, 31)
        for j in range(7):
            u = j / 7
            x = F * cos(tau * u) - X * s * sin(tau * u)
            z = F * sin(tau * u) + X * s * cos(tau * u)
            at = cap(u, 0.641)
            if heavy:
                p.bar(at, at + z * 0.037, 0.01, iron)
                basin(p, at + z * 0.044, x, Z, z, 0.057)
            else:
                roll(p, at + z * 0.018, x, Z, z, 0.049)
        p.done()
    for heavy in (False, True):
        p = Mount("case" if heavy else "pin", b)
        c, x, y, z = p.sleeve(
            joint(b),
            joint("Hand." + str(s)),
            0.083,
            0.107 if heavy else 0.069,
            0.663,
            s,
            leather if heavy else gauze,
            steel,
        )
        if heavy:
            p.gem(
                c + z * 0.016,
                x * 0.044 + y * 0.057,
                x * 0.044 - y * 0.057,
                z * 0.029,
                leather,
                4,
            )
            for i in (-1, 1):
                t = c + x * i * 0.026 + z * 0.042
                p.bar(t - y * 0.047, t + y * 0.047, 0.005, gold)
            p.gem(c + z * 0.044, x * 0.019, y * 0.022, z * 0.006, gauze, 6)
            chime(p, c + z * 0.066, x, y, z, 0.022)
        else:
            for i in (-1, 1):
                t = c + y * 0.014 * i + z * 0.005
                p.ring(t, x * 0.031, y * 0.009, 0.0031, gold, 17)
                p.bead(t + x * 0.029, 0.0061, iron)
        p.done()

finish("iven-gear.glb")
