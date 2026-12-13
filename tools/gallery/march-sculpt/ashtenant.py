"""Ash Tenant. Blender -- original.glb model.glb. Fingers lock as the kiln slams."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, pi, tau, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import Q, V, X, Y, Z, bake
import harbor_mesh as h
from harbor_mesh import grid, oval, tube, group, joint, path, ease, mix, material, paint

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
parts = [o for o in bpy.context.scene.objects if o.type == "MESH"]
old = next(o for o in parts if o.find_armature())
rig = h.rig = old.find_armature()
assert "door" in rig.data.bones
for obj in parts:
    bpy.data.objects.remove(obj, do_unlink=True)
rig.animation_data_clear()
for act in list(bpy.data.actions):
    bpy.data.actions.remove(act)
rig.matrix_world.identity()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = rig.data.edit_bones
for b in list(bones):
    bones.remove(b)
bones.new("Root")
h.R = X
F = h.F = -Y
rng = random.Random(374)
r = rng.uniform
art = Path(__file__).resolve().parents[3]
skin = h.front = paint(
    "Ashbound clay", art / "assets/bestiary/forms/ashbound/ash-tenant-v1.png"
)
soot = material("Fissure", (0.009, 0.006, 0.006))
black = material("Hearth", (0.002, 0.001, 0.0007))
ash = material("Fray", (0.053, 0.038, 0.029))
grey = material("Kiln dust", (0.143, 0.106, 0.086))
metal = material("Cinder bronze", (0.185, 0.092, 0.047))
metal.metallic = 0.4
coal = material("Dying coal", (0.58, 0.059, 0.004))
ember = material("Match", (0.97, 0.321, 0.014))
# Work in equivalent pixels of the plate. The bind pose is straight on.
D = 270


def P(x, d, y):
    return V((x, -d, 766 - y)) / D


def UV(x, y):
    return (x / 534, 1 - y / 800)


def bulb(c, a, b, z, w, m=skin, patch=(188, 514), n=12, k=8):
    oval(c, X * a / D, F * b / D, Z * z / D, m, w, n, k, UV(*patch))


def line(points, width, w, m=soot, n=10, k=6):
    tube(
        lambda t: path(points, t),
        lambda t: width * (0.94 + 0.06 * cos(38 * t)) / D,
        w,
        m,
        n,
        k,
    )


def thorn(points, width, w, m=grey):
    tube(lambda t: path(points, t), lambda t: width * (1 - t * 0.995) / D, w, m, 8, 7)


root = P(0, 0, 420)
h.root_at(root, P(0, 30, 116))
joint("Kiln", root, P(0, 0, 111), "Root")
h.bones["Head"].parent = h.bones["Kiln"]
joint("Door", P(36, 72, 310), P(-35, 72, 310), "Kiln")
body = group("Kiln")
head = group("Head")
door = group("Door")
legs = {}
sides = (-1, 1)
for s in sides:
    a, k, f = P(s * 48, 0, 414), P(s * 62, 47, 553), P(s * 68, -7, 706)
    legs[s] = a, k, f
    joint(f"Leg.{s}", a, k, "Root")
    joint(f"Knee.{s}", k, f, f"Leg.{s}")
    joint(f"Foot.{s}", f, P(s * 79, 67, 746), f"Knee.{s}")
    joint(f"Arm.{s}", P(s * 83, -2, 148), P(s * 113, 10, 250), "Kiln")
    joint(f"Elbow.{s}", P(s * 113, 10, 250), P(s * 151, 46, 362), f"Arm.{s}")
    joint(f"Hand.{s}", P(s * 151, 46, 362), P(s * 151, 50, 407), f"Elbow.{s}")
    joint(f"Grip.{s}", P(s * 151, 50, 404), P(s * 151, 68, 447), f"Hand.{s}")
    joint(f"Tag.{s}", P(s * 71, 22, 201), P(s * 71, 22, 329), "Kiln")
    joint(f"Shroud.{s}", P(s * 31, -31, 407), P(s * 31, -31, 562), "Root")
h.sculpt()


# Profile lines run crown to toe. UVs sample the same patch on the return
# with a slightly offset grain so the painted cracks wrap under each limb.
def shaft(rows, w, bands=(), n=36, k=22):
    def surface(t, v, extra=0):
        x, d, y, a, b, u, l, du = h.profile(rows, t)
        c = cos(tau * v)
        sn = sin(tau * v)
        chip = sin(29 * t + 6 * tau * v) * cos(49 * t - 3 * tau * v) * 0.042
        return (
            P(x + sn * (a * (1 + chip) + extra), d + c * (b * (1 + chip) + extra), y),
            w(t) if callable(w) else w,
            UV(u + du * (0.89 * sn + 0.09 * c), l),
        )

    grid(n, k, surface, skin, True)
    for start, end in bands:
        for i in range(3):
            a = start + i * 0.024
            b = end + i * 0.019
            tube(
                lambda t: surface(a + (b - a) * t, t * 1.41 + i * 0.084, 1)[0],
                (0.98 if i == 0 else 0.58) / D,
                lambda t: surface(a + (b - a) * t, 0)[1],
                soot,
                30,
                5,
            )
    return surface


# Open the torso along the breastbone. Both edges meet the arched stone
# lining rather than burying a black plane behind a projecting frame.
def flank(t, v):
    y = 74 + 383 * t
    a, b = h.profile(
        [
            (12, 15),
            (64, 48),
            (90, 62),
            (80, 60),
            (75, 58),
            (76, 56),
            (76, 51),
            (79, 48),
            (12, 11),
        ],
        t,
    )
    gap = 53 * ease((y - 130) / 49) * ease((451 - y) / 32)
    angle = (v - 0.5) * (tau - 2 * gap / max(a, 1))
    angle = -angle + pi
    c, s = cos(angle), sin(angle)
    rough = (
        1
        + 0.024 * sin(14 * angle + 11 * t)
        + 0.017 * sin(9 * angle - 37 * t)
        + 0.018 * cos(62 * t)
    )
    p = P(a * s * rough, b * c * rough - 6 + 19 * max(c, 0) ** 3, y)
    return p, body, UV(318 + 10 * s + 3 * c, 142 + 250 * t + 8 * sin(angle * 4))


grid(74, 70, flank, skin)


def arch(v, a, depth, bottom):
    # Clockwise as seen from the front, recessed arch at the top.
    if v < 0.34:
        x, y = -a, bottom - (bottom - 196) * v / 0.34
    elif v < 0.56:
        angle = pi * (v - 0.34) / 0.22
        x, y = -a * cos(angle), 196 - a * sin(angle)
    elif v < 0.90:
        x, y = a, 196 + (bottom - 196) * (v - 0.56) / 0.34
    else:
        x, y = a * (1 - 20 * (v - 0.90)), bottom
    return P(x, depth, y)


def stone(u, v):
    a, d, b = h.profile(
        [
            (64, 13, 439),
            (60, 53, 433),
            (53, 63, 429),
            (42, 68, 418),
            (37, 64, 410),
            (36, 48, 410),
            (32, -20, 405),
            (31, -31, 404),
            (0, -34, 297),
        ],
        u,
    )
    p = arch(v, a, d, b)
    x, y = p.x * D, 766 - p.z * D
    return p, body, UV(255 + x * 0.97, min(y, 424))


grid(12, 120, lambda u, v: stone(u * 0.50, v), skin, True)
grid(9, 120, lambda u, v: stone(0.5 + 0.5 * u, v), black, True)
# Voussoirs and jambs with individually chipped chamfers.
for i, j, n in [(0, 0.34, 7), (0.34, 0.56, 11), (0.56, 0.9, 7), (0.90, 1, 5)]:
    for q in range(n):
        depth = r(69, 72)

        def brick(u, v):
            a, d = h.profile(
                [
                    (55, 57),
                    (55, depth - 3),
                    (52, depth),
                    (40, depth),
                    (37, depth - 2),
                    (37, 57),
                    (55, 57),
                ],
                u,
            )
            p = arch(
                i + (j - i) * (q + 0.023 + 0.954 * v) / n,
                a,
                d - 4 * (abs(2 * v - 1) ** 8) + 0.515 * sin(16 * v + q),
                410 + (a - 37) * 0.86,
            )
            return p, body, UV(255 + p.x * D * 0.93, 766 - p.z * D)

        grid(8, 7, brick, skin, True)
        for end in (0, 1):
            grid(
                8,
                1,
                lambda u, v: (
                    brick(u, end)[0].lerp(
                        arch(i + (j - i) * (q + end) / n, 47, 61, 417), v
                    ),
                    body,
                    (0, 0),
                ),
                ash,
                end == 0,
            )
for s in sides:
    for i in range(7):
        y = 211 + i * 29
        line([P(34 * s, d, y + sin(i + d)) for d in (-24, 0, 26, 51)], 0.9, body, ash)
        for j in range(3):
            y = r(390, 404)
            bulb(
                P(r(-30, 30), r(-22, 48), y),
                r(1, 4),
                3,
                2,
                body,
                rng.choice([ash, metal, coal, ember]),
                n=7,
                k=4,
            )
    line([P(s * 29, -22, 205 + i * 22) for i in range(10)], 1, body, metal)


# Framed iron slab on two hinge pins. Map the visible forged edge from
# the plate and fit the wider panel from the shadowed side of the niche.
def slab(t, v):
    x, d = h.profile(
        [
            (36, 67),
            (38, 73),
            (35, 78),
            (-31, 78),
            (-35, 75),
            (-35, 68),
            (-33, 65),
            (35, 65),
            (36, 67),
        ],
        v,
    )
    return P(x, d, 196 + 214 * t), door, UV(264 + (x + 35) * 0.28, 197 + 211 * t)


grid(26, 24, slab, skin)
for e in (0, 1):
    grid(
        1,
        24,
        lambda t, v: (slab(e, v)[0].lerp(P(1, 71, 196 + 214 * e), t), door, (0, 0)),
        ash,
        e == 1,
    )
for x in (-31, 33):
    line([P(x, 79, 197), P(x, 79, 409)], 1.6, door, metal)
for y in (207, 226, 377, 397):
    line([P(-33, 79, y), P(33, 79, y)], 2.7, door, ash)
    for x in (-29, -16, 1, 17, 30):
        bulb(P(x, 81, y), 1.5, 1.5, 1.5, door, metal, n=7, k=4)
    line([P(36, 72, y - 8), P(36, 72, y + 8)], 4, body, metal)
tube(
    lambda t: P(-23 + 7 * sin(t * tau), 82, 305 + 11 * cos(t * tau)),
    1.65 / D,
    door,
    metal,
    18,
    7,
)
bulb(P(-23, 81, 294), 3, 4, 4, door, ash)
# Posterior ribs rise from a fused chain of vertebrae. Vary rib pitch and
# terminate each in a fork beneath the charred shoulder mantle.
for i in range(13):
    y = 134 + 21 * i
    d = -61 + 8 * ((i - 5) / 7) ** 2
    bulb(P(0, d, y), 13, 14, 14, body, skin, (337, 314))
    thorn([P(0, d - 7, y), P(0, d - 22, y + 2), P(0, d - 25, y + 11)], 7, body, ash)
    for s in sides:

        def rib(t):
            a = pi + s * t * 2.07
            return flank(
                (y - 74 + 28 * sin(t * pi) + 15 * t) / 383, 0.5 - (a - pi) / 5.1
            )[0] + P(4 * sin(a), 4 * cos(a), 766)

        tube(
            rib,
            lambda t: (7.4 - 3 * t + 1.7 * cos(t * 9)) / D,
            body,
            skin,
            19,
            8,
            lambda t, v: UV(187 + 7 * cos(v * tau), 495 + 47 * t + 6 * sin(tau * v)),
        )
        thorn([rib(0.45), rib(0.48) - Z * 0.042, rib(0.56) - Z * 0.088], 5, body, ash)
for s in sides:
    for j in range(6):
        a = 1.36 + j * 0.25
        points = [
            P(
                s * (37 + k * 10) * sin(a + k * 0.135),
                (37 + 10 * k) * cos(a + k * 0.135) - 9,
                87 + 9 * k + 7 * sin(a * 6 + k * 0.39),
            )
            for k in range(6)
        ]
        line(points, 2.1, body, soot)
    for j in range(4):
        line(
            [
                P(s * (34 + 8 * j), 28, 103),
                P(s * (39 + 8 * j), 47, 119),
                P(s * (46 + 7 * j), 52, 147 + 5 * j),
            ],
            1.8,
            body,
            ash,
        )
for i in range(7):
    tube(
        lambda t: P(
            (46 + 5 * i) * sin(tau * t),
            (42 + 4 * i) * cos(tau * t) - 9,
            87
            + 8 * i
            + 13 * cos(tau * t)
            + 6 * sin(7 * tau * t + i * 0.45)
            + 2 * cos(12 * tau * t + i),
        ),
        (10 - i * 0.4) / D,
        body,
        skin,
        59,
        10,
        lambda t, v: UV(
            306 + 10 * sin(v * tau), 115 + 14 * cos(5 * tau * t) + 8 * cos(tau * v)
        ),
    )

# The Tenant has a cracked, bowed skull and sealed lips.
shaft(
    [
        (0, 27, 81, 13, 17, 253, 81, 9),
        (0, 30, 117, 23, 23, 250, 103, 15),
        (0, 19, 147, 25, 14, 252, 133, 14),
    ],
    body,
)
shaft(
    [
        (0, 51, 42, 0.2, 0.2, 244, 44, 1),
        (0, 51, 46, 16, 18, 244, 47, 13),
        (0, 52, 58, 28, 27, 244, 59, 24),
        (0, 54, 78, 31, 31, 244, 78, 28),
        (0, 60, 95, 26, 25, 245, 95, 22),
        (0, 66, 104, 23, 17, 245, 104, 21),
        (0, 69, 121, 16, 14, 246, 121, 13),
        (0, 75, 130, 8, 8, 247, 127, 7),
        (0, 76, 132, 0.3, 0.2, 247, 128, 1),
    ],
    head,
    n=50,
    k=44,
)
for s in sides:
    bulb(P(s * 29, 42, 84), 4, 6, 10, head, skin, (232, 94))
    bulb(P(s * 12, 82, 101), 9, 4, 5, head, soot)
    bulb(P(s * 12, 85, 102), 4, 2, 1, head, metal)
    line(
        [P(s * 3, 87, 102), P(s * 9, 87, 98), P(s * 17, 83, 96), P(s * 23, 75, 93)],
        3.6,
        head,
        ash,
    )
    line([P(s * 5, 83, 114), P(s * 16, 80, 108), P(s * 21, 76, 103)], 3, head, ash)
    bulb(P(s * 3, 87, 111), 1.6, 1, 2, head, soot)
    for j in range(3):
        x = s * (3 + 3 * j)
        line([P(x, 83, 116), P(x, 85, 120), P(x, 82, 124)], 0.68, head, ash)
thorn([P(0, 83, 99), P(0, 89, 108), P(0, 89, 114)], 5, head, grey)
line([P(-12, 80, 117), P(-5, 84, 119), P(4, 84, 120), P(12, 79, 118)], 1, head)
line(
    [
        P(7, 30, 50),
        P(10, 53, 44),
        P(5, 66, 47),
        P(3, 78, 59),
        P(-1, 84, 72),
        P(2, 85, 78),
        P(-1, 86, 94),
        P(1, 86, 99),
    ],
    0.67,
    head,
    n=34,
)
for s in sides:
    # Wrap a torn cowl around each shoulder and trail burnt strands down
    # the back. Arc length varies across each strip to cut ragged hems.
    for i in range(8):
        a = 1.12 + i * 0.16
        length = r(199, 451)

        def strip(t, v):
            angle = a + (v - 0.5) * 0.22 + 0.042 * sin(8 * t + i)
            y = 114 + length * t + t**4 * (6 * sin(13 * v + i) + 23 * cos(6 * v + i))
            width = (
                68 + 26 * sin(min(1, t * 4) * pi * 0.83) + 4 * cos(3 * pi * v + 8 * t)
            )
            p = P(
                s * width * sin(angle), width * cos(angle) - 12 - 6 * sin(9 * t + i), y
            )
            return (
                p,
                mix("Kiln", f"Shroud.{s}", ease((y - 390) / 45)),
                UV(329 + 12 * v, 334 + 95 * t),
            )

        grid(21, 6, strip, skin, s == 1)
        for v in (0.11, 0.78):
            pts = [strip(0.93, v)[0], strip(1, v)[0]]
            pts.append(pts[-1] + P(r(-5, 5), 4, 766 + r(7, 36)))
            thorn(pts, 0.86, strip(1, v)[1], soot)

    # Arms, grip and independent tibial wraps.
    def limb_weight(t):
        return mix(f"Arm.{s}", f"Elbow.{s}", ease((t - 0.387) / 0.18))

    shaft(
        [
            (s * x, d, y, a, a * 0.95, u, y, a * 0.74)
            for x, d, y, a, u in [
                (77, -4, 116, 5, 341),
                (84, -4, 140, 27, 351),
                (92, -4, 171, 24, 354),
                (105, 7, 214, 18, 361),
                (113, 10, 248, 17, 369),
                (120, 15, 272, 21, 382),
                (133, 27, 304, 18, 389),
                (146, 42, 345, 13, 399),
                (151, 46, 370, 14, 405),
            ]
        ],
        limb_weight,
        [(0.07, 0.34), (0.32, 0.51), (0.49, 0.81), (0.74, 0.94), (0.86, 0.95)],
        n=52,
    )
    hand = group(f"Hand.{s}")
    grip = group(f"Grip.{s}")
    bulb(P(151 * s, 47, 384), 18, 15, 32, hand, skin, (395, 386), 18, 14)
    for j in range(5):
        x = 135 + 9 * j
        y = 438 + 15 * sin(pi * j / 4)
        pts = [
            P((144 + j * 4) * s, 56, 370),
            P(x * s, 56, 399),
            P((x + 2) * s, 54, 426),
            P((x + 1) * s, 65, y - 5),
            P((x - 1) * s, 74, y),
        ]
        if j == 0:
            pts = [
                P(149 * s, 57, 368),
                P(136 * s, 61, 379),
                P(126 * s, 67, 389),
                P(119 * s, 75, 404),
                P(117 * s, 76, 415),
            ]

        def knuckle(t):
            return mix(f"Hand.{s}", f"Grip.{s}", ease((t - 0.19) / 0.19) if j else 0)

        tube(
            lambda t: path(pts, t),
            lambda t: (5.6 + 1 * cos(24 * t) - 2.65 * t) / D,
            knuckle,
            skin,
            24,
            8,
            lambda t, v: UV(399 + 4 * cos(v * tau), 365 + t * 57),
        )
        for k in [1, 2, 3]:
            bulb(pts[k], 5, 5, 6, knuckle(k / 4), skin, (400, 391), 8, 5)
        thorn(
            [pts[-1] - F * 0.012, pts[-1] + F * 0.012, pts[-1] + F * 0.035 + Z * 0.007],
            3.7,
            knuckle(1),
            grey,
        )

    def leg_weight(t):
        return mix(f"Leg.{s}", f"Knee.{s}", ease((t - 0.43) / 0.14))

    shaft(
        [
            (s * x, d, y, a, a * 1.19, u, y, a * 0.82)
            for x, d, y, a, u in [
                (47, 0, 391, 14, 307),
                (50, 0, 427, 29, 303),
                (53, 11, 466, 28, 302),
                (57, 30, 507, 24, 306),
                (62, 47, 553, 19, 308),
                (64, 30, 584, 22, 314),
                (65, 13, 613, 23, 315),
                (67, -1, 651, 16, 318),
                (68, -7, 689, 13, 319),
                (68, -7, 716, 15, 317),
            ]
        ],
        leg_weight,
        [(0.15, 0.32), (0.34, 0.48), (0.46, 0.58), (0.56, 0.81), (0.79, 0.96)],
        n=53,
    )
    bulb(P(s * 62, 62, 552), 16, 12, 23, leg_weight(0.5), skin, (188, 538))
    foot = group(f"Foot.{s}")
    for x, d, y, a, b, z in [
        (68, -7, 729, 19, 24, 32),
        (72, 9, 739, 20, 28, 25),
        (79, 33, 748, 24, 26, 18),
    ]:
        bulb(P(s * x, d, y), a, b, z, foot, skin, (310, 731), 16, 12)
    for j in range(5):
        x = 61 + j * 9
        end = P(s * (x + j * 1.5), 78 - j * 4, 759)
        tube(
            lambda t: path(
                [P(s * 69, 3, 703), P(s * x, 36, 735), P(s * x, 54, 751), end], t
            ),
            lambda t: (2 + 4 * ease(t * 2) + 0.86 * cos(11 * t)) / D,
            foot,
            skin,
            18,
            8,
            lambda t, v: UV(306 + 4 * sin(v * tau), 711 + t * 40),
        )
        bulb(end, 6, 9, 7, foot, skin, (306, 743), 10, 6)
        thorn(
            [end + Z * 0.008, end + F * 0.033 + Z * 0.012, end + F * 0.067 - Z * 0.014],
            4,
            foot,
            grey,
        )
    for j, (x, d, y) in enumerate(
        [(75, 57, 150), (75, 39, 288), (72, 54, 414), (43, -96, 230)]
    ):
        w = group(f"Tag.{s}") if j == 1 else body
        anchors = [
            P(68 * s, 33, 113),
            P(68 * s, 44, 180),
            P(62 * s, 31, 376),
            P(29 * s, -55, 148),
        ]
        line(
            [anchors[j], P(x * s, d - 3 if j != 3 else d + 2, y - 15), P(x * s, d, y)],
            1.55,
            w,
            n=18,
        )
        if j == 3:
            line(
                [
                    P(0, -70, 216),
                    P(20 * s, -83, 214),
                    P(43 * s, -96, 228),
                    P(54 * s, -56, 260),
                ],
                1.44,
                body,
            )

        def tag(t, v):
            a = tau * v
            return (
                P(
                    s * x + 10 * sin(a) * (1 - 0.37 * (2 * t - 1) ** 10) + s * 3 * t,
                    d + 3 * cos(a),
                    y + 42 * t,
                ),
                w,
                UV(350 + 7 * sin(a), 162 + t * 35),
            )

        grid(10, 10, tag, skin, True)
        for end in (0, 1):
            grid(
                1,
                10,
                lambda t, v: (
                    tag(end, v)[0].lerp(P(s * x, d, y + 42 * end), t),
                    w,
                    (0, 0),
                ),
                ash,
                end == 0,
            )
        tube(
            lambda t: P(s * x, d + 5 * sin(t * tau), y - 3 + 9 * cos(t * tau)),
            1.42 / D,
            w,
            metal,
            15,
            6,
        )
        for k in range(3):
            base = P(s * x - 4, d + (3 if j != 3 else -3), y + 14 + k * 5)
            line([base, base + X * 0.033 + Z * 0.007], 0.74, w, soot, n=3)
# The apron hangs in a descending chevron with loose fibre ends.
for i in range(-4, 5):
    length = 192 - abs(i) * 30 + r(-15, 17)

    def cloth(t, v):
        x = (i + v - 0.5) * 14 * (1 - t * 0.7)
        y = 420 + length * t + 14 * t**3 * sin(16 * v + i) + 19 * cos(i * 0.52)
        p = P(x, 62 + 4 * cos(8 * v + i) + 9 * sin(6 * t + i), y)
        return p, group("Root"), UV(247 + x * 0.81, 428 + t * 152)

    grid(17, 7, cloth, skin, True)
    for j in range(3):
        v = r(0.03, 0.92)
        thorn(
            [cloth(0.93, v)[0], cloth(1, v)[0], cloth(1, v)[0] - Z * r(0.022, 0.107)],
            1.1,
            group("Root"),
            ash,
        )
h.finish("Ash Tenant")


def pose(name, t, p, key, beat):
    def a(i, j, k, l):
        return beat("Attack", i / 84, j / 84, k / 84, l / 84)

    run = float(name == "Move")
    wind = a(1, 23, 23, 40)
    slam = a(24, 42, 45, 77)
    grip = a(38, 47, 54, 73)
    fling = a(9, 31, 44, 60)
    hit = beat("Hit", 0, 0.28, 0.34, 0.91)
    fall = beat("Yield", 0.052, 0.87)
    win = beat("Victory", 0.05, 0.43, 0.72, 0.97)
    wave = sin(p)
    shift = h.P(
        0.045 * run * wave,
        0.245 * slam - 0.099 * wind - 0.083 * hit,
        -0.038
        + 0.012 * wave
        - 0.049 * run * cos(p) ** 2
        - 0.105 * wind
        - 0.132 * slam
        - 0.096 * hit
        - 0.318 * fall,
    )
    key("Root", Q(), shift)
    key(
        "Kiln",
        Q(Z, 0.096 * run * cos(p) + 0.19 * wind - 0.19 * hit + 0.029 * wave)
        @ Q(
            X,
            0.029
            + 0.039 * wave
            + 0.441 * slam
            - 0.201 * wind
            - 0.189 * hit
            + 0.566 * fall
            - 0.118 * win,
        ),
    )
    key(
        "Head",
        Q(Z, 0.105 * wave + 0.441 * hit)
        @ Q(X, 0.069 * wave - 0.293 * slam - 0.683 * win - 0.35 * wind + 0.19 * fall),
    )
    key(
        "Door",
        Q(
            Z,
            1.065
            + 0.141 * wave
            + 1.21 * fling
            - 0.99 * grip
            + 0.91 * win
            - 0.81 * fall
            - 0.58 * hit
            + 0.16 * run * sin(2 * p),
        ),
    )
    for s in sides:
        sw = s * run * cos(p)
        key(f"Tag.{s}", Q(X, 0.082 * wave - 0.27 * fling + 0.183 * grip + sw * 0.167))
        key(
            f"Shroud.{s}",
            Q(
                X,
                0.083 * sin(p + s)
                + 0.224 * sw
                + 0.161 * slam
                - 0.11 * hit
                + 0.64 * fall,
            ),
        )
        key(
            f"Arm.{s}",
            Q(Z, s * (-0.285 * slam + 0.25 * wind))
            @ Q(
                X,
                -0.08 * wave
                - 0.346 * sw
                - 0.96 * wind
                - 1.203 * slam
                - 0.361 * hit
                - 1.992 * win
                + 0.35 * fall,
            )
            @ Q(
                Y,
                s
                * (
                    -0.047 * wave
                    - 0.735 * wind
                    + 0.181 * slam
                    - 0.29 * hit
                    - 0.56 * win
                ),
            ),
        )
        key(
            f"Elbow.{s}",
            Q(
                X,
                -0.103
                - 0.134 * run
                + 0.66 * wind
                - 0.372 * slam
                - 0.417 * hit
                - 0.64 * win
                + 0.18 * fall,
            ),
        )
        key(
            f"Hand.{s}", Q(X, 0.13 * sin(p + s) - 0.3 * wind + 0.28 * slam - 0.16 * win)
        )
        key(
            f"Grip.{s}",
            Q(
                X,
                -0.15
                - 0.168 * sin(p + s)
                + 0.25 * wind
                - 0.74 * grip
                - 0.68 * hit
                - 0.78 * fall
                - 0.55 * win,
            ),
        )
        hip, knee, heel = legs[s]
        foot = h.P(0, 0.19 * sw, 0.106 * run * max(0, s * sin(p)) ** 2)
        top, lower, extra = h.solve(
            hip, knee, heel, hip + shift, heel + foot, F + s * 0.226 * X
        )
        key(f"Leg.{s}", top, extra)
        key(f"Knee.{s}", top.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())


bake(rig, (114, 46, 84, 24, 92, 72), pose)
