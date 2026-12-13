"""Esh of the Last Amen. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the docket, paper fan and pleader independently.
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
    "Esh of the Last Amen", bpy.data.armatures.new("Advocate of Perpetual Suffering")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new(
    "Filed in Perpetuity", bpy.data.meshes.new("Esh of the Last Amen")
)
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1521)
rand = rng.uniform
panel = paint(
    "Esh of the Last Amen's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/esh_of_the_last_amen.png",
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
S = 556


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1184 - y) / S))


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
        n = max(3, round(n * 0.796))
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
root = (396, 607, -19)
cage = (405, 437, 21)
neck = (404, 216, 48)
halo = (397, 173, -128)
paper = (394, 282, -166)
stamp = (514, 407, 262)
scroll = (502, 471, 267)
tip = (570, 347, 269)
arms = {
    -1: ((301, 318, 44), (301, 447, 183), (426, 298, 213)),
    1: ((495, 318, -23), (641, 482, 46), (550, 487, 213)),
}
legs = {
    -1: ((359, 614, 22), (341, 825, 59), (363, 1099, 94)),
    1: ((455, 614, -81), (459, 844, -24), (466, 1099, -127)),
}
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (427, 192, 93), "Head")
joint("Halo", halo, "Spine")
joint("Medallion", (397, 52, -117), "Halo")
joint("Tabs", (411, 241, 116), "Spine")
joint("Scroll", scroll)
joint("Cord", stamp, "Scroll")
joint("Seal", (511, 553, 261), "Cord")
joint("Ribbon", (509, 597, 271), "Seal")
joint("Skirt", root, "Root")
joint("Train", (281, 599, 78), "Root")
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Head" if s < 0 else "Scroll")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Mantle" + k, arms[s][0], "Arm" + k)
    joint("Panel" + k, root, "Root")
    joint("Fan" + k, paper, "Spine")
    joint("Fold" + k, paper, "Fan" + k)
    joint("Hair" + k, (406 + s * 37, 152, 16), "Head")
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Ink", (0.003, 0.001, 0.002))
hair = enamel("Stone black", (0.016, 0.009, 0.007))
goldhair = enamel("Wire", (0.079, 0.042, 0.021))
skin = enamel("Pale as vellum", (0.371, 0.224, 0.137), 0, 0.661)
clot = enamel("Shadow", (0.099, 0.041, 0.018))
tooth = enamel("Waxen", (0.472, 0.314, 0.203))
fire = enamel("Reflected flame", (0.851, 0.624, 0.427), light=0.271)
soot = enamel("Black iron", (0.039, 0.029, 0.027), 0.67, 0.51)
red = enamel("Sealing wax", (0.122, 0.022, 0.013), 0.013, 0.321)
rose = enamel("Copper", (0.289, 0.077, 0.029), 0.31, 0.439)
rope = enamel("Binding", (0.141, 0.067, 0.033))
felt = enamel("Black wool", (0.024, 0.017, 0.012))
charcoal = enamel("Lining", (0.011, 0.008, 0.006))


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


# Use a head-local frame to preserve both orbital rims in the round.
# The dark recess on either side of his nose is a carved hollow.
def skull(x, y, d):
    a = 0.596
    return V(
        (404 + x * cos(a) + d * sin(a), y + 0.054 * x, 66 + d * cos(a) - x * sin(a))
    )


def relief(x, y):
    u = abs(x)
    line = 1.21 * sin(1.58 * y + 0.007 * u * u) * peak(y, 135, 6)
    crease = 2.49 * cos(1.72 * u + 0.16 * y) * peak(u, 2, 6) * peak(y, 146, 8)
    brow = 7.71 * peak(y, 149 - 0.331 * u, 4.51) * peak(u, 17, 14)
    eye = -8.33 * peak(y, 154, 5) * peak(u, 16, 11)
    lid = 1.41 * cos(1.62 * y - 0.11 * u) * peak(u, 16, 9) * peak(y, 161, 4.67)
    cheek = 9.53 * peak(u, 28, 12) * peak(y, 169 - 0.14 * u, 5.39) - 8.61 * peak(
        u, 26, 7
    ) * peak(y, 181, 9)
    fold = -3.86 * peak(u, 10 + 0.474 * (y - 173), 1.81) * peak(y, 181, 11)
    nose = 7 * peak(u, 0, 6) * peak(y, 163, 14)
    mouth = -2.61 * peak(y, 189, 4.86) * peak(u, 2, 13)
    chin = 4.16 * peak(y, 204, 5.11) * peak(u, 6, 6)
    return line + crease + brow + eye + lid + cheek + fold + nose + mouth + chin


b.bone = "Spine"


def throat(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (401, 178, 59, 37, 42),
            (403, 201, 58, 31, 41),
            (405, 211, 55, 28, 39),
            (406, 227, 54, 24, 31),
            (407, 247, 45, 31, 39),
            (408, 273, 49, 37, 43),
        ],
        v,
    )
    q = 2 * cos(a * 9 + v * 7) + 1.71 * sin(18 * a - v * 8)
    return V((x + (r + q) * sin(a), y, d + (h + q) * cos(a)))


grid(
    "Advocate",
    throat,
    47,
    31,
    panel,
    lambda t, v: (407 + 16 * sin(t * tau), 202 + 31 * v),
)
for j in (-1, 1):
    line(
        [skull(j * 28, 196, 12), V((406 + j * 13, 222, 76)), V((405 + j * 3, 248, 84))],
        (3.16, 1.97),
        skin,
        16,
    )
b.bone = "Head"


def visage(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (107, -4, 0.01, 0.01),
            (113, -4, 23, 24),
            (124, -1, 37, 39),
            (138, 1, 42, 48),
            (151, 3, 43, 47),
            (163, 6, 42, 45),
            (171, 7, 41, 44),
            (181, 9, 36, 44),
            (193, 13, 32, 41),
            (200, 17, 28, 37),
            (207, 29, 21, 28),
            (211, 34, 13, 21),
            (213, 33, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    return skull(x, y, d + h * cos(a) + max(0, cos(a)) ** 0.63 * relief(x, y))


def skinuv(t, v):
    return (395 + 12 * sin(t * tau), 142 + 5 * sin(13 * v + 5 * cos(t * tau)))


grid("Deponent", visage, 119, 91, panel, skinuv)
for s in (-1, 1):

    def aperture(t, v):
        u = 2 * t - 1
        return skull(
            s * (16 + 10 * u),
            154 - 0.82 * u + (v - 0.5) * 4.97 * sin(pi * t) ** 0.63,
            43.9 - 5.21 * u - 1.93 * u * u,
        )

    grid("Sclera", aperture, 23, 9, tooth)
    orb(aperture(0.489, 0.409) + Z * 0.48, 2.96, 2.57, 2.18, clot, 15)
    orb(aperture(0.494, 0.411) + Z * 1.56, 1.81, 1.73, 1.4, black, 13)
    orb(
        aperture(0.498, 0.409) + Z * 2.88 - X * 0.49 - D * 0.41,
        0.48,
        0.47,
        0.38,
        fire,
        9,
    )
    for j in (0, 1):

        def lid(t, v):
            u = t * 2 - 1
            return aperture(t, j) + V(
                (
                    0,
                    (2 * j - 1) * v * (5.74 + 0.74 * j),
                    1.63 + 1.06 * sin(pi * v) - v * 1.33,
                )
            )

        grid(
            "Heavy lid",
            lid,
            27,
            11,
            panel,
            lambda t, v: (405 + 16 * t, 154 + (j * 2 - 1) * (3 + 3 * v)),
        )
        line(
            lambda t: lid(t, 0),
            lambda t: (0.95 if not j else 0.64) * sin(t * pi) ** 0.36,
            clot,
            24,
        )
    line(
        [
            skull(s * 6, 148, 57),
            skull(s * 14, 144, 54),
            skull(s * 22, 142, 50),
            skull(s * 29, 142, 44),
        ],
        (1.64, 0.81),
        hair,
        19,
    )
    for i in range(29):
        t = i / 29
        p = skull(s * (6 + 22 * t), 148 - 5 * t - 2.6 * sin(pi * t), 57 - 12 * t)
        line(
            [p, p - D * 2 + X * 2 * s, p - D * 3 + X * s * 7 - Z * 5],
            (1.23, 0.07),
            hair,
            7,
        )

    def ear(t, v):
        return skull(
            s * (36 + 24 * t),
            178 - 16 * t + (v - 0.5) * 25 * sin(pi * t) ** 0.65,
            9 + 7 * cos(tau * v) * sin(pi * t),
        )

    grid("Whorl", ear, 23, 13, panel, lambda t, v: (381 - 14 * t, 167 + 12 * v))
    for h in (0, 0.683, 1):
        line(lambda t: ear(t, h), lambda t: 1.92 * sin(t * pi) ** 0.51, skin, 19)
    p = skull(s * 41, 179, 14)
    orb(p, 4.41, 5.27, 3.29, skin, 12)
    orb(p + Z * 2 + D, 2.41, 2.69, 1.98, clot)
path = curve(
    [
        skull(0, 144, 49),
        skull(0, 154, 54),
        skull(0, 167, 66),
        skull(0, 170, 69),
        skull(0, 175, 56),
    ]
)
baton(
    path,
    lambda t, v: 2.91 + 2.56 * sin(pi * t) ** 0.84,
    lambda t, v: (429 + 4 * cos(v * tau), 149 + 19 * t),
    29,
    21,
)
for s in (-1, 1):
    line(
        [skull(4 * s, 165, 57), skull(8 * s, 169, 59), skull(9 * s, 173, 54)],
        (4.81, 3.19),
        skin,
        11,
    )
    orb(skull(6 * s, 173, 61), 2.91, 1.62, 2.19, hair)
    line(
        [skull(4 * s, 172, 54), skull(3 * s, 176, 56), skull(4 * s, 181, 53)],
        (1.71, 1.19),
        skin,
        9,
    )
# Three distinct vermilion borders meeting at both corners.
tar = enamel("Letter black", (0.017, 0.006, 0.005), 0.07, 0.291)
for j in range(3):
    b.bone = "Head" if j == 0 else "Jaw"

    def mouth(t, v):
        u = t * 2 - 1
        full = sin(t * pi) ** 0.719
        lip = rows([(183.2, 2.91), (188.1, 2.28), (193.4, 2.46)], j / 2)
        y = 189 + (lip[0] - 189 + lip[1] * cos(v * tau)) * full
        if not j:
            y += 2.3 * cos(u * 7) * full
        return skull(16 * u, y, 54.7 - 6 * u * u + (3 + 3.73 * sin(v * tau)) * full)

    grid("Edict", mouth, 41, 18, tar)
    for i in range(9):
        line(lambda t: mouth((i + 0.574) / 9, 0.073 + 0.356 * t), 0.327, hair, 6)
b.bone = "Head"


def cap(t, v):
    a = t * tau
    h = (1.694 - 0.776 * cos(a) + 0.13 * peak(sin(a), 0, 0.197)) * v
    return skull(56 * sin(h) * sin(a), 162 - 61 * cos(h), -6 + 61 * sin(h) * cos(a))


grid("Hair", cap, 63, 23, hair)
for i in range(86):
    t = i / 86
    p = cap(t, 0.982)
    q = cap(t, 0.661)
    p.z += 4 * cos(t * tau)
    p.x += 4 * sin(t * tau)
    path = curve([cap(t + 0.01, 0.133), q, p, p + D * 3 - Z * 5])
    line(path, (rand(1.14, 2.71), 0.17), hair if i % 5 else goldhair, 16)
for s in (-1, 1):
    b.bone = "Head"
    path = curve(
        [
            skull(s * 29, 131, 31),
            skull(s * 41, 119, 37),
            skull(s * 49, 103, 29),
            skull(s * 45, 88, 19),
            skull(s * 48, 71, 14),
        ]
    )

    def radius(t):
        return 11.21 * (1 - t) ** 0.711 + 0.19

    horn = baton(
        path,
        lambda t, v: radius(t)
        * (1 + 0.081 * cos(36 * pi * t) + 0.039 * sin(v * 7 * tau)),
        lambda t, v: (377 + 6 * sin(v * tau), 116 - 29 * t),
        53,
        18,
    )
    for i in range(12):
        line(
            lambda t: horn(0.069 + 0.072 * i + 0.012 * sin(tau * t), t),
            radius(i / 12) * 0.089,
            brass if i % 4 else goldhair,
            21,
        )
    b.bone = "Hair." + str(s)
    for j in range(44):
        d = rand(-36, 29)
        u = rand(34, 44)
        y = rand(123, 168)
        p = skull(s * u, y, d)
        q = skull(s * (u + 8), y + 28, d - 27)
        lock_end = skull(s * (u + rand(-8, 23)), y + rand(27, 59), d - 59)
        path = curve(
            [
                p,
                skull(s * (u + 6), y + 17, d),
                q,
                lock_end,
                lock_end - D * 9 + X * s * 4,
            ]
        )
        line(
            lambda t: path(t)
            + V(
                (1.81 * cos(t * 14 + j), 2.31 * sin(t * 12 - j), 1.93 * cos(t * 21 + j))
            ),
            (rand(2.81, 4.21), 0.096),
            hair if j % 4 else goldhair,
            17,
        )


# The stolen discharge is backed by a double fold of aged paper.
# Each stiff rib reaches from the shoulder pivot to an exposed crease.
def leaf(a, u):
    r = 117 + 158 * u
    a0 = a * 16
    pleat = 12 * cos(a0 * pi)
    tear = sin(127 * a) * 4 + sin(31 * a) * 2.11
    r += tear * u**11
    return V(paper) + V(
        (r * sin(a), -r * cos(a), -43 * u + pleat + 4 * sin(13 * u + a * 8))
    )


for s in (-1, 1):
    k = "." + str(s)
    for j in range(2):
        b.bone = ("Fan" if not j else "Fold") + k

        def wing(t, v):
            a = s * (t * 0.812 + j * 0.783)
            p = leaf(a, v)
            p.y += (21 * sin(177 * t) + 11 * cos(66 * t)) * peak(t, 0.987, 0.043) * j
            return p

        grid(
            "Docket",
            wing,
            53,
            14,
            panel,
            lambda t, v: (
                179 + 27 * sin(t * 3.07 * pi) + 19 * v,
                175 + 37 * v - 18 * sin(t * 3.07 * pi),
            ),
        )
        line(lambda t: wing(t, 1), 1.19, rope, 63)
        for i in range(7):
            a = s * (i + 6 * j) * 0.131
            p = leaf(a, 0)
            q = leaf(a, 1)
            line([V(paper), p + Z * 4, q], (4.71, 0.58), felt, 16)
            line([V(paper), p + Z * 6, q + Z * 3], (1.47, 0.27), brass, 14)
            orb(q, 2.64, 2.64, 2.64, brass, 6)
        if j:
            for i in range(21):
                q = wing(1, i / 21)
                line(
                    [wing(0.91, i / 21), q, q + D * rand(2, 21)],
                    (6.41, 0.13),
                    felt if i % 4 else rope,
                    8,
                )
            p = leaf(s * (1.263 if s > 0 else 1.31), 0.612) + Z * 17
            orb(p, 12, 13, 4, red, 17)
            braid(p + Z * 4, 11, 11, 1.46, rose, 21)
            line([p, p + D * 11 + Z * 4, p + D * 36], (2.11, 0.417), red, 13)
            line(
                [
                    p - X * 4 - D * 5 + Z * 4,
                    p + X * 4 + Z * 6,
                    p - X * 4 + D * 5 + Z * 4,
                ],
                1.41,
                rose,
                9,
            )
b.bone = "Halo"
braid(halo, 114, 112, 4.11, soot, 86)
for j in (0, 1):
    braid(V(halo) + Z * 3, 111 + 6 * j, 109 + 6 * j, 1.34, brass, 79)
for i in range(16):
    a = i * tau / 16
    radial = V((sin(a), -cos(a), 0))
    tangent = V((cos(a), sin(a), 0))
    p = V(halo) + 114 * radial
    line(
        [p - radial * 11, p, p + radial * 31],
        lambda t: 5.32 * sin(t * pi) ** 1.63 + 0.049,
        soot,
        14,
        9,
    )
    for s in (-1, 1):
        q = p + radial * 13 + tangent * 9 * s
        line([p, q, q - radial * 5 - tangent * 3 * s], (2.41, 0.31), soot, 9)
    orb(p + Z * 4, 3, 4, 3, brass, 8)
b.bone = "Medallion"
p = V((397, 57, -117))
for j in range(3):
    q = p + Z * j * 3
    line(
        [q + D * 26, q - D * 56],
        4.31 if j != 2 else 1.53,
        soot if j != 2 else brass,
        6,
        9,
    )
    line(
        [q - X * 21, q + X * 21],
        4.39 if j != 2 else 1.61,
        soot if j != 2 else brass,
        6,
        9,
    )
# The arms of the fan share a pinned saddle behind the shoulders. Two
# stays support the black iron crown independently of the paper leaves.
b.bone = "Spine"
orb(paper, 21, 21, 24, soot, 17)
line([(397, 269, 7), (395, 301, -61), paper], (23, 17), felt, 23, 14)
line([V(paper) - Z * 12, V(halo) - D * 93], (5.31, 3.21), soot, 13)
for s in (-1, 1):
    path = curve(
        [
            (407 + 91 * s, 303, 12),
            (407 + s * 84, 299, -37),
            (401 + s * 66, 309, -103),
            paper,
        ]
    )
    line(path, (13, 8), felt, 21, 14)
    line(
        [V(paper), V((397 + 33 * s, 251, -149)), V(halo) + X * s * 92 + D * 67],
        3.79,
        iron,
        16,
    )
    orb(path(0.64) - Z * 8, 5.31, 5.31, 5.31, brass, 9)
    for j in range(3):
        q = V(paper) - Z * 24 + X * (j - 1) * 7
        line(
            [q, q + X * 11 * s + D * 26, q + X * 7 * s + D * (63 + 8 * j)],
            (3.71, 1.17),
            brass if j == 1 else goldhair,
            13,
        )
# Six concentric layers wound back on themselves, with a loose corner
# and separate dark line along the edge where the wax has lifted.
b.bone = "Scroll"
end = V((471, 519, 266))
axis = (V(tip) - end).normalized()
side = axis.cross(Z).normalized()


def letter(t, v):
    a = tau * t
    r = (
        19
        + 1.23 * sin(7 * a + v * 2)
        + 2.71 * max(0, 1 - 51 * v)
        + 1.81 * max(0, 51 * v - 50)
    )
    return (
        end.lerp(V(tip), v)
        + r * (side * cos(a) + Z * sin(a))
        + axis * (1.81 * sin(a * 5) * v**9 + 1.63 * cos(a * 4) * (1 - v) ** 8)
    )


grid(
    "Document",
    letter,
    51,
    44,
    panel,
    lambda t, v: (502 + 11 * cos(tau * t) + 51 * v, 455 - 92 * v),
)
for endpoint in (0, 1):
    p = V(tip) if endpoint else end
    for i in range(6):

        def loop(t, v):
            a = tau * t
            r = 2.91 * (1 + i) + 3 * t
            return (
                p
                + (Z * sin(a) + side * cos(a)) * r
                + axis * ((2 * endpoint - 1) * (-8 + 9 * v + 0.89 * cos(a * 2 + i)))
            )

        grid(
            "Paper coil",
            loop,
            39,
            4,
            panel,
            lambda t, v: (555 + 11 * sin(7 * t), 359 + 5 * v),
        )
        line(lambda t: loop(t, 1), 0.796, rope if i % 3 else goldhair, 37, 4)
    line(lambda t: letter(t, endpoint), 1.06, rope, 43)


def wrap(t, r=24, z=0):
    return (
        end.lerp(V(tip), 0.594)
        + r * (Z * sin(t * tau) + side * cos(t * tau))
        + axis * z
    )


for i in range(8):
    line(
        lambda t: wrap(
            t, 22 + 1.31 * cos(t * 6), -14 + 3.81 * i + 4 * cos(t * tau + i * 3)
        ),
        3.01,
        red,
        29,
        9,
    )
for j in range(2):
    line(lambda t: wrap(t, 25, -7 + 14 * j + 11 * cos(t * tau + j * 4)), 1.73, rose, 32)
p = V(stamp)
orb(p, 14, 12, 11, red)
line([wrap(0.244, 23, -4), p + Z * 9, p], 5.21, red, 13)
b.bone = "Cord"
for s in (-1, 1):
    path = curve(
        [p, p + V((19 * s, 33, -13)), (511 + s * 3, 483, 241), (511 + s * 8, 556, 259)]
    )
    line(path, 3.17, red, 19)
    line(lambda t: path(t) + X * 2 + Z * 2, 1.36, rose, 19)
b.bone = "Seal"
for i, (y, r) in enumerate(((552, 18), (593, 11))):
    p = V((511 - i * 2, y, 261 + 8 * i))
    orb(p, r, r + 2, r * 0.354, red, 21)
    for j in range(2):
        braid(
            p + Z * (4 + j),
            r - 4 * j,
            r + 1 - 4 * j,
            1.51 - j * 0.41,
            red if j == 0 else rose,
            27,
        )
    for j in range(5):
        a = tau * j / 5
        line(
            [
                p + Z * 7,
                p + Z * 6 + X * (r * 0.49 * sin(a)) - D * (r * 0.49 * cos(a)),
                p
                + Z * 7
                + X * (r * 0.41 * sin(a + 0.31))
                - D * (r * 0.41 * cos(a + 0.31)),
            ],
            0.99,
            rose,
            7,
            4,
        )
line([(511, 556, 258), (509, 604, 263)], 4.29, red, 9)
b.bone = "Ribbon"
for j in range(3):

    def ribbon(t, v):
        return V(
            (
                509 + 23 * (j - 1) * t + 3 * sin(8 * t + j) + 9 * (v - 0.5),
                591 + (81 - 11 * j) * t + 11 * t**7 * cos(tau * v),
                268 + 5 * cos(5 * t + j) + 3 * sin(v * tau),
            )
        )

    grid(
        "Blood-red ribbon",
        ribbon,
        17,
        6,
        panel,
        lambda t, v: (503 + 7 * v, 611 + 37 * t),
    )
    for h in (0, 1):
        line(lambda t: ribbon(t, h), 1.22, red, 13)
# Turn the palm toward the chin. His thumb pinches all three lips,
# while four curled fingers fold across the far side of the hand.
b.bone = "Hand.-1"
w = V(arms[-1][-1])
m = V((446, 261, 174))
palm = curve([w + D * 13, w, m, (458, 246, 162)])
baton(
    palm,
    lambda t, v: (13 + 6.71 * sin(pi * t) + 1.46 * cos(tau * v * 6 + 7 * t))
    * (1 - t**9),
    lambda t, v: (426 + 23 * t + 9 * sin(tau * v), 298 - 51 * t),
    24,
    21,
)
for i in range(4):
    p = V((447 + i * 4, 243 + i * 6, 169 + 4 * i))
    h = V((465 + 3 * i, 237 + 7 * i, 154 + 5 * i))
    q = V((472 + 2 * i, 252 + 7 * i, 148 + 4 * i))
    r = q + V((-6, 7, -7))
    path = curve([w.lerp(p, 0.469), p, h, q, r])
    baton(
        path,
        lambda t, v: (5.31 - 0.141 * i + 0.73 * cos(8 * pi * t)) * (1 - t**19),
        lambda t, v: (447 + 8 * sin(tau * v), 261 - 13 * t),
        27,
        10,
    )
    line([w + Z * 14, p + Z * 6, h + Z * 5], (1.31, 0.46), skin, 14)
    orb(h, 5, 5, 5, skin, 11)
    line([q + X * 4, r + X * 3], (2.91, 0.78), tooth, 6)
p = skull(1, 188, 62)
thumb = curve([w.lerp(m, 0.297), V((439, 248, 161)), V((441, 213, 132)), p, p - D * 4])
baton(
    thumb,
    lambda t, v: (7.71 - 3.01 * t + 0.74 * sin(t * 17) + 0.61 * cos(5 * tau * v))
    * (1 - t**19),
    lambda t, v: (442 + 4 * sin(tau * v), 242 - 51 * t),
    41,
    14,
)
orb(p, 4.61, 5.71, 5.04, skin, 17)
orb(p + Z * 4 + D * 2, 3.57, 5.19, 1.83, tooth, 13)
for j in range(3):
    line(
        [
            thumb(0.481 + j * 0.015) + X * 5,
            thumb(0.491 + j * 0.015) + Z * 6,
            thumb(0.501 + j * 0.015) - X * 5,
        ],
        0.47,
        clot,
        8,
    )
b.bone = "Hand.1"
w = V(arms[1][-1])
m = V((519, 472, 287))
baton(
    curve([w + D * 4 - Z * 11, w, m, m - X * 9]),
    lambda t, v: (13.5 + 8.91 * sin(pi * t) + 2.1 * cos(v * 6 * tau)) * (1 - t**9),
    lambda t, v: (543 - 17 * t, 474 + 9 * sin(tau * v)),
    21,
    17,
)
for j in range(5):
    p = m + V((11 - j * 4, -13 + 8 * j, 0))
    h = V((503 - 6 * j, 449 + 9 * j, 295))
    q = h + V((-19, 1, 1))
    r = q + V((-4, 5, -11))
    if j == 4:
        p = w + Z * 26 - D * 17
        h = V((534, 447, 245))
        q = h - D * 16 - X * 21
        r = q - X * 13 + D * 7
    path = curve([w.lerp(p, 0.537), p, h, q, r])
    baton(
        path,
        lambda t, v: (5.69 + 0.76 * cos(t * 8 * pi) - 1.41 * t) * (1 - t**13),
        lambda t, v: (521 - 23 * t, 455 + 4 * sin(v * tau)),
        27,
        11,
    )
    line([w + Z * 14, p + Z * 6, h + Z * 6], (1.47, 0.61), skin, 14)
    orb(h, 5, 5, 5, skin, 11)
    line([q + Z * 4, r - X * 3], (3.39, 0.61), tooth, 7)
# The upright bands sit inside an open gown, above a fitted row of
# tiny cloth buttons. Continuous ink-black seams follow each pleat.
b.bone = "Spine"


def blackcoat(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (402, 224, 52, 39, 46),
            (403, 242, 39, 39, 47),
            (406, 262, 27, 72, 55),
            (414, 284, 9, 115, 73),
            (414, 316, 7, 128, 83),
            (418, 383, 0, 117, 89),
            (421, 473, -3, 99, 97),
            (419, 552, -6, 94, 93),
            (416, 652, -17, 111, 109),
        ],
        v,
    )
    f = 4 * cos(13 * a + 4 * v) + 2.41 * sin(26 * a + 7 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Coat",
    blackcoat,
    73,
    49,
    panel,
    lambda t, v: (446 + 13 * sin(t * tau), 382 + 158 * v),
)
for j in range(14):
    p = blackcoat(0.009, 0.59 + j * 0.027)
    orb(p, 3, 3, 3, hair, 8)
    orb(p + Z * 2, 1.71, 1.71, 1.71, brass, 7)
for j in range(6):
    line(
        lambda t: V((403 + 43 * sin(t * tau), 229 + 2 * j, 49 + 53 * cos(t * tau))),
        1.21,
        dentin if j < 3 else felt,
        39,
    )
for s in (-1, 1):

    def lapel(t, v):
        p = curve(
            [
                (406 + 43 * s, 238, 53),
                (409 + 66 * s, 301, 99),
                (418 + 71 * s, 404, 102),
                (427 + 63 * s, 523, 103),
                (428 + 64 * s, 647, 111),
            ]
        )
        return p(t) + V(((v - 0.5) * 39, 0, 3 * sin(tau * v * 2 + 4 * t)))

    grid("Facing", lapel, 39, 13, panel, lambda t, v: (362 + 16 * v, 284 + 57 * t))
    for j in (0, 1):
        line(lambda t: lapel(t, j), 1.91, rope, 39)
        for i in range(24):
            line(
                lambda t: lapel((i + 0.19 + 0.53 * t) / 24, 0.086 + 0.828 * j) + Z * 2,
                0.89,
                brass,
                5,
                4,
            )
b.bone = "Tabs"
for s in (-1, 1):

    def tab(t, v):
        return V(
            (
                414 + (9 + 9 * v) * s + (t - 0.5) * (17 + 14 * v) + 16 * v,
                234 + 136 * v + 5 * v * sin(t * pi),
                113 + 25 * v + 4 * cos(7 * pi * t) + 0.61 * sin(t * 63),
            )
        )

    grid(
        "Lawn",
        tab,
        29,
        16,
        panel,
        lambda t, v: (402 + 9 * t + 33 * (s + 1) * 0.5, 258 + 62 * v),
    )
    for i in range(13):
        p = tab(i / 13, 0.96)
        line([p, tab(i / 13, 1) + D * (4 + 3 * cos(i * 2))], (1.13, 0.33), dentin, 6, 4)
b.bone = "Skirt"


def gown(t, v):
    a = tau * t
    r = (
        104
        + 68 * v
        + 11 * cos(a * 19 + 9 * v)
        + 6 * sin(a * 31 + 4 * v)
        + 2.69 * cos(a * 51 - 17 * v)
    )
    y = (
        561
        + v * 521
        + v**5 * (19 * sin(6 * a) + 6 * cos(23 * a) + 8 * sin(12 * a) - 41 * cos(a))
    )
    return V((422 + r * sin(a) - 19 * v, y, -9 + (r + 11 * v) * cos(a)))


grid(
    "Cassock",
    gown,
    121,
    34,
    panel,
    lambda t, v: (462 + 14 * sin(6 * tau * t), 567 + 481 * v),
)
for i in range(4):
    line(lambda t: gown(t, 0.956 + 0.011 * i), 1.67, hair if i != 2 else felt, 119)
for s in (-1, 1):
    b.bone = "Panel." + str(s)

    def robe(t, v):
        a = 0.216 + 3.01 * t
        r = 113 + 101 * v + 16 * cos(a * 13 + 5 * v) + 9 * sin(a * 31 - 6 * v)
        y = 385 + v * (
            596
            + 36 * v
            - 31 * cos(a)
            + 48 * sin(6 * a)
            + 13 * cos(23 * a)
            + 9 * cos(a * 63)
        )
        return V((412 + s * r * sin(a) - 47 * v, y, -9 + r * cos(a) + 16 * sin(3 * a)))

    grid(
        "Robe",
        robe,
        69,
        33,
        panel,
        lambda t, v: (304 + 27 * sin(6 * tau * t), 604 + 391 * v),
    )
    for i in (0, 1):

        def welt(t, v):
            return robe(0.011 + 0.076 * t, v * 0.97) + Z * (7 + 4 * i)

        grid("Hem", welt, 11, 31, panel, lambda t, v: (391 + 16 * t, 679 + 197 * v))
    for j in range(39):
        p = robe(j / 39, 0.951)
        q = robe(j / 39, 1)
        line([p, q + X * 3, q + D * rand(4, 21) + X * 6], (4.31, 0.091), felt, 8, 4)
b.bone = "Train"


def train(t, v):
    a = 0.414 + 2.53 * t
    r = 145 + 51 * v + 83 * v**3 + 17 * cos(a * 13 + 5 * v) + 6 * sin(a * 21 - 9 * v)
    y = 519 + v * (542 + 38 * cos(a * 3) + 9 * sin(a * 37) + 14 * cos(a * 9))
    return V((398 - r * sin(a) - 33 * v, y, -23 + r * cos(a)))


grid(
    "Pleats",
    train,
    79,
    33,
    panel,
    lambda t, v: (261 + 34 * sin(7 * tau * t), 636 + 381 * v),
)
for j in range(37):
    p = train(j / 37, 0.922)
    q = train(j / 37, 1)
    line(
        [p, q, q + D * rand(7, 34) - X * 21],
        (6.81, 0.16),
        hair if j % 3 else felt,
        8,
        4,
    )
# Every upper sleeve has a serrated cape over an embroidered cuff.
# The raised wrist leaves a deep fall of black cloth behind its elbow.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    upper = baton(
        curve([a.lerp(e, -0.167), a, a.lerp(e, 0.43), e]),
        lambda t, v: 51 + 9 * cos(11 * v * tau + 7 * t) + 11 * sin(t * pi),
        lambda t, v: (313 + 21 * sin(tau * v), 281 + 79 * t),
        31,
        29,
    )
    b.bone = "Mantle" + k

    def mantle(t, v):
        h = tau * t
        r = 29 + 53 * v + 9 * cos(h * 11 + 7 * v)
        return a + V(
            (
                r * sin(h) + s * 19 * v,
                -59 + v * (137 + 24 * cos(h * 5) + 9 * sin(h * 17)),
                r * cos(h) + 16 * v,
            )
        )

    grid(
        "Cape",
        mantle,
        53,
        14,
        panel,
        lambda t, v: (304 + 37 * sin(tau * t), 272 + 73 * v),
    )
    for i in (0, 1):
        line(lambda t: mantle(t, 0.923 + 0.047 * i), 1.11, rope, 53)
    for i in range(29):
        p = mantle(i / 29, 0.921)
        q = mantle(i / 29, 1)
        line([p, q, q + D * rand(4, 27)], (5.31, 0.19), felt, 8, 4)
    b.bone = "Forearm" + k
    lower = baton(
        curve([e.lerp(w, -0.171), e, e.lerp(w, 0.417), w]),
        lambda t, v: 47 - 34 * t + 4.81 * cos(tau * v * 11 - 7 * t),
        lambda t, v: (369 + 13 * sin(tau * v), 391 - 54 * t),
        29,
        19,
    )
    orb(w, 14, 15, 14, skin, 11)
    for i in range(3):
        line(lambda t: lower(0.889 + 0.039 * i, t), 1.41, rope if i == 1 else felt, 21)
    b.bone = "Sleeve" + k

    def sleeve(t, v):
        h = tau * t
        r = 49 + 24 * v + 7 * sin(9 * h + 4 * v) + 4 * cos(21 * h - 9 * v)
        length = (
            (359 if s < 0 else 291) + 76 * cos(3 * h) + 16 * sin(27 * h) + 44 * cos(h)
        )
        return e + V((r * sin(h) - 36 * v, -54 + v * length, r * cos(h) - 55 * v))

    grid(
        "Fall of silk",
        sleeve,
        61,
        27,
        panel,
        lambda t, v: (312 + 33 * sin(3 * tau * t), 433 + 261 * v),
    )
    for i in (0, 1):

        def facing(t, v):
            return sleeve(0.117 * t - 0.036, v) + Z * (9 + 4 * i)

        grid(
            "Brocaded trim",
            facing,
            16,
            26,
            panel,
            lambda t, v: (373 + 17 * t, 451 + 144 * v),
        )
    for j in (0, 1):
        line(lambda t: facing(j, t), 1.36, rope, 29)
    for i in range(29):
        p = sleeve(i / 29, 0.933)
        q = sleeve(i / 29, 1)
        line(
            [p, q, q + D * rand(6, 33) + X * 4],
            (5.61, 0.17),
            hair if i % 3 else felt,
            8,
            4,
        )
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 21, a, e], (37, 29), charcoal, 17, 13)
    b.bone = "Calf" + k
    path = curve([e - D * 13, e, e.lerp(w, 0.39) - Z * 21, w])
    baton(
        path,
        lambda t, v: 31 - 14 * t + 2.11 * cos(v * 7 * tau + 6 * t),
        lambda t, v: (388 + 11 * sin(tau * v), 996 + 98 * t),
        21,
        17,
    )
    b.bone = "Foot" + k

    def shoe(t, v):
        a = t * tau
        y, d, r, h = rows(
            [
                (1071, -7, 21, 31),
                (1106, 0, 27, 36),
                (1129, 11, 29, 42),
                (1157, 32, 27, 63),
                (1177, 36, 25, 66),
                (1183, 37, 26, 68),
                (1184, 37, 0, 0),
            ],
            v,
        )
        return V(
            (
                w.x + r * sin(a) + s * (16 if s < 0 else 38) * (v + 0.23 * cos(a)),
                y,
                w.z + d + h * cos(a),
            )
        )

    grid(
        "Shoe",
        shoe,
        31,
        21,
        panel,
        lambda t, v: (379 + 11 * sin(t * tau), 1107 + 51 * v),
    )
    for j in range(6):
        line(lambda t: shoe(t, 0.31 + j * 0.069), 1.71, hair, 21)
    p = shoe(0, 0.611)
    q = p + V(((39 if s < 0 else 91) * s, 1169 - p.y, 94))
    path = curve([p - Z * 39 - D * 9, p, p.lerp(q, 0.479) + D * 3, q])
    baton(
        path,
        lambda t, v: (16.8 + 1.97 * cos(t * 17)) * (1 - t) ** 0.71,
        lambda t, v: (369 + 11 * sin(tau * v), 1143 + 24 * t),
        24,
        18,
    )
    for i in range(4):
        line(
            [p - Z * 3 + X * i - D * 13, p.lerp(q, 0.517) - D * 7 + X * i, q],
            (1.17, 0.061),
            hair if i % 3 else brass,
            11,
        )
finish(body, rig, None)
groups = body.vertex_groups
groups.new(name="Root")
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    y = 1184 - v.co.z * S
    if label == "Spine" and y > 441:
        other = "Root"
        t = (y - 441) / 141
    elif label.startswith("Panel.") or label in ("Train", "Skirt"):
        other = "Root"
        t = (741 - y) / 189
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[1 if label.endswith(".1") else -1][-1])
        t = (0.079 - (v.co - w).length) / 0.051
    elif label == "Head" and y > 191:
        other = "Jaw"
        t = (y - 191) / 11
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=103, Move=52, Attack=86, Hit=23, Victory=105, Yield=82)


def pose(name, t, p, key, beat):
    hiss = sin(p) * float(name in ("Idle", "Move"))
    call = beat("Idle", 0.21, 0.481, 0.527, 0.907)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    draw = act(0, 19, 23, 36)
    openfan = act(13, 28, 31, 43)
    thrust = act(27, 43, 43, 63)
    strike = act(31, 43, 43, 58)
    recovery = act(48, 62, 66, 85)
    sway = beat("Hit", 0, 0.239, 0.284, 0.611)
    gasp = beat("Hit", 0.197, 0.529, 0.56, 0.998)
    rise = beat("Victory", 0, 0.287, 0.331, 0.499)
    close = beat("Victory", 0.31, 0.516, 0.784, 0.997)
    stagger = beat("Yield", 0, 0.139, 0.159, 0.308)
    kneel = beat("Yield", 0.084, 0.49)
    fold = beat("Yield", 0.367, 0.878)
    shift = V(
        (
            0.009 * hiss
            - 0.037 * step
            - 0.037 * draw
            + 0.073 * thrust
            + 0.051 * sway
            - 0.037 * gasp
            + 0.041 * rise
            - 0.023 * close
            - 0.076 * stagger
            + 0.067 * kneel,
            0.013 * hiss
            + 0.026 * step
            + 0.017 * draw
            - 0.337 * thrust
            - 0.047 * recovery
            + 0.047 * sway
            - 0.031 * gasp
            + 0.04 * rise
            - 0.034 * close
            + 0.063 * stagger
            - 0.077 * kneel,
            -0.004 * abs(hiss)
            - 0.024 * rock
            - 0.031 * step**2
            - 0.027 * draw
            - 0.107 * thrust
            - 0.027 * recovery
            - 0.018 * sway
            - 0.032 * gasp
            - 0.014 * rise
            - 0.026 * close
            - 0.024 * stagger
            - 0.192 * kneel
            - 0.031 * fold,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.018 * hiss
        + 0.037 * step
        - 0.118 * draw
        + 0.213 * thrust
        + 0.141 * recovery
        - 0.197 * sway
        + 0.161 * gasp
        - 0.14 * rise
        + 0.138 * close
        - 0.126 * stagger
        + 0.127 * kneel
        + 0.22 * fold
    )
    yaw = (
        0.059 * call
        + 0.119 * step
        + 0.291 * draw
        - 0.673 * thrust
        - 0.121 * recovery
        + 0.217 * sway
        - 0.19 * gasp
        + 0.194 * rise
        - 0.229 * close
        - 0.163 * stagger
        + 0.174 * fold
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.041 * step
            - 0.093 * draw
            + 0.12 * thrust
            + 0.139 * sway
            - 0.144 * rise
            + 0.118 * kneel,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        -0.239 * call
        - 0.051 * step
        - 0.319 * draw
        + 0.127 * thrust
        + 0.117 * recovery
        + 0.126 * sway
        - 0.217 * gasp
        + 0.247 * rise
        - 0.281 * close
        + 0.163 * fold,
    ) @ Q(
        X,
        0.026 * hiss
        - 0.116 * call
        + 0.042 * step
        + 0.191 * draw
        - 0.137 * thrust
        - 0.139 * sway
        + 0.117 * gasp
        - 0.176 * rise
        + 0.136 * close
        + 0.219 * fold,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.017 * hiss
            + 0.04 * call
            + 0.039 * step
            + 0.031 * draw
            + 0.044 * thrust
            + 0.046 * sway
            + 0.029 * gasp
            + 0.035 * rise
            + 0.047 * close * (1 + 0.61 * sin(5 * p))
            + 0.071 * fold,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.061 * hiss
            + 0.094 * step
            + 0.201 * draw
            - 0.314 * thrust
            + 0.13 * recovery
            + 0.271 * sway
            - 0.17 * gasp
            + 0.307 * rise
            - 0.268 * close
            + 0.236 * fold,
        ),
    )
    key(
        "Medallion",
        Q(
            Y,
            0.047 * call
            + 0.081 * step
            - 0.176 * draw
            + 0.241 * thrust
            - 0.193 * sway
            + 0.164 * rise
            - 0.171 * close
            + 0.142 * fold,
        ),
    )
    key(
        "Tabs",
        Q(
            X,
            0.027 * hiss
            + 0.069 * step
            + 0.117 * draw
            - 0.061 * thrust
            + 0.211 * sway
            + 0.133 * rise
            - 0.146 * close
            + 0.258 * fold,
        ),
    )
    # The advocate presses his thumb against all three lips throughout
    # the stroke. The opposite hand stamps the plea with the rolled copy.
    hush = (
        world(cage)
        + shift
        + spine
        @ (world(neck) - world(cage) + head @ (world(arms[-1][2]) - world(neck)))
    )
    sweep = (
        Q(
            Z,
            0.079 * step
            + 0.223 * draw
            + 0.227 * sway
            - 0.19 * rise
            + 0.361 * close
            + 0.176 * fold,
        )
        @ Q(
            X,
            0.071 * hiss
            + 0.143 * step
            - 0.397 * draw
            + 0.319 * openfan
            + 1.491 * strike
            + 0.364 * recovery
            - 0.261 * sway
            + 0.194 * gasp
            - 0.279 * rise
            + 0.347 * close
            - 0.131 * fold,
        )
        @ Q(
            Y,
            0.12 * call
            + 0.16 * step
            + 0.58 * draw
            - 0.517 * strike
            - 0.186 * recovery
            + 0.234 * sway
            - 0.413 * rise
            + 0.318 * close
            + 0.117 * kneel,
        )
    )
    carry = (
        world(scroll)
        + shift
        + V(
            (
                0.019 * hiss
                - 0.046 * step
                + 0.214 * draw
                + 0.161 * openfan
                + 0.061 * recovery
                + 0.094 * sway
                - 0.047 * gasp
                + 0.124 * rise
                - 0.196 * close
                + 0.077 * fold,
                0.022 * step
                + 0.11 * draw
                - 0.037 * openfan
                - 0.059 * recovery
                + 0.081 * sway
                - 0.033 * rise
                - 0.103 * close
                + 0.063 * kneel,
                0.029 * call
                + 0.051 * step
                + 0.179 * draw
                + 0.143 * openfan
                - 0.09 * recovery
                + 0.116 * sway
                - 0.077 * gasp
                + 0.318 * rise
                + 0.159 * close
                - 0.112 * fold,
            )
        )
    )
    goal = V((0, -1.42, 1.23)) - sweep @ (world(tip) - world(scroll))
    carry = carry.lerp(goal, strike)
    key("Scroll", sweep, carry - world(scroll))
    fist = carry + sweep @ (world(arms[1][2]) - world(scroll))
    key(
        "Cord",
        sweep.inverted()
        @ Q(
            X,
            0.082 * hiss
            - 0.231 * step
            - 0.187 * draw
            + 0.511 * openfan
            - 0.421 * strike
            + 0.52 * recovery
            + 0.361 * sway
            - 0.128 * gasp
            - 0.171 * rise
            + 0.327 * close
            - 0.231 * fold,
        ),
    )
    key(
        "Seal",
        Q(
            Y,
            0.066 * hiss
            + 0.172 * step
            + 0.291 * draw
            - 0.391 * strike
            + 0.326 * sway
            - 0.249 * rise
            + 0.217 * close
            + 0.143 * fold,
        ),
    )
    key(
        "Ribbon",
        Q(
            X,
            -0.097 * hiss
            + 0.314 * step
            - 0.526 * draw
            + 0.417 * strike
            - 0.34 * recovery
            + 0.392 * sway
            + 0.328 * rise
            - 0.41 * close
            - 0.212 * fold,
        ),
    )
    skirtlift = (
        0.049 * rock + 0.141 * thrust + 0.051 * gasp + 0.221 * kneel + 0.04 * fold
    )
    key(
        "Skirt",
        Q(X, 0.041 * step - 0.179 * thrust + 0.061 * sway - 0.141 * kneel),
        Z * skirtlift,
    )
    key(
        "Train",
        Q(
            X,
            0.037 * step
            - 0.074 * draw
            - 0.171 * thrust
            + 0.034 * recovery
            + 0.039 * sway
            - 0.089 * rise
            - 0.116 * fold,
        ),
        Z * (skirtlift + 0.061 * thrust + 0.073 * fold),
    )
    for s in (-1, 1):
        k = "." + str(s)
        arc = (
            0.039 * hiss
            + 0.116 * call
            + 0.066 * step
            + 0.149 * draw
            + 0.331 * openfan
            - 0.207 * strike
            + 0.113 * recovery
            - 0.216 * sway
            + 0.14 * gasp
            - 0.138 * rise
            + 0.373 * close
            - 0.209 * stagger
            - 0.367 * kneel
            - 0.319 * fold
        )
        key("Fan" + k, Q(Y, s * arc))
        key(
            "Fold" + k,
            Q(Y, s * (0.59 * arc - 0.031 * step + 0.127 * strike - 0.147 * recovery))
            @ Q(
                Z,
                0.041 * hiss
                + 0.036 * step
                + 0.176 * openfan
                - 0.167 * strike
                + 0.211 * sway
                + 0.137 * close
                - 0.217 * fold,
            ),
        )
        key(
            "Hair" + k,
            Q(
                X,
                0.051 * hiss
                + 0.127 * step
                + 0.181 * draw
                - 0.239 * thrust
                + 0.162 * recovery
                + 0.264 * sway
                - 0.19 * gasp
                + 0.137 * rise
                - 0.167 * close
                - 0.31 * fold,
            ),
        )
        key(
            "Panel" + k,
            Q(
                Y,
                s
                * (
                    -0.019 * hiss
                    + 0.033 * step
                    - 0.084 * thrust
                    - 0.037 * draw
                    + 0.043 * sway
                    - 0.047 * rise
                    - 0.091 * fold
                ),
            )
            @ Q(
                X,
                0.048 * step
                - 0.129 * thrust
                + 0.057 * recovery
                + 0.031 * sway
                - 0.077 * fold,
            ),
            Z * (skirtlift + 0.037 * thrust),
        )
        key(
            "Mantle" + k,
            Q(
                Y,
                s
                * (
                    0.031 * hiss
                    + 0.091 * step
                    - 0.131 * draw
                    + 0.21 * thrust
                    + 0.26 * sway
                    - 0.178 * rise
                    + 0.214 * close
                    + 0.196 * kneel
                ),
            ),
        )
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                parent = spine
                target = hush if s < 0 else fist
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                parent = Q()
                target = w + V(
                    (
                        -0.019 * step,
                        0.071 * s * step - 0.109 * thrust * (s > 0),
                        0.084 * max(0, -s * step),
                    )
                )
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
                        0.037 * hiss
                        + 0.119 * step
                        + 0.184 * draw
                        - 0.211 * thrust
                        + 0.131 * recovery
                        + 0.193 * sway
                        - 0.214 * rise
                        + 0.161 * fold,
                    ),
                )
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
