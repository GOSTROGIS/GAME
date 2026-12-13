"""The Lord of the Minute. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the dial, forked tongue and empty robe independently.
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
    "The Lord of the Minute", bpy.data.armatures.new("Usurer of the Unstruck Noon")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new(
    "Sixty creditors", bpy.data.meshes.new("The Lord of the Minute")
)
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1484)
rand = rng.uniform
panel = paint(
    "The Lord of the Minute's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/the_lord_of_the_minute.png",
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
S = 540


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1156 - y) / S))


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
root = (395, 627, -21)
cage = (399, 504, 21)
neck = (402, 319, 117)
dial = (400, 207, -106)
hub = (400, 207, -75)
arms = {
    -1: ((277, 422, 2), (197, 456, -28), (58, 351, 126)),
    1: ((521, 429, 9), (613, 576, -17), (757, 483, 138)),
}
lips = (436, 278, 183)
lick = [
    lips,
    (475, 274, 205),
    (502, 286, 186),
    (517, 312, 154),
    (525, 341, 117),
    (541, 357, 74),
    (561, 348, 31),
    (584, 324, -12),
    (601, 291, -63),
]
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (424, 293, 167), "Head")
joint("Dial", dial, "Root")
joint("Minute", hub, "Dial")
joint("Hour", hub, "Dial")
joint("Halo", (400, 187, -96), "Dial")
joint("Scales", (390, 543, 188), "Spine")
joint("Skirt", root, "Root")
joint("Hood", (364, 313, 73), "Head")
for i in range(len(lick) - 1):
    joint(f"Tongue.{i}", lick[i], "Root", lick[i + 1])
for s in (-1, 1):
    k = "." + str(s)
    joint("Fork" + k, lick[-1], "Root")
    joint("Eye" + k, (405 + s * 23, 257, 169), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Forearm" + k)
    joint("Claws" + k, (arms[s][2][0] - 13, arms[s][2][1] + 38, 186), "Hand" + k)
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Train" + k, root, "Root")
    joint("Pan" + k, (389 + 24 * s, 577, 194), "Scales")
bpy.ops.object.mode_set(mode="OBJECT")
ink = enamel("Noon", (0.004, 0.001, 0.001))
old = enamel("Old bone", (0.337, 0.172, 0.076))
ivory = enamel("Ivory", (0.467, 0.297, 0.184))
crease = enamel("Recess", (0.094, 0.032, 0.016))
skin = enamel("Leathery", (0.219, 0.101, 0.051))
lip = enamel("Russet", (0.108, 0.021, 0.011))
tongue = enamel("Fork", (0.184, 0.029, 0.021), 0, 0.358)
light = enamel("Lustre", (0.427, 0.141, 0.091))
pupil = enamel("Dreaming eye", (0.687, 0.447, 0.283), 0, 0.49, 0.207)
ash = enamel("Unkempt", (0.032, 0.014, 0.009))
part = enamel("Grey", (0.096, 0.058, 0.039))
wine = enamel("Blood velvet", (0.081, 0.003, 0.004))
merlot = enamel("Lining", (0.034, 0.002, 0.003))
trim = enamel("Gilt", (0.286, 0.116, 0.032), 0.48, 0.59)
darkgold = enamel("Embossed brass", (0.192, 0.081, 0.029), 0.53, 0.42)


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


# The empty clock has sixty numbered positions. Each brass creditor
# receives its own skull, recessed eyes, open lips and small square teeth.
b.bone = "Dial"


def radial(a):
    return V((sin(a), -cos(a), 0))


def rim(t, r):
    a = t * tau
    return V(dial) + V(((214 + r) * sin(a), -(183 + r) * cos(a), 0))


def edge(t, v):
    a = tau * v
    return rim(t, 24 * cos(a)) + Z * (8 * sin(a))


grid("The rim", edge, 148, 9, iron)
for j in (-1, 1):
    for h in (0, 1):
        line(
            lambda t: rim(t, j * (21 + 5 * h)) + Z * 6,
            1.86 if h else 2.58,
            trim if h else brass,
            132,
            4,
        )
for i in range(60):
    a = i * tau / 60
    p = rim(i / 60, 0) + Z * 8
    axis = V((cos(a), sin(a), 0))
    down = -radial(a)

    def pt(x, y, d):
        return p + x * axis + y * down + d * Z

    def debtor(t, v):
        u = t * tau
        y, r, h = rows(
            [
                (-15, 0.1, 0.1),
                (-12, 7, 5),
                (-6, 8, 6),
                (0, 7, 5),
                (5, 5.7, 6),
                (10, 5, 5),
                (14, 3, 4),
                (15, 1, 1),
            ],
            v,
        )
        x = r * sin(u)
        relief = (
            1.31 * peak(y, -6, 2)
            - 2.17 * peak(y, -3, 2) * peak(abs(x), 3, 1.46)
            + 2.2 * peak(y, 0.7, 1.84) * peak(x, 0, 1.6)
        )
        return pt(x, y, (h + relief) * cos(u))

    grid("Creditor", debtor, 14, 13, old if i % 5 else ivory)
    for s in (-1, 1):
        line(
            [pt(s * 1.6, -2.6, 5.4), pt(s * 3.3, -3.2, 5.2), pt(s * 5, -3.1, 4.2)],
            (0.89, 1.03),
            ink,
            6,
            4,
        )
        line(
            [pt(s * 1, -4.4, 6), pt(s * 3.1, -5, 6.8), pt(s * 6, -5, 4)],
            (0.92, 0.54),
            ivory,
            6,
            4,
        )
        line([pt(s * 1, 3.8, 6.1), pt(s * 1, 5.9, 6.8)], 0.91, ivory, 4, 4)

    def scream(t, v):
        return pt(
            3.08 * v * sin(t * tau),
            7.3 + (3.67 + 0.48 * sin(i * 2)) * v * cos(t * tau),
            6.12 - 0.79 * v * v,
        )

    grid("Scream", scream, 11, 3, ink)
    line(lambda t: scream(t, 1) + Z * 0.38, 0.89, brass, 13, 4)
    # An echo of the scream on the reverse, visible beneath the black ring.
    orb(rim(i / 60, 1) - Z * 9, 4, 4, 3, brass, 7)
    orb(rim(i / 60, 25) + Z * 7, 2.89, 2.89, 2.89, gold, 6)
    line([rim(i / 60, -18) + Z * 11, rim(i / 60, -24) + Z * 11], 1.46, gold, 5, 4)
b.bone = "Halo"
# Pierced clockwork spokes and counter-rotating hands.
for j in range(8):
    a = tau * j / 8
    p = V(hub) - Z * 26
    q = rim(j / 8, -24) + Z * 4
    tangent = V((cos(a), sin(a), 0))
    if j % 2 == 0:
        line([p, q], (5.11, 1.65), iron, 12, 8)
        for s in (-1, 1):
            line(
                [
                    p,
                    p.lerp(q, 0.32) + tangent * s * 11,
                    p.lerp(q, 0.68) + tangent * s * 4,
                    q + tangent * s * 24,
                ],
                2.27,
                darkgold,
                18,
            )
            line(
                [
                    p.lerp(q, 0.31),
                    p.lerp(q, 0.56) + tangent * s * 12,
                    p.lerp(q, 0.577) + tangent * s * 23,
                    p.lerp(q, 0.493) + tangent * s * 21,
                ],
                1.17,
                gold,
                19,
            )
    else:
        for s in (-1, 1):
            line(
                [
                    q - tangent * s * 31,
                    q - radial(a) * 13,
                    q - radial(a) * 32 + tangent * s * 8,
                    q - radial(a) * 18 + tangent * s * 12,
                ],
                1.54,
                trim,
                22,
            )
for r in (12, 17, 23):
    braid(V(hub), r, r, 3.31, brass, 25)
orb(hub, 14, 14, 13, gold, 15)
for name, a, length in [("Hour", -0.796, 116), ("Minute", 0.636, 155)]:
    b.bone = name
    p = V(hub) + Z * (2 if name == "Hour" else 8)
    d = radial(a)
    side = V((cos(a), sin(a), 0))
    line(
        [p, p + d * length * 0.57, p + d * length],
        lambda t: 0.31 + 5.13 * (1 - t),
        gold,
        14,
        7,
    )
    for j in (-1, 1):
        line(
            [
                p + d * 19,
                p + d * 52 + side * j * 8,
                p + d * 72,
                p + d * 99 + side * j * 8,
                p + d * length,
            ],
            (2.42, 0.58),
            gold,
            22,
        )
        line(
            lambda t: p
            + d * (58 + 14 * cos(tau * t))
            + side * j * (8 + 6 * sin(t * tau)),
            1.44,
            brass,
            13,
        )


# Work in an upright head space, then turn the entire gaunt profile
# toward the high hand on the dial. His neck is long enough to arch over it.
def skull(x, y, d):
    a = 0.407
    z = 0.576
    h = d * cos(a) + y * sin(a)
    return V(
        (
            398 + x * cos(z) + h * sin(z),
            286 + y * cos(a) - d * sin(a),
            124 + h * cos(z) - x * sin(z),
        )
    )


b.bone = "Head"


def relief(x, y):
    u = abs(x)
    plane = 9 * peak(u, 29, 14) * peak(y, -4, 7) - 7 * peak(u, 31, 10) * peak(y, 10, 11)
    brow = 11 * peak(u, 19, 14) * peak(y, -28 - 0.217 * u, 6)
    eyes = -12 * peak(u, 21, 12) * peak(y, -18, 6) + 2.18 * sin(1.46 * y) * peak(
        y, -13, 6
    )
    frown = 3 * cos(1.16 * x) * peak(y, -29, 11) * peak(u, 1, 12)
    cheek = 2.87 * sin(0.847 * u + 0.263 * y) * peak(y, 17, 19) * peak(u, 29, 9)
    crease = (
        2.88 * cos(1.13 * (u - 0.41 * y)) * peak(u - 0.41 * y, 15, 6) * peak(y, 12, 15)
    )
    folds = 1.35 * cos(0.969 * y + 0.008 * x * x) * peak(y, -45, 11) * peak(x, 0, 30)
    chin = 2.19 * cos(0.521 * x) * peak(y, 42, 4) * peak(u, 6, 13)
    return plane + brow + eyes + frown + cheek + crease + folds + chin


def visage(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (-72, -6, 0.01, 0.01),
            (-68, -3, 23, 29),
            (-55, 1, 43, 51),
            (-39, 0, 54, 62),
            (-23, 0, 56, 64),
            (-8, 3, 54, 61),
            (7, 4, 49, 61),
            (21, 9, 47, 56),
            (34, 19, 39, 57),
            (44, 32, 29, 47),
            (48, 39, 21, 44),
            (52, 36, 14, 29),
            (55, 35, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    d += h * cos(a) + max(0, cos(a)) ** 0.44 * relief(x, y)
    if cos(a) > 0.13 and 2 < y < 37:
        d -= 23 * peak(x, 0, 18) * peak(y, 21, 12)
    return skull(x, y, d)


pallor = enamel("Waxen", (0.297, 0.154, 0.094), 0, 0.759)
grid("The lender", visage, 123, 101, pallor)
# Hooked nose with visible nostrils to match the upturned profile.
path = curve([skull(0, -32, 56), skull(0, -15, 66), skull(0, -2, 81), skull(0, 2, 73)])
line(path, lambda t: 4.9 + 2.81 * sin(pi * t) ** 0.79, pallor, 24, 14)
for s in (-1, 1):
    line(
        [skull(4 * s, -8, 69), skull(9 * s, -3, 72), skull(12 * s, 1, 67)],
        (4.53, 3.22),
        skin,
        12,
    )
    orb(skull(8 * s, 1, 73), 3.32, 2.18, 2.73, crease, 9)

    def orbit(t, v):
        u = 2 * t - 1
        return skull(
            s * (21 + 11 * u),
            -18 - 2 * u + (v - 0.5) * 8.16 * sin(t * pi) ** 0.71,
            55 - 6 * u - 4 * u * u,
        )

    grid("Bleared eye", orbit, 23, 9, ivory)
    b.bone = "Eye." + str(s)
    orb(skull(21 * s, -18, 55), 3.66, 3.21, 3.04, pupil, 14)
    b.bone = "Head"
    for j in (0, 1):

        def lid(t, v):
            return orbit(t, j) + V(
                (0, (2 * j - 1) * v * 7, 1.93 - 3 * v + 1.77 * sin(pi * v))
            )

        grid("Fold", lid, 21, 9, skin)
        line(lambda t: lid(t, 0), lambda t: 1.2 * sin(pi * t) ** 0.51, crease, 23)
    for i in range(15):
        u = i / 15
        p = skull((11 + 21 * u) * s, -28 - 3 * cos(pi * u), 72 - 19 * u)
        line([p, p - D * 4 + X * s * 2, p - D * 5 + X * s * 7], (0.83, 0.16), ash, 8)

    def ear(t, v):
        return skull(
            s * (42 + 41 * t),
            3 + 7 * t + 34 * (v - 0.5) * sin(pi * t),
            12 - 27 * t + 13 * cos(tau * v) * sin(pi * t),
        )

    grid("Ear", ear, 24, 11, skin)
    for j in (0, 0.639, 1):
        line(lambda t: ear(t, j), lambda t: 2.51 * sin(pi * t), skin, 16)


# Hollow scream. The tongue runs between two arcs of separated teeth.
def openmouth(t, v):
    u = 2 * t - 1
    return skull(
        19.4 * u,
        18 + 3 * u + (v - 0.5) * 26.2 * sin(t * pi) ** 0.579,
        71 - 11 * u * u + 7 * v,
    )


grid("Cavern", openmouth, 31, 9, ink)
for j in (0, 1):
    b.bone = "Jaw" if j else "Head"
    for i in range(9):
        p = openmouth((i + 0.45) / 9, 0.15 + 0.718 * j) + Z * 2
        orb(p, 2.06, 2.54, 2.2, ivory, 8)
    for k in range(3):
        line(
            lambda t: openmouth(t, j)
            + D * (2 * j - 1) * (1.2 + 2.73 * k)
            + Z * (2.63 - 1.42 * k),
            lambda t: 2.47 * sin(pi * t) ** 0.63,
            lip if not k else skin,
            24,
        )
b.bone = "Spine"


def throat(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (404, 271, 92, 43, 47),
            (420, 302, 123, 47, 49),
            (411, 337, 112, 33, 41),
            (397, 375, 88, 37, 44),
            (391, 418, 78, 56, 53),
            (391, 468, 34, 73, 61),
            (394, 497, 14, 55, 31),
        ],
        v,
    )
    w = 4 * cos(a * 9 + 4 * v) + 2 * cos(19 * a + 11 * v)
    return V((x + (r + w) * sin(a), y, d + (h + w) * cos(a)))


grid(
    "Throat",
    throat,
    44,
    29,
    panel,
    lambda t, v: (401 + 19 * sin(tau * t), 311 + 112 * v),
)
for s in (-1, 1):
    for j in range(5):
        line(
            lambda t: throat(
                (0.051 + 0.026 * j + 0.107 * (1 - t)) * s, 0.188 + 0.599 * t
            ),
            lambda t: 3.61 * sin(pi * t) ** 0.6,
            skin if j % 2 else ivory,
            17,
        )
# Eight links run through a single continuous tongue. The tips at
# the end can open to span two separate mouths on the rim.
b.bone = "Tongue.0"
orb(V(lips) - X * 2 + Z * 1.3, 9.3, 8.12, 8.89, tongue, 21)
path = curve(lick)


def radius(t, v):
    return (8.41 - 4.73 * t) * (
        1 + 0.109 * cos(2 * tau * v) + 0.077 * sin(t * 17 + v * tau * 4)
    )


def slick(t, v):
    tangent = (path(min(1, t + 0.0001)) - path(max(0, t - 0.0001))).normalized()
    side = tangent.cross(D)
    if side.length < 0.001:
        side = X
    side.normalize()
    if side.dot(Z) < 0:
        side = -side
    other = side.cross(tangent)
    return path(t) + radius(t, v) * (side * cos(tau * v) + other * sin(tau * v))


grid("Tongue", slick, 83, 16, tongue)
for i in (0, 1):
    line(lambda t: slick(t, 0.076 + 0.029 * i), (0.78, 0.24), light, 54, 4)
for s in (-1, 1):
    b.bone = "Fork." + str(s)
    p = V(lick[-1])
    q = p + V((8 + 9 * s, -23 + 9 * s, -28))
    line([p + Z * 3, p + X * 6 * s - Z * 11 - D * 9, q], (3.41, 0.079), tongue, 15, 8)
# Split cowl frames the exposed ear. Its embroidered edge continues
# down the front of the empty robe.
b.bone = "Hood"


def cowl(t, v):
    a = 0.973 + (tau - 1.946) * t
    y, d, w, h = rows(
        [
            (219, 94, 13, 27),
            (226, 92, 54, 64),
            (254, 84, 73, 91),
            (311, 69, 78, 97),
            (354, 49, 93, 105),
            (391, 21, 131, 145),
            (448, -5, 181, 167),
        ],
        v,
    )
    f = 6 * cos(11 * a + v * 9) + 3 * sin(23 * a + v * 4)
    return V(
        (386 + (w + f) * sin(a), y + 6 * cos(6 * a + v * 11), d + (h + f) * cos(a))
    )


grid(
    "Hood",
    cowl,
    61,
    41,
    panel,
    lambda t, v: (331 + 13 * sin(tau * 7 * t), 294 + 54 * v),
)
orb((386, 263, 97), 51, 42, 61, wine, 16)
for s in (-1, 1):
    j = (s + 1) / 2
    for u in (0.004, 0.034, 0.067):
        line(lambda t: cowl(abs(j - u), t), 2.44, gold if u == 0.004 else trim, 29)
    for i in range(17):
        line(
            lambda t: cowl(
                abs(j - (0.036 + 0.019 * sin(tau * t))),
                (i + 0.5 + 0.49 * cos(tau * t)) / 17,
            ),
            1.43,
            trim,
            11,
            4,
        )
    for i in range(26):
        p = V((388 + rand(42, 59) * s, rand(242, 299), rand(79, 113)))
        q = V((385 + rand(45, 96) * s, rand(363, 478), rand(96, 149)))
        path = curve([p, p + D * 47 + X * 11 * s, q - D * 30 - X * 11 * s, q])
        line(
            lambda t: path(t) + X * 3 * sin(17 * t + i),
            (rand(3, 8), 0.18),
            ash if i % 3 else part,
            14,
            5,
        )
# The robe has no legs inside. Its opening becomes a pierced shell
# below the sash with two loose, asymmetrical trains.
b.bone = "Spine"


def silk(t, v):
    a = tau * t
    y, d, w, h = rows(
        [
            (352, 47, 54, 41),
            (383, 28, 123, 71),
            (414, 4, 162, 88),
            (471, -11, 136, 93),
            (539, -20, 111, 107),
            (601, -33, 116, 118),
            (666, -49, 137, 127),
        ],
        v,
    )
    f = 9 * cos(13 * a + v * 7) + 4 * sin(a * 29 - v * 11)
    return V(
        (396 + (w + f) * sin(a), y + 7 * sin(a * 7 + v * 12), d + (h + f) * cos(a))
    )


grid(
    "Chasuble",
    silk,
    71,
    41,
    panel,
    lambda t, v: (419 + 18 * sin(7 * t * tau), 449 + 188 * v),
)
for i in range(5):
    line(
        lambda t: silk(t, 0.863 + 0.023 * i + 0.033 * cos(t * tau * 3)),
        4.29,
        trim if i % 4 == 0 else wine,
        51,
    )
for i in range(4):
    p = curve(
        [
            (286, 396, 89),
            (333, 469 + i * 44, 133),
            (394, 501 + i * 67, 174),
            (461, 476 + i * 49, 142),
            (501, 419, 84),
        ]
    )
    line(p, 2.14, brass, 33)
    for j in range(27):
        q = p((j + 0.34) / 27)
        orb(q, 5.1, 6, 5.1, coal if j % 7 else gold, 8)
b.bone = "Scales"
line([(390, 518, 163), (385, 569, 196), (387, 625, 207)], (3.26, 4.51), gold, 17)
line([(361, 579, 194), (387, 571, 194), (410, 578, 194)], 2.09, gold, 17)
orb((387, 570, 194), 6, 6, 6, gold)
orb((388, 624, 207), 13, 5, 9, brass)
for s in (-1, 1):
    b.bone = "Pan." + str(s)
    p = V((389 + 24 * s, 577, 194))
    for i in range(3):
        a = i * tau / 3
        line([p, p + D * 37 + V((13 * sin(a), 0, 13 * cos(a)))], 0.91, gold, 6)
    profile(
        "Pan",
        [
            (p.x, p.y + y, p.z, w, w)
            for y, w in [(44, 0), (42, 8), (37, 14), (36, 14), (39, 9), (42, 0)]
        ],
        brass,
        n=13,
    )
b.bone = "Skirt"


def hem(t, v):
    a = tau * t
    y, d, w, h = rows(
        [
            (572, -27, 107, 104),
            (644, -48, 154, 152),
            (705, -59, 172, 173),
            (804, -66, 191, 186),
            (898, -86, 196, 193),
            (953, -106, 221, 216),
        ],
        v,
    )
    f = 13 * cos(13 * a - 7 * v) + 7 * sin(27 * a + 3 * v)
    rag = v**2 * (
        -156 * peak(abs(sin(a)), 0, 0.67) * max(0, cos(a))
        + 41 * cos(7 * a)
        + 21 * sin(31 * a)
        + 9 * cos(63 * a)
    )
    return V((396 + (w + f) * sin(a) - 49 * v, y + rag, d + (h + f) * cos(a)))


for j in range(2):

    def point(t, v):
        a = tau * t
        return hem(t, v) + V((-8 * j * sin(a), -5 * j, -8 * j * cos(a)))

    if j:
        grid("Inside", point, 86, 26, merlot)
    else:
        grid(
            "Outside",
            point,
            127,
            39,
            panel,
            lambda t, v: (375 + 42 * sin(11 * t * tau), 659 + 103 * v),
        )
for i in range(64):
    t = (i + 0.22) / 64
    p = hem(t, 0.919)
    q = hem(t, 1)
    line(
        [p, q + X * 6, q + V((rand(-21, 21), rand(12, 61), rand(-16, 16)))],
        (11, 0.21),
        wine if i % 3 else merlot,
        9,
        5,
    )


# Rich stole ends open outward around the empty center. Tiny piles
# of embossed coins sit inside medallions along the gold borders.
def bind(panelpoint, t0=0, t1=1):
    for v in (0.018, 0.061, 0.947, 0.985):
        line(lambda t: panelpoint(t0 + (t1 - t0) * t, v), 2.06, trim, 44)
    for j in range(18):

        def leaf(u):
            return panelpoint(
                t0 + (t1 - t0) * (j + 0.49 + 0.447 * cos(tau * u)) / 18,
                0.5 + 0.316 * sin(tau * u * 2),
            )

        line(leaf, 1.27, gold, 15, 4)
    for j in range(3):
        p = panelpoint(t0 + (t1 - t0) * (0.234 + 0.31 * j), 0.5)
        braid(p + Z * 3, 12, 15, 1.3, darkgold, 14)
        for h in range(3):
            orb(p + Z * 5 - D * (h * 3 - 3), 7, 1.9, 2.39, trim, 7)


for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Train" + k
    path = curve(
        [
            (397 + s * 77, 358, 116),
            (397 + s * 92, 457, 103),
            (390 + s * 97, 566, 89),
            (379 + s * 111, 656, 147),
            (339 + s * 143, 757, 192),
            (329 + s * 126, 883 if s > 0 else 929, 214),
        ]
    )

    def stole(t, v):
        u = 2 * v - 1
        return path(t) + V(
            (
                u * (26 + 13 * t),
                16 * sin(17 * t + 2 * v),
                11 * sin(pi * v) + 13 * sin(19 * t + v * 6) + 9 * t,
            )
        )

    grid("Stole", stole, 58, 19, panel, lambda t, v: (249 + 46 * v, 632 + 124 * t))
    bind(stole)
    for j in range(11):
        p = stole(0.961, j / 11)
        q = stole(1, j / 11)
        line([p, q + X * 4, q + D * rand(12, 57)], (6.14, 0.08), wine, 8, 4)
# Distinct counterposed arms. Split bell sleeves conceal the forearm
# at the elbow and drop behind each long-fingered hand.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    upper = baton(
        curve([a.lerp(e, -0.261), a, a.lerp(e, 0.537) - D * 16, e]),
        lambda t, v: 57 + 21 * sin(pi * t) + 11 * sin(tau * v * 9 + 7 * t),
        lambda t, v: (208 + 24 * sin(tau * v), 404 + 71 * t),
        31,
        24,
    )
    for j in range(3):
        line(
            lambda t: upper(0.393 + 0.062 * j + 0.026 * cos(tau * t), t), 2.21, trim, 27
        )
    b.bone = "Forearm" + k
    lower = baton(
        curve([e, e.lerp(w, 0.416) - D * 7, w]),
        lambda t, v: 41 - 22 * t + 4 * cos(v * 7 * tau + 3 * t),
        lambda t, v: (696 + 7 * sin(v * tau), 538 - 26 * t),
        26,
        16,
    )
    for i in range(6):
        line(lambda t: lower(t, 0.166 * i + 0.021 * sin(t * 11)), 1.48, skin, 14)
    b.bone = "Sleeve" + k

    def sleeve(t, v):
        a0 = t * tau
        r = 74 + 22 * v + 13 * cos(9 * a0 + v * 8)
        drop = 272 + 91 * sin(3 * a0) + 23 * cos(19 * a0)
        return e + V(
            (
                r * sin(a0) - 13 * s + 38 * s * v,
                -84 + v * (add + drop),
                r * cos(a0) + 69 * v,
            )
        )

    add = 75 if s < 0 else -11
    grid(
        "Rags",
        sleeve,
        59,
        21,
        panel,
        lambda t, v: (194 + 19 * sin(tau * t), 404 + 133 * v),
    )

    def band(t, v):
        return sleeve(t * 0.723, 0.126 + 0.192 * v) + V(
            (6 * sin(t * 4.54), 0, 6 * cos(t * 4.54))
        )

    grid("Gilt sleeve", band, 36, 8, panel, lambda t, v: (144 + 14 * v, 363 + 77 * t))
    bind(band)
    for j in range(27):
        p = sleeve(j / 27, 0.907)
        q = sleeve(j / 27, 1)
        line(
            [p, q - X * 5, q + D * rand(11, 59)],
            (8, 0.21),
            wine if j % 3 else merlot,
            8,
        )
    b.bone = "Hand" + k
    orb(w, 20, 21, 21, skin, 16)
    m = V((57, 415, 184)) if s < 0 else V((710, 454, 207))
    palm = curve([w.lerp(m, -0.23), w, m, m + D * 11 - X * 13])
    baton(
        palm,
        lambda t, v: (21 + 4 * cos(tau * 6 * v) + 4 * t)
        * (1 - t**7)
        * (1 - (1 - t) ** 8),
        lambda t, v: (59 + 13 * sin(tau * v), 358 + 52 * t),
        21,
        19,
    )
    b.bone = "Claws" + k
    for j in range(5):
        u = j - 2
        if s < 0:
            p = m + V((u * 12, -8 * abs(u), 9 * sin(u)))
            h = V((83 + 32 * u, 464 - 18 * abs(u), 211 - 6 * u))
            q = h + V((14 * u, 39 + 7 * cos(u), -11))
            tip = q + V((21 + 7 * u, 29, -28))
            if j == 4:
                p = m + X * 17 - D * 17
                h = V((132, 428, 196))
                q = h + X * 31 + D * 26
                tip = q + X * 17 + D * 38
        else:
            p = m + V((-14 * u, 12 * u, 8 * sin(u)))
            h = V((675 - 21 * u, 426 + 23 * u, 221))
            q = h + V((-47, 11 + 13 * u, -4))
            tip = q + V((-23, 22, -22))
            if j == 0:
                p = m + X * 18 - D * 17
                h = V((732, 393, 187))
                q = h - D * 32 - X * 29
                tip = q - X * 46 + D * 8
        path = curve([w.lerp(p, 0.42), p, h, q])
        baton(
            path,
            lambda t, v: 8.7 - 4.23 * t + 1.4 * cos(6 * pi * t),
            lambda t, v: (68 + 11 * sin(v * tau), 401 + 31 * t),
            22,
            9,
        )
        line([w + Z * 13, p + Z * 9, h + Z * 6], (2.39, 0.81), ivory, 13)
        for point in (p, h, q):
            orb(point, 6.56, 7.41, 6.24, skin, 8)
        line([q, q.lerp(tip, 0.427) + Z * 7 - D * 5, tip], (6.17, 0.08), old, 13)
finish(body, rig, None)
groups = body.vertex_groups
groups.new(name="Root")
for i in range(1, len(lick) - 1):
    groups.new(name=f"Tongue.{i}")
centers = list(map(world, lick))
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1156 - v.co.z * S
    if label == "Tongue.0":
        # A soft change of weights across each turn avoids pinching when
        # the tongue reverses from the rim to the fighting plane.
        nearest = None
        for i, (a, z) in enumerate(zip(centers, centers[1:])):
            u = z - a
            delta = v.co - a
            h = max(0, min(1, delta.dot(u) / u.length_squared))
            dist = (delta - u * h).length
            if not nearest or dist < nearest[0]:
                nearest = (dist, i + h)
        f = max(0, min(len(lick) - 2.00001, nearest[1] - 0.5))
        i = int(f)
        groups[label].add([v.index], 0, "REPLACE")
        label = f"Tongue.{i}"
        other = f"Tongue.{i+1}"
        t = f - i
    elif label in ("Skirt", "Train.-1", "Train.1"):
        other = "Root"
        t = (714 - y) / 131
    elif label == "Spine":
        other = "Root"
        t = (y - 479) / 174
    elif label == "Head" and 278 < y < 357 and v.co.y < -0.254:
        other = "Jaw"
        t = (y - 287) / 17
    elif label.startswith("Claws."):
        w = world(arms[1 if label.endswith(".1") else -1][-1])
        other = label.replace("Claws", "Hand")
        t = (0.173 - (v.co - w).length) / 0.069
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=111, Move=60, Attack=98, Hit=24, Victory=103, Yield=78)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    rise = sin(p) * float(name in ("Idle", "Move"))
    tick = beat("Idle", 0.096, 0.284, 0.649, 0.911)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    wind = act(0, 22, 24, 42)
    point = act(16, 41, 41, 54)
    strike = act(39, 57, 57, 72)
    lash = act(44, 57, 57, 69)
    clear = act(57, 72, 74, 97)
    flinch = beat("Hit", 0, 0.254, 0.291, 0.711)
    shake = beat("Hit", 0.229, 0.518, 0.557, 0.989)
    count = beat("Victory", 0, 0.237, 0.386, 0.571)
    crown = beat("Victory", 0.303, 0.571, 0.739, 0.994)
    trip = beat("Yield", 0, 0.157, 0.183, 0.411)
    sink = beat("Yield", 0.134, 0.689)
    bow = beat("Yield", 0.454, 0.93)
    shift = V(
        (
            0.026 * rise
            - 0.049 * step
            + 0.047 * wind
            - 0.069 * point
            - 0.026 * strike
            + 0.049 * flinch
            - 0.033 * count
            + 0.069 * crown
            + 0.041 * trip
            + 0.079 * bow,
            0.021 * rise
            + 0.021 * rock
            + 0.038 * wind
            + 0.064 * point
            - 0.094 * strike
            - 0.022 * clear
            + 0.091 * flinch
            - 0.067 * count
            + 0.053 * crown
            + 0.034 * trip
            - 0.058 * sink,
            0.039 * rise
            + 0.048 * step
            + 0.036 * rock
            + 0.043 * wind
            + 0.061 * point
            - 0.024 * strike
            + 0.046 * clear
            + 0.032 * flinch
            + 0.031 * count
            + 0.129 * crown
            - 0.076 * sink
            - 0.071 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.043 * rise
        - 0.067 * tick
        + 0.118 * step
        + 0.131 * wind
        - 0.163 * point
        + 0.304 * strike
        + 0.081 * clear
        - 0.186 * flinch
        + 0.127 * shake
        + 0.133 * count
        - 0.097 * crown
        - 0.121 * trip
        + 0.241 * sink
        + 0.233 * bow
    )
    twist = (
        0.091 * tick
        + 0.157 * step
        - 0.198 * wind
        + 0.179 * point
        - 0.201 * strike
        + 0.077 * clear
        + 0.18 * flinch
        - 0.256 * count
        + 0.297 * crown
        + 0.183 * trip
        - 0.213 * bow
    )
    spine = (
        Q(Z, twist)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.067 * rise
            - 0.101 * wind
            + 0.069 * point
            + 0.163 * flinch
            - 0.131 * count
            + 0.108 * bow,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        0.103 * rise
        + 0.203 * tick
        - 0.097 * step
        + 0.115 * wind
        - 0.167 * point
        - 0.289 * strike
        + 0.191 * clear
        - 0.091 * flinch
        + 0.216 * count
        - 0.166 * crown
        + 0.151 * bow,
    ) @ Q(
        X,
        0.031 * rise
        - 0.066 * tick
        - 0.091 * wind
        - 0.167 * point
        + 0.163 * strike
        - 0.109 * flinch
        + 0.141 * count
        - 0.139 * crown
        + 0.121 * bow,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.047 * rise
            + 0.083 * tick
            + 0.061 * wind
            + 0.131 * point
            + 0.173 * strike
            + 0.109 * flinch
            + 0.102 * count
            + 0.076 * crown * (1 + cos(p * 4))
            + 0.085 * sink,
        ),
    )
    key("Hood", Q(Z, -0.31 * twist) @ Q(X, -0.39 * pitch - 0.162 * bow))
    key(
        "Scales",
        Q(
            X,
            -0.71 * pitch
            + 0.127 * step
            - 0.256 * strike
            + 0.117 * clear
            - 0.139 * count
            + 0.097 * crown,
        )
        @ Q(Y, 0.068 * rise + 0.087 * wind + 0.166 * flinch),
    )
    dialturn = Q(
        Y,
        0.023 * rise
        + 0.064 * step
        - 0.093 * wind
        + 0.132 * point
        - 0.174 * strike
        + 0.096 * clear
        + 0.177 * flinch
        - 0.149 * count
        + 0.143 * crown
        - 0.271 * bow,
    ) @ Q(Z, 0.46 * twist)
    key(
        "Dial",
        dialturn,
        Z
        * (
            0.016 * rise
            - 0.031 * wind
            + 0.049 * point
            - 0.117 * strike
            + 0.064 * flinch
            + 0.093 * crown
            - 0.103 * bow
        ),
    )
    key(
        "Minute",
        Q(
            Y,
            0.097 * rise
            + 0.318 * tick
            + 0.412 * step
            - 0.793 * wind
            + 2.395 * point
            + 4.746 * strike
            + 5.626 * clear
            + 0.819 * flinch
            - 0.628 * shake
            + 2.19 * count
            + 4.53 * crown
            - 1.98 * sink,
        ),
    )
    key(
        "Hour",
        Q(
            Y,
            -0.043 * rise
            + 0.074 * tick
            - 0.11 * step
            + 0.638 * wind
            - 0.874 * point
            + 0.662 * strike
            - 0.256 * clear
            - 0.498 * flinch
            + 0.461 * count
            + 1.74 * crown
            - 0.614 * sink,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.018 * rise
            + 0.041 * step
            - 0.049 * wind
            + 0.067 * point
            - 0.072 * strike
            + 0.091 * flinch
            - 0.069 * bow,
        ),
    )
    key(
        "Skirt",
        Q(
            X,
            0.073 * rise
            - 0.063 * step
            + 0.119 * wind
            - 0.173 * point
            + 0.077 * strike
            - 0.116 * flinch
            + 0.206 * count
            - 0.291 * bow,
        )
        @ Q(Y, -0.061 * step + 0.093 * wind - 0.079 * flinch + 0.071 * crown),
        Z * (0.038 * step**2 + 0.081 * sink + 0.166 * bow),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Eye" + k,
            Q(
                Z,
                0.179 * tick
                + 0.139 * point
                - 0.137 * strike
                + 0.109 * flinch
                + 0.214 * count,
            ),
        )
        key(
            "Pan" + k,
            Q(
                X,
                0.11 * rise
                + 0.171 * step
                + 0.141 * wind
                - 0.318 * strike
                + 0.217 * flinch
                - 0.161 * crown
                + 0.183 * bow,
            ),
        )
        key(
            "Train" + k,
            Q(
                X,
                s * (0.077 * rise + 0.173 * step)
                - 0.176 * point
                + 0.101 * strike
                + 0.217 * flinch
                - 0.11 * count
                - 0.209 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.057 * rise
                    + 0.139 * wind
                    + 0.168 * strike
                    + 0.112 * crown
                    + 0.091 * sink
                ),
            ),
        )
        upper = Q(
            Y,
            s
            * (
                0.063 * rise
                - 0.121 * step
                - 0.099 * wind
                - 0.41 * point
                + 0.148 * strike
                + 0.19 * clear
                - 0.153 * flinch
                - 0.291 * count
                - 0.48 * crown
                + 0.471 * sink
            ),
        ) @ Q(
            Z,
            s
            * (
                0.023 * rise
                + 0.101 * step
                - 0.264 * wind
                + 0.143 * point
                - 0.486 * strike
                - 0.224 * clear
                + 0.364 * flinch
                - 0.271 * count
                + 0.124 * crown
                - 0.347 * bow
            ),
        )
        elbow = Q(
            X,
            0.064 * rise
            + 0.133 * step
            - 0.216 * wind
            - 0.128 * point
            + 0.381 * strike
            - 0.168 * clear
            - 0.32 * flinch
            + 0.186 * count
            - 0.224 * crown
            + 0.371 * sink,
        )
        key("Arm" + k, upper)
        key("Forearm" + k, elbow)
        key(
            "Sleeve" + k,
            (spine @ upper @ elbow).inverted()
            @ Q(
                X,
                0.193 * step
                - 0.218 * wind
                + 0.238 * point
                - 0.258 * strike
                + 0.281 * clear
                - 0.21 * flinch
                + 0.189 * count
                - 0.218 * crown
                - 0.36 * bow,
            ),
            Z * 0.079 * bow,
        )
        key(
            "Hand" + k,
            Q(
                Z,
                s
                * (
                    0.137 * rise
                    + 0.178 * tick
                    - 0.291 * wind
                    + 0.497 * point
                    - 0.298 * strike
                    + 0.268 * flinch
                    - 0.377 * count
                    + 0.389 * crown
                    - 0.51 * sink
                ),
            ),
        )
        key(
            "Claws" + k,
            Q(
                X,
                0.074 * rise
                + 0.12 * step
                - 0.193 * wind
                + 0.39 * point
                - 0.181 * strike
                + 0.243 * flinch
                - 0.37 * count
                + 0.186 * crown
                + 0.413 * bow,
            ),
        )
    # The fork flickers across three successive mouths before the lash.
    # Each link stretches only along its own axis. The base never leaves
    # the lips, even while the head and the dial turn in opposite directions.
    mouth = world(cage) + spine @ (
        world(neck) - world(cage) + head @ (world(lips) - world(neck))
    )
    tip = centers[-1]
    mount = Z * (
        0.016 * rise
        - 0.031 * wind
        + 0.049 * point
        - 0.117 * strike
        + 0.064 * flinch
        + 0.093 * crown
        - 0.103 * bow
    )
    stroke = (
        0.137 * rise
        + 0.327 * tick
        + 0.239 * step
        - 0.307 * wind
        + 0.517 * point
        + 0.174 * clear
        + 0.167 * flinch
        + 0.223 * count
        - 0.611 * crown
    )
    touch = world(dial) + dialturn @ (Q(Y, stroke) @ (tip - world(dial))) + mount
    target = V((0, -1.47, 1.07)) - shift
    nodes = []
    for i, a in enumerate(centers):
        u = i / (len(centers) - 1)
        base = a + (mouth - centers[0]) * (1 - u) + (touch - tip) * u
        base += sin(pi * u) * V(
            (
                0.061 * step - 0.058 * wind - 0.114 * point + 0.067 * clear,
                0.039 * rise + 0.081 * point - 0.052 * crown,
                0.064 * rise
                - 0.11 * wind
                + 0.097 * point
                - 0.084 * clear
                + 0.077 * shake,
            )
        )
        thrust = mouth.lerp(target, u) + sin(pi * u) * V(
            (0.056 * sin(6 * u), -0.051, 0.111 - 0.056 * cos(pi * u))
        )
        nodes.append(base.lerp(thrust, lash))
    for i in range(len(nodes) - 1):
        label = f"Tongue.{i}"
        start = centers[i]
        rest = centers[i + 1] - start
        direction = nodes[i + 1] - nodes[i]
        rotation = rest.rotation_difference(direction)
        key(label, rotation, nodes[i] - start)
        joint = rig.pose.bones[label]
        joint.scale = (1, direction.length / rest.length, 1)
        joint.keyframe_insert("scale", frame=f)
    for s in (-1, 1):
        key(
            "Fork." + str(s),
            rotation
            @ Q(
                Y,
                s
                * (
                    0.189 * rise
                    + 0.219 * step
                    + 0.331 * wind
                    - 0.131 * point
                    - 0.351 * lash
                    + 0.22 * flinch
                    + 0.241 * crown
                ),
            ),
            nodes[-1] - tip,
        )


bake(rig, counts.values(), pose)
