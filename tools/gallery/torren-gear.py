"""Run Blender -b -t 1 -P this_file -- torren-vale.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("be8d3a5c7a4152bd7d77ae055fca3824e3c79ab779ba51644ad42727a8ee416f")
steel = material("Watch iron", (0.053, 0.063, 0.074), 0.781, 0.391)
black = material("Slag", (0.018, 0.016, 0.013), 0.556, 0.428)
brass = material("Old bell", (0.286, 0.149, 0.049), 0.723, 0.447)
gold = material("Bell lip", (0.564, 0.372, 0.181), 0.727, 0.373)
cord = material("Hemp", (0.233, 0.142, 0.074))
red = material("Carmine", (0.174, 0.013, 0.008))
hide = material("Boot leather", (0.059, 0.024, 0.013))


def bell(p, c, r):
    def cup(u, v):
        w, h = section(
            v,
            [
                (0.001, 0.804),
                (0.463, 0.719),
                (0.571, 0.423),
                (0.668, -0.338),
                (0.955, -0.597),
                (1, -0.714),
                (0.861, -0.804),
                (0.437, 0.141),
                (0.001, 0.137),
            ],
        )
        return c + r * (w * (X * sin(tau * u) + F * cos(tau * u)) + h * Z)

    p.grid(cup, 29, 18, brass)
    for v in (0.196, 0.451, 0.611):
        p.ring(
            cup(0, v) - F * (cup(0, v) - c).dot(F),
            X * (cup(0, v) - c).dot(F),
            F * (cup(0, v) - c).dot(F),
            r * 0.059,
            gold,
        )
    p.bar(c, c - Z * r * 0.906, 0.073 * r, black)
    p.bead(c - Z * r * 0.871, 0.166 * r, steel)


c = F * 0.061 + Z * 1.806
p = Mount("knot", "Head")
for j in range(3):

    def twist(t):
        a = tau * t
        w = 0.0017 * sin(a * 11 + j * tau / 3)
        return (
            c
            + (X * (0.092 + w) * sin(a) + F * (0.107 + w) * cos(a))
            + Z * (0.013 * cos(a) + 0.007 * cos(a * 11 + j * tau / 3))
        )

    p.line(twist, 0.0061, cord if j else red, 121)
q = c + F * 0.111 + Z * 0.014
p.ring(q, X * 0.022, Z * 0.023, 0.0039, brass)
p.flare(q, X * 0.016, Z * 0.016, F * 0.006, gold, 6)
for j in (-1, 1):
    q = c - F * 0.102 + X * j * 0.011
    p.line(
        lambda t: q + X * j * 0.059 * t - F * 0.017 * sin(pi * t) - Z * 0.161 * t,
        0.006,
        red,
        14,
    )
    p.bead(q + X * j * 0.059 - Z * 0.161, 0.0087, gold)
p.done()
p = Mount("watch", "Head")


def cap(u, v):
    a = tau * u
    k, h = section(
        v,
        [
            (1.073, 0.017),
            (1.016, 0.026),
            (0.942, 0.058),
            (0.746, 0.092),
            (0.388, 0.118),
            (0.0001, 0.135),
        ],
    )
    return (
        c
        + X * 0.104 * k * sin(a)
        + F * 0.123 * k * cos(a)
        + Z * (h - 0.054 * (1 - v) ** 2 * (1 - cos(a)))
    )


p.grid(cap, 63, 24, steel)
for v in (0.014, 0.129, 0.658):
    p.rim(lambda t: cap(t, v), 0.0044, brass)
for j in range(8):
    p.line(lambda t: cap(j / 8, t), 0.0041, black, 14)
    p.bead(cap(j / 8, 0.163), 0.0056, gold)
for s in (-1, 1):

    def guard(u, v):
        a = 0.161 + 0.158 * u
        return (
            cap(s * a, 0.051)
            + X * s * 0.005
            - Z * (0.117 - 0.051 * u) * v
            + F * 0.011 * v
        )

    p.grid(guard, 16, 8, black, False)
    for u in (0.073, 0.952):
        p.line(lambda t: guard(u, t), 0.0037, brass)
    p.ring(guard(0.421, 0.337) + X * s * 0.009, F * 0.022, Z * 0.022, 0.004, brass)
p.bar(c + Z * 0.127, c + Z * 0.161, 0.0134, brass)
p.bead(c + Z * 0.159, 0.0171, red)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    q = a + X * side * 0.073 + Z * 0.068
    p = Mount("braid", arm)
    top = p.plate(q, X * 0.148, F * 0.174, Z * 0.082, red)
    for i in range(8):
        p.line(lambda t: top(i / 8, t * 0.419), 0.0021, brass, 13)
    p.bead(top(0, 0), 0.0138, gold)
    for j in range(3):
        p.line(
            lambda t: top(t, 0.561 + 0.109 * cos(tau * (t * 13 + j / 3)))
            + Z * 0.003 * sin(tau * (t * 13 + j / 3)),
            0.0054,
            cord if j else brass,
            127,
        )
    for j in range(12):
        p.bead(top(j / 12, 0.377), 0.0056, gold)
    p.done()
    p = Mount("bells", arm)
    for j in range(3):
        h = q + X * side * 0.013 * j - Z * 0.042 * j
        plate = p.plate(h, X * 0.173, F * (0.173 + 0.011 * j), Z * 0.114, steel)
        p.rim(lambda t: plate(t, 0.691), 0.0064, brass)
        for k in range(11):
            p.bead(plate(k / 11, 0.533), 0.0067, gold)
    h = q + F * 0.222 - Z * 0.074
    p.bar(h + Z * 0.059, h - F * 0.107 + Z * 0.059, 0.014, black)
    p.ring(h + Z * 0.051, X * 0.017, Z * 0.019, 0.004, gold)
    bell(p, h, 0.046)
    p.done()
    p = Mount("lay", wrist)
    h, x, y, z = p.sleeve(b, d, 0.087, 0.143, 0.562, side, hide, red)
    for j in range(4):
        p.line(
            lambda t: h
            + x * 0.07 * (2 * t - 1)
            + y * (0.026 * (j - 1.5) + 0.008 * sin(t * 9 + j * pi))
            + z * (0.003 * cos(t * 9 + j * pi) - 0.029 * (2 * t - 1) ** 2),
            0.006,
            cord,
            25,
            z,
        )
    p.done()
    p = Mount("links", wrist)
    h, x, y, z = p.sleeve(b, d, 0.091, 0.177, 0.528, side, steel, brass)
    for i in range(5):
        p.ring(
            h + y * (i - 2) * 0.034 + z * 0.011,
            x * 0.016 if i % 2 else z * 0.012,
            y * 0.025,
            0.0053,
            gold if i % 2 else brass,
        )
    for i in (-1, 1):
        for j in (-1, 0, 1):
            p.bead(h + x * i * 0.044 + y * j * 0.057 - z * 0.007, 0.007, red)
    p.done()
finish("torren-gear.glb")
