"""Avar Smoke. Build in Blender 4.3 with -- output/model.glb.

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
    "Avar", bpy.data.armatures.new("Marquis of the Sealed Chimney")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Rent on clean air", bpy.data.meshes.new("Avar"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1973)
rand = rng.uniform
panel = paint(
    "Avar's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/avar_smoke.png",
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
S = 759


def world(p):
    x, y, d = p
    return V(((x - 512) / S, -d / S, (1469 - y) / S))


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


ivory = enamel("Bone comb", (0.417, 0.331, 0.261), 0.02, 0.47)
pearl = enamel("Salt", (0.588, 0.503, 0.399), 0.04, 0.39)
tooth = enamel("Exposed ivory", (0.705, 0.595, 0.442), 0.03, 0.334)
dentin = enamel("Twisted hemp", (0.246, 0.153, 0.097))
velvet = enamel("Velvet fold", (0.009, 0.007, 0.009))
satin = enamel("Silk piping", (0.046, 0.038, 0.032), 0.13, 0.46)
skin = enamel("Hide", (0.036, 0.023, 0.02), 0.12, 0.47)
nail = enamel("Jet", (0.019, 0.012, 0.016), 0.24, 0.369)
wine = enamel("Gusset", (0.079, 0.003, 0.005))
red = enamel("Nose", (0.234, 0.009, 0.012), 0.03, 0.514)
breath = enamel("Live thread", (0.557, 0.391, 0.216), light=1.74)
hymn = enamel("Flicker", (0.76, 0.707, 0.54), light=2.05)
blush = enamel("Mottled cheek", (0.286, 0.108, 0.062))
russet = enamel("Deep crease", (0.082, 0.016, 0.011))
blood = enamel("Crusted blood", (0.131, 0.019, 0.009))
flesh = enamel("Warm flesh", (0.185, 0.053, 0.024))
umber = enamel("Under eye", (0.103, 0.031, 0.019))
white = enamel("Age clouded eyes", (0.441, 0.294, 0.202), rough=0.26)
glass = enamel("Flecked iris", (0.152, 0.073, 0.036), rough=0.26)
D = V((0, 1, 0))
root = (502, 646, -31)
cage = (496, 578, -18)
neck = (496, 317, 23)
chin = (504, 246, 92)
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", chin, "Head")
joint("Soot", (502, 194, 154), "Head")
joint("Lace", (506, 358, 128), "Spine")
joint("Ring", (470, 342, -46), "Spine")
joint("Shirt", (758, 299, -18), "Ring")
joint("Sash", (622, 653, 104), "Root")
arms = {
    -1: ((322, 398, -16), (252, 623, 52), (201, 853, 172)),
    1: ((602, 387, 2), (653, 592, 74), (806, 524, 174)),
}
legs = {
    -1: ((417, 697, -3), (387, 975, 107), (328, 1326, 114)),
    1: ((557, 702, -34), (553, 987, -75), (539, 1318, -98)),
}
for s in (-1, 1):
    k = "." + str(s)
    joint("Flue" + k, (480 + s * 110, 347, -17), "Spine")
    joint("Smoke" + k, (469 + s * 119, 98, -28), "Flue" + k)
    joint("Cape" + k, (476 + 139 * s, 407, -35), "Spine")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
for i in range(6):
    joint(f"Train.{i}", root, "Root")
hold = (874, 625, 205)
joint("Bob", hold, "Hand.1")
cloud = (512, 862, 324)
joint("Square", cloud)
joint("Ember", cloud, "Square")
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


ash = enamel("Powder", (0.076, 0.063, 0.056), 0, 0.62)
char = enamel("Smothered charcoal", (0.023, 0.018, 0.019), 0, 0.94)
rust = enamel("Pitted brick", (0.082, 0.041, 0.023), 0, 0.89)
fire = enamel("Breathing embers", (0.87, 0.119, 0.008), 0, 0.48, 1.38)
cream = enamel("Clean air", (0.552, 0.429, 0.32))
wick = enamel("Burnt lace", (0.231, 0.148, 0.091))
# Emaciated lower face and incised chin. Flues hide the missing eyes.
b.bone = "Head"


def cheek(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (498, 123, 32, 0, 0),
            (498, 129, 32, 24, 27),
            (499, 140, 32, 38, 42),
            (500, 163, 32, 51, 55),
            (501, 195, 34, 56, 61),
            (502, 224, 39, 48, 52),
            (506, 244, 49, 39, 42),
            (508, 270, 66, 29, 30),
            (509, 281, 74, 19, 17),
            (508, 283, 74, 0, 0),
        ],
        v,
    )
    t1 = r * sin(a)
    return V(
        (
            x + t1,
            y,
            d
            + (
                h
                + peak(y, 216, 11) * (11 * peak(t1, 0, 12) + 8 * peak(abs(t1), 34, 13))
                + 7 * peak(y, 265, 9)
                + 3 * cos(a * 9 + v * 9)
            )
            * cos(a),
        )
    )


grid(
    "Hollow head",
    cheek,
    68,
    42,
    panel,
    lambda t, v: (503 + 19 * sin(t * tau), 267 + 9 * cos(v * tau)),
)


# Ropey neck, stronger at the jaw hinge. Vertical grooves
# follow the tilt from the adam's apple down toward the lace.
def throat(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (488, 369, 35, 49, 41),
            (489, 326, 26, 38, 37),
            (491, 299, 34, 33, 34),
            (494, 269, 35, 39, 39),
            (501, 218, 39, 46, 47),
        ],
        v,
    )
    f = 3.6 * cos(9 * a + 3 * v) + 6 * peak(y, 296, 14) * peak(abs(sin(a)), 0, 0.25)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Throat",
    throat,
    53,
    19,
    panel,
    lambda t, v: (504 + 16 * sin(tau * t), 278 + 29 * v),
)
for s in (-1, 1):
    for j in range(4):
        line(
            lambda t: throat(s * (0.036 + 0.177 * t + j * 0.012), t * 0.88),
            lambda t: 3.2 * sin(pi * t) ** 0.6,
            skin if j != 2 else ash,
            21,
        )
    for j in range(3):
        line(
            [
                (502 + s * 24, 249 + j * 4, 89),
                (509 + s * 16, 262 + j * 4, 99),
                (509 + s, 265 + j * 4, 103),
            ],
            (1.67, 1.2),
            skin,
            16,
        )
for s in (-1, 1):
    for i in range(6):
        line(
            [
                (498 + s * (25 + i), 241, 58 + i * 3),
                (493 + s * 18, 289, 54 + i * 2),
                (481 + s * (19 + i), 348, 61),
            ],
            lambda t: 2.11 * sin(t * pi),
            ash,
            18,
        )
    for i in range(3):
        line(
            [
                (504 + s * 17, 218 - i * 3, 93),
                (508 + s * (36 + i * 3), 236, 83),
                (509 + s * (22 + i * 3), 261, 91),
            ],
            1.84,
            skin,
            16,
        )


def smile(t, v):
    a = 2 * t - 1
    return V(
        (
            507 + a * 34,
            235 + 5 * a * a + 4 * a + (v - 0.5) * 19 * sin(pi * t) ** 0.631,
            99 - 14 * a * a,
        )
    )


b.bone = "Jaw"
grid("Recital", smile, 44, 9, velvet)
for row in (0, 1):
    b.bone = "Head" if row == 0 else "Jaw"
    for i in range(13):
        u = (i + 0.42 + row * 0.26) / 13
        p = smile(u, 0.292 + 0.43 * row) + Z * 1.9
        orb(
            p,
            2.4,
            (3.5 + rand(0, 1)) * sin(pi * u) ** 0.553,
            1.87,
            dentin if i % 5 == 1 else ivory,
        )
    for j in range(3):
        line(
            lambda t: smile(t, row)
            + D * (row * 2 - 1) * (1 + j * 2.83)
            + Z * (2 - j * 0.37),
            lambda t: 2.76 * sin(pi * t) ** 0.44,
            ash if j != 1 else skin,
            28,
        )
# Chamfered brick wythes on two hollow stacks. Stagger the mortar gaps.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Flue" + k

    def masonry(i, v, r=1):
        a = tau * i + 0.24
        x = 473 + 116 * s + 12 * s * (1 - v)
        h = 47 + 19 * v**5 + 3 * cos(v * 23)
        return V(
            (
                x + r * h * sin(a) / max(abs(sin(a)), abs(cos(a))),
                81 + 293 * v,
                -33 + r * h * cos(a) / max(abs(sin(a)), abs(cos(a))),
            )
        )

    grid("Kiln", lambda t, v: masonry(t, v, 0.917), 40, 20, skin)
    grid("Mouth", lambda t, v: masonry(t, 0.03, 1 - v), 40, 6, char)
    for j in range(13):
        count = 4 if j % 3 == 0 else 8
        for i in range(count):

            def block(t, v):
                a = (i + 0.032 + 0.936 * t) / count - 0.038 + 0.0625
                u = (j + 0.024 + 0.952 * v) / 13
                return masonry(
                    a,
                    u,
                    1.032 + 0.042 * sin(pi * t) * sin(pi * v) + 0.047 * (j in [0, 11]),
                )

            grid(
                "Firebrick",
                block,
                8,
                4,
                panel,
                lambda t, v: (332 + 29 * (t - 0.5), 98 + 17 * j + 15 * v),
            )
            for u in (0, 1):
                grid(
                    "Joint",
                    lambda t, v: masonry(
                        (i + 0.032 + 0.936 * t) / count + 0.0245,
                        (j + 0.024 + 0.952 * u) / 13,
                        0.87 + 0.207 * v,
                    ),
                    8,
                    1,
                    rust,
                )
            if i % 2 and j % 3:
                line(lambda t: block(t, 0.087), 1.11, brass, 8)
    for i in range(32):
        p = masonry(rand(0, 1), rand(0.59, 1), 1.063)
        line([p, p + X * rand(-9, 9) + D * rand(14, 71)], (rand(2, 6), 0.074), iron, 6)
# Spines and an inverted ring, with the only clean shirt pegged to one side.
b.bone = "Ring"


def rim(t):
    a = t * tau
    return V(
        (472 + 341 * sin(a), 272 + 62 * cos(a) + 11 * sin(3 * a), -216 + 221 * cos(a))
    )


line(rim, 7.64, iron, 96, 9)
for i in range(22):
    p = rim(i / 22)
    line([p, p + D * rand(27, 61)], (6.43, 0.1), coal, 9)
    orb(p, 8, 7, 8, brass)
b.bone = "Shirt"


def linen(t, v):
    x = 710 + 76 * t
    return V(
        (
            x,
            336 - 32 * t + 92 * v + 6 * cos(t * tau) + 6 * v * cos(11 * t),
            rim(0.12 + 0.064 * t).z + 14 * sin(t * 19 + v) + 7 * v,
        )
    )


grid("Sunday", linen, 34, 18, cream)
for s in (-1, 1):
    j = (s + 1) / 2
    p = rim(0.154 + s * 0.031)
    u = linen(0.5 + 0.46 * s, 0)
    line([p - D * 9, p, u + D * 12], 3.39, wick, 7)
    line([u, u + V((s * 13, 18, 0)), u + V((s * 26, 44, 1))], (12, 19), cream, 13, 12)
line([linen(0.35, 0), linen(0.5, 0.11), linen(0.65, 0)], 4.4, wick, 12)
b.bone = "Ring"
for side in (-1, 1):
    a0 = 0.5 - side * 0.061
    p = rim(a0)
    line([p, (p.x, 315, -269), (491 + side * 128, 356, -112)], 7, iron, 14)


# Low rough lobes and trailing filaments retain the old etching's
# dense smoke in profile. Wind bends the plumes at the chimney lips.
def puff(p, w, h, d, mat, n=12):
    phase = rand(-pi, pi)

    def skin(t, v):
        a = tau * t
        z = pi * v
        f = (
            1
            + 0.19 * sin(4 * a + phase) * sin(z) * sin(5 * z)
            + 0.11 * cos(2 * a + z) * sin(5 * z)
            + 0.051 * sin(9 * a + phase) * sin(13 * z)
        )
        return p + V(
            (w * sin(a) * sin(z) * f, -h * cos(z) * f, d * cos(a) * sin(z) * f)
        )

    grid("Soot", skin, n, 9, mat)


for s in (-1, 1):
    b.bone = "Smoke." + str(s)
    for j in range(19):
        t = j / 18
        p = V(
            (
                473 + s * (125 + 126 * t * t) + rand(-20, 20),
                89 - 105 * t + rand(-13, 12),
                -38 - 56 * t + rand(-28, 28),
            )
        )
        r = rand(19, 31) + 9 * t
        puff(p, r * 1.31, r * 0.83, r, soot if j % 4 else char)
    for j in range(7):
        p = V((473 + s * 125 + rand(-40, 40), 79, -24 + rand(-18, 38)))
        line(
            [
                p,
                p - D * 32 + X * s * 36,
                p - D * 94 - X * s * 37,
                p - D * 91 + X * s * 66,
            ],
            (3.1, 0.19),
            iron,
            23,
        )
b.bone = "Soot"
for j in range(31):
    t = j / 30
    x = 2 * t - 1
    p = V(
        (
            502 + 171 * x,
            192 - 24 * x - 11 * sin(5 * pi * t) + rand(-7, 10),
            114 - 35 * x * x + rand(1, 26),
        )
    )
    r = rand(19, 39) * (1 - 0.53 * abs(x))
    puff(p, r * 1.32, r * 0.87, r, soot if j % 5 else char)
for j in range(44):
    p = V((497 + rand(-159, 162), rand(132, 218), rand(113, 144)))
    orb(p, rand(0.4, 1.9), 1.88, 1.31, fire if j % 9 == 1 else soot, 6)
# An ember-edged aperture. The square of air remains visibly empty.
b.bone = "Square"
C = V(cloud)
for j in range(4):

    def gate(t):
        x, d = ((1, 1 - 2 * t), (1 - 2 * t, -1), (-1, 2 * t - 1), (2 * t - 1, 1))[j]
        return C + V((x * 213, d * 213, 0))

    line(gate, 6.1, fire, 9)
    for i in range(14):
        p = gate(i / 14)
        d = (p - C).normalized()
        puff(
            p + d * 24 + Z * rand(-25, 18),
            rand(21, 41),
            rand(18, 39),
            33,
            char if i % 3 else soot,
        )
        line(
            [p, p + Z * 71 + d * 5, p + Z * 121 + d * 24],
            (3.9, 0.12),
            fire if i % 5 == 1 else coal,
            8,
        )
b.bone = "Ember"
for j in range(53):
    a = tau * j / 53
    p = C + V((306 * sin(a), 306 * cos(a), rand(-48, 52)))
    line([p, p + Z * rand(5, 38)], (2.57, 0.41), fire, 5)

# Fragmented curls travel with the obscuring bank above the grin.
b.bone = "Soot"
for j in range(41):
    a = j * 2.39996
    r = sqrt(j)
    p = V((499 + 17 * r * cos(a), 162 + 6.25 * r * sin(a), 111 - r * 2 + rand(-19, 24)))
    q = rand(12, 27)
    puff(p, q * 1.25, q, q, soot if j % 4 else char, 8)
for s in (-1, 1):
    for j in range(15):
        p = V((507 + s * rand(15, 124), rand(166, 198), rand(136, 159)))
        q = rand(6, 14)
        puff(p, q * 1.29, q, q, soot if j % 5 else char, 8)
damask = enamel("Burgundy damask", (0.077, 0.012, 0.013))


def braid(p, q, r):
    path = curve([p, q])
    line(path, 1.4 * r, brass, 19)
    for j in range(7):
        c = path((j + 0.47) / 7)
        line(
            lambda t: c + V((4.1 * cos(tau * t), 5 * sin(tau * t), 1)) * r,
            0.95 * r,
            gold,
            11,
        )


b.bone = "Spine"


# Tapered brocade waistcoat, embroidered pleats and fan collar.
def waist(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (497, 323, 11, 41, 46),
            (488, 353, 8, 114, 71),
            (473, 395, 4, 148, 103),
            (480, 482, 1, 121, 84),
            (495, 569, -6, 112, 83),
            (502, 687, -21, 131, 101),
        ],
        v,
    )
    f = 5 * sin(a * 19 + 6 * v) + 3 * sin(a * 33 - 9 * v)
    return V((x + (r + f) * sin(a), y + 6 * sin(a * 3 + 7 * v), d + (h + f) * cos(a)))


grid(
    "Coat", waist, 77, 51, panel, lambda t, v: (488 + 56 * sin(tau * t), 383 + 189 * v)
)
for s in (-1, 1):
    path = curve(
        [
            (491 + 46 * s, 303, 12),
            (490 + 63 * s, 376, 89),
            (478 + 52 * s, 487, 106),
            (499 + 34 * s, 605, 93),
        ]
    )

    def facing(t, v):
        return path(t) + V((s * v * (26 + 14 * sin(t * pi)), 0, 8 * sin(v * pi)))

    grid("Lapel", facing, 41, 8, panel, lambda t, v: (424 + 20 * v, 348 + 201 * t))
    for k in (0, 0.94):
        line(lambda t: facing(t, k), 2.38, brass, 30)
    for j in range(14):
        a = (j + 0.5) / 14
        line(
            lambda t: facing(
                a + 0.026 * cos(t * tau + 0.48 * j), 0.5 + 0.29 * sin(t * tau)
            )
            + Z * 4,
            1.48,
            gold,
            17,
        )
for i in range(8):
    p = V((496 + 6 * sin(i), 401 + i * 27, 101 - i * 0.8))
    orb(p, 8, 8, 6, brass, 11)
    orb(p + Z * 5, 4, 4, 2, gold)
for i in range(6):
    p = V((489, 330 + i * 8, 36))
    line(
        lambda t: p
        + V(
            (
                (59 + i * 3) * sin(t * tau),
                16 * cos(t * tau),
                (64 + i * 4) * cos(t * tau),
            )
        ),
        5.73,
        wick if i % 2 else cream,
        34,
    )
b.bone = "Lace"
orb((495, 358, 135), 19, 21, 16, cream, 18)
for s in (-1, 1):

    def jabot(t, v):
        return V(
            (
                496 + s * (11 + 38 * v) * t + 13 * v,
                363 + v * (82 + 14 * sin(15 * t)),
                136 + 11 * sin(t * 16) + 7 * v,
            )
        )

    grid("Jabot", jabot, 35, 12, panel, lambda t, v: (503 + 27 * t, 373 + 52 * v))
    for j in range(13):
        p = jabot(j / 13, 1)
        line(lambda t: p + V((4 * sin(t * tau), 7 * cos(t * tau), 0)), 0.81, cream, 12)
b.bone = "Root"
for i in range(4):

    def sash(t):
        a = t * tau
        return V(
            (
                499 + 139 * sin(a),
                602 + 22 * i - 31 * cos(a + 0.84 * i),
                -11 + 114 * cos(a),
            )
        )

    baton(
        sash,
        lambda t, v: 18 + 5 * sin(21 * v + 11 * t),
        lambda t, v: (545 + 29 * cos(v * tau), 590 + 48 * t),
        63,
        14,
    )
b.bone = "Sash"
orb((618, 646, 82), 53, 38, 35, damask)
for i in range(2):
    path = curve(
        [
            (619, 643, 94),
            (662, 739, 123),
            (678 - i * 54, 833, 115),
            (664 - i * 26, 906 - 77 * i, 142),
        ]
    )
    baton(
        path,
        lambda t, v: 27 + 2 * sin(9 * t) + 9 * cos(5 * v * tau),
        lambda t, v: (588 + 22 * sin(v * tau), 604 + t * 52),
        36,
        22,
    )
    for j in range(17):
        p = path(1) + X * (j - 8) * 3.4
        line(
            [p - D * 8, p + D * 12, p + D * rand(27, 62) + X * rand(-10, 10)],
            (2.3, 0.45),
            brass if j % 3 else gold,
            9,
        )
# Six split panels carried behind the legs. Leave a deep opening
# between the two forward edges for both knees.
for i in range(6):
    b.bone = f"Train.{i}"

    def skirt(t, v):
        a = 0.21 + i * 0.966 + 1.104 * t
        r = 122 + 83 * v + 14 * sin(21 * t + 4 * v) + 9 * cos(41 * t - 8 * v)
        y = 611 + v * (
            533
            - 155 * cos(a)
            + 36 * cos(t * 11 + i)
            + 14 * cos(t * 63)
            + 33 * sin(7 * t)
        )
        return V(
            (
                496 + r * sin(a) + 23 * v * sin(i),
                y,
                -18 + (r * 0.861) * cos(a) - 184 * v * v,
            )
        )

    grid("Train", skirt, 42, 24, panel, lambda t, v: (377 + 31 * t, 645 + 251 * v))
    for z in (0.03, 0.99):
        line(lambda t: skirt(z, t), 2.44, brass, 34)
        for j in range(17):
            p = skirt(z, j / 17)
            orb(p, 3.43, 4.26, 3.81, gold, 8)
    for j in range(21):
        p = skirt(j / 21, 1)
        q = p + D * rand(21, 81) + V((rand(-17, 16), 0, rand(-12, 21)))
        line(
            [p - D * 17, p, p.lerp(q, 0.32) + X * 4, q],
            (rand(1, 7), 0.031),
            skin if j % 4 else damask,
            12,
        )
for s in (-1, 1):
    b.bone = "Cape." + str(s)

    def stole(t, v):
        a = (t - 0.134) * pi
        return V(
            (
                486 + s * (119 + (88 + 139 * v) * sin(a)),
                326 + 469 * v + v * 38 * cos(t * 19) + v * 19 * sin(t * 33),
                -48 + (97 + 98 * v + 18 * sin(t * 38)) * cos(a) - 123 * v,
            )
        )

    grid("Cape", stole, 44, 24, panel, lambda t, v: (257 + 39 * t, 376 + 221 * v))
    for j in range(3):
        u = j * 0.022
        line(lambda t: stole(u, t), 2.1, brass if j % 2 else skin, 36)
    for j in range(18):
        p = stole(j / 18, 1)
        line(
            [p - D * 48, p, p - X * (11 * s) + D * rand(14, 97)],
            (rand(2, 9), 0.11),
            skin if j % 2 else damask,
            11,
        )
for s, (A, E, W) in arms.items():
    a, e, w = map(V, (A, E, W))
    k = "." + str(s)
    b.bone = "Arm" + k
    upper = curve([a, a.lerp(e, 0.41) - Z * 13, e])
    sleeve = baton(
        upper,
        lambda t, v: 58 + 7 * cos(11 * t + 3 * v) + 8 * cos(tau * 8 * v + t * 4),
        lambda t, v: (291 + 23 * sin(tau * v), 413 + 139 * t),
        37,
        28,
    )
    orb(a, 60, 47, 63, damask, 20)
    for j in range(4):

        def loc(t):
            return sleeve(0.15 + 0.063 * j + 0.036 * sin(t * tau), t)

        line(loc, 3.22, brass if j % 3 else damask, 39)
    for j in range(3):

        def spaul(t, v):
            a0 = t * tau
            r = 54 + 39 * v + 6 * cos(tau * t * 12)
            return a + V(
                (r * sin(a0), -82 + j * 21 + 57 * v + 17 * cos(a0), r * cos(a0))
            )

        grid(
            "Cinder collar",
            spaul,
            41,
            9,
            panel,
            lambda t, v: (319 + 17 * sin(tau * t), 339 + 46 * v),
        )
        line(lambda t: spaul(t, 1), 3, brass, 37)
        for i in range(19):
            orb(spaul(i / 19, 1), 4, 4, 4, gold, 7)
    b.bone = "Forearm" + k
    orb(e, 61, 61, 56, damask, 17)
    lower = curve([e, e.lerp(w, 0.43) - X * 9, w])
    cuff = baton(
        lower,
        lambda t, v: 51 + 6 * sin(tau * v * 8 + t * 6) + 27 * t**4,
        lambda t, v: (278 + 25 * sin(v * tau), 548 + t * 110),
        31,
        32,
    )
    for j in range(4):
        line(lambda t: cuff(0.773 + 0.062 * j, t), 3.66, brass if j % 3 else skin, 46)
    tangent = (w - e).normalized()
    for j in range(24):
        a0 = j / 24
        p = cuff(1, a0)
        line(
            lambda t: cuff(0.78 + 0.06 * cos(t * tau), a0 + 0.019 * sin(t * tau)),
            1.38,
            gold,
            14,
        )
        q = w.lerp(p, 0.786)
        line(
            [q - tangent * 24, q, q + tangent * rand(16, 47)],
            (11, 0.42),
            wick if j % 4 else cream,
            13,
        )
        line(
            lambda t: cuff(1, a0 + 0.021 * cos(t * tau)).lerp(w, 0.22)
            + tangent * (22 + 14 * sin(t * tau)),
            1.56,
            cream,
            12,
        )
for s, (P, K, A) in legs.items():
    k = "." + str(s)
    p, h, a = map(V, (P, K, A))
    b.bone = "Thigh" + k
    top = curve([p - D * 77, p.lerp(h, 0.56) + X * 13 * s, h])
    hose = baton(
        top,
        lambda t, v: 71
        + 14 * sin(pi * t)
        - 23 * t * t
        + 9 * cos(8 * tau * v + 4 * t)
        + 7 * sin(29 * t + 3 * v * tau),
        lambda t, v: (394 + 37 * sin(tau * v), 654 + t * 182),
        36,
        29,
    )
    for j in (0.873, 0.914, 0.96):
        line(lambda v: hose(j, v), 3.62, brass if j == 0.914 else skin, 33)
    orb(h, 48, 49, 47, skin, 21)
    b.bone = "Calf" + k
    shin = curve([h, h.lerp(a, 0.35) - Z * 18, a])
    baton(
        shin,
        lambda t, v: 43 + 12 * sin(6 * t) - 14 * t + 2 * cos(tau * v * 7),
        lambda t, v: (337 + 18 * cos(tau * v), 1056 + 172 * t),
        27,
        21,
    )
    b.bone = "Foot" + k

    def shoe(x=0, y=0, z=0):
        return V((a.x + x + s * 0.21 * z, y, a.z + z))

    stalk = curve(
        [shoe(0, 1238), shoe(0, 1343, 6), shoe(0, 1381, 9), shoe(0, 1418, 68)]
    )
    boot = baton(
        stalk,
        lambda t, v: 44 + 6 * sin(t * 29 + 4 * tau * v) + 6 * cos(t * 7),
        lambda t, v: (313 + 23 * cos(tau * v), 1251 + 160 * t),
        26,
        23,
    )
    for j in (0.096, 0.579):
        line(lambda t: boot(j, t), 6, skin, 34)
        line(lambda t: boot(j + 0.036, t), 2.51, brass, 34)

    def last(t, v):
        a = t * tau
        x, y, d, r, h = rows(
            [
                (0, 1386, 19, 15, 55),
                (0, 1398, 47, 39, 92),
                (0, 1422, 54, 47, 111),
                (0, 1442, 55, 53, 114),
                (0, 1454, 55, 52, 111),
            ],
            v,
        )
        return shoe(r * sin(a), y, d + h * cos(a))

    grid(
        "Charred shoe",
        last,
        40,
        13,
        panel,
        lambda t, v: (299 + 31 * sin(tau * t), 1401 + 37 * v),
    )
    for j in range(3):
        line(lambda t: last(t, 1) + D * (j * 4.8), 3.6, skin if j != 1 else brass, 48)
    grid(
        "Sole",
        lambda t, v: shoe(
            52 * sin(t * tau) * (1 - v), 1469, 55 + 111 * cos(t * tau) * (1 - v)
        ),
        44,
        4,
        soot,
    )
    grid(
        "Heel",
        lambda t, v: shoe(52 * sin(t * tau), 1452 + 17 * v, 55 + 111 * cos(t * tau)),
        44,
        4,
        skin,
    )
    for j in range(2):
        c = shoe(0, 1321 + 67 * j, 52 + 31 * j)
        line(
            [
                c - X * 21 - D * 13,
                c + X * 21 - D * 13,
                c + X * 21 + D * 13,
                c - X * 21 + D * 13,
                c - X * 21 - D * 13,
            ],
            3.2,
            brass,
            25,
        )
        line([c - X * 11, c + X * 23], 2.67, gold, 7)
    for i in range(12):
        orb(last(i / 12, 0.856), 3, 4, 3, brass, 7)
# Long grey hands. The plumb line is pinched by the thumb and forefinger.
for s in (-1, 1):
    b.bone = "Hand." + str(s)
    w = V(arms[s][-1])
    m = V((865, 541, 211)) if s > 0 else V((177, 938, 204))
    palm = curve([w.lerp(m, -0.72), w, w.lerp(m, 0.55), m])
    baton(
        palm,
        lambda t, v: 23 + 14 * sin(pi * t * 0.86) + 2.77 * cos(7 * v * tau),
        lambda t, v: (851 + 9 * cos(tau * v), 519 + 32 * t),
        25,
        24,
    )
    # The palm tapers into the knuckles. Let the cords stand proud
    # of the hand at the proximal joints.
    orb(m, 36, 26, 29, skin, 15)
    for j in range(-2, 3):
        mp = m + X * (16 * j) + Z * (27 - 10 * j * s - 3.6 * j * j)
        path = curve(
            [
                w.lerp(m, -0.46) + Z * 19,
                w + X * (6 * j) + Z * (33 - 1.81 * j * j),
                mp - (m - w).normalized() * 19 + Z * 7,
                mp + D * 7 - Z * 9,
            ]
        )
        line(path, lambda t: 4.39 * sin(t * pi) ** 0.68, skin, 18)
        line(lambda t: path(t) + Z * 3, lambda t: 1.18 * sin(t * pi), ash, 17)
    for j in range(5):
        u = j - 2
        if s > 0:
            a = m + X * 19 * u - Z * 14 * u
            h = V((888 + 28 * u, 569 + 7 * j, 228 - 21 * u))
            q = V((898 + 27 * u, 612 + 10 * sin(j), 228 - 22 * u))
            v = q - X * (18 + 3 * j) + D * (21 + 11 * cos(2 * j)) + Z * 7
            if j == 0:
                h = V((806, 579, 236))
                q = V((839, 623, 232))
                v = V(hold)
            elif j == 1:
                h = V((859, 576, 213))
                q = V((884, 598, 206))
                v = V(hold)
        else:
            a = m + X * 17 * u + Z * 12 * u
            h = V((163 + 23 * u, 1001 + 12 * j, 206 + 17 * u))
            q = h + D * (31 + 17 * sin(j)) + X * (13 + 8 * j)
            v = q + X * 17 + D * 23 - Z * 22
            if j == 4:
                h = V((236, 947, 231))
                q = h + D * 40
                v = q - X * 16 + D * 14
        path = curve([w.lerp(a, 0.48), a, h, q, v])
        baton(
            path,
            lambda t, v: 12.9 - 5.14 * t + 1.51 * sin(t * 23),
            lambda t, v: (841 + 6 * cos(tau * v), 529 + 49 * t),
            26,
            10,
        )
        for p, r in [(a, 11.83), (h, 10.36), (q, 9.2), (v, 7.3)]:
            orb(p, r, r, r, skin)
        line(
            [v + Z * 6, v + (v - q).normalized() * (5 if j < 2 and s > 0 else 24)],
            (6.64, 0.09),
            nail,
            9,
        )
        line([w + Z * 27, a + Z * 11, h + Z * 9], 2.44, ash, 19)
b.bone = "Bob"
p = V(hold)
line([p, p + D * 166], 1.22, brass, 11)
for j in range(16):
    c = p + D * (4 + 10 * j)
    line(lambda t: c + V((2.47 * cos(t * tau), 5.11 * sin(t * tau), 0)), 0.82, gold, 11)
for h, r in [(158, 7), (166, 11), (176, 16), (183, 19), (190, 14)]:
    c = p + D * h
    line([c, c + D * 7], r, brass if h == 183 else gold, 7, 16)
line([p + D * 186, p + D * 231], (18, 0.11), brass, 11, 16)
line(
    lambda t: p + D * 185 + X * 19 * cos(t * tau) + Z * 19 * sin(t * tau), 2.3, gold, 21
)
finish(body, rig, None)
# Sew the six moving panels into the sash at the waist. A stiffer
# section follows the belt, with full swing lower on the train.
groups = body.vertex_groups
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    if not label.startswith("Train."):
        continue
    t = max(0, min(1, (1469 - v.co.z * S - 639) / 319))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], t, "REPLACE")
    groups["Root"].add([v.index], 1 - t, "REPLACE")
counts = dict(Idle=112, Move=52, Attack=89, Hit=23, Victory=102, Yield=74)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)
    idle = float(name == "Idle")
    move = float(name == "Move")
    step = move * sin(p)
    sway = move * cos(p)
    rise = idle * sin(p)
    turn = beat("Idle", 0.14, 0.284, 0.462, 0.75)
    glance = beat("Idle", 0.42, 0.583, 0.674, 0.91)
    warn = beat("Attack", 0.013, 0.302, 0.328, 0.477)
    lift = beat("Attack", 0.189, 0.364, 0.427, 0.591)
    throw = beat("Attack", 0.382, 0.526, 0.583, 0.812)
    fall = beat("Attack", 0.552, 0.647, 0.747, 0.936)
    laugh = beat("Attack", 0.648, 0.72, 0.787, 0.984)
    hurt = beat("Hit", 0.007, 0.221, 0.245, 0.621)
    shudder = beat("Hit", 0.249, 0.408, 0.643, 0.967)
    boast = beat("Victory", 0.05, 0.231, 0.366, 0.52)
    chant = beat("Victory", 0.267, 0.464, 0.73, 0.921)
    bow = beat("Victory", 0.711, 0.91)
    trip = beat("Yield", 0.02, 0.174, 0.231, 0.416)
    buckle = beat("Yield", 0.139, 0.627)
    sink = beat("Yield", 0.572, 0.919)
    shift = V(
        (
            0.011 * rise
            + 0.037 * turn
            + 0.027 * sway
            - 0.059 * warn
            + 0.043 * throw
            - 0.066 * hurt
            + 0.037 * boast
            - 0.057 * trip
            + 0.029 * sink,
            0.032 * step
            + 0.021 * turn
            + 0.04 * warn
            - 0.056 * throw
            + 0.051 * hurt
            + 0.047 * chant
            - 0.051 * bow
            + 0.027 * trip
            - 0.122 * buckle,
            0.011 * rise
            - 0.027 * step**2
            - 0.033 * warn
            - 0.044 * throw
            - 0.028 * fall
            - 0.039 * hurt
            - 0.019 * chant
            - 0.032 * bow
            - 0.029 * trip
            - 0.247 * buckle
            - 0.031 * sink,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.026 * rise
        + 0.096 * step
        - 0.143 * warn
        + 0.043 * lift
        + 0.29 * throw
        - 0.136 * fall
        - 0.244 * hurt
        + 0.138 * shudder
        - 0.113 * boast
        - 0.066 * chant
        + 0.229 * bow
        - 0.185 * trip
        + 0.298 * buckle
        + 0.169 * sink
    )
    swing = (
        0.046 * rise
        - 0.107 * turn
        + 0.129 * step
        + 0.341 * warn
        - 0.298 * throw
        + 0.064 * fall
        + 0.254 * hurt
        - 0.112 * shudder
        + 0.263 * boast
        - 0.283 * chant
        + 0.143 * bow
        - 0.117 * buckle
    )
    spine = (
        Q(Z, swing)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.041 * sway
            - 0.092 * lift
            + 0.066 * throw
            + 0.148 * hurt
            + 0.105 * boast
            - 0.132 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.19 * turn
            + 0.298 * glance
            - 0.11 * step
            - 0.226 * warn
            + 0.243 * throw
            + 0.126 * hurt
            - 0.199 * boast
            + 0.098 * sin(3 * p) * chant
            + 0.179 * trip
            - 0.216 * sink,
        )
        @ Q(
            X,
            0.035 * rise
            - 0.12 * lift
            - 0.171 * throw
            + 0.21 * fall
            - 0.29 * hurt
            + 0.078 * shudder
            - 0.237 * chant
            + 0.24 * sink,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.019 * rise
            + 0.05 * turn
            + 0.137 * throw
            + 0.091 * hurt
            + 0.091 * chant * (1 + sin(7 * p))
            + 0.042 * laugh * (1 + cos(9 * p))
            + 0.077 * trip,
        ),
    )
    key(
        "Soot",
        Q(
            Y,
            0.172 * rise
            + 0.149 * step
            + 0.199 * lift
            - 0.284 * throw
            + 0.362 * hurt
            + 0.198 * chant * sin(4 * p)
            - 0.227 * sink,
        ),
        V(
            (
                0.032 * rise
                + 0.018 * step
                - 0.029 * lift
                + 0.041 * throw
                - 0.032 * hurt
                + 0.021 * chant,
                0,
                0.006 * rise + 0.009 * step + 0.022 * throw + 0.013 * chant,
            )
        ),
    )
    key("Lace", Q(X, -0.68 * pitch + 0.127 * step + 0.071 * rise - 0.193 * fall))
    key(
        "Ring",
        Q(
            Y,
            0.127 * rise
            + 0.059 * step
            - 0.127 * lift
            + 0.154 * throw
            + 0.288 * hurt
            + 0.273 * chant
            - 0.122 * bow
            + 0.174 * sink,
        )
        @ Q(Z, -0.5 * swing),
    )
    key(
        "Shirt",
        Q(
            X,
            0.058 * rise
            + 0.106 * step
            - 0.132 * warn
            + 0.36 * throw
            - 0.286 * fall
            - 0.22 * hurt
            + 0.309 * boast
            - 0.205 * sink,
        ),
    )
    key(
        "Sash",
        Q(
            X,
            -0.126 * step
            - 0.097 * warn
            + 0.293 * throw
            + 0.316 * hurt
            + 0.233 * boast
            - 0.516 * sink,
        )
        @ Q(Y, 0.132 * sway + 0.113 * throw + 0.173 * chant),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Flue" + k,
            Q(
                Y,
                s
                * (
                    0.021 * rise
                    + 0.023 * step
                    - 0.029 * lift
                    + 0.059 * throw
                    + 0.027 * hurt
                    + 0.044 * boast
                    - 0.038 * sink
                ),
            ),
        )
        key(
            "Smoke" + k,
            Q(
                Y,
                0.17 * rise
                - 0.31 * step
                - 0.34 * warn
                + 0.461 * throw
                + 0.39 * hurt
                + 0.28 * chant * sin(3 * p)
                - 0.197 * sink,
            )
            @ Q(X, -0.72 * pitch),
        )
        key(
            "Cape" + k,
            Q(
                X,
                -0.095 * step * s
                - 0.05 * rise
                - 0.24 * warn
                + 0.316 * throw
                - 0.193 * fall
                - 0.23 * hurt
                + 0.196 * boast
                - 0.157 * sink,
            )
            @ Q(Y, s * (0.051 * sway + 0.084 * throw + 0.113 * chant)),
        )
        if s == 1:
            upper = Q(
                Z,
                -0.13 * rise
                - 0.161 * step
                - 0.83 * lift
                - 0.65 * throw
                + 0.189 * hurt
                - 0.53 * boast
                + 0.321 * trip
                + 0.51 * buckle,
            ) @ Q(
                Y,
                -0.051 * rise
                - 0.317 * warn
                - 0.56 * lift
                + 0.333 * throw
                + 0.618 * hurt
                - 0.57 * chant
                + 0.379 * sink,
            )
            lower = Q(
                X,
                0.092 * rise
                - 0.179 * step
                - 0.517 * lift
                + 0.251 * throw
                - 0.239 * fall
                + 0.222 * hurt
                + 0.159 * chant
                + 0.33 * sink,
            )
            wrist = Q(
                Y,
                -0.044 * rise
                + 0.176 * step
                - 0.46 * lift
                + 0.326 * throw
                - 0.25 * hurt
                + 0.23 * bow,
            )
            key(
                "Bob",
                (spine @ upper @ lower @ wrist).inverted()
                @ Q(
                    X,
                    0.082 * rise
                    + 0.262 * step
                    + 0.376 * warn
                    - 0.414 * lift
                    + 0.68 * throw
                    - 0.894 * fall
                    + 0.573 * hurt
                    + 0.573 * boast
                    - 0.24 * chant
                    + 0.588 * trip
                    - 0.421 * buckle,
                )
                @ Q(
                    Y,
                    0.23 * sway
                    - 0.242 * turn
                    + 0.547 * lift
                    - 0.53 * throw
                    + 0.299 * hurt
                    - 0.438 * chant,
                ),
            )
        else:
            upper = Q(
                X,
                -0.038 * rise
                + 0.299 * step
                + 0.149 * warn
                - 0.926 * throw
                + 0.341 * hurt
                - 0.51 * boast
                - 0.183 * chant
                + 0.431 * trip
                - 0.58 * buckle,
            ) @ Q(
                Y,
                s
                * (
                    0.042 * rise
                    + 0.114 * warn
                    + 0.328 * throw
                    + 0.24 * hurt
                    + 0.586 * chant
                    - 0.236 * bow
                ),
            )
            lower = Q(
                X,
                -0.122 * step
                - 0.184 * warn
                - 0.473 * throw
                - 0.377 * hurt
                - 0.248 * boast
                - 0.373 * chant
                - 0.179 * trip
                - 0.571 * sink,
            )
            wrist = Q(
                Y,
                0.071 * rise
                + 0.273 * lift
                - 0.281 * throw
                + 0.433 * hurt
                + 0.609 * chant,
            )
        key("Arm" + k, upper)
        key("Forearm" + k, lower)
        key("Hand" + k, wrist)
        # Keep both boots level. The upper leg aims through the bend of the
        # knee as the coat draws down over it.
        A, E, W = map(world, map(V, legs[s]))
        u, v = E - A, W - E
        foot = V((s * 0.018 * step**2, -0.142 * s * step, 0.104 * max(0, s * sway)))
        delta = W + foot - A - shift
        ax = delta.normalized()
        d = min(delta.length, u.length + v.length - 0.00001)
        along = (u.length_squared - v.length_squared + d * d) / (2 * d)
        knee = (u + v).rotation_difference(delta) @ u
        mid = ax * along + (knee - ax * knee.dot(ax)).normalized() * sqrt(
            max(1e-10, u.length_squared - along * along)
        )
        a = u.rotation_difference(mid)
        key("Thigh" + k, a)
        key("Calf" + k, a.inverted() @ v.rotation_difference(delta - mid))
        key("Foot" + k, Q(), foot)
    for j in range(6):
        a = j * tau / 6
        back = 1 if j in (2, 3) else (0.42 if j in (1, 4) else 0)
        key(
            f"Train.{j}",
            Q(
                X,
                0.151 * step * sin(a)
                + 0.102 * warn
                + (0.196 * back - 0.129) * throw
                + 0.109 * fall
                + 0.092 * hurt
                + (0.47 * back - 0.276) * buckle,
            )
            @ Q(
                Y,
                0.029 * rise
                + 0.067 * sway
                - 0.038 * throw
                + 0.08 * hurt
                - 0.169 * sin(a) * buckle,
            ),
            Z * (0.019 * move + 0.126 * buckle),
        )

    def ramp(a, b):
        return beat("Attack", a / 89, b / 89)

    travel = ramp(33, 49)
    target = V((0, -1.45, 0.783))
    c = world(cloud).lerp(target, travel)
    c.z += 0.143 * sin(travel * pi)
    c.y -= 0.17 * ramp(49, 57)
    key(
        "Square",
        Q(
            Y,
            0.56 * (ramp(30, 41) - ramp(41, 49)) - 0.28 * (ramp(49, 57) - ramp(57, 68)),
        ),
        (c - world(cloud)) * (1 - ramp(58, 69)),
    )
    key("Ember", Q(Y, tau * travel))
    square = rig.pose.bones["Square"]
    square.scale = (max(0.0001, ramp(30, 47) - ramp(49, 59)),) * 3
    square.keyframe_insert("scale", frame=f)


bake(rig, counts.values(), pose)
