"""Run Blender -b -t 1 -P this_file -- pritch-glass.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, joint, material, section

actor("30389b379eb88717bf4e5749c2b93c3dddcede06dd95f1b17b6f36d83c148d52")
bronze = material("Kiln bronze", (0.286, 0.116, 0.043), 0.79, 0.379)
iron = material("Scale", (0.036, 0.031, 0.024), 0.706, 0.37)
gold = material("Molten glass", (0.704, 0.317, 0.079), 0.449, 0.299)
silk = material("Saffron", (0.318, 0.101, 0.011))
umber = material("Brick", (0.149, 0.036, 0.014))
leather = material("Oiled straps", (0.046, 0.021, 0.011))
jade = material("Bottle glass", (0.023, 0.174, 0.137), 0.34, 0.129)
mint = material("Foam", (0.243, 0.573, 0.421), 0.307, 0.171)
brass = material("Rivets", (0.487, 0.251, 0.096), 0.683, 0.321)
c = F * 0.073 + Z * 1.844
p = Mount("visor", "Head")
shade = p.crown(
    c,
    X * 0.111,
    F * 0.11,
    0.039,
    leather,
    bronze,
    lambda u, v: (1 - 0.049 * v, v + 0.217 * cos(3 * tau * u)),
)


def visor(u, v):
    a = (u - 0.5) * 2.643
    d = X * sin(a) + F * cos(a)
    return c + d * (0.112 + 0.081 * v) + Z * (0.037 + 0.029 * v - 0.017 * cos(2 * a))


p.grid(visor, 39, 8, lambda u, v: umber if int(u * 13) % 2 == 0 else silk, False)
for v in (0.11, 0.71, 0.989):
    p.line(lambda t: visor(t, v), 0.0034, brass, 37)
for i in range(9):
    p.bead(visor((i + 0.5) / 9, 0.896), 0.0043, gold)
p.done()
p = Mount("miner", "Head")


def dome(u, v):
    r, h = section(
        v, [(1.08, 0), (1.033, 0.017), (1, 0.058), (0.767, 0.104), (0.041, 0.124)]
    )
    a = tau * u
    return c + r * (0.112 * sin(a) * X + 0.115 * cos(a) * F) + Z * (h + 0.022 * cos(a))


p.grid(dome, 54, 18, iron)
for v in (0.028, 0.319, 0.548):
    p.rim(lambda t: dome(t, v), 0.0053, bronze)
for j in range(12):
    p.line(lambda t: dome(j / 12, t), 0.0036, brass, 13)
    p.bead(dome(j / 12, 0.211), 0.0054, gold)
focus = c + F * 0.129 + Z * 0.091
p.bar(focus - F * 0.077, focus, 0.034, bronze)
p.ring(focus, X * 0.036, Z * 0.036, 0.0061, brass)
p.gem(focus, X * 0.035, Z * 0.035, F * 0.017, jade, 12)
p.gem(focus + F * 0.016, X * 0.023, Z * 0.023, F * 0.011, mint)
for s in (-1, 1):
    q = dome(0.25 * s, 0.411)
    for j in range(4):
        start = q - F * 0.019 * j + X * s * 0.006
        end = start + X * s * 0.021 + Z * (0.091 - 0.013 * j)
        p.bar(start, end, 0.0091, bronze)
        p.bead(end, 0.0094, iron)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    p = Mount("flasks", arm)
    center = a + X * side * 0.097 + F * 0.049
    shelf = p.plate(center, X * 0.103, F * 0.112, Z * 0.065, leather)
    p.rim(lambda t: shelf(t, 0.607), 0.0037, bronze)
    p.bar(center, center + F * 0.086, 0.021, bronze)
    for j in (-1, 0, 1):
        q = center + X * 0.036 * j + F * 0.092
        material = [mint, jade, gold][j + 1]
        p.gem(q, X * 0.019, F * 0.017, Z * 0.048, material)
        p.bar(q + Z * 0.027, q + Z * 0.062, 0.0092, material)
        p.bead(q + Z * 0.061, 0.011, bronze)
        for k in (-1, 1):
            p.ring(q + Z * 0.018 * k, X * 0.019, F * 0.018, 0.0026, brass)
    for j in (-1, 1):
        p.bar(
            q - 0.089 * X + Z * 0.017 * j,
            q + X * 0.018 + Z * 0.017 * j,
            0.0043,
            leather,
        )
    p.done()
    p = Mount("crucible", arm)
    center = a + X * 0.113 * side
    for j in range(3):
        plate = p.plate(
            center - Z * 0.061 * j + X * side * 0.021 * j,
            X * (0.119 - 0.021 * j),
            F * (0.144 - 0.019 * j),
            Z * 0.093,
            iron,
        )
        for v in (0.571, 0.693, 0.819):
            p.rim(lambda t: plate(t, v), 0.0039, bronze if v > 0.6 else gold)
        for k in range(13):
            p.bead(plate(k / 13, 0.418), 0.0052, brass)
    for j in range(5):
        h = center + X * side * (0.093 + 0.015 * sin(pi * j / 4)) + F * (j - 2) * 0.039
        p.bar(h, h + Z * (0.097 + 0.018 * cos(j)), 0.0161, bronze)
        p.bead(h + Z * (0.097 + 0.018 * cos(j)), 0.0141, iron)
    p.done()
    p = Mount("tape", wrist)
    q, x, y, z = p.sleeve(b, d, 0.076, 0.104, 0.591, side, silk, leather)
    for j in range(9):
        h = q + y * 0.0098 * (j - 4)
        length = 0.029 if j % 2 == 0 else 0.018
        p.bar(h - x * length, h + x * length, 0.0014, iron)
    p.done()
    p = Mount("tongs", wrist)
    q, x, y, z = p.sleeve(b, d, 0.083, 0.178, 0.529, side, iron, bronze)
    for j in (-1, 1):
        p.line(
            lambda t: q
            + y * 0.073 * (2 * t - 1)
            + x * j * (0.024 * cos(pi * t) + 0.019 * max(0, t - 0.77) * 4)
            + z * 0.009,
            0.0058,
            brass,
            17,
            z,
        )
        p.bar(
            q + z * 0.009 - y * 0.073 + x * j * 0.024,
            q + z * 0.009 - y * 0.073 + x * j * 0.009,
            0.0064,
            bronze,
        )
    p.ring(q + z * 0.014, x * 0.019, y * 0.019, 0.0052, bronze)
    p.bead(q + z * 0.014, 0.0149, jade)
    p.done()
finish("pritch-gear.glb")
