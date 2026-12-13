"""Run Blender -b -t 1 -P this_file -- starved-seer.glb."""

from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from court_gear import actor, finish, Mount, X, Y, Z, F, Q, joint, material

actor("d95203c20fcf26d905dbe84fefc2842f2dbbe82ac0ede3f60b1ca5c05a2cd3e5")
gold = material("Solar brass", (0.394, 0.193, 0.061), 0.653, 0.306)
pearl = material("Mother of pearl", (0.449, 0.364, 0.259), 0.296, 0.274)
velvet = material("Vesper blue", (0.028, 0.021, 0.069))
violet = material("Amethyst", (0.204, 0.087, 0.314), 0.268, 0.151)
quartz = material("Twilight", (0.455, 0.305, 0.741), 0.29, 0.218)
obsidian = material("Obsidian", (0.017, 0.012, 0.026), 0.431, 0.197)
blue = material("Embroidered silk", (0.056, 0.039, 0.133), 0.154, 0.378)
turn = Q(Z, pi / 18)
r = turn @ X
f = turn @ F
c = f * 0.006 + Z * 2.211


def eye(c, x, y, d):
    for s in (-1, 1):
        p.line(
            lambda t: c + x * (2 * t - 1) + y * (s * sin(pi * t)), 0.0042, gold, 17, d
        )
    p.gem(c, x * 0.49, y, d * 0.007, violet)
    p.gem(c + d * 0.007, x * 0.17, y * 0.837, d * 0.006, obsidian)
    p.bead(c + d * 0.014 + y * 0.193, 0.0036, pearl)


p = Mount("vesper", "Head")
band = p.crown(
    c,
    r * 0.149,
    f * 0.153,
    0.028,
    velvet,
    pearl,
    lambda u, v: (
        1 - 0.011 * v + 0.023 * sin(11 * tau * u + 3 * v),
        v + 0.54 * cos(2 * tau * u),
    ),
)
for k in range(27):
    p.bead(band(k / 27, 0.476), 0.0049, quartz if k % 3 == 0 else gold)
tip = band(0, 0.387)
for j in (-1, 1):
    p.line(
        lambda u: tip
        + r * 0.037 * cos(pi * (1 + u))
        + Z * (0.012 + 0.029 * sin(pi * (1 + u)) * (0.707 + 0.28 * j)),
        0.0041,
        pearl,
        18,
        f,
    )
p.gem(tip - Z * 0.018, r * 0.009, f * 0.009, Z * 0.018, violet)
for s in (-1, 1):
    base = band(0.25 * s, 0.35)
    for j in range(3):
        a = base + r * s * 0.006 + f * (j - 1) * 0.019
        p.bar(a, base, 0.0045, velvet)
        length = 0.139 + 0.033 * cos(j * 3)
        p.line(
            lambda t: a - Z * t * length + r * s * 0.014 * sin(t * pi),
            0.0021,
            gold,
            12,
            f,
        )
        for i in (1, 2, 3, 4):
            t = i / 4
            p.bead(
                a - Z * t * length + r * s * 0.014 * sin(t * pi),
                0.0068,
                pearl if i % 2 else violet,
            )
p.done()
p = Mount("oracle", "Head")
band = p.crown(
    c,
    r * 0.148,
    f * 0.154,
    0.044,
    obsidian,
    gold,
    lambda u, v: (1 - 0.031 * v, v + 0.133 * cos(6 * tau * u)),
)
for j in range(17):
    a = j * tau / 17
    root = band(j / 17, 0.717)
    out = r * sin(a) + f * cos(a)
    tangent = r * cos(a) - f * sin(a)
    p.gem(
        root + Z * 0.027,
        tangent * 0.023,
        out * 0.013,
        Z * (0.054 + 0.013 * cos(j * 5)),
        gold,
    )
    p.gem(
        root + Z * 0.029 + out * 0.009, tangent * 0.014, out * 0.01, Z * 0.034, blue, 6
    )
    p.bead(root + out * 0.022 + Z * 0.031, 0.0073, quartz)
focus = c + Z * 0.114 - f * 0.131
for radius in (0.206, 0.223):
    p.ring(focus, r * radius, Z * radius, 0.0047, gold, 49)
for j in range(36):
    a = tau * j / 36
    d = r * cos(a) + Z * sin(a)
    p.bar(
        focus + 0.205 * d, focus + d * (0.237 if j % 3 == 0 else 0.222), 0.0027, pearl
    )
    if j % 3 == 0:
        p.gem(
            focus + d * 0.251,
            d * 0.024,
            (r * sin(a) - Z * cos(a)) * 0.011,
            f * 0.007,
            violet,
        )
for s in (-1, 1):
    p.bar(focus + s * 0.206 * r, c + r * s * 0.134, 0.012, gold)
eye(band(0, 0.611) + f * 0.021, r * 0.044, Z * 0.024, f)
p.done()
for side in (-1, 1):
    arm, wrist, hand = (n + str(side) for n in ("Arm.", "Forearm.", "Hand."))
    a, b, d = map(joint, (arm, wrist, hand))
    p = Mount("fringe", arm)

    def cloth(u, v):
        angle = (u - 0.511) * 3.251
        w = 0.096 + 0.054 * v + 0.014 * cos(12 * pi * u + v * 2)
        return (
            a
            + r * side * (0.043 + w * cos(angle))
            + f * (0.023 + w * sin(angle))
            + Z * (0.071 - 0.216 * v - 0.023 * v * sin(6 * pi * u))
        )

    p.grid(lambda u, v: cloth(u, 0).lerp(a + Z * 0.069, v), 39, 3, blue, False)
    p.grid(cloth, 39, 17, lambda u, v: blue if int(12 * u) % 2 else velvet, False)
    for v in (0.061, 0.861, 0.973):
        p.line(lambda t: cloth(t, v), 0.0036, pearl, 42)
    for j in range(14):
        root = cloth((j + 0.5) / 14, 0.982)
        p.bar(root, root - Z * 0.041, 0.0022, gold)
        p.gem(
            root - Z * 0.046,
            r * 0.006,
            f * 0.006,
            Z * 0.014,
            quartz if j % 3 else pearl,
        )
    p.done()
    p = Mount("zodiac", arm)
    q = a + r * side * 0.082 + f * 0.024
    lower = p.plate(q, r * 0.129, f * 0.148, Z * 0.099, obsidian)
    for v in (0.391, 0.633, 0.774):
        p.rim(lambda t: lower(t, v), 0.0045, gold)
    for j in range(18):
        p.bead(lower(j / 18, 0.517), 0.0071, quartz if j % 3 == 0 else pearl)
    outer = q + r * side * 0.114
    for i in range(3):
        k = Q(f, i * pi / 3)
        p.ring(outer + Z * 0.032, k @ Z * 0.083, f * 0.083, 0.0045, gold)
    p.gem(outer + Z * 0.032, r * 0.053, f * 0.053, Z * 0.058, violet, 11)
    p.gem(outer + Z * 0.053 + f * 0.032, r * 0.029, f * 0.029, Z * 0.027, quartz)
    p.done()
    p = Mount("beads", wrist)
    q, x, y, z = p.sleeve(b, d, 0.079, 0.073, 0.701, side, blue, pearl)
    for j in range(27):
        a = tau * j / 27
        p.bead(
            b.lerp(d, 0.701)
            + 0.079 * (x * cos(a) + z * sin(a))
            + y * 0.007 * sin(6 * a),
            0.0093,
            gold if j % 3 else quartz,
        )
    eye(q + z * 0.008, x * 0.037, y * 0.018, z)
    p.done()
    p = Mount("glass", wrist)
    q, x, y, z = p.sleeve(b, d, 0.084, 0.136, 0.591, side, obsidian, gold)
    q += z * 0.024
    for i in (-1, 1):
        p.ring(q + y * i * 0.045, x * 0.031, z * 0.024, 0.0049, gold)
        p.gem(
            q + y * i * 0.027,
            x * 0.024,
            z * 0.019,
            y * 0.027,
            quartz if i < 0 else violet,
        )
        p.bar(q + x * 0.03 * i - y * 0.045, q + x * 0.03 * i + y * 0.045, 0.0033, pearl)
    p.bead(q, 0.008, gold)
    p.done()
finish("seer-gear.glb")
