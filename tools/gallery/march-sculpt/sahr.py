"""Sahr the Red. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the back of the cope, sleeves and train independently.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp, atan2
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new("Sahr", bpy.data.armatures.new("Scrivener of Open Wounds"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Sealed parchment", bpy.data.meshes.new("Ada"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(2931)
rand = rng.uniform
panel = paint(
    "Ada's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/sahr_the_red.png",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.92
shader.inputs["Specular IOR Level"].default_value = 0.148


def enamel(name, color, metal=0, rough=0.58, light=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if light:
        m.use_nodes = True
        s = m.node_tree.nodes["Principled BSDF"]
        s.inputs["Base Color"].default_value = (*color, 1)
        s.inputs["Emission Color"].default_value = (*color, 1)
        s.inputs["Emission Strength"].default_value = light
    return m


soot = enamel("Wick", (0.014, 0.008, 0.006))
coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.038, 0.031, 0.029), 0.63, 0.49)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
seal = enamel("Vermilion wax", (0.194, 0.009, 0.004), rough=0.277)
red = enamel("Parchment edge", (0.318, 0.019, 0.008), rough=0.445)
fold = enamel("Blood velvet", (0.103, 0.004, 0.002))
lining = enamel("Old claret", (0.039, 0.003, 0.002))
paper = enamel("Cream", (0.566, 0.367, 0.217))
skin = enamel("Carmine", (0.196, 0.036, 0.014))
scab = enamel("Rind", (0.089, 0.013, 0.011))
nail = enamel("Ink", (0.024, 0.01, 0.014), 0.14, 0.381)
toe = enamel("Oxide", (0.076, 0.032, 0.016))
talon = enamel("Ridge", (0.155, 0.072, 0.036))
eye = enamel("Oxblood", (0.066, 0.003, 0.002), 0.17, 0.22)
bright = enamel("Glass bead", (0.89, 0.44, 0.241), light=1.24)
S = 775


def world(p):
    x, y, d = p
    return V(((x - 412) / S, -d / S, (1472 - y) / S))


def blend(a, b, t):
    return a * (1 - t) + b * t


def peak(t, mid, width):
    return exp(-(((t - mid) / width) ** 2))


def grid(name, fn, n, m, mat, uvfn=None):
    obj = b.grid(name, lambda u, v: world(fn(u, v)), n, m, mat)
    if uvfn:

        def texture(i):
            u = (i % (n + 1)) / n
            v = (i // (n + 1)) / m
            x, y = uvfn(u, v)
            return x / 1024, 1 - y / 1536

        uv(obj, texture)
    return obj


def orb(p, rx, ry, rd, mat, n=10):
    x, y, z = p
    grid(
        "Drop",
        lambda u, v: (
            x + rx * cos(tau * u) * sin(pi * v),
            y - ry * cos(pi * v),
            z - rd * sin(tau * u) * sin(pi * v),
        ),
        n,
        max(4, n // 2),
        mat,
    )


def curve(points):
    pts = list(map(V, points))

    def at(t):
        f = max(0, min(0.999999, t)) * (len(pts) - 1)
        i = int(f)
        u = f - i
        a, c, d, e = (
            pts[max(i - 1, 0)],
            pts[i],
            pts[i + 1],
            pts[min(i + 2, len(pts) - 1)],
        )
        return c + 0.5 * u * (
            (d - a) + u * (2 * a - 5 * c + 4 * d - e + u * (-a + 3 * c - 3 * d + e))
        )

    return at


def line(fn, r, mat, n=16, m=6):
    if not callable(fn):
        fn = curve(fn)
    if m <= 6:
        n = max(3, round(n * 0.86))
        m = max(4, m - 1)
    if not callable(r):
        start, end = r if isinstance(r, tuple) else (r, r)
        r = lambda t: blend(start, end, t)
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (V(fn(min(1, t + 0.0001))) - V(fn(max(0, t - 0.0001)))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def section(t, v):
        u, w = frame[round(t * n)]
        return V(fn(t)) + r(t) * (u * cos(tau * v) + w * sin(tau * v))

    return grid("Thread", section, n, m, mat)


def hoop(fn, rad, mat, n=32, m=6):
    line(fn, rad, mat, n, m)


def rows(data, v):
    f = v * (len(data) - 1)
    i = min(int(f), len(data) - 2)
    return [blend(x, y, f - i) for x, y in zip(data[i], data[i + 1])]


def profile(name, data, mat, uvfn=None, n=36, modify=None):
    def fn(t, v):
        x, y, d, rx, rd = rows(data, v)
        a = tau * t
        if modify:
            return modify(a, v, x, y, d, rx, rd)
        return (x + rx * sin(a), y, d + rd * cos(a))

    return grid(name, fn, n, len(data) - 1, mat, uvfn)


bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
bones = rig.data.edit_bones


def joint(name, p, parent=None, end=None):
    bone = bones.new(name)
    bone.head = world(p)
    bone.tail = world(end) if end is not None else bone.head + Z * 0.088
    if parent:
        bone.parent = bones[parent]


# Each long arm has its own shoulder and forearm, with heavy silk dropping
# from the elbow. The lower pair sit anterior to the billowing sleeves.
root = (412, 699, 0)
chest = (412, 548, 0)
skull = (433, 173, 93)
joint("Root", root)
joint("Spine", chest, "Root")
joint("Head", skull, "Spine")
joint("Jaw", (511, 151, 169), "Head")
hook = (625, 191, 230)
joint("Halo", hook, "Head")
joint("Gibbet", (625, 242, 230), "Halo")
arms = {
    "": {
        -1: ((297, 310, 17), (164, 468, 98), (95, 352, 226)),
        1: ((515, 324, -37), (651, 453, 16), (796, 312, 115)),
    },
    "Lower ": {
        -1: ((298, 443, 67), (225, 554, 168), (138, 605, 328)),
        1: ((512, 448, 41), (616, 585, 150), (765, 606, 251)),
    },
}
for level, pair in arms.items():
    for s, (a, k, h) in pair.items():
        t = "." + str(s)
        joint(level + "Arm" + t, a, "Spine", k)
        joint(level + "Forearm" + t, k, level + "Arm" + t, h)
        joint(level + "Hand" + t, h, level + "Forearm" + t)
        joint(level + "Sleeve" + t, k, level + "Arm" + t)
        if level:
            joint("Curl" + t, (h[0] + s * 57, h[1] + 29, h[2] + 36), level + "Hand" + t)
joint("Quill", (119, 267, 242), "Hand.-1")
joint("Paper", (903, 328, 139), "Hand.1")
joint("Seal", (892, 439, 153), "Paper")
joint("Writ", (892, 439, 153))
joint("Edict", (892, 439, 153), "Writ")
for s in (-1, 1):
    joint("Foot." + str(s), (388 + s * 108, 1331, -s * 85), "Root")
for i in range(8):
    joint("Skirt." + str(i), chest, "Root")
joint("Stole", (375, 422, 170), "Spine")
F = V((0.856, 0, 0.517))
R = V((0.517, 0, -0.856))
D = V((0, 1, 0))


def skull_at(t, y=0, r=0):
    return V((491, 125, 149)) + F * t + D * y + R * r


def socket(s):
    return skull_at(19, -2, s * 61)


tears = {}
for s in (-1, 1):
    a = socket(s)
    pts = [
        a + D * 8,
        a + D * 43 + R * (s * 4),
        V((536 + s * 44, 288, 211 - s * 62)),
        V((528 + s * 48, 462, 263 - s * 28)),
        V((521 + s * 54, 677, 299)),
        V((514 + s * 56, 899, 330)),
        V((525 + s * 61, 1117, 358)),
        V((550 + s * 65, 1328, 388)),
        V((599 + s * 79, 1466, 418)),
        V((598 + s * 84, 1462, 504)),
    ]
    tears[s] = pts
    for i, p in enumerate(pts[:-1]):
        joint(f"Tear.{s}.{i}", p, "Head" if i == 0 else f"Tear.{s}.{i-1}")
bpy.ops.object.mode_set(mode="OBJECT")


def baton(fn, r, tex, n=24, m=14):
    # Swept oval with continuous material around the whole limb.
    frame = []
    for i in range(n + 1):
        t = i / n
        d = (fn(min(1, t + 0.0001)) - fn(max(0, t - 0.0001))).normalized()
        u = d.orthogonal().normalized() if not i else prev.rotation_difference(d) @ u
        frame.append((u, u.cross(d)))
        prev = d

    def point(t, v):
        u, w = frame[round(t * n)]
        return fn(t) + r(t, v) * (u * cos(tau * v) + w * sin(tau * v))

    grid("Coursing folds", point, n, m, panel, tex)
    return point


b.bone = "Head"
# Sinews fan upward from the open hood toward the base of the skull.
neck = curve(
    [(348, 290, 8), (363, 240, 16), (409, 203, 57), (435, 152, 101), (456, 129, 120)]
)
skin_at = baton(
    neck,
    lambda t, v: 38 + 15 * cos(pi * t) ** 2 + 2.4 * sin(47 * v + 3 * t),
    lambda t, v: (336 + 94 * t + 14 * sin(tau * v), 253 - 91 * t),
    36,
    39,
)
for j in range(24):
    u = j / 24 + rand(-0.043, 0.043)
    amp = rand(0.013, 0.079)
    start = rand(0.08, 0.53)
    line(
        lambda t: skin_at(start + t * (0.97 - start), u + amp * sin(4 * t + j)),
        lambda t: (2.12 + 0.68 * sin(13 * t + j)) * sin(pi * t),
        skin if j % 4 else scab,
        13,
    )
# Cross sections are ordered from nape to hook. Lateral spacing narrows
# ahead of the eye ridges. The lower mandible hinges below the nostrils.
sections = [
    (-83, -6, 2, 2),
    (-74, -6, 31, 27),
    (-57, -6, 52, 49),
    (-24, -4, 61, 60),
    (4, -2, 55, 64),
    (22, 1, 47, 62),
    (38, 6, 39, 57),
    (50, 8, 33, 47),
    (67, 11, 23, 39),
    (91, 15, 18, 29),
    (110, 21, 13, 21),
    (131, 28, 6, 13),
    (149, 43, 4, 8),
    (156, 60, 3, 5),
    (157, 72, 1, 1),
]


def face_at(t, u):
    f, y, h, r = rows(sections, t)
    a = u * tau
    grain = (0.72 * sin(19 * a + t * 18) + 1.23 * sin(t * 44 + a * 9)) * sin(pi * t)
    return skull_at(f, y - (h + grain) * cos(a), (r + grain) * sin(a))


def cheek_uv(t, v):
    f, y, h, r = rows(sections, t)
    x = 491 + 0.856 * f - 17 * abs(sin(v * tau))
    if 483 < x < 513:
        x = 483 + (x - 483) * 0.22
    return min(624, max(426, x)), max(77, min(157, 122 + y - 0.78 * h * cos(v * tau)))


grid("Cheek and keratin", face_at, 56, 55, panel, cheek_uv)
for s in (-1, 1):
    # Overlapping plated edges define the lower beak.
    for j in range(5):

        def beakline(t):
            f = 38 + 116 * t
            _, y, h, r = rows(
                [
                    (0, 9, 0, 55),
                    (0, 14, 0, 36),
                    (0, 20, 0, 24),
                    (0, 31, 0, 13),
                    (0, 55, 0, 4),
                ],
                t,
            )
            return skull_at(f, y + 5.3 + j * 2.45, r * s)

        line(
            beakline,
            lambda t: (2.53 if j == 2 else 1.56) * (1 - 0.77 * t),
            soot if j == 2 else (scab if j < 2 else toe),
            26,
        )
    # Fleshy socket, bright oxblood iris, recessed pupil and wet lower lid.
    ctr = socket(s) + D * 0.77
    out = R * s

    def disk(q, a, r):
        return ctr + out * q + F * (r * cos(a)) + D * (r * sin(a))

    for lift, r, mat in [
        (1, 14, scab),
        (3, 11.7, skin),
        (4, 9.84, soot),
        (5, 8.95, eye),
        (6.8, 7.02, soot),
    ]:
        grid(
            "Eye",
            lambda u, v: disk(lift + r * 0.43 * cos(pi * v), u * tau, r * sin(pi * v)),
            19,
            12,
            mat,
        )
    orb(ctr + out * 10 + F * 2 - D * 3, 1.96, 1.74, 1.74, bright, 9)
    for j in range(4):
        line(
            lambda t: disk(5.4 - 1.9 * j, pi + pi * t, 10.88 + 4.32 * j)
            - F * (9 * j * (1 - t) ** 2),
            lambda t: (2.8 + 1.6 * j) * sin(pi * t) ** 0.58,
            skin if not j % 2 else scab,
            16,
        )
    for j in range(5):
        line(
            lambda t: skull_at(
                -49 + 52 * t,
                8 + 5 * j + 4 * sin(5 * t + j),
                s * (49 - 2 * j + 14 * sin(t * 1.77)),
            ),
            lambda t: (1.97 - j * 0.25) * sin(pi * t),
            scab if j % 2 else skin,
            13,
        )
    # Slit nostril at the break in the bill.
    for k in (0, 1):
        line(
            lambda t: skull_at(73 + 22 * t, 2 + t * 11, s * (34 - t * 7 + k)),
            lambda t: (6 if k == 0 else 3.21) * sin(pi * t),
            skin if k == 0 else soot,
            12,
        )
    # Ribbed horn sheaths become translucent umber at the curled tips.
    horn = curve(
        [
            skull_at(-25, -21, 30 * s),
            skull_at(-69, -55, 77 * s),
            skull_at(-111, -85, 115 * s),
            skull_at(-163, -97, 131 * s),
            skull_at(-223, -73, 135 * s),
            skull_at(-245, -22, 133 * s),
            skull_at(-223, 8, 126 * s),
            skull_at(-186, 1, 120 * s),
        ]
    )
    orb(skull_at(-28, -27, 34 * s), 35, 34, 34, scab, 18)

    def hornr(t, v=0):
        return (35 * (1 - t) ** 1.45 + 0.8) * (
            1 + 0.079 * sin(t * 154) + 0.069 * sin(v * 43 + t * 3)
        )

    baton(
        horn,
        hornr,
        lambda t, v: (
            399 - 119 * t + 13 * cos(v * tau),
            61 - 25 * sin(t * pi) + 7 * sin(v * tau),
        ),
        98,
        20,
    )
    for j in range(23):
        t0 = (j + 1) / 25
        line(
            lambda t: horn(t0 - 0.007 + t * 0.014),
            lambda t: hornr(t0) * (0.905 + 0.092 * sin(t * pi)),
            toe if j % 3 else nail,
            5,
            10,
        )
    for j in range(43):
        base = skull_at(rand(-77, -44), rand(-23, 26), rand(21, 39) * s)
        line(
            [
                base,
                base - F * 11 + D * 4 + R * 6 * s,
                base - F * rand(19, 34) + R * rand(10, 21) * s + D * rand(-5, 24),
            ],
            (1.35, 0.08),
            scab if j % 3 else nail,
            5,
            4,
        )
b.bone = "Jaw"
line(
    [skull_at(17, 26), skull_at(68, 30), skull_at(108, 34), skull_at(145, 46)],
    lambda t: 24 * (1 - t) ** 1.7 + 2.5,
    scab,
    28,
    15,
)
b.bone = "Head"
tip = curve([skull_at(105, 18), skull_at(132, 28), skull_at(151, 44), hook])
baton(
    tip,
    lambda t, v: 19 * (1 - t) ** 0.83 + 1.65,
    lambda t, v: (580 + 42 * t, 148 + 39 * t * t + 6 * cos(tau * v)),
    27,
    19,
)
for j in range(5):
    line(
        lambda t: tip(t) + R * ((j - 2) * 6 * (1 - t)) - D * (12 * (1 - t) ** 0.83 + 1),
        (0.94, 0.14),
        coal,
        19,
    )
# Suspended two-link chain, iron hoop, beaten gold studs and thorns.
for j in range(3):
    b.bone = "Head" if not j else "Halo"
    hoop(
        lambda t: (
            625 + 8 * cos(t * tau) * cos(1.19 * j),
            200 + 18 * j + 12 * sin(t * tau),
            230 + 8 * cos(t * tau) * sin(1.19 * j),
        ),
        1.6,
        brass,
        19,
    )
b.bone = "Gibbet"


def band(t, y=0, r=0):
    a = t * tau
    return V((625 + (87 + r) * cos(a), 278 + y, 230 + (87 + r) * sin(a)))


grid(
    "Iron",
    lambda t, v: band(t, 20 * v - 10),
    76,
    5,
    panel,
    lambda u, v: (556 + 108 * u, 279 + 9 * v),
)
for y in [-10, 10]:
    hoop(lambda t: band(t, y), 2.1, coal, 74)
for j in range(18):
    t = j / 18
    orb(band(t, 0, 1), 3.6, 3.4, 3.6, iron, 8)
    orb(band(t, 0, 3), 2, 2, 2, gold, 7)
    if j % 2:
        line([band(t, 9), band(t, 55)], (5.65, 0.22), iron, 7, 9)
        line([band(t, 10), band(t, 16)], (7.32, 6.1), coal, 4, 9)
line([(625, 240, 230), (625, 279, 230)], (3.7, 2.8), iron, 6)
for j in range(3):
    line([(625, 278, 230), band(j / 3)], 2.7, iron, 6)
orb((625, 272, 230), 9, 8, 9, coal)
b.bone = "Spine"


def coat(u, t):
    a = u * tau
    x, y, d, r, w = rows(
        [
            (367, 226, 0, 51, 60),
            (385, 252, 3, 131, 85),
            (398, 321, 4, 167, 111),
            (407, 403, 7, 146, 131),
            (412, 472, 4, 146, 136),
            (412, 556, 0, 122, 121),
            (412, 625, 0, 134, 118),
        ],
        t,
    )
    fold = 7 * sin(a * 17 - t * 2) + 6 * cos(a * 11 + t)
    return V((x + (r + fold) * sin(a), y, d + (w + fold) * cos(a)))


grid(
    "Ravelled silk",
    coat,
    95,
    29,
    panel,
    lambda u, v: (375 + 42 * sin(tau * u * 3), 317 + 183 * v + 12 * cos(tau * u)),
)
# Raised hood collapsing in soft loops at the neck.
for j in range(5):

    def edging(t):
        a = t * tau
        return V(
            (
                358 + (91 + 9 * j) * sin(a),
                220
                - 42 * cos(a + pi)
                + 17 * j
                + 12 * sin(5 * a + j * 0.51)
                + 73 * max(0, cos(a)) ** 6,
                2 + (92 + 8 * j) * cos(a),
            )
        )

    baton(
        edging,
        lambda t, v: 17 + 6 * sin(t * 39 + j),
        lambda t, v: (293 + 36 * cos(tau * t), 214 + 17 * sin(tau * v)),
        54,
        9,
    )


# The cope hangs lower behind the shoulders than at the chest.
def cope(u, v):
    a = tau * u
    r = 82 + v * 127 + 11 * sin(a * 13 + v * 3)
    return V(
        (
            370 + 23 * v + r * sin(a),
            237
            + 139 * v
            + 28 * cos(a * 3)
            + 8 * sin(11 * a + v)
            + 44 * cos(a)
            - 31 * cos(a * 2) * v,
            (-3 + (0.74 * r + 31) * cos(a)),
        )
    )


grid(
    "Brocade yoke",
    cope,
    114,
    24,
    panel,
    lambda u, v: (291 + 51 * sin(3 * tau * u), 242 + 91 * v + 12 * cos(4 * tau * u)),
)
for h in (0.896, 0.98):
    line(lambda t: cope(t, h), 2.4, brass, 155)
# Repeated gold stitch and shield motif appears on both sides.
for j in range(28):

    def cuff(t):
        return cope(
            (j + 0.5 + 0.34 * sin(t * tau)) / 28, 0.788 + 0.066 * cos(t * tau)
        ) + V((3 * sin(tau * j / 28), 0, 3 * cos(tau * j / 28)))

    line(cuff, 1.14, gold, 12, 4)
    orb(cuff(0.5), 1.9, 1.9, 1.9, gold, 6)
b.bone = "Root"


def sash(u, v):
    a = u * tau
    r = 152 + 3 * sin(21 * v) + 5 * sin(a * 6 + v)
    return V((412 + r * sin(a), 491 + v * 68 + 9 * cos(a * 3), r * cos(a)))


grid(
    "Wound belt",
    sash,
    84,
    17,
    panel,
    lambda u, v: (418 + 38 * sin(tau * u), 496 + 54 * v),
)
for y in (0.09, 0.247, 0.95):
    line(lambda t: sash(t, y), 4.9, fold, 118)
for j in range(2):
    line(
        lambda t: sash(t, 0.18 + 0.052 * sin(t * tau * 51 + pi * j))
        + V((3 * sin(t * tau), 0, 3 * cos(t * tau))),
        2.9,
        brass if j else toe,
        298,
    )
# Threadbare layers split to expose the scaled legs. Each long triangular
# tear has a hem, a frayed tip and a second course of cloth behind it.
b.bone = "Skirt.0"


def cassock(u, t):
    a = tau * u
    rip = 27 * sin(17 * a + 0.9) + 19 * cos(31 * a) + 8 * sin(76 * a)
    y = 539 + t * (848 + 55 * sin(5 * a) + rip - 146 * max(0, cos(a)) ** 3.5)
    y = min(y, 1448 + 13 * sin(a * 11))
    fold = (
        (12 + 7 * t) * sin(a * 24 + 1.3 * sin(5 * a) + t * 3)
        + 9 * cos(a * 39 - t * 2)
        + 17 * sin(8 * a - t * 4)
    )
    r = 128 + 97 * t + 94 * t**4 + fold * (0.36 + 0.64 * sin(2.3 * t))
    return V((412 - 58 * t * t + r * sin(a), y, (r + 12 * t) * cos(a) - 68 * t * t))


def velvet(u, t):
    return (
        299 + 44 * sin(tau * 3 * u) + 11 * cos(9 * t),
        674 + 383 * t + 16 * sin(14 * u),
    )


grid("Petticoat", cassock, 178, 44, panel, velvet)
line(lambda t: cassock(t, 0.998), 4.4, lining, 214)
for j in range(13):
    start = j / 13 - 0.02

    def panel_at(t, v):
        a = (start + (t - 0.5) * (0.095 + 0.027 * v) - 0.029 * v) * tau
        tear = (
            57 * sin(6 * t + j)
            + 28 * sin(16 * t + j)
            + 20 * cos(32 * t)
            - 43 * abs(sin(t * 60))
        )
        length = 826 - 255 * max(0, cos(a)) ** 2 + 32 * cos(3 * a) + tear
        y = min(1446, 538 + v * length)
        d = (y - 539) / 868
        r = (
            132
            + 112 * d
            + 104 * d**4
            + 25 * (1 - cos(2 * pi * t))
            + 12 * sin(18 * t + 7 * d)
            + 6 * sin(36 * t - 2 * d)
        )
        return V((412 - 58 * d * d + r * sin(a), y, r * cos(a) - 54 * d * d))

    # Worn foreground panels, backstays and the two pale underlayers.
    grid(
        "Gore",
        panel_at,
        34,
        19,
        panel,
        (
            (lambda t, v: (224 + 23 * t, 654 + 175 * v))
            if j in (3, 11)
            else lambda t, v: (279 + 64 * t + 9 * sin(v * 11 + j), 647 + 336 * v)
        ),
    )
    for edge in (0.025, 0.96):
        line(lambda t: panel_at(edge, t), 2.5, fold, 26)
    line(lambda t: panel_at(t, 0.996), 1.9, brass if j % 3 == 0 else scab, 47)
    for k in range(15):
        a = panel_at(rand(0.0, 1.0), 0.99)
        length = min(rand(15, 74), 1461 - a.y)
        line(
            [
                a,
                a + V((rand(-5, 4), length * 0.54, 4)),
                a + V((rand(-8, 4), length, rand(-4, 2))),
            ],
            (rand(0.7, 2.38), 0.12),
            scab if k % 3 else red,
            5,
            4,
        )
b.bone = "Stole"


def stole(u, v):
    return V(
        (
            363 + 25 * v + 11 * sin(8 * v) + 58 * (u - 0.5),
            346 + v * (632 - 22 * u),
            153 + 138 * v + 9 * cos(6 * u) + 14 * sin(v * 8),
        )
    )


grid(
    "Orphrey", stole, 22, 59, panel, lambda u, v: (361 + 45 * u + 15 * v, 422 + 494 * v)
)
for t in (0, 0.96):
    line(lambda v: stole(t, v), 2.6, brass, 66)
for j in range(11):
    line(
        lambda t: stole(
            0.48 + 0.31 * sin(t * tau), 0.04 + j * 0.087 + 0.036 * cos(t * tau)
        )
        + V((0, 0, 2)),
        1.26,
        gold,
        16,
        4,
    )
# Hawks' legs. Alternate pads and the scaly dorsal plates, with three
# hooked black claws per spread foot and a rear spur for balance.
for s in (-1, 1):
    b.bone = "Foot." + str(s)
    x = 388 + s * 108
    d = -s * 85
    leg = curve(
        [
            (x - 27 * s, 1146, d - 33),
            (x + 7, 1253, d - 17),
            (x, 1331, d),
            (x, 1397, d + 33),
        ]
    )
    baton(
        leg,
        lambda t, v: 21 + 11 * t**5 + 6 * cos(pi * t),
        lambda t, v: (268 + 16 * cos(v * tau), 1247 + 109 * t),
        28,
        17,
    )
    for j in range(9):
        orb(
            leg(0.55 + j * 0.045) + V((0, 0, 15)),
            17,
            7.9,
            11,
            toe if j % 2 else talon,
            10,
        )
    orb((x, 1407, d + 38), 37, 30, 44, toe, 18)
    for j in (-1, 0, 1, 2):
        q = V(
            (
                x + (78 * j if j != 2 else 15),
                1456,
                d + (122 if j else 178) if j != 2 else d - 48,
            )
        )
        base = V((x, 1401, d + 34))
        path = curve([base, base.lerp(q, 0.36) - D * 4, base.lerp(q, 0.77) + D * 2, q])
        baton(
            path,
            lambda t, v: 17 - 5 * t + 1.7 * sin(t * 51),
            lambda t, v: (260 + 16 * sin(v * tau), 1370 + 49 * t),
            18,
            10,
        )
        orb(q + D * 2, 12, 14, 15, toe, 11)
        tip = q + V((23 * j if j != 2 else 7, 15, 34 if j != 2 else -31))
        line([q - D * 3, q.lerp(tip, 0.46) - D * 9, tip], (12, 0.3), nail, 13, 9)
        for k in range(5):
            orb(path(0.35 + k * 0.131) - D * 12, 10, 5, 6, talon, 9)
for level, pair in arms.items():
    for s, (a, k, h) in pair.items():
        a, k, h = map(V, (a, k, h))
        lower = bool(level)
        t = "." + str(s)
        b.bone = level + "Arm" + t
        center = curve([a, a.lerp(k, 0.51) + V((-7 * s, 14, 6)), k])

        def weft(u, v):
            return (
                272 + 41 * cos(v * tau) + 20 * sin(5 * u),
                367 + 93 * u + 18 * sin(v * tau * 2),
            )

        def ruche(u, v):
            return (
                49
                + 22 * (1 - u)
                + 9 * sin(v * tau * 8 - 3 * u)
                + 12 * sin(24 * u + 3 * cos(v * tau)) ** 2
            )

        cap = baton(
            center, lambda u, v: ruche(u, v) * (0.84 if lower else 1), weft, 32, 36
        )
        for j in range(3):
            line(lambda v: cap(0.84 + j * 0.062, v), 3.2, brass if j == 1 else fold, 47)
        orb(k, 48, 46, 52, lining, 14)
        b.bone = level + "Sleeve" + t

        def drape(u, v):
            a = tau * u
            radius = (
                54
                + v * 22
                + (0.5 + 0.62 * v) * (13 * sin(11 * a + 2 * v) + 9 * cos(7 * a - v))
            )
            y = (405 + 64 * cos(a * 4) + 24 * sin(a * 11) + 19 * sin(a * 29)) * (
                0.84 if lower else 1
            )
            return k + V(
                (
                    s * 23 * v + radius * sin(a),
                    v * y - 9,
                    (-14 if lower else -55) * v + radius * 0.876 * cos(a),
                )
            )

        grid(
            "Pendulous sleeve",
            drape,
            69,
            23,
            panel,
            lambda u, v: (
                158 + 13 * sin(tau * u) + 10 * sin(32 * v),
                687 + 231 * v + 15 * cos(tau * u * 3),
            ),
        )
        for j in range(13):
            line(
                lambda v: drape(j / 13, 0.11 + v * 0.889),
                lambda t: (1.9 if j % 3 else 3.15) * sin(pi * t) ** 0.6,
                fold if j % 3 else brass,
                24,
                4,
            )
        line(lambda t: drape(t, 1), 1.9, scab, 101)
        for j in range(16):
            p = drape(rand(0.02, 0.98), 0.981)
            line(
                [p, p + D * 11 + R * 4, p + D * rand(17, 55)],
                (2.17, 0.14),
                fold if j % 4 else brass,
                5,
                4,
            )
        b.bone = level + "Forearm" + t
        elbow = curve([k, k.lerp(h, 0.23) + V((0, 2, 6)), k.lerp(h, 0.8) - D * 3, h])

        def radius(u, v):
            return 16 + 10 * (1 - u) + 6 * peak(u, 0.24, 0.179) + 1.4 * cos(9 * v * tau)

        surface = baton(
            elbow,
            radius,
            lambda u, v: (
                661 + 108 * u + 4 * cos(tau * v),
                585 + 17 * u + 8 * sin(tau * v),
            ),
            22,
            19,
        )
        for j in range(6):
            line(
                lambda t: surface(0.042 + t * 0.931, j / 6 + t * 0.03),
                lambda t: 1.78 * sin(pi * t),
                toe if j % 2 else talon,
                11,
                4,
            )
        for j in range(3):
            line(
                lambda v: surface(0.06 + 0.051 * j, v),
                3.9,
                gold if j == 1 else brass,
                27,
            )
        orb(h, 18, 19, 18, toe, 14)


# Ink has worked into the creases around each nail. The tips curl
# beyond the pad, so the open hands remain legible in silhouette.
def finger(points, r=10, hook=11):
    fn = curve(points)

    def width(t):
        return r * (
            1 - 0.41 * t + 0.16 * peak(t, 0.324, 0.08) + 0.15 * peak(t, 0.682, 0.063)
        )

    baton(
        fn,
        lambda t, v: width(t),
        lambda t, v: (119 - 31 * t + 6 * sin(v * tau), 635 + 42 * t + 6 * cos(v * tau)),
        15,
        9,
    )
    for j in (0.323, 0.678):
        line(
            lambda t: fn(j + 0.019 * sin(t * pi))
            + V((0, width(j) * cos(t * pi), width(j) * sin(t * pi))),
            1.04,
            toe,
            8,
            4,
        )
    tip = fn(1)
    dr = (tip - fn(0.932)).normalized()
    line(
        [fn(0.685), fn(0.884), tip, tip + dr * hook - D * hook * 0.166],
        lambda t: width(0.75) * (1.063 - t**3.37),
        nail,
        11,
        8,
    )
    line(
        [fn(0.854) + Z * 4, tip + Z * 5, tip + dr * hook - D * hook * 0.2],
        (1.45, 0.26),
        coal,
        6,
        4,
    )


pad = enamel("Henna", (0.219, 0.112, 0.061))


def palm(a, c, w):
    fn = curve([a, V(a).lerp(V(c), 0.55) + V((0, -3, 4)), c])
    baton(
        fn,
        lambda t, v: (15 + w * t)
        * (1 + 0.16 * sin(pi * t))
        * (1 - 0.29 * sin(v * tau) ** 2),
        lambda t, v: (98 + 15 * sin(v * tau), 597 + t * 49 + 5 * cos(v * tau)),
        14,
        18,
    )
    orb(c, 21, 21, 21, pad, 14)
    orb(V(c).lerp(V(a), 0.4), 24, 23, 23, pad, 13)


b.bone = "Hand.-1"
palm((95, 352, 226), (92, 284, 238), 16)
finger([(101, 309, 229), (119, 292, 223), (115, 269, 228), (110, 258, 241)], 10)
finger([(78, 287, 235), (87, 248, 252), (111, 238, 255), (128, 237, 241)], 8)
finger([(75, 296, 243), (88, 266, 257), (114, 257, 261), (135, 270, 246)], 9)
finger([(78, 307, 249), (94, 283, 262), (116, 279, 260), (132, 296, 249)], 9)
finger([(92, 316, 248), (96, 301, 263), (110, 297, 265), (122, 308, 255)], 8)
b.bone = "Quill"
nib = V((87, 350, 230))
feather = curve([nib, (115, 256, 244), (146, 191, 251), (194, 144, 216)])
line(feather, (4.85, 0.43), paper, 36, 8)
line([nib, nib + D * 31], (3.95, 0.12), nail, 6)
for s in (-1, 1):

    def plume(u, v):
        width = (
            16
            * sin(pi * u) ** 0.81
            * (1 - 0.25 * s)
            * (1 - 0.15 * sin(53 * u + 3 * s) ** 8)
        )
        return feather(0.421 + 0.579 * u) + V(
            (
                s * width * v + 7 * u * v,
                s * width * v * 0.68 - 8 * v * v,
                -3 * v + sin(u * 73),
            )
        )

    grid(
        "Split vane",
        plume,
        65,
        7,
        panel,
        lambda u, v: (128 + 57 * u + v * 12, 226 - 84 * u + v * 7),
    )
    for j in range(23):
        line(
            lambda t: plume((j + 0.95 + t * 0.39) / 25, t),
            (0.84, 0.13),
            paper if j % 4 else brass,
            4,
            4,
        )
b.bone = "Hand.1"
palm((796, 312, 115), (857, 295, 137), 13)
finger([(821, 310, 121), (857, 325, 148), (877, 317, 164), (901, 326, 150)], 11)
for j in range(4):
    finger(
        [
            (845, 291 + j * 4, 120 + 9 * j),
            (874, 281 + j * 6, 121 + 10 * j),
            (899 + 8 * j, 288 + j * 7, 109 + j * 12),
            (888 + 9 * j, 318 + 6 * j, 113 + j * 13),
        ],
        9.5 - j * 0.55,
    )
b.bone = "Paper"


def slip(t, v):
    return V(
        (
            877 + 64 * t - 25 * v + 2 * cos(v * 7),
            315 + 12 * t + 132 * v,
            133 + 4 * sin(t * 5) + 8 * sin(v * 7),
        )
    )


grid(
    "Discharge", slip, 16, 28, panel, lambda t, v: (886 + 41 * t - 13 * v, 335 + 85 * v)
)
for t in (0, 1):
    line(lambda v: slip(t, v), 1.25, brass, 24)
for i in range(14):
    u = rand(0.511, 0.879)
    line(
        lambda t: slip(0.16 + u * t, 0.158 + 0.037 * i)
        + Z * 0.71
        + D * sin(83 * t + 3 * i) * 1.14,
        0.396,
        talon,
        31,
        4,
    )
stamp = V((891, 439, 143))


def sign(point, r):
    orb(point, r, r, 4.3, seal, 26)
    line(
        lambda t: point + V((r * 0.8 * sin(t * tau), r * 0.8 * cos(t * tau), 4)),
        1.45,
        red,
        28,
    )
    line(
        lambda t: point
        + V((r * 0.61 * cos(t * tau), r * (-0.23 + 0.161 * sin(t * tau)), 5.3)),
        1.5,
        scab,
        21,
    )
    for j in (-1, 0, 1):
        line(
            [point + V((j * 0.36 * r, 0, 5)), point + V((j * 0.36 * r, 0.51 * r, 5))],
            (1.71, 0.19),
            scab,
            6,
        )


sign(stamp, 17)
b.bone = "Seal"
for s in (-1, 1):
    grid(
        "Seal ribbon",
        lambda t, v: stamp
        + V(
            (
                (t - 0.5) * 9 + 7 * s - 9 * v,
                49 * v - 6 * abs(2 * t - 1),
                -2 + 3 * sin(5 * v),
            )
        ),
        4,
        14,
        fold if s > 0 else paper,
    )
for s in (-1, 1):
    tag = "." + str(s)
    b.bone = "Lower Hand" + tag

    def pt(x, y, z):
        return V(arms["Lower "][s][2]) + V((s * x, y, z))

    # Four metacarpals spread from a single wrist crease to the bases of
    # the digits. The longitudinal fold runs across the palm into the thumb.
    def openhand(t, v):
        a = tau * t
        u = (sin(a) + 1) * 0.5
        wrist = pt(0, cos(a) * 16, 17 + 17 * sin(a) - 17)
        far = pt(43 + 35 * u, 16 + 11 * u + cos(a) * 11, 76 - 72 * u)
        return wrist.lerp(far, v) + D * (5 * sin(pi * v) * (cos(a) - 0.87))

    grid(
        "Palm",
        openhand,
        44,
        16,
        panel,
        lambda t, v: (96 + 19 * sin(tau * t), 597 + 46 * v),
    )
    for j in range(4):
        line(
            lambda t: openhand(
                0.57 + 0.17 * t + 0.027 * j, 0.33 + j * 0.115 + 0.076 * sin(t * pi)
            ),
            0.96,
            toe,
            10,
            4,
        )
    finger([pt(21, 7, 22), pt(44, -7, 34), pt(75, -18, 38), pt(101, -24, 52)], 12)
    for j in range(4):
        pos = pt(42 + 11 * j, 14 + 5 * j, 68 - 18 * j)
        line([pt(9, 1, 8), pos], (8, 11), pad, 8, 7)
        orb(pos, 12, 11, 12, pad, 12)
    b.bone = "Curl" + tag
    for j in range(4):
        x = 42 + 11 * j
        y = 14 + 5 * j
        z = 68 - 18 * j
        f = 19 if s < 0 else 45
        drop = 42 if s < 0 else 14
        finger(
            [
                pt(x, y, z),
                pt(x + 0.42 * f, y + drop * 0.41, z + 32),
                pt(x + f, y + drop, z + 48),
                pt(x + f + 18, y + drop - (14 if s > 0 else -9), z + 60),
            ],
            10 - 0.48 * j,
            14,
        )
# Long paper tears. Twist the hand-cut strips with each change of grain.
# Skin across neighboring control points so the edges remain continuous.
for s, path in tears.items():
    b.bone = f"Tear.{s}.0"
    trail = curve(path)

    def ribbon(t, v):
        width = (9 + 14 * v**0.69) * (1 + 0.043 * sin(v * 98))
        turn = -0.41 * s + 0.287 * sin(13 * v) + 0.44 * sin(27 * v + s)
        w = width * (2 * t - 1)
        mid = trail(v)
        mid.y = min(1466, mid.y)
        return mid + V(
            (w * cos(turn), 0, w * sin(turn) + 1.51 * cos(pi * 2 * t) + sin(97 * v + s))
        )

    grid(
        "Rent",
        ribbon,
        11,
        111,
        panel,
        lambda t, v: (883 + 45 * t - 14 * v, 332 + 88 * v),
    )
    # Correct the sampling across the slender painted strips using the
    # adjacent letter as a clean unprinted sheet.
    for t in (0, 1):
        line(lambda v: ribbon(t, v), 1.52, red, 166)
    for j in range(44):
        t = rand(0.15, 0.71)
        v = rand(0.08, 0.868)
        line(
            lambda u: ribbon(t + u * 0.19, v + 0.0015 * sin(u * 7)) + Z * 0.67,
            (0.53, 0.031),
            brass,
            5,
            4,
        )

# A second, spectral impression of the wax flies loose when the two
# implements meet. It unfolds into the buyer's discharge slip.
b.bone = "Writ"
blood = enamel("Fresh seal", (0.636, 0.029, 0.005), rough=0.34, light=0.81)
ember = enamel("Raised type", (1, 0.216, 0.031), light=2.3)
origin = V((892, 439, 153))
sign(origin, 61)
line(lambda t: origin + V((71 * cos(t * tau), 71 * sin(t * tau), 5)), 3.54, blood, 48)
b.bone = "Edict"
for j in range(9):

    def leaf(t, v):
        w = (j - 4) * 52 + 50 * (t - 0.5)
        y = (v - 0.5) * (316 + 75 * cos(4 * j) + 15 * sin(t * 7 + j))
        return origin + V(
            (
                w + 19 * sin(v * 8 + j),
                y,
                47 * sin(v * 7 + 4 * j) + 16 * cos(t * 4 + j) - 92,
            )
        )

    grid(
        "Discharge slip",
        leaf,
        8,
        21,
        panel,
        lambda t, v: (882 + 49 * t - 9 * v, 338 + 92 * v),
    )
    for u in [0, 1]:
        line(lambda t: leaf(u, t), 3, blood, 23)
    for r in range(7):
        line(
            lambda t: leaf(0.08 + t * 0.81, 0.18 + 0.09 * r + 0.006 * sin(17 * t))
            + Z * 2,
            2.1,
            red,
            14,
            4,
        )
for j in range(23):
    a = tau * (j + 0.11) / 23
    p = origin + V((76 * cos(a), 79 * sin(a), 6))
    end = p + V((rand(60, 146) * cos(a), rand(69, 136) * sin(a), rand(6, 97)))
    line(
        [p, p.lerp(end, 0.517) - D * 15, end],
        (3.7, 0.09),
        ember if j % 3 else blood,
        7,
        5,
    )
finish(body, rig, None)
groups = body.vertex_groups


def weigh(v, label, parts):
    groups[label].remove([v.index])
    for name, amount in parts:
        if amount > 1e-6:
            group = groups.get(name) or groups.new(name=name)
            group.add([v.index], amount, "REPLACE")


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    if label == "Skirt.0":
        f = (atan2(v.co.x, -v.co.y + 0.04) % tau) * 8 / tau
        i = int(f)
        weigh(v, label, [(f"Skirt.{i}", 1 - f + i), (f"Skirt.{(i+1)%8}", f - i)])
    elif label.startswith("Tear."):
        s = int(label.split(".")[1])
        path = tears[s]
        y = 1472 - v.co.z * S
        i = next((j for j in range(8) if y <= path[j + 1].y), 7)
        f = min(1, max(0, (y - path[i].y) / (path[i + 1].y - path[i].y)))
        weigh(v, label, [(f"Tear.{s}.{i}", 1 - f), (f"Tear.{s}.{i+1}", f)])
counts = dict(Idle=96, Move=48, Attack=88, Hit=24, Victory=90, Yield=74)


# The quill meets the wax where the two arm arcs overlap. Hold their
# contact by solving both chains against the same moving point.
def solve(upper, lower, reach):
    u, d = upper.length, lower.length
    axis = reach.normalized()
    length = max(abs(u - d) + 0.0001, min(u + d - 0.0001, reach.length))
    along = (u * u - d * d + length * length) / (2 * length)
    pole = (upper + lower).rotation_difference(reach) @ upper
    pole = (pole - axis * axis.dot(pole)).normalized()
    elbow = axis * along + pole * sqrt(max(0.000001, u * u - along * along))
    return upper.rotation_difference(elbow), lower.rotation_difference(
        axis * length - elbow
    )


def pose(name, t, p, key, beat):
    f = t * counts[name]
    idle = float(name == "Idle")
    breath = idle * sin(p)
    pace = float(name == "Move")
    stride = pace * sin(p)
    twist = pace * cos(p)
    regard = beat("Idle", 0.13, 0.35, 0.44, 0.733)
    read = beat("Attack", 0.015, 0.178, 0.269, 0.39)
    meet = beat("Attack", 0.054, 0.316, 0.389, 0.594)
    send = beat("Attack", 0.396, 0.535, 0.638, 0.856)
    returnhand = beat("Attack", 0.614, 0.747, 0.78, 0.99)
    strike = beat("Hit", 0.01, 0.188, 0.28, 0.813)
    gasp = beat("Hit", 0.21, 0.472, 0.56, 0.996)
    chant = beat("Victory", 0.014, 0.282, 0.784, 0.994)
    call = beat("Victory", 0.239, 0.469, 0.533, 0.78)
    bow = beat("Victory", 0.59, 0.756, 0.814, 0.971)
    fold = beat("Yield", 0.079, 0.96)
    fail = beat("Yield", 0.01, 0.433, 0.651, 0.949)
    fall = beat("Yield", 0.395, 0.958)
    shift = V(
        (
            0.043 * twist - 0.037 * read + 0.026 * send + 0.053 * strike - 0.052 * fold,
            -0.036 * meet - 0.136 * send + 0.028 * strike - 0.037 * fold,
            -0.023 * stride**2
            - 0.022 * meet
            - 0.056 * send
            - 0.014 * bow
            - 0.098 * fold,
        )
    )
    key("Root", Q(), shift)
    lean = (
        0.035 * breath
        + 0.058 * pace
        + 0.144 * meet
        + 0.217 * send
        - 0.088 * read
        - 0.284 * strike
        + 0.094 * gasp
        - 0.179 * chant
        + 0.33 * bow
        + 0.49 * fold
    )
    turn = (
        0.05 * breath
        + 0.136 * stride
        + 0.167 * regard
        - 0.165 * read
        - 0.32 * send
        + 0.142 * returnhand
        + 0.23 * strike
        - 0.22 * chant
        - 0.19 * fold
    )
    spine = (
        Q(Z, turn)
        @ Q(
            Y,
            -0.048 * twist + 0.099 * read - 0.114 * send + 0.17 * strike + 0.202 * fail,
        )
        @ Q(X, lean)
    )
    key("Spine", spine)

    def torso(a):
        return world(chest) + shift + spine @ (world(a) - world(chest))

    head = Q(
        Z,
        -0.45 * turn
        + 0.17 * regard
        + 0.116 * read
        - 0.12 * meet
        - 0.275 * send
        + 0.242 * strike
        - 0.28 * call
        - 0.124 * fold,
    ) @ Q(
        X,
        0.04 * breath
        - 0.049 * stride
        + 0.147 * regard
        - 0.384 * read
        - 0.278 * meet
        - 0.245 * send
        - 0.208 * strike
        - 0.153 * chant
        + 0.178 * fail,
    )
    key("Head", head)
    crown = spine @ head

    def cheek(a):
        return torso(skull) + crown @ (world(a) - world(skull))

    key(
        "Jaw",
        Q(
            V((0.517, 0.856, 0)),
            0.055 * breath
            + 0.118 * regard
            + 0.22 * read
            + 0.198 * send
            + 0.26 * strike
            + chant * (0.204 + 0.139 * sin(p * 4))
            + 0.14 * fall,
        ),
    )
    # Short top link and massive ring have separate pendulum phases.
    swing = (
        0.083 * idle * sin(2 * p - 0.44)
        + 0.18 * pace * sin(2 * p - 0.37)
        - 0.23 * read
        + 0.21 * meet
        - 0.49 * send
        + 0.29 * returnhand
        + 0.38 * strike
        - 0.27 * gasp
        + 0.198 * call
        - 0.164 * bow
        - 0.34 * fail
    )
    anchor = Q(X, swing) @ Q(Y, 0.36 * swing + 0.13 * stride + 0.079 * breath)
    key("Halo", crown.inverted() @ anchor)
    key(
        "Gibbet",
        Q(X, -0.52 * swing - 0.057 * stride)
        @ Q(Y, 0.19 * twist - 0.182 * strike)
        @ Q(Z, 0.061 * breath - 0.23 * stride + 0.67 * meet - 0.43 * send),
    )
    for s, path in tears.items():
        prevq = crown
        previous = skull
        base = torso(skull)
        for j, pt in enumerate(path[:-1]):
            w = j / 8
            stiffness = 1 - w * w * (3 - 2 * w)
            diff = cheek(path[0]) - world(path[0])
            sway = (
                idle * sin(2 * p - 5 * w) * 0.051
                + pace * sin(p - 4 * w) * 0.106
                + 0.058 * regard
                - 0.092 * read
                + 0.149 * send
                - 0.114 * returnhand
                + 0.144 * strike
                - 0.099 * gasp
                - 0.082 * call
                + 0.081 * fail
            )
            lag = sin(pi * w)
            delta = diff * stiffness + V(
                (
                    sway * lag + 0.024 * s * stride * w,
                    -0.114 * abs(sway) * lag
                    - 0.064 * pace * w
                    - 0.157 * send * w
                    - 0.148 * fold * w,
                    0,
                )
            )
            delta.z += lag * (0.07 * pace * abs(stride) + 0.055 * send)
            dest = world(pt) + delta
            if j < 2:
                dest = cheek(pt)
            twist = Q(Z, 2.1 * sway * lag + s * 0.16 * stride) @ Q(
                Y, 0.057 * s * breath * lag
            )
            q = crown if not j else twist
            key(
                f"Tear.{s}.{j}",
                prevq.inverted() @ q,
                prevq.inverted() @ (dest - base) - (world(pt) - world(previous)),
            )
            previous = pt
            base = dest
            prevq = q
    for s in (-1, 1):
        tag = "." + str(s)
        rise = pace * max(0, s * cos(p)) ** 2
        key(
            "Foot" + tag,
            Q(),
            V(
                (
                    s * 0.023 * rise,
                    -s * 0.143 * stride - (0.158 * send if s < 0 else -0.057 * meet),
                    0.093 * rise,
                )
            )
            - shift,
        )
    for i in range(8):
        a = tau * i / 8
        flow = sin(a) * stride
        key(
            "Skirt." + str(i),
            Q(
                X,
                -0.082 * flow
                - 0.055 * send
                + 0.097 * fold
                + 0.084 * strike
                + 0.024 * breath,
            )
            @ Q(Y, 0.029 * pace - 0.055 * fold),
            -shift * 0.88
            + Z
            * (
                0.008 * abs(breath)
                + 0.008 * abs(stride)
                + 0.021 * abs(flow)
                + 0.051 * fold
                + 0.028 * send
                + 0.026 * strike
            ),
        )
    key(
        "Stole",
        Q(X, -lean * 0.78 + 0.124 * stride + 0.108 * strike - 0.094 * meet)
        @ Q(Y, 0.04 * breath - 0.09 * stride + 0.11 * call),
    )
    target = V((-0.014 + 0.029 * read, -0.45 - 0.04 * read, 1.182 + 0.012 * read))
    for level, pair in arms.items():
        for s, (a, k, h) in pair.items():
            suffix = "." + str(s)
            side = s < 0
            arm = level + "Arm" + suffix
            forearm = level + "Forearm" + suffix
            hand = level + "Hand" + suffix
            if level:
                sweep = (
                    0.084 * breath
                    + 0.157 * s * stride
                    - 0.288 * meet
                    + 0.167 * read
                    - 0.472 * send
                    + 0.174 * strike
                    - 0.209 * chant
                    + 0.183 * fold
                )
                up = Q(X, sweep) @ Q(
                    Y,
                    s
                    * (
                        0.104 * regard
                        + 0.138 * stride
                        + 0.18 * meet
                        - 0.32 * send
                        + 0.311 * chant
                        + 0.21 * strike
                        - 0.56 * fold
                    ),
                )
                low = Q(
                    Z,
                    s
                    * (
                        0.084 * breath
                        - 0.19 * stride
                        - 0.675 * meet
                        - 0.85 * send
                        + 0.368 * strike
                        - 0.36 * call
                        - 0.159 * fold
                    ),
                ) @ Q(
                    Y, s * (-0.226 * meet - 0.31 * send - 0.407 * chant + 0.39 * fall)
                )
                palm = Q(
                    X,
                    0.128 * breath
                    + 0.062 * s * stride
                    - 0.32 * read
                    + 0.174 * meet
                    + 0.52 * send
                    + 0.36 * call
                    - 0.52 * fall,
                )
                key(
                    "Curl" + suffix,
                    Q(
                        X,
                        0.117 * breath
                        + 0.089 * s * stride
                        + 0.78 * meet
                        - 0.411 * send
                        + 0.62 * strike
                        + 0.416 * bow
                        + 0.432 * fail,
                    ),
                )
            else:
                up = Q(
                    X,
                    -0.046 * breath
                    + 0.104 * s * stride
                    - 0.081 * regard
                    - 0.161 * read
                    + 0.17 * strike
                    + 0.197 * chant
                    + 0.041 * fold,
                ) @ Q(
                    Y,
                    s
                    * (
                        0.078 * stride
                        - 0.17 * send
                        + 0.129 * returnhand
                        + 0.434 * chant
                        - 0.541 * fold
                    ),
                )
                low = Q(
                    Z,
                    s
                    * (
                        0.082 * stride
                        - 0.087 * regard
                        - 0.23 * send
                        + 0.17 * strike
                        - 0.31 * gasp
                        + 0.241 * call
                    ),
                ) @ Q(
                    Y,
                    s
                    * (
                        0.06 * breath
                        - 0.163 * send
                        - 0.214 * strike
                        + 0.233 * chant
                        - 0.68 * fold
                    ),
                )
                palm = Q(
                    Y,
                    s
                    * (
                        0.111 * breath
                        + 0.086 * stride
                        - 0.42 * regard
                        + 0.367 * send
                        + 0.177 * call
                        + 0.46 * fall
                    ),
                ) @ Q(X, 0.082 * stride + 0.19 * strike - 0.38 * fold)
                xyz = world(nib + D * 31 if side else stamp + Z * 4)
                orient = Q(Y, -0.845 if side else 0.73)
                shoulder = torso(a)
                desired = target - orient @ (xyz - world(h))
                ik1, ik2 = solve(
                    world(k) - world(a),
                    world(h) - world(k),
                    spine.inverted() @ (desired - shoulder),
                )
                up = up.slerp(ik1, meet)
                low = low.slerp(up.inverted() @ ik2, meet)
                palm = palm.slerp((spine @ up @ low).inverted() @ orient, meet)
                if side:
                    key("Quill", Q())
                else:
                    key("Paper", Q())
                    key(
                        "Seal",
                        Q(
                            X,
                            0.11 * breath
                            - 0.22 * stride
                            + 0.274 * read
                            - 0.31 * send
                            + 0.328 * fold,
                        ),
                    )
            key(arm, up)
            key(forearm, low)
            key(hand, palm)
            curtain = (
                (spine @ up).inverted()
                @ Q(
                    X,
                    0.13 * s * stride
                    + 0.093 * breath
                    + 0.144 * meet
                    - 0.33 * send
                    + 0.28 * strike
                    + 0.146 * call
                    - 0.193 * fold,
                )
                @ Q(Y, 0.054 * s * breath - 0.08 * stride + 0.13 * s * fold)
            )
            key(level + "Sleeve" + suffix, curtain)

    def ramp(a, b):
        r = min(1, max(0, (f - a) / (b - a)))
        return r * r * (3 - 2 * r) if name == "Attack" else 0

    rise = ramp(30, 41) - ramp(54, 67)
    flight = (ramp(31, 53) + 0.18 * ramp(53, 66)) * (1 - ramp(68, 79))
    pos = V((-0.014, -0.45, 1.182)).lerp(V((0, -1.515, 0.922)), flight)
    pos.z += 0.162 * sin(pi * min(flight, 1))
    key("Writ", Q(Y, pi * 2 * ramp(30, 53)), pos - world(origin))
    key("Edict", Q(Y, -0.31 * sin(flight * 2 * pi)))
    for bone, scale in [("Writ", rise), ("Edict", ramp(37, 53) - ramp(54, 65))]:
        pb = rig.pose.bones[bone]
        pb.scale = (max(0.0001, scale),) * 3
        pb.keyframe_insert("scale", frame=round(f))


bake(rig, counts.values(), pose)
