"""Mardek Twice Paid. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the cheeks, chipped tooth and balance independently.
"""

from pathlib import Path
import bpy, sys, random
from math import pi, tau, cos, sin, sqrt, exp

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake
from portrait import portrait, material, finish
from measured import paint, uv

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = bpy.data.objects.new(
    "Mardek Twice Paid", bpy.data.armatures.new("Exciseman of the Bitter Road")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The salt tax", bpy.data.meshes.new("Mardek Twice Paid"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1723)
rand = rng.uniform
panel = paint(
    "Mardek Twice Paid's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/mardek_twice_paid.png",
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


coal = enamel("Burnished black", (0.082, 0.057, 0.041), 0.68, 0.42)
iron = enamel("Pitted iron", (0.083, 0.064, 0.052), 0.59, 0.45)
gold = enamel("Bell metal", (0.427, 0.225, 0.087), 0.72, 0.4)
brass = enamel("Antique brass", (0.211, 0.096, 0.038), 0.62, 0.53)
S = 545


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1173 - y) / S))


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
            return x / 800, 1 - y / 1200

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


ivory = enamel("Bone comb", (0.417, 0.331, 0.261), 0.02, 0.47)
dentin = enamel("Twisted hemp", (0.246, 0.153, 0.097))
velvet = enamel("Velvet fold", (0.009, 0.007, 0.009))
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)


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


D = V((0, 1, 0))
root = (400, 692, -27)
cage = (400, 498, 22)
neck = (390, 263, 73)
chin = (398, 212, 166)
halo = (386, 16, 21)
arms = {
    -1: ((206, 347, 54), (161, 487, 204), (328, 383, 319)),
    1: ((575, 352, 48), (634, 468, 196), (477, 382, 317)),
}
legs = {
    -1: ((295, 745, -45), (287, 909, 101), (206, 988, 24), (145, 1103, 124)),
    1: ((536, 743, -76), (562, 922, 47), (506, 1017, -91), (618, 1104, -32)),
}
pans = {-1: (64, 205, 7), 1: (707, 205, 7)}
seed = (404, 215, 224)
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", chin, "Head")
joint("Jowls", (390, 224, 145), "Head")
joint("Halo", halo, "Root")
joint("Clasp", (403, 339, 354), "Spine")
joint("Belly", (400, 538, 123), "Spine")
joint("Purse", (271, 611, 244), "Root")
joint("Bottle", (558, 635, 229), "Root")
joint("Mantle", (395, 289, -74), "Spine")
joint("Train", root, "Root")
joint("Tooth", seed)
joint("Glint", seed, "Tooth")
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Clasp")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Lid" + k, (395 + 26 * s, 177, 172), "Head")
    joint("Scale" + k, pans[s], "Halo")
    joint("Dish" + k, (pans[s][0], 309, 7), "Scale" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Shin" + k, legs[s][1], "Thigh" + k)
    joint("Hock" + k, legs[s][2], "Shin" + k)
    joint("Foot" + k, legs[s][3])
    joint("Skirt" + k, root, "Root")
    joint("Coins" + k, (400 + s * 69, 629, 288), "Root")
bpy.ops.object.mode_set(mode="OBJECT")
ruddy = enamel("Flushed", (0.203, 0.066, 0.038))
skin = enamel("Soft leather", (0.219, 0.109, 0.066))
lip = enamel("Brandy", (0.096, 0.018, 0.011))
crease = enamel("Pinched skin", (0.049, 0.015, 0.009))
dark = enamel("Dark mouth", (0.005, 0.001, 0.001))
ivory = enamel("Ground enamel", (0.418, 0.289, 0.143), 0.09, 0.41)
molar = enamel("Gold filling", (0.491, 0.268, 0.059), 0.43, 0.341)
spark = enamel("Salt", (0.802, 0.58, 0.287), light=1.2)
jet = enamel("Horn", (0.021, 0.011, 0.008), 0.084, 0.53)
husk = enamel("Hair", (0.047, 0.023, 0.016))
ash = enamel("Grey locks", (0.103, 0.072, 0.051))
wine = enamel("Royal mulberry", (0.066, 0.004, 0.008))
velour = enamel("Boot black", (0.015, 0.01, 0.011))
stitch = enamel("Gilt yarn", (0.277, 0.131, 0.031), 0.47, 0.58)


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


# Roll the jaw into the neck with several broad folds. The laugh lines
# continue round both corners of the grin, even as the jaw falls open.
b.bone = "Head"


def relief(x, y):
    u = abs(x - 396)
    brow = 13 * peak(u, 18, 14) * peak(y, 173 - 0.338 * u, 8) + 2.2 * sin(
        1.34 * y
    ) * peak(y, 167, 9)
    eye = -11 * peak(u, 26, 11) * peak(y, 178, 6) + 1.5 * cos(1.28 * y) * peak(
        y, 183, 5
    )
    cheek = 19 * peak(u, 43, 19) * peak(y, 194 + 0.052 * u, 12)
    crease0 = u - 45 + 19 * peak(y, 193, 9) + 17 * peak(y, 232, 8)
    laugh = (8 * peak(crease0, 7, 8) - 7 * peak(crease0, 1, 3)) * peak(y, 211, 22)
    nose = 14 * peak(u, 11, 8) * peak(y, 189, 6) + 21 * peak(u, 1, 9) * peak(y, 187, 8)
    hollows = -9 * peak(u, 0, 33) * peak(y, 214, 10)
    jaw = 13 * peak(u, 8, 9) * peak(y, 241, 7) - 8 * peak(
        y, 253 - 0.006 * u * u, 3
    ) * peak(u, 0, 48)
    return brow + eye + cheek + laugh + nose + lower_folds(y, u) + hollows + jaw


def lower_folds(y, u):
    return 3.67 * cos(0.247 * (y + 0.009 * u * u)) * peak(y, 259, 31) + 2.7 * sin(
        0.429 * y + 0.057 * u
    ) * peak(y, 249, 16)


def visage(t, v):
    x, y, d, r, h = rows(
        [
            (383, 135, 88, 0, 0),
            (383, 142, 89, 31, 41),
            (384, 154, 93, 52, 62),
            (387, 172, 94, 67, 77),
            (388, 192, 97, 76, 84),
            (388, 211, 102, 82, 89),
            (390, 229, 103, 87, 93),
            (391, 241, 106, 89, 96),
            (393, 254, 109, 84, 89),
            (394, 257, 104, 81, 86),
            (395, 266, 112, 89, 101),
            (395, 276, 111, 88, 96),
            (396, 281, 105, 78, 81),
            (397, 291, 108, 81, 93),
            (397, 302, 105, 73, 92),
            (397, 312, 86, 64, 86),
            (397, 318, 74, 19, 36),
        ],
        v,
    )
    a = tau * t
    x += r * sin(a)
    y -= 0.0023 * (x - 391) ** 2 * peak(y, 263, 39)
    z = d + h * cos(a) + max(0, cos(a)) ** 0.41 * relief(x, y)
    return V((x, y, z))


def facepaint(t, v):
    x, y, d = visage(t, v)
    if cos(t * tau) < 0.07:
        return (327 + 12 * sin(tau * t), 212 + 29 * v)
    return (x + 5 + peak(y, 201, 41) * 3, min(294, max(154, y)))


grid("Baron", visage, 119, 93, panel, facepaint)
# A broad tip and parted alae, joined across a compressed nasal bridge.
baton(
    curve([(396, 176, 173), (397, 184, 191), (399, 189, 199), (400, 194, 197)]),
    lambda t, v: 3.4 + 6.8 * sin(t * pi) ** 0.67,
    lambda t, v: (402 + 7 * sin(tau * v), 178 + 15 * t),
    19,
    17,
)
for s in (-1, 1):
    p = V((398 + s * 11, 190, 192))
    line(
        [
            p - X * 6 * s + Z * 3,
            p + X * 3 * s - D * 2 + Z * 3,
            p + X * 6 * s,
            p + D * 4 + X * 6 * s - Z * 4,
        ],
        (4.33, 2.21),
        ruddy,
        11,
    )
    orb(p + D * 3 + Z * 3, 4, 2.23, 2.73, crease)

    # Sly slits tucked beneath the hairy ridges.
    def eye(t, v):
        a = 2 * t - 1
        return V(
            (
                396 + s * (26 + 10 * a),
                178 + 0.81 * a + (v - 0.5) * 4.91 * sin(pi * t) ** 0.55,
                172 - 4.17 * a * a - 3.96 * a,
            )
        )

    b.bone = "Head"
    grid("Orbit", eye, 21, 6, skin)
    orb((396 + s * 26, 178, 172.34), 3.21, 2.49, 1.17, crease, 12)
    orb((396 + s * 26, 178, 173.44), 1.83, 2.07, 0.64, dark)
    orb((397 + s * 26, 177.3, 174), 0.76, 0.64, 0.49, spark, 8)
    for j in (0, 1):
        b.bone = "Lid." + str(s) if not j else "Head"

        def lid(t, v):
            p = eye(t, j)
            return p + V(
                (
                    0,
                    (2 * j - 1) * 7 * v,
                    2.11 + 1.97 * sin(pi * v) - 4.3 * v - 3 * abs(t * 2 - 1) ** 6,
                )
            )

        grid(
            "Slit",
            lid,
            24,
            8,
            panel,
            lambda t, v: (395 + s * (15 + 22 * t), 178 + (j * 2 - 1) * (2 + 6 * v)),
        )
        line(lambda t: lid(t, 0), lambda t: 0.89 * sin(pi * t) ** 0.51, crease, 19)
    for i in range(15):
        t = i / 15
        p = V((396 + s * (9 + 22 * t), 174 - 12 * t - 3 * sin(pi * t), 185 - 16 * t))
        line([p, p - D * 3 + X * s * 4, p + X * s * 8 - D * 4], (0.81, 0.03), husk, 6)

    # Rolled ears and a fine crop of dark curls.
    def pinna(t, v):
        return V(
            (
                386 + s * (65 + 24 * t),
                226 - 31 * t + (v - 0.5) * 39 * sin(pi * t),
                105 + 17 * cos(tau * v) * sin(pi * t) + 19 * sin(3 * t),
            )
        )

    grid(
        "Ear", pinna, 19, 13, panel, lambda t, v: (315 + 4 * sin(tau * v), 222 + 8 * t)
    )
    for i in (0, 1):
        line(lambda t: pinna(t, i), lambda t: 2.32 * sin(pi * t), ruddy, 19)
    for i in range(46):
        p = V((385 + s * rand(54, 77), rand(174, 213), rand(46, 95)))
        q = V((388 + s * rand(84, 116), rand(232, 287), rand(18, 91)))
        path = curve(
            [
                p,
                p - X * 6 * s - D * 15,
                p.lerp(q, 0.43) + X * s * 16,
                q,
                q + D * 17 - X * s * 8,
            ]
        )
        line(
            lambda t: path(t) + V((3 * cos(17 * t + i), 0, 6 * sin(17 * t + i))),
            (rand(1.7, 5), 0.08),
            husk if i % 5 else ash,
            19,
            4,
        )


# The same chipped crown repeats in every socket. Cut the missing
# corner into the front and carry it through to the thrown molar.
def enamelpoint(t, v):
    a = tau * t
    width = sin(pi * v) ** 0.234
    chip = peak(v, 0.775, 0.118) * peak(sin(a), 0.561, 0.173) * max(0, cos(a))
    return V(
        (
            width * sin(a) * (1 - 0.215 * chip),
            2 * v - 1 - 0.162 * chip,
            width * cos(a) * (1 - 0.6 * chip),
        )
    )


def tooth(p, rx, ry, d, mat, n=11):
    def fn(t, v):
        u, h, z = enamelpoint(t, v)
        return p + V((u * rx, h * ry, z * d))

    grid("Chipped crown", fn, n, n - 2, mat)


def grin(t, v):
    u = 2 * t - 1
    return V(
        (
            399 + 41 * u,
            214
            - 7.1 * u * u
            - 2 * u
            + 0.91 * cos(6 * u)
            + (v - 0.5) * 19 * sin(pi * t) ** 0.63,
            201 - 18 * u * u + 3 * u,
        )
    )


b.bone = "Head"
grid("Grin", grin, 37, 9, dark)
for row in (0, 1):
    b.bone = "Jaw" if row else "Head"
    for i in range(11):
        u = (i + 0.423 + 0.146 * row) / 11
        p = grin(u, 0.251 + 0.456 * row) + Z * 2
        tooth(p, 3.81, 5.16 * sin(pi * u) ** 0.57, 3.6, ivory)
    for j in range(3):
        line(
            lambda t: grin(t, row)
            + D * (2 * row - 1) * (1.9 + j * 2.76)
            + Z * (3.4 - 2.47 * j),
            lambda t: 2.714 * sin(t * pi) ** 0.61,
            ruddy if j else lip,
            28,
        )
b.bone = "Head"
for s in (-1, 1):
    line(
        [(397 + 13 * s, 191, 186), (396 + 37 * s, 197, 193), (396 + 48 * s, 216, 181)],
        lambda t: 2.11 * sin(t * pi),
        ruddy,
        18,
    )


# A flash of salt uncoils as he pays the player back.
def flying(p, r):
    tooth(p, 51 * r, 42 * r, 43 * r, molar, 21)
    for s in (-1, 1):
        line(
            [
                p + D * (12 * r) + X * s * 19 * r,
                p + D * (54 * r) + X * s * 26 * r,
                p + D * (93 * r) + X * s * 17 * r,
            ],
            (17 * r, 0.38 * r),
            ivory,
            14,
            8,
        )
    braid(p + D * 19 * r, 45 * r, 14 * r, 2 * r, gold, 29)


b.bone = "Tooth"
flying(V(seed), 1)
b.bone = "Glint"
for j in range(2):
    line(
        lambda t: V(seed)
        + V(
            (
                (49 + 71 * t) * sin(t * tau + j * pi),
                (49 + 71 * t) * cos(t * tau + j * pi),
                -48 + 136 * t,
            )
        ),
        (3.2, 0.39),
        spark,
        41,
    )
for j in range(27):
    p = V(seed) + V((rand(-81, 81), rand(-81, 81), rand(-73, 88)))
    orb(p, 1.8, 3.1, 1.82, spark, 6)
for s in (-1, 1):
    b.bone = "Dish." + str(s)
    flying(V(pans[s]) + D * 96, 0.136)
# Three fluted black horns. The straight central spike is long enough
# to pass within a fingertip of the top of his scales.
b.bone = "Head"
for s in (-1, 0, 1):
    if s:
        path = curve(
            [
                (386 + 51 * s, 164, 93),
                (386 + 82 * s, 149, 82),
                (386 + 101 * s, 124, 91),
                (386 + 87 * s, 106, 127),
                (386 + 54 * s, 109, 153),
            ]
        )
    else:
        path = curve([(385, 152, 136), (385, 118, 139), (384, 72, 142), (385, 37, 148)])

    def hornsize(t, v):
        return (26 if s else 19) * (1 - t) ** 0.83 * (
            1 + 0.081 * cos(8 * v * tau + 4 * t) + 0.048 * sin(117 * t)
        ) + 0.27

    core = baton(
        path,
        hornsize,
        lambda t, v: (
            (300 + 9 * sin(tau * v), 151 - 31 * t)
            if s
            else (384 + 4 * sin(tau * v), 144 - 61 * t)
        ),
        47,
        18,
    )
    for i in range(16):
        t = i / 17
        line(
            lambda v: core(t + 0.007 * cos(tau * v * 5), v),
            1.73 * (1 - t) ** 0.91,
            jet if i % 3 else husk,
            17,
            4,
        )
    for j in range(5):
        line(lambda t: core(0.973 * t, 0.2 * j), (0.83, 0.13), husk, 24, 4)
    for j in range(9):
        t = j / 9
        p = core(0.072, t)
        q = core(0.003, t)
        line(
            [p, q, q + D * 8 - X * 11 * s - Z * 5],
            (6, 0.23),
            husk if j % 4 else ash,
            11,
        )
# A heavy iron arch hanging over his central horn. A loose chain at
# each end carries a hammered pan and a single chipped tooth.
b.bone = "Halo"


def bridge(t):
    a = pi * t
    return V((386 - 321.5 * cos(a), 205 - 189 * sin(a), 7 + 14 * sin(a)))


for j in (-1, 0, 1):
    line(
        lambda t: bridge(t) + V((-8 * j * cos(pi * t), -8 * j * sin(pi * t), 0)),
        2.7 if j else 9,
        iron if j else coal,
        71,
        8,
    )
for j in range(14):
    p = bridge((j + 0.5) / 14)
    orb(p + Z * 9, 4, 4, 4, brass, 8)
    orb(p - Z * 9, 4, 4, 4, brass, 8)
for s in (-1, 1):
    k = "." + str(s)
    p = V(pans[s])
    b.bone = "Scale" + k
    braid(p, 10, 10, 3, iron, 17)
    for j in range(4):
        a = tau * j / 4
        q = p + V((42 * sin(a), 104, 42 * cos(a)))
        line([p, q], 1.08, brass, 7)
        for i in range(13):
            r = p.lerp(q, (i + 0.54) / 13)
            line(
                lambda t: r
                + V((2 * cos(t * tau), 4.17 * sin(t * tau), 0.73 * cos(t * tau))),
                0.79,
                gold,
                9,
                4,
            )
    b.bone = "Dish" + k
    profile(
        "Balance pan",
        [
            (p.x, p.y + y, p.z, r, r)
            for y, r in [
                (125, 0),
                (122, 18),
                (117, 32),
                (108, 42),
                (104, 43),
                (104, 40),
                (109, 37),
                (118, 18),
                (121, 0),
            ]
        ],
        brass,
        n=31,
    )
    for y, w in ((104, 43), (108, 41), (122, 18)):
        line(lambda t: p + V((w * sin(t * tau), y, w * cos(t * tau))), 1.97, gold, 28)
# The lower doublet is pulled wide around the belly. Embroidered
# sprouts and gold piping track the cloth below the clasped hands.
b.bone = "Spine"


def doublet(t, v):
    a = tau * t
    y, d, w, h = rows(
        [
            (234, 36, 47, 53),
            (256, 16, 139, 139),
            (304, -4, 207, 186),
            (369, 16, 237, 218),
            (441, 21, 257, 257),
            (516, 29, 278, 287),
            (562, 17, 275, 301),
            (618, -3, 246, 281),
            (681, -18, 254, 268),
            (716, -16, 206, 246),
        ],
        v,
    )
    f = 11 * sin(16 * a + 11 * v) + 4 * cos(31 * a + 14 * v) + 6 * sin(v * 48 + 6 * a)
    return V(
        (
            400 + sin(a) * (w + f),
            y + 5 * sin(18 * v + 4 * a) + 7 * cos(11 * a + 9 * v),
            d + cos(a) * (h + f),
        )
    )


def silk(t, v):
    return (501 + 47 * sin(tau * 3 * t) + 15 * cos(v * 12), 419 + 137 * v)


grid("Brocade", doublet, 93, 61, panel, silk)
b.bone = "Belly"
for i in range(5):
    line(
        lambda t: doublet((i - 2) * 0.006, 0.183 + 0.731 * t) + Z * 3,
        (2.24 if i % 2 else 4.36),
        brass if i % 2 else stitch,
        59,
    )
for i in range(11):
    p = doublet(0, 0.252 + i * 0.058) + Z * 8
    orb(p, 6.71, 6.71, 6.71, gold, 10)
    braid(p + Z * 4, 4.18, 4.19, 1.13, brass, 11)
for s in (-1, 1):
    for i in range(5):
        for j in range(3):
            u = s * (0.035 + i * 0.031)
            v = 0.401 + 0.112 * j + 0.043 * (i % 2)
            line(
                lambda t: doublet(u + 0.009 * sin(t * tau), v + 0.035 * cos(t * tau))
                + Z * 3.71,
                1.81,
                stitch,
                22,
                4,
            )
            line(
                lambda t: doublet(
                    u + 0.012 * sin(t * 2 * tau), v + 0.047 * cos(t * tau)
                )
                + Z * 2.7,
                1.14,
                stitch,
                21,
                4,
            )
    b.bone = "Spine"
    path = curve(
        [
            (397 + s * 76, 253, 93),
            (397 + s * 92, 283, 162),
            (401 + s * 61, 329, 196),
            (400 + s * 17, 397, 243),
        ]
    )

    def collar(t, v):
        return path(t) + V(
            (s * (v - 0.5) * (51 - 19 * t), 17 * sin(t * 8 + 4 * v), 21 * sin(v * pi))
        )

    grid("Lapel", collar, 34, 13, panel, lambda t, v: (427 + 21 * v, 282 + 48 * t))
    for j in (0, 1):
        line(lambda t: collar(t, j), 2.31, stitch, 27)
    for i in range(12):
        line(
            lambda t: collar(
                (i + 0.59 + 0.411 * cos(tau * t)) / 12, 0.5 + 0.281 * sin(tau * t)
            )
            + Z * 2,
            1.51,
            stitch,
            10,
        )
    b.bone = "Belly"
# Broad oxhide belt with lapped seams and a cast buckle.
b.bone = "Root"


def belt(t, v):
    a = t * tau
    return V(
        (
            400 + (268 - 8 * v) * sin(a),
            576 + 61 * v + 18 * sin(2 * a) + 8 * cos(a),
            -3 + (325 - 18 * v) * cos(a),
        )
    )


grid("Oxhide", belt, 71, 8, panel, lambda t, v: (498 + 21 * sin(tau * t), 592 + 26 * v))
for j in (0, 1):
    line(lambda t: belt(t, j), 3.61, husk, 67)
for j in range(54):
    p = belt(j / 54, 0.51)
    orb(p, 4.51, 4.51, 4.51, brass, 7)
for j in range(9):
    t = (j + 0.5) / 9
    for sign in (-1, 1):
        line(lambda v: belt(t + sign * 0.005, v), 3.7, brass, 8)
p = belt(0, 0.45) + Z * 12
line(
    [
        p - X * 29 - D * 18,
        p - X * 32 + D * 21,
        p + X * 30 + D * 24,
        p + X * 31 - D * 21,
        p - X * 29 - D * 18,
    ],
    5.12,
    gold,
    22,
)
line([p - X * 31, p + X * 7], 4.21, brass, 8)
# Separate purses, salt phial and strings of toll coins. Grooves are
# cut in the cast medallions, with a larger seal at the end of each.
for s in (-1, 1):
    b.bone = "Coins." + str(s)
    path = curve(
        [(400 + s * 18, 641, 321), (400 + s * 73, 671, 303), (400 + s * 149, 653, 271)]
    )
    line(path, 2.83, brass, 27)
    for i in range(6):
        u = i * 0.168 + 0.04
        p = path(u)
        r = 18 if i == 3 else 11
        q = p + V((4 * sin(i), r + 5 + 9 * cos(i * 8), 8.29))
        line([p, q], 2, gold, 7)
        line([q - Z * 3, q + Z * 3], r, stitch, 4, 19)
        braid(q + Z * 4, r, r, 1.4, gold, 13)
        line(
            [q - X * r * 0.792 + Z * 4, q + Z * 6, q + X * 0.792 * r + Z * 4],
            1.32,
            brass,
            6,
        )
        line(
            [q - D * r * 0.873 + Z * 4, q + Z * 6, q + D * r * 0.873 + Z * 4],
            1.32,
            brass,
            6,
        )
        orb(q + Z * 6, 3, 3, 2, gold, 7)
b.bone = "Purse"
line([(271, 599, 239), (271, 632, 264)], 9, husk, 8, 9)


def bag(t, v):
    a = tau * t
    y, d, r = rows(
        [
            (617, 262, 26),
            (626, 264, 16),
            (638, 267, 21),
            (661, 282, 41),
            (693, 277, 47),
            (707, 271, 32),
            (712, 269, 0),
        ],
        v,
    )
    w = r + (5 * sin(a * 13 + 3 * v) + 4 * sin(a * 7 + 4 * v)) * sin((1 - v) * 2.11)
    return V((270 + w * sin(a), y, d + w * cos(a)))


grid(
    "Coin purse",
    bag,
    39,
    16,
    panel,
    lambda t, v: (394 + 22 * sin(tau * t), 634 + 58 * v),
)
for y in (626, 631):
    line(
        lambda t: V((270 + 22 * sin(t * tau), y, 267 + 22 * cos(t * tau))),
        3.16,
        brass,
        19,
    )
for s in (-1, 1):
    line(
        [(268, 631, 285), (272 + 17 * s, 647, 307), (271 + 22 * s, 671, 317)],
        (3, 1.4),
        husk,
        11,
    )
b.bone = "Bottle"
line([(558, 626, 237), (558, 664, 257)], 5.19, brass, 11)
profile(
    "Phial",
    [
        (558, y, 259, r, r)
        for y, r in [
            (659, 3),
            (664, 9),
            (688, 13),
            (711, 27),
            (738, 24),
            (753, 11),
            (758, 0),
        ]
    ],
    brass,
    n=21,
)
for y, w in [(664, 11), (681, 13), (701, 24), (726, 28), (744, 22)]:
    line(
        lambda t: V((558 + w * sin(t * tau), y, 259 + w * cos(t * tau))), 2.72, gold, 25
    )
for i in range(11):
    line(
        lambda t: V(
            (
                558 + 28 * sin((i + 0.321 * cos(t * tau)) * tau / 11),
                713 + 11 * sin(t * tau),
                259 + 28 * cos((i + 0.321 * cos(t * tau)) * tau / 11),
            )
        ),
        1.38,
        gold,
        11,
    )
# Two overlapping embroidered skirts. An outer black cloak hangs
# deep enough to frame the stork legs without obscuring the ankles.
for s in (-1, 1):
    b.bone = "Skirt." + str(s)

    def fall(t, v):
        a = t * (pi + 0.061) - 0.043 + 0.06 * sin(7 * v)
        r = 259 + 18 * v + 14 * cos(13 * a - 4 * v) + 6 * sin(26 * a + 6 * v)
        y = 600 + 319 * v + v**3 * (29 * cos(7 * a) + 16 * sin(31 * a) - 36 * sin(a))
        return V((400 + s * r * sin(a), y, -12 + (r + 21 - 34 * v) * cos(a)))

    grid(
        "Skirt",
        fall,
        78,
        36,
        panel,
        lambda t, v: (468 + 42 * cos(16 * t), 736 + 119 * v + 19 * sin(t * 27)),
    )
    for i in range(2):
        line(lambda t: fall(t, 0.861 + 0.073 * i), 2.48, stitch, 79)
        line(lambda t: fall(0.007 + 0.016 * i, t), 2.71, stitch, 41)
    for i in range(36):
        t = (i + 0.5) / 36
        line(
            lambda v: fall(t + 0.009 * cos(tau * v), 0.896 + 0.033 * sin(2 * tau * v)),
            1.71,
            stitch,
            11,
        )
        p = fall(t, 0.921)
        q = fall(t, 1)
        line(
            [p, q - X * 8, q + D * rand(7, 47)], (12, 0.31), wine if i % 3 else husk, 8
        )
    for i in range(9):
        t = 0.093 + i * 0.108
        line(lambda v: fall(t + 0.011 * sin(8 * v), v * 0.841), 2.11, wine, 19)
b.bone = "Mantle"


def cloak(t, v):
    a = 0.644 + (tau - 1.288) * t
    y, d, r, h = rows(
        [
            (225, 9, 112, 114),
            (256, 1, 183, 156),
            (341, -13, 261, 215),
            (513, -37, 289, 286),
            (722, -58, 317, 311),
            (953, -96, 333, 357),
        ],
        v,
    )
    f = 11 * sin(a * 18 + 9 * v) + 7 * cos(a * 27 + 5 * v) + 5 * sin(a * 47 - v * 11)
    tear = v**3 * (45 * sin(a * 11) + 16 * sin(a * 23) + 9 * cos(a * 67))
    return V((400 + (r + f) * sin(a), y + tear + v * 36 * cos(a), d + (h + f) * cos(a)))


grid(
    "Doctor's cloak",
    cloak,
    119,
    42,
    panel,
    lambda t, v: (124 + 21 * sin(t * 37), 454 + 283 * v),
)
for j in range(5):
    line(
        lambda t: cloak(t, 0.116 + j * 0.046 + 0.057 * sin(t * 11)),
        7.64,
        velour if j % 2 else husk,
        68,
    )
for s in (-1, 1):
    for j in range(3):
        line(
            lambda v: cloak(abs((s + 1) * 0.5 - (0.003 + 0.011 * j)), v),
            2.44,
            brass if j % 2 else stitch,
            52,
        )
    for i in range(48):
        t = (i + 0.375) / 48
        line(
            lambda v: cloak(
                abs((s + 1) * 0.5 - (0.014 + 0.008 * cos(tau * v))),
                t + 0.011 * sin(tau * v),
            ),
            1.33,
            stitch,
            9,
            4,
        )
for i in range(62):
    t = (i + 0.31) / 62
    p = cloak(t, 0.897)
    q = cloak(t, 1)
    line([p, q + X * 8, q + D * rand(7, 66)], (14, 0.11), velour if i % 3 else husk, 8)
for i in range(29):
    t0 = (i + 0.413) / 29
    line(
        lambda u: cloak(t0 + 0.011 * sin(8 * u), 0.196 + 0.739 * u),
        3.16,
        husk if i % 4 else velour,
        23,
        4,
    )
for i in range(4):
    line(
        lambda t: cloak(t, 0.559 + i * 0.018 + 0.117 * sin(pi * t)),
        2.18,
        brass if i in (0, 3) else velour,
        79,
    )
for i in range(34):
    t = (i + 0.32) / 34
    p = cloak(t, 0.551 + 0.117 * sin(pi * t))
    orb(p, 5, 5, 5, brass, 7)
# Wide sleeves gather at embroidered cuffs. The hands make a steeple
# and wear mismatched stones turned outwards on the proximal joints.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    upper = baton(
        curve([a.lerp(e, -0.338), a, a.lerp(e, 0.58) + X * s * 11, e]),
        lambda t, v: 72 + 26 * sin(t * pi) + 8 * sin(v * tau * 11 + 4 * t),
        lambda t, v: (313 + 26 * sin(v * tau), 392 + 101 * t),
        29,
        31,
    )
    for j in range(3):
        line(
            lambda t: upper(0.48 + 0.061 * j + 0.081 * sin(3 * tau * t), t),
            3.41,
            stitch if j != 1 else wine,
            37,
        )
    b.bone = "Forearm" + k
    orb(e, 75, 78, 76, wine, 15)
    lower = baton(
        curve([e, e.lerp(w, 0.19) + X * s * 8, e.lerp(w, 0.67) + D * 7, w]),
        lambda t, v: 69 + 19 * sin(pi * t) - 29 * t * t + 7 * cos(7 * v * tau + 5 * t),
        lambda t, v: (382 + 19 * sin(tau * v), 396 + 83 * t),
        38,
        29,
    )
    for j in range(5):
        line(
            lambda t: lower(0.717 + 0.061 * j, t), 2.16, stitch if j % 2 else brass, 34
        )
    for j in range(21):
        line(
            lambda t: lower(
                0.839 + 0.083 * cos(t * tau), 0.0476 * j + 0.019 * sin(tau * t)
            ),
            1.74,
            stitch,
            13,
        )
    b.bone = "Sleeve" + k

    def drape(t, v):
        z = t * tau
        r = 61 + 19 * v + 13 * sin(z * 11 + 9 * v)
        return e + V(
            (
                sin(z) * r,
                -51 + v * (155 + 39 * cos(z * 3) + 21 * sin(11 * z)),
                cos(z) * r + 16 * v,
            )
        )

    grid(
        "Hanging cuff",
        drape,
        49,
        21,
        panel,
        lambda t, v: (298 + 21 * cos(t * tau), 429 + 133 * v),
    )
    for v in (0.816, 0.947):
        line(lambda t: drape(t, v), 2.82, stitch, 43)
    b.bone = "Hand" + k
    palm = V((402 + s * 46, 356, 362))
    palmcurve = curve([w.lerp(palm, -0.34), w, palm, palm - X * s * 16 - D * 11])
    baton(
        palmcurve,
        lambda t, v: (31 + 5 * cos(5 * tau * v + 3 * t)) * (1 - 0.97 * t**6),
        lambda t, v: (468 + 12 * cos(v * tau), 388 - 32 * t),
        21,
        19,
    )
    for i in range(5):
        u = i - 1.5
        p = palm + D * 13 * u + Z * 5 * u + X * u * s * 4
        a0 = V((402 + s * 24, 331 + 12 * u, 373 + u * 6))
        q = V((402 + s * 11, 329 + 14 * u, 376 + u * 6))
        tip = V((402 + s * 4, 332 + 15 * u, 375 + u * 6))
        if i == 4:
            p = palm - Z * 19 - D * 11
            a0 = p - X * s * 27 - Z * 13
            q = a0 - X * s * 9 + D * 5
            tip = V((402 + s * 4, 354, 327))
        finger = curve([w.lerp(p, 0.47), p, a0, q, tip])
        baton(
            finger,
            lambda t, v: 9.64 - 3.67 * t + 0.92 * cos(t * 8 * pi),
            lambda t, v: (485 + 9 * cos(v * tau), 362 - 17 * t),
            21,
            10,
        )
        orb(tip, 5.42, 5.97, 5.19, skin)
        orb(tip + Z * 4, 4.63, 3.26, 1.81, dentin, 8)
        line([w + Z * 17, p + Z * 11, a0 + Z * 8], (2.06, 0.83), skin, 14)
        if i in (0, 2) or (i == 3 and s == 1):
            p = finger(0.387)
            line([p + X * s * 4 + D * 3, p - X * s * 4 - D * 3], 11.47, gold, 6, 13)
            braid(p + Z * 11, 8.19, 8.19, 2.1, brass, 14)
            orb(p + Z * 12, 7, 7, 6, wine if i % 3 == 0 else molar, 10)
# Thin, jointed legs retain the full length of the hock. Four scaly
# toes per side spread out to support the broad body.
for s in (-1, 1):
    k = "." + str(s)
    a, e, h, w = map(V, legs[s])
    b.bone = "Thigh" + k
    center = curve([a, a.lerp(e, 0.39) + X * s * 11, e])
    baton(
        center,
        lambda t, v: 67 - 38 * t + 6 * cos(8 * tau * v),
        lambda t, v: (271 + 16 * sin(tau * v), 781 + 87 * t),
        21,
        19,
    )
    for lo, hi, name in [(e, h, "Shin"), (h, w, "Hock")]:
        b.bone = name + k
        path = curve([lo, lo.lerp(hi, 0.551), hi])
        limb = baton(
            path,
            lambda t, v: 13
            + 7 * cos(t * pi / 2)
            + 3 * cos(t * tau)
            + 2 * sin(7 * v * tau),
            lambda t, v: (241 + 7 * sin(tau * v) - 36 * t, 953 + 24 * t),
            25,
            15,
        )
        orb(lo, 23, 21, 22, husk, 12)
        for i in range(13):
            t = (i + 0.47) / 13
            line(
                lambda v: limb(t + 0.011 * sin(tau * v), v),
                1.92,
                husk if i % 3 else jet,
                15,
                4,
            )
        for i in range(3):
            line(lambda t: limb(t, i * 0.333), 1.73, ash, 18)
    b.bone = "Foot" + k
    orb(w + D * 12, 27, 21, 29, husk)
    for i in range(4):
        r = i - 1
        p = w + D * 13
        q = V((w.x + 38 * r, 1137, w.z + 66 - 21 * abs(r)))
        tip = V((w.x + 62 * r, 1157, w.z + 136 - 69 * abs(r)))
        if i == 3:
            q = V((w.x + 21 * s, 1137, w.z - 47))
            tip = q + D * 19 + X * 21 * s - Z * 31
        path = curve([w, p, q, tip])
        digit = baton(
            path,
            lambda t, v: 15 - 7 * t + 1.71 * sin(29 * t),
            lambda t, v: (130 + 11 * sin(tau * v), 1108 + 37 * t),
            21,
            10,
        )
        for j in range(6):
            line(lambda v: digit(0.34 + 0.089 * j, v), 1.61, jet, 11, 4)
        orb(tip, 9, 1173 - tip.y, 8, jet, 10)
        line(
            [
                tip,
                tip - D * 9 + X * 7 * r + Z * 14,
                V((tip.x + 19 * r, 1169, tip.z + 29)),
            ],
            (8.14, 0.1),
            jet,
            11,
        )
finish(body, rig, None)
groups = body.vertex_groups
groups.new(name="Train")
groups.new(name="Jowls")
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1173 - v.co.z * S
    if label in ("Spine", "Mantle") and y > 478:
        other = "Train" if label == "Mantle" else "Root"
        t = (y - 478) / 207
    elif label == "Head" and y > 223:
        other = "Jowls"
        t = (y - 223) / 32
    elif label.startswith("Forearm."):
        wrist = world(arms[1 if label.endswith(".1") else -1][-1])
        other = label.replace("Forearm.", "Hand.")
        t = (0.171 - (v.co - wrist).length) / 0.091
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=114, Move=54, Attack=96, Hit=26, Victory=101, Yield=79)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    rise = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.119, 0.366, 0.55, 0.83)
    blink = beat("Idle", 0.372, 0.402, 0.41, 0.441) + beat(
        "Idle", 0.761, 0.791, 0.81, 0.838
    )
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    weigh = act(0, 24, 26, 42)
    swallow = act(17, 37, 38, 49)
    spit = act(38, 49, 51, 62)
    flight = act(44, 53, 58, 68)
    cough = act(54, 67, 71, 94)
    flinch = beat("Hit", 0, 0.293, 0.331, 0.72)
    stumble = beat("Hit", 0.249, 0.571, 0.599, 0.992)
    offer = beat("Victory", 0, 0.298, 0.362, 0.571)
    crow = beat("Victory", 0.262, 0.599, 0.758, 0.993)
    topple = beat("Yield", 0, 0.139, 0.189, 0.412)
    sink = beat("Yield", 0.154, 0.69)
    fold = beat("Yield", 0.486, 0.923)
    shift = V(
        (
            0.012 * rise
            - 0.054 * step
            + 0.043 * weigh
            - 0.017 * swallow
            - 0.018 * spit
            + 0.059 * flinch
            + 0.063 * offer
            - 0.069 * crow
            + 0.043 * topple
            - 0.041 * sink,
            0.023 * step
            + 0.031 * weigh
            + 0.042 * swallow
            - 0.044 * spit
            + 0.079 * flinch
            + 0.048 * offer
            - 0.041 * crow
            + 0.075 * topple
            - 0.062 * sink,
            0.012 * rise
            - 0.026 * rock
            - 0.039 * step**2
            - 0.027 * weigh
            + 0.019 * swallow
            - 0.067 * spit
            - 0.036 * flinch
            - 0.027 * offer
            - 0.019 * crow
            - 0.031 * topple
            - 0.183 * sink
            - 0.044 * fold,
        )
    )
    key("Root", Q(), shift)
    twist = (
        0.114 * sniff
        + 0.113 * step
        - 0.174 * weigh
        + 0.11 * swallow
        + 0.013 * spit
        + 0.243 * flinch
        - 0.161 * stumble
        - 0.331 * offer
        + 0.231 * crow
        - 0.202 * topple
        + 0.096 * fold
    )
    pitch = (
        0.041 * rise
        - 0.024 * sniff
        + 0.091 * step
        + 0.133 * weigh
        - 0.189 * swallow
        + 0.238 * spit
        + 0.178 * cough
        - 0.197 * flinch
        + 0.123 * stumble
        + 0.077 * offer
        - 0.184 * crow
        - 0.167 * topple
        + 0.257 * sink
        + 0.139 * fold
    )
    spine = (
        Q(Z, twist)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.036 * rise
            + 0.083 * step
            - 0.163 * weigh
            + 0.161 * swallow
            + 0.064 * flinch
            + 0.088 * offer
            - 0.079 * crow
            + 0.149 * fold,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        -0.303 * sniff
        - 0.086 * step
        + 0.189 * weigh
        - 0.117 * swallow
        - 0.036 * spit
        - 0.127 * flinch
        + 0.18 * offer
        - 0.117 * crow
        - 0.143 * fold,
    ) @ Q(
        X,
        0.047 * rise
        + 0.051 * sniff
        + 0.167 * weigh
        - 0.271 * swallow
        + 0.092 * spit
        + 0.153 * cough
        - 0.133 * flinch
        + 0.131 * offer
        - 0.091 * crow
        + 0.117 * fold,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.041 * rise
            + 0.042 * sniff
            + 0.071 * weigh
            + 0.211 * swallow
            + 0.336 * spit
            + 0.103 * cough
            + 0.109 * flinch
            + 0.164 * crow * (1 + 0.69 * sin(5 * p))
            + 0.11 * topple,
        ),
    )
    key(
        "Jowls",
        Q(
            X,
            0.027 * rise
            + 0.031 * step
            + 0.063 * weigh
            - 0.061 * swallow
            + 0.081 * spit
            + 0.069 * cough
            - 0.066 * flinch
            + 0.071 * crow
            + 0.112 * fold,
        ),
    )
    key(
        "Belly",
        Q(
            X,
            0.006 * rise
            + 0.008 * step
            - 0.011 * swallow
            + 0.018 * spit
            - 0.014 * flinch
            + 0.011 * crow,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            -0.61 * pitch - 0.081 * step + 0.11 * spit - 0.134 * flinch + 0.132 * offer,
        ),
    )
    key("Train", Q(), Z * (0.143 * sink))
    key(
        "Purse",
        Q(
            X,
            0.064 * rise
            + 0.176 * step
            - 0.228 * weigh
            + 0.19 * swallow
            - 0.439 * spit
            + 0.241 * cough
            - 0.411 * flinch
            - 0.213 * offer
            - 0.168 * sink,
        )
        @ Q(Y, 0.174 * step + 0.237 * weigh - 0.164 * swallow - 0.149 * stumble),
    )
    key(
        "Bottle",
        Q(
            X,
            -0.079 * rise
            - 0.19 * step
            + 0.181 * weigh
            - 0.294 * swallow
            + 0.281 * spit
            - 0.124 * cough
            - 0.327 * flinch
            + 0.216 * offer
            + 0.247 * fold,
        ),
    )
    roll = (
        0.034 * rise
        + 0.078 * step
        - 0.218 * weigh
        + 0.19 * swallow
        - 0.059 * spit
        + 0.134 * cough
        + 0.192 * flinch
        - 0.241 * offer
        + 0.164 * crow
        + 0.089 * topple
        - 0.19 * fold
    )
    arch = Q(Y, roll) @ Q(
        Z,
        0.073 * sniff
        + 0.129 * step
        - 0.104 * weigh
        + 0.072 * swallow
        + 0.143 * flinch
        - 0.169 * offer
        - 0.07 * fold,
    )
    key(
        "Halo",
        arch,
        Z
        * (
            0.019 * rise
            - 0.011 * step
            + 0.04 * swallow
            + 0.071 * spit
            + 0.081 * flinch
            + 0.053 * crow
            - 0.114 * sink
            - 0.183 * fold
        ),
    )
    clasp = Q(
        Y,
        0.077 * rise
        + 0.135 * step
        - 0.31 * weigh
        + 0.19 * swallow
        + 0.053 * spit
        + 0.241 * flinch
        - 0.294 * offer
        + 0.129 * crow
        - 0.18 * fold,
    )
    meet = V(
        (
            0.016 * rise
            + 0.038 * step
            - 0.044 * weigh
            + 0.029 * swallow
            - 0.056 * flinch
            + 0.091 * offer
            + 0.06 * fold,
            -0.028 * sniff
            - 0.027 * step
            - 0.067 * weigh
            - 0.031 * swallow
            - 0.072 * spit
            - 0.066 * flinch
            - 0.083 * offer
            - 0.049 * crow
            - 0.097 * sink,
            0.017 * rise
            + 0.024 * step
            + 0.092 * weigh
            + 0.129 * swallow
            - 0.066 * spit
            + 0.063 * flinch
            + 0.111 * offer
            + 0.157 * crow
            - 0.046 * sink,
        )
    )
    key("Clasp", clasp, meet)
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Lid" + k,
            Q(),
            -Z * (0.008 * blink + 0.006 * swallow + 0.005 * flinch + 0.007 * fold),
        )
        key(
            "Coins" + k,
            Q(
                X,
                0.092 * rise
                + 0.164 * s * step
                - 0.173 * weigh
                - 0.267 * spit
                + 0.167 * flinch
                - 0.141 * crow
                + 0.127 * sink,
            ),
        )
        key(
            "Skirt" + k,
            Q(
                X,
                0.117 * step * s
                + 0.046 * rise
                + 0.087 * weigh
                - 0.097 * spit
                + 0.1 * flinch
                + 0.86 * fold,
            )
            @ Q(Y, -s * (0.031 * rock + 0.071 * weigh + 0.083 * crow + 0.121 * sink)),
            Z * (0.081 * sink + 0.099 * fold),
        )
        key(
            "Sleeve" + k,
            Q(
                X,
                0.071 * rise
                + 0.124 * step
                + 0.171 * swallow
                - 0.249 * spit
                + 0.137 * cough
                + 0.086 * flinch
                - 0.174 * offer
                + 0.287 * sink,
            ),
        )
        pan = Q(
            X,
            0.113 * rise
            + 0.193 * s * step
            - 0.267 * weigh
            + 0.24 * swallow
            - 0.496 * spit
            + 0.229 * cough
            - 0.357 * flinch
            + 0.211 * offer
            - 0.149 * crow
            - 0.327 * sink,
        ) @ Q(
            Y,
            0.081 * rise
            + 0.08 * step
            + 0.176 * weigh
            - 0.227 * swallow
            + 0.091 * spit
            + 0.191 * offer
            + 0.067 * fold,
        )
        key("Scale" + k, arch.inverted() @ pan)
        key(
            "Dish" + k,
            Q(
                X,
                0.128 * step
                + 0.161 * weigh
                - 0.252 * swallow
                + 0.361 * spit
                - 0.241 * flinch
                + 0.191 * crow,
            )
            @ Q(
                Y,
                s
                * (
                    0.044 * rise
                    + 0.112 * weigh
                    - 0.149 * spit
                    + 0.263 * flinch
                    - 0.162 * sink
                ),
            ),
        )
        key(
            "Hand" + k,
            Q(
                Y,
                s
                * (
                    0.056 * sniff
                    - 0.124 * spit
                    + 0.211 * flinch
                    + 0.117 * crow
                    + 0.231 * sink
                ),
            ),
        )
        for arm in (True, False):
            if arm:
                a, e, w = map(world, map(V, arms[s]))
                up, lo = "Arm", "Forearm"
                c = world((403, 339, 354))
                delta = c + meet + clasp @ (w - c) - a
                parent = Q()
            else:
                a, e, w, ankle = map(world, map(V, legs[s]))
                up, lo = "Thigh", "Shin"
                parent = Q()
                foot = V((0.117 * s * step, 0.074 * step * s, 0.112 * max(0, s * step)))
                key("Foot" + k, Q(), foot)
                end = Q(
                    Y,
                    0.193 * step
                    - 0.13 * weigh
                    + 0.151 * spit
                    - 0.186 * flinch
                    + 0.167 * offer
                    - 0.318 * s * sink,
                )
                delta = ankle + foot + end @ (w - ankle) - a - shift
            u, v = e - a, w - e
            d = delta.length
            axis = delta.normalized()
            pole = (u + v).rotation_difference(delta) @ u
            along = (u.length_squared - v.length_squared + d * d) / (2 * d)
            mid = axis * along + (pole - axis * pole.dot(axis)).normalized() * sqrt(
                max(1e-9, u.length_squared - along * along)
            )
            upper = u.rotation_difference(mid)
            lower = v.rotation_difference(delta - mid)
            key(up + k, parent.inverted() @ upper)
            key(lo + k, upper.inverted() @ lower)
            if not arm:
                key("Hock" + k, lower.inverted() @ end)
            assert d <= u.length + v.length + 0.002, (
                name,
                f,
                up,
                k,
                d - u.length - v.length,
            )
    # The tooth first follows his head, then crosses the arena and
    # breaks up into salt at the contact point.
    origin = (
        world(cage)
        + shift
        + spine @ (world(neck) - world(cage) + head @ (world(seed) - world(neck)))
    )
    target = V((0, -1.5, 0.87))
    q = origin.lerp(target, flight)
    q.z += 0.262 * sin(pi * flight)
    key("Tooth", Q(X, -0.773 * flight) @ Q(Y, 0.89 * flight), q - world(seed))
    key("Glint", Q(Y, tau * flight))
    size = max(0.0001, act(41, 51, 53, 59))
    obj = rig.pose.bones["Tooth"]
    obj.scale = (size,) * 3
    obj.keyframe_insert("scale", frame=f)


bake(rig, counts.values(), pose)
