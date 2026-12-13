"""Run Blender -b -t 1 -P this_file -- arch-lumen-seraphel-orr.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("0b9e6c122195b7be10659febc7d034746b80a61fc8dcbc683f8c5a95aa102c1a")
milk = material("Chancel stone", (0.658, 0.531, 0.379), 0.276, 0.281)
silver = material("Plate", (0.333, 0.336, 0.329), 0.73, 0.278)
gold = material("Synod gold", (0.617, 0.341, 0.131), 0.728, 0.279)
brass = material("Leaf shadows", (0.231, 0.109, 0.046), 0.624, 0.357)
amber = material("Noon", (0.94, 0.426, 0.064), 0.213, 0.143)
black = material("Obsidian", (0.01, 0.013, 0.017), 0.618, 0.186)
blue = material("Window glass", (0.031, 0.117, 0.198), 0.373, 0.183)


def rose(p, q, x, y, z, r, glass):
    p.ring(q, x * r, y * r, r * 0.083, gold, 36)
    for i in range(8):
        d = x * sin(i * pi / 4) + y * cos(i * pi / 4)
        v = x * cos(i * pi / 4) - y * sin(i * pi / 4)
        h = q + d * r * 0.569
        p.gem(h, v * r * 0.174, d * r * 0.348, z * r * 0.137, glass, 7)
        p.ring(h, d * r * 0.397, v * r * 0.213, r * 0.033, brass, 17)
    p.flare(q + z * r * 0.088, x * r * 0.339, y * r * 0.339, z * r * 0.109, gold, 8)
    p.bead(q + z * r * 0.189, r * 0.139, amber)


# Both brow pieces leave the long ivory veil free. Their flowers
# repeat the radial tracery of the great window behind the skull.
c = F * 0.037 + Z * 2.224
p = Mount("rose", "Head")
band = p.crown(
    c,
    X * 0.149,
    F * 0.177,
    0.034,
    blue,
    gold,
    lambda u, v: (1 - 0.039 * v, v + 0.23 * cos(tau * u)),
)
for j in range(8):
    a = tau * j / 8
    n = X * sin(a) + F * cos(a)
    h = band(j / 8, 0.474) + n * 0.006
    rose(p, h, n.cross(Z), Z, n, 0.027 if j else 0.041, milk)
p.done()
p = Mount("solar", "Head")
band = p.crown(
    c,
    X * 0.161,
    F * 0.181,
    0.056,
    black,
    brass,
    lambda u, v: (1 - 0.104 * v, v + 0.369 * cos(tau * u)),
)
for j in range(16):
    a = tau * j / 16
    x = X * cos(a) - F * sin(a)
    y = X * sin(a) + F * cos(a)
    h = band(j / 16, 0.886)
    r = 0.089 + 0.048 * cos(a * 4)
    p.gem(h + Z * r * 0.419, x * 0.018, y * 0.011, Z * r * 0.54, gold)
    p.bead(h + Z * r, 0.0074, milk)
    for k in (-1, 1):
        p.line(
            lambda t: h + x * k * 0.029 * sin(pi * t) + Z * r * 0.789 * t,
            0.0038,
            gold,
            13,
            y,
        )
    p.bead(band(j / 16, 0.313), 0.0091, amber)
rose(p, band(0, 0.611) + F * 0.021, X, Z, F, 0.054, amber)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Sleeve.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    c = a + X * 0.121 * side + Z * 0.048
    p = Mount("window", arm)
    cap = p.plate(c, X * 0.211, F * 0.18, Z * 0.153, blue)
    for k in (0.461, 0.699):
        p.rim(lambda t: cap(t, k), 0.0073, gold)
    for k in range(16):
        p.line(lambda t: cap(k / 16, 0.611 * t), 0.0042, milk, 9)
        p.bead(cap(k / 16, 0.577), 0.0074, gold)
    rose(p, c + F * 0.192, X, Z, F, 0.071, milk)
    p.done()
    p = Mount("dawn", arm)
    for k in range(3):
        q = c + X * side * 0.021 * k - Z * 0.051 * k
        cap = p.plate(
            q,
            X * (0.202 + 0.009 * k),
            F * (0.19 + 0.011 * k),
            Z * 0.164,
            black if k != 1 else silver,
        )
        p.rim(lambda t: cap(t, 0.713), 0.0071, gold, 46)
        for j in range(10):
            p.bead(cap(j / 10, 0.576), 0.0073, amber)
    for j in range(5):
        h = c + X * 0.139 * side + F * 0.041 * (j - 2) + Z * 0.084
        e = h + X * side * 0.133 + Z * (0.144 - 0.029 * abs(j - 2))
        p.gem(h.lerp(e, 0.45), F * 0.023, (X * side - Z) * 0.018, (e - h) * 0.587, milk)
        p.bar(h - F * 0.016, e - F * 0.016, 0.0041, gold)
    rose(p, c + F * 0.217 - Z * 0.067, X, Z, F, 0.094, amber)
    p.done()
    p = Mount("orbit", wrist)
    q, x, y, z = p.sleeve(b, d, 0.127, 0.123, 0.561, side, blue, milk)
    for j in (-1, 1):
        p.line(
            lambda t: q
            + x * 0.096 * (2 * t - 1)
            + y * 0.031 * j * sin(t * pi)
            - z * 0.041 * (2 * t - 1) ** 2,
            0.0064,
            gold,
            24,
            z,
        )
    p.bead(q + z * 0.011, 0.023, milk)
    p.done()
    p = Mount("eclipse", wrist)
    q, x, y, z = p.sleeve(b, d, 0.132, 0.231, 0.488, side, black, gold)
    for j in (-1, 1):
        p.flare(q + y * 0.082 * j, x * 0.046, y * 0.023, z * 0.011, gold, 5)
    rose(p, q + z * 0.012, x, y, z, 0.063, milk)
    p.done()
finish("seraphel-gear.glb")
