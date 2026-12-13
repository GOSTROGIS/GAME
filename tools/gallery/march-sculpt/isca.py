"""Isca Peat. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the river cord, map cases and otter tail independently.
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
    "Isca Peat", bpy.data.armatures.new("Surveyor of summer banks")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new("Floodplain", bpy.data.meshes.new("Isca Peat"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1977)
rand = rng.uniform
panel = paint(
    "Isca Peat's register",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/isca_peat.png",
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
S = 550


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1179 - y) / S))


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
root = (383, 539, -7)
cage = (384, 321, 13)
neck = (379, 132, 58)
arms = {
    -1: ((291, 283, 67), (213, 414, 206), (362, 463, 301)),
    1: ((465, 279, -33), (496, 464, 61), (554, 409, 241)),
}
legs = {
    -1: ((321, 534, 24), (293, 809, 94), (251, 1118, 97)),
    1: ((435, 539, -52), (447, 833, 11), (431, 1118, -61)),
}
cord = (562, 410, 261)
ears = {-1: (329, 64, 96), 1: (428, 59, 41)}
tail = [
    (361, 634, -134),
    (313, 789, -211),
    (264, 916, -229),
    (198, 1028, -219),
    (142, 1076, -168),
    (86, 1098, -86),
    (26, 1116, 7),
]
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (422, 118, 152), "Head")
joint("Nose", (427, 91, 163), "Head")
joint("Medal", (429, 246, 137), "Spine")
joint("Cord", cord)
for i in range(7):
    joint(
        "Rush." + str(i),
        (614, 408 + i * 49, 288),
        "Cord" if not i else "Rush." + str(i - 1),
    )
joint("Cases", (271, 518, 117), "Root")
joint("Stays", (425, 316, 139), "Spine")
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
    joint("Lid" + k, (419 + s * 32, 72, 133), "Head")
    joint("Whisker" + k, (425 + s * 18, 107, 156), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Cord")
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
silk = enamel("Loden", (0.048, 0.042, 0.015))
hemp = enamel("Cord", (0.153, 0.051, 0.013))
linen = enamel("Weft", (0.276, 0.159, 0.081))
suede = enamel("Suede", (0.113, 0.051, 0.021))
soot = enamel("Hob black", (0.026, 0.016, 0.012), 0.51, 0.481)


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


velvet = enamel("Forest velvet", (0.014, 0.027, 0.011), 0, 0.744)


# The otter's brow is broad, its ears lie close to the crown.
def skull(x, y, d):
    a = 0.506
    return V(
        (
            379 + 0.79 * (x * cos(a) + d * sin(a)),
            18 + 0.693 * y - 0.047 * x,
            64 + 0.795 * (d * cos(a) - x * sin(a)),
        )
    )


b.bone = "Spine"


def nape(t, v):
    x, y, z, r, h = rows(
        [
            (381, 71, 64, 39, 39),
            (377, 109, 54, 57, 58),
            (365, 167, 41, 62, 67),
            (366, 224, 31, 81, 87),
            (381, 276, 31, 84, 94),
        ],
        v,
    )
    a = tau * t
    return V((x + r * sin(a), y, z + h * cos(a) + 2.51 * sin(17 * a + 3 * v)))


grid("Neck", nape, 59, 23, panel, lambda t, v: (349 + 39 * sin(t * tau), 128 + 57 * v))
for i in range(193):
    t = rand(-0.427, 0.427)
    v = rand(0.233, 0.716)
    p = nape(t, v)
    q = nape(t + 0.03, v + 0.157)
    line(
        [p, p.lerp(q, 0.47) + Z * 4, q + Z * 7],
        (rand(0.81, 1.71), 0.031),
        [satin, under, tips, hair][i % 4] if abs(t) < 0.137 else tips,
        6,
    )
b.bone = "Head"


def visage(t, v):
    a = t * tau
    y, d, r, h = rows(
        [
            (39, -11, 1, 1),
            (43, -9, 31, 37),
            (52, -7, 61, 58),
            (70, -4, 79, 77),
            (87, -1, 91, 91),
            (103, 7, 99, 99),
            (119, 13, 106, 104),
            (139, 11, 107, 101),
            (158, 8, 99, 94),
            (176, 14, 86, 89),
            (193, 7, 69, 77),
            (202, 3, 44, 41),
            (208, 2, 1, 1),
        ],
        v,
    )
    x = r * sin(a)
    u = abs(x)
    brow = 6.91 * peak(u, 53, 23) * peak(y, 76, 7)
    hollow = -9.81 * peak(u, 52, 16) * peak(y, 86, 8)
    cheek = 7.31 * peak(u, 57, 27) * peak(y, 117, 16)
    jowl = 6.43 * peak(u, 37, 11) * peak(y, 136, 19)
    nose = 21 * peak(u, 3, 23) * peak(y, 99, 21)
    return skull(
        x,
        y,
        d
        + h * cos(a)
        + max(0, cos(a)) ** 0.446 * (brow + hollow + cheek + jowl + nose),
    )


def guard(t, v):
    p = visage(t, v)
    a = tau * t
    f = max(0, min(1, (cos(a) + 0.23) / 0.791))
    return (
        blend(
            346 + 17 * sin(a * 4),
            min(p.x, 411) if p.x < 411 else 411 - (p.x - 411) * 1.76,
            f,
        ),
        blend(93 + 21 * v, max(54, min(146, p.y)), f),
    )


grid("Surveyor", visage, 137, 81, panel, guard)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"
    for i in range(192):
        u = rand(0.11, 0.341) * s
        v = rand(0.096, 0.819)
        p = visage(u, v)
        q = visage(u + s * 0.031, v + 0.093)
        line(
            [p, p.lerp(q, 0.517) + X * s * 3, q + X * s * 6],
            (rand(0.451, 1.41), 0.069),
            [hair, fur, under, tips][i % 4],
            6,
        )

    def orbit(t, v):
        u = 2 * t - 1
        return skull(
            s * (52 + 12 * u),
            86 - 0.81 * u + (v - 0.5) * 13.42 * sin(t * pi) ** 0.57,
            72 - 8.36 * u - 5.77 * u * u,
        )

    grid("Eye", orbit, 24, 11, black)

    def iris(t, v):
        x = 6.92 * sin(t * tau) * v
        y = 6.36 * cos(t * tau) * v
        return skull(s * (52 + x), 85.93 + y, 74.51 - 0.79 * x - 2.41 * v * v)

    grid("Iris", iris, 31, 9, amber)
    grid("Pupil", lambda t, v: iris(t, 0.813 * v) + Z * 0.61, 23, 9, jet)
    orb(iris(0.947, 0.477) + Z * 1.19, 0.931, 0.981, 0.946, flare, 11)
    for j in (0, 1):
        b.bone = "Head" if j else "Lid" + k

        def lid(t, v):
            return orbit(t, j) + V(
                (
                    s * v * (2 * t - 1) * 4.41,
                    (2 * j - 1) * v * 8.91,
                    1.71 - 7.11 * v + 2.33 * sin(pi * v),
                )
            )

        grid("Lid", lid, 23, 7, panel, lambda t, v: (358 + 11 * t, 63 + 18 * j + v * 3))
        line(
            lambda t: lid(t, 0),
            lambda t: 1.41 * sin(pi * t) ** 0.53,
            black if not j else tips,
            21,
        )
        line(
            lambda t: lid(t, 0.436),
            lambda t: 1.27 * sin(pi * t) ** 0.44,
            fur if not j else under,
            21,
        )
    b.bone = "Ear" + k

    def pinna(t, v):
        a = t * tau
        return skull(
            s * (78 + 18 * cos(a) * v),
            68 + 19 * sin(a) * v,
            7 + 13 * cos(a) * s + 17 * v * v,
        )

    grid(
        "Ear",
        pinna,
        31,
        11,
        panel,
        lambda t, v: (311 + 11 * cos(t * tau) * v, 79 + 14 * sin(t * tau) * v),
    )
    for i in range(3):
        line(
            lambda t: pinna(t, 0.76 + 0.093 * i),
            3.01 - i * 0.73,
            tips if i % 2 == 0 else under,
            29,
        )
    for i in range(23):
        p = pinna(i / 23, 1)
        line([p, p - D * 4 + X * s * 7], (0.961, 0.037), fur if i % 3 else satin, 5)
b.bone = "Head"


def cleft(t, v):
    return skull(
        24 * (t * 2 - 1),
        152 + (v - 0.5) * 5.61 * sin(pi * t) ** 0.567,
        111 - 14 * (2 * t - 1) ** 2,
    )


grid("Mouth", cleft, 19, 9, black)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"

    def pad(t, v):
        a = tau * t
        x = s * (19 + 21.11 * sin(a) * sin(pi * v))
        return skull(x, 124 - 28 * cos(pi * v), 102 + 29 * cos(a) * sin(pi * v))

    grid(
        "Muzzle",
        pad,
        33,
        23,
        panel,
        lambda t, v: (398 + 9 * sin(t * tau), 113 + 13 * v),
    )
    for j in range(53):
        u = rand(-0.11, 0.246)
        v = rand(0.244, 0.719)
        p = pad(u, v)
        line(
            [p, p + X * s * 4 + Z * 2, pad(u + 0.071, v + 0.129) + X * s * 4],
            (0.931, 0.039),
            under if j % 3 else tips,
            6,
        )
    b.bone = "Whisker" + k
    for j in range(19):
        p = pad(rand(0.033, 0.171), rand(0.249, 0.557))
        q = p + V((s * rand(66, 127), rand(-18, 39), rand(-13, 44)))
        line(
            [
                p,
                p.lerp(q, 0.31) - D * 11 + Z * 4,
                p.lerp(q, 0.61) - D * 13 + Z * 9,
                q,
                q + X * s * 13 - D * 11,
                q + X * s * 11 - D * 26,
            ],
            (0.62, 0.036),
            satin if j % 3 else linen,
            14,
        )
        orb(p, 1.13, 1.18, 1.33, tips, 6)
b.bone = "Head"
b.bone = "Nose"


def nosepad(t, v):
    a = t * tau
    return skull(
        24 * sin(a) * sin(pi * v),
        103 - 17 * cos(pi * v),
        122 + 14 * cos(a) * sin(pi * v),
    )


grid("Nose", nosepad, 31, 21, panel, lambda t, v: (422 + 9 * sin(t * tau), 87 + 8 * v))
for s in (-1, 1):
    p = skull(s * 14, 105, 134)
    orb(p, 6, 4.74, 4.68, black, 13)
    line(
        [p - X * s * 7 - D, p - X * s * 3 - D * 6, p + X * s * 6 - D * 3],
        (2.43, 0.96),
        hair,
        11,
    )
line(
    [skull(0, 110, 133), skull(0, 125, 132), skull(0, 147, 121)], (2.91, 1.21), hair, 11
)
b.bone = "Jaw"
for j in range(41):
    p = skull(rand(-23, 23), rand(163, 171), rand(93, 107))
    line([p, p + D * 9 - Z * 7], (1.31, 0.089), tips if j % 3 else under, 6)
# Coat cut away over a fan of pleats. Map tubes ride under the near elbow.
b.bone = "Spine"


def tunic(t, v):
    a = t * tau
    x, y, z, r, h = rows(
        [
            (368, 172, 43, 65, 68),
            (371, 215, 37, 101, 93),
            (379, 242, 24, 124, 111),
            (381, 269, 23, 132, 119),
            (383, 309, 28, 126, 122),
            (383, 354, 22, 111, 101),
            (381, 391, 16, 98, 96),
            (383, 469, 7, 113, 104),
            (383, 514, 1, 113, 96),
        ],
        v,
    )
    f = 3.31 * cos(a * 11 + v * 7) + 1.66 * sin(a * 23 - v * 4)
    return V((x + (r + f) * sin(a), y, z + (h + f) * cos(a)))


grid(
    "Loden", tunic, 67, 38, panel, lambda t, v: (359 + 17 * sin(t * tau), 262 + 136 * v)
)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Mantle" + k
    a = V(arms[s][0])

    def epaulet(t, v):
        return a + V(
            (s * (-59 + 98 * t), -51 + 28 * t**3 + 21 * (v * 2 - 1) ** 2, 111 * v - 57)
        )

    grid("Epaulet", epaulet, 24, 13, panel, lambda t, v: (302 + 39 * t, 216 + 12 * v))
    line(lambda t: epaulet(t, 0.95), 2.1, hemp, 24)
    orb(epaulet(0.156, 0.571), 5, 4, 5, brass)
    b.bone = "Stays"

    def fold(t, v):
        p = curve(
            [
                (376 + s * 64, 164, 66),
                (373 + s * 79, 221, 122),
                (406 + s * 69, 278, 144),
                (432 + s * 4, 338, 143),
            ]
        )(t)
        return p + V(
            (
                s * v * (13 + 26 * sin(3 * pi * t) ** 2),
                12 * v,
                11 * sin(pi * v) - 27 * v * v,
            )
        )

    grid(
        "Notched collar", fold, 33, 13, panel, lambda t, v: (365 + 21 * v, 309 + 41 * t)
    )
    line(lambda t: fold(t, 0.97), 1.66, hemp, 41)
    for i in range(21):
        line(lambda u: fold((i + u * 0.49) / 21, 0.876) + Z, 1.01, linen, 4)
for j in range(3):
    line(
        lambda t: V(
            (
                394 + 41 * t + 7 * sin(23 * t + j * tau / 3),
                217 + 89 * t,
                119 + 24 * sin(pi * t) + 7 * cos(23 * t + j * tau / 3),
            )
        ),
        4.16,
        dentin,
        47,
    )


def buckle(p, w, h):
    x, y, z = p
    for s in (-1, 1):
        line(
            [(x - w * s, y + h, z), (x - w * s, y - h, z), (x + w * s, y - h, z)],
            1.94,
            brass,
            14,
        )
    line([p, p + X * (w + 4) + Z * 2], 1.68, gold, 7)


for i in range(2):
    b.bone = "Stays"

    def belt(t, v):
        a = t * tau
        return V(
            (
                383 + (117 - 11 * i) * sin(a),
                324 + i * 62 + 21 * v,
                23 + (143 - 29 * i) * cos(a),
            )
        )

    grid(
        "Clasp",
        belt,
        61,
        7,
        panel,
        lambda t, v: (379 + 21 * sin(t * tau), 391 + 11 * v),
    )
    for j in (0, 1):
        line(lambda t: belt(t, j), 1.12, hemp, 51)
    b.bone = "Medal" if not i else "Stays"
    buckle(belt(0.071, 0.5) + Z * 6, 13, 11)
    for j in range(5):
        orb(belt(-j * 0.027, 0.5) + Z * 2, 2, 2, 2, gold)
b.bone = "Skirt"


def petticoat(t, v):
    a = t * tau
    f = (7 + 11 * v) * cos(a * 27 + 2 * v) + 3 * sin(a * 43)
    r = 89 + 87 * v + f
    return V(
        (383 + r * sin(a), 412 + 647 * v + 4 * v * cos(a * 7), r * cos(a) - 31 * v)
    )


grid(
    "Pleats",
    petticoat,
    147,
    41,
    panel,
    lambda t, v: (433 + 17 * sin(t * tau * 13), 557 + 479 * v),
)
line(lambda t: petticoat(t, 0.979), 2.01, hemp, 187)
for s in (-1, 1):
    b.bone = "Panel." + str(s)

    def coat(t, v):
        a = s * (0.033 + 3.19 * t + 0.431 * v * (1 - t))
        r = 123 + 123 * v + 6 * sin(a * 9 + v * 3) + 5 * cos(a * 17 - 3 * v)
        return V(
            (
                381 + 44 * (1 - t) ** 3 + r * sin(a),
                396 + (571 - 91 * t + 7 * cos(11 * a) + 4 * sin(41 * a)) * v,
                r * cos(a) - 33 * v + 11,
            )
        )

    grid(
        "Split tails",
        coat,
        89,
        43,
        panel,
        lambda t, v: (319 + 12 * sin(3 * t * tau), 749 + 164 * v),
    )
    for j in (0.01, 0.019):
        line(lambda v: coat(j, v), 1.16, hemp, 44)
    for j in range(127):
        t = rand(0.003, 0.99)
        p = coat(t, 0.981)
        line(
            [p, coat(t, 1), coat(t, 1) + D * rand(1, 19)],
            (rand(0.76, 2.46), 0.01),
            linen if j % 5 == 0 else silk,
            5,
        )
b.bone = "Train"


def strap(t, v):
    p = curve([(431, 326, 181), (365, 456, 167), (291, 526, 162), (227, 633, 144)])(t)
    return p + V((18 * v, 13 * v, 4 * sin(pi * v)))


grid("Map strap", strap, 34, 7, panel, lambda t, v: (287 + 9 * v, 513 + 41 * t))
for j in (0, 1):
    line(lambda t: strap(t, j), 1.42, hemp, 31)
b.bone = "Cases"
for i in range(2):

    def tube(t, v):
        return V(
            (
                226 + i * 47 + 23 * sin(t * tau) - 42 * v,
                536 + i * 17 + 174 * v,
                157 + 24 * cos(t * tau) + 14 * v,
            )
        )

    grid(
        "Vellum",
        tube,
        33,
        21,
        panel,
        lambda t, v: (217 + 11 * sin(t * tau), 551 + 133 * v),
    )
    for j in (0.013, 0.137, 0.321, 0.943, 0.99):
        line(lambda t: tube(t, j), 4.71, brass if j < 0.2 else suede, 31, 7)
    for j in (0, 1):
        p = tube(0.25, j) - X * 23
        orb(p, 24, 8, 24, suede, 19)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve(
        [a.lerp(e, -0.213), a, a.lerp(e, 0.497) + X * s * 7, e, e.lerp(w, 0.109)]
    )
    upper = baton(
        path,
        lambda t, v: 45
        + 8 * sin(pi * t)
        + 5 * sin(11 * tau * v + 4 * t)
        + 4.61 * cos(31 * t + 5 * tau * v),
        lambda t, v: (293 + 9 * sin(tau * v), 318 + 51 * t),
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
        lambda t, v: 46 - 19 * t + 4 * cos(7 * tau * v + 4 * t),
        lambda t, v: (264 + 9 * sin(v * tau), 381 + 33 * t),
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
        lambda t, v: (311 + 13 * sin(t * tau), 436 + 19 * v),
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
    buckle(lower(0.461, 0.151), 11, 11)
    b.bone = "Hand" + k
    m = V((407, 475, 337) if s < 0 else (585, 399, 285))
    path = curve([w - Z * 27, w, m, m + X * 13])
    wrist = baton(
        path,
        lambda t, v: (23.74 + 3.11 * sin(pi * t) + 1.91 * cos(v * tau * 11 + t * 3))
        * (1 - t**7),
        lambda t, v: (389 + 13 * sin(v * tau), 462 + 21 * t),
        22,
        17,
    )
    orb(w, 21, 19, 21, tips, 13)
    for i in range(4):
        p = m + D * (i - 1.5) * 11
        path = curve(
            [
                w.lerp(p, 0.276),
                p + Z * 8,
                p + X * 16 + Z * 17,
                p + X * 28 + Z * 9,
                p + X * 31 - Z * 9,
            ]
        )
        baton(
            path,
            lambda t, v: (7.47 - 0.61 * t + 0.74 * cos(t * 11)) * (1 - t**14),
            lambda t, v: (407 + 7 * sin(v * tau), 463 + 17 * t),
            19,
            9,
        )
        orb(path(0.941), 4, 4, 6, nail)
    line([w, m - D * 16, m + X * 21 - D * 19 - Z * 17], (14, 7), tips, 15, 9)


def rope(path, n=41):
    for j in range(3):

        def strand(t):
            a = 37 * t + j * tau / 3
            return path(t) + V((3 * cos(a), 3 * cos(a + 0.5), 3 * sin(a)))

        line(strand, 2.47, [linen, hemp, dentin][j], n, 7)


def knot(p):
    orb(p, 7, 8, 7, dentin)
    for j in range(2):
        line(
            lambda t: p
            + V((8 * sin(t * tau), 7 * sin(t * tau + 1.6 * j), 8 * cos(t * tau))),
            2.41,
            linen,
            15,
        )


b.bone = "Cord"
for i in range(3):
    rope(
        curve(
            [
                (421, 473, 345),
                (382 + i * 7, 562, 354),
                (408, 614 - i * 17, 376),
                (451, 575 - i * 8, 369),
                (427 + i * 7, 469, 338),
            ]
        ),
        64,
    )
path = curve(
    [
        (413, 472, 345),
        (465, 511, 356),
        (512, 551, 351),
        (547, 522, 331),
        (579, 396, 289),
        (614, 408, 288),
    ]
)
rope(path, 74)
for t in (0.131, 0.41, 0.66, 0.81):
    knot(path(t))
for i in range(7):
    b.bone = "Rush." + str(i)
    p = V((614, 408 + 49 * i, 288))
    rope(lambda t: p + D * (49 * t), 24)
    if not i % 2:
        knot(p)
knot(p + D * 49)
for i in range(24):
    q = p + D * 49
    line(
        [q, q + D * 13, q + D * rand(21, 36) + X * rand(-12, 12) + Z * rand(-12, 12)],
        (2.1, 0.41),
        hemp if i % 3 else linen,
        9,
    )
b.bone = "Tail"
path = curve(tail)


def radius(t, v):
    return (58 - 44 * t + 3 * sin(pi * t) + 1.51 * sin(23 * t + 17 * tau * v)) * (
        1 - t**26
    )


def colour(t, v):
    return (172 + 9 * sin(tau * v), 906 + 121 * t)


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
    line([a - D * 23, a, e], (34, 27), seam, 18, 14)
    b.bone = "Calf" + k
    path = curve([e - D * 11, e, e.lerp(w, 0.697) - Z * 41, w])
    baton(
        path,
        lambda t, v: 33 - 13 * t + 3.61 * cos(v * tau * 9 + 3 * t),
        lambda t, v: (239 + 11 * sin(tau * v), 1136 + 26 * t),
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
        lambda t, v: (246 + 7 * sin(tau * v), 1138 + 31 * t),
        24,
        19,
    )
    for i in range(4):
        u = i - 1.5
        p = w + V((17 + u * 13, 1158 - w.y, 69))
        q = p + V((13 + u * 3, 11, 42 - 7 * abs(u)))
        path = curve([p - Z * 19, p, p.lerp(q, 0.513) - D * 3, q, q + Z * 7])
        baton(
            path,
            lambda t, v: (11.71 - 2.41 * t) * (1 - t**9),
            lambda t, v: (242 + 9 * sin(tau * v), 1151 + 21 * t),
            21,
            13,
        )
        nail = V((q.x + 6, 1179, q.z + 21))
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
    y = 1179 - v.co.z * S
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
    elif label == "Head" and y > 119:
        other = "Jaw"
        t = (y - 119) / 14
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=116, Move=48, Attack=89, Hit=24, Victory=101, Yield=84)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    look = beat("Idle", 0.074, 0.261, 0.441, 0.814)
    sniff = beat("Idle", 0.321, 0.481, 0.529, 0.77)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 89, b / 89, c / 89, d / 89)

    draw = act(0, 18, 23, 37)
    twist = act(13, 30, 31, 45)
    drive = act(27, 45, 51, 68)
    strike = act(28, 46, 46, 61)
    ring = act(48, 57, 59, 72)
    reel = act(51, 68, 73, 88)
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
            + 0.031 * draw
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
            + 0.031 * draw
            + 0.027 * twist
            - 0.407 * drive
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
            - 0.026 * draw
            - 0.027 * twist
            - 0.151 * drive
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
        + 0.093 * draw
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
        + 0.171 * draw
        + 0.323 * twist
        - 0.427 * drive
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
            + 0.071 * draw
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
            - 0.131 * draw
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
            + 0.126 * draw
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
            - 0.097 * draw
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
    # Lift the line, let the free end lag, then send the wave down the knots.
    swing = Q(
        X,
        0.047 * breath
        + 0.062 * step
        - 0.147 * draw
        + 0.231 * twist
        + 0.127 * strike
        + 0.137 * reel
        + 0.093 * flinch
        - 0.109 * duck
        + 0.229 * count
        - 0.248 * salute
        + 0.174 * bow,
    ) @ Q(
        Z,
        0.041 * look
        + 0.067 * step
        + 0.274 * twist
        - 0.368 * strike
        - 0.191 * reel
        + 0.193 * flinch
        + 0.261 * salute
        - 0.131 * bow,
    )
    carry = (
        world(cord)
        + shift
        + V(
            (
                0.027 * step
                - 0.073 * draw
                + 0.093 * twist
                - 0.117 * reel
                + 0.097 * flinch
                - 0.097 * count
                + 0.043 * salute
                - 0.051 * bow,
                0.023 * step
                + 0.013 * draw
                + 0.106 * twist
                + 0.017 * reel
                + 0.061 * flinch
                - 0.011 * duck
                - 0.021 * count
                - 0.037 * salute
                + 0.049 * bow,
                0.021 * breath
                + 0.038 * step
                + 0.139 * draw
                + 0.213 * twist
                - 0.071 * reel
                + 0.119 * flinch
                - 0.061 * duck
                + 0.167 * count
                + 0.317 * salute
                - 0.063 * bow,
            )
        )
    )
    goal = V((0, -1.77 + 343 / S, 1.19)) - swing @ (
        world((614, 408, 288)) - world(cord)
    )
    carry = carry.lerp(goal, strike)
    key("Cord", swing, carry - world(cord))
    last = swing
    for i in range(7):
        wave = act(23 + 2 * i, 39 + i, 46, 53 + 2 * i)
        angle = -pi / 2 * wave + (1 - wave) * (
            0.081 * breath
            + 0.37 * step
            + 0.507 * twist
            + 0.069 * i * draw
            - 0.581 * ring
            + 0.316 * reel
            + 0.491 * flinch
            - 0.293 * count
            + 0.379 * salute
            + 0.074 * bow
        )
        absolute = (
            Q(
                Z,
                (1 - wave)
                * (
                    0.053 * look
                    + 0.063 * step
                    + 0.213 * twist
                    - 0.167 * reel
                    - 0.179 * flinch
                ),
            )
            @ Q(X, angle)
            @ Q(
                Y,
                (1 - wave)
                * (
                    0.051 * breath
                    + 0.167 * step
                    - 0.097 * twist
                    + 0.243 * ring
                    + 0.211 * flinch
                    - 0.136 * bow
                ),
            )
        )
        key("Rush." + str(i), last.inverted() @ absolute)
        last = absolute
    key(
        "Cases",
        Q(
            X,
            0.069 * breath
            + 0.147 * step
            + 0.094 * twist
            - 0.121 * drive
            + 0.133 * reel
            + 0.129 * flinch
            - 0.109 * salute
            + 0.117 * bow,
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
            0.059 * lag * float(name in ("Idle", "Move"))
            + 0.062 * look
            - 0.057 * twist
            + 0.065 * drive
            - 0.076 * reel
            + 0.141 * flinch
            + 0.123 * count
            - 0.197 * salute
            + 0.162 * bow
        )
        key(
            "Tail" if not i else f"Tail.{i}",
            Q(Z, lash * cos(i * 0.47)) @ Q(Y, 0.11 * lash * sin(i * 0.91)),
            (
                Z * (lift + 0.053 * drive + 0.039 * bow + 0.031 * flinch)
                if not i
                else V((0, 0, 0))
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
                    + 0.151 * drive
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
                target = carry + swing @ (w - world(cord))
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.079 * s * step - 0.187 * drive * (s > 0),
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
