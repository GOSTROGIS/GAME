"""Zaroth the Gardener. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the quenched halo, tendrils and open flower independently.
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
    "Zaroth the Gardener", bpy.data.armatures.new("Vicar of the Inverted Crown")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The Orchard", bpy.data.meshes.new("Zaroth the Gardener"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1516)
rand = rng.uniform
panel = paint(
    "Zaroth the Gardener's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/zaroth_the_gardener.png",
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
S = 546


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
        n = max(3, round(n * 0.79))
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
root = (400, 622, -24)
cage = (405, 431, 9)
neck = (405, 245, 74)
bloom = (405, 215, 194)
seed = (408, 548, 342)
circle = (408, 366, 342)
arms = {
    -1: ((243, 334, 12), (152, 498, 126), (284, 534, 294)),
    1: ((559, 335, 11), (627, 486, 136), (523, 527, 294)),
}
legs = {
    -1: ((311, 619, 19), (298, 826, 88), (303, 1106, 49)),
    1: ((482, 624, -23), (495, 825, 62), (475, 1102, 18)),
}
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Tongue", bloom, "Head")
joint("TongueTip", (405, 256, 221), "Tongue")
joint("HaloSeed", seed)
joint("Rootball", seed, "HaloSeed")
joint("Ring", circle, "HaloSeed")
joint("Skirt", root, "Root")
joint("Pouch", (288, 617, 147), "Root")
joint("Vial", (470, 630, 156), "Root")
joint("Herbs", (501, 643, 152), "Root")
for j in range(5):
    joint("Petal." + str(j), bloom, "Head")
    joint("Tendril." + str(j), seed, "HaloSeed")
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "HaloSeed")
    joint("Sleeve" + k, arms[s][2], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Train" + k, root, "Root")
    joint("Bough" + k, (404 + s * 49, 126, 137), "Head")
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Pits", (0.003, 0.002, 0.002))
hair = enamel("Dirty black", (0.024, 0.011, 0.007))
goldhair = enamel("Tarnished", (0.106, 0.051, 0.022))
skin = enamel("Dry bark", (0.263, 0.14, 0.083))
clot = enamel("Old growth", (0.096, 0.036, 0.017))
tooth = enamel("Thorn", (0.313, 0.172, 0.078))
fire = enamel("Pits of Tophet", (0.561, 0.217, 0.024), light=0.637)
soot = enamel("Black iron", (0.041, 0.033, 0.027), 0.68, 0.47)
red = enamel("Wood lily", (0.187, 0.038, 0.021))
rose = enamel("Lip", (0.301, 0.073, 0.047), 0, 0.38)
rope = enamel("Root", (0.146, 0.072, 0.033))
felt = enamel("Unopened bud", (0.077, 0.043, 0.011))
charcoal = enamel("Below the earth", (0.021, 0.012, 0.006))


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


# Fix the five points of the calyx to the bottom of a hunched skull.
# The nose tapers to a beak that overlaps its cavity.
b.bone = "Spine"
baton(
    curve([(403, 323, 0), (404, 265, 54), (405, 191, 126)]),
    lambda t, v: 51 + 9 * cos(tau * v * 5 + 2 * t),
    lambda t, v: (406 + 9 * sin(tau * v), 158 - 21 * t),
    19,
    28,
)
b.bone = "Head"


def scowl(x, y):
    u = abs(x - 405)
    temples = -7 * peak(u, 31, 7) * peak(y, 171, 21)
    forehead = 2.68 * sin(y * 0.83 + 0.152 * u) * peak(y, 154, 9)
    brow = 13 * peak(y, 173 - 0.384 * u, 7) * peak(u, 15, 12)
    furrow = 4.87 * cos(0.814 * u) * peak(u, 3, 7) * peak(y, 171, 11)
    eyes = -11 * peak(u, 16, 8) * peak(y, 179, 6)
    orbit = 2.61 * sin(y * 1.61 + 0.83 * u) * peak(y, 186, 5) * peak(u, 16, 9)
    nose = 16 * peak(u, 0, 6) * peak(y, 201, 11)
    return temples + forehead + brow + furrow + eyes + orbit + nose


def visage(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (72, 89, 0.1, 0.1),
            (78, 106, 28, 31),
            (106, 113, 53, 57),
            (131, 119, 56, 66),
            (146, 132, 48, 59),
            (168, 147, 39, 49),
            (187, 154, 34, 44),
            (207, 152, 31, 42),
            (229, 149, 29, 35),
            (241, 143, 0, 0),
        ],
        v,
    )
    x = 405 + r * sin(a)
    return V((x, y, d + h * cos(a) + max(0, cos(a)) ** 0.6 * scowl(x, y)))


grid(
    "Vicar",
    visage,
    97,
    76,
    panel,
    lambda t, v: (405 + 39 * sin(tau * t), max(99, min(202, visage(t, v).y))),
)
for s in (-1, 1):

    def lid(t, v):
        u = 2 * t - 1
        return V(
            (
                405 + s * (16 + 9 * u),
                180 - 3.21 * u + (v - 0.5) * 6.7 * sin(pi * t),
                187 - 6 * u - 4 * u * u,
            )
        )

    grid("Hollow", lid, 19, 9, black)
    orb(lid(0.44, 0.41), 2.91, 2.86, 1.29, clot, 11)
    orb(lid(0.437, 0.46) + Z * 1.36, 1.04, 1.27, 0.51, fire)
    for i in (0, 1):
        for j in range(3):
            line(
                lambda t: lid(t, i)
                + D * (2 * i - 1) * (1.07 + 1.92 * j)
                + Z * (1.86 - 0.61 * j),
                lambda t: (1.23 + 0.23 * j) * sin(t * pi) ** 0.41,
                skin if j != 2 else clot,
                18,
            )
    for i in range(19):
        u = i / 19
        p = V((405 + s * (7 + 23 * u), 173 - 12 * u, 204 - 21 * u))
        line(
            [p, p + X * 6 * s - D * 6, p + X * s * 16 - D * 11 - Z * 13],
            (0.97, 0.11),
            hair,
            11,
        )
    for i in range(27):
        p = V((405 + s * rand(31, 51), rand(92, 157), rand(84, 157)))
        q = V((405 + s * rand(44, 99), rand(193, 263), rand(71, 119)))
        path = curve([p, p - D * 17 + X * 23 * s, q - D * 37 - X * 9 * s, q])
        line(
            lambda t: path(t) + V((4 * cos(21 * t + i), 0, 6 * sin(19 * t - i))),
            (rand(2, 6), 0.21),
            hair if i % 4 else goldhair,
            18,
        )
path = curve([(405, 176, 194), (405, 192, 205), (405, 205, 214), (405, 215, 211)])
baton(
    path,
    lambda t, v: (6.31 + 2.1 * sin(pi * t)) * (1 - t**5),
    lambda t, v: (405 + 5 * cos(v * tau), 181 + 29 * t),
    17,
    13,
)
for s in (-1, 1):
    line(
        [(406 + s * 4, 193, 207), (405 + s * 8, 198, 204), (405 + s * 11, 203, 201)],
        (3.12, 1.79),
        clot,
        11,
    )
    orb((405 + s * 7, 202, 207), 2.91, 1.85, 2.31, black)
orb((405, 223, 187), 24, 23, 21, black, 19)
# Six large and three small growths per temple. The two outermost
# boughs flex sideways under the weight of the crown.
for s in (-1, 1):
    for i, (size, points) in enumerate(
        [
            (
                19,
                [
                    (3, 133, 159),
                    (13, 102, 175),
                    (31, 69, 172),
                    (48, 52, 163),
                    (41, 38, 148),
                    (25, 41, 138),
                ],
            ),
            (
                24,
                [
                    (19, 124, 121),
                    (43, 88, 116),
                    (75, 69, 116),
                    (86, 43, 107),
                    (77, 21, 91),
                    (56, 11, 89),
                ],
            ),
            (
                16,
                [
                    (28, 138, 112),
                    (69, 111, 102),
                    (112, 94, 77),
                    (146, 85, 54),
                    (157, 59, 22),
                    (141, 39, 3),
                    (125, 36, 19),
                ],
            ),
            (
                19,
                [
                    (38, 143, 102),
                    (86, 132, 127),
                    (122, 115, 134),
                    (159, 124, 136),
                    (191, 137, 122),
                    (208, 119, 98),
                    (201, 96, 86),
                    (183, 84, 101),
                ],
            ),
            (
                15,
                [
                    (31, 137, 144),
                    (61, 121, 149),
                    (95, 124, 158),
                    (126, 108, 161),
                    (137, 81, 169),
                    (126, 59, 181),
                ],
            ),
            (
                14,
                [
                    (29, 156, 139),
                    (48, 145, 151),
                    (75, 146, 167),
                    (86, 157, 176),
                    (79, 169, 182),
                ],
            ),
            (11, [(53, 115, 97), (88, 85, 73), (94, 59, 82), (82, 41, 86)]),
            (12, [(78, 136, 118), (112, 139, 108), (130, 156, 99), (122, 181, 82)]),
            (
                13,
                [
                    (117, 121, 148),
                    (149, 119, 164),
                    (171, 135, 164),
                    (174, 167, 159),
                    (164, 182, 142),
                ],
            ),
        ]
    ):
        b.bone = "Head" if i in (0, 1, 4, 5) else "Bough." + str(s)
        path = curve([(405 + s * x, y, d) for x, y, d in points])

        def r(t):
            return size * (1 - t) ** 0.637 + 0.23

        antler = baton(
            path,
            lambda t, v: r(t)
            * (1 + 0.081 * cos(t * 27 * pi) + 0.041 * sin(v * tau * 7 + t * 16)),
            lambda t, v: (323 + 13 * sin(tau * v), 113 - 47 * t),
            43,
            13,
        )
        for j in range(9):
            u = 0.083 + 0.098 * j
            line(
                lambda t: antler(u + 0.015 * sin(t * tau), t),
                r(u) * 0.086,
                hair if j % 4 else goldhair,
                13,
                5,
            )
        for j in range(3):
            line(
                lambda t: antler(t, 0.31 * j + 0.103 * t), (0.96, 0.11), goldhair, 21, 4
            )
# Turn the exposed lower face into five separate petals. Longitudinal
# ridges rise from the root. The stamens grow only along the inner lip.
for j, (x, y, z) in enumerate(
    [
        (298, 198, 229),
        (313, 293, 213),
        (406, 345, 186),
        (497, 293, 214),
        (516, 186, 229),
    ]
):
    b.bone = "Petal." + str(j)
    tip = V((x, y, z))
    tangent = (tip - V(bloom)).normalized()
    side = tangent.cross(Z).normalized()

    def petal(t, v):
        u = v * 2 - 1
        width = (27 if j % 2 == 0 else 22) * sin(t * pi) ** 0.81 + 5 * max(0, 1 - t * 6)
        ridge = 7 * u * u + 1.6 * sin(u * 19 + 3 * t) + 2 * cos(t * 34 + u * 6) * u * u
        lobes = 2.31 * cos(t * 21 + u * 5)
        front = 22 if j % 2 == 0 else -3
        return (
            V(bloom).lerp(tip, t)
            + side * (u * width + lobes)
            + Z * ((front + ridge) * sin(pi * t) + 8 * cos(t * 4 * pi) * t**3)
        )

    def color(t, v):
        p = petal(t, v)
        if j == 2:
            return (380 + 8 * (1 - v), 268 + 33 * t)
        return (p.x, p.y)

    grid("Lily", petal, 33, 17, panel, color)
    for h in (0, 1):
        line(lambda t: petal(t, h), lambda t: 1.01 * sin(pi * t) ** 0.41, rose, 28)
    for i in range(8):
        u = 0.071 + 0.118 * i
        line(
            lambda t: petal(0.104 + 0.811 * t, blend(0.5, u, t)) + Z * 0.38,
            lambda t: 1.08 * sin(t * pi),
            rose if i % 2 else red,
            14,
            4,
        )
    for i in range(17):
        u = rand(0.21, 0.81)
        t = rand(0.446, 0.746)
        p = petal(t, u) + Z * rand(3, 7)
        q = petal(t - 0.213, 0.5) + Z * 1
        line([petal(0.18, 0.5), q, p], (0.91, 0.41), brass, 7, 4)
        orb(p, 1.57, 1.84, 1.48, rope if i % 3 else gold, 7)
b.bone = "Tongue"


def tongue(t, v):
    a = tau * v
    y, d, w, h = rows(
        [
            (213, 192, 12, 7),
            (229, 213, 19, 17),
            (248, 221, 16, 13),
            (271, 226, 12, 11),
            (286, 222, 11, 9),
            (295, 216, 6, 6),
            (297, 212, 0, 0),
        ],
        t,
    )
    return V(
        (
            405 + w * sin(a) + 1.6 * cos(7 * t),
            y,
            d + h * cos(a) - 3 * peak(sin(a), 0, 0.186),
        )
    )


grid(
    "Tongue",
    tongue,
    33,
    24,
    panel,
    lambda t, v: (405 + (tongue(t, v).x - 405) * 0.719, 231 + 61 * t),
)
for i in range(79):
    p = tongue(rand(0.13, 0.94), rand(-0.196, 0.196))
    orb(p, 0.78, 1.38, 0.87, rose if i % 3 else red, 6)
# Hollow hammered halo with a downward crown. The longest spike is
# also the point sampled by the gallery's combat check.
b.bone = "Ring"


def circlepoint(t, r=157, v=0):
    a = t * tau
    return V(circle) + V((r * sin(a), v + 39 * cos(a), r * cos(a)))


def rim(t, v):
    r, h = rows(
        [
            (147, -5),
            (151, -8),
            (163, -8),
            (166, -5),
            (166, 6),
            (161, 8),
            (151, 8),
            (147, 4),
            (147, -5),
        ],
        v,
    )
    return circlepoint(t, r + 0.84 * sin(t * 67), h)


grid("Ring", rim, 91, 11, panel, lambda t, v: (405 + 64 * sin(t * tau), 401 + 12 * v))
for j in (0, 0.306, 0.614, 0.819):
    line(lambda t: rim(t, j), 1.24, iron, 81)
for i in range(36):
    p = circlepoint(i / 36, 166, 0)
    orb(p, 3.16, 3.16, 3.16, brass, 8)
for i in range(8):
    t = i / 8
    p = circlepoint(t)
    outward = V((sin(t * tau), 0, cos(t * tau)))
    axis = D * 104 if not i else outward * 36 + D * 64
    q = p + axis
    line(
        [p - D * 8, p + axis * 0.19, q],
        lambda t: 15 * (1 - t) ** 1.76 + 0.19,
        soot,
        11,
        13,
    )
    for j in range(5):
        a = tau * j / 5
        u = V((sin(a), 0, cos(a)))
        line([p + u * 14, p + axis * 0.28 + u * 8, q], (1.48, 0.02), iron, 11)
# Each rope of rootlets is attached to its own two ends, allowing
# the iron to lift or tip without breaking its bond to the soil.
b.bone = "Rootball"
orb(seed, 48, 41, 48, charcoal, 17)
for i in range(56):
    a = i * tau / 56
    p = V(seed) + V((39 * sin(a), 17 * cos(7 * a), 43 * cos(a)))
    q = V(seed) + V((54 * sin(a + 0.471), rand(-43, 31), 49 * cos(a + 0.471)))
    line(
        [p + Z * 8, p - D * 13 - X * 6, q + D * 3, q + D * 18],
        (5.71, 0.47),
        rope if i % 3 else goldhair,
        9,
    )
for j in range(5):
    b.bone = f"Tendril.{j}"
    for i in range(4):
        a = j * 0.2 + 0.097 + 0.019 * i
        p = V(seed) + V((36 * sin(a * tau), 0, 31 * cos(a * tau)))
        q = circlepoint(a)

        def rootlet(t):
            return p.lerp(q, t) + V(
                (6 * cos(22 * t + i), 4 * cos(11 * t + j), 7 * sin(32 * t + i))
            ) * sin(pi * t)

        line(
            rootlet,
            lambda t: 4.28 - 3 * t + 0.71 * sin(21 * t + i),
            rope if i % 3 else felt,
            31,
        )
        for u in (0.193, 0.418, 0.643):
            h = rootlet(u)
            line(
                [h, h + X * 8 - D * 11, h + X * 21 - D * 16 - Z * 13],
                (1.88, 0.17),
                rope,
                7,
                4,
            )
        line(
            lambda t: circlepoint(
                a + 0.026 * t, 156 + 14 * cos(t * 2 * tau), 12 * sin(t * 2 * tau)
            ),
            1.91,
            rope,
            21,
        )
# A dark brocade cassock. Continuous patterned panels meet at the
# seam down the spine. An overhanging cape hides its upper lacing.
b.bone = "Spine"


def upper(t, v):
    a = t * tau
    y, d, r, h = rows(
        [
            (97, -41, 1, 1),
            (112, -51, 73, 78),
            (164, -24, 117, 129),
            (201, -22, 151, 147),
            (301, -16, 179, 148),
            (394, 7, 148, 137),
            (481, 5, 136, 137),
            (588, -7, 116, 139),
            (667, -14, 127, 127),
        ],
        v,
    )
    rib = 7 * cos(a * 13 + 5 * v) + 3.61 * sin(a * 27 + v * 8)
    return V(
        (404 + (r + rib) * sin(a), y + 9 * sin(a * 9 + v * 3), d + (h + rib) * cos(a))
    )


grid(
    "Tabard",
    upper,
    79,
    37,
    panel,
    lambda t, v: (298 + 11 * sin(3 * tau * t), 211 + 91 * v),
)
for s in (-1, 1):
    for j in range(4):
        path = curve(
            [
                (404 + 94 * s, 146, 18),
                (404 + 121 * s, 269, 81),
                (404 + s * (86 + 4 * j), 418, 117),
                (406 + s * (74 + 4 * j), 603, 125),
            ]
        )
        line(path, 2.19, brass if j % 2 else rope, 27)
b.bone = "Root"
for j in range(3):
    line(
        lambda t: V(
            (
                402 + 137 * sin(t * tau),
                611 + 19 * cos(t * tau) + 5 * sin(t * tau * 26 + 2.094 * j),
                -1 + (151 + 4 * cos(t * tau * 26 + 2.094 * j)) * cos(t * tau),
            )
        ),
        5.06,
        rope,
        147,
    )
orb((442, 629, 152), 17, 16, 21, rope, 11)
for j in (0, 1):
    line(
        [(446, 624, 154), (429 + j * 16, 645, 164), (435 + j * 21, 714, 168)],
        4.91,
        rope,
        17,
    )
b.bone = "Skirt"


def cassock(t, v):
    a = t * tau
    w = 124 + 93 * v + 13 * cos(a * 19 + v * 6) + 6 * cos(a * 31 - v * 9)
    y = (
        577
        + v * 449
        + v**4
        * (
            21 * sin(a * 6)
            + 9 * cos(a * 21)
            + 11 * cos(a * 53)
            + 56 * cos(a * 7)
            + 17 * cos(67 * a + v)
        )
    )
    return V((397 + w * sin(a), y, -19 + (w + 16 * v) * cos(a)))


grid(
    "Brocade",
    cassock,
    134,
    42,
    panel,
    lambda t, v: (409 + 177 * sin(t * tau * 2), 619 + 423 * v),
)
for i in range(44):
    t = i / 44
    p = cassock(t, 0.899)
    q = cassock(t, 1)
    line(
        [p, q - X * 4, q + D * rand(9, 33) + X * 7],
        (6.79, 0.07),
        rope if i % 3 else felt,
        7,
    )


def stole(t, v):
    x = (2 * t - 1) * (57 - 11 * v)
    return V(
        (
            397 + x,
            627 + v * (442 + 26 * sin(5 * t) + 9 * cos(28 * t) + 8 * cos(63 * t)),
            148 + 97 * v + 4 * sin(21 * t + 4 * v) + 3 * cos(t * 44),
        )
    )


grid("Stole", stole, 37, 48, panel, lambda t, v: (344 + 103 * t, 639 + 423 * v))
for s in (0, 1):
    for j in range(3):
        line(
            lambda v: stole(0.021 * j + (1 - 0.042 * j) * s, v) + Z,
            1.68,
            brass if j % 2 else rope,
            51,
        )
for i in range(31):
    p = stole(i / 31, 0.956)
    q = stole(i / 31, 1)
    line([p, q + X * 4, q + D * rand(3, 27)], (3.31, 0.07), felt if i % 2 else rope, 6)
for s in (-1, 1):
    b.bone = "Train." + str(s)

    def train(t, v):
        a = 0.691 + 2.54 * t
        r = (
            121
            + 91 * v
            + 102 * v**3
            + 19 * cos(a * 11 + 4 * v)
            + 11 * sin(a * 27 + 7 * v)
        )
        y = 581 + v * (486 + 34 * cos(a * 6) + 8 * sin(a * 49))
        return V((397 + s * r * sin(a), y, -51 + r * cos(a)))

    grid(
        "Train",
        train,
        59,
        32,
        panel,
        lambda t, v: (308 + 24 * sin(t * 12 * pi), 675 + 351 * v),
    )
    for j in range(21):
        p = train(j / 21, 0.94)
        q = train(j / 21, 1)
        line([p, q, q + D * rand(7, 29) + X * s * 19], (9, 0.16), felt, 7)
b.bone = "Spine"
for s in (-1, 1):
    for i in range(3):
        p = curve(
            [
                (405 + s * 61, 122, 20),
                (403 + s * (95 + i * 7), 188, 81),
                (405 + s * (117 + i * 7), 294, 121),
                (408 + s * (99 + i * 4), 425, 143),
                (405 + s * (79 + i * 4), 592, 123),
            ]
        )
        line(p, 2.91, rope if i % 2 else brass, 31)
        if i == 1:
            for j in range(16):
                q = p(0.211 + 0.035 * j)
                orb(q, 5, 5, 5, brass if j % 2 else goldhair, 8)
# A split rear seam and a smaller embroidered blossom answer the two
# lilies on the shoulders. Leaves fold with the central coat.
for s in (-1, 1):
    line(lambda v: upper(0.5 + s * 0.037, v) - Z * 4, 3.19, rope, 32)
    for i in range(7):
        p = upper(0.5 + s * 0.037, 0.47 + 0.069 * i) - Z * 6
        line(
            [p, p + X * s * 13 - D * 11 - Z * 3, p + X * s * 24 - D * 27],
            (5.31, 0.24),
            brass if i % 2 else felt,
            9,
        )
p = upper(0.5, 0.38) - Z * 9
for i in range(6):
    a = tau * i / 6
    n = X * cos(a) + D * sin(a)
    u = D * cos(a) - X * sin(a)

    def leaf(t, v):
        return (
            p
            + n * 49 * t
            + u * 16 * sin(pi * t) * (v * 2 - 1)
            - Z * (4 * sin(pi * v) + 7 * sin(pi * t))
        )

    grid("Lily", leaf, 13, 7, panel, lambda t, v: (228 + 9 * sin(pi * v), 281 + 19 * t))
    line(lambda t: leaf(t, 0.5), 1.14, brass, 12)
orb(p, 9, 9, 9, gold, 11)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    upper = baton(
        curve([a.lerp(e, -0.29), a, a.lerp(e, 0.36), e]),
        lambda t, v: 74 + 14 * sin(pi * t) + 8 * sin(t * 6 + 13 * tau * v),
        lambda t, v: (204 + 19 * sin(tau * v), 318 + 139 * t),
        29,
        31,
    )

    def mantle(t, v):
        h = tau * t
        r = 13 + 77 * min(1, (v * 3) ** 0.73) + 23 * v + 6 * cos(h * 14 + 4 * v)
        return a + V(
            (
                r * sin(h) + s * (58 * v - 43),
                -146 + v * (197 + 19 * cos(h * 3)),
                r * cos(h) + 29 * v,
            )
        )

    grid(
        "Mantle",
        mantle,
        51,
        21,
        panel,
        lambda t, v: (401 + s * (157 + 41 * sin(tau * t)), 202 + 172 * v),
    )
    for i in range(4):
        line(lambda t: mantle(t, 0.88 + 0.031 * i), 2.33, rope if i % 2 else brass, 49)
    # Six enameled lily petals over the faded pattern on the cope.
    center = mantle(0.001, 0.519) + Z * 6
    for j in range(6):

        def lily(t, v):
            h = j * tau / 6
            return (
                center
                + V((cos(h), sin(h), 0)) * 37 * t
                + V((sin(h), -cos(h), 0)) * 11 * (2 * v - 1) * sin(t * pi)
                + Z * (7 * sin(t * pi) + 4 * cos(v * tau))
            )

        grid(
            "Embroidered lily",
            lily,
            11,
            5,
            panel,
            lambda t, v: (221 + 16 * t, 281 + 24 * v),
        )
        line(lambda t: lily(t, 0.5), 1.07, gold, 9)
    orb(center + Z * 4, 6, 6, 7, gold, 9)
    b.bone = "Forearm" + k
    path = curve([e - D * 22, e, e.lerp(w, 0.689), w])
    baton(
        path,
        lambda t, v: 69 - 51 * t + 5 * cos(v * tau * 11 + 7 * t),
        lambda t, v: (203 + 27 * sin(v * tau), 458 + 51 * t),
        29,
        27,
    )
    orb(w, 21, 22, 20, skin, 11)
    b.bone = "Sleeve" + k
    for j in (0, 1):

        def sleeve(t, v):
            h = t * tau
            r = 63 + 11 * v - 18 * j + 7 * cos(h * 13 + v * 7)
            return w + V(
                (
                    s * (54 + v * 31) + r * sin(h),
                    -64 + v * (381 + 49 * sin(5 * h) + 16 * cos(23 * h) - 61 * j),
                    -73 - 131 * v + r * cos(h) + j * 54,
                )
            )

        grid(
            "Sleeve",
            sleeve,
            61,
            29,
            panel,
            lambda t, v: (
                402 + s * ((167 if j else 202) + 12 * sin(tau * t)),
                512 + 213 * v,
            ),
        )
        for i in range(21):
            p = sleeve(i / 21, 0.91)
            q = sleeve(i / 21, 1)
            line([p, q, q + D * rand(9, 46)], (9.11, 0.19), felt if not j else rope, 6)
        for i in (0, 1, 2):
            line(
                lambda t: sleeve(t, 0.038 + i * 0.029),
                2.61,
                brass if not j else rope,
                43,
            )
    b.bone = "Hand" + k
    m = V((408 + s * 78, 553, 368))
    path = curve([w - Z * 16, w, m, m + X * (-s * 17) + D * 16])
    baton(
        path,
        lambda t, v: (19 + 7 * sin(pi * t) + 3.71 * cos(tau * v * 7 + 6 * t))
        * (1 - t**9),
        lambda t, v: (315 + 23 * t, 550 + 8 * sin(tau * v) + 11 * t),
        17,
        18,
    )
    for j in range(5):
        u = j - 2
        p = m + D * (12 * u) + Z * (u * -18)
        h = p - X * (s * 34) + D * 14
        q = V((408 + s * (8 + 2 * u), 586 + 9 * u, 366 - 17 * u))
        if j == 0:
            p = w.lerp(m, 0.631) + Z * 23 - D * 19
            h = V((408 + s * 56, 517, 389))
            q = V((408 + s * 24, 523, 383))
        path = curve([w.lerp(p, 0.49), p, h, q])
        baton(
            path,
            lambda t, v: 8.87 - 3 * t + 0.91 * cos(t * 14 + v * tau * 3),
            lambda t, v: (315 + 27 * t, 548 + 14 * t + 7 * sin(tau * v)),
            19,
            9,
        )
        line([w + Z * 16, p + Z * 7, h + Z * 4], (1.89, 0.73), skin, 14)
        for r in (p, h):
            orb(r, 7, 7, 7, skin, 9)
        line([q + X * s * 8 + Z * 6, q + Z * 4, q - X * s * 7], (4.63, 0.18), tooth, 8)
b.bone = "Pouch"


def bag(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (284, 606, 122, 18, 13),
            (289, 629, 149, 13, 14),
            (287, 657, 173, 21, 16),
            (282, 697, 185, 34, 29),
            (283, 712, 188, 22, 21),
            (284, 715, 184, 0, 0),
        ],
        v,
    )
    return V((x + (r + 3 * cos(7 * a)) * sin(a), y, d + h * cos(a)))


grid(
    "Seed bag", bag, 24, 14, panel, lambda t, v: (285 + 24 * sin(t * tau), 649 + 51 * v)
)
for j in range(3):
    line(lambda t: bag(t, 0.364 + j * 0.047), 2.21, rope, 19)
line([(287, 659, 194), (281, 672, 211), (276, 691, 214)], 2.71, clot, 11)
orb((275, 681, 218), 4, 6, 3, gold)
b.bone = "Vial"
p = V((470, 712, 208))
for j in (-1, 1):
    line([(442, 621, 144), (462 + j * 7, 667, 179), p + X * 9 * j], 2.51, rope, 14)
profile(
    "Phial",
    [
        (470, y, 208, r, r)
        for y, r in [
            (707, 0),
            (709, 11),
            (714, 11),
            (715, 8),
            (731, 7),
            (739, 17),
            (748, 21),
            (763, 19),
            (774, 11),
            (775, 0),
        ]
    ],
    panel,
    lambda t, v: (475 + 11 * sin(tau * t), 717 + 46 * v),
    24,
)
for y, r in ((712, 12), (718, 10), (751, 21), (765, 18)):
    line(
        lambda t: V((470 + r * sin(tau * t), y, 208 + r * cos(tau * t))),
        2.09,
        brass,
        21,
    )
for j in range(6):
    a = tau * j / 6
    line(
        lambda t: V(
            (
                470 + (11 + 11 * sin(t * pi)) * sin(a + t),
                730 + 41 * t,
                208 + (11 + 11 * sin(t * pi)) * cos(a + t),
            )
        ),
        1.08,
        brass,
        11,
    )
b.bone = "Herbs"
for i in range(19):
    p = V((498 + rand(-13, 13), 637, 158 + rand(-13, 13)))
    q = V((527 + rand(-32, 29), rand(742, 791), 193 + rand(-19, 26)))
    path = curve([p, (511, 697, 181), q])
    line(path, (2.19, 0.74), rope, 12)
    for j in range(5):
        r = path(0.741 + 0.064 * j)
        line(
            [r, r + D * 6 + X * 5 * (-1) ** j - Z * 4],
            (3.17, 0.38),
            clot if j % 2 else felt,
            6,
            4,
        )
for i in range(4):
    line(
        lambda t: V((511 + 11 * sin(t * tau), 691 + i * 4, 181 + 11 * cos(t * tau))),
        2.08,
        rope,
        17,
    )
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 21, a, e], (47, 37), charcoal, 17, 13)
    b.bone = "Calf" + k
    path = curve([e - D * 13, e, e.lerp(w, 0.39) - Z * 21, w])
    baton(
        path,
        lambda t, v: 37 - 16 * t + 2.11 * cos(v * 7 * tau + 6 * t),
        lambda t, v: (295 + 17 * sin(tau * v), 1093 + 43 * t),
        21,
        17,
    )
    b.bone = "Foot" + k
    orb(w, 22, 24, 23, skin, 13)
    path = curve([w - D * 21, w, w + D * 31 + Z * 21, w + D * 44 + Z * 54])
    baton(
        path,
        lambda t, v: 21 + 7 * t + 2.93 * cos(tau * v * 6 + 6 * t),
        lambda t, v: (292 + 16 * sin(tau * v), 1101 + 53 * t),
        19,
        19,
    )
    for j in (-1, 1):
        p = w + V((j * 16 + 13 * s, 1149 - w.y, 64))
        q = w + V((j * 21 + 21 * s, 1167 - w.y, 99))
        tip = V((q.x + s * 22 + j * 11, 1184, q.z + 46))
        path = curve([w + D * 6, w + D * 28 + Z * 31, p, q])
        baton(
            path,
            lambda t, v: 14 + 1.42 * cos(t * 22),
            lambda t, v: (282 + 14 * j + 7 * sin(v * tau), 1131 + t * 33),
            17,
            12,
        )
        path = curve([q - D * 4 - Z * 8, q, q.lerp(tip, 0.531) - D * 4, tip])
        baton(
            path,
            lambda t, v: 14 * (1 - t**1.67) + 1.28 * cos(6 * tau * v) * (1 - t),
            lambda t, v: (278 + 9 * sin(tau * v), 1162 + 18 * t),
            18,
            13,
        )
        for i in range(3):
            line(
                [w + X * (7 * i - 6) + Z * 17, p - D * (13 + i), q - D * 14],
                (2.71, 1.47),
                skin,
                14,
            )
finish(body, rig, None)
groups = body.vertex_groups
groups.new(name="TongueTip")
groups.new(name="HaloSeed")
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1184 - v.co.z * S
    if label == "Spine" and y > 455:
        other = "Root"
        t = (y - 455) / 151
    elif label.startswith("Train.") or label == "Skirt":
        other = "Root"
        t = (743 - y) / 151
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[1 if label.endswith(".1") else -1][-1])
        t = (0.129 - (v.co - w).length) / 0.084
    elif label == "Tongue":
        other = "TongueTip"
        t = (y - 241) / 25
    elif label.startswith("Tendril."):
        other = "Ring"
        t = (538 - y) / 122
    elif label.startswith("Petal."):
        other = "Head"
        t = (0.061 - (v.co - world(bloom)).length) / 0.053
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=112, Move=57, Attack=96, Hit=27, Victory=107, Yield=79)


def pose(name, t, p, key, beat):
    inhale = sin(p) * float(name in ("Idle", "Move"))
    unfurl = beat("Idle", 0.079, 0.312, 0.406, 0.793)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    show = act(0, 21, 24, 42)
    flower = act(16, 29, 34, 57)
    plant = act(32, 52, 52, 76)
    grow = act(39, 52, 52, 67)
    settle = act(57, 73, 77, 96)
    twist = beat("Hit", 0, 0.25, 0.28, 0.66)
    collapse = beat("Hit", 0.227, 0.548, 0.631, 0.998)
    gather = beat("Victory", 0, 0.268, 0.326, 0.521)
    exalt = beat("Victory", 0.279, 0.539, 0.731, 0.993)
    recoil = beat("Yield", 0, 0.133, 0.17, 0.31)
    droop = beat("Yield", 0.091, 0.639)
    fold = beat("Yield", 0.381, 0.891)
    shift = V(
        (
            0.009 * inhale
            + 0.044 * step
            - 0.026 * show
            - 0.029 * flower
            + 0.034 * settle
            + 0.063 * twist
            - 0.037 * collapse
            - 0.051 * gather
            + 0.025 * exalt
            + 0.063 * recoil
            - 0.081 * droop,
            0.009 * inhale
            + 0.016 * step
            + 0.023 * show
            - 0.064 * plant
            - 0.027 * settle
            + 0.047 * twist
            - 0.023 * collapse
            - 0.019 * gather
            + 0.024 * exalt
            + 0.041 * recoil
            - 0.086 * droop,
            -0.006 * abs(inhale)
            - 0.007 * unfurl
            - 0.024 * rock
            - 0.031 * step**2
            - 0.03 * show
            - 0.073 * plant
            - 0.019 * settle
            - 0.018 * twist
            - 0.036 * collapse
            - 0.027 * gather
            - 0.013 * exalt
            - 0.016 * recoil
            - 0.176 * droop
            - 0.046 * fold,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.023 * inhale
        + 0.039 * step
        - 0.094 * show
        - 0.084 * flower
        + 0.174 * plant
        + 0.112 * settle
        - 0.184 * twist
        + 0.147 * collapse
        + 0.083 * gather
        - 0.138 * exalt
        - 0.091 * recoil
        + 0.193 * droop
        + 0.173 * fold
    )
    yaw = (
        0.046 * unfurl
        + 0.091 * step
        - 0.146 * show
        + 0.094 * settle
        + 0.229 * twist
        - 0.114 * collapse
        - 0.128 * gather
        + 0.171 * exalt
        - 0.123 * recoil
        + 0.211 * fold
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.039 * step
            - 0.096 * show
            + 0.073 * settle
            + 0.133 * twist
            - 0.111 * exalt
            - 0.193 * droop,
        )
    )
    key("Spine", spine)
    key(
        "Head",
        Q(
            Z,
            -0.221 * unfurl
            - 0.047 * step
            + 0.18 * show
            - 0.072 * flower
            + 0.069 * settle
            + 0.074 * twist
            - 0.137 * collapse
            + 0.167 * gather
            - 0.243 * exalt
            - 0.118 * droop,
        )
        @ Q(
            X,
            0.023 * inhale
            - 0.074 * unfurl
            + 0.038 * step
            + 0.197 * show
            - 0.159 * flower
            + 0.117 * plant
            - 0.138 * settle
            - 0.101 * twist
            + 0.067 * collapse
            + 0.142 * gather
            - 0.189 * exalt
            + 0.19 * fold,
        ),
    )
    openflower = (
        0.036 * inhale
        + 0.136 * unfurl
        + 0.052 * step
        - 0.119 * show
        + 0.441 * flower
        - 0.16 * plant
        + 0.118 * settle
        - 0.379 * twist
        + 0.186 * collapse
        - 0.147 * gather
        + 0.34 * exalt
        + 0.091 * exalt * sin(4 * p)
        - 0.36 * droop
        - 0.217 * fold
    )
    key(
        "Tongue",
        Q(
            X,
            0.491 * openflower
            + 0.223 * step
            - 0.24 * plant
            + 0.192 * twist
            + 0.29 * exalt
            - 0.247 * fold,
        ),
    )
    key(
        "TongueTip",
        Q(
            X,
            0.081 * inhale
            + 0.331 * unfurl
            - 0.142 * step
            - 0.287 * flower
            + 0.317 * plant
            - 0.318 * twist
            + 0.217 * exalt
            + 0.317 * droop,
        )
        @ Q(
            Y,
            0.118 * unfurl
            + 0.141 * show
            - 0.164 * plant
            + 0.314 * twist
            - 0.328 * exalt
            + 0.267 * fold,
        ),
    )
    for i in range(5):
        unit = V((cos(pi * (0.921 + i * 0.291)), 0, sin(pi * (0.921 + i * 0.291))))
        key(
            "Petal." + str(i),
            Q(unit.cross(Y).normalized(), openflower * (1 + 0.23 * cos(4.12 * i))),
        )
        key(
            "Tendril." + str(i),
            Q(
                X,
                (
                    0.071 * inhale
                    + 0.139 * step
                    - 0.138 * show
                    + 0.22 * grow
                    - 0.174 * settle
                    + 0.19 * twist
                    + 0.151 * exalt
                    - 0.21 * fold
                )
                * cos(i * 2.24),
            ),
        )
    # Both palms carry the same seed. Its transformation fixes both wrist
    # targets. The crown then grows out of the rootstock at full extension.
    origin = (
        world(seed)
        + shift
        + V(
            (
                0.021 * step
                - 0.051 * show
                + 0.064 * twist
                - 0.069 * collapse
                + 0.046 * gather
                + 0.072 * exalt
                - 0.071 * fold,
                -0.019 * unfurl
                + 0.016 * step
                + 0.066 * show
                + 0.031 * flower
                - 0.074 * plant
                - 0.032 * settle
                + 0.067 * twist
                - 0.021 * gather
                + 0.061 * exalt
                + 0.137 * droop,
                0.016 * inhale
                + 0.033 * step
                + 0.131 * show
                + 0.073 * flower
                - 0.109 * plant
                - 0.019 * settle
                + 0.087 * twist
                - 0.036 * collapse
                + 0.071 * gather
                + 0.323 * exalt
                - 0.074 * droop,
            )
        )
    )
    seedturn = Q(
        Z,
        0.067 * step
        - 0.173 * show
        + 0.151 * twist
        - 0.14 * gather
        + 0.209 * exalt
        - 0.092 * fold,
    ) @ Q(
        X,
        0.03 * inhale
        + 0.052 * step
        + 0.141 * show
        - 0.087 * plant
        - 0.076 * twist
        + 0.102 * exalt
        - 0.163 * droop,
    )
    key("HaloSeed", seedturn, origin - world(seed))
    key(
        "Rootball",
        Q(
            Z,
            0.147 * inhale
            + 0.181 * step
            + 0.371 * flower
            - 0.419 * plant
            + 0.213 * twist
            + 0.41 * exalt
            - 0.174 * droop,
        ),
    )
    ring = Q(
        X,
        0.031 * inhale
        + 0.067 * step
        + 0.227 * show
        - 0.37 * grow
        + 0.144 * settle
        + 0.267 * twist
        - 0.23 * collapse
        - 0.179 * gather
        + 0.273 * exalt
        + 0.219 * droop,
    ) @ Q(
        Z,
        0.061 * unfurl
        - 0.141 * show
        + 0.166 * settle
        + 0.37 * twist
        + 0.169 * exalt
        - 0.219 * fold,
    )
    axis = world((408, 509, 499)) - world(circle)
    goal = V((0, -1.5, 1.02))
    reach = (
        seedturn.inverted() @ (goal - origin)
        - ring @ axis
        - (world(circle) - world(seed))
    )
    key("Ring", ring, reach * grow)
    key(
        "Skirt",
        Q(
            X,
            0.027 * inhale
            + 0.041 * step
            - 0.069 * show
            + 0.044 * plant
            + 0.059 * twist
            - 0.137 * droop,
        ),
        Z * (0.04 * rock + 0.061 * plant + 0.196 * droop + 0.071 * fold),
    )
    for i, label in enumerate(("Pouch", "Vial", "Herbs")):
        key(
            label,
            Q(
                Y,
                (i - 1.31)
                * (
                    0.061 * inhale
                    + 0.16 * step
                    - 0.138 * show
                    + 0.251 * plant
                    - 0.091 * settle
                    + 0.254 * twist
                    + 0.198 * exalt
                    - 0.122 * droop
                ),
            )
            @ Q(
                X,
                0.129 * step
                + 0.147 * show
                - 0.323 * plant
                + 0.319 * twist
                + 0.192 * exalt
                - 0.287 * fold,
            ),
        )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Bough" + k,
            Q(
                Y,
                s
                * (
                    0.041 * inhale
                    + 0.089 * step
                    - 0.084 * flower
                    + 0.144 * plant
                    - 0.101 * settle
                    + 0.137 * twist
                    - 0.128 * exalt
                    + 0.101 * fold
                ),
            ),
        )
        key(
            "Train" + k,
            Q(
                Y,
                s
                * (
                    -0.023 * inhale
                    - 0.041 * step
                    - 0.046 * plant
                    + 0.071 * twist
                    - 0.073 * exalt
                    - 0.129 * fold
                ),
            )
            @ Q(
                X,
                0.039 * step
                + 0.029 * show
                - 0.042 * plant
                + 0.064 * twist
                + 0.079 * fold,
            ),
            Z * (0.036 * rock + 0.076 * plant + 0.193 * droop + 0.076 * fold),
        )
        key(
            "Hand" + k,
            Q(
                X,
                0.034 * inhale
                + 0.047 * step
                - 0.064 * show
                + 0.081 * plant
                + 0.093 * twist
                - 0.101 * exalt
                + 0.171 * fold,
            ),
        )
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                parent = spine
                target = origin + seedturn @ (w - world(seed))
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                parent = Q()
                target = w + V(
                    (-0.012 * step, 0.107 * s * step, 0.083 * max(0, -s * step))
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
                        0.031 * inhale
                        + 0.103 * step
                        + 0.151 * flower
                        - 0.193 * plant
                        + 0.127 * settle
                        + 0.211 * twist
                        - 0.197 * exalt
                        + 0.137 * fold,
                    ),
                )
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
