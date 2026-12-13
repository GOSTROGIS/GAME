"""Vesca Shortcloth. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the face, high knees and lace collar independently.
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
    "Vesca Shortcloth", bpy.data.armatures.new("Duchess of the Close Grave")
)
scene.collection.objects.link(rig)
body = bpy.data.objects.new(
    "The last handspan", bpy.data.meshes.new("Vesca Shortcloth")
)
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1760)
rand = rng.uniform
panel = paint(
    "Vesca Shortcloth's register",
    Path(__file__).resolve().parents[3]
    / "site/factions/ninth_hour/vesca_shortcloth.png",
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
    return V(((x - 400) / S, -d / S, (1171 - y) / S))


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
root = (400, 701, -107)
cage = (400, 586, -33)
neck = (400, 307, 61)
halo = (400, 102, -20)
pinch = (392, 699, 319)
arms = {
    -1: ((271, 402, 24), (157, 583, 72), (293, 607, 246)),
    1: ((532, 402, 25), (641, 582, 79), (514, 607, 246)),
}
legs = {
    -1: ((332, 689, -31), (302, 718, 252), (281, 1043, 188)),
    1: ((471, 688, -29), (492, 718, 243), (514, 1043, 178)),
}
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", (400, 274, 202), "Head")
joint("Ruff", (400, 351, 104), "Spine")
joint("Halo", halo, "Root")
joint("Pendant", (399, 412, 104), "Spine")
joint("Train", root, "Root")
joint("Kerchief", pinch, "Root")
joint("Border", (361, 829, 354), "Kerchief")
joint("Tip", (368, 958, 361), "Border")
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2], "Forearm" + k)
    joint("Sleeve" + k, arms[s][1], "Forearm" + k)
    joint("Lid" + k, (400 + 29 * s, 232, 202), "Head")
    joint("Eye" + k, (400 + 29 * s, 235, 194), "Head")
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Rear" + k, (400 + 167 * s, 653, -142), "Root")
    joint("Knee" + k, (400 + 225 * s, 94, -76), "Rear" + k)
    joint("Veil" + k, (400 + 249 * s, 204, -64), "Knee" + k)
    joint("Chain" + k, (400 + 216 * s, 13, -72), "Knee" + k)
    joint("Lace" + k, (400 + s * 81, 675, 227), "Thigh" + k)
bpy.ops.object.mode_set(mode="OBJECT")
hair = enamel("Hair", (0.144, 0.102, 0.082))
silver = enamel("White hairs", (0.291, 0.222, 0.163))
cream = enamel("Shroud", (0.381, 0.275, 0.192))
thread = enamel("Tatting", (0.472, 0.354, 0.259))
lace = enamel("Sewn hems", (0.179, 0.122, 0.085))
coal = enamel("Jet", (0.022, 0.016, 0.016), 0.328, 0.354)
trim = enamel("Cording", (0.064, 0.041, 0.029))
stuff = enamel("Mourning silk", (0.028, 0.017, 0.014))
skin = enamel("Livid flesh", (0.247, 0.141, 0.089))
wrinkle = enamel("Lower lid", (0.131, 0.059, 0.038))
crease = enamel("Trench", (0.056, 0.017, 0.011))
dark = enamel("Black iris", (0.004, 0.002, 0.002))
shine = enamel("Reflected face", (0.752, 0.617, 0.361), light=0.44)
lip = enamel("Sealed", (0.098, 0.023, 0.018))


def braid(p, w, h, r, m, n=31):
    x, y, z = p
    line(lambda t: V((x + w * cos(t * tau), y + h * sin(t * tau), z)), r, m, n, 7)


b.bone = "Head"


# The compressed planes of the forehead and the broad jutting cheek
# are cut directly into the head, even behind the moving lids.
def relief(x, y):
    u = abs(x - 400)
    trough = peak(y, 201, 18) * peak(u, 0, 53)
    fold = 1.82 * sin(0.978 * y + 0.0081 * u * u + 0.261 * sin(0.32 * x)) * trough
    glabella = 2.66 * sin((x - 400) * 1.021) * peak(u, 0, 13) * peak(y, 223, 11)
    bone = 17 * peak(u, 23, 17) * peak(y, 235 - 0.487 * u, 8)
    socket = -17 * peak(u, 28, 14) * peak(y, 235, 8)
    bag = (
        3.13 * sin(1.19 * y + 0.021 * (u - 28) ** 2) * peak(u, 28, 17) * peak(y, 244, 6)
    )
    cheek = 9.4 * peak(u, 39, 13) * peak(y, 252 - 0.212 * u, 8)
    furrow = (u - 31) + 18 * peak(y, 254, 13)
    jaw = (
        -6.7 * peak(furrow, 0, 2.25)
        + 5 * peak(furrow, 4, 3.1)
        + 2.34 * sin(1.23 * furrow)
    ) * peak(y, 267, 14)
    hook = peak(x, 400, 6.47) * (
        12 * peak(y, 241, 12) + 22 * peak(y, 258, 7)
    ) + 10 * peak(u, 9, 4) * peak(y, 255, 4)
    chin = 5.7 * peak(u, 7, 8) * peak(y, 294, 8)
    return fold + glabella + bone + socket + bag + cheek + hook + chin + jaw


def headpoint(t, v):
    x, y, d, r, h = rows(
        [
            (399, 148, 110, 0, 0),
            (400, 154, 114, 31, 41),
            (400, 168, 116, 49, 62),
            (400, 189, 121, 61, 72),
            (400, 212, 126, 67, 81),
            (400, 229, 128, 64, 80),
            (400, 246, 132, 61, 78),
            (400, 257, 138, 49, 73),
            (400, 266, 141, 44, 69),
            (400, 279, 142, 38, 68),
            (400, 292, 153, 32, 58),
            (399, 303, 162, 21, 44),
            (399, 311, 164, 4, 6),
        ],
        v,
    )
    a = tau * t
    x += r * sin(a)
    return V((x, y, d + cos(a) * h + max(0, cos(a)) ** 0.43 * relief(x, y)))


def headpaint(t, v):
    x, y, d = headpoint(t, v)
    if cos(t * tau) < 0.155:
        return (343 + 12 * sin(6 * v), 174 + 44 * v)
    return (x, min(y, 301))


grid("Ruled forehead", headpoint, 128, 101, panel, headpaint)


# Thin lip pinched around the sealed mouth.
def press(t):
    u = 2 * t - 1
    return V((400 + 26 * u, 277 + 4 * u * u + 0.8 * cos(t * 14), 213 - 14 * u * u))


b.bone = "Jaw"
line(press, lambda t: 1.14 * sin(pi * t) ** 0.47, crease, 28)
for s in (-1, 1):
    b.bone = "Head"
    line(
        lambda t: press(t) + D * 1.57 * s + Z * 0.38,
        lambda t: 1.44 * sin(t * pi) ** 0.69,
        lip if s < 0 else wrinkle,
        33,
    )
    line(
        [
            (400 + 5 * s, 254, 226),
            (400 + 10 * s, 252, 219),
            (400 + 12 * s, 255, 219),
            (400 + 10 * s, 258, 219),
        ],
        (1.83, 0.67),
        skin,
        13,
    )
    orb((400 + 8 * s, 256, 222), 2.41, 2.73, 1.34, crease)
baton(
    curve([(400, 235, 212), (400, 251, 225), (400, 260, 229), (400, 264, 227)]),
    lambda t, v: 2.4 + 3.3 * sin(pi * t) ** 0.57,
    lambda t, v: (400 + 5 * sin(tau * v), 236 + t * 26),
    25,
    17,
)
for s in (-1, 1):
    b.bone = "Head"
    k = "." + str(s)
    b.bone = "Head"

    # Recessed horizontal palpebral fissure, a pin of light and lid rolls.
    def eye(t, v):
        u = 2 * t - 1
        return V(
            (
                400 + s * (29 + 11 * u),
                234 - 1.82 * u + 5.14 * (v - 0.5) * sin(pi * t) ** 0.629,
                197 - 5.38 * u - 4.37 * u * u,
            )
        )

    grid("Cloud", eye, 24, 11, hair)
    b.bone = "Eye" + k
    orb((400 + 29 * s, 234, 197.11), 3.38, 2.81, 1.66, trim, 13)
    orb((400 + 29 * s, 234, 198.66), 1.93, 2.09, 0.69, dark, 11)
    orb((401 + 29 * s, 233, 199.19), 0.68, 0.56, 0.44, shine, 8)
    for j in (0, 1):
        b.bone = "Lid" + k if not j else "Head"

        def lid(t, v):
            return eye(t, j) + V(
                (
                    0,
                    (j * 2 - 1) * v * 6,
                    1.95 + 0.83 * sin(pi * v) - 4 * v - 4 * abs(2 * t - 1) ** 5,
                )
            )

        grid(
            "Veiled lid",
            lid,
            29,
            7,
            panel,
            lambda t, v: (400 + s * (18 + 22 * t), 234 + (j * 2 - 1) * (3 + 5 * v)),
        )
        line(lambda t: lid(t, 0), lambda t: 1.02 * sin(pi * t) ** 0.39, crease, 24)
        for h in range(2):
            line(
                lambda t: lid(t, 0.29 + h * 0.51),
                lambda t: 0.84 * sin(pi * t) ** 0.56,
                wrinkle,
                24,
            )
# Centre part and wisps curling out over the collar.
b.bone = "Head"
for s in (-1, 1):
    for i in range(47):
        p = V((400 + s * rand(0, 15), rand(151, 164), rand(119, 145)))
        q = V((400 + s * rand(57, 82), rand(202, 281), rand(76, 156)))
        path = curve(
            [
                p,
                p + X * (25 * s) + D * 4 + Z * 6,
                q - D * 39 - X * s * 14,
                q,
                q + D * 17 - X * s * 11,
            ]
        )
        line(
            lambda t: path(t) + V((1.2 * sin(21 * t + i), 0, 3 * sin(19 * t + i))),
            (rand(0.43, 1.57), 0.03),
            hair if i % 3 else silver,
            19,
            4,
        )
# Three ruffs, each with its own pleat frequency, profile and lace edge.
b.bone = "Ruff"
orb((400, 326, 76), 66, 61, 69, lace, 18)
for j, n in enumerate((39, 48, 56)):

    def pleat(t, v):
        a = tau * t
        u = tau * n * t + 0.27 * j
        y = 280 + j * 34 + 47 * cos(a) - 17 * sin(a) ** 2
        fold = 11 * sin(u) + 1.96 * cos(u * 2)
        radius = 53 + 17 * j + (76 + 6 * j) * v
        flounce = fold * (0.38 + 0.69 * v) + 4 * sin(11 * a + j) * v * v
        return V(
            (
                400 + (radius + 5 * sin(2 * u) * v) * sin(a),
                y + v * (7 + 12 * j - 14 * sin(a) ** 2) + flounce,
                98 + (radius + 6 * j + 7 * cos(2 * u) * v) * cos(a),
            )
        )

    def linen(t, v):
        return (352 + 26 * cos(t * tau * 6), 308 + 22 * v + 39 * j)

    grid("Knife pleat", pleat, n * 9, 11, panel, linen)
    for v in (0.911, 1):
        line(
            lambda t: pleat(t, v),
            1.71 if v == 1 else 1.16,
            thread if j < 2 else silver,
            n * 9,
            4,
        )
    for i in range(n):
        t = i / n
        path = lambda w: pleat(
            (i + 0.32 + 0.29 * sin(tau * w)) / n, 0.917 + 0.083 * cos(tau * w)
        )
        line(path, 1.12, cream, 13, 4)
        if j == 0:
            line(lambda u: pleat(t + 0.014, u), 0.92, thread, 10, 4)
        else:
            line(
                lambda w: pleat(
                    (i + 0.5 + 0.39 * cos(tau * w)) / n,
                    1.023 + 0.047 * sin(2 * tau * w),
                ),
                0.94,
                silver if j == 2 else thread,
                13,
                4,
            )


# Rolled interior folds meet the chin and cast shadows inside the ruff.
def stock(t, v):
    a = t * tau
    r = 56 + 42 * v + 7 * cos(41 * a) * sin(v * pi)
    return V(
        (
            400 + r * sin(a),
            265 + 35 * cos(a) - 19 * sin(a) ** 2 + 46 * v + 8 * cos(31 * a + 3 * v),
            130 + r * cos(a),
        )
    )


grid(
    "Stock",
    stock,
    179,
    11,
    panel,
    lambda t, v: (340 + 22 * sin(t * tau * 3), 294 + 37 * v),
)
for j in range(2):
    line(lambda t: stock(t, 0.14 + 0.39 * j), 1.49, thread, 193, 4)
b.bone = "Head"
state = rng.getstate()
for s in (-1, 1):
    for i in range(64):
        t = rand(0.003, 0.114)
        p = V((400 + s * rand(4, 21), rand(151, 158), 143 + rand(-8, 11)))
        q = V((400 + s * rand(55, 76), rand(196, 244), rand(78, 159)))
        path = curve(
            [
                p,
                p + X * 23 * s + D * 8 + Z * 7,
                q - D * 17 - X * s * 12,
                q,
                q + D * rand(13, 47) - X * 12 * s,
            ]
        )
        line(
            lambda u: path(u) + Z * 1.47 * sin(21 * u + i),
            (0.96, 0.06),
            silver if i % 4 else hair,
            14,
            4,
        )
rng.setstate(state)
# The iron comb floats between two real rear knees on articulated
# beaded chains. The teeth point under the lip of the hoop.
b.bone = "Halo"


def hoop(t):
    a = tau * t
    return V((400 + 131 * sin(a), 102 - 41 * cos(a), -20 - 136 * cos(a)))


for j in range(3):
    line(
        lambda t: hoop(t) + D * (j - 1) * 7,
        5.23 if j == 1 else 2.09,
        iron if j == 1 else coal,
        77,
        9,
    )
for i in range(32):
    a = i / 32
    p = hoop(a)
    out = V((sin(a * tau), 0, -cos(a * tau)))
    q = p + D * 38 - out * 19
    line([p + D * 3, q], (6, 0.19), coal, 8, 6)
    line([p + out * 5 + D * 8, q], (0.84, 0.1), brass, 7, 4)
    orb(p + out * 6, 3.88, 3.88, 3.88, iron, 8)
line([hoop(0) - D * 4, hoop(0) - D * 39], (6, 1), coal, 8, 7)
orb(hoop(0) - D * 22, 6, 8, 6, iron, 12)
for s in (-1, 1):
    b.bone = "Chain." + str(s)
    p = V((400 + 216 * s, 13, -72))
    q = V((400 + 126 * s, 83, -71))
    line([p, q], 2.6, coal, 7)
    for i in range(7):
        v = p.lerp(q, i / 6)
        orb(v, 6.48, 6.48, 6.48, coal, 9)
        orb(v + Z * 5 - X * 2, 1.4, 1.4, 1.4, silver, 6)
    braid(q, 7, 7, 2, iron, 16)
# A second pair of limbs folds backwards behind the seat. Take the
# veil well over each kneecap but leave the light skin visible above it.
for s in (-1, 1):
    k = "." + str(s)
    b.bone = "Rear" + k
    stem = curve(
        [
            (400 + 162 * s, 702, -147),
            (400 + 211 * s, 347, -111),
            (400 + 225 * s, 102, -106),
        ]
    )
    baton(
        stem,
        lambda t, v: 56 + 9 * cos(9 * tau * v + 7 * t),
        lambda t, v: (188 + 29 * sin(tau * v), 541 - 331 * t),
        19,
        22,
    )
    b.bone = "Knee" + k

    def kneepoint(t, v):
        a = tau * t
        x, y, d, r, h = rows(
            [
                (226, 11, -76, 0, 0),
                (226, 14, -76, 23, 31),
                (225, 26, -75, 41, 49),
                (225, 59, -74, 55, 63),
                (225, 111, -67, 54, 69),
                (230, 196, -62, 46, 54),
                (238, 259, -56, 36, 41),
            ],
            v,
        )
        f = (2 * sin(11 * a + v * 4) + 3 * sin(7 * a - v * 6)) * sin(pi * v)
        return V((400 + s * x + (r + f) * sin(a), y, d + (h + f) * cos(a)))

    def knee_uv(t, v):
        p = kneepoint(t, v)
        return (170 + 33 * sin(tau * t), max(21, min(112, p.y)))

    grid("Patella", kneepoint, 42, 29, panel, knee_uv)
    for i in range(6):
        line(
            lambda t: kneepoint(0.09 * i - 0.24 + 0.029 * sin(t * 6), 0.38 + 0.41 * t),
            lambda t: 1.97 * sin(pi * t),
            silver,
            19,
        )
    b.bone = "Veil" + k

    def hang(t, v):
        a = tau * t
        y = (
            72
            + 65 * cos(a + 0.51 * s)
            + v * (933 - 45 * cos(a))
            + v**3 * (29 * sin(a * 7) - 22 * cos(a * 11))
        )
        r = 69 + 47 * v + 33 * v**3 + 12 * cos(a * 13 + 4 * v) + 6 * sin(a * 27 - 9 * v)
        x = 229 + 97 * v - 25 * v**3
        return V((400 + s * x + r * sin(a), y, -81 + (r + 49 * v) * cos(a)))

    grid(
        "Veil",
        hang,
        74,
        43,
        panel,
        lambda t, v: (159 + 43 * sin(t * tau), 244 + 741 * v),
    )
    for j in range(3):
        line(lambda t: hang(t, 0.004 + 0.014 * j), 2.01, trim if j == 1 else stuff, 61)
    for j in range(22):
        t = (j + 0.51) / 22
        path = lambda u: hang(t + 0.013 * cos(8 * u), u)
        line(
            path, lambda u: 4.3 * sin(pi * u) ** 0.319, trim if j % 4 else stuff, 24, 5
        )
    for j in range(19):
        t0 = j / 19

        def outer(t, v):
            p = hang(t0 + 0.079 * t, 0.101 + v * (0.368 + 0.219 * cos(j * 7)))
            out = V((sin(tau * t0), 0.16, cos(tau * t0)))
            return p + out * (21 * v + 6 * sin(9 * t)) + D * (34 * sin(t * 9) * v)

        grid(
            "Weeping cloth",
            outer,
            7,
            9,
            panel,
            lambda t, v: (174 + 21 * t, 241 + 216 * v),
        )
        line(lambda v: outer(0, v), 1.57, trim, 12)
    for j in range(27):
        a = (j + 0.1) / 27
        p = hang(a, 0.907)
        q = hang(a, 1)
        line([p, q, q + D * rand(8, 33) + X * rand(-14, 16)], (11, 0.2), stuff, 7)
    # Small jet crosses break up the heavier black cloth on the back.
    for i in range(3):
        t0 = 0.51 + 0.053 * (i - 1)
        line(lambda v: hang(t0, 0.111 + v * 0.61) - Z * 4, 2.18, coal, 21)
        for j in range(10):
            p = hang(t0, 0.11 + 0.061 * j) - Z * 5
            orb(p, 5, 6, 5, coal, 7)
            if i == 1:
                line([p - X * 13, p + X * 13], 2.13, iron, 6)
b.bone = "Spine"


def bodice(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (296, 45, 54, 56),
            (346, 29, 117, 78),
            (395, 22, 157, 103),
            (446, 31, 158, 101),
            (515, 11, 135, 102),
            (588, -23, 113, 96),
            (656, -44, 141, 113),
            (756, -51, 163, 141),
        ],
        v,
    )
    f = 8 * sin(a * 16 - 4 * v) + 5 * sin(a * 29 + 7 * v)
    return V((400 + (r + f) * sin(a), y + 9 * cos(9 * v + a * 6), d + (h + f) * cos(a)))


grid(
    "Velvet",
    bodice,
    61,
    41,
    panel,
    lambda t, v: (399 + 49 * sin(t * tau), 444 + 182 * v),
)
for s in (-1, 1):
    for j in range(3):
        line(
            lambda t: bodice(s * (0.077 + 0.021 * j), 0.274 + 0.59 * t), 2.61, trim, 26
        )
for j in range(3):
    path = curve(
        [
            (400 - 112, 374 + j * 22, 83),
            (359, 442 + j * 26, 144),
            (400, 466 + j * 28, 156),
            (441, 442 + j * 26, 144),
            (512, 374 + j * 22, 83),
        ]
    )
    line(path, 2.04, coal, 27)
    for i in range(21):
        p = path((i + 0.5) / 21)
        orb(p, 5.74, 5.74, 5.74, coal, 7)
b.bone = "Pendant"
line([(399, 412, 104), (399, 449, 164), (400, 558, 158)], 3.3, coal, 15)
for j in range(4):
    p = V((400, 464 + 27 * j, 161))
    orb(p, 8, 11 + j, 8, coal, 11)
    orb(p + Z * 7, 2, 2, 2, silver, 6)
# Layered skirt, beaded over both knees. Each flounce has its own
# scalloped hem so that the layers separate with the lower limbs.
b.bone = "Train"


def skirt(t, v):
    a = tau * t
    y, d, r, h = rows(
        [
            (586, -51, 127, 118),
            (651, 1, 201, 192),
            (719, 53, 245, 258),
            (896, 4, 281, 276),
            (1046, -49, 313, 274),
            (1097, -61, 351, 297),
        ],
        v,
    )
    f = 11 * sin(19 * a + 5 * v) + 8 * cos(a * 31 + v * 2) + 6 * sin(a * 51 - v * 3)
    return V((400 + (r + f) * sin(a), y + v * 19 * sin(a * 11), d + (h + f) * cos(a)))


grid(
    "Mourning skirt",
    skirt,
    114,
    37,
    panel,
    lambda t, v: (285 + 33 * sin(6 * tau * t), 671 + 341 * v),
)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    baton(
        curve([a, a.lerp(e, 0.54) - D * 31, e]),
        lambda t, v: 72 + 6 * cos(tau * 9 * v),
        lambda t, v: (263 + 29 * sin(tau * v), 701 + 52 * t),
        19,
        18,
    )
    b.bone = "Calf" + k
    baton(
        curve([e, e.lerp(w, 0.49) - Z * 29, w]),
        lambda t, v: 43 + 23 * sin(t * pi),
        lambda t, v: (285 + 27 * sin(tau * v), 807 + 161 * t),
        21,
        17,
    )
    b.bone = "Lace" + k
    for j in range(3):

        def flounce(t, v):
            a = (t - 0.5) * 3.73
            y = (
                678
                + j * 94
                + v * (151 - 7 * j)
                + 34 * sin(a) ** 2
                + v * v * (16 * cos(9 * a) + 11 * sin(18 * a))
            )
            r = (
                81
                + v * 51
                + 18 * j
                + 11 * sin(14 * a + v * 3)
                + 7 * sin(a * 24 - 4 * v)
            )
            return V(
                (
                    400 + s * (101 + 29 * j) + r * sin(a),
                    y,
                    221 - j * 39 + (0.843 * r) * cos(a),
                )
            )

        grid(
            "Lace overskirt",
            flounce,
            63,
            18,
            panel,
            lambda t, v: (243 + 51 * sin(5 * t), 699 + j * 84 + 124 * v),
        )
        for i in range(22):
            p = flounce(i / 22, 0.89)
            q = flounce(i / 22, 1)
            line(
                [p, q - X * 4, q + D * rand(7, 28)],
                (7.21, 0.14),
                trim if i % 4 else stuff,
                8,
            )
        line(lambda t: flounce(t, 0.993), 2.14, trim, 59)
    for j in range(2):
        string = curve(
            [
                (400 + s * (84 + j * 24), 682, 286),
                (400 + s * (141 + j * 26), 746, 312),
                (400 + s * (178 + j * 24), 856, 291),
                (400 + s * (193 + j * 16), 954, 229),
            ]
        )
        line(string, 1.94, coal, 22)
        for i in range(20):
            p = string(i / 20)
            orb(p, 6.38, 7.12, 6.38, coal, 7)
    b.bone = "Foot" + k
    orb(w + D * 27, 39, 49, 48, lace, 13)
    line([w - D * 16, w + D * 27], (38, 42), silver, 9, 17)

    def shoe(t, v):
        a = tau * t
        y, d, h, r = rows(
            [
                (1054, 11, 45, 32),
                (1087, 24, 66, 38),
                (1128, 72, 114, 47),
                (1157, 83, 132, 51),
                (1169, 83, 132, 51),
                (1171, 83, 132, 47),
                (1171, 83, 0, 0),
            ],
            v,
        )
        off = d + h * cos(a)
        return V(
            (w.x + s * off * 0.269 + sin(a) * r * (1 - 0.32 * cos(a)), y, w.z + off)
        )

    grid(
        "Pointed shoe",
        shoe,
        29,
        24,
        panel,
        lambda t, v: (282 + 21 * sin(tau * t), 1068 + 91 * v),
    )
    for j in range(2):
        line(lambda t: shoe(t, 0.478 + j * 0.109), 2.39, trim if j else coal, 31)
    for j in range(8):
        u = j / 8
        line(
            lambda t: shoe(
                0.084 * cos(t * tau), 0.239 + 0.151 * u + 0.059 * sin(t * tau)
            )
            - D * 2,
            1.64,
            trim,
            15,
        )
# Crushed silk shoulders give way to fans of lace at each cuff.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    path = curve([a.lerp(e, -0.212), a, a.lerp(e, 0.56), e])
    upper = baton(
        path,
        lambda t, v: 57 + 26 * sin(t * pi) + 9 * cos(9 * tau * v + 8 * t),
        lambda t, v: (217 + 21 * sin(tau * v), 412 + t * 136),
        24,
        24,
    )
    for j in range(4):
        line(lambda t: upper(0.41 + 0.117 * j + 0.068 * sin(tau * t), t), 4.1, trim, 21)
    b.bone = "Forearm" + k
    center = curve([e, e.lerp(w, 0.41) - D * 17, w])
    lower = baton(
        center,
        lambda t, v: 44 + 29 * sin(pi * t) + 12 * cos(8 * tau * v + 6 * t),
        lambda t, v: (208 + 31 * sin(tau * v), 549 + 63 * t),
        33,
        29,
    )
    orb(e, 56, 64, 65, stuff, 13)
    for i in range(4):
        line(
            lambda t: lower(0.176 + 0.207 * i + 0.076 * cos(t * tau), t),
            3.91,
            trim if i % 2 else stuff,
            31,
        )
    cuff = baton(
        curve([center(0.71), w, w.lerp(e, -0.103)]),
        lambda t, v: 32 + 19 * sin(pi * t) + 7 * cos(tau * v * 16 + t * 4),
        lambda t, v: (277 + 17 * sin(tau * v), 592 + 31 * t),
        14,
        42,
    )
    for i in range(17):
        t0 = i / 17
        line(
            lambda t: cuff(0.681 + 0.25 * sin(t * tau), t0 + 0.031 * cos(t * tau)),
            1.27,
            silver,
            13,
        )
    b.bone = "Sleeve" + k

    def hem(t, v):
        a = t * tau
        r = 48 + 35 * v + 8 * sin(a * 11 - v * 6)
        return e + V(
            (
                r * sin(a) + v * 21 * s,
                -38 + v * (296 + 29 * sin(a * 5) + 14 * cos(a * 19)),
                76 * v + r * cos(a),
            )
        )

    grid(
        "Hang",
        hem,
        52,
        22,
        panel,
        lambda t, v: (146 + 39 * cos(t * tau), 561 + 213 * v),
    )
    for i in range(23):
        t = i / 23
        p = hem(t, 0.891)
        q = hem(t, 1)
        line([p, q + X * 7, q + D * rand(14, 44)], (9.8, 0.32), trim, 8)
    b.bone = "Hand" + k
    palm = V((400 + s * 56, 647, 324))
    # Rounded, narrowing metacarpals that taper into the fingers.
    palmcurve = curve(
        [
            w.lerp(palm, -0.308),
            w,
            w.lerp(palm, 0.646),
            palm,
            palm + D * 21 - X * s * 12 + Z * 14,
        ]
    )

    def palmradius(t, v):
        strength = 1 - max(0, (t - 0.731) / 0.269) ** 1.6
        return 0.75 + strength * (17 + 6 * sin(t * pi) + 2.2 * cos(tau * 6 * v))

    baton(
        palmcurve,
        palmradius,
        lambda t, v: (323 + 12 * sin(tau * v), 612 + 34 * t),
        24,
        21,
    )
    for i in range(4):
        a = i - 1.5
        line(
            [
                w + X * 7 * a + Z * 15,
                w.lerp(palm, 0.57) + X * 9 * a + Z * 19,
                palm + X * 11 * a + D * 6 + Z * 11,
            ],
            lambda t: 2.14 * sin(pi * t),
            skin,
            19,
        )
    for j in range(5):
        u = j - 1.5
        a = palm + V((s * 11 * u, 6 * u, -3 * u))
        h = a + V((-s * (18 - 3 * u), 29 + 5 * j, 21))
        q = h + V((-s * 9, 19, 3))
        tip = q + V((-s * 4, 19, -24))
        if j == 4:
            a = w.lerp(palm, 0.591) - X * s * 16
            h = V((400 + s * 36, 627, 319))
            q = h - X * 19 * s + D * 18
            tip = q - X * s * 9 + D * 15 - Z * 7
        finger = curve([w.lerp(a, 0.317), a, h, q, tip])
        baton(
            finger,
            lambda t, v: 8.6 - 2.73 * t + 1.26 * cos(t * 8 * pi),
            lambda t, v: (321 + 7 * sin(tau * v), 621 + 31 * t),
            23,
            11,
        )
        line([w + Z * 12, a + Z * 11, h + Z * 7], (2.23, 1.36), skin, 18)
        for z in (0.25, 0.5, 0.75):
            orb(finger(z), 6.67, 7.11, 6.31, skin, 8)
        orb(tip, 4.3, 5, 4.91, skin)
        orb(tip - D * 6 + Z * 6, 3.43, 5, 1.67, silver)
# The handkerchief opens across her lap, narrows to a torn train
# and unfurls down a three-joint chain.
b.bone = "Kerchief"


def linen(t, v):
    x, y, d, r = rows(
        [
            (409, 643, 299, 81),
            (402, 702, 328, 96),
            (366, 801, 347, 74),
            (349, 926, 362, 53),
            (361, 1031, 382, 34),
            (367, 1112, 404, 18),
        ],
        v,
    )
    a = t * 2 - 1
    y += (21 * sin(6 * t) + 8 * sin(31 * t)) * v + 22 * (1 - v) * a * a
    return V(
        (
            x + r * a + 7 * sin(5 * t + 7 * v),
            y,
            d
            + 11 * sin(8 * t * pi + v * 4)
            + 6 * cos(19 * t * pi - v * 5)
            + 7 * cos(a * 4 * pi + v * 8),
        )
    )


grid(
    "Last handspan",
    linen,
    57,
    49,
    panel,
    lambda t, v: (331 + 28 * t + 8 * sin(21 * t + v * 4), 734 + 193 * v),
)
for i in (0, 1):
    for j in range(3):
        line(
            lambda t: linen(abs(i - 0.021 * j), t) + Z * 2,
            1.71,
            silver if j == 1 else cream,
            57,
        )
    for j in range(32):
        v0 = (j + 0.5) / 32
        line(
            lambda t: linen(abs(i - 0.033 * cos(t * tau)), v0 + 0.02 * sin(t * tau))
            + Z * 3,
            0.96,
            thread,
            11,
            4,
        )
for i in range(12):
    t0 = i / 12
    line(lambda t: linen(t0, t) + Z * 2, 1.13, cream, 38, 4)
for i in range(11):
    p = linen(i / 11, 0.97)
    q = linen(i / 11, 1)
    line(
        [p, q, q + V((rand(-9, 19), rand(7, 16), rand(1, 17)))], (3.86, 0.19), cream, 9
    )
finish(body, rig, None)
groups = body.vertex_groups
for name in ("Root", "Border", "Tip"):
    groups.new(name=name)
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    x, y, d = v.co.x * S + 400, 1171 - v.co.z * S, -v.co.y * S
    if label == "Spine":
        other = "Root"
        t = (y - 512) / 164
    elif label == "Kerchief":
        if y < 874:
            other = "Border"
            t = (y - 757) / 117
        else:
            groups[label].add([v.index], 0, "REPLACE")
            label = "Border"
            other = "Tip"
            t = (y - 902) / 113
    elif label.startswith("Forearm."):
        wrist = world(arms[1 if label.endswith(".1") else -1][-1])
        other = label.replace("Forearm.", "Hand.")
        t = (0.131 - (v.co - wrist).length) / 0.089
    elif label.startswith("Veil."):
        other = "Root"
        t = (y - 733) / 311
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], 1 - t, "REPLACE")
    groups[other].add([v.index], t, "REPLACE")
counts = dict(Idle=108, Move=58, Attack=99, Hit=26, Victory=103, Yield=79)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    rise = sin(p) * float(name in ("Idle", "Move"))
    watch = beat("Idle", 0.127, 0.331, 0.537, 0.837)
    blink = beat("Idle", 0.187, 0.213, 0.221, 0.255) + beat(
        "Idle", 0.638, 0.68, 0.684, 0.718
    )
    step = sin(p) * float(name == "Move")
    rock = (1 - cos(p)) * float(name == "Move")

    def act(a, b, c, d):
        return beat("Attack", a / 99, b / 99, c / 99, d / 99)

    gather = act(0, 21, 22, 37)
    lift = act(18, 37, 38, 52)
    whip = act(38, 54, 54, 72)
    snap = act(41, 54, 54, 67)
    settle = act(57, 73, 74, 99)
    recoil = beat("Hit", 0, 0.267, 0.301, 0.771)
    shock = beat("Hit", 0.233, 0.602, 0.632, 0.99)
    read = beat("Victory", 0, 0.288, 0.418, 0.631)
    display = beat("Victory", 0.344, 0.653, 0.718, 0.99)
    recoil2 = beat("Yield", 0, 0.169, 0.172, 0.429)
    bow = beat("Yield", 0.164, 0.661)
    drop = beat("Yield", 0.456, 0.901)
    shift = V(
        (
            0.012 * rise
            + 0.024 * step
            - 0.029 * gather
            - 0.051 * lift
            + 0.021 * whip
            + 0.026 * recoil
            - 0.033 * read
            + 0.031 * display
            + 0.042 * bow,
            0.014 * step
            + 0.013 * gather
            + 0.032 * lift
            - 0.037 * whip
            + 0.039 * recoil
            + 0.024 * read
            - 0.018 * display
            - 0.013 * bow,
            -0.008 * step**2
            + 0.008 * rise
            - 0.019 * gather
            + 0.015 * lift
            - 0.034 * whip
            - 0.021 * recoil
            + 0.014 * display
            - 0.037 * bow
            - 0.018 * drop,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.029 * rise
        + 0.053 * watch
        + 0.043 * step
        + 0.079 * gather
        - 0.126 * lift
        + 0.175 * whip
        + 0.104 * settle
        - 0.178 * recoil
        + 0.097 * shock
        + 0.164 * read
        - 0.128 * display
        - 0.086 * recoil2
        + 0.231 * bow
        + 0.174 * drop
    )
    spin = (
        0.093 * watch
        + 0.063 * step
        - 0.086 * gather
        + 0.184 * lift
        - 0.067 * whip
        + 0.146 * recoil
        - 0.212 * read
        + 0.187 * display
        - 0.142 * bow
    )
    spine = (
        Q(Z, spin)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.023 * rise
            + 0.067 * gather
            - 0.077 * lift
            + 0.046 * whip
            + 0.089 * recoil
            - 0.07 * display
            + 0.153 * drop,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        -0.238 * watch
        - 0.061 * step
        + 0.116 * gather
        - 0.216 * lift
        + 0.113 * whip
        + 0.084 * shock
        + 0.229 * read
        - 0.113 * display
        + 0.163 * bow,
    ) @ Q(
        X,
        -0.021 * rise
        - 0.061 * watch
        + 0.091 * gather
        - 0.063 * lift
        + 0.092 * whip
        - 0.114 * recoil
        + 0.139 * read
        - 0.088 * display
        + 0.174 * drop,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.011 * rise
            + 0.024 * watch
            + 0.071 * whip
            + 0.083 * recoil
            + 0.069 * display
            + 0.041 * bow,
        ),
    )
    key("Ruff", Q(X, -0.357 * pitch + 0.018 * step - 0.045 * recoil - 0.04 * display))
    key(
        "Pendant",
        Q(
            X,
            -0.81 * pitch
            + 0.137 * step
            - 0.244 * whip
            + 0.172 * settle
            - 0.23 * recoil
            - 0.174 * display,
        )
        @ Q(Y, 0.038 * rise + 0.227 * lift - 0.214 * whip),
    )
    key(
        "Train",
        Q(Y, 0.014 * step - 0.018 * lift + 0.017 * recoil - 0.029 * bow),
        Z * (0.021 * whip + 0.026 * bow),
    )
    ring = Q(
        Z,
        0.079 * watch
        - 0.051 * step
        + 0.093 * lift
        - 0.079 * whip
        + 0.177 * recoil
        - 0.109 * display
        + 0.072 * drop,
    ) @ Q(
        X,
        0.051 * rise
        + 0.047 * step
        - 0.071 * gather
        - 0.166 * lift
        + 0.187 * whip
        - 0.218 * recoil
        + 0.13 * read
        - 0.164 * display
        + 0.258 * bow,
    )
    ringpos = Z * (
        0.009 * rise
        - 0.023 * step**2
        + 0.031 * lift
        - 0.046 * whip
        + 0.034 * recoil
        - 0.136 * bow
    )
    key("Halo", ring, ringpos)
    # Anchor both hands to the same folded top edge. The two lower
    # joints pick up the snap later and roll back against the recovery.
    cloth = Q(
        Y,
        0.046 * rise
        + 0.143 * step
        + 0.092 * gather
        - 0.211 * lift
        - 0.069 * whip
        + 0.143 * recoil
        + 0.246 * read
        - 0.177 * display
        + 0.177 * bow,
    ) @ Q(
        X,
        -0.021 * rise
        - 0.063 * step
        - 0.071 * gather
        + 0.161 * lift
        - 0.789 * snap
        - 0.281 * settle
        - 0.227 * recoil
        + 0.127 * read
        - 0.306 * display
        - 0.302 * bow,
    )
    travel = V(
        (
            0.009 * rise
            + 0.024 * step
            - 0.071 * gather
            + 0.046 * lift
            + 0.001 * whip
            - 0.048 * recoil
            + 0.077 * read
            - 0.108 * display
            + 0.086 * drop,
            0.013 * step
            + 0.056 * gather
            + 0.073 * lift
            - 0.159 * whip
            + 0.012 * recoil
            + 0.134 * read
            - 0.041 * display
            + 0.043 * drop,
            0.009 * rise
            + 0.018 * rock
            + 0.079 * gather
            + 0.319 * lift
            + 0.127 * whip
            + 0.038 * settle
            + 0.081 * recoil
            + 0.243 * read
            + 0.298 * display
            + 0.043 * bow,
        )
    )
    key("Kerchief", cloth, travel)
    key(
        "Border",
        Q(
            X,
            -0.046 * rise
            + 0.093 * step
            + 0.118 * gather
            - 0.243 * lift
            + 0.172 * settle
            + 0.184 * recoil
            - 0.167 * read
            + 0.187 * display
            - 0.103 * drop,
        ),
    )
    key(
        "Tip",
        Q(
            Y,
            0.122 * rise
            + 0.16 * step
            - 0.239 * gather
            + 0.277 * lift
            + 0.331 * settle
            - 0.251 * recoil
            - 0.279 * read
            + 0.24 * display
            + 0.183 * drop,
        )
        @ Q(
            X,
            -0.061 * rise
            + 0.175 * step
            - 0.146 * gather
            - 0.221 * lift
            + 0.137 * settle
            - 0.238 * recoil
            + 0.217 * read
            - 0.311 * display,
        ),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Lid" + k,
            Q(),
            -Z * (0.0086 * blink + 0.006 * recoil + 0.007 * drop + 0.0023 * watch),
        )
        key(
            "Eye" + k,
            Q(
                Z,
                0.173 * watch
                + 0.107 * step
                - 0.126 * lift
                + 0.136 * read
                - 0.167 * display,
            )
            @ Q(
                X,
                0.081 * rise
                + 0.177 * gather
                - 0.113 * lift
                + 0.121 * read
                + 0.19 * drop,
            ),
        )
        key(
            "Sleeve" + k,
            Q(
                X,
                -0.096 * step
                + 0.113 * gather
                + 0.316 * lift
                - 0.272 * whip
                + 0.138 * settle
                + 0.267 * recoil
                + 0.179 * read
                - 0.221 * display
                + 0.117 * bow,
            )
            @ Q(Y, s * (0.031 * rise + 0.147 * lift + 0.093 * recoil - 0.168 * drop)),
            Z * (0.117 * bow),
        )
        # The legs behind her support both ends of the iron halo.
        rear = Q(
            Y,
            s
            * (
                0.011 * rise
                + 0.014 * s * step
                - 0.028 * gather
                + 0.051 * lift
                - 0.032 * whip
                + 0.031 * recoil
                - 0.031 * read
                + 0.052 * display
                + 0.072 * bow
            ),
        )
        knee = Q(
            X,
            -0.062 * rise
            + 0.071 * s * step
            + 0.095 * gather
            - 0.149 * lift
            + 0.139 * whip
            - 0.167 * recoil
            + 0.191 * read
            - 0.183 * display
            + 0.21 * drop,
        )
        key("Rear" + k, rear)
        key("Knee" + k, knee)
        key(
            "Veil" + k,
            Q(
                X,
                -0.041 * rise
                - 0.091 * s * step
                - 0.139 * gather
                + 0.124 * lift
                - 0.081 * whip
                + 0.229 * recoil
                - 0.117 * read
                + 0.138 * display
                - 0.151 * drop,
            ),
        )
        h0 = world((400 + 167 * s, 653, -142))
        h1 = world((400 + 225 * s, 94, -76))
        a0 = world((400 + 216 * s, 13, -72))
        a1 = world((400 + 126 * s, 83, -71))
        anchor = h0 + rear @ (h1 - h0 + knee @ (a0 - h1))
        vec = world(halo) + ring @ (a1 - world(halo)) + ringpos - anchor
        key("Chain" + k, (rear @ knee).inverted() @ (a1 - a0).rotation_difference(vec))
        chain = rig.pose.bones["Chain" + k]
        chain.scale = (vec.length / (a1 - a0).length,) * 3
        chain.keyframe_insert("scale", frame=f)
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo = "Arm", "Forearm"
                parent = spine
                delta = (
                    world(pinch)
                    + travel
                    + cloth @ (w - world(pinch))
                    - (world(cage) + spine @ (a - world(cage)))
                )
            else:
                up, lo = "Thigh", "Calf"
                parent = Q()
                foot = V(
                    (s * 0.013 * step**2, -0.096 * s * step, 0.064 * max(0, s * step))
                )
                key("Foot" + k, Q(), foot)
                delta = w + foot - a - shift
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
            if arm:
                key("Hand" + k, lower.inverted() @ cloth)
            else:
                key(
                    "Lace" + k,
                    upper.inverted()
                    @ Q(
                        X,
                        0.056 * s * step
                        + 0.069 * lift
                        - 0.093 * whip
                        + 0.131 * recoil
                        - 0.081 * drop,
                    ),
                )
            assert d <= u.length + v.length + 0.001, (
                name,
                f,
                up,
                k,
                d - u.length - v.length,
            )


bake(rig, counts.values(), pose)
