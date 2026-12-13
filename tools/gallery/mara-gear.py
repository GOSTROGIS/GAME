"""Run Blender -b -t 1 -P this_file -- mara-wick.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("03c560c9d94407496d1777dfc0a8f33c83c56502d5acb9d893f25ba4dfbc6cdc")
wax = material("Winter wax", (0.647, 0.486, 0.306))
gold = material("Honey", (0.586, 0.316, 0.108), 0.714, 0.373)
glass = material("Milk glass", (0.732, 0.594, 0.482), 0.217, 0.216)
wick = material("Charred wick", (0.024, 0.009, 0.007))
blush = material("Blush", (0.267, 0.076, 0.041))
lilac = material("Iris", (0.106, 0.051, 0.094))
shine = material("Amber", (0.939, 0.384, 0.087), 0.218, 0.187)
tin = material("Pewter", (0.239, 0.174, 0.151), 0.725, 0.36)


def taper(p, q, r, h):
    p.bar(q, q + Z * h, r, wax)
    p.ring(q + Z * h, X * r, F * r, 0.0026, gold)
    p.bar(q + Z * h, q + Z * (h + 0.011), 0.0028, wick)
    p.gem(q + Z * (h + 0.019), X * 0.009, F * 0.009, Z * 0.022, shine)
    for j in range(4):
        d = X * sin(j * 1.669) + F * cos(j * 1.669)
        p.line(
            lambda t: q + d * r + Z * (h - 0.004 - 0.024 * t * (1 + cos(j * 3))),
            lambda t: 0.0037 - 0.0028 * t,
            wax,
            5,
        )


c = F * (-0.018) + Z * 2.241
p = Mount("halolet", "Head")


def band(t):
    a = t * tau
    return c + X * 0.167 * sin(a) + F * 0.171 * cos(a) + Z * 0.018 * cos(a)


for i in (-1, 1):
    p.line(lambda t: band(t) + Z * 0.008 * i, 0.0037, gold, 53)
for j in range(32):
    q = band(j / 32)
    p.bead(q, 0.0117, glass if j % 2 else tin)
for side in (-1, 1):
    q = band(0.203 * side)
    for j in range(6):
        p.bead(q - Z * 0.018 * j + X * 0.009 * j * side, 0.0097, glass)
    p.gem(q - Z * 0.113 + X * 0.045 * side, X * 0.017, Y * 0.017, Z * 0.028, blush, 8)
p.done()
p = Mount("winter", "Head")
band = p.crown(
    c,
    X * 0.169,
    F * 0.174,
    0.047,
    lilac,
    gold,
    lambda u, v: (1 + 0.039 * v, v + 0.374 * cos(tau * u)),
)
for j in range(19):
    q = band(j / 19, 0.932)
    p.bead(q, 0.0168, gold)
    taper(p, q, 0.014, 0.076 + 0.044 * cos(8 * tau * j / 19))
p.done()


def bloom(p, c, x, y, z, r):
    for j in range(7):
        a = tau * j / 7
        d = x * cos(a) + y * sin(a)
        v = x * sin(a) - y * cos(a)
        p.gem(c + d * 0.612 * r, d * 0.516 * r, v * 0.246 * r, z * 0.139 * r, glass)
    p.gem(c + z * 0.009, x * r * 0.426, y * r * 0.426, z * 0.022, gold)
    p.bead(c + z * 0.031, 0.014, blush)


for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    q = a + X * side * 0.074 + Z * 0.049
    p = Mount("petals", arm)
    top = p.plate(q, X * 0.148, F * 0.14, Z * 0.087, blush)
    p.rim(lambda t: top(t, 0.686), 0.0041, gold)
    for j in range(15):
        x = X * cos(tau * j / 15) + F * sin(tau * j / 15)
        f = x.cross(Z)
        h = top(j / 15, 0.611)
        p.gem(h - Z * 0.026, x * 0.016, f * 0.037, Z * 0.071, wax, 9)
        p.bead(h + x * 0.013, 0.0091, gold)
    bloom(p, q + F * 0.157, X, Z, F, 0.054)
    p.done()
    p = Mount("tapers", arm)
    for j in range(2):
        h = q - Z * 0.037 * j + X * side * 0.027 * j
        top = p.plate(h, X * 0.156, F * 0.153, Z * 0.103, tin if j else lilac)
        p.rim(lambda t: top(t, 0.697), 0.0061, gold)
    for j in range(3):
        h = q + X * side * 0.089 + F * 0.054 * (j - 1) + Z * 0.063
        p.bead(h, 0.027, gold)
        taper(p, h, 0.022, 0.109 - 0.039 * abs(j - 1))
    bloom(p, q + F * 0.164, X, Z, F, 0.061)
    p.done()
    p = Mount("vow", wrist)
    q, x, y, z = p.sleeve(b, d, 0.082, 0.103, 0.656, side, blush, wax)
    for sign in (-1, 1):
        p.line(
            lambda t: q
            + x * 0.044 * sign * sin(pi * t)
            + y * 0.023 * sin(tau * t)
            + z * 0.009 * sin(pi * t),
            0.005,
            gold,
            25,
            z,
        )
    p.bead(q + z * 0.011, 0.017, glass)
    p.done()
    p = Mount("ember", wrist)
    q, x, y, z = p.sleeve(b, d, 0.089, 0.177, 0.511, side, tin, gold)
    for j in range(5):
        p.bead(q + y * (j - 2) * 0.029, 0.0091, wax)
    p.flare(q + z * 0.014, x * 0.047, y * 0.063, z * 0.011, gold, 8)
    p.gem(q + z * 0.026, x * 0.027, y * 0.034, z * 0.018, shine)
    p.done()
finish("mara-gear.glb")
