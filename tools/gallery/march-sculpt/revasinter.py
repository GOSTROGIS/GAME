"""Reva Sinter of Cinderward • Keeper of nine ashes. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    tube,
    grid,
    oval,
    paint,
    material,
    group,
    mix,
    profile,
    path,
    joint,
    ease,
    solve,
)

rig = h.rig = bpy.data.objects.new("Reva Sinter", bpy.data.armatures.new("Cinderward"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
bones.new("Root")
F = h.F = -Y
h.R = X
D = 400
sides = (-1, 1)
rng = random.Random(996)
r = rng.uniform


def P(x, d, y):
    return V((x, -d, 838 - y)) / D


def uv(u, v):
    return u / 567, 1 - v / 850


cloth = h.front = paint(
    "Fosterer",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/reva_sinter.png",
)
cloth.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.82


def color(name, c, rough=0.73):
    mat = material(name, c)
    mat.roughness = rough
    return mat


cream = color("Hackles", (0.618, 0.442, 0.256))
snow = color("Ivory", (0.851, 0.721, 0.544))
oat = color("Straw", (0.36, 0.214, 0.109))
warm = color("Tawny", (0.182, 0.101, 0.061))
shadow = color("Ear velvet", (0.067, 0.033, 0.022))
bark = color("Stripe", (0.027, 0.014, 0.009))
jet = color("Kohl", (0.007, 0.004, 0.003), 0.37)
nose = color("Wet nose", (0.037, 0.023, 0.017), 0.34)
amber = color("Honey", (0.411, 0.134, 0.013), 0.24)
glint = color("Catchlight", (0.99, 0.857, 0.69), 0.09)
wax = color("Waxed twine", (0.276, 0.141, 0.061))
linen = color("Lace", (0.52, 0.333, 0.173))
wood = color("Boxwood", (0.297, 0.114, 0.039))
clay = color("Blue glaze", (0.051, 0.102, 0.126), 0.26)
gold = color("Tarnished gilt", (0.429, 0.219, 0.067), 0.27)
gold.metallic = 0.48
milk = color("Warm milk", (0.92, 0.645, 0.299), 0.22)
fire = color("Cinders", (0.86, 0.133, 0.012))
fire.use_nodes = True
shader = fire.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = (0.96, 0.168, 0.009, 1)
shader.inputs["Emission Color"].default_value = (1, 0.166, 0.011, 1)
shader.inputs["Emission Strength"].default_value = 2
root = P(0, 0, 413)
neck = P(0, 12, 148)
cup = P(0, 166, 300)
h.root_at(root, neck)
joint("Chest", root, neck, "Root")
bones["Head"].parent = bones["Chest"]
joint("Mane", P(0, -24, 71), P(0, -102, 133), "Head")
joint("Jaw", P(0, 28, 124), P(0, 87, 135), "Head")
joint("Cup", cup, cup + Z * 0.087, "Root")
joint("Apron", P(0, 84, 353), P(0, 116, 589), "Root")
joint("Cinder", cup, cup + F * 0.053, "Root")
arms = {}
legs = {}
for s in sides:
    hip, knee, ankle = P(66 * s, 0, 419), P(s * 79, 39, 613), P(s * 85, -15, 778)
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, P(95 * s, 53, 823), f"Shin.{s}")
    a, b, c = P(s * 94, 0, 206), P(s * 131, 52, 329), P(s * 53, 154, 322)
    arms[s] = a, b, c
    joint(f"Arm.{s}", a, b, "Chest")
    joint(f"Forearm.{s}", b, c, f"Arm.{s}")
    joint(f"Hand.{s}", c, c - X * 0.071 * s, f"Forearm.{s}")
    joint(f"Ear.{s}", P(s * 37, 9, 72), P(s * 51, 9, 24), "Head")
    joint(f"Lid.{s}", P(s * 22, 51, 90), P(s * 22, 51, 98), "Head")

tail = [
    P(0, -75, 420),
    P(-44, -130, 466),
    P(-76, -156, 540),
    P(-108, -167, 618),
    P(-102, -156, 682),
    P(-78, -130, 731),
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{i}", a, b, "Root" if not i else f"Tail.{i-1}")
h.sculpt()
head = group("Head")
chest = group("Chest")
jaw = group("Jaw")
apron = group("Apron")
cupw = group("Cup")


def bud(p, a, b, z, w, m=cloth, patch=(256, 87), n=12, k=8):
    oval(p, X * a / D, F * b / D, Z * z / D, m, w, n, k, uv(*patch))


def cord(points, width, w, m, tip=0.87, n=10, k=6, patch=(272, 92)):
    tube(
        lambda t: path(points, t),
        lambda t: width * (1 - t + t * tip) / D,
        w,
        m,
        n,
        k,
        lambda t, v: uv(
            patch[0] + 7 * cos(v * tau), patch[1] + 12 * t + 6 * sin(v * tau)
        ),
    )


def hair(p, delta, width, w, m, curve=V((0, 0, 0))):
    cord([p, p + delta * 0.49 + curve, p + delta], width, w, m, 0.003, 5, 4)


def sweep(rows, w, n=36, k=28, ripple=0):
    def surf(t, v):
        x, d, y, a, b, u, l, du = profile(rows, t)
        sn = sin(v * tau)
        c = cos(v * tau)
        f = 1 + ripple * (
            sin(16 * v * tau + t * 4)
            + 0.5 * cos(21 * v * tau - t * 5)
            + 0.3 * sin(38 * t + v * tau * 7)
        )
        return (
            P(x + a * sn * f, d + b * c * f, y),
            w(t) if callable(w) else w,
            uv(u + du * (sn * 0.91 + c * 0.05), l + 1.6 * sin(5 * tau * v)),
        )

    grid(n, k, surf, cloth, True)
    return surf


# Sloping forehead, arched cheeks and independently moving mouth.
sweep(
    [
        (0, 0, 113, 27, 31, 272, 117, 17),
        (0, 0, 155, 41, 41, 268, 156, 29),
        (0, 0, 199, 59, 53, 279, 190, 35),
    ],
    chest,
)
skull = sweep(
    [
        (0, 0, 35, 2, 3, 273, 38, 1),
        (0, 0, 47, 29, 31, 271, 55, 23),
        (0, 0, 63, 41, 43, 276, 75, 31),
        (0, 4, 86, 48, 47, 278, 84, 32),
        (0, 8, 103, 47, 43, 277, 109, 30),
        (0, 12, 127, 37, 36, 282, 126, 28),
        (0, 16, 146, 26, 25, 277, 139, 21),
        (0, 17, 157, 2, 3, 275, 151, 1),
    ],
    head,
    45,
    46,
)


def snout(t, v):
    d, y, a, b = profile(
        [
            (26, 104, 30, 24),
            (48, 107, 26, 21),
            (63, 113, 21, 17),
            (82, 119, 18, 14),
            (93, 120, 12, 10),
            (99, 120, 0.3, 0.3),
        ],
        t,
    )
    sn = sin(tau * v)
    c = cos(tau * v)
    return (
        P(a * sn, d, y + b * c),
        head,
        uv(289 + 40 * t + 9 * sn, 105 + 15 * t + 9 * c),
    )


grid(27, 28, snout, cloth, True)
bud(P(0, 62, 134), 19, 31, 10, jaw, cloth, (309, 127), 21, 12)
bud(P(0, 94, 116), 13, 7, 8, head, nose, n=23, k=14)
bud(P(0, 97, 121), 5, 5, 5, head, nose)
for s in sides:
    bud(P(6.7 * s, 99, 116), 3, 2.8, 2, head, jet)
    cord(
        [
            P(0, 102, 122),
            P(0, 100, 129),
            P(9 * s, 92, 131),
            P(15 * s, 79, 133),
            P(19 * s, 55, 128),
            P(25 * s, 43, 119),
        ],
        1.11,
        head,
        bark,
        0.48,
        19,
    )
    cord(
        [P(0, 94, 132), P(s * 10, 88, 134), P(s * 18, 71, 135), P(s * 23, 50, 128)],
        1.6,
        jaw,
        shadow,
        0.2,
    )
    for j in range(4):
        p = P(s * (13 + j * 1.7), 89 - j * 5, 124 + j * 0.8)
        bud(p, 0.91, 1, 0.8, head, bark, n=6, k=4)
        hair(
            p,
            h.P(s * r(0.032, 0.073), r(0.038, 0.075), r(-0.016, 0.007)),
            0.34,
            head,
            oat,
            Z * 0.005,
        )
    # Tear markings are painted, but lid geometry and eyes remain separate.
    c = P(s * 22, 47, 94)
    bud(c, 15, 7, 10, head, bark, n=20, k=12)
    bud(c + F * 0.008, 10, 6.1, 6.4, head, jet, n=21, k=13)
    bud(c + F * 0.018, 5.72, 3.8, 5.68, head, amber, n=21, k=13)
    bud(c + F * 0.024, 3.3, 2.35, 4.38, head, jet, n=19, k=11)
    bud(c + F * 0.03 - X * 0.004 + Z * 0.005, 1.17, 0.91, 1.2, head, glint, n=9, k=6)
    bud(c + F * 0.03 + X * 0.004 - Z * 0.004, 0.47, 0.4, 0.47, head, cream, n=7, k=5)

    def lid(t, v):
        x = 2 * v - 1
        return (
            P(
                s * (22 + x * 12),
                54.7 - 4 * x * x + 5 * t,
                93 - 2 * x - (1 - x * x) * (12 - 6 * t),
            ),
            group(f"Lid.{s}"),
            uv(282 + x * 8, 90 + 5 * t),
        )

    grid(6, 18, lid, cloth, s == 1)
    tube(lambda t: lid(1, t)[0], 1.12 / D, group(f"Lid.{s}"), bark, 19, 6)
    cord(
        [P(s * 11, 54, 96), P(s * 20, 57, 100), P(s * 27, 55, 99), P(s * 35, 45, 92)],
        1.17,
        head,
        warm,
        0.43,
    )
    cord(
        [P(s * 7, 47, 84), P(s * 17, 48, 79), P(s * 29, 41, 77), P(s * 40, 29, 84)],
        4.1,
        head,
        warm,
        0.18,
    )
    for j in range(11):
        p = P(s * (14 + 2 * j), 48 - j * 0.81, 82 - 4 * sin(j * pi / 10))
        hair(p, h.P(s * 0.021, -0.01, 0.012), 1.61, head, oat if j % 2 else warm)
    for j in range(3):
        points = [
            P(s * (4 + 10 * j), 42 - j * 5, 68),
            P(s * (9 + 11 * j), 46 - 3 * j, 78),
            P(s * (13 + 12 * j), 46 - 4 * j, 86),
        ]
        cord(points, 2.3, head, bark, 0.43)
    for j in range(5):
        p = P(s * (26 + j * 3), 38 - 4 * j, 101 + j * 6)
        cord(
            [p, p + h.P(s * 0.025, -0.026, 0.007), p + h.P(s * 0.035, -0.094, -0.042)],
            2.68,
            head,
            bark,
            0.24,
        )
    for j in range(78):
        t = r(0.37, 0.85)
        v = s * r(0.111, 0.31)
        p = skull(t, v)[0]
        hair(
            p,
            h.P(s * r(0.005, 0.026), -0.028, r(-0.041, -0.011)),
            r(1.06, 2.65),
            head,
            rng.choice([warm, oat, bark, shadow, cream]),
            X * s * 0.006,
        )
    # Rounded shell ears with recessed warm velvet and a fringed helix.
    w = group(f"Ear.{s}")

    def pinna(t, v):
        sn = sin(v * tau)
        c = cos(v * tau)
        return (
            P(
                s * (49 + 20 * sn * t + 7 * c * t),
                4 + 21 * t * t - 6 * sn,
                53 - 34 * c * t,
            ),
            w,
            uv(232 + 18 * sn * t, 66 - 30 * c * t),
        )

    grid(13, 36, pinna, cloth, s == 1)
    tube(lambda t: pinna(1, t)[0], 2.58 / D, w, warm, 35, 7)
    bud(P(s * 49, -2, 54), 20, 14, 31, w, cloth, (228, 63), 17, 13)
    for j in range(53):
        v = r(0, 1)
        p = pinna(0.9, v)[0]
        hair(
            p,
            h.P(s * r(-0.015, 0.019), 0.016, r(0.011, 0.034)),
            r(0.45, 1.3),
            w,
            rng.choice([shadow, oat, warm, cream]),
        )
# The white mane has a dense undercoat and distinct silhouette hairs.
mane = group("Mane")
bud(P(0, -48, 99), 53, 42, 77, mane, cloth, (227, 70), 21, 15)
for i in range(232):
    a = r(0, tau)
    t = r(0, 1)
    p = P(41 * sin(a), -8 - 34 * t + 18 * cos(a), 44 + 103 * t)
    delta = h.P(0.072 * sin(a), r(-0.218, -0.097), 0.072 - 0.149 * t + r(-0.047, 0.046))
    bend = Z * r(0.029, 0.057) + X * r(-0.012, 0.012)
    m = rng.choice([cream, oat, snow, cream, warm] if i % 3 else [shadow, oat, warm])
    hair(p, delta, r(1.24, 3.75), mane, m, bend)
    for j in range(2):
        hair(
            p + X * r(-0.013, 0.018),
            delta * r(0.9, 1.25),
            r(0.37, 0.95),
            mane,
            rng.choice([m, cream]),
            bend,
        )
for i in range(126):
    x = r(-30, 30)
    p = P(x, r(6, 32), 47 + 0.26 * abs(x))
    hair(
        p,
        h.P(0.018 * sin(i), r(-0.12, -0.062), r(0.027, 0.065)),
        r(0.58, 2.42),
        head,
        rng.choice([cream, oat, snow, warm]),
        Z * 0.017,
    )
for s in sides:
    for i in range(57):
        p = P(s * r(22, 35), r(24, 35), r(116, 138))
        hair(
            p,
            h.P(s * r(0.011, 0.031), -0.026, r(-0.094, -0.032)),
            r(0.88, 3.14),
            head,
            rng.choice([oat, warm, shadow, cream]),
        )
# The bodice is gathered under the straps. The apron's narrower panels
# are cut on independent arcs so the seams turn under at the sides.
dress = sweep(
    [
        (0, 1, 148, 35, 36, 262, 168, 13),
        (0, 0, 165, 83, 46, 210, 184, 26),
        (0, 0, 194, 112, 58, 195, 199, 36),
        (0, 3, 233, 114, 77, 191, 220, 31),
        (0, 3, 280, 105, 86, 186, 236, 31),
        (0, 2, 337, 91, 71, 171, 248, 26),
        (0, 0, 391, 121, 89, 164, 433, 24),
        (0, 0, 448, 136, 102, 161, 469, 24),
        (0, 0, 550, 146, 112, 159, 529, 35),
        (0, 0, 663, 163, 123, 166, 577, 36),
        (0, 0, 711, 168, 133, 162, 629, 34),
        (0, 0, 723, 159, 126, 162, 643, 35),
    ],
    lambda t: mix("Chest", "Root", ease((t - 0.395) / 0.22)),
    84,
    97,
    0.031,
)
for j in [0, 1]:
    tube(
        lambda v: dress(0.039 + j * 0.013, v)[0] + Z * 0.006,
        2.56 / D,
        chest,
        linen,
        72,
        7,
    )
for i in range(73):
    p = dress(0.039, i / 73)[0]
    bud(p + Z * 0.006, 3.7, 3.4, 4.6, chest, linen, n=6, k=4)
for i in range(3):
    tube(
        lambda v: dress(0.945 + i * 0.016, v)[0],
        1.32 / D,
        group("Root"),
        shadow if i != 1 else wax,
        91,
        6,
    )
for s in sides:

    def strap(t, v):
        a = pi * t
        return (
            P(s * (68 + 8 * sin(a) + 16 * (v - 0.5)), 79 * cos(a), 236 - 79 * sin(a)),
            chest,
            uv(237 + 9 * v, 176 + 47 * t),
        )

    grid(26, 7, strap, cloth, s == 1)
    for v in (0, 1):
        tube(lambda t: strap(t, v)[0], 1.61 / D, chest, wax, 24, 6)
    for j in range(5):
        p = P(0, -66 - j * 2, 200 + 24 * j)
        cord(
            [p - X * 0.16, p - F * 0.017 + Z * 0.014 * s, p + X * 0.16 + Z * 0.048 * s],
            2.21,
            chest,
            wax,
        )


def bib(t, v):
    x = 2 * v - 1
    y = 220 + 393 * t + 7 * cos(v * 12) * t
    a, b = profile(
        [(78, 82), (87, 98), (91, 90), (118, 103), (131, 117), (144, 125), (153, 130)],
        t,
    )
    p = P(
        a * sin(x * 1.19),
        (b + 3 * sin(44 * v + 4 * t)) * cos(x * (0.764 + 0.426 * ease(t / 0.32))) + 9,
        y,
    )
    return (
        p,
        mix("Chest", "Apron", ease((t - 0.24) / 0.18)),
        uv(311 + 81 * x, 226 + t * 365),
    )


grid(52, 42, bib, cloth, True)
for s in sides:
    p = P(s * 67, 79, 227)
    bud(p, 6, 5, 6, chest, gold, n=13, k=7)
    for j in range(11):
        v = (j + 0.5) / 11
        q = bib(0.015, v)[0]
        cord([q + F * 0.004, q + F * 0.009 + X * 0.017], 0.98, chest, linen, n=3, k=5)
for e in (0, 1):
    tube(lambda t: bib(t, e)[0], 2.56 / D, lambda t: bib(t, e)[1], wax, 32, 6)
    tube(lambda t: bib(e, t)[0], 2.65 / D, bib(e, 0)[1], shadow, 32, 6)
for j in range(3):
    tube(
        lambda t: P(
            99 * sin(tau * t), 88 * cos(tau * t) + 4, 339 + 4 * j + 6 * cos(4 * tau * t)
        ),
        3 / D,
        group("Root"),
        wax if j == 1 else shadow,
        58,
        6,
    )
# Pockets follow the belly, with spaced hand stitches, a different
# painted patch in every pocket and a wooden horse for the sickroom.
for i, (x, y, width, height, u, v) in enumerate(
    [
        (-73, 371, 44, 57, 248, 402),
        (-45, 468, 78, 87, 259, 520),
        (44, 481, 49, 50, 355, 495),
        (83, 406, 43, 64, 378, 443),
        (21, 555, 41, 39, 352, 574),
        (6, 406, 44, 41, 329, 431),
    ]
):

    def pocket(t, a):
        lx = x + width * (a - 0.5)
        return (
            P(
                lx,
                149 + (y - 470) * 0.137 - lx * lx * 0.0028 + 6 * sin(a * pi) - 12 * t,
                y + height * t + 4 * sin(a * pi),
            ),
            apron,
            uv(u + width * 0.33 * (a - 0.5), v + height * 0.36 * (t - 0.5)),
        )

    grid(11, 12, pocket, cloth, True)
    for e in (0, 1):
        tube(
            lambda a: pocket(e, a)[0], 2.1 / D, apron, wax if e == 0 else shadow, 15, 6
        )
        grid(
            9, 2, lambda t, b: (pocket(t, e)[0] - F * b * 0.079, apron, (0, 0)), shadow
        )
        for j in range(8):
            p = pocket((j + 0.5) / 8, 0.045 + 0.91 * e)[0]
            cord([p, p + Z * 0.009 + X * 0.002], 0.69, apron, linen, n=2, k=4)
    grid(9, 2, lambda a, b: (pocket(1, a)[0] - F * b * 0.074, apron, (0, 0)), shadow)
    if i == 0:
        bud(pocket(0, 0.5)[0] - F * 0.027, 13, 13, 18, apron, wood)
        bud(pocket(0, 0.5)[0] - F * 0.027 + Z * 0.046, 7, 7, 7, apron, gold)
    if i in (2, 3):
        for j in range(3):
            p = pocket(0.09, 0.23 + j * 0.217)[0] - F * 0.018
            q = p + Z * r(0.049, 0.103) + X * r(-0.019, 0.017)
            cord([p, q], 2.74, apron, wood)
            bud(q, 4, 4, 4, apron, wood)
p = P(-44, 136, 447)
bud(p, 16, 9, 18, apron, wood)
bud(p + X * 0.035 - Z * 0.009, 13, 8, 9, apron, wood)
bud(p + X * 0.011 + F * 0.021 + Z * 0.008, 2, 2, 2, apron, jet)
cord([p, p - X * 0.026 - Z * 0.066], 9, apron, wood)
for s in sides:
    hair(p + X * 0.014 * s + Z * 0.028, Z * 0.037 + X * 0.006 * s, 4, apron, wood)
    for j in range(4):
        p0 = P(114 * s, 45, 334)
        q = p0 + h.P(s * (0.123 - 0.04 * j), -0.045, 0.018)
        cord([p0, q + Z * 0.017, q - Z * 0.021, p0], 3.92, group("Root"), wax)


# Fluted, blue-glazed clay cup and a painted ring for each child.
def vessel(t, v):
    a, y = profile(
        [
            (0, 324),
            (19, 324),
            (27, 311),
            (31, 288),
            (34, 282),
            (30, 280),
            (28, 285),
            (23, 310),
            (0, 317),
        ],
        t,
    )
    return (
        P(a * sin(tau * v), 166 + a * cos(tau * v), y),
        cupw,
        uv(328 + 18 * sin(tau * v), 315 - 29 * t),
    )


grid(25, 46, vessel, cloth)
for y, a in [(284, 34), (288, 32), (319, 24)]:
    tube(
        lambda t: P(a * sin(t * tau), 166 + a * cos(t * tau), y),
        1.34 / D,
        cupw,
        gold,
        39,
        6,
    )
for i in range(9):
    a = tau * i / 9
    tube(
        lambda t: P(
            30 * sin(a + 0.151 * cos(t * tau)),
            166 + 30 * cos(a + 0.151 * cos(t * tau)),
            299 + 5 * sin(t * tau),
        ),
        0.89 / D,
        cupw,
        gold,
        12,
        5,
    )
tube(
    lambda t: P(31 + 16 * sin(t * tau), 166, 299 + 15 * cos(t * tau)),
    3.1 / D,
    cupw,
    clay,
    25,
    8,
)
bud(P(0, 166, 288), 28, 28, 1.8, cupw, milk, n=28)
for s in sides:
    upper = f"Arm.{s}"
    fore = f"Forearm.{s}"
    hand = group(f"Hand.{s}")
    a, b, c = arms[s]

    # Gather the sleeve tightly at the elbow and let it open in two
    # separate puffs before the striped fur of the wrist.
    def sleeve(t, v):
        radius = h.smooth([19, 44, 48, 45, 53, 39, 44, 48, 42, 36, 24], t * 10)
        radius *= (
            1 + 0.059 * sin(tau * v * 12 + t * 8) + 0.04 * sin(t * 42 + 5 * v * tau)
        )
        p = path(
            [a + Z * 0.071, a.lerp(b, 0.29), a.lerp(b, 0.72), b, b.lerp(c, 0.28)], t
        )
        u = ease((t - 0.53) / 0.41)
        vec = (X * s * (1 - 0.52 * u) + F * u * 0.56).normalized()
        perp = (F * (1 - u) + Z * u).normalized()
        return (
            p + radius * (vec * sin(tau * v) + perp * cos(tau * v)) / D,
            mix(upper, fore, ease((t - 0.61) / 0.29)),
            uv(182 + 32 * sin(v * tau), 185 + 139 * t + 4 * cos(v * tau)),
        )

    grid(42, 36, sleeve, cloth, s == 1)
    for t in (0.52, 0.54, 0.94, 0.98):
        tube(lambda v: sleeve(t, v)[0], 1.68 / D, sleeve(t, 0)[1], shadow, 39, 6)
    tube(
        lambda t: b.lerp(c, t),
        lambda t: (23 + 5 * sin(pi * t)) / D,
        group(fore),
        cloth,
        19,
        18,
        lambda t, v: uv(232 + 43 * t, 324 + 11 * cos(tau * v)),
    )
    for j in range(4):
        p = b.lerp(c, 0.27 + j * 0.18)
        for k in range(11):
            angle = k * tau / 11
            p0 = p + (0.044 * Z * cos(angle) + 0.039 * (F + X * s) * sin(angle))
            hair(
                p0,
                h.P(s * 0.046, -0.039, -0.012),
                3.41,
                group(fore),
                rng.choice([warm, bark, oat, shadow]),
            )
    bud(c, 24, 24, 24, group(fore), cloth, (249, 320), 18, 13)
    bud(c - X * 0.034 * s, 28, 19, 18, hand, cloth, (298, 315), 17, 10)
    for j in range(4):
        points = [
            c + F * 0.016 + Z * (0.022 - 0.017 * j),
            P(s * 34, 185, 307 + 6 * j),
            P(s * 23, 194, 308 + 7 * j),
            P(s * (9 + j * 2), 190, 311 + 6 * j),
        ]
        cord(points, 5.09, hand, cloth, 0.69, 17, 8, (301, 305))
        hair(points[-1], h.P(-s * 0.015, -0.004, 0.003), 2.1, hand, bark)
    cord(
        [c + Z * 0.013, P(s * 43, 164, 305), P(s * 31, 182, 298)],
        7,
        hand,
        cloth,
        0.6,
        14,
        8,
        (284, 309),
    )
    # Hocks and splayed, clawed paws.
    thigh, knee, ankle = legs[s]
    for p0, p1, w, radius in [
        (thigh, knee, group(f"Thigh.{s}"), 32),
        (knee, ankle, group(f"Shin.{s}"), 22),
    ]:
        tube(
            lambda t: p0.lerp(p1, t),
            lambda t: (radius + 5 * sin(pi * t)) / D,
            w,
            cloth,
            25,
            18,
            lambda t, v: uv(151 + 12 * sin(v * tau), 688 + 83 * t),
        )
    foot = group(f"Foot.{s}")
    bud(P(s * 85, -10, 788), 23, 27, 29, foot, cloth, (159, 739))
    bud(P(s * 88, 11, 810), 26, 33, 24, foot, cloth, (161, 765))
    for j in range(4):
        x = s * (70 + j * 14)
        end = P(x, 54 - 4 * abs(j - 1), 824)
        bud(end, 10, 21, 14, foot, cloth, (158, 739), 13, 10)
        hair(end + F * 0.031, h.P(s * 0.005, 0.045, -0.018), 5, foot, nose)
        cord([ankle, end + Z * 0.021], 7, foot, cloth, 0.7, 12, 8, (152, 741))


# White-banded tail with overlapped guard hairs.
def tailw(t):
    i = min(3, int(t * 5))
    return mix(f"Tail.{i}", f"Tail.{i+1}", ease((t * 5 - i - 0.6) / 0.8))


tube(
    lambda t: path(tail, t),
    lambda t: (17 + 36 * sin(pi * t)) * (1 - t**9) / D,
    tailw,
    cloth,
    37,
    21,
    lambda t, v: uv(95 - 36 * t + 14 * cos(v * tau), 500 + 132 * t),
)
for i in range(306):
    t = r(0.09, 0.94)
    v = r(0, tau)
    d = X * cos(v) + F * sin(v)
    p = path(tail, t) + d * (13 + 34 * sin(t * pi)) / D
    hair(
        p,
        d * r(0.011, 0.041) - Z * r(0.043, 0.115),
        r(2.9, 7.1),
        tailw(t),
        rng.choice([cream, oat, warm] if sin(27 * t) > 0 else [shadow, bark, warm]),
        d * 0.013,
    )
for j in range(49):
    p = cup + V((r(-0.051, 0.051), r(-0.053, 0.053), r(-0.076, 0.041)))
    bud(p, 3, 3, 5, group("Cinder"), fire if j % 3 else milk, n=7, k=4)
h.finish("Reva Sinter")
counts = (118, 48, 86, 26, 96, 74)


def pose(name, t, p, key, beat):
    def a(i, j, k, l):
        return beat("Attack", i / 86, j / 86, k / 86, l / 86)

    draw = a(0, 19, 21, 34)
    offer = a(19, 31, 43, 72)

    spill = a(26, 35, 37, 49)
    hit = beat("Hit", 0, 0.24, 0.39, 0.94)
    sink = beat("Yield", 0.04, 0.864)
    win = beat("Victory", 0.052, 0.389, 0.67, 0.944)
    run = float(name == "Move")
    blink = (
        beat("Idle", 0.271, 0.304, 0.319, 0.356)
        + beat("Move", 0.63, 0.67, 0.68, 0.72)
        + beat("Attack", 0.129, 0.167, 0.181, 0.209)
        + beat("Victory", 0.49, 0.54, 0.59, 0.65)
        + hit
        + sink
    )
    wave = sin(p)
    shift = h.P(
        0.039 * run * wave,
        0.09 * offer - 0.077 * draw - 0.098 * hit,
        -0.032
        + 0.008 * wave
        - 0.037 * run * cos(p) ** 2
        - 0.103 * draw
        - 0.048 * offer
        - 0.078 * hit
        - 0.167 * sink,
    )
    key("Root", Q(), shift)
    torso = Q(Z, 0.059 * wave + 0.161 * draw - 0.185 * hit) @ Q(
        X,
        0.016 * wave
        + 0.141 * offer
        - 0.112 * draw
        - 0.152 * hit
        - 0.081 * win
        + 0.292 * sink,
    )
    key("Chest", torso)
    key(
        "Head",
        Q(Z, 0.149 * wave - 0.074 * offer + 0.316 * hit + 0.129 * win)
        @ Q(
            X,
            0.066
            + 0.048 * wave
            - 0.165 * offer
            + 0.177 * draw
            - 0.284 * win
            + 0.281 * sink,
        ),
    )
    key("Jaw", Q(X, 0.033 + 0.016 * wave + 0.151 * spill + 0.126 * win + 0.068 * hit))
    key("Mane", Q(X, 0.033 * wave - 0.132 * hit + 0.082 * offer))
    key("Apron", Q(X, -0.043 * wave - 0.073 * run + 0.071 * hit - 0.116 * sink))
    turn = Q(X, 0.014 * wave + 0.576 * spill - 0.148 * draw - 0.117 * win + 0.136 * hit)
    offset = h.P(
        0.011 * wave,
        -0.065 * draw + 0.133 * offer + 0.046 * win + 0.04 * sink,
        0.013 * wave
        + 0.131 * draw
        + 0.063 * offer
        + 0.152 * win
        + 0.04 * hit
        - 0.071 * sink,
    )
    key("Cup", turn, offset)
    # At frame 42 the little spray reaches the ground, independent of
    # the arm motion. Its rise and fall follow a parabolic arc.
    f = 86 * t
    flight = max(0, min(1, (f - 28) / 14)) if name == "Attack" and f < 47 else 0
    origin = cup + shift + offset + turn @ h.P(0, 0.043, 0.053)
    target = origin.lerp(h.P(0, 2.18, 0.109), flight) + Z * (
        1.54 * flight * (1 - flight)
    )
    key("Cinder", Q(Z, 5 * flight), target - cup - shift)
    b = rig.pose.bones["Cinder"]
    b.scale = (0.0001 + 0.9999 * a(28, 34, 42, 46),) * 3
    b.keyframe_insert(
        "scale",
        frame=round(
            t
            * counts[("Idle", "Move", "Attack", "Hit", "Victory", "Yield").index(name)]
        ),
    )
    for s in sides:
        key(
            f"Ear.{s}",
            Q(
                Y,
                s * (0.108 * sin(p * 2 + s) + 0.242 * hit + 0.302 * sink - 0.123 * win),
            ),
        )
        key(f"Lid.{s}", Q(), -Z * 0.023 * blink)
        a0, e, w = arms[s]
        start = root + torso @ (a0 - root)
        end = cup + offset + turn @ (w - cup)
        upper, fore, extra = solve(
            a0, e, w, start, end, s * X * 0.63 - F * 0.64 - Z * 0.93
        )
        key(f"Arm.{s}", torso.inverted() @ upper, torso.inverted() @ extra)
        key(f"Forearm.{s}", upper.inverted() @ fore)
        key(f"Hand.{s}", fore.inverted() @ turn)
        stride = s * run * cos(p)

        hip, knee, ankle = legs[s]
        step = h.P(0, 0.123 * stride, 0.082 * run * max(0, s * sin(p)) ** 2)
        upper, lower, extra = solve(
            hip, knee, ankle, hip + shift, ankle + step, F + s * X * 0.18
        )
        key(f"Thigh.{s}", upper, extra)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    for j in range(5):
        key(
            f"Tail.{j}",
            Q(Y, 0.098 * sin(2 * p - 0.54 * j) + 0.094 * win - 0.113 * hit)
            @ Q(
                X,
                0.072 * cos(p - 0.38 * j) + 0.101 * offer - 0.077 * draw - 0.16 * sink,
            ),
        )


bake(rig, counts, pose)
