"""Noll Ducket. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the chewed oak, paddle tail and braces independently.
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
    "Noll Ducket", bpy.data.armatures.new("Wheelwright apprentice")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new(
    "A disputed inheritance", bpy.data.meshes.new("Noll Ducket")
)
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1693)
rand = rng.uniform
panel = paint(
    "Noll Ducket's register",
    Path(__file__).resolve().parents[3] / "site/factions/pelt_court/noll_ducket.png",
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
S = 542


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
root = (382, 553, -31)
cage = (391, 347, 31)
neck = (379, 207, 60)
arms = {
    -1: ((239, 281, 75), (176, 455, 108), (227, 553, 298)),
    1: ((490, 304, -53), (575, 504, 38), (639, 417, 247)),
}
legs = {
    -1: ((307, 564, 18), (312, 818, 85), (275, 1078, 29)),
    1: ((449, 561, -50), (456, 797, -47), (429, 1061, -149)),
}
beam = (416, 523, 289)
ears = {-1: (318, 95, 112), 1: (458, 87, 31)}
tail = [
    (347, 566, -131),
    (309, 727, -246),
    (294, 876, -274),
    (198, 969, -231),
    (111, 1056, -144),
    (31, 1112, -51),
]
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (437, 177, 178), "Head")
joint("Nose", (456, 127, 197), "Head")
joint("Bib", (405, 277, 157), "Spine")
joint("Beam", beam)
joint("Gauge", (313, 53, 154), "Head")
joint("Curl", (402, 51, 173), "Head")
for i in range(19):
    joint(f"Shaving.{i}", beam)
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
    joint("Lid" + k, (421 + s * 47, 101, 163), "Head")
    joint("Whisker" + k, (452 + s * 17, 148, 207), "Head")
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Beam")
    joint("Cuff" + k, arms[s][1], "Arm" + k)
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
bpy.ops.object.mode_set(mode="OBJECT")
black = enamel("Coal dust", (0.006, 0.002, 0.001), 0, 0.54)
jet = enamel("Jet bead", (0.008, 0.003, 0.002), 0, 0.121)
fur = enamel("Guard hair", (0.182, 0.081, 0.031))
tips = enamel("Tawny", (0.089, 0.036, 0.011))
under = enamel("Winter coat", (0.307, 0.151, 0.069))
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


# Broad masseter muscles give the head its weight. The almost
# horizontal profile breaks sharply at the nose and the two incisors.
def skull(x, y, d):
    a = 0.563
    return V(
        (
            389 + x * cos(a) + d * sin(a),
            (y * 1.031 + 12) - 0.049 * x,
            79 + d * cos(a) - x * sin(a),
        )
    )


b.bone = "Spine"


def neckfur(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (374, 91, 54, 43, 48),
            (363, 134, 49, 89, 89),
            (361, 177, 41, 103, 104),
            (367, 222, 36, 114, 119),
            (384, 251, 33, 117, 128),
            (395, 291, 47, 119, 143),
            (405, 343, 31, 121, 141),
        ],
        v,
    )
    f = 2.17 * sin(13 * a + 4 * v) + 1.87 * cos(26 * a - 4 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Ruff",
    neckfur,
    69,
    31,
    panel,
    lambda t, v: (312 + 19 * sin(3 * t * tau), 123 + 73 * v),
)
for i in range(193):
    t = rand(-0.416, 0.416)
    v = rand(0.244, 0.709)
    p = neckfur(t, v)
    q = neckfur(t + 0.031, v + 0.133)
    line(
        [p, p.lerp(q, 0.436) + Z * 5, q + Z * 8],
        (rand(0.76, 2.41), 0.077),
        [tips, hair, fur, under][i % 4],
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
            (176, 8, 76, 86),
            (193, 5, 61, 73),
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
        (d + h * cos(a)) * 1.027
        + max(0, cos(a)) ** 0.446 * (brow + hollow + cheek + jowl + nose),
    )


def guard(t, v):
    a = tau * t
    return (
        351 + 14 * cos(a * 9 + v * 4.31) + 7 * sin(a * 17 - 9 * v),
        128 + 71 * v + 7 * sin(a * 8 + v * 4),
    )


grid("Apprentice", visage, 97, 61, panel, guard)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"
    for i in range(137):
        u = rand(0.11, 0.341) * s
        v = rand(0.096, 0.819)
        p = visage(u, v)
        q = visage(u + s * 0.031, v + 0.071)
        line(
            [p, p.lerp(q, 0.517) + X * s * 3, q + X * s * 6],
            (rand(0.451, 1.41), 0.069),
            [hair, fur, under, tips][i % 4],
            6,
        )

    def orbit(t, v):
        u = 2 * t - 1
        return skull(
            s * (52 + 13 * u),
            86 - 0.81 * u + (v - 0.5) * 15.76 * sin(t * pi) ** 0.57,
            79 - 8.36 * u - 5.77 * u * u,
        )

    grid("Eye", orbit, 24, 11, black)

    def iris(t, v):
        x = 6.41 * sin(t * tau) * v
        y = 6.59 * cos(t * tau) * v
        return skull(s * (52 + x), 86.31 + y, 81.62 - 0.79 * x - 2.41 * v * v)

    grid("Iris", iris, 31, 9, amber)
    grid("Pupil", lambda t, v: iris(t, 0.719 * v) + Z * 0.61, 23, 9, jet)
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

        grid("Lid", lid, 23, 7, panel, lambda t, v: (367 + 11 * t, 89 + 22 * j + v * 3))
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
            s * (84 + 13 * cos(a) * v),
            81 + 17 * sin(a) * v,
            8 + 4 * cos(a) + 11 * v * v,
        )

    grid(
        "Ear",
        pinna,
        31,
        11,
        panel,
        lambda t, v: (319 + 11 * cos(t * tau) * v, 91 + 14 * sin(t * tau) * v),
    )
    for i in range(3):
        line(
            lambda t: pinna(t, 0.76 + 0.093 * i),
            3.41 - i * 0.73,
            tips if i % 2 == 0 else under,
            29,
        )
    for i in range(23):
        p = pinna(i / 23, 1)
        line([p, p - D * 4 + X * s * 7], (0.961, 0.037), fur if i % 3 else satin, 5)
b.bone = "Head"


def cleft(t, v):
    return skull(
        17 * (t * 2 - 1),
        155 + (v - 0.5) * 15 * sin(pi * t) ** 0.567,
        115 - 19 * (2 * t - 1) ** 2,
    )


grid("Mouth", cleft, 19, 9, black)
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Head"

    # Rounded rectangular front teeth with a bright cutting edge.
    def incisor(t, v):
        a = t * tau
        cx = 5.39 * abs(sin(a)) ** 0.53 * (1 if sin(a) > 0 else -1)
        x = 6.07 * s + cx * (1 - 0.236 * v**9)
        return skull(
            x, 142 + 26 * v, 116 - 4.31 * v + 3.31 * sin(pi * v) + 4.73 * cos(a)
        )

    grid("Incisor", incisor, 21, 11, russet)
    line(lambda t: incisor(t, 1), 1.31, hemp, 17)

    def pad(t, v):
        a = tau * t
        x = s * (19 + 21.11 * sin(a) * sin(pi * v))
        return skull(x, 125 - 31 * cos(pi * v), 107 + 29 * cos(a) * sin(pi * v))

    grid(
        "Muzzle",
        pad,
        33,
        23,
        panel,
        lambda t, v: (421 + 11 * sin(t * tau), 139 + 28 * v),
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
    for j in range(23):
        p = pad(rand(0.033, 0.171), rand(0.249, 0.557))
        q = p + V((s * rand(69, 117), rand(-16, 49), rand(-13, 44)))
        line(
            [p, p.lerp(q, 0.31) - D * 11 + Z * 4, p.lerp(q, 0.61) - D * 13 + Z * 9, q],
            (0.41, 0.036),
            satin if j % 3 else hair,
            14,
        )
        orb(p, 1.13, 1.18, 1.33, tips, 6)
b.bone = "Nose"


def nosepad(t, v):
    a = t * tau
    return skull(
        24 * sin(a) * sin(pi * v),
        109 - 19 * cos(pi * v),
        129 + 14 * cos(a) * sin(pi * v),
    )


grid(
    "Nose", nosepad, 31, 21, panel, lambda t, v: (468 + 13 * sin(t * tau), 116 + 12 * v)
)
for s in (-1, 1):
    p = skull(s * 13, 111, 140)
    orb(p, 5.11, 3.71, 2.33, black, 13)
    line(
        [p - X * s * 7 - D, p - X * s * 3 - D * 6, p + X * s * 6 - D * 3],
        (2.43, 0.96),
        hair,
        11,
    )
line(
    [skull(0, 110, 143), skull(0, 125, 137), skull(0, 147, 125)], (2.91, 1.21), hair, 11
)
b.bone = "Jaw"
for j in range(41):
    p = skull(rand(-23, 23), rand(163, 171), rand(93, 107))
    line([p, p + D * 9 - Z * 7], (1.31, 0.089), tips if j % 3 else under, 6)
# Flat dark corkscrews with copper highlights along the plane of the forehead.
umber = enamel("Wet locks", (0.021, 0.011, 0.007), 0, 0.597)
copper = enamel("Brow light", (0.093, 0.043, 0.021), 0, 0.526)
b.bone = "Head"
for j in range(21):
    u = (j % 7 - 3) / 3
    row = j // 7
    b.bone = "Curl" if row == 0 and abs(u) < 0.47 else "Head"
    p = skull(u * (65 + row * 6), 36 + 21 * u * u, 53 - 31 * row - 24 * u * u)
    phi = rand(-2, 2)

    def lock(t):
        a = t * tau * 1.267 + phi
        r = 17 - 11 * t
        return p + V(
            (
                r * sin(a) + 7 * t,
                44 * t + r * cos(a) - 14 - 8 * row + 43 * (1 - t) ** 5,
                19 * t + 8 * cos(a) - 22 * (1 - t) ** 5,
            )
        )

    def width(t, v):
        return (
            (11 - 8 * t)
            * min(1, 9 * t)
            * (1 - t**9)
            * (1 + 0.137 * cos(6 * tau * v - 9 * t))
        )

    path = baton(
        lock, width, lambda t, v: (413 + 16 * sin(9 * t + tau * v), 43 + 13 * t), 23, 15
    )
    for i in range(6):
        line(
            lambda t: path(t, (i + 0.431 * t) / 6),
            (0.997, 0.119),
            copper if i % 2 else umber,
            14,
        )
b.bone = "Gauge"
p = V((313, 53, 154))
q = V((369, 86, 134))
r = V((306, 118, 138))
for z in (q, r):
    line([p, p.lerp(z, 0.69), z], lambda t: 5.71 * (1 - t**7), brass, 13, 9)
    for i in range(5):
        a = p.lerp(z, 0.163 + i * 0.119)
        line([a - X * 2 + Z * 5, a + X * 2 + Z * 5], 0.63, gold, 5)
orb(p, 11, 11, 7, gold, 17)
orb(p + Z * 7, 6, 6, 2, coal, 13)
line([p + Z * 9 - X * 4, p + Z * 9 + X * 4], 1.17, gold, 6)
# Unbleached linen with a pieced collar and pair of buckled braces.
b.bone = "Spine"
red = enamel("Scarlet braces", (0.162, 0.021, 0.012), 0, 0.641)
redlight = enamel("Worn tape", (0.259, 0.061, 0.031), 0, 0.621)


def linenfold(t, v):
    a = t * tau
    y, w, h, d = rows(
        [
            (195, 109, 96, 33),
            (221, 133, 123, 26),
            (263, 166, 151, 24),
            (324, 174, 155, 19),
            (392, 163, 147, 17),
            (426, 171, 158, 11),
            (443, 151, 141, 6),
            (499, 137, 126, 0),
        ],
        v,
    )
    f = (
        8 * cos(13 * a + 6 * v)
        + 3.41 * sin(23 * a - 8 * v)
        + 8 * peak(y, 424, 16) * cos(a * 7 + v * 57)
    )
    return V(
        (
            383 + (w + f) * sin(a),
            y + 116 * max(0, cos(a + 0.117)) ** 11 * (1 - v) ** 3,
            d + (h + f) * cos(a),
        )
    )


grid(
    "Linen",
    linenfold,
    83,
    37,
    panel,
    lambda t, v: (408 + 18 * sin(t * tau * 4), 313 + 97 * v),
)
b.bone = "Bib"
for s in (-1, 1):
    path = curve(
        [
            (379 + 84 * s, 206, 86),
            (398 + 56 * s, 243, 153),
            (425 + 34 * s, 291, 184),
            (434 + 13 * s, 321, 191),
            (437, 342, 194),
        ]
    )

    def collar(t, v):
        return path(t) + V((s * v * 21, 21 * v, 3 * cos(v * 9 + t * 11)))

    grid("Facing", collar, 27, 11, panel, lambda t, v: (417 + 11 * v, 347 + 47 * t))
    line(lambda t: collar(t, 0.049), 2.13, linen, 27)
    for j in range(21):
        line(lambda t: collar((j + 0.71 * t) / 21, 0.193) + Z, 1.41, under, 6)
b.bone = "Spine"
for i in range(4):
    p = V((434 + 2 * i, 342 + i * 26, 183 - i * 2))
    orb(p, 4, 4, 3, suede, 9)
    orb(p + Z * 2, 2, 2, 1, linen, 7)
for s in (-1, 1):
    # Cross the straps on the back at a worked junction.
    path = curve(
        [
            (386 - 49 * s, 489, -141),
            (383 - 6 * s, 356, -154),
            (381 + 86 * s, 249, -99),
            (374 + 94 * s, 207, 7),
            (392 + 92 * s, 233, 137),
            (412 + 83 * s, 336, 178),
            (425 + 76 * s, 446, 167),
            (421 + 71 * s, 511, 159),
        ]
    )

    def strap(t, v):
        a = tau * t
        return path(t) + V(
            (27 * (v - 0.5), 4 * sin(v * pi), 3 * cos(19 * v) + 2 * sin(t * 21))
        )

    grid("Brace", strap, 57, 14, panel, lambda t, v: (352 + 14 * v, 367 + 41 * t))
    for j in (0, 1):
        line(lambda t: strap(t, j), 2.16, red, 65)
        line(lambda t: strap(t, 0.089 + 0.819 * j) + Z, 1.21, redlight, 59)
        for i in range(37):
            line(
                lambda t: strap(0.591 + (i + 0.57 * t) * 0.011, 0.157 + 0.689 * j)
                + Z * 4,
                0.84,
                linen,
                5,
            )
    for t in (0.719, 0.909):
        p = path(t) + Z * 4
        line(
            [
                p + V((x, y, 0))
                for x, y in ((-17, -11), (17, -11), (17, 11), (-17, 11), (-17, -11))
            ],
            2.26,
            gold,
            25,
            8,
        )
        line([p - D * 11, p + Z * 6, p + D * 11], 1.69, brass, 11)
    p = path(0.979) + Z * 4
    orb(p, 10, 11, 5, brass, 13)
    orb(p + Z * 4, 6, 7, 3, gold, 11)
b.bone = "Root"


def trunk(t, v):
    a = tau * t
    y, w, d, r = rows(
        [
            (441, 143, 9, 136),
            (467, 151, 6, 147),
            (512, 162, -9, 157),
            (573, 163, -17, 146),
            (627, 139, -13, 107),
            (661, 101, -9, 63),
            (673, 1, -11, 1),
        ],
        v,
    )
    f = 4 * cos(21 * a + 7 * v) + 3 * sin(43 * a + 4 * v)
    return V((378 + (w + f) * sin(a), y, d + (r + f) * cos(a)))


grid(
    "Rise",
    trunk,
    83,
    27,
    panel,
    lambda t, v: (378 + 27 * sin(5 * t * tau), 608 + 61 * v),
)
for i in range(5):
    line(lambda t: trunk(t, 0.031 + i * 0.034), 4.91, suede if i % 2 else hair, 79)
# One wheel segment, with the two shallow counterfeits separated from older cuts.
b.bone = "Beam"
oak = curve(
    [
        (141, 552, 267),
        (217, 560, 296),
        (341, 544, 307),
        (456, 496, 321),
        (571, 416, 288),
        (636, 347, 239),
        (667, 262, 176),
    ]
)
sap = enamel("Split oak", (0.464, 0.237, 0.093))


def timber(t, v):
    p = oak(t)
    d = oak(min(1, t + 0.001)) - oak(max(0, t - 0.001))
    d.normalize()
    u = Z.cross(d).normalized()
    n = d.cross(u)
    a = tau * v
    c = cos(a)
    s = sin(a)
    x = (1 if c >= 0 else -1) * abs(c) ** 0.37
    y = (1 if s >= 0 else -1) * abs(s) ** 0.37
    jaw = 0
    for j, t0 in enumerate((0.274, 0.416, 0.563, 0.641, 0.721, 0.906)):
        for i in range(3 if j < 4 else 2):
            jaw += (
                peak(t, t0 + 0.024 * i, 0.011)
                * peak(v, (0.173, 0.349, 0.424, 0.476, 0.427, 0.503)[j], 0.121)
                * (18 if j < 4 else 8)
            )
    return (
        p
        + u * x * (37 + 1.31 * cos(a * 21 + 5 * t) - jaw)
        + n * y * (39 + 1.14 * sin(23 * a - 9 * t) - jaw * 0.716)
    )


grid(
    "Wheel",
    timber,
    173,
    33,
    panel,
    lambda t, v: (
        413 + 31 * sin(13 * t + v * tau),
        526 - 16 * sin(13 * t + v * tau) + 14 * sin(4 * tau * v),
    ),
)
for j, t0 in enumerate((0.274, 0.416, 0.563, 0.641, 0.721, 0.906)):
    for i in range(3 if j < 4 else 2):

        def cut(t, v):
            u = t0 + 0.024 * i + (t - 0.5) * 0.018
            z = (0.173, 0.349, 0.424, 0.476, 0.427, 0.503)[j]
            return timber(u, z + 0.077 * (v - 0.5)) + Z * 1.41 - D * 1.37

        grid("Cut", cut, 7, 9, sap if j >= 4 else suede)
        for u in (0.116, 0.894):
            line(lambda t: cut(u, t), 1.41, linen, 9)
for i in (0, 1):
    grid("End grain", lambda t, v: oak(i).lerp(timber(i, t), v), 47, 7, suede)
    for j in range(5):
        line(
            lambda t: oak(i).lerp(timber(i, t), 0.207 + 0.151 * j) + X * (2 * i - 1),
            0.84,
            hair,
            41,
        )
fibre = enamel("Fresh cut", (0.854, 0.419, 0.109), 0, 0.551, 0.784)
bright = enamel("Cut face", (0.937, 0.687, 0.284), 0, 0.591, 0.957)
for i in range(19):
    b.bone = f"Shaving.{i}"
    p = V(beam)

    def chip(t, v):
        a = t * tau * (1.017 + i % 3 * 0.21)
        return p + V((19 * cos(a), 19 * sin(a), 53 * (t - 0.5) + 19 * (v - 0.5)))

    grid("Shaving", chip, 21, 3, fibre if i % 3 else bright)
    line(lambda t: chip(t, 0), 1.97, bright, 18)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([a.lerp(e, -0.23), a, a.lerp(e, 0.611), e])
    upper = baton(
        path,
        lambda t, v: 53
        + 19 * sin(pi * t)
        + 7 * cos(v * 9 * tau + 7 * t)
        + 3.19 * sin(v * 19 * tau - 4 * t),
        lambda t, v: (233 + 31 * sin(v * tau), 302 + 126 * t),
        29,
        31,
    )

    def patch(t, v):
        return upper(0.37 + 0.183 * t, 0.147 + 0.09 * v) + X * s * 4

    grid("Darn", patch, 11, 9, panel, lambda t, v: (229 + 17 * t, 348 + 27 * v))
    b.bone = "Cuff" + k
    for j in range(3):

        def cuff(t, v):
            u = 0.756 + 0.064 * j + 0.031 * sin(tau * 3 * t) + 0.081 * v
            return path(u).lerp(upper(u, t), 1.09 + 0.161 * sin(v * pi))

        grid(
            "Cuff",
            cuff,
            43,
            7,
            panel,
            lambda t, v: (209 + 19 * sin(t * tau), 428 + 23 * v),
        )
        line(lambda t: cuff(t, 0.47), 1.43, linen, 39)
    b.bone = "Forearm" + k
    orb(e, 51, 51, 52, hair, 17)
    path = curve([e, e.lerp(w, 0.441) + Z * 13, w])
    lower = baton(
        path,
        lambda t, v: 52 - 24 * t + 3.19 * cos(11 * tau * v - t * 3),
        lambda t, v: (202 + 19 * sin(tau * v), 484 + 39 * t),
        27,
        24,
    )
    for j in range(126):
        u = rand(0.133, 0.899)
        v = rand(0, 1)
        p = lower(u, v)
        q = lower(u + 0.089, v)
        line(
            [p, p.lerp(q, 0.49) + Z * 3, q + Z * 4],
            (rand(0.51, 1.44), 0.073),
            [tips, hair, fur][j % 3],
            7,
        )
    b.bone = "Hand" + k
    p = V((251, 573, 339)) if s < 0 else V((634, 386, 298))
    axis = V((0.829, -0.47, 0.129)) if s > 0 else V((0.39, -0.93, 0.036))
    side = V((0.914, 0.409, 0.04)) if s < 0 else V((0.556, 0.90, 0.042))
    path = curve([w - Z * 16, w, p, p + side * (-14 * s)])
    baton(
        path,
        lambda t, v: (26 + 7 * sin(t * pi) + 2.63 * cos(7 * tau * v + 3 * t))
        * (1 - t**7),
        lambda t, v: (247 + 12 * sin(tau * v), 554 + 32 * t),
        19,
        17,
    )
    for j in range(5):
        start = p + axis * (j - 1.5) * 13
        mid = start + side * (-14 * s) + Z * 6
        end = mid + side * (-11 * s) - Z * 19
        if j == 4:
            start = w + axis * 29
            mid = start + Z * 23
            end = mid - side * 19 * s
        path = curve([w.lerp(start, 0.421), start, mid, end])
        baton(
            path,
            lambda t, v: 9.71 - 4 * t + 1.11 * sin(t * 13 + v * tau * 4),
            lambda t, v: (251 + 9 * sin(tau * v), 557 + 21 * t),
            19,
            11,
        )
        line([mid + Z * 5, end, end - Z * 9], (5.41, 0.071), claw, 11)
        line([w + Z * 21, start + Z * 9, mid + Z * 7], (1.41, 0.31), tips, 11)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k

    def trouser(t, v):
        q = a.lerp(e, -0.289 + v * 1.561)
        r = (
            86
            + 8 * cos(9 * t * tau + v * 7)
            + 4 * cos(23 * tau * t - v * 4)
            + 8 * sin(pi * v)
            - 24 * v
        )
        return q + V((r * sin(tau * t), 9 * sin(3 * tau * t + v * 9), r * cos(tau * t)))

    grid(
        "Corduroy",
        trouser,
        67,
        29,
        panel,
        lambda t, v: (353 + 29 * sin(4 * tau * t), 623 + 89 * v),
    )
    b.bone = "Calf" + k

    def shins(t, v):
        q = e.lerp(w, -0.137 + v * 1.104)
        r = (
            67
            - 17 * v
            + 7 * cos(11 * t * tau - v * 7)
            + 4 * sin(26 * tau * t + v * 6)
            + 5 * sin(v * 41 + tau * t * 4)
        )
        return q + V((r * sin(t * tau), 7 * cos(t * tau * 7 + v * 3), r * cos(t * tau)))

    grid(
        "Twilled calf",
        shins,
        59,
        27,
        panel,
        lambda t, v: (308 + 21 * sin(4 * t * tau), 901 + 103 * v),
    )
    for j in range(3):
        line(
            lambda t: shins(t, 0.861 + 0.039 * j), 8.19, suede if j % 2 else hair, 57, 9
        )
    for i in range(2 if s < 0 else 1):
        b.bone = ("Thigh" if i else "Calf") + k

        def patch(t, v):
            f = trouser if i else shins
            u = t * 0.169 - 0.086 + s * 0.021
            h = 0.619 + 0.163 * v if i else 0.111 + 0.346 * v
            return f(u, h) + Z * 6

        grid(
            "Darn",
            patch,
            17,
            13,
            panel,
            lambda t, v: (
                (482 + 31 * t, 736 + 51 * v) if s > 0 else (296 + 49 * t, 818 + 43 * v)
            ),
        )
        for j in (0, 1):
            for n in range(11):
                line(lambda t: patch((n + 0.711 * t) / 11, j) + Z * 2, 1.04, linen, 5)
                line(lambda t: patch(j, (n + 0.619 * t) / 11) + Z * 2, 1.19, linen, 5)
    b.bone = "Foot" + k
    path = curve(
        [w - D * 19, w, w + V((7, 1131 - w.y, 29)), w + V((19, 1139 - w.y, 67))]
    )
    heel = baton(
        path,
        lambda t, v: 20.21 + 4.66 * t + 1.11 * sin(tau * v * 9),
        lambda t, v: (278 + 11 * sin(tau * v), 1106 + 31 * t),
        24,
        19,
    )
    for i in range(5):
        u = i - 2
        p = w + V((17 + u * 17, 1134 - w.y, 69))
        q = p + V((13 + u * 3, 16, 42 - 7 * abs(u)))
        path = curve([p - Z * 19, p, p.lerp(q, 0.513) - D * 3, q, q + Z * 7])
        baton(
            path,
            lambda t, v: (12.71 - 2.41 * t) * (1 - t**9),
            lambda t, v: (278 + 7 * sin(tau * v), 1136 + 21 * t),
            21,
            13,
        )
        nail = V((q.x + 6, 1164, q.z + 21))
        line([q - D * 2, q.lerp(nail, 0.41) - D * 3, nail], (7.41, 0), suede, 11, 8)
    for j in range(61):
        u = rand(0.171, 0.741)
        v = rand(0, 1)
        p = heel(u, v)
        q = heel(u + 0.121, v)
        line([p, q + Z * 3], (1.27, 0.044), tips if j % 3 else under, 6)
# Beaver tail. The broad axis is transverse near the hip, twisting
# toward the observer as the tail curls under the apron. Align each
# lozenge with the long axis of the paddle.
b.bone = "Tail"
path = curve(tail)


def paddle(t, v):
    d = (path(min(1, t + 0.001)) - path(max(0, t - 0.001))).normalized()
    across = d.cross(Z).normalized()
    normal = across.cross(d)
    w = rows(
        [(26,), (41,), (51,), (66,), (76,), (83,), (87,), (77,), (62,), (46,), (0,)], t
    )[0]
    return (
        path(t)
        + w * across * sin(tau * v)
        + (13 + 7 * sin(pi * t)) * normal * cos(tau * v)
    )


grid(
    "Tail", paddle, 63, 37, panel, lambda t, v: (103 + 26 * sin(tau * v), 1023 + 67 * t)
)
for s in (0, 0.5):
    for i in range(27):
        a = 0.196 + 0.027 * i
        for j in range(12):
            u = s + (j - 5.5 + 0.5 * (i % 2)) * 0.029

            def scale(t, v):
                p = paddle(a + 0.0131 * cos(t * tau) * v, u + 0.0139 * sin(t * tau) * v)
                return p + Z * ((1 - 4 * s) * (1.73 - 1.71 * v * v))

            grid("Scale", scale, 5, 1, claw if (i + j) % 3 else hair)
finish(body, rig, None)
groups = body.vertex_groups

for i in range(1, 5):
    groups.new(name=f"Tail.{i}")
points = list(map(world, tail))


def tailname(i):
    return f"Tail.{i}" if i else "Tail"


for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1164 - v.co.z * S
    if label.startswith("Foot.") and v.co.z < 0:
        v.co.z = 0
    s = 1 if label.endswith(".1") else -1
    if label in ("Spine", "Bib") and y > 341:
        other = "Root"
        t = (y - 341) / 138
    elif label.startswith("Panel.") or label in ("Apron", "Skirt"):
        other = "Root"
        t = (671 - y) / 221
    elif label.startswith("Thigh.") and y < 633:
        other = "Root"
        t = (633 - y) / 139
    elif label.startswith("Thigh.") and y > 767:
        other = label.replace("Thigh.", "Calf.")
        t = (y - 767) / 93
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
        f = max(0, min(3.999999, nearest[1] - 0.5))
        i = int(f)
        groups[label].add([v.index], 0, "REPLACE")
        label = tailname(i)
        other = tailname(i + 1)
        t = f - i
    elif label == "Head" and y > 176:
        other = "Jaw"
        t = (y - 176) / 12
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=97, Move=44, Attack=90, Hit=24, Victory=99, Yield=73)


def pose(name, t, p, key, beat):
    breath = sin(p) * float(name in ("Idle", "Move"))
    sniff = beat("Idle", 0.197, 0.289, 0.357, 0.517)
    turn = beat("Idle", 0.443, 0.738, 0.843, 0.997)
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 90, b / 90, c / 90, d / 90)

    sight = act(0, 9, 17, 26)
    load = act(3, 18, 21, 33)
    drive = act(18, 32, 38, 67)
    point = act(18, 32, 32, 57)
    recoil = act(36, 47, 51, 77)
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
            - 0.179 * drive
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
            - 0.119 * drive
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
        + 0.176 * drive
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
        - 0.127 * drive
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
        "Bib",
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
        "Gauge",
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
        "Curl",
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
            0.038 * breath
            + 0.047 * step
            - 0.116 * load
            + 0.137 * point
            - 0.077 * recoil
            + 0.171 * flinch
            - 0.156 * measure
            + 0.087 * glory
            - 0.176 * fold,
        )
        @ Q(
            X,
            0.036 * breath
            + 0.059 * step
            - 0.143 * load
            + 0.277 * point
            - 0.161 * recoil
            + 0.217 * flinch
            - 0.089 * measure
            + 0.084 * glory
            + 0.132 * fold,
        )
        @ Q(
            Y,
            -0.061 * step
            + 0.224 * load
            - 0.061 * point
            + 0.106 * recoil
            + 0.117 * flinch
            - 0.147 * measure
            - 0.179 * glory
            + 0.217 * fold,
        )
    )
    carry = (
        world(beam)
        + shift
        + V(
            (
                0.019 * step
                - 0.047 * load
                + 0.061 * point
                - 0.013 * recoil
                - 0.051 * flinch
                - 0.069 * measure
                - 0.039 * glory
                - 0.03 * fold,
                0.014 * step
                + 0.051 * load
                - 0.031 * point
                + 0.017 * recoil
                + 0.062 * flinch
                - 0.013 * measure
                + 0.027 * glory
                + 0.014 * fold,
                0.021 * breath
                + 0.029 * step
                + 0.193 * load
                + 0.019 * point
                + 0.061 * recoil
                + 0.137 * flinch
                - 0.047 * duck
                + 0.137 * measure
                + 0.359 * glory
                - 0.157 * fold,
            )
        )
    )
    key("Beam", angle, carry - world(beam))
    # The broad side of the tail comes up like a fan. Its return knocks
    # a curl of wood dust loose along the line of the fair copy.
    raise_tail = act(0, 18, 20, 32)
    slap = act(8, 31, 34, 64)
    release = act(32, 40, 43, 61)
    for i in range(5):
        drift = sin(p - i * 0.413) - sin(-i * 0.413)
        key(
            "Tail" if not i else f"Tail.{i}",
            Q(
                Z,
                0.016 * drift
                + 0.027 * turn
                + 0.033 * flinch
                - 0.054 * glory
                + 0.019 * fold
                + (1.14 * slap if i == 0 else 0.037 * release),
            )
            @ Q(
                Y,
                0.014 * abs(drift)
                + (
                    0.741 * raise_tail
                    + 0.274 * release
                    + 0.061 * flinch
                    + 0.086 * glory
                    + 0.074 * sink
                    if not i
                    else 0.033 * raise_tail
                ),
            ),
            Z * (-shift[2] if not i else 0),
        )
    frame = round(t * counts[name])
    for i in range(19):
        j = (i + 1) // 2 * (-1) ** i
        label = f"Shaving.{i}"
        show = act(29, 33, 46, 56)
        u = act(29, 42, 42, 63)
        x = (frame - 42) / 14
        delta = V((0.044 * j, 0.039 * abs(j), 0.029 * sin(i * 1.68) * abs(j)))
        start = carry + angle @ V((-0.157, -0.021, -0.021))
        goal = V((0, -1.78, 0.61)) + delta
        loc = start.lerp(goal, u) + Z * (0.417 * sin(u * pi))
        if name == "Attack" and frame > 42:
            loc = goal + V((j * x * 0.047, -x * 0.379, -0.23 * x * x))
        key(
            label,
            Q(Z, i * 0.871 + u * 6.77) @ Q(Y, u * (i + 1)),
            loc - world(beam) if show else V((0, 0, 0)),
        )
        if rig:
            bone = rig.pose.bones[label]
            bone.scale = (max(0.0001, show * (1.687 if not i else 1.261)),) * 3
            bone.keyframe_insert("scale", frame=frame)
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
            "Cuff" + k,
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
        key("Hand" + k, Q())
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                top = world(cage) + spine @ (a - world(cage)) + shift
                target = carry + angle @ (w - world(beam))
                parent = spine
            else:
                up, lo = "Thigh", "Calf"
                top = a + shift
                target = w + V(
                    (
                        -0.019 * step,
                        0.091 * s * step - 0.231 * act(11, 26, 39, 61) * (s < 0),
                        0.083 * max(0, -s * step)
                        + 0.092 * (act(11, 18, 19, 26) + act(39, 51, 52, 61)) * (s < 0),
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
