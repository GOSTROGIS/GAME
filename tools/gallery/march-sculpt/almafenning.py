"""Alma Fenning. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the tally purse, crossed iron spoons and ringed tail independently.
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
    "Alma Fenning", bpy.data.armatures.new("Collector of dining dues")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Seventeen winters", bpy.data.meshes.new("Alma Fenning"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1633)
rand = rng.uniform
panel = paint(
    "Alma Fenning's register",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/alma_fenning.png",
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
S = 552


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1189 - y) / S))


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
        n = max(3, round(n * 0.779))
        m = max(4, m - 2)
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
root = (392, 578, -16)
cage = (403, 369, 23)
neck = (387, 197, 63)
arms = {
    -1: ((301, 302, 97), (211, 471, 159), (385, 456, 259)),
    1: ((493, 306, 7), (604, 458, 101), (536, 442, 266)),
}
legs = {
    -1: ((343, 579, 46), (318, 873, 101), (348, 1126, 67)),
    1: ((448, 573, -37), (471, 849, 51), (455, 1125, -84)),
}
purse = (478, 459, 307)
spoons = (491, 578, 412)
ears = {-1: (344, 92, 66), 1: (443, 91, 14)}
tail = [
    (381, 639, -134),
    (339, 766, -233),
    (241, 814, -246),
    (133, 771, -193),
    (97, 707, -111),
    (118, 653, -73),
    (155, 617, -33),
]
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (421, 168, 161), "Head")
joint("Nose", (423, 152, 171), "Head")
joint("Medal", (429, 246, 164), "Spine")
joint("Purse", purse)
joint("Spoons", spoons, "Purse")
joint("Tassel", (387, 595, 379), "Purse")
joint("Stays", (415, 389, 81), "Spine")
joint("Skirt", root, "Root")
joint("Train", root, "Root")
for i in range(len(tail) - 1):
    joint(
        "Tail" if not i else f"Tail.{i}",
        tail[i],
        "Root" if not i else ("Tail" if i == 1 else f"Tail.{i-1}"),
        tail[i + 1],
    )
for s in (-1, 1):
    k = "." + str(s)
    joint("Ear" + k, ears[s], "Head")
    joint("Lid" + k, (416 + s * 31, 118, 137), "Head")
    joint("Whisker" + k, (421 + s * 18, 162, 157), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Purse")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Panel" + k, root, "Root")
    joint("Mantle" + k, arms[s][0], "Arm" + k)
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.006, 0.002, 0.001), 0, 0.54)
jet = enamel("Jet bead", (0.008, 0.003, 0.002), 0, 0.121)
fur = enamel("Guard hair", (0.162, 0.058, 0.011))
tips = enamel("Tawny", (0.046, 0.018, 0.009))
under = enamel("Winter coat", (0.359, 0.176, 0.051))
satin = enamel("Cream", (0.421, 0.284, 0.169))
earpink = enamel("Ear", (0.206, 0.066, 0.043))
hair = enamel("Umber", (0.073, 0.036, 0.016))
nose = enamel("Nose", (0.129, 0.048, 0.027), 0, 0.371)
amber = enamel("Hazel", (0.496, 0.217, 0.017), 0, 0.183)
flare = enamel("Reflected hearth", (0.834, 0.629, 0.341), light=0.361)
seam = enamel("Russet", (0.073, 0.017, 0.014))
silk = enamel("Old rose", (0.143, 0.037, 0.026))
hemp = enamel("Cord", (0.153, 0.051, 0.013))
linen = enamel("Weft", (0.276, 0.159, 0.081))
suede = enamel("Suede", (0.113, 0.051, 0.021))
soot = enamel("Hob black", (0.026, 0.016, 0.012), 0.51, 0.481)


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


velvet = enamel("Forest velvet", (0.014, 0.027, 0.011), 0, 0.744)


# A domestic short-hair. The two pads have different colours and
# lengths of fur. The lighter half of the face reaches the near eye
# as a thin diagonal blaze across the bridge of her nose.
def skull(x, y, d):
    a = 0.381
    return V(
        (388 + x * cos(a) + d * sin(a), y + 0.037 * x, 74 + d * cos(a) - x * sin(a))
    )


b.bone = "Spine"


def neckfur(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (387, 151, 68, 68, 56),
            (383, 182, 66, 57, 61),
            (383, 209, 59, 48, 56),
            (387, 235, 48, 53, 62),
            (391, 257, 39, 81, 83),
            (402, 284, 37, 101, 103),
            (411, 339, 19, 107, 121),
        ],
        v,
    )
    f = 2.16 * sin(14 * a + 8 * v) + 1.33 * cos(27 * a + 4 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Neck", neckfur, 67, 29, panel, lambda t, v: (379 + 23 * sin(tau * t), 257 + 24 * v)
)
for i in range(121):
    t = rand(-0.23, 0.23)
    v = rand(0.186, 0.796)
    p = neckfur(t, v)
    q = neckfur(t + 0.017, v + 0.073)
    line(
        [p, p.lerp(q, 0.49) + Z * 4, q + Z * 6],
        (rand(0.71, 2.11), 0.08),
        [tips, hair, fur, under][i % 4],
        6,
    )
b.bone = "Head"


def visage(t, v):
    a = t * tau
    y, d, r, h = rows(
        [
            (57, -7, 0.01, 0.01),
            (63, -6, 29, 32),
            (75, -4, 54, 53),
            (93, -1, 68, 68),
            (116, -3, 73, 71),
            (134, 1, 75, 69),
            (147, 6, 71, 67),
            (154, 13, 61, 66),
            (166, 18, 49, 63),
            (179, 20, 39, 49),
            (188, 23, 27, 37),
            (192, 24, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    u = abs(x)
    brow = 6.41 * peak(u, 34, 19) * peak(y, 104 - 0.061 * u, 7)
    eye = -13 * peak(u, 34, 17) * peak(y, 117, 11)
    bridge = 9.21 * peak(u, 1, 9) * peak(y, 136, 19)
    cheek = 6.59 * peak(u, 39, 17) * peak(y, 139, 8)
    pads = 8.91 * peak(u, 14, 14) * peak(y, 164, 9)
    return skull(
        x,
        y,
        d + h * cos(a) + max(0, cos(a)) ** 0.519 * (brow + eye + bridge + cheek + pads),
    )


def tortie(t, v):
    a = t * tau
    # Stay in a clean swatch beside the nose at eye height. Continue
    # the broken coat pattern around the nape with the same value range.
    u = sin(a)
    x = 398 + 41 * u + 18 * cos(a) + 4.89 * sin(7 * a + 13 * v)
    y = visage(t, v).y
    local = peak(y, 118, 14)
    return (max(334, min(459, blend(x, 411 + 5 * u, peak(y, 118, 24)))), min(169, y))


grid("Tortoiseshell", visage, 123, 79, panel, tortie)
for s in (-1, 1):
    k = "." + str(s)

    def eye(t, v):
        u = t * 2 - 1
        return skull(
            s * (34 + 15 * u),
            118 - 4 * u + (v - 0.5) * 16.91 * sin(pi * t) ** 0.593,
            56 - 9 * u - 8 * u * u,
        )

    grid("Eye", eye, 31, 13, black)

    def iris(t, v):
        x = 9.11 * sin(t * tau) * v
        y = 8.68 * cos(t * tau) * v
        return skull(s * (33 + x), 117 + y, 59.4 - 0.601 * x - 3.29 * v * v)

    grid("Amber", iris, 37, 13, amber)
    for i in range(23):
        line(
            lambda t: iris(i / 23, 0.48 + 0.47 * t) + Z * 0.16,
            (0.391, 0.06),
            hemp if i % 3 else under,
            6,
            4,
        )

    def pupil(t, v):
        u = t * 2 - 1
        y = u * 7.71
        x = (v * 2 - 1) * 3.19 * sin(pi * t) ** 0.691
        return skull(s * (33 + x), 117 + y, 60.39 - 0.601 * x - 2.81 * u * u)

    grid("Pupil", pupil, 19, 9, jet)
    orb(iris(0.89, 0.441) + Z * 1.41, 1.17, 1.27, 1.16, flare, 13)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid" + k

        def lid(t, v):
            return eye(t, j) + V(
                (
                    s * v * (2 * t - 1) * 4.81,
                    (j * 2 - 1) * v * 8.21,
                    1.79 - 8.61 * v + 2.91 * sin(v * pi),
                )
            )

        grid(
            "Lid",
            lid,
            27,
            9,
            panel,
            lambda t, v: (
                379 + 62 * (s + 1) * 0.5 + 11 * t,
                106 + 24 * j + 5 * (2 * j - 1) * v,
            ),
        )
        line(
            lambda t: lid(t, 0),
            lambda t: (1.94 - 0.81 * j) * sin(pi * t) ** 0.51,
            black if not j else tips,
            21,
        )
        for i in range(13):
            p = lid(i / 13, 0.69)
            line(
                [p, p + X * s * 6 + D * (2 * j - 1) * 4 + Z],
                (0.611, 0.09),
                under if j else hair,
                6,
            )
    b.bone = "Head"
    for i in range(134):
        u = s * rand(0.121, 0.301)
        v = rand(0.236, 0.821)
        p = visage(u, v)
        q = visage(u + s * 0.027, v + 0.041)
        line(
            [p, p.lerp(q, 0.59) + X * s * 1.41, q + X * s * 4],
            (rand(0.417, 1.14), 0.057),
            [tips, hair, fur, under if s > 0 else tips][i % 4],
            6,
        )
    for i in range(32):
        p = skull(s * rand(21, 49), rand(94, 109), rand(46, 54))
        line(
            [p, p + X * s * 6 - D * 4 + Z * 3, p + X * s * 14 - D * 6 - Z * 4],
            (0.916, 0.111),
            [fur, tips, under][i % 3],
            7,
        )
b.bone = "Head"
for s in (-1, 1):
    k = "." + str(s)

    def pad(t, v):
        a = t * tau
        x = s * (13 + 14 * sin(a) * sin(v * pi))
        return skull(x, 163 - 11.63 * cos(v * pi), 78 + 14 * cos(a) * sin(v * pi))

    grid(
        "Whisker pad",
        pad,
        29,
        19,
        panel,
        lambda t, v: (421 + s * (13 + 7 * sin(t * tau)), 154 + 17 * v),
    )
    for j in range(49):
        u = rand(-0.139, 0.201)
        v = rand(0.211, 0.697)
        p = pad(u, v)
        q = pad(u + 0.076, v + 0.093)
        line(
            [p, p.lerp(q, 0.51) + Z * 2, q + X * s * 3],
            (0.741, 0.05),
            satin if s > 0 else tips,
            5,
        )
    b.bone = "Whisker" + k
    for j in range(16):
        p = pad(rand(0.063, 0.196), rand(0.251, 0.669))
        q = p + V((rand(47, 112) * s, rand(-9, 46), rand(-13, 26)))
        line(
            [p, p.lerp(q, 0.341) - D * 7 + Z * 4, p.lerp(q, 0.677) - D * 9 + Z * 7, q],
            (0.47, 0.064),
            satin if j % 4 else hair,
            16,
            4,
        )
    b.bone = "Head"
b.bone = "Nose"


def bridge(t, v):
    u = t * 2 - 1
    return skull(
        u * (11 - 8 * v), 148 + 8 * v + 2 * u * u, 89 - 3 * u * u + 3 * sin(pi * v)
    )


grid("Brick nose", bridge, 19, 9, nose)
for s in (-1, 1):
    line(
        [skull(s * 10, 149, 87), skull(s * 8, 152, 91), skull(s * 3, 155, 91)],
        (2.09, 1.31),
        black,
        9,
    )
line([skull(0, 155, 91), skull(0, 162, 91), skull(0, 168, 89)], (1.41, 0.87), black, 11)
b.bone = "Jaw"
for s in (-1, 1):
    line(
        [skull(0, 168, 89), skull(8 * s, 172, 85), skull(21 * s, 172, 77)],
        (1.17, 0.53),
        black,
        11,
    )
    for j in range(27):
        p = skull(s * rand(0, 13), rand(173, 178), rand(68, 81))
        line([p, p + D * 9 - Z * 6], (1.11, 0.071), under if j % 2 else satin, 6)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Ear" + k

    def pinna(t, v):
        a = t * tau
        x, y, d, r, w = rows(
            [
                (353, 99, 72, 27, 17),
                (346, 88, 74, 29, 16),
                (337, 62, 73, 21, 12),
                (329, 33, 68, 11, 9),
                (324, 21, 65, 6, 5),
                (322, 16, 61, 1, 1),
            ],
            v,
        )
        depth = d + w * cos(a) - 17 * max(0, cos(a)) ** 6 * sin(v * pi)
        return V((395 + s * (395 - x) + r * sin(a), y, depth - (s + 1) * 26))

    grid("Ear", pinna, 36, 31, panel, lambda t, v: (pinna(t, v).x, pinna(t, v).y))
    for j in (-1, 1):
        line(
            lambda t: pinna(j * 0.216, t),
            lambda t: 2.19 * sin(pi * t) ** 0.631,
            tips,
            21,
        )
        for h in range(61):
            v = rand(0.081, 0.869)
            p = pinna(j * rand(0.087, 0.237), v)
            q = pinna(j * 0.061, v + 0.111)
            line(
                [p, p.lerp(q, 0.418) + Z * 4, q + Z * 3],
                (rand(0.41, 1.047), 0.07),
                [under, tips, hair, fur][h % 4],
                6,
            )
# Square-cut brocade, edged in twisted metal. The collar is fastened
# through the side of the throat with an eight-leaf gold brooch.
b.bone = "Spine"


def collar(t, v):
    a = t * tau
    return V(
        (
            388 + 63 * sin(a),
            194 + 37 * v + 18 * cos(a),
            59 + 77 * cos(a) + 4 * cos(13 * a + 2 * v),
        )
    )


grid("Velvet", collar, 63, 11, velvet)
for j in (0, 1):
    line(lambda t: collar(t, j), 1.41, gold, 56)
b.bone = "Medal"
p = V((429, 246, 164))
line([p - Z * 43, p], 13, brass, 9, 11)
orb(p, 15, 19, 5, brass, 19)
braid(p + Z * 5, 14, 18, 1.61, gold)
for i in range(8):
    a = tau * i / 8
    line(
        [
            p + Z * 6,
            p + Z * 7 + V((8 * sin(a), 11 * cos(a), 0)),
            p + Z * 6 + V((11 * sin(a + 0.27), 13 * cos(a + 0.27), 0)),
        ],
        1.18,
        gold,
        9,
    )
orb(p + Z * 7, 4, 4, 4, gold)
b.bone = "Spine"


def upper(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (399, 243, 14, 81, 71),
            (399, 261, 13, 104, 86),
            (404, 307, 19, 123, 113),
            (412, 344, 16, 116, 111),
            (417, 373, 9, 101, 104),
            (410, 411, 3, 103, 104),
            (407, 479, -9, 132, 136),
            (401, 571, -19, 164, 157),
        ],
        v,
    )
    f = 5 * cos(a * 14 + 6 * v) + 2 * sin(a * 33 - 9 * v)
    return V(
        (
            x + (r + f) * sin(a),
            y + 46 * max(0, cos(a)) ** 3 * (1 - v) ** 4,
            d + (h + f) * cos(a),
        )
    )


grid(
    "Gown",
    upper,
    89,
    39,
    panel,
    lambda t, v: (411 + 23 * sin(tau * t * 5), 317 + 52 * v),
)
b.bone = "Stays"


def neckband(t, v):
    return upper((t - 0.5) * 0.543, 0.129 + 0.043 * v) + V((0, 13, 21))


grid("Lace", neckband, 49, 9, panel, lambda t, v: (372 + 44 * t, 299 + 14 * v))
for i in range(43):
    line(
        lambda t: neckband(
            (i + 0.51 + 0.479 * cos(t * tau)) / 43, 0.131 + 0.413 * sin(t * tau)
        ),
        1.36,
        linen,
        12,
    )
for j in range(5):
    line(lambda t: upper(t, 0.542 + 0.017 * j), 3.11, hemp if j % 2 else brass, 61)
p = upper(0.033, 0.556) + Z * 4
orb(p, 11, 14, 6, brass)
braid(p + Z * 4, 8, 11, 1.49, gold)
b.bone = "Skirt"


def skirt(t, v):
    a = t * tau
    w = 134 + 53 * v + 16 * cos(a * 19 + 7 * v) + 6 * cos(a * 31 - v * 7)
    y = (
        441
        + v * 661
        + v**4 * (13 * sin(9 * a) + 6 * cos(a * 31) + 8 * cos(48 * a) - 27 * cos(a))
    )
    return V((405 + w * sin(a) - 9 * v, y, -21 + (w + 21 * v) * cos(a)))


grid(
    "Petticoat",
    skirt,
    109,
    43,
    panel,
    lambda t, v: (489 + 19 * sin(7 * t * tau), 779 + 277 * v),
)
for i in range(4):
    line(lambda t: skirt(t, 0.949 + 0.013 * i), 1.89, brass if i % 2 else hemp, 101)
for s in (-1, 1):
    b.bone = "Panel." + str(s)

    def robe(t, v):
        a = 0.139 + t * 3.097
        w = (
            123
            + 114 * v
            + 11 * cos(16 * a + 6 * v)
            + 7 * sin(29 * a - 9 * v)
            + 3 * sin(47 * a)
        )
        y = 391 + v * (
            713 + 12 * sin(7 * a) + 11 * cos(41 * a) + 13 * sin(a * 3) - 17 * cos(a)
        )
        return V((413 + s * w * sin(a) - 31 * v, y, -7 + w * cos(a) + 11 * cos(a)))

    grid(
        "Cinnamon silk",
        robe,
        83,
        44,
        panel,
        lambda t, v: (321 + 44 * sin(7 * tau * t), 722 + 341 * v),
    )

    def border(t, v):
        return robe(0.033 * t, v) + Z * 9

    grid("Gold trim", border, 13, 31, panel, lambda t, v: (393 + 23 * t, 756 + 304 * v))
    for j in (0, 1):
        line(lambda t: border(j, t), 1.91, brass, 33)
    for i in range(31):
        q = robe(i / 31, 1)
        line(
            [robe(i / 31, 0.951), q, q + D * rand(4, 21)],
            (4.41, 0.09),
            silk if i % 3 else hemp,
            6,
        )
b.bone = "Train"


def train(t, v):
    a = 0.733 + 2.803 * t
    w = 153 + 114 * v + 17 * cos(a * 11 - 4 * v) + 6 * sin(31 * a + 7 * v)
    return V(
        (
            391 - w * sin(a) - 39 * v,
            569 + v * (521 + 24 * sin(7 * a) + 11 * cos(a * 21)),
            -31 + w * cos(a),
        )
    )


grid(
    "Train",
    train,
    67,
    33,
    panel,
    lambda t, v: (313 + 29 * sin(t * tau * 4), 782 + 263 * v),
)
# Full sleeves are tailored around the elbow. Narrow gauze trimming
# drapes behind the right paw, exposing a longer embroidered cuff.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve(
        [a.lerp(e, -0.213), a, a.lerp(e, 0.497) + X * s * 7, e, e.lerp(w, 0.109)]
    )
    upper = baton(
        path,
        lambda t, v: 38
        + 7 * sin(pi * t)
        + 5 * sin(11 * tau * v + 4 * t)
        + 4.61 * cos(31 * t + 5 * tau * v),
        lambda t, v: (274 + 17 * sin(tau * v), 318 + 51 * t),
        31,
        24,
    )
    for j in range(3):
        line(
            lambda t: upper(0.691 + j * 0.091 + 0.021 * cos(11 * t), t),
            2.91,
            seam if j % 2 else silk,
            27,
        )
    b.bone = "Forearm" + k
    path = curve([e.lerp(w, -0.104), e, e.lerp(w, 0.637), w])
    lower = baton(
        path,
        lambda t, v: 44 - 26 * t + 4 * cos(7 * tau * v + 4 * t),
        lambda t, v: (276 + 19 * sin(v * tau), 417 + 49 * t),
        24,
        23,
    )

    def cuff(t, v):
        p = lower(0.561 + 0.353 * v, t)
        return path(0.561 + 0.353 * v).lerp(p, 1.33 + 0.09 * cos(t * 7 * tau))

    grid(
        "Cuff",
        cuff,
        33,
        14,
        panel,
        lambda t, v: (343 + 13 * sin(t * tau), 448 + 51 * v),
    )
    for j in range(4):
        line(lambda t: cuff(t, 0.147 + 0.251 * j), 1.59, hemp if j % 2 else brass, 33)
    for i in range(13):
        line(
            lambda t: cuff(
                (i + 0.51 + 0.31 * cos(t * tau)) / 13, 0.521 + 0.21 * sin(t * tau)
            ),
            1.36,
            brass,
            17,
        )
    b.bone = "Sleeve" + k

    def fall(t, v):
        a = t * tau
        r = (53 - 21 * v) + 7 * cos(a * 7 + 4 * v)
        h = 341 if s < 0 else 263
        return e + V(
            (
                r * sin(a) - 11 * v,
                -39 + (h + 26 * sin(3 * a) + 14 * cos(a * 21)) * v,
                r * cos(a) - 67 * v,
            )
        )

    grid(
        "Sleeve",
        fall,
        41,
        21,
        panel,
        lambda t, v: (282 + 19 * sin(3 * t * tau), 517 + 134 * v),
    )
    for i in range(19):
        p = fall(i / 19, 0.924)
        q = fall(i / 19, 1)
        line([p, q, q + D * rand(7, 31)], (5.71, 0.04), linen if i % 3 else silk, 6)
    b.bone = "Hand" + k
    m = V((478 + 41 * s, 457, 331))
    path = curve([w + X * s * 14 - Z * 26, w, m, m - X * s * 13])
    wrist = baton(
        path,
        lambda t, v: (16.74 + 4.11 * sin(pi * t) + 0.91 * cos(v * tau * 11 + t * 3))
        * (1 - t**7),
        lambda t, v: (437 + 13 * sin(v * tau), 447 + 31 * t),
        22,
        17,
    )
    orb(w, 17, 16, 17, tips, 13)
    for i in range(4):
        p = m + D * (i - 1.5) * 9.31
        path = curve(
            [
                w.lerp(p, 0.276),
                p + X * s * 4 + Z * 6,
                p - X * s * 9 + Z * 13,
                p - X * s * 21 + Z * 6,
                p - X * s * 24 - Z * 9,
            ]
        )
        baton(
            path,
            lambda t, v: (6.17 - 0.61 * t + 0.74 * cos(t * 11)) * (1 - t**14),
            lambda t, v: (449 + 7 * sin(v * tau), 451 + 21 * t),
            19,
            9,
        )
        line(
            [path(0.761) + Z * 4, path(0.937) - X * s * 4, path(1) - Z * 5],
            (3.21, 0.21),
            hair,
            9,
        )
    for i in range(54):
        t = rand(0.19, 0.871)
        v = rand(0.01, 0.991)
        p = wrist(t, v)
        q = wrist(t + 0.101, v)
        line(
            [p, q + D * 4 + Z * 3],
            (rand(0.61, 1.51), 0.071),
            tips if i % 3 else under,
            6,
        )
    b.bone = "Mantle" + k

    def mantle(t, v):
        h = t * tau
        r = 21 + 51 * v + 4 * cos(11 * h + 7 * v)
        return a + V(
            (
                r * sin(h) + s * (29 * v - 24),
                -53 + v * (99 + 17 * cos(h * 3)),
                r * cos(h),
            )
        )

    grid(
        "Mantle",
        mantle,
        47,
        21,
        panel,
        lambda t, v: (306 + 19 * sin(t * tau), 267 + 34 * v),
    )
    for j in range(3):
        line(lambda t: mantle(t, 0.861 + 0.059 * j), 1.76, brass if j % 2 else hemp, 43)
# Soft goatskin purse tightened by two cords. The repair patch is
# stitched through the body. A pair of iron spoons rest on the fold.
b.bone = "Purse"


def dues(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (466, 409, 293, 34, 36),
            (469, 432, 299, 43, 44),
            (476, 465, 305, 37, 35),
            (479, 484, 312, 56, 47),
            (482, 531, 317, 71, 61),
            (486, 581, 322, 86, 74),
            (487, 632, 329, 96, 81),
            (484, 674, 329, 86, 68),
            (482, 691, 326, 58, 48),
            (482, 698, 327, 1, 1),
        ],
        v,
    )
    f = (7 - 4 * v) * cos(13 * a + 7 * v) + 2 * sin(a * 27 + 4 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Purse",
    dues,
    79,
    39,
    panel,
    lambda t, v: (421 + 17 * sin(4 * t * tau), 546 + 113 * v),
)
for i in range(3):
    line(lambda t: dues(t, 0.231 + 0.021 * i), 3.61, hemp if i % 2 else suede, 57)
    line(lambda t: dues(t, 0.831 + 0.018 * i), 1.67, suede if i % 2 else hair, 61)


def patch(t, v):
    return dues(0.049 + 0.093 * t, 0.64 + 0.101 * v) + Z * 4 + X * 4


grid("Repair", patch, 13, 11, panel, lambda t, v: (524 + 21 * t, 649 + 26 * v))
for i in range(6):
    for h in (0, 1):
        line(lambda t: patch(h, (i + 0.139 + 0.571 * t) / 6) + Z * 2, 1.21, hemp, 5, 4)
        line(lambda t: patch((i + 0.139 + 0.571 * t) / 6, h) + Z * 2, 1.11, hemp, 5, 4)
for j in range(3):
    line(
        lambda t: V(
            (
                441 - 54 * t + 2 * cos(41 * t + j * 2.094),
                461 + 137 * t,
                341 + 31 * t + 3 * sin(41 * t + j * 2.094),
            )
        ),
        3.11,
        hemp,
        51,
    )
orb((387, 595, 375), 9, 11, 11, hemp)
b.bone = "Tassel"
for i in range(16):
    p = V((387, 595, 379))
    q = V((rand(373, 396), rand(649, 671), rand(362, 389)))
    line([p, p.lerp(q, 0.56) - X * 3, q], (3.11, 0.39), brass if i % 3 else suede, 9)
b.bone = "Spoons"
for s in (-1, 1):
    n = V((-0.619 * s, -0.786, 0))
    u = V((-0.786, 0.619 * s, 0))
    p = V(spoons) + Z * s * 4
    q = p + n * 38 - Z * 11
    path = curve([p - n * 58 - Z * 4, p - n * 37 - Z * 3, p, p + n * 21 - Z * 7])
    line(path, lambda t: 4.61 + 1.13 * cos(2 * t * pi), iron, 21, 11)
    line(lambda t: path(t) + Z * 5, 1.18, brass, 19)
    orb(path(0), 7, 7, 5, iron, 12)
    orb(path(0) + Z * 5, 2.97, 2.97, 2.31, brass, 9)

    def spoon(t, v):
        a = t * tau
        return q + n * (22 * cos(a) * v) + u * (15 * sin(a) * v) + Z * (9 * v * v)

    grid("Spoon", spoon, 33, 11, iron)
    line(lambda t: spoon(t, 1), 1.33, brass, 31)
    line([q - Z * 11, q - Z * 3], 3.81, soot, 8)
# Short tawny rings interrupt the dark tail. Six joints follow the
# painted hook from the hips to the upturned tip.
b.bone = "Tail"
path = curve(tail)


def radius(t, v):
    return (23 + 8 * sin(pi * t) + 1.51 * sin(23 * t + 17 * tau * v)) * (1 - t**26)


def colour(t, v):
    return (113 + 14 * sin(tau * v), 768 - 129 * t)


plume = baton(path, radius, colour, 71, 29)
for i in range(357):
    t = rand(0.093, 0.963)
    v = rand(0.003, 0.996)
    p = plume(t, v)
    q = plume(t + 0.03, v)
    line(
        [p, p.lerp(q, 0.71) + (p - path(t)) * 0.079, q + (q - path(t + 0.03)) * 0.115],
        (rand(0.89, 2.06), 0.067),
        tips if sin(23 * t) > 0.1 else (fur if i % 3 else under),
        7,
    )
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 23, a, e], (39, 31), seam, 18, 14)
    b.bone = "Calf" + k
    path = curve([e - D * 11, e, e.lerp(w, 0.697) - Z * 41, w])
    baton(
        path,
        lambda t, v: 33 - 13 * t + 3.61 * cos(v * tau * 9 + 3 * t),
        lambda t, v: (349 + 11 * sin(tau * v), 1136 + 26 * t),
        21,
        19,
    )
    b.bone = "Foot" + k
    path = curve(
        [w - D * 19, w, w + V((7, 1146 - w.y, 29)), w + V((19, 1160 - w.y, 67))]
    )
    heel = baton(
        path,
        lambda t, v: 20.21 + 4.66 * t + 1.11 * sin(tau * v * 9),
        lambda t, v: (353 + 13 * sin(tau * v), 1138 + 31 * t),
        24,
        19,
    )
    for i in range(4):
        u = i - 1.5
        p = w + V((17 + u * 13, 1158 - w.y, 69))
        q = p + V((13 + u * 3, 16, 42 - 7 * abs(u)))
        path = curve([p - Z * 19, p, p.lerp(q, 0.513) - D * 3, q, q + Z * 7])
        baton(
            path,
            lambda t, v: (11.71 - 2.41 * t) * (1 - t**9),
            lambda t, v: (354 + 11 * sin(tau * v), 1151 + 21 * t),
            21,
            13,
        )
        nail = V((q.x + 6, 1189, q.z + 21))
        line([q - D * 2, q.lerp(nail, 0.41) - D * 3, nail], (6.14, 0), suede, 11, 8)
    for j in range(61):
        u = rand(0.171, 0.741)
        v = rand(0, 1)
        p = heel(u, v)
        q = heel(u + 0.121, v)
        line([p, q + Z * 3], (1.27, 0.044), tips if j % 3 else under, 6)
finish(body, rig, None)
groups = body.vertex_groups
groups.new(name="Root")
for i in range(1, 6):
    groups.new(name=f"Tail.{i}")
points = list(map(world, tail))


def tailname(i):
    return f"Tail.{i}" if i else "Tail"


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1189 - v.co.z * S
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    s = 1 if label.endswith(".1") else -1
    if label in ("Spine", "Stays") and y > 397:
        other = "Root"
        t = (y - 397) / 138
    elif label.startswith("Panel.") or label in ("Train", "Skirt"):
        other = "Root"
        t = (671 - y) / 221
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[s][-1])
        t = (0.123 - (v.co - w).length) / 0.073
    elif label == "Tail":
        nearest = None
        for i, (p, q) in enumerate(zip(points, points[1:])):
            axis = q - p
            u = max(0, min(1, (v.co - p).dot(axis) / axis.length_squared))
            dist = (v.co - p - axis * u).length
            if not nearest or dist < nearest[0]:
                nearest = (dist, i + u)
        f = max(0, min(4.999999, nearest[1] - 0.5))
        i = int(f)
        groups[label].add([v.index], 0, "REPLACE")
        label = tailname(i)
        other = tailname(i + 1)
        t = f - i
    elif label == "Head" and y > 171:
        other = "Jaw"
        t = (y - 171) / 12
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=107, Move=51, Attack=93, Hit=26, Victory=104, Yield=81)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    look = beat("Idle", 0.074, 0.261, 0.441, 0.814)
    sniff = beat("Idle", 0.321, 0.481, 0.529, 0.77)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 93, b / 93, c / 93, d / 93)

    raisebag = act(0, 18, 23, 37)
    twist = act(13, 30, 31, 45)
    drive = act(27, 45, 51, 68)
    strike = act(33, 49, 49, 65)
    ring = act(48, 57, 59, 72)
    reel = act(55, 72, 76, 92)
    flinch = beat("Hit", 0, 0.241, 0.299, 0.648)
    duck = beat("Hit", 0.219, 0.516, 0.636, 0.997)
    count = beat("Victory", 0, 0.24, 0.334, 0.533)
    salute = beat("Victory", 0.297, 0.506, 0.774, 0.996)
    trip = beat("Yield", 0, 0.149, 0.171, 0.311)
    sink = beat("Yield", 0.091, 0.571)
    bow = beat("Yield", 0.37, 0.897)
    shift = V(
        (
            0.011 * breath
            + 0.047 * step
            + 0.031 * raisebag
            - 0.047 * twist
            + 0.047 * drive
            - 0.037 * reel
            - 0.071 * flinch
            + 0.039 * duck
            + 0.033 * count
            - 0.041 * salute
            + 0.071 * trip
            - 0.063 * sink,
            0.007 * breath
            - 0.017 * sniff
            + 0.017 * step
            + 0.031 * raisebag
            + 0.027 * twist
            - 0.384 * drive
            - 0.041 * reel
            + 0.063 * flinch
            - 0.029 * duck
            + 0.031 * count
            + 0.017 * salute
            + 0.043 * trip
            - 0.069 * sink,
            -0.005 * abs(breath)
            - 0.007 * sniff
            - 0.021 * rock
            - 0.031 * step**2
            - 0.026 * raisebag
            - 0.027 * twist
            - 0.136 * drive
            - 0.031 * reel
            - 0.026 * flinch
            - 0.041 * duck
            - 0.027 * count
            - 0.016 * salute
            - 0.018 * trip
            - 0.146 * sink
            - 0.041 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.023 * breath
        + 0.061 * sniff
        - 0.031 * look
        + 0.053 * step
        + 0.093 * raisebag
        - 0.109 * twist
        + 0.184 * drive
        + 0.091 * reel
        - 0.14 * flinch
        + 0.176 * duck
        + 0.138 * count
        - 0.191 * salute
        - 0.143 * trip
        + 0.161 * sink
        + 0.196 * bow
    )
    yaw = (
        -0.103 * look
        + 0.097 * step
        + 0.171 * raisebag
        + 0.323 * twist
        - 0.261 * drive
        - 0.197 * reel
        + 0.214 * flinch
        - 0.161 * duck
        + 0.171 * count
        - 0.223 * salute
        - 0.217 * trip
        + 0.146 * bow
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.051 * step
            - 0.096 * twist
            + 0.11 * drive
            + 0.121 * flinch
            - 0.091 * salute
            + 0.173 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Stays",
        Q(
            X,
            0.033 * breath
            + 0.051 * step
            + 0.071 * raisebag
            - 0.077 * drive
            + 0.063 * flinch
            - 0.091 * salute
            + 0.076 * sink,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.309 * look
            + 0.116 * sniff
            - 0.049 * step
            - 0.131 * raisebag
            - 0.287 * twist
            - 0.098 * drive
            + 0.147 * reel
            + 0.121 * flinch
            - 0.263 * duck
            - 0.281 * count
            + 0.171 * salute
            + 0.137 * bow,
        )
        @ Q(
            X,
            0.027 * breath
            + 0.171 * sniff
            - 0.074 * look
            + 0.036 * step
            + 0.126 * raisebag
            + 0.081 * twist
            - 0.162 * drive
            + 0.131 * reel
            - 0.127 * flinch
            + 0.118 * duck
            + 0.191 * count
            - 0.161 * salute
            + 0.241 * bow,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.021 * breath
            + 0.043 * sniff
            + 0.041 * step
            + 0.097 * drive
            + 0.113 * flinch
            + 0.149 * count * (1 + 0.63 * sin(6 * p))
            + 0.154 * salute
            + 0.072 * bow,
        ),
    )
    key(
        "Nose",
        Q(
            X,
            0.037 * breath
            + 0.071 * sniff * sin(6 * p)
            + 0.061 * step
            + 0.081 * twist
            + 0.096 * drive
            + 0.103 * flinch
            + 0.111 * salute
            - 0.086 * sink,
        ),
    )
    key(
        "Medal",
        Q(
            Y,
            0.039 * breath
            + 0.087 * step
            - 0.097 * raisebag
            + 0.121 * twist
            - 0.137 * drive
            + 0.146 * flinch
            - 0.177 * salute
            + 0.059 * bow,
        ),
    )
    blink = (
        beat("Idle", 0.641, 0.691, 0.719, 0.787)
        + act(29, 32, 33, 36)
        + beat("Hit", 0, 0.104, 0.291, 0.519)
        + beat("Victory", 0.151, 0.197, 0.263, 0.331)
        + bow
    )
    # The hooks of the spoons knock together just after the sack hits.
    # The purse swings around its gathered throat between both paws.
    swing = Q(
        X,
        0.041 * breath
        + 0.109 * step
        - 0.117 * raisebag
        + 0.357 * twist
        - 0.903 * strike
        + 0.174 * reel
        + 0.103 * flinch
        - 0.139 * duck
        + 0.137 * count
        - 0.294 * salute
        + 0.169 * bow,
    ) @ Q(
        Z,
        0.047 * look
        + 0.077 * step
        + 0.264 * twist
        - 0.181 * reel
        + 0.241 * flinch
        + 0.149 * salute
        - 0.163 * bow,
    )
    carry = (
        world(purse)
        + shift
        + V(
            (
                0.029 * step
                - 0.061 * raisebag
                + 0.131 * twist
                - 0.141 * reel
                + 0.069 * flinch
                - 0.127 * count
                + 0.051 * salute
                - 0.071 * bow,
                0.027 * step
                + 0.031 * raisebag
                + 0.147 * twist
                + 0.041 * reel
                + 0.109 * flinch
                - 0.033 * duck
                - 0.043 * count
                - 0.047 * salute
                + 0.044 * bow,
                0.027 * breath
                + 0.047 * step
                + 0.141 * raisebag
                + 0.117 * twist
                - 0.081 * reel
                + 0.131 * flinch
                - 0.071 * duck
                + 0.171 * count
                + 0.373 * salute
                - 0.111 * bow,
            )
        )
    )
    goal = V((0, -1.37, 0.94)) - swing @ (world((484, 674, 397)) - world(purse))
    carry = carry.lerp(goal, strike)
    key("Purse", swing, carry - world(purse))
    key(
        "Spoons",
        Q(
            Y,
            0.031 * breath
            + 0.077 * step
            - 0.094 * twist
            + 0.146 * strike
            - 0.183 * ring
            + 0.121 * flinch
            + 0.081 * count
            - 0.127 * salute
            + 0.107 * bow,
        ),
    )
    key(
        "Tassel",
        Q(
            X,
            0.061 * breath
            + 0.201 * step
            - 0.136 * twist
            + 0.377 * strike
            - 0.37 * ring
            + 0.133 * reel
            + 0.217 * flinch
            - 0.163 * count
            + 0.309 * salute
            - 0.247 * bow,
        ),
    )
    lift = 0.041 * rock + 0.128 * drive + 0.043 * duck + 0.146 * sink + 0.061 * bow
    key(
        "Skirt",
        Q(X, 0.033 * step - 0.141 * drive + 0.064 * reel - 0.09 * sink),
        Z * lift,
    )
    key(
        "Train",
        Q(
            X,
            0.036 * step
            - 0.049 * twist
            - 0.148 * drive
            + 0.061 * reel
            + 0.071 * flinch
            - 0.081 * salute
            - 0.061 * bow,
        ),
        Z * (lift + 0.059 * drive + 0.037 * bow),
    )
    for i in range(6):
        lag = sin(p - i * 0.53) - sin(-i * 0.53)
        lash = (
            0.113 * lag * float(name in ("Idle", "Move"))
            + 0.163 * look
            - 0.111 * twist
            + 0.18 * drive
            - 0.19 * reel
            + 0.141 * flinch
            + 0.123 * count
            - 0.197 * salute
            + 0.162 * bow
        )
        key(
            "Tail" if not i else f"Tail.{i}",
            Q(Z, lash * cos(i * 0.47)) @ Q(Y, lash * sin(i * 0.91)),
        )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.041 * breath
                    + 0.091 * sniff
                    - 0.163 * look
                    + 0.097 * step
                    - 0.131 * twist
                    + 0.181 * drive
                    - 0.121 * reel
                    + 0.177 * flinch
                    - 0.126 * count
                    + 0.121 * salute
                    + 0.097 * bow
                ),
            )
            @ Q(
                X,
                0.074 * breath
                - 0.156 * sniff
                + 0.127 * look * s
                + 0.141 * step
                - 0.243 * twist
                + 0.161 * drive
                - 0.188 * reel
                - 0.276 * flinch
                + 0.123 * duck
                - 0.176 * salute
                - 0.371 * sink,
            ),
        )
        key(
            "Lid" + k,
            Q(
                X,
                0.041 * sniff
                + 0.071 * step
                + 0.119 * drive
                + 0.121 * duck
                + 0.097 * salute
                - 0.189 * blink,
            ),
            -Z * (0.024 * blink),
        )
        key(
            "Whisker" + k,
            Q(
                Y,
                s
                * (
                    0.061 * breath
                    + 0.11 * sniff * sin(p * 7)
                    + 0.079 * step
                    - 0.133 * twist
                    + 0.136 * drive
                    + 0.147 * flinch
                    - 0.151 * salute
                    + 0.196 * bow
                ),
            ),
        )
        key(
            "Mantle" + k,
            Q(
                X,
                0.033 * breath
                + 0.037 * look
                + 0.084 * step
                - 0.151 * twist
                + 0.139 * drive
                + 0.127 * flinch
                - 0.213 * salute
                - 0.121 * sink,
            ),
        )
        key(
            "Panel" + k,
            Q(
                Y,
                s
                * (
                    -0.019 * breath
                    + 0.039 * step
                    - 0.077 * drive
                    + 0.056 * flinch
                    - 0.063 * salute
                    - 0.073 * bow
                ),
            )
            @ Q(
                X,
                0.044 * step
                - 0.117 * drive
                + 0.061 * reel
                + 0.037 * flinch
                - 0.071 * bow,
            ),
            Z * (lift + 0.036 * drive + 0.027 * flinch),
        )
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                target = carry + swing @ (w - world(purse))
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.091 * s * step - 0.149 * drive * (s > 0),
                        0.083 * max(0, -s * step),
                    )
                )
                parent = Q()
                key("Foot" + k, Q(), target - w)
            u, v = e - a, w - e
            axis = target - top
            d = axis.length
            n = axis.normalized()
            pole = (u + v).rotation_difference(axis) @ u
            h = (d * d + u.length_squared - v.length_squared) / (2 * d)
            mid = n * h + (pole - n * pole.dot(n)).normalized() * sqrt(
                max(1e-9, u.length_squared - h * h)
            )
            upper = u.rotation_difference(mid)
            lower = v.rotation_difference(axis - mid)
            key(up + k, parent.inverted() @ upper)
            key(lo + k, upper.inverted() @ lower)
            if arm:
                key(
                    "Sleeve" + k,
                    lower.inverted()
                    @ Q(
                        X,
                        0.036 * breath
                        + 0.119 * step
                        + 0.197 * twist
                        - 0.217 * drive
                        + 0.139 * reel
                        + 0.183 * flinch
                        - 0.193 * salute
                        + 0.133 * bow,
                    ),
                )
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
