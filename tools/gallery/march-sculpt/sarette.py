"""Sarette Plash. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the clay tablet, sackcloth and reed sandals independently.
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
rig = bpy.data.objects.new("Sarette Plash", bpy.data.armatures.new("Mud reader"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The river votes", bpy.data.meshes.new("Sarette Plash"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1673)
rand = rng.uniform
panel = paint(
    "Sarette Plash's register",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/sarette_plash.png",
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
S = 512


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1164 - y) / S))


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
root = (389, 576, 4)
cage = (392, 421, 34)
neck = (366, 247, 77)
arms = {
    -1: ((285, 336, 96), (235, 477, 169), (407, 437, 343)),
    1: ((513, 343, 6), (624, 467, 113), (558, 496, 321)),
}
legs = {
    -1: ((328, 612, 44), (296, 851, 101), (293, 1091, 53)),
    1: ((448, 612, -61), (463, 843, -11), (468, 1091, -79)),
}
tablet = (487, 418, 279)
corner = (534, 289, 303)
ears = {-1: (286, 137, 66), 1: (451, 127, 12)}
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (423, 218, 181), "Head")
joint("Nose", (442, 178, 199), "Head")
joint("Collar", (397, 302, 187), "Spine")
joint("Tablet", tablet)
joint("Flap", (498, 392, 332), "Tablet")
joint("Knot", (481, 573, 227), "Root")
joint("Feather", (499, 591, 221), "Knot")
joint("Skirt", root, "Root")
joint("Hem", root, "Root")
joint("Scarf", (407, 571, 111), "Root")
for s in (-1, 1):
    k = "." + str(s)
    joint("Ear" + k, ears[s], "Head")
    joint("Lid" + k, (413 + s * 46, 142, 168), "Head")
    joint("Whisker" + k, (447 + s * 21, 191, 201), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Tablet")
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Panel" + k, root, "Root")
    joint("Tie" + k, (481, 573, 227), "Knot")
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.006, 0.002, 0.001), 0, 0.54)
jet = enamel("Jet bead", (0.008, 0.003, 0.002), 0, 0.121)
fur = enamel("Guard hair", (0.113, 0.043, 0.019))
tips = enamel("Tawny", (0.046, 0.019, 0.011))
under = enamel("Winter coat", (0.241, 0.119, 0.063))
satin = enamel("Cream", (0.421, 0.284, 0.169))
earpink = enamel("Ear", (0.206, 0.066, 0.043))
hair = enamel("Umber", (0.073, 0.036, 0.016))
nose = enamel("Nose", (0.129, 0.048, 0.027), 0, 0.371)
amber = enamel("Hazel", (0.109, 0.033, 0.006), 0, 0.183)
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
claw = enamel("Horn", (0.067, 0.029, 0.013), 0.021, 0.396)
russet = enamel("Incisor", (0.402, 0.086, 0.013), 0.031, 0.338)
water = enamel("Wet edge", (0.601, 0.446, 0.239), 0.21, 0.157)
cataract = enamel("River mist", (0.219, 0.267, 0.323), 0, 0.293)
clay = enamel("Fired clay", (0.239, 0.103, 0.054), 0.041, 0.79)
slate = enamel("Blue wool", (0.026, 0.027, 0.043), 0, 0.736)
ink = enamel("Buried seam", (0.011, 0.008, 0.014))


def skull(x, y, d):
    a = 0.471
    return V(
        (370 + x * cos(a) + d * sin(a), y - 0.046 * x, 82 + d * cos(a) - x * sin(a))
    )


b.bone = "Spine"


def throat(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (344, 159, 48, 53, 61),
            (351, 209, 39, 89, 97),
            (359, 249, 37, 98, 107),
            (373, 278, 34, 111, 113),
            (389, 304, 38, 126, 119),
            (397, 352, 31, 123, 134),
        ],
        v,
    )
    f = 2.91 * cos(a * 17 + 4 * v) + 2.11 * sin(a * 31 + 6 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Ruff",
    throat,
    61,
    27,
    panel,
    lambda t, v: (329 + 21 * sin(3 * tau * t), 156 + 79 * v),
)
b.bone = "Head"


def visage(t, v):
    a = t * tau
    y, d, r, h = rows(
        [
            (72, -3, 1, 1),
            (80, -7, 43, 48),
            (96, -9, 76, 79),
            (118, -9, 99, 99),
            (145, -6, 119, 117),
            (165, 1, 131, 127),
            (184, 4, 136, 128),
            (203, 6, 139, 126),
            (223, 4, 126, 117),
            (240, 1, 107, 103),
            (257, 7, 79, 84),
            (269, 9, 48, 51),
            (276, 11, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    u = abs(x)
    relief = 8.21 * peak(u, 54, 23) * peak(y, 131, 8) - 12 * peak(u, 53, 16) * peak(
        y, 144, 11
    )
    relief += 12 * peak(u, 71, 29) * peak(y, 187, 16) + 17 * peak(u, 4, 24) * peak(
        y, 177, 22
    )
    relief += 9.31 * peak(u, 23, 17) * peak(y, 199, 13) - 6 * peak(u, 14, 16) * peak(
        y, 218, 6
    )
    return skull(x, y, d + h * cos(a) + max(0, cos(a)) ** 0.511 * relief)


def coat(t, v):
    a = tau * t
    return (
        322 + 19 * cos(a * 9 + v * 4.31) + 4 * sin(a * 17 - 9 * v),
        118 + 107 * v + 7 * sin(a * 8 + v * 4),
    )


grid("Vole", visage, 121, 87, panel, coat)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"
    for j in range(337):
        u = s * rand(0.063, 0.377)
        v = rand(0.146, 0.789)
        p = visage(u, v)
        q = visage(u + 0.031 * s, v + 0.066)
        line(
            [p, p.lerp(q, 0.477) + X * 3 * s, q + X * 4 * s],
            (rand(0.39, 1.16), 0.073),
            [tips, hair, fur, hair, under, hair, fur][j % 7],
            7,
        )

    def orbit(t, v):
        u = t * 2 - 1
        return skull(
            s * (54 + 13 * u),
            144 - 2.41 * u + (v - 0.5) * 16.77 * sin(pi * t) ** 0.67,
            97 - 7.91 * u - 6.11 * u * u,
        )

    grid("Eye", orbit, 26, 13, jet)

    def iris(t, v):
        x = 7.41 * sin(t * tau) * v
        y = 7.63 * cos(t * tau) * v
        return skull(s * (54 + x), 143 + y, 100.71 - 0.611 * x - 2.47 * v * v)

    grid("Lens", iris, 31, 11, cataract if s > 0 else amber)
    grid(
        "Pupil",
        lambda t, v: iris(t, 0.697 * v) + Z * 0.51,
        27,
        9,
        cataract if s > 0 else jet,
    )
    if s > 0:
        for j in range(11):
            line(
                lambda t: iris(j / 11 + 0.067 * t, 0.237 + 0.539 * t) + Z * 0.699,
                0.167,
                satin,
                9,
                4,
            )
    orb(iris(0.837, 0.411) + Z * 1.49, 1.26, 1.29, 1.13, flare, 11)
    for j in (0, 1):
        b.bone = "Lid" + k if not j else "Head"

        def lid(t, v):
            return orbit(t, j) + V(
                (
                    s * v * (2 * t - 1) * 5.31,
                    (2 * j - 1) * v * 8.91,
                    1.74 - 7.41 * v + 2.11 * sin(pi * v),
                )
            )

        grid(
            "Lid", lid, 24, 9, panel, lambda t, v: (357 + 17 * t, 134 + 23 * j + v * 3)
        )
        for i in (0, 1):
            line(
                lambda t: lid(t, 0.461 * i),
                lambda t: 1.61 * sin(pi * t) ** 0.491,
                tips if i else black,
                23,
            )
    b.bone = "Ear" + k
    p = skull(s * 102, 129, 24)
    orb(p, 14, 16, 11, tips, 17)
    braid(p + Z * 7, 12, 13, 4.16, hair, 24)
    orb(p + Z * 10, 7, 9, 2, black, 13)
    for j in range(33):
        q = p + V((rand(-13, 13), rand(-11, 13), 9))
        line(
            [q, q - D * 7 + X * s * 5, q - D * 13 + X * s * 7],
            (1.34, 0.11),
            fur if j % 3 else hair,
            7,
        )
# One cloudy eye and a soft pink triangulated snout keep her
# silhouette distinct from the long-faced miller.
b.bone = "Head"
for s in (-1, 1):
    k = "." + str(s)

    def pad(t, v):
        a = tau * t
        return skull(
            s * (21 + 29 * sin(a) * sin(pi * v)),
            194 - 27 * cos(pi * v),
            114 + 36 * cos(a) * sin(pi * v),
        )

    grid(
        "Muzzle",
        pad,
        33,
        21,
        panel,
        lambda t, v: (441 + s * (16 + 11 * sin(t * tau)), 187 + 24 * v),
    )
    for j in range(63):
        u = rand(-0.091, 0.243)
        v = rand(0.274, 0.719)
        p = pad(u, v)
        q = pad(u + 0.063, v + 0.096)
        line(
            [p, p.lerp(q, 0.478) + Z * 3, q + X * 6 * s],
            (1.06, 0.079),
            fur if j % 3 else under,
            6,
        )
    b.bone = "Whisker" + k
    for j in range(17):
        p = pad(rand(0.039, 0.197), rand(0.236, 0.644))
        q = p + V((rand(51, 134) * s, rand(-13, 57), rand(-17, 51)))
        line(
            [
                p,
                p.lerp(q, 0.321) - D * 14 + Z * 5,
                p.lerp(q, 0.709) - D * 17 + Z * 7,
                q,
            ],
            (0.571, 0.033),
            satin if j % 3 else under,
            17,
            4,
        )
        orb(p, 1.31, 1.46, 1.19, tips, 6)
    b.bone = "Head"
b.bone = "Nose"


def nosepad(t, v):
    a = tau * t
    return skull(
        (22 - 9 * v) * sin(a) * sin(v * pi),
        178 - 16 * cos(v * pi),
        139 + 16 * cos(a) * sin(v * pi),
    )


grid(
    "Snout",
    nosepad,
    31,
    19,
    panel,
    lambda t, v: (443 + 13 * sin(t * tau), 166 + 16 * v),
)
for s in (-1, 1):
    p = skull(s * 11, 181, 153)
    orb(p, 4.11, 3.91, 3.19, hair, 11)
    line(
        [p + X * s * 5 - D * 3, p - D * 6, p - X * s * 3 - D * 3],
        (2.17, 0.91),
        nose,
        11,
    )
line(
    [skull(0, 182, 153), skull(0, 195, 147), skull(0, 216, 129)], (2.11, 1.16), nose, 13
)
b.bone = "Jaw"
for s in (-1, 1):
    line(
        [skull(0, 214, 133), skull(11 * s, 218, 131), skull(29 * s, 221, 119)],
        (1.91, 0.67),
        hair,
        11,
    )
    for j in range(21):
        p = skull(s * rand(3, 26), rand(219, 229), rand(108, 124))
        line([p, p + D * 11 - Z * 7], (1.43, 0.069), tips if j % 3 else under, 6)
# Heavy blue wrap, patched below the right arm. Warped seams and
# broad strips of exposed warp break the torn bottom edge of the hem.
b.bone = "Spine"


def tunic(t, v):
    a = t * tau
    y, d, w, h = rows(
        [
            (237, 37, 131, 118),
            (263, 24, 144, 141),
            (324, 14, 171, 161),
            (394, 21, 179, 156),
            (479, 9, 161, 171),
            (551, -7, 151, 157),
            (619, -13, 161, 159),
        ],
        v,
    )
    f = 9 * cos(14 * a - 6 * v) + 4 * sin(27 * a + 7 * v)
    return V(
        (
            389 + (w + f) * sin(a),
            y + 59 * max(0, cos(a)) ** 4 * (1 - v) ** 4,
            d + (h + f) * cos(a),
        )
    )


grid(
    "Wrap",
    tunic,
    81,
    37,
    panel,
    lambda t, v: (347 + 21 * sin(5 * tau * t), 328 + 69 * v),
)
b.bone = "Collar"
for s in (-1, 1):
    path = curve(
        [
            (381 + s * 69, 241, 71),
            (394 + s * 64, 283, 157),
            (413 + s * 31, 334, 188),
            (433 - s * 21, 417, 193),
            (441 - s * 71, 558, 177),
        ]
    )

    def binding(t, v):
        return path(t) + V(
            ((v - 0.5) * 44, 11 * s * (v - 0.5), 6 * sin(14 * v + 4 * t))
        )

    grid("Facing", binding, 31, 13, panel, lambda t, v: (351 + 21 * v, 336 + 41 * t))
    for j in (0, 1):
        line(lambda t: binding(t, j), 2.66, linen if j else ink, 29)
        for i in range(21):
            line(
                lambda t: binding((i + 0.193 + 0.414 * t) / 21, 0.073 + 0.847 * j) + Z,
                1.09,
                suede,
                5,
            )
b.bone = "Root"
for j in range(3):
    for i in range(2):
        line(
            lambda t: V(
                (
                    393 + 174 * sin(t * tau),
                    554
                    + 39 * i
                    + 11 * cos(tau * t * 3 + i)
                    + 4 * cos(31 * t * tau + j * 2.094),
                    22 + (171 + 4 * sin(t * tau * 31 + j * 2.094)) * cos(t * tau),
                )
            ),
            5.67,
            suede if not j else linen,
            157,
        )
p = V((481, 573, 219))
line([p - Z * 69, p], 15, suede, 7)
b.bone = "Knot"
orb(p, 17, 17, 18, hemp, 17)
for i in range(3):
    braid(p + X * (i - 1) * 7, 13, 17, 4.21, linen if i % 2 else suede, 19)
for s in (-1, 1):
    b.bone = "Tie." + str(s)

    def tie(t, v):
        return p + V(
            (
                (t - 0.5) * 19 - 21 * v + 16 * s * v,
                196 * v + 4 * sin(28 * t),
                6 * cos(3 * tau * t) + 14 * cos(9 * v + 2 * s),
            )
        )

    grid("Tie", tie, 13, 27, panel, lambda t, v: (461 + 6 * t, 627 + 74 * v))
    for j in range(13):
        q = tie(j / 13, 1)
        line(
            [q - D * 7, q, q + D * rand(7, 26)],
            (1.61, 0.07),
            linen if j % 3 else hemp,
            6,
        )
b.bone = "Feather"
q = V((499, 591, 221))
path = curve([p, q, q + X * 27 + D * 51 - Z * 11, q + X * 43 + D * 144 - Z * 21])
line(path, (3.11, 0.31), satin, 29)
for s in (-1, 1):
    for i in range(39):
        t = 0.217 + 0.019 * i
        h = path(t)
        line(
            [
                h,
                h + X * s * 14 * sin(pi * t) + D * 16 + Z * 4,
                path(min(1, t + 0.191)) + X * 19 * s * sin(pi * t),
            ],
            (2.36, 0.07),
            satin if i % 3 else under,
            8,
        )
b.bone = "Skirt"


def skirt(t, v):
    a = t * tau
    w = 146 + 51 * v + 13 * cos(a * 17 - v * 6) + 6 * sin(29 * a + v * 7)
    y = 547 + v * 496 + v**4 * (16 * sin(a * 9) + 6 * cos(41 * a) - 11 * cos(a))
    return V((389 + (w + 7) * sin(a) - 19 * v, y, -7 + (w + 21) * cos(a)))


grid(
    "Skirt",
    skirt,
    103,
    37,
    panel,
    lambda t, v: (343 + 44 * sin(6 * tau * t), 816 + 184 * v),
)
for i in range(3):
    line(lambda t: skirt(t, 0.953 + 0.017 * i), 2.13, ink if i % 2 else slate, 97)
for s in (-1, 1):
    b.bone = "Panel." + str(s)

    def flap(t, v):
        a = t * 3.29 - 0.09
        r = 154 + 57 * v + 13 * cos(a * 13 + 7 * v) + 7 * sin(a * 26 - 11 * v)
        return V(
            (
                386 + s * r * sin(a) - 21 * v,
                554 + v * (431 - 33 * s * cos(a) + 6 * cos(27 * a) + 9 * sin(51 * a)),
                5 + r * cos(a),
            )
        )

    grid(
        "Overcoat",
        flap,
        71,
        29,
        panel,
        lambda t, v: (349 + 41 * sin(tau * t * 4), 667 + 289 * v),
    )
    for i in range(37):
        q = flap(i / 37, 1)
        line(
            [flap(i / 37, 0.943), q, q + D * rand(7, 21)],
            (4.31, 0.13),
            slate if i % 3 else suede,
            7,
        )
b.bone = "Scarf"


def scarf(t, v):
    u = t * 2 - 1
    return V(
        (
            383 + (193 + 11 * v) * sin(u * 1.471),
            563 + v * (221 + 41 * cos(4 * t) + 13 * cos(29 * t)),
            16 + (197 + 19 * v) * cos(u * 1.471) + 9 * sin(37 * t + 7 * v),
        )
    )


grid("Sash", scarf, 69, 24, panel, lambda t, v: (344 + 47 * sin(16 * t), 644 + 131 * v))
for i in range(41):
    p = scarf(i / 41, 1)
    line(
        [scarf(i / 41, 0.919), p, p + D * rand(6, 26)],
        (4.71, 0.09),
        slate if i % 3 else suede,
        7,
    )
# Crumbling clay stamped inside a folded grain sack. Preserve the
# squared upper shoulder of the tablet as the combat contact point.
b.bone = "Tablet"


def tabletface(t, v):
    u, w = rows(
        [
            (-61, 21),
            (57, 21),
            (64, 13),
            (64, -11),
            (56, -21),
            (-53, -21),
            (-63, -13),
            (-63, 14),
            (-61, 21),
        ],
        t,
    )
    f = 1.33 * sin(t * 49 + 7 * v) + 1.41 * cos(v * 57 - 19 * t)
    return V((486 + u + 11 * v + f, 298 - 0.16 * u + 188 * v + f, 281 + w + f))


grid(
    "Deed",
    tabletface,
    56,
    29,
    panel,
    lambda t, v: (494 + 41 * sin(t * tau), 318 + 21 * v),
)


def top(t, v):
    u = 118 * t - 59
    return V(
        (
            486 + u + 3 * cos(v * 3),
            299 - 0.16 * u + 1.61 * sin(t * 23),
            281 + 39 * (v - 0.5),
        )
    )


grid("Clay", top, 27, 9, clay)
for i in range(37):
    p = tabletface(rand(0.009, 0.123), rand(0.057, 0.391))
    line([p, p + X * 5 - D * 4, p + X * 13 - D * 3], (0.97, 0.11), hemp, 7)


def sack(t, v):
    a = t * tau
    y, r, h = rows(
        [
            (364, 77, 38),
            (421, 89, 51),
            (465, 84, 44),
            (506, 66, 39),
            (529, 44, 33),
            (541, 1, 1),
        ],
        v,
    )
    f = 7 * sin(11 * a + 9 * v) + 4 * cos(19 * a + 11 * v)
    return V(
        (
            486 + (r + f) * sin(a),
            y - 39 * sin(a) * (1 - v) ** 3 + 5 * cos(a * 4 + 4 * v),
            279 + (h + f) * cos(a),
        )
    )


grid(
    "Barley sack",
    sack,
    71,
    31,
    panel,
    lambda t, v: (526 + 13 * sin(t * tau), 373 + 58 * v),
)
for i in range(5):
    line(lambda t: sack(t, 0.009 + 0.019 * i), 2.14, linen if i % 3 else suede, 57)
for i in range(33):
    p = sack(i / 33, 0.117)
    q = sack(i / 33, 0)
    line([p, q, q - D * rand(3, 11)], (1.71, 0.09), suede, 6)
b.bone = "Flap"
for j in range(3):
    line(
        lambda t: sack(0.127 - 0.163 * t, 0.071 + 0.521 * t)
        + V((3 * sin(57 * t + 2.094 * j), 3 * cos(57 * t + 2.094 * j), 6)),
        3.11,
        hemp if not j else linen,
        49,
    )
p = sack(-0.036, 0.591) + Z * 9
orb(p, 11, 11, 11, suede, 13)
for i in range(19):
    line(
        [p, p + D * 17 + Z * 3, p + D * rand(31, 53) + X * rand(-13, 13)],
        (1.81, 0.11),
        linen if i % 2 else hemp,
        7,
    )
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve(
        [a.lerp(e, -0.33), a, a.lerp(e, 0.557) + X * 17 * s, e, e.lerp(w, 0.149)]
    )
    upper = baton(
        path,
        lambda t, v: (
            61
            + 21 * sin(pi * t)
            + 7 * cos(v * 9 * tau + 6 * t)
            + 4 * sin(v * 17 * tau - 9 * t)
        )
        * min(1, 0.371 + t * 4),
        lambda t, v: (271 + 27 * sin(v * tau), 303 + 128 * t),
        33,
        39,
    )
    for j in (0, 1):

        def band(t, v):
            return path(0.369 + 0.056 * j + 0.13 * v).lerp(
                upper(0.369 + 0.056 * j + 0.13 * v, t), 1.017 + 0.089 * sin(pi * v)
            )

        grid(
            "Mending",
            band,
            51,
            7,
            panel,
            lambda t, v: (259 + 21 * sin(t * tau), 337 + 33 * v),
        )
        line(lambda t: band(t, 0.37), 2.13, ink, 47)
        for i in range(26):
            line(lambda t: band((i + 0.613 * t) / 26, 0.31 + 0.121 * t), 1.29, linen, 6)
    b.bone = "Forearm" + k
    path = curve([e, e.lerp(w, 0.559) - D * 11, w])
    lower = baton(
        path,
        lambda t, v: 59 - 36 * t + 4.19 * cos(9 * tau * v - t * 3),
        lambda t, v: (457 + 14 * sin(tau * v), 397 + 32 * t),
        23,
        27,
    )
    b.bone = "Sleeve" + k

    def cuff(t, v):
        a = t * tau
        r = 73 + 14 * v + 7 * cos(11 * a + 9 * v) + 4 * sin(23 * a - 4 * v)
        u = 0.756 + 0.079 * s + 0.117 * sin(a * 3) + 0.067 * cos(a * 7)
        return path(u * v) + V(
            (s * r * sin(a), 36 * v + (r + 33 * v) * cos(a), 12 * cos(a))
        )

    grid(
        "Cowl",
        cuff,
        73,
        24,
        panel,
        lambda t, v: (289 + 31 * sin(t * tau), 431 + 129 * v),
    )
    for j in range(3):
        line(lambda t: cuff(t, 0.889 + 0.051 * j), 1.97, ink if not j else slate, 69)
    for i in range(59):
        p = cuff(i / 59, 1)
        line(
            [cuff(i / 59, 0.946), p, p + D * rand(6, 43) + Z * rand(2, 17)],
            (2.11, 0.11),
            linen if i % 4 == 0 else slate,
            7,
        )
    b.bone = "Hand" + k
    p = V((446, 413, 341)) if s < 0 else V((497, 511, 321))
    path = curve([w + X * 23 * s, w, p, p - X * 21 * s])
    baton(
        path,
        lambda t, v: (22 + 9 * sin(t * pi) + 2.63 * cos(7 * tau * v + 3 * t))
        * (1 - t**7),
        lambda t, v: (454 + 16 * sin(tau * v), 389 + 43 * t),
        19,
        17,
    )
    for j in range(5):
        start = p + D * (j - 1.5) * 11
        mid = start - X * 19 * s + Z * 4 - D * 7
        end = mid - X * 16 * s - Z * 11 - D * 4
        if j == 4:
            start = w - D * 14
            mid = start + Z * 13 - D * 14
            end = mid - X * 19 * s - Z * 9
        path = curve([w.lerp(start, 0.361), start, mid, end])
        baton(
            path,
            lambda t, v: 8.67 - 4 * t + 1.11 * sin(t * 13 + v * tau * 4),
            lambda t, v: (461 + 11 * sin(tau * v), 401 + 11 * t),
            19,
            11,
        )
        line([mid + Z * 5, end, end - Z * 9 - X * 5 * s], (4.41, 0.071), claw, 11)
        for i in range(9):
            r = path(rand(0.091, 0.601)) + Z * 6 + X * rand(-4, 4)
            line([r, r - X * 11 * s + Z * 3], (1.04, 0.11), under if i % 3 else tips, 5)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    line([a - D * 23, a, e], (39, 31), ink, 18, 14)
    b.bone = "Calf" + k
    path = curve([e - D * 11, e, e.lerp(w, 0.697) - Z * 21, w])
    baton(
        path,
        lambda t, v: 33 - 13 * t + 3.61 * cos(v * tau * 9 + 3 * t),
        lambda t, v: (318 + 17 * sin(tau * v), 913 + 44 * t),
        21,
        19,
    )
    b.bone = "Foot" + k
    path = curve(
        [w - D * 23, w, w + V((7, 1127 - w.y, 19)), w + V((23, 1137 - w.y, 71))]
    )
    heel = baton(
        path,
        lambda t, v: 23.21 + 6.66 * t + 1.11 * sin(tau * v * 9),
        lambda t, v: (303 + 11 * sin(tau * v), 1107 + 27 * t),
        24,
        19,
    )
    for i in range(5):
        u = i - 2
        p = w + V((31 + u * 14, 1133 - w.y, 69))
        q = p + V((13 + u * 3, 8, 42 - 7 * abs(u)))
        path = curve([p - Z * 24, p, p.lerp(q, 0.513) - D * 3, q, q + Z * 7])
        baton(
            path,
            lambda t, v: (11.71 - 2.61 * t) * (1 - t**9),
            lambda t, v: (303 + 11 * sin(tau * v), 1126 + 21 * t),
            19,
            13,
        )
        nail = V((q.x + 6, 1151, q.z + 13))
        line([q - D * 2, q.lerp(nail, 0.41) - D * 3, nail], (6.11, 0), claw, 11, 8)

    # Woven reed soles with three-strand crossings.
    def sole(t, v):
        u = sin(t * tau)
        f = cos(t * tau)
        return V((w.x + 23 + 24 * f + u * 49 * v, 1156, w.z + 51 + v * f * 84))

    for i in range(11):
        line(lambda t: sole(t, (i + 0.41) / 11), 5.11, hemp if not i % 3 else suede, 47)
    for i in range(3):
        line(
            lambda t: sole(t, 1)
            + D * 3 * cos(37 * t * tau + i * tau / 3)
            + X * 3 * sin(37 * t * tau + i * tau / 3),
            4.89,
            linen if i else suede,
            171,
        )
    for j in range(4):
        for i in range(3):

            def reed(t):
                a = pi * t
                f = i * tau / 3 + tau * 11 * t
                return V(
                    (
                        w.x + 16 + 12 * j + 49 * cos(a) + 3 * cos(f),
                        1155 - (69 - 9 * j) * sin(a) - 3 * sin(f),
                        w.z + 11 + 25 * j + 27 * (-1) ** j * cos(a),
                    )
                )

            line(reed, 4.47, linen if i else suede, 71)
    for j in range(3):
        line(
            lambda t: w
            + V(
                (
                    (34 + 4 * cos(t * tau * 17 + j * 2.094)) * sin(t * tau),
                    13 + 3 * sin(17 * t * tau + j * 2.094),
                    37 * cos(t * tau),
                )
            ),
            5.11,
            linen if j else suede,
            83,
        )
finish(body, rig, None)
groups = body.vertex_groups

groups.new(name="Hem")
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1164 - v.co.z * S
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    s = 1 if label.endswith(".1") else -1
    if label in ("Spine", "Collar") and y > 341:
        other = "Root"
        t = (y - 341) / 138
    elif (
        (label.startswith("Panel.") or label == "Skirt") and v.co.y > -0.071 and y > 671
    ):
        other = "Hem"
        t = min(1, (y - 671) / 314) * min(1, (v.co.y + 0.071) / 0.276)
    elif label.startswith("Panel.") or label in ("Scarf", "Skirt"):
        other = "Root"
        t = (671 - y) / 221
    elif label.startswith("Forearm."):
        other = label.replace("Forearm.", "Hand.")
        w = world(arms[s][-1])
        t = (0.123 - (v.co - w).length) / 0.073
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=107, Move=51, Attack=93, Hit=26, Victory=104, Yield=81)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.197, 0.289, 0.357, 0.517)
    turn = beat("Idle", 0.443, 0.738, 0.843, 0.997)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 93, b / 93, c / 93, d / 93)

    sight = act(0, 14, 21, 36)
    load = act(9, 25, 28, 39)
    drive = act(23, 41, 47, 76)
    point = act(29, 42, 42, 59)
    recoil = act(47, 58, 63, 85)
    flinch = beat("Hit", 0, 0.191, 0.273, 0.542)
    duck = beat("Hit", 0.173, 0.44, 0.603, 0.989)
    measure = beat("Victory", 0, 0.22, 0.31, 0.526)
    glory = beat("Victory", 0.208, 0.467, 0.681, 0.947)
    trip = beat("Yield", 0, 0.121, 0.179, 0.363)
    sink = beat("Yield", 0.137, 0.617)
    fold = beat("Yield", 0.401, 0.931)
    shift = V(
        (
            0.007 * breath
            + 0.037 * step
            + 0.019 * sight
            + 0.051 * load
            - 0.052 * drive
            + 0.027 * recoil
            - 0.077 * flinch
            + 0.032 * duck
            - 0.061 * measure
            + 0.048 * glory
            - 0.094 * trip
            + 0.083 * sink,
            0.009 * breath
            - 0.007 * sniff
            - 0.017 * step
            + 0.041 * sight
            + 0.061 * load
            - 0.489 * drive
            - 0.041 * recoil
            + 0.099 * flinch
            - 0.032 * duck
            - 0.042 * measure
            + 0.017 * glory
            + 0.047 * trip
            - 0.092 * sink,
            -0.004 * abs(breath)
            - 0.004 * sniff
            - 0.023 * rock
            - 0.027 * step**2
            - 0.011 * sight
            - 0.053 * load
            - 0.168 * drive
            - 0.017 * recoil
            - 0.019 * flinch
            - 0.081 * duck
            - 0.039 * measure
            - 0.011 * glory
            - 0.033 * trip
            - 0.221 * sink
            - 0.051 * fold,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.027 * breath
        + 0.049 * sniff
        - 0.061 * turn
        - 0.067 * step
        - 0.039 * sight
        - 0.167 * load
        + 0.311 * drive
        + 0.103 * recoil
        - 0.219 * flinch
        + 0.202 * duck
        + 0.174 * measure
        - 0.188 * glory
        - 0.071 * trip
        + 0.216 * sink
        + 0.113 * fold
    )
    yaw = (
        -0.147 * turn
        + 0.107 * step
        - 0.193 * sight
        + 0.161 * load
        - 0.203 * drive
        + 0.214 * recoil
        - 0.261 * flinch
        + 0.119 * duck
        - 0.163 * measure
        + 0.146 * glory
        + 0.141 * trip
        - 0.19 * fold
    )
    spine = (
        Q(Z, yaw)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.061 * step
            - 0.136 * load
            + 0.103 * drive
            - 0.108 * flinch
            + 0.107 * glory
            - 0.114 * sink,
        )
    )
    key("Spine", spine)
    key(
        "Collar",
        Q(
            X,
            0.023 * breath
            + 0.061 * step
            + 0.054 * sight
            - 0.073 * drive
            + 0.087 * flinch
            - 0.04 * glory
            + 0.049 * sink,
        ),
    )
    key(
        "Head",
        Q(
            Z,
            -0.079 * sniff
            - 0.63 * turn
            + 0.091 * step
            - 0.163 * sight
            - 0.317 * load
            - 0.184 * drive
            - 0.291 * recoil
            + 0.213 * flinch
            - 0.197 * duck
            - 0.106 * measure
            - 0.41 * glory
            + 0.291 * fold,
        )
        @ Q(
            X,
            0.026 * breath
            + 0.054 * sniff
            + 0.083 * turn
            + 0.032 * step
            + 0.097 * sight
            + 0.119 * load
            - 0.242 * drive
            + 0.151 * recoil
            - 0.124 * flinch
            + 0.153 * duck
            + 0.201 * measure
            - 0.111 * glory
            + 0.196 * fold,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.017 * breath
            + 0.083 * sniff * (1 + 0.49 * sin(9 * p))
            + 0.031 * step
            + 0.102 * drive
            + 0.131 * flinch
            + 0.076 * measure
            + 0.129 * glory
            + 0.091 * fold,
        ),
    )
    key(
        "Nose",
        Q(
            X,
            0.042 * breath
            + 0.119 * sniff * sin(9 * p)
            + 0.073 * step
            + 0.121 * sight
            + 0.087 * drive
            + 0.094 * flinch
            + 0.161 * glory
            - 0.103 * sink,
        ),
    )
    key(
        "Knot",
        Q(
            Y,
            0.071 * breath
            + 0.091 * step
            - 0.114 * load
            + 0.163 * drive
            - 0.127 * flinch
            + 0.133 * glory
            - 0.128 * fold,
        ),
    )
    key(
        "Feather",
        Q(
            X,
            0.084 * breath
            + 0.151 * step
            + 0.121 * load
            - 0.216 * drive
            + 0.177 * flinch
            - 0.117 * glory
            + 0.182 * fold,
        ),
    )
    key(
        "Scarf",
        Q(
            X,
            0.028 * breath
            + 0.091 * step
            + 0.114 * drive
            + 0.119 * flinch
            - 0.127 * glory
            + 0.173 * sink,
        ),
        Z * (0.047 * drive + 0.041 * sink),
    )
    lift = -shift[2]
    key(
        "Skirt",
        Q(X, 0.031 * step + 0.113 * drive + 0.051 * recoil + 0.127 * sink),
        Z * lift,
    )
    key("Hem", Q(X, 0.026 * step + 0.376 * drive + 0.171 * sink), Z * lift)
    blink = (
        beat("Idle", 0.321, 0.349, 0.358, 0.391)
        + act(23, 25, 26, 29)
        + beat("Hit", 0, 0.11, 0.331, 0.441)
        + beat("Victory", 0.21, 0.24, 0.25, 0.277)
        + fold
    )
    angle = (
        Q(
            Z,
            0.127 * turn
            + 0.063 * step
            - 0.231 * sight
            + 0.323 * load
            - 0.173 * point
            + 0.147 * recoil
            - 0.181 * flinch
            - 0.271 * measure
            + 0.196 * glory
            - 0.175 * fold,
        )
        @ Q(
            X,
            0.027 * breath
            + 0.067 * step
            - 0.191 * sight
            + 0.156 * load
            + 1.099 * point
            + 0.319 * recoil
            - 0.141 * flinch
            - 0.26 * measure
            + 0.124 * glory
            + 0.312 * fold,
        )
        @ Q(
            Y,
            0.056 * sniff
            + 0.084 * step
            - 0.233 * sight
            + 0.391 * load
            - 0.157 * point
            + 0.209 * recoil
            + 0.191 * flinch
            - 0.294 * measure
            - 0.183 * glory
            + 0.442 * fold,
        )
    )
    carry = (
        world(tablet)
        + shift
        + V(
            (
                0.017 * step
                - 0.116 * sight
                + 0.069 * load
                - 0.089 * recoil
                - 0.143 * flinch
                - 0.127 * measure
                - 0.079 * glory
                - 0.189 * fold,
                0.027 * step
                + 0.041 * sight
                + 0.081 * load
                + 0.019 * recoil
                + 0.097 * flinch
                - 0.046 * measure
                - 0.056 * glory
                + 0.083 * fold,
                0.019 * breath
                + 0.037 * step
                + 0.14 * sight
                + 0.083 * load
                - 0.13 * recoil
                + 0.091 * flinch
                - 0.091 * duck
                + 0.112 * measure
                + 0.387 * glory
                - 0.123 * fold,
            )
        )
    )
    goal = V((0, -1.55, 1.32)) - angle @ (world(corner) - world(tablet))
    carry = carry.lerp(goal, point)
    key("Tablet", angle, carry - world(tablet))
    key(
        "Flap",
        Q(
            X,
            0.041 * breath
            + 0.139 * step
            + 0.147 * load
            - 0.281 * point
            + 0.216 * recoil
            + 0.186 * flinch
            - 0.143 * measure
            + 0.197 * glory
            - 0.144 * fold,
        ),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.047 * breath
                    + 0.159 * sniff
                    - 0.146 * turn
                    + 0.097 * step
                    - 0.123 * load
                    + 0.171 * drive
                    - 0.137 * recoil
                    + 0.19 * flinch
                    - 0.119 * measure
                    + 0.133 * glory
                    + 0.111 * fold
                ),
            ),
        )
        key(
            "Lid" + k,
            Q(
                X,
                0.059 * sniff
                + 0.069 * step
                + 0.123 * drive
                + 0.136 * duck
                + 0.097 * glory
                - 0.171 * blink,
            ),
            -Z * (0.019 * blink),
        )
        key(
            "Whisker" + k,
            Q(
                Y,
                s
                * (
                    0.067 * breath
                    + 0.123 * sniff * sin(6 * p)
                    + 0.071 * step
                    - 0.164 * load
                    + 0.126 * drive
                    + 0.137 * flinch
                    - 0.123 * glory
                    + 0.193 * fold
                ),
            ),
        )
        key(
            "Sleeve" + k,
            Q(
                X,
                0.037 * breath
                + 0.036 * turn
                + 0.079 * step
                - 0.151 * load
                + 0.114 * drive
                + 0.127 * flinch
                - 0.163 * glory
                - 0.131 * sink,
            ),
        )
        key(
            "Tie" + k,
            Q(
                Y,
                s
                * (
                    0.084 * breath
                    + 0.149 * step
                    - 0.211 * load
                    + 0.319 * drive
                    + 0.121 * flinch
                    - 0.314 * glory
                    - 0.236 * fold
                ),
            ),
        )
        key(
            "Panel" + k,
            Q(
                Y,
                s
                * (
                    -0.017 * breath
                    + 0.033 * step
                    - 0.067 * drive
                    + 0.053 * flinch
                    - 0.053 * glory
                    - 0.069 * fold
                ),
            )
            @ Q(
                X,
                0.039 * step
                - 0.116 * drive
                + 0.057 * recoil
                + 0.036 * flinch
                - 0.079 * fold,
            ),
            Z * (lift + 0.049 * drive + 0.029 * flinch),
        )
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                target = carry + angle @ (w - world(tablet))
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.091 * s * step - 0.578 * act(19, 38, 54, 78) * (s < 0),
                        0.083 * max(0, -s * step)
                        + 0.092 * (act(19, 28, 29, 38) + act(54, 67, 68, 78)) * (s < 0),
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
            if d > u.length + v.length + 0.005:
                print("reach", name, t, s, up, d - u.length - v.length)


bake(rig, counts.values(), pose)
