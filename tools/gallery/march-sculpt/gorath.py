"""Gorath of the Glove. Build in Blender 4.3 with -- output/model.glb.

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
rig = bpy.data.objects.new(
    "Gorath", bpy.data.armatures.new("Black Sexton of the Answer")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("An oath sewn shut", bpy.data.meshes.new("Gorath"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(7691)
rand = rng.uniform
panel = paint(
    "Gorath's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/gorath_of_the_glove.png",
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
S = 790


def world(p):
    x, y, d = p
    return V(((x - 512) / S, -d / S, (1476 - y) / S))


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


ivory = enamel("Knell dust", (0.417, 0.331, 0.261), 0.02, 0.47)
pearl = enamel("Salt", (0.588, 0.503, 0.399), 0.04, 0.39)
tooth = enamel("Sunstone", (0.705, 0.595, 0.442), 0.03, 0.334)
dentin = enamel("Twisted hemp", (0.246, 0.153, 0.097))
velvet = enamel("Velvet fold", (0.009, 0.007, 0.009))
satin = enamel("Silk piping", (0.046, 0.038, 0.032), 0.13, 0.46)
skin = enamel("Hide", (0.036, 0.023, 0.02), 0.12, 0.47)
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)
wine = enamel("Gusset", (0.079, 0.003, 0.005))
red = enamel("Nose", (0.234, 0.009, 0.012), 0.03, 0.514)
breath = enamel("Tower echo", (0.557, 0.391, 0.216), light=1.74)
hymn = enamel("Muffled reply", (0.76, 0.707, 0.54), light=2.05)
blush = enamel("Mottled cheek", (0.286, 0.108, 0.062))
russet = enamel("Deep crease", (0.082, 0.016, 0.011))
blood = enamel("Cut sinew", (0.131, 0.019, 0.009))
flesh = enamel("Warm flesh", (0.185, 0.053, 0.024))
umber = enamel("Under eye", (0.103, 0.031, 0.019))
white = enamel("Age clouded eyes", (0.441, 0.294, 0.202), rough=0.26)
glass = enamel("Flecked iris", (0.152, 0.073, 0.036), rough=0.26)
D = V((0, 1, 0))
root = (511, 756, 0)
chest = (535, 567, 9)
neck = (501, 359, 68)
tower = (692, 343, 11)
pendant = (747, 183, 21)
mask = (448, 1009, 579)
joint("Root", root)
joint("Spine", chest, "Root")
joint("Belfry", tower, "Spine")
joint("Bell", pendant, "Belfry")
joint("Clapper", (735, 231, 15), "Bell")
joint("Stump", neck, "Spine")
joint("Knot", (645, 575, 196), "Spine")
joint("Tassel", (625, 789, 243), "Knot")
joint("Braid", (678, 685, 226), "Knot")
arms = {
    -1: ((325, 448, 53), (383, 630, 254), (427, 817, 451)),
    1: ((713, 438, 4), (792, 602, 37), (896, 794, 122)),
}
digits = [
    [(337, 944, 547), (294, 1015, 558), (273, 1086, 566), (266, 1142, 599)],
    [(359, 1107, 533), (341, 1194, 515), (336, 1241, 541), (356, 1280, 575)],
    [(425, 1116, 519), (418, 1194, 506), (418, 1259, 533), (431, 1319, 577)],
    [(493, 1103, 524), (503, 1187, 529), (518, 1248, 549), (521, 1295, 573)],
    [(558, 1068, 548), (578, 1137, 539), (583, 1183, 546), (579, 1216, 573)],
]
for s in (-1, 1):
    k = "." + str(s)
    sh, el, wr = arms[s]
    joint("Arm" + k, sh, "Spine")
    joint("Forearm" + k, el, "Arm" + k)
    joint("Hand.1" if s > 0 else "Glove", wr, "Forearm" + k)
    joint("Foot" + k, (470 + 285 * s, 1393, 59), "Root")
    joint("Shin" + k, (481 + 217 * s, 1009, 27), "Root")
joint("Head", mask, "Glove")
joint("Lid", (447, 1008, 619), "Head")
joint("Halo", (448, 1009, 561), "Glove")
for i, points in enumerate(digits):
    for j in (0, 1, 2):
        joint(f"Pad.{i}.{j}", points[j], "Glove" if j == 0 else f"Pad.{i}.{j-1}")
for i in range(3):
    joint(f"Talon.{i}", (872 + 23 * i, 871, 149), "Hand.1")
for i in range(10):
    joint(f"Train.{i}", chest, "Root")
origin = (512, 958, 603)
for i in range(2):
    joint(f"Echo.{i}", origin)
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


# The sexton's only face. The long forehead and slack chin dissolve
# into the cleft. Form his socket, cheek pads and the pursed lips in
# one continuous height field before laying in the lid margins.
b.bone = "Head"


def portrait_at(x, y):
    Xp = x - 448
    w = 34 + 4 * peak(y, 999, 16) - 0.0042 * (y - 1001) ** 2
    w = max(9, w)
    a = Xp / w
    u = abs(Xp)
    z = 583 + 31 * sqrt(max(0, 1 - a * a))
    z += 5 * peak(u, 15, 6) * peak(y, 1019, 7)
    z -= 4.6 * peak(u, 13.8, 7) * peak(y, 1008, 5.1)
    z += 4.5 * peak(y, 996 + u * 0.21, 4) * peak(u, 13, 9)
    z += 10 * peak(u, 0, 3.9) * peak(y, 1016, 14)
    z += 7 * peak(u, 0, 5.1) * peak(y, 1026, 4.1)
    z += 5 * peak(u, 5.5, 3) * peak(y, 1026, 3.1)
    z -= 3 * peak(u, 23 - 0.61 * (1049 - y), 1.8) * peak(y, 1035, 9)
    z -= 3.4 * peak(y, 1043 + 0.026 * u * u, 2.1)
    z += 3.3 * peak(y, 1054, 5) * peak(u, 0, 11)
    z += 0.722 * cos(y * 1.427 + cos(0.18 * x)) * peak(y, 988, 8)
    return V((x, y, z))


def plane(t, v):
    y = 943 + 122 * v
    x = 448 + (2 * t - 1) * (34 + 4 * peak(y, 999, 16) - 0.0042 * (y - 1001) ** 2)
    return portrait_at(x, y)


grid("Face of a widower", plane, 84, 97, panel, lambda t, v: tuple(plane(t, v)[:2]))
orb((448, 1007, 580), 34, 59, 18, flesh, 27)
for s in (-1, 1):

    def arc_eye(t):
        x = 448 + s * (8.3 + 13.5 * t)
        return portrait_at(x, 1007.61 + 2.62 * t)

    def eyelid(t, v):
        p = arc_eye(t)
        return p + V(
            (
                0,
                (-2.49 + v * 4.7) * sin(t * pi) ** 0.76,
                0.46 + 2 * sin(pi * t) ** 0.6 + sin(v * pi) * sin(pi * t) * 0.36,
            )
        )

    grid("Socket", eyelid, 22, 7, white)
    p = eyelid(0.396, 0.415)
    orb(p, 2.05, 2.01, 1.07, glass, 14)
    orb(p + Z * 1.1, 1.21, 1.23, 0.58, soot, 12)
    orb(p + V((-0.59, -0.76, 1.47)), 0.49, 0.43, 0.326, tooth, 10)
    for q in (0, 1):
        line(
            lambda t: eyelid(t, q) + Z * 0.68,
            lambda t: 0.27 + 0.692 * sin(pi * t),
            umber if q == 0 else flesh,
            16,
        )
        line(
            lambda t: eyelid(t, q) + Z * 0.37 + D * (2 * q - 1) * 1.43,
            lambda t: 0.17 + 0.84 * sin(pi * t),
            blush,
            18,
        )
    for j in (0, 1, 2):

        def crease(t):
            return (
                portrait_at(
                    448 + s * (8 + 16 * t),
                    1013.7 + 1.8 * j + 2.16 * sin(pi * t) - 0.7 * t,
                )
                + Z * 0.31
            )

        line(crease, lambda t: 0.421 * sin(pi * t), umber, 16)
    for j in range(6):
        line(
            lambda t: portrait_at(
                448 + s * (6 + 18 * t),
                996.8 + 3 * t + 0.527 * j + sin(t * tau + j * 0.37),
            )
            + Z * 0.53,
            0.32,
            russet if j % 3 else umber,
            15,
        )
    p = portrait_at(448 + s * 5, 1027)
    orb(p + Z * 0.42, 1.81, 1.09, 1.07, russet)
    line(
        lambda t: portrait_at(448 + s * (8 + 13 * t), 1028 + 18 * t) + Z * 0.32,
        lambda t: 0.48 * sin(t * pi),
        umber,
        15,
    )
    b.bone = "Lid"
    line(lambda t: eyelid(t, 0) + Z * 1.39, lambda t: 0.977 * sin(t * pi), flesh, 16)
    b.bone = "Head"
for j in (0, 1, 2):

    def lip(t):
        x = (2 * t - 1) * 13
        return portrait_at(448 + x, 1041 + j * 1.96 + 0.024 * x * x) + Z * (
            0.96 if j != 1 else 0.53
        )

    line(
        lip,
        lambda t: (0.64 if j == 1 else 1.02) * sin(pi * t) ** 0.41,
        russet if j == 1 else umber,
        25,
    )
# Black iron with the points turned away from the tiny mouth.
b.bone = "Halo"


def band(a, r, z=622):
    return V((448 + sin(a) * r, 1008 + cos(a) * r, z - 13 * sin(a) ** 2 - 2 * cos(a)))


for r, w, m in [(89, 7.1, iron), (85, 1.5, brass), (94, 1.53, coal)]:
    line(lambda t: band(tau * t, r, 622 if w > 5 else 628), w, m, 77, 9)
for j in range(10):
    a = tau * j / 10
    p = band(a, 89)
    line(
        [p, band(a, 102, 629), band(a, 141 if j % 5 else 161, 647)],
        lambda t: 7.8 * (1 - t) ** 0.763 + 0.04,
        coal,
        9,
        9,
    )
    line(
        [p + Z * 4, band(a, 103, 634), band(a, 137 if j % 5 else 149, 645)],
        (2.1, 0.11),
        brass,
        9,
    )
    orb(p + Z * 7.1, 5.4, 5.4, 3.4, brass, 9)
    orb(p + Z * 10.7, 2.14, 2.44, 1.8, gold)
    line([p, p - Z * 61], 4.7, iron, 5)
# Shadows under the chin and over the forehead end at the stitched crease.
b.bone = "Glove"
for y, s in [(1059, 1), (960, -1)]:
    for i in range(-3, 4):
        p = V((448 + 4 * i, y, 598 - i * i * 0.23))
        line(
            [p, p + D * 14 * s, V((448, 1008 + s * 83, 593))],
            (3.6, 0.42),
            skin if i % 2 else umber,
            13,
        )
# The sexton's other shoulder has become a lean-to bell tower. Two
# lancets on each face leave the bell and its moving tongue clear.
b.bone = "Belfry"


def masonry(x, y, d):
    return V((691 + x + 0.242 * (339 - y), y + x * 0.214, 15 + d))


def stone(points, r, tex=(677, 219), m=9):
    path = curve(points)
    return baton(
        path,
        lambda t, v: r * (1 + 0.048 * sin(t * 16) + 0.066 * cos(v * tau * 4 + t * 4)),
        lambda t, v: (tex[0] + 11 * sin(v * tau), tex[1] + 72 * t),
        max(7, 7 * len(points)),
        m,
    )


for z in (-1, 1):
    for s in (-1, 1):

        def post(y):
            return masonry(s * 74, y, z * 68)

        stone([post(91), post(185), post(253), post(329)], 19.6, (675, 167))
        for y in [103, 137, 191, 251, 310]:
            stone([post(y - 5), post(y + 5)], 26 if y in (103, 191, 310) else 21)
            line([post(y - 1), post(y + 2)], 24, brass if y == 191 else coal, 3, 9)
        p = post(83)
        line([post(100), post(84), post(37)], (24, 2), coal, 13, 9)
        line([post(57), post(32)], 2.5, brass)
        line([post(43) - X * 6, post(43) + X * 6], 1.7, gold, 4)
        stone(
            [
                post(173),
                post(149),
                masonry(s * 52, 115, z * 68),
                masonry(0, 88, z * 68),
            ],
            14,
        )
        stone(
            [
                post(183),
                masonry(s * 45, 145, z * 68),
                masonry(s * 24, 136, z * 68),
                masonry(0, 172, z * 68),
            ],
            5,
        )
        line(
            [
                post(156) + Z * z * 15,
                masonry(46 * s, 128, 83 * z),
                masonry(0, 98, 83 * z),
            ],
            3,
            brass,
        )
        stone([post(170), masonry(74 * s, 135, z * 49), masonry(74 * s, 108, 0)], 13)
    stone(
        [masonry(-91, 326, 68 * z), masonry(0, 320, 68 * z), masonry(91, 326, 68 * z)],
        21,
    )
    line(
        [masonry(-96, 298, 78 * z), masonry(0, 298, 78 * z), masonry(96, 298, 78 * z)],
        4.5,
        brass,
    )
    # The same chipped escarpment wraps the rectangular base.
    stone([masonry(81 * z, 323, -82), masonry(81 * z, 324, 81)], 17)
    stone(
        [masonry(75 * z, 101, -79), masonry(75 * z, 87, 1), masonry(75 * z, 101, 79)],
        10,
    )
    for i in range(6):
        x = (i - 2.5) * 31
        p = masonry(x, 325, z * 68)
        tip = p + D * rand(48, 86) + X * rand(-32, 21) + Z * (z * 24)
        baton(
            curve([p - D * 17, p.lerp(tip, 0.38), tip]),
            lambda t, v: 30 * (1 - t) ** 0.761,
            lambda t, v: (657 + 13 * cos(v * tau), 282 + 47 * t),
            12,
            8,
        )
grid(
    "Crown",
    lambda u, t: masonry(
        76 * cos(u * tau) * (1 - t), 95 - t * 71, 74 * sin(u * tau) * (1 - t)
    ),
    12,
    9,
    panel,
    lambda t, v: (717 + 25 * cos(t * tau), 87 + 21 * v),
)
for j in range(8):
    a = j * pi / 4
    line(
        [
            masonry(76 * cos(a), 97, 74 * sin(a)),
            masonry(34 * cos(a), 81, 34 * sin(a)),
            masonry(0, 25, 0),
        ],
        2.5,
        brass,
        16,
    )
line([masonry(0, 64, 0), masonry(0, 11, 0)], 4, coal)
line([masonry(-15, 25, 0), masonry(15, 25, 0)], 3.85, brass)
line([masonry(-76, 168, 0), pendant, masonry(76, 168, 0)], 6, iron)
for x in (-77, 77):
    stone([masonry(x, 331, 0), masonry(x, 365, 0), (712 + x, 418, 0)], 40)
for j in range(4):
    p = V(pendant) + D * (j * 6)
    line(lambda t: p + X * (7 * cos(t * tau)) + D * (9 * sin(t * tau)), 2.2, brass, 15)
b.bone = "Bell"


def bell(a, t):
    y, r = rows(
        [
            (198, 2),
            (207, 16),
            (213, 24),
            (228, 26),
            (252, 30),
            (262, 34),
            (271, 41),
            (279, 42),
            (282, 38),
            (276, 36),
            (254, 26),
            (215, 17),
            (212, 0.5),
        ],
        t,
    )
    return V(
        (748 - (y - 184) * 0.163 + r * cos(a), y + r * 0.152 * cos(a), 19 + r * sin(a))
    )


grid(
    "Toll",
    lambda u, t: bell(tau * u, t),
    43,
    36,
    panel,
    lambda t, v: (729 + 11 * sin(t * tau), 218 + 49 * sin(v * pi)),
)
for i in (2, 3, 5, 7, 8):
    line(lambda t: bell(t * tau, i / 12), 2.1, gold if i == 7 else brass, 44)
for i in range(15):
    orb(bell(tau * i / 15, 0.365), 2.3, 2.3, 2.3, brass, 8)
b.bone = "Clapper"
line([(736, 219, 11), (729, 292, 22)], 3.6, iron)
orb((730, 287, 17), 9.7, 11, 9.7, brass, 16)
# Wide open glove, hollowed at the palm and laced in two rows. Heavy
# finger pads overlap the palm so their creases can shut on the reply.
b.bone = "Glove"
orb((429, 827, 458), 79, 71, 67, skin, 28)


def palm(a, v):
    x, y, d, w, h = rows(
        [
            (411, 749, 399, 59, 56),
            (422, 788, 418, 79, 76),
            (429, 843, 465, 92, 84),
            (430, 892, 504, 117, 83),
            (433, 933, 519, 135, 83),
            (437, 1008, 518, 137, 75),
            (446, 1081, 509, 129, 67),
            (446, 1122, 503, 122, 49),
            (443, 1144, 499, 98, 25),
            (442, 1145, 493, 1, 1),
        ],
        v,
    )
    p = x + w * sin(a)
    d += (h + 1.8 * cos(17 * a + v * 11)) * cos(a)
    if cos(a) > 0:
        d -= 35 * peak(p, 448, 28) * peak(y, 1008, 43)
        d += 12 * peak(abs(p - 448), 49, 12) * peak(y, 1009, 53)
    return V((p, y, d))


grid(
    "Old hide",
    lambda u, t: palm(tau * u, t),
    97,
    64,
    panel,
    lambda t, v: (396 + 34 * sin(3 * tau * t), 813 + 74 * v),
)
for s in (-1, 1):

    def slit(t):
        return V(
            (
                448 + s * (sin(pi * t) ** 1.74 * 29 + 2.63 + 2 * sin(t * 8)),
                923 + 175 * t,
                591 + 13 * sin(pi * t),
            )
        )

    line(slit, lambda t: 3.7 + 4 * sin(pi * t), skin, 28, 9)
    for j in range(4):
        line(
            lambda t: slit(t)
            + X * s * (5 + j * 3)
            + Z * (4 - 1.8 * j + 0.4 * cos(t * 33 + j)),
            0.98,
            umber if j % 2 else brass,
            29,
        )
    for j in range(17):
        t = 0.128 + j * 0.044
        p = slit(t) + X * (s * 8) + Z * 4
        line([p - D * 1.3, p + D * 1.3], 1.16, dentin, 4)
for i, points in enumerate(digits):
    b.bone = f"Pad.{i}.0"
    c = curve(points)
    r = [41, 34, 37, 35, 29][i]

    def roll(t, v):
        return (
            r
            * (0.951 + 0.06 * cos(t * tau * 3) + 0.027 * cos(t * 79))
            * (1 + 0.029 * sin(tau * v * 4 + 3 * t))
        )

    geometry = baton(
        c, roll, lambda t, v: (416 + 18 * sin(v * tau), 1162 + 135 * t), 44, 22
    )
    for j in (0.17, 0.44, 0.72):
        for k in (-0.014, 0.009):
            line(lambda u: geometry(j + k, u), 1.64, skin if k < 0 else satin, 23)
    for k in (0.23, 0.751):
        line(lambda t: geometry(t, k), 1.14, umber, 31)
    b.bone = f"Pad.{i}.2"
    orb(c(0.995), r * 0.986, r * 1.2, r * 0.97, skin, 17)

    def pad(a, v):
        base = c(0.974)
        f = (c(1) - c(0.88)).normalized()
        u = f.orthogonal().normalized()
        return base + r * (
            f * sin(pi * v / 2) * 1.41
            + 1.04 * cos(pi * v / 2) * (u * cos(a) + f.cross(u) * sin(a))
        )

    grid(
        "Stippled pad",
        lambda t, v: pad(t * tau, v),
        22,
        10,
        panel,
        lambda u, v: (419 + 23 * cos(tau * u), 1293 + 42 * v),
    )
# A broad strap goes twice around the cuff. Its buckle and ferrule are
# rigid parts of the forearm while the palm rocks at the wrist.
b.bone = "Forearm.-1"
arm = curve(
    [(375, 597, 234), arms[-1][1], (399, 712, 341), arms[-1][2], (428, 863, 471)]
)


def glove_radius(t, v):
    return 64 + 25 * t + 6 * sin(23 * t) + 3 * cos(12 * tau * v + t * 7)


sock = baton(
    arm, glove_radius, lambda t, v: (411 + 36 * cos(v * tau), 673 + 151 * t), 51, 43
)
for j in (0.248, 0.721):

    def leather(u, t):
        x = j + 0.062 * (2 * t - 1)
        a = arm(x)
        return a.lerp(sock(x, u), 1.14)

    grid(
        "Harness",
        leather,
        56,
        12,
        panel,
        lambda u, t: (427 + 27 * sin(u * tau), 737 + t * 29),
    )
    for v in (0, 0.095, 0.923, 1):
        line(lambda u: leather(u, v), 1.7, brass if v in (0, 1) else coal, 56)
    for u in range(18):
        p = leather(u / 18, 0.5)
        orb(p, 4.34, 4.34, 4.34, brass, 9)
        orb(p * 1.016 - arm(j) * 0.016, 2.78, 2.78, 2.78, iron, 8)
    p = V((arm(j).x - 52, arm(j).y - 26, arm(j).z + 74))
    line(
        [
            p + X * 16 - D * 19,
            p + X * 16 + D * 19,
            p - X * 16 + D * 19,
            p - X * 16 - D * 19,
            p + X * 16 - D * 19,
        ],
        4,
        brass,
        18,
    )
    line([p - X * 16, p + X * 19 + Z * 4], 2.9, gold)
# Ragged cassock and embroidered orphreys.
b.bone = "Train.0"


def dress(a, t):
    x, y, z, r, d = rows(
        [
            (514, 306, 21, 105, 112),
            (511, 381, 23, 217, 146),
            (522, 479, 17, 212, 151),
            (518, 577, 14, 176, 142),
            (510, 657, 0, 169, 141),
            (511, 789, -13, 218, 158),
            (507, 918, -11, 266, 179),
            (495, 1088, -22, 304, 212),
            (490, 1248, -34, 330, 221),
            (486, 1352, -39, 352, 212),
        ],
        t,
    )
    a += 0.054 * sin(t * 6)
    p = sin(a * 21 + 3 * t) + 0.74 * cos(a * 33 - t * 3) + 0.38 * sin(12 * a - 4 * t)
    f = p * (3 + 9 * t)
    return V(
        (
            x + (r + f) * sin(a),
            y + t**5 * (17 * p + 9 * sin(a * 74) + 7 * sin(a * 114)),
            z + (d + f) * cos(a),
        )
    )


grid(
    "Habit",
    lambda t, v: dress(t * tau, v),
    229,
    61,
    panel,
    lambda u, v: (568 + 22 * sin(3 * u * tau), 798 + 467 * v),
)
for j in range(130):
    t = tau * (j + 0.37) / 130
    p = dress(t, 0.998)
    q = p + D * rand(12, 38) + X * rand(-21, 21)
    line([p, p.lerp(q, 0.53) + X * 8, q], (3.3, 0.17), satin, 5)
# Overlapping cloth sits above the main train, torn in separate falls.
for s in (-1, 1):

    def tab(u, t):
        a = s * (0.644 + 0.32 * u + 0.18 * cos(t * 5))
        return dress(a, 0.23 + 0.684 * t) + V((s * 19, 9 * cos(u * 29) * t**3, 19))

    grid(
        "Gold bands",
        tab,
        24,
        41,
        panel,
        lambda u, v: (691 + 34 * u + 9 * v, 959 + 251 * v),
    )
    for x in (0.038, 0.977):
        line(lambda t: tab(x, t), 2.4, brass, 42)

    def cloak(u, t):
        a = s * (1.058 + 2.133 * u + 0.139 * cos(6 * t))
        return dress(a, 0.144 + 0.791 * t) + V(
            (53 * sin(a), t**4 * (29 * cos(37 * u) + 32 * sin(23 * u)), 58 * cos(a))
        )

    grid(
        "Rain cloak",
        cloak,
        85,
        43,
        panel,
        lambda u, t: (172 + 23 * cos(u * 2 * tau), 1113 + 178 * t),
    )
    for j in range(65):
        t = j / 65
        p = cloak(t, 1)
        line(
            [p, p + D * rand(20, 51) + X * rand(-9, 14)],
            (3, 0.21),
            brass if j % 7 == 0 else satin,
            5,
        )
b.bone = "Spine"
for j in range(5):

    def collar(t):
        a = t * tau
        return V(
            (
                491 + (88 + 11 * j) * sin(a),
                337 + 17 * j + cos(a) * 53 + 18 * sin(a * 3 + j * 0.21),
                38 + (95 + 13 * j) * cos(a),
            )
        )

    baton(
        collar,
        lambda t, v: 24 + 7 * sin(t * 17 + j),
        lambda t, v: (477 + 33 * cos(t * tau), 411 + 26 * sin(v * tau)),
        64,
        14,
    )


def mantle(u, v):
    a = u * tau
    r = 119 + v * 146 + 15 * cos(21 * a + 2 * v)
    return V(
        (
            503 + sin(a) * r,
            336
            + 178 * v
            + 39 * cos(a)
            + 27 * sin(6 * a)
            + v**4 * (12 * sin(53 * a) + 5 * sin(121 * a)),
            29 + (r * 0.741 + 15) * cos(a),
        )
    )


grid(
    "Shoulder fall",
    mantle,
    181,
    29,
    panel,
    lambda u, v: (339 + 51 * sin(u * 5 * tau), 398 + 95 * v),
)
for s in (-1, 1):
    line(lambda t: mantle(0.5 + s * 0.5 * t, 0.98), 2, brass, 157)
for j in range(77):
    p = mantle(j / 77, 1)
    q = p + D * rand(21, 81)
    line([p, p.lerp(q, 0.57) + X * 8, q], (4.33, 0.21), satin, 6)
# Exposed neck bound into a riveted iron thimble.
b.bone = "Stump"
neckline = curve([(515, 383, 41), (484, 313, 82), (479, 276, 89)])
baton(
    neckline,
    lambda t, v: 61 + 14 * t + 5 * cos(10 * tau * v + t * 2),
    lambda t, v: (473 + 28 * sin(v * tau), 358 - 53 * t),
    27,
    33,
)


def cap(t, v):
    a = t * tau
    r, y = rows(
        [(65, 344), (62, 316), (59, 278), (59, 272), (54, 272), (50, 275), (1, 275)], v
    )
    return V(
        (
            479 + 0.25 * (y - 274) + r * cos(a),
            y - 0.22 * r * cos(a) - 27,
            89 + r * sin(a),
        )
    )


grid(
    "Iron cap", cap, 45, 18, panel, lambda t, v: (479 + 31 * cos(t * tau), 334 - 56 * v)
)
for j in range(9):
    t = j / 9
    p = cap(t, 0.54)
    line([cap(t, 0), cap(t, 0.21), p, cap(t, 0.81)], 5.1, iron, 11)
    orb(p, 4.5, 5.5, 4.6, brass, 9)
for v in (0, 0.487):
    line(lambda t: cap(t, v), 2.53, brass, 56)
# Lay a three strand rope around the waist and gather the loose ends.
b.bone = "Spine"


def braid(fn, w, n=48):
    for j in range(3):

        def p(t):
            a = t * tau * 7 + tau * j / 3
            axis = (V(fn(min(1, t + 0.001))) - V(fn(max(0, t - 0.001)))).normalized()
            u = (X if abs(axis.x) < 0.99 else Z).cross(axis).normalized()
            return V(fn(t)) + w * (u * cos(a) + u.cross(axis) * sin(a))

        line(p, w * 0.86, dentin if j % 2 else brass, n, 6)


braid(
    lambda t: (
        512 + 184 * sin(t * tau),
        606 + 21 * cos(2 * t * tau),
        16 + 156 * cos(t * tau),
    ),
    9,
    109,
)
b.bone = "Knot"
for i in range(4):
    line(
        lambda t: V(
            (
                648 + 34 * cos(t * tau),
                574 + 25 * sin(t * tau),
                188 + 17 * sin(t * tau + i * 2),
            )
        )
        + X * ((i - 2) * 7),
        9,
        dentin,
        23,
        8,
    )
for j, (q, m, n) in enumerate(
    [
        ((624, 782, 233), (638, 982, 248), "Tassel"),
        ((679, 692, 223), (692, 832, 237), "Braid"),
    ]
):
    p = V(q)
    m = V(m)
    braid(
        curve(
            [(644, 582, 195), p.lerp(V((646, 570, 233)), 0.47) + X * (28 * j - 14), p]
        ),
        7,
    )
    b.bone = n
    braid(curve([p, p.lerp(m, 0.39) + X * 4, m]), 6)
    for i in range(4):
        line(
            lambda t: p
            + V(
                (
                    14 * sin(tau * t),
                    8 * cos(t * tau) + (i - 1.5) * 10,
                    15 * cos(t * tau),
                )
            ),
            7,
            dentin,
            19,
            8,
        )
    for i in range(31):
        a = tau * i / 31
        line(
            [
                m - D * 7,
                m + D * 21 + X * (11 * cos(a)),
                m + V((24 * cos(a), rand(42, 75), 21 * sin(a))),
            ],
            (2.11, 0.36),
            dentin,
            6,
        )
    b.bone = "Knot"
for s in (-1, 1):
    k = "." + str(s)
    sh, el, wr = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([sh, sh.lerp(el, 0.45) - X * 7, el])
    baton(
        path,
        lambda t, v: 48 + 16 * sin(5 * t) + 9 * cos(9 * v * tau + t),
        lambda t, v: (393 + 21 * cos(v * tau), 582 + 51 * t),
        22,
        34,
    )

    def cape(t, v):
        r = 96 + 17 * sin(tau * 8 * v + 3 * t) + 7 * cos(15 * v * tau)
        return r * (1 - 0.24 * sin(t * pi))

    baton(path, cape, lambda t, v: (781 + 30 * sin(v * 3 * tau), 569 + 74 * t), 28, 62)
    if s > 0:
        b.bone = "Forearm.1"
        path = curve([el, el.lerp(wr, 0.47), wr])
        baton(
            path,
            lambda t, v: 31 - 15 * t + 5 * cos(tau * 9 * v + t * 1.3),
            lambda t, v: (876 + 7 * sin(v * tau), 759 + 21 * t),
            24,
            34,
        )
        b.bone = "Hand.1"
        orb(wr, 17, 18, 18, skin, 14)
        for j in range(2):
            line(
                [
                    wr - D * (7 + j * 9) - X * (4 + j * 3),
                    wr - D * (4 + j * 9) - X * (3 + j * 3),
                ],
                18,
                coal,
                4,
                12,
            )
        baton(
            curve([wr, (896, 837, 142), (899, 868, 149)]),
            lambda t, v: 15 + 18 * t + 3 * sin(v * tau * 6),
            lambda t, v: (897 + 5 * sin(v * tau), 792 + 51 * t),
            19,
            21,
        )
        for i, pts in enumerate(
            [
                [(887, 849, 136), (866, 882, 152), (862, 925, 162), (871, 959, 188)],
                [(903, 843, 156), (918, 888, 155), (910, 973, 192), (881, 1012, 213)],
                [(924, 857, 147), (941, 906, 142), (936, 974, 165), (914, 1001, 183)],
            ]
        ):
            b.bone = f"Talon.{i}"
            path = curve(pts)
            line(path, lambda t: 14 * (1 - t) ** 0.74 + 0.9, skin, 27, 10)
            for p in pts[:-1]:
                orb(p, 11, 13, 11, coal, 11)
            line(
                lambda t: path(0.702 + 0.298 * t),
                lambda t: 8 * (1 - t) ** 0.72 + 0.04,
                nail,
                15,
                8,
            )
    b.bone = "Shin" + k
    x = 470 + 285 * s
    path = curve([(481 + 217 * s, 956, 29), (x - s * 31, 1184, 18), (x, 1416, 61)])
    baton(
        path,
        lambda t, v: 56 + 17 * sin(t * pi) + 7 * sin(t * 63),
        lambda t, v: (729 + 31 * cos(v * tau), 1261 + 123 * t),
        47,
        21,
    )
    b.bone = "Foot" + k

    def sole(a, t):
        y, d, w, r = rows(
            [
                (1341, 43, 44, 49),
                (1378, 51, 52, 63),
                (1415, 89, 53, 106),
                (1434, 114, 57, 134),
                (1456, 117, 61, 139),
                (1473, 117, 62, 141),
                (1476, 117, 62, 140),
                (1476, 117, 1, 1),
            ],
            t,
        )
        return V(
            (x + s * (d + r * cos(a) - 55) * 0.202 + w * sin(a), y, d + r * cos(a))
        )

    grid(
        "Worn leather",
        lambda u, t: sole(u * tau, t),
        41,
        21,
        panel,
        lambda u, v: (166 + 27 * cos(2 * u * tau), 1387 + 78 * v),
    )
    for i in (0.142, 0.28, 0.639, 0.711):
        line(lambda t: sole(t * tau, i), 2.31, brass if i < 0.15 else skin, 39)
# A weather torn lining snags on the ribs and the empty shoulder.
b.bone = "Spine"


def hood(t, v):
    a = t * tau
    r = 72 + v * 38
    return V(
        (
            493 + r * sin(a),
            309 + 52 * v + 18 * cos(a) + 7 * sin(17 * a),
            51 + r * cos(a),
        )
    )


grid(
    "Gorget",
    hood,
    99,
    15,
    panel,
    lambda u, t: (490 + 33 * cos(u * 4 * tau), 409 + 18 * t),
)
for s in (-1, 1):
    b.bone = "Arm." + str(s)

    def drapery(t, v):
        a = 0.72 + v * 1.91
        return V(arms[s][1]) + V(
            (
                s * (87 + 14 * sin(23 * v + t * 4)) * sin(a),
                -47 + 188 * t + 27 * cos(v * 29) * t**3,
                91 * cos(a) - 61 * t,
            )
        )

    grid(
        "Loose red lining",
        drapery,
        19,
        40,
        panel,
        lambda t, v: (775 + 16 * cos(4 * v * tau), 599 + 84 * t),
    )
    for j in range(24):
        p = V(drapery(1, j / 24))
        line([p, p + D * rand(4, 61)], (2.94, 0.13), satin, 4)
# Worn twin bindings down the back, broken off at the uneven hem.
b.bone = "Train.0"
for sign in (-1, 1):

    def banding(u, t):
        a = pi + sign * (0.29 + 0.21 * u + 0.114 * sin(3 * t))
        return dress(a, 0.263 + 0.659 * t) + V(
            (-sign * 31, 9 * t**3 * cos(u * 31), -71)
        )

    grid(
        "Parish embroidery",
        banding,
        15,
        41,
        panel,
        lambda u, t: (690 + 31 * u + 7 * t, 962 + 251 * t),
    )
    for u in (0.03, 0.89):
        line(lambda t: banding(u, t), 1.7, brass, 47)
    for u in range(22):
        p = banding(u / 22, 1)
        line([p, p + D * rand(9, 43) + X * rand(-5, 4)], (1.93, 0.18), satin, 5)
b.bone = "Spine"
for k in range(4):

    def end(t):
        p = mantle(0.31 + t * 0.38, 0.75 + k * 0.052)
        p.z -= 23
        return p

    line(end, 2.2, brass if k % 2 else satin, 91)
for s in (-1, 1):
    for i in range(6):
        p = V((498 + s * 83, 362 + 8 * i, -108 - i * 5))
        line(
            [
                p,
                V((505, 399 + 15 * i, -152 - i * 8)),
                V((524 - s * 83, 367 + 8 * i, -99 - i * 4)),
            ],
            3.4,
            brass,
            19,
        )
# The bell's two dissimilar answers. An echo of the iron nimbus from
# the hand, then the gilded tracery at the head of the stone tower.
for i in (0, 1):
    b.bone = f"Echo.{i}"

    def voice(a, r, z=0):
        return V(origin) + V((r * sin(a), r * cos(a), z))

    for r in (199, 226, 241):
        line(
            lambda t: voice(tau * t, r, 23 * cos(t * tau * 12)),
            3 if r != 226 else 5,
            breath,
            93,
        )
    if i == 0:
        for j in range(10):
            a = tau * j / 10
            line(
                [voice(a, 138, -31), voice(a, 211, 0), voice(a, 284, 61)],
                lambda t: 11 * sin(pi * t) ** 0.7,
                hymn,
                9,
                8,
            )
            line(
                [voice(a, 175), voice(a + pi / 10, 218), voice(a + pi / 5, 175)],
                2.1,
                breath,
                11,
            )
    else:
        for j in range(6):
            a = tau * j / 6
            line(
                [
                    voice(a, 27, 41),
                    voice(a - 0.32, 135, 0),
                    voice(a, 201, -42),
                    voice(a + 0.32, 135, 0),
                    voice(a, 27, 41),
                ],
                5.1,
                hymn,
                29,
            )
            line([voice(a, 218), voice(a, 265, -163)], (7, 0.03), breath, 8)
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
    x, y, d = (v.co.x * S + 512, 1476 - v.co.z * S, -v.co.y * S)
    if label == "Train.0":
        f = (atan2(x - 486, d + 32) % tau) * 10 / tau
        i = int(f)
        h = max(0, min(1, (y - 529) / 684))
        weigh(
            v,
            label,
            [
                ("Spine", 1 - h),
                (f"Train.{i}", h * (1 - f + i)),
                (f"Train.{(i+1)%10}", h * (f - i)),
            ],
        )
    elif label.startswith("Pad."):
        i = int(label.split(".")[1])
        points = digits[i]
        j = min(1, int(y >= points[1][1]))
        h = max(0, min(1, (y - points[j][1]) / (points[j + 1][1] - points[j][1])))
        h = h * h * (3 - 2 * h)
        weigh(v, label, [(f"Pad.{i}.{j}", 1 - h), (f"Pad.{i}.{j+1}", h)])
counts = dict(Idle=109, Move=46, Attack=93, Hit=22, Victory=88, Yield=74)


def pose(name, t, p, key, beat):
    f = t * counts[name]
    idle = float(name == "Idle")
    breath = idle * sin(p)
    listen = beat("Idle", 0.096, 0.303, 0.431, 0.827)
    blink = beat("Idle", 0.359, 0.387, 0.396, 0.437) + beat(
        "Move", 0.43, 0.497, 0.515, 0.583
    )
    pace = float(name == "Move")
    step = pace * sin(p)
    sway = pace * cos(p)
    coil = beat("Attack", 0.011, 0.195, 0.222, 0.352)
    send = beat("Attack", 0.169, 0.321, 0.444, 0.792)
    back = beat("Attack", 0.366, 0.429, 0.466, 0.527)
    resound = beat("Attack", 0.408, 0.511, 0.596, 0.794)
    tired = beat("Attack", 0.653, 0.784, 0.84, 0.999)
    hurt = beat("Hit", 0, 0.218, 0.26, 0.769)
    check = beat("Hit", 0.07, 0.386, 0.49, 0.947)
    rouse = beat("Victory", 0.017, 0.289, 0.663, 0.99)
    ring = beat("Victory", 0.21, 0.445, 0.577, 0.806)
    sigh = beat("Victory", 0.52, 0.72, 0.814, 0.99)
    stagger = beat("Yield", 0.034, 0.381, 0.466, 0.899)
    fold = beat("Yield", 0.248, 0.966)
    kneel = beat("Yield", 0.073, 0.617)
    shift = V(
        (
            0.018 * breath
            + 0.067 * sway
            - 0.082 * coil
            + 0.064 * send
            - 0.083 * resound
            + 0.036 * hurt
            - 0.041 * rouse
            - 0.071 * stagger
            - 0.113 * kneel,
            -0.02 * step
            - 0.036 * listen
            + 0.047 * coil
            - 0.123 * send
            - 0.076 * resound
            + 0.046 * hurt
            - 0.057 * rouse
            + 0.073 * fold,
            -0.014 * breath
            - 0.031 * step**2
            - 0.051 * coil
            - 0.047 * send
            - 0.068 * resound
            - 0.036 * check
            + 0.021 * rouse
            - 0.097 * stagger
            - 0.217 * kneel,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.023 * breath
        + 0.071 * pace
        + 0.057 * listen
        - 0.157 * coil
        + 0.121 * send
        - 0.115 * back
        + 0.175 * resound
        + 0.056 * tired
        - 0.207 * hurt
        + 0.068 * check
        - 0.136 * rouse
        + 0.137 * sigh
        + 0.189 * stagger
        + 0.54 * fold
    )
    spine = (
        Q(
            Z,
            0.032 * breath
            + 0.113 * step
            - 0.137 * listen
            - 0.31 * coil
            + 0.168 * send
            + 0.145 * resound
            - 0.194 * hurt
            + 0.293 * rouse
            - 0.184 * ring
            - 0.166 * fold,
        )
        @ Q(
            Y,
            0.046 * sway
            + 0.055 * listen
            - 0.147 * coil
            + 0.043 * send
            + 0.126 * resound
            + 0.163 * check
            + 0.132 * rouse
            - 0.12 * ring
            - 0.215 * kneel,
        )
        @ Q(X, pitch)
    )
    key("Spine", spine)

    def rotate(x, q, p):
        return world(x) + q @ (world(p) - world(x))

    def torso(p):
        return rotate(chest, spine, p) + shift

    key(
        "Stump",
        Q(
            Y,
            0.072 * breath
            + 0.128 * step
            + 0.218 * listen
            - 0.177 * send
            + 0.245 * resound
            - 0.2 * hurt
            + 0.169 * ring
            - 0.266 * fold,
        ),
    )
    tower = Q(
        Y,
        0.036 * breath
        + 0.066 * sway
        + 0.137 * coil
        - 0.136 * send
        - 0.077 * back
        + 0.132 * resound
        + 0.091 * hurt
        - 0.211 * rouse
        + 0.124 * fold,
    )
    key("Belfry", tower)
    toll = (
        0.12 * breath
        + 0.22 * step
        - 0.083 * listen
        + 0.31 * coil
        - 0.374 * send
        - 0.46 * back
        + 0.913 * resound
        - 0.316 * tired
        + 0.483 * hurt
        - 0.279 * check
        + 0.776 * rouse * sin(4 * p)
        + 0.265 * stagger
        - 0.343 * kneel
    )
    key("Bell", (spine @ tower).inverted() @ Q(Y, toll))
    key(
        "Clapper",
        Q(
            Y,
            -0.37 * toll
            + 0.571 * resound
            - 0.41 * back
            + 0.34 * rouse * sin(4 * p + 0.61),
        ),
    )
    key(
        "Knot",
        spine.inverted()
        @ Q(
            X,
            0.064 * breath
            + 0.221 * step
            - 0.14 * coil
            + 0.269 * send
            + 0.152 * resound
            - 0.192 * hurt
            + 0.162 * rouse
            + 0.314 * fold,
        ),
    )
    key(
        "Tassel",
        Q(
            X,
            0.095 * breath
            + 0.27 * sway
            - 0.361 * send
            + 0.36 * back
            + 0.168 * hurt
            - 0.24 * ring
            - 0.191 * fold,
        ),
    )
    key(
        "Braid",
        Q(
            Y,
            0.073 * breath
            + 0.141 * step
            + 0.237 * coil
            - 0.287 * resound
            + 0.179 * check
            + 0.214 * rouse
            - 0.326 * fold,
        ),
    )
    # Counter-rotate the bulky glove, presenting the face straight forward.
    a, e, w = arms[-1]
    upper = Q(
        Z,
        0.036 * breath
        - 0.121 * step
        + 0.099 * listen
        - 0.132 * coil
        + 0.069 * send
        + 0.282 * resound
        - 0.25 * hurt
        + 0.26 * rouse
        + 0.154 * fold,
    ) @ Q(
        X,
        -0.072 * breath
        + 0.115 * step
        - 0.184 * listen
        + 0.119 * coil
        - 0.679 * send
        + 0.36 * back
        - 0.285 * resound
        + 0.112 * tired
        - 0.284 * hurt
        - 0.843 * rouse
        + 0.149 * ring
        - 0.887 * fold,
    )
    lower = Q(
        X,
        0.046 * breath
        - 0.201 * step
        - 0.218 * listen
        - 0.27 * coil
        - 0.368 * send
        - 0.26 * back
        + 0.11 * resound
        - 0.15 * hurt
        + 0.183 * check
        - 0.38 * rouse
        - 0.331 * ring
        - 0.618 * kneel,
    )
    key("Arm.-1", upper)
    key("Forearm.-1", lower)
    reach = spine @ upper @ lower
    q = Q(
        Y,
        0.067 * breath
        + 0.097 * step
        + 0.166 * listen
        - 0.121 * coil
        - 0.169 * send
        + 0.154 * resound
        + 0.169 * hurt
        + 0.261 * rouse
        - 0.272 * fold,
    ) @ Q(
        X,
        0.067 * breath
        + 0.058 * sway
        - 0.132 * listen
        + 0.046 * coil
        - 0.849 * send
        + 0.273 * back
        + 0.399 * resound
        - 0.261 * hurt
        - 1.082 * rouse
        - 0.132 * ring
        - 1.096 * fold,
    )
    key("Glove", reach.inverted() @ q)
    wrist = (
        torso(a) + spine @ upper @ (world(e) - world(a)) + reach @ (world(w) - world(e))
    )
    face = wrist + q @ (world(mask) - world(w))
    key(
        "Head",
        Q(
            Z,
            0.037 * breath
            + 0.043 * step
            - 0.074 * listen
            + 0.051 * send
            - 0.063 * resound
            + 0.058 * hurt
            - 0.053 * ring
            + 0.068 * fold,
        ),
    )
    key("Lid", Q(), -Z * (0.005 * blink + 0.004 * hurt + 0.003 * fold))
    key(
        "Halo",
        Q(
            Y,
            0.104 * breath
            + 0.14 * step
            - 0.17 * listen
            + 0.536 * coil
            - 1.12 * send
            - 0.521 * resound
            + 0.365 * hurt
            + 2.14 * rouse
            - 0.352 * fold,
        ),
    )
    for i in range(5):
        cur = (
            0.115 * breath
            + 0.086 * step
            + 0.17 * listen
            + 0.31 * coil
            - 0.135 * send
            + 0.137 * back
            + 0.231 * resound
            + 0.323 * hurt
            + 0.119 * rouse
            + 0.257 * ring
            + 0.33 * stagger
            - 0.078 * fold
        )
        for j in range(3):
            angle = cur * (0.8 + 0.17 * j + 0.052 * i)
            key(f"Pad.{i}.{j}", Q(X, -angle) if i else Q(Y, -angle))
    key(
        "Arm.1",
        Q(
            Y,
            -0.068 * breath
            + 0.124 * step
            - 0.21 * listen
            - 0.288 * coil
            + 0.216 * send
            - 0.329 * resound
            - 0.396 * hurt
            - 0.684 * rouse
            - 0.387 * fold,
        )
        @ Q(
            X,
            0.048 * breath
            - 0.154 * step
            - 0.274 * coil
            + 0.299 * send
            + 0.169 * back
            - 0.523 * resound
            + 0.134 * hurt
            - 0.33 * rouse
            + 0.266 * stagger
            - 0.638 * fold,
        ),
    )
    key(
        "Forearm.1",
        Q(
            X,
            -0.158 * breath
            - 0.163 * step
            - 0.331 * listen
            - 0.527 * coil
            - 0.114 * send
            - 0.571 * resound
            - 0.681 * hurt
            - 0.442 * rouse
            - 0.387 * ring
            - 0.226 * fold,
        ),
    )
    key(
        "Hand.1",
        Q(
            Z,
            0.16 * breath
            + 0.313 * step
            - 0.263 * listen
            + 0.382 * coil
            - 0.531 * resound
            + 0.368 * hurt
            + 0.334 * rouse
            + 0.527 * fold,
        ),
    )
    for i in range(3):
        key(
            f"Talon.{i}",
            Q(
                X,
                -0.147 * breath
                + 0.151 * step
                + 0.28 * coil
                - 0.41 * send
                - 0.334 * hurt
                + 0.26 * rouse
                - 0.248 * fold,
            )
            @ Q(
                Y,
                (i - 1)
                * (
                    0.048 * breath
                    + 0.11 * step
                    - 0.163 * resound
                    - 0.179 * ring
                    - 0.122 * fold
                ),
            ),
        )
    for s in (-1, 1):
        rise = max(0, s * sway)
        pos = V(
            (
                s * 0.018 * rise,
                -s * 0.139 * step - s * 0.045 * coil - (0.118 * send if s < 0 else 0),
                0.095 * rise,
            )
        )
        key(f"Foot.{s}", Q(), pos - shift)
        key(f"Shin.{s}", Q(X, -0.13 * rise - 0.19 * kneel), pos - shift)
    for j in range(10):
        a = tau * j / 10
        flow = idle * sin(a + p) + pace * sin(p - 2 * a)
        key(
            f"Train.{j}",
            Q(
                Z,
                0.032 * flow
                + 0.054 * coil
                - 0.092 * send
                + 0.043 * resound
                + 0.126 * rouse
                - 0.065 * fold,
            ),
            V(
                (
                    0.018 * flow + 0.017 * step,
                    -0.091 * step * sin(a) - 0.057 * send + 0.079 * fold,
                    0.026 * pace * (1 + sin(a + p)) + 0.044 * fold * (1 + cos(a)),
                )
            )
            - shift,
        )

    def ramp(a, b):
        r = min(1, max(0, (f - a) / (b - a)))
        return r * r * (3 - 2 * r) if name == "Attack" else 0

    bell = (
        torso((692, 343, 11))
        + spine @ tower @ (world(pendant) - world((692, 343, 11)))
        + Q(Y, toll) @ (world((732, 279, 22)) - world(pendant))
    )
    for i, target in enumerate((41, 54)):
        bone = f"Echo.{i}"
        start = face if i == 0 else bell
        travel = ramp(target - 11, target)
        center = start.lerp(V((0, -1.315, 0.651)), travel)
        center.y -= 0.138 * ramp(target, target + 7)
        center = center.lerp(
            world(origin),
            1 - ramp(target - 18, target - 13) + ramp(target + 9, target + 18),
        )
        intensity = ramp(target - 11, target) - ramp(target, target + 8)
        key(bone, Q(Y, (-1 + 2 * i) * pi * 0.75 * intensity), center - world(origin))
        pb = rig.pose.bones[bone]
        pb.scale = (max(0.0001, intensity),) * 3
        pb.keyframe_insert("scale", frame=round(f))


bake(rig, counts.values(), pose)
