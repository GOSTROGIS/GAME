"""Orrabas. Build in Blender 4.3 with -- output/model.glb.

The painting is measured in pixels from the top left, with depth toward
the viewer. Model the skull, fleece and horns independently.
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
rig = bpy.data.objects.new("Orrabas", bpy.data.armatures.new("Baron of the Fold Below"))
scene.collection.objects.link(rig)
body = bpy.data.objects.new("The last shepherd", bpy.data.meshes.new("Orrabas"))
scene.collection.objects.link(body)
body.parent = rig
body.modifiers.new("Procession", "ARMATURE").object = rig
b = portrait(rig)
rng = random.Random(1914)
rand = rng.uniform
panel = paint(
    "Orrabas's register",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/orrabas.png",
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
S = 500


def world(p):
    x, y, d = p
    return V(((x - 400) / S, -d / S, (1120 - y) / S))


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
root = (400, 641, -154)
cage = (398, 562, -51)
neck = (425, 244, 142)
chin = (446, 269, 289)
nose = (446, 217, 406)
joint("Root", root)
joint("Spine", cage, "Root")
joint("Head", neck, "Spine")
joint("Jaw", chin, "Head")
joint("Beard", (446, 312, 324), "Jaw")
joint("Halo", nose, "Head")
joint("Skirt", root, "Root")
# Bent elbows and hocks make room for weight transfer on planted hands.
arms = {
    -1: ((173, 350, 42), (85, 547, -99), (84, 869, 189)),
    1: ((628, 349, 49), (728, 578, -112), (693, 878, 162)),
}
legs = {
    -1: ((287, 605, -202), (287, 804, -76), (299, 1018, -129)),
    1: ((530, 605, -236), (483, 809, -209), (486, 1018, -362)),
}
bells = []
for s in (-1, 1):
    k = "." + str(s)
    joint("Arm" + k, arms[s][0], "Spine")
    joint("Forearm" + k, arms[s][1], "Arm" + k)
    joint("Hand" + k, arms[s][2])
    joint("Thigh" + k, legs[s][0], "Root")
    joint("Calf" + k, legs[s][1], "Thigh" + k)
    joint("Foot" + k, legs[s][2])
    joint("Mane" + k, (404 + 186 * s, 298, 22), "Spine")
    joint("Ear" + k, (433 + s * 85, 172, 222), "Head")
    for name, parent, p in [
        ("Shoulder", "Mane" + k, (404 + s * 192, 361, 260)),
        ("Sleeve", "Forearm" + k, (404 + s * 318, 518 + 23 * s, 58)),
        ("Hip", "Skirt", (390 + s * 187, 649, 104)),
        ("Chest", "Spine", (413 + s * 56, 576, 168)),
        ("Elbow", "Forearm" + k, (404 + s * 353, 582, -162)),
        ("Back", "Spine", (410 + s * 176, 391, -362)),
    ]:
        bells.append((name + k, V(p), parent))
        joint(name + k, p, parent)
bpy.ops.object.mode_set(mode="OBJECT")
blood = enamel("Gums", (0.126, 0.045, 0.031))
flesh = enamel("Frost scald", (0.178, 0.096, 0.066), 0, 0.56)
hoof = enamel("Split horn", (0.046, 0.027, 0.018), 0.03, 0.61)
horn = enamel("Weathered keratin", (0.106, 0.061, 0.036), 0, 0.61)
ruin = enamel("Scoured bone", (0.26, 0.163, 0.091))
wheat = enamel("Winter hay", (0.374, 0.215, 0.069))
clot = enamel("Scarred hide", (0.091, 0.043, 0.026))
wool = enamel("Dirty fleece", (0.176, 0.108, 0.056))
lock = enamel("Coarse wool", (0.286, 0.202, 0.132))
void = enamel("Empty sockets", (0.004, 0.002, 0.001), 0, 1)
# The torn skull has two shells parted down the middle. The sockets are
# negative relief with a bony orbital rim and a separate, dark lining.
b.bone = "Head"


def head(t, v):
    a = tau * t
    x, y, d, r, h = rows(
        [
            (432, 63, 216, 0, 0),
            (431, 82, 211, 76, 66),
            (435, 131, 213, 97, 89),
            (439, 201, 222, 91, 88),
            (444, 257, 252, 73, 87),
            (446, 304, 242, 58, 69),
            (445, 324, 224, 0, 0),
        ],
        v,
    )
    f = 3.5 * sin(a * 13 + 6 * v) + 2 * cos(a * 21 - 9 * v)
    return V((x + (r + f) * sin(a), y, d + (h + f) * cos(a)))


grid(
    "Under skull",
    head,
    58,
    29,
    panel,
    lambda t, v: (346 + 16 * sin(tau * t), 241 + 87 * v),
)
for s in (-1, 1):

    def skull(t, v):
        x, y, d, r, h = rows(
            [
                (431, 19 - 11 * s, 208, 12, 22),
                (433, 50, 221, 54, 68),
                (433, 97, 244, 83, 89),
                (435, 139, 253, 93, 93),
                (439, 169, 269, 85, 96),
                (442, 196, 276, 72, 109),
                (444, 229, 266, 53, 113),
                (446, 277 - 6 * s, 265, 86, 42),
            ],
            v,
        )
        a = t * 3.14
        u = sin(a)
        c = cos(a)
        gap = 4 + 1.26 * sin(v * 93) + 2.5 * cos(21 * v) + peak(y, 56, 24) * 5
        tip = max(0, min(1, (y - 181) / 86))
        X0 = r * u + gap + tip**2 * (65 - 51 * u)
        tear = (4 * sin(a * 9 + 31 * v) + 2 * sin(25 * a + 7 * v)) * sin(pi * v)
        x += s * (X0 + tear)
        y -= tip * (39 * peak(u, 0.426, 0.28) + 19 * sin(a * 5) ** 4)
        R = sqrt(((X0 - 61) / 23) ** 2 + ((y - 166) / 27) ** 2)
        relief = -41 * exp(-(R**4)) + 13 * peak(R, 1.247, 0.178)
        relief += 14 * peak(X0, 16, 9) * peak(y, 174, 51) + 21 * peak(
            X0, 68, 18
        ) * peak(y, 121, 18)
        d += c * (h + relief + tear + 2 * cos(a * 23 + v * 38))
        return V((x, y, d))

    def bone_uv(t, v):
        x, y, d = skull(t, v)
        if t > 0.54:
            return (401 + 14 * sin(tau * t), 76 + 68 * v)
        return (x, max(47, min(218, y)))

    grid("Split crown", skull, 59, 57, panel, bone_uv)
    # Cut edges along bridge of snout.
    for t in (0, 1):
        grid("Cut", lambda u, v: skull(t, v) - Z * 33 * u, 5, 46, ruin)
    for j in range(6):
        t = 0.057 + j * 0.024
        line(
            lambda v: skull(t + 0.009 * sin(11 * v + 2 * j), 0.373 + 0.601 * v),
            lambda t: 2.33 * sin(pi * t) ** 0.55,
            ruin,
            27,
        )
    orb((439 + s * 61, 165, 278), 26, 28, 17, void, 21)
    for i in range(7):
        a = pi * (i + 0.19) / 7
        p = V((439 + s * (61 - 27 * cos(a)), 166 - 29 * sin(a), 337 + 11 * cos(a)))
        line(
            [p - D * 21 - Z * 12, p, p + D * (5 + 8 * cos(a * 6)) + Z * 4],
            (4, 0.22),
            ruin,
            10,
        )
    # Cracks in the bony forehead terminate at the top of each socket.
    for k in range(4):
        line(
            lambda t: skull(
                0.003 + t * 0.191,
                0.206 + 0.093 * k + 0.061 * t + 0.008 * cos(35 * t + k),
            )
            + Z * 0.92,
            lambda t: 1.15 * (1 - t),
            hoof,
            24,
        )
    line(
        [(444 + 9 * s, 171, 368), (446 + 17 * s, 206, 391), (446 + s * 12, 216, 405)],
        (12, 6),
        ruin,
        14,
    )
    orb((446 + s * 13, 201, 395), 4, 10, 3, void)
    b.bone = "Ear." + str(s)
    path = curve(
        [(437 + s * 78, 168, 216), (433 + s * 122, 158, 181), (435 + s * 161, 183, 144)]
    )
    baton(
        path,
        lambda t, v: 3 + sin(pi * t) ** 0.7 * (22 + 8 * cos(tau * 2 * v)),
        lambda t, v: (325 + 58 * t, 172 + 9 * sin(tau * v)),
        26,
        15,
    )
    for i in range(8):
        p = path(0.15 + i * 0.09) + Z * 11
        line([p, p + D * 19 + X * (9 * s), p + D * 42], (6, 0.1), horn, 10)
    b.bone = "Head"
# Flaring cheekbones shoulder the skull on either side of the mouth.
for s in (-1, 1):

    def cheek(t):
        return curve(
            [
                (441 + 71 * s, 193, 319),
                (444 + 62 * s, 213, 353),
                (444 + s * 73, 247, 352),
                (444 + s * 83, 288, 339),
            ]
        )(t)

    baton(
        cheek,
        lambda t, v: (18 + 5 * sin(v * tau * 6)) * (1 - t) ** 0.574 + 0.31,
        lambda t, v: (445 + s * (62 + 16 * t + 6 * cos(v * tau)), 192 + 67 * t),
        21,
        17,
    )
    for j in range(4):
        path = curve(
            [
                cheek(0.12) - X * s * 9,
                cheek(0.51) + X * s * (9 - j * 6) + Z * 13,
                cheek(0.91) + X * s * (j * 5 - 12) + Z * 3,
            ]
        )
        line(path, (4, 0.07), ruin, 17)


# Human gums protrude under the bone. Raise a corner of the mouth to
# expose the uneven crowns, then hang the chewed straw from the jaw.
def grin(t, v):
    u = 2 * t - 1
    return V(
        (
            447 + 52 * u,
            262 + 5 * u * u - 4 * u + (v - 0.5) * 30 * sin(t * pi) ** 0.43,
            371 - 26 * u * u,
        )
    )


grid("Mouth", grin, 42, 6, velvet)
for j in (0, 1):
    b.bone = "Jaw" if j else "Head"
    s = 2 * j - 1
    for k in range(4):
        line(
            lambda t: grin(t, j) + D * s * (4 + 4.56 * k) + Z * (6 - 1.12 * k * k),
            lambda t: (5.79 + 0.77 * cos(36 * t)) * sin(pi * t) ** 0.34,
            blood if k != 1 else flesh,
            31,
            9,
        )
    for k in range(11):
        t = (k + 0.42 + 0.19 * j) / 11
        p = grin(t, 0.229 + j * 0.539) + Z * 4
        width = (4.5 + 0.92 * sin(7 * k)) * sin(pi * t) ** 0.23
        depth = rand(5.9, 7.3) * sin(pi * t) ** 0.41

        def incisor(u, v):
            a = tau * u
            f = sin(pi * v) ** 0.38
            return p + V(
                (width * f * sin(a) + 1.05 * v, (2 * v - 1) * depth, 6.4 * f * cos(a))
            )

        grid("Cud", incisor, 11, 7, ivory if k % 3 else dentin)
    for i in range(13):
        t = (i + 0.35) / 13
        line(
            [
                grin(t, j) + D * s * 2 + Z * 11,
                grin(t, j) + D * s * 10 + Z * 12,
                grin(t, j) + D * 16 * s + Z * 5,
            ],
            0.81,
            clot,
            6,
        )
b.bone = "Jaw"
baton(
    curve([(445, 265, 301), (445, 311, 322), (446, 343, 313)]),
    lambda t, v: 32 + 4 * sin(tau * v * 5),
    lambda t, v: (446 + 18 * cos(v * tau), 319 + t * 56),
    18,
    24,
)
for s in (-1, 1):
    for i in range(19):
        p = V((445 + s * rand(23, 41), rand(259, 272), 374 + rand(-2, 4)))
        h = p + V((s * rand(8, 39), rand(14, 41), rand(6, 20)))
        q = h + V((s * rand(-8, 36), rand(18, 68), rand(-4, 11)))
        line([p, h, q], (1.84, 0.32), wheat if i % 3 else brass, 10)
b.bone = "Beard"
for i in range(42):
    a = i * 2.39
    r = rand(7, 48)
    p = V((445 + r * cos(a), 304 + rand(-15, 16), 340 + 34 * sin(a)))
    q = V(
        (449 + r * 0.36 * cos(a), rand(385, 438) - abs(cos(a)) * 27, 337 + 22 * sin(a))
    )
    path = curve(
        [p, p + D * 26 + X * 8 * sin(a) + Z * 13, q - D * 37 - X * 7 + Z * 11, q]
    )
    baton(
        path,
        lambda t, v: 13 * (1 - t) ** 0.91 + 0.17,
        lambda t, v: (438 + r * 0.65 * cos(a) + 5 * sin(v * tau), 319 + 64 * t),
        11,
        6,
    )
    line(
        lambda t: path(t) + Z * (12 - 11 * t) + X * 3 * cos(t * 13),
        (2.04, 0.11),
        hoof if i % 3 else wool,
        10,
    )
for i in range(39):
    u = i / 38 - 0.5
    p = V((447 + u * 84, 302 + rand(-6, 7), 382 - 42 * u * u + rand(-7, 3)))
    q = V((446 + u * 34, 419 + rand(-42, 21) - abs(u) * 46, 357 + rand(-9, 11)))
    path = curve(
        [p, p + D * 26 + X * rand(-7, 9), q - D * 34 - X * rand(-8, 11) + Z * 11, q]
    )
    line(path, (rand(2, 4), 0.11), [hoof, clot, horn, wool][i % 4], 13)
# Heavy roots spool into uneven rings and end in polished hooks.
b.bone = "Head"
for s in (-1, 1):
    hornpath = curve(
        [
            (434 + 61 * s, 116, 221),
            (429 + 116 * s, 63 - s * 8, 163),
            (422 + 188 * s, 42 - s * 6, 88),
            (416 + 247 * s, 79, 81),
            (414 + 268 * s, 149, 114),
            (414 + 252 * s, 192 - s * 11, 187),
            (406 + 218 * s, 194 - s * 12, 257),
            (408 + 195 * s, 129 - s * 17, 305),
            (412 + 162 * s, 101 - s * 11, 336),
        ]
    )

    def width(t, v):
        base = 58 * (1 - t) ** 0.586 + 3
        n = 32 * t + 4 * sin(3 * t) + 0.06 * cos(tau * 5 * v + 17 * t)
        return base * (
            0.972
            + 0.057 * cos(n * tau)
            + 0.027 * cos(n * tau * 2)
            + 0.028 * cos(17 * tau * v - 11 * t)
            + 0.019 * sin(tau * 9 * v + 16 * t)
        )

    keratin = baton(
        hornpath,
        width,
        lambda t, v: (
            204 + 51 * sin(t * 14) + 16 * cos(v * tau),
            66 + 17 * sin(v * tau) + 26 * sin(5 * t),
        ),
        161,
        34,
    )
    for j in range(30):
        t = 0.013 + j / 33
        line(
            lambda u: keratin(t + 0.0037 * cos(u * tau * 7), u),
            2.42 * (1 - t) ** 0.46,
            horn if j % 4 else hoof,
            24,
        )
    for i in range(9):
        r = i / 9
        line(
            lambda t: keratin(t * 0.998, r + 0.023 * sin(t * 11)),
            (1.83, 0.22),
            horn if i % 4 else ruin,
            73,
        )
    # Fractured bony roots.
    for j in range(15):
        p = keratin(0.043 + 0.018 * sin(j * 5), j / 15)
        q = keratin(0.009, j / 15)
        line(
            [p, q + Z * 3, q + D * 29 - X * (8 * s)],
            (7, 0.3),
            horn if j % 3 else ruin,
            13,
        )
b.bone = "Halo"


# An inverted procession halo passes through the septum. Rivets and
# wedges follow the heavy band as it swings from the tiny upper loop.
def ring(t):
    a = t * tau
    return V((446 + 129 * sin(a), 324 - 109 * cos(a), 406 + 9 * (1 - cos(a))))


for T, m in [(0, iron), (6, coal), (-6, coal)]:
    line(
        lambda t: ring(t) + V((sin(t * tau) * T, -cos(t * tau) * T, 0)),
        6.7 if not T else 2,
        m,
        71,
        9,
    )
line(lambda t: V(nose) + V((0, 14 * cos(t * tau), 19 * sin(t * tau))), 4.3, brass, 34)
for j in range(19):
    t = 0.184 + 0.632 * j / 18
    a = t * tau
    p = ring(t)
    out = V((sin(a), -cos(a), 0.08))
    cross = V((cos(a), sin(a), 0))
    extent = 146 if j == 9 else (67 if j % 2 else 38)

    def spike(u, v):
        angle = tau * v
        w = 13 if j == 9 else 8
        return (
            p
            + extent * u * out
            + (w * cos(angle) * cross + Z * 8 * sin(angle)) * (1 - u) ** 0.6
        )

    grid("Wedge", spike, 6, 4, iron)
    line([p + Z * 8, p + out * extent], (1.31, 0.09), brass, 9)
    orb(p + Z * 7, 4, 4, 4, brass)
    if j in (1, 9, 17):
        line([p - Z * 9, p + Z * 9], 14, coal, 4, 6)
        orb(p + Z * 11, 7, 7, 5, gold, 8)


# The fold is built around a hump. The dark center recedes between two
# discarded fleeces. The hind quarters wear a shorter, moving pelt.
def pelt(t, v):
    a = t * tau
    x, y, d, r, h = rows(
        [
            (392, 98, -68, 0, 0),
            (397, 132, -11, 149, 174),
            (402, 212, 8, 245, 227),
            (402, 342, -39, 279, 263),
            (397, 436, -58, 246, 225),
            (397, 536, -98, 212, 228),
            (397, 667, -156, 196, 182),
            (401, 715, -173, 119, 115),
        ],
        v,
    )
    f = 5 * cos(17 * a + v * 4) + 4 * sin(31 * a - 6 * v) + 14 * cos(9 * a + v * 4)
    return V((x + (r + f) * sin(a), y + 12 * sin(a * 5 - 7 * v), d + (h + f) * cos(a)))


b.bone = "Spine"
grid(
    "Thick back",
    pelt,
    84,
    43,
    panel,
    lambda t, v: (377 + 33 * sin(tau * t), 435 + 245 * v),
)
for i in range(4):
    c = 0.422 + i * 0.078
    line(lambda t: pelt((t - 0.5) * 0.239, c + 0.197 * sin(pi * t)), 12, hoof, 37, 9)
for s in (-1, 1):
    b.bone = "Mane." + str(s)

    def cape(t, v):
        a = t * pi * 0.867 + 0.424 + 0.062 * sin(6 * v + 9 * t)
        x, y, d, r, h = rows(
            [
                (404, 126, -11, 93, 95),
                (397, 163, -21, 168, 206),
                (403, 221, -9, 276, 251),
                (401, 278, -37, 339, 285),
                (403, 363, -36, 349, 264),
                (400, 442, -69, 336, 271),
                (395, 604, -83, 294, 229),
                (398, 735, -93, 252, 187),
            ],
            v,
        )
        f = 13 * sin(19 * a + 6 * v) + 6 * sin(31 * a - 7 * v) + 3 * sin(53 * a + v * 9)
        tear = v**2 * (36 * cos(a * 7) + 12 * sin(a * 39)) - v**3 * (
            281 * peak(a, 1.36, 0.487) + 71 * sin(a * 11) + 16 * cos(69 * a)
        )
        return V((x + s * (r + f) * sin(a), y + tear, d + (h + f) * cos(a)))

    def matpos(t, v):
        x, y, d = cape(t, v)
        return (
            min(278, max(213, 382 - 169 * t)) + 29 * cos(t * 73 + 4 * v),
            min(747, 203 + 539 * v),
        )

    grid("Pelt", cape, 86, 44, panel, matpos)
    for j in range(25):
        t0 = (j + 0.57) / 25
        top = rand(0.171, 0.476)
        end = rand(0.668, 1.02)

        def curl(u):
            u0 = t0 + sin(14 * u + j) * 0.008
            return cape(u0, blend(top, end, u))

        baton(
            curl,
            lambda t, v: 17.2 * sin(t * pi) ** 0.49 + 0.51,
            lambda t, v: (251 + 23 * cos(v * tau), 245 + 355 * t),
            13,
            7,
        )
    for j in range(47):
        t = (j + rand(0, 0.5)) / 47
        p = cape(t, 0.937)
        q = cape(t, 1) + V((s * rand(-18, 24), rand(8, 71), rand(-9, 32)))
        line([p, cape(t, 0.986) + X * 8, q], (12, 0.07), wool if j % 4 else lock, 7)
    for j in range(98):
        t = rand(0.008, 0.968)
        v = rand(0.262, 0.674)
        p = cape(t, v)
        o = V((s * sin(t * pi * 0.867 + 0.424), -0.177, cos(t * pi * 0.867 + 0.424)))
        w = rand(9, 21)
        line(
            [
                p - o * w * 0.34,
                p + o * w - D * 8,
                p + o * w + D * 6 - X * s * 8,
                p + D * 36 + o * w * 0.86,
            ],
            (w * 0.96, 0.18),
            wool if j % 6 else lock,
            7,
            5,
        )
b.bone = "Skirt"


def skirt(t, v):
    a = t * tau
    wid = 190 + 61 * v + 23 * sin(a * 13 + v * 3) + 8 * cos(a * 26 + v * 6)
    r = wid * (1 + 0.196 * sin(3 * v))
    return V(
        (
            403 + wid * sin(a),
            497 + v * 364 + v**3 * (47 * sin(a * 7) + 24 * sin(a * 23) - 82 * cos(a)),
            -126 + r * cos(a),
        )
    )


grid(
    "Shroud",
    skirt,
    112,
    26,
    panel,
    lambda t, v: (333 + 39 * sin(13 * t), 518 + 347 * v),
)
for j in range(51):
    t = (j + 0.3) / 51
    p = skirt(t, 0.71)
    q = skirt(t, 1)
    path = curve([p, skirt(t, 0.93) + X * 12, q, q + D * rand(9, 69) - X * 8])
    baton(
        path,
        lambda t, v: 21 * (1 - t) ** 0.7 + 0.12,
        lambda t, v: (326 + 9 * sin(v * tau), 742 + 102 * t),
        8,
        5,
    )
b.bone = "Spine"
orb((421, 232, 147), 117, 127, 127, hoof, 23)
# Short wool over the crown of the hump and a long, dark beard
# beneath the jaw, hiding the throat behind the pendulum.
for j in range(129):
    t = (j * 1.618) % 1
    a = t * tau
    v = 0.098 + 0.273 * rand(0, 1)
    p = pelt(t, v)
    n = V((sin(a), -0.647, cos(a)))
    q = p + n * rand(16, 34)
    line(
        [p - n * 13, q - D * 6, q + X * 10, q + D * rand(17, 47)],
        (rand(13, 23), 0.39),
        [hoof, horn, wool, lock][j % 4],
        8,
        5,
    )
for j in range(32):
    x = rand(323, 514)
    p = V((x, 198 + rand(-16, 20), 188))
    q = V((x - 12, rand(394, 513), 221))
    path = curve([p, p + D * 68 + Z * 67, q - D * 51 + Z * 43, q])
    baton(
        path,
        lambda t, v: 24 * sin(t * pi) ** 0.53 + 0.2,
        lambda t, v: (322 + 15 * cos(tau * v), 179 + 89 * t),
        10,
        5,
    )
for s in (-1, 1):
    b.bone = "Skirt"
    for j in range(27):
        t = s * (0.16 + 0.198 * j / 27)
        a = t * tau
        o = V((sin(a), 0, cos(a)))
        p = skirt(t, 0.222)
        q = skirt(t, 0.839) + o * rand(17, 39)
        path = curve(
            [
                p - o * 18,
                p + o * 29 + D * 36,
                q - D * 73,
                q + D * rand(48, 111) - X * s * 14,
            ]
        )
        baton(
            path,
            lambda t, v: 21 * (1 - t) ** 0.71 + 0.14,
            lambda t, v: (222 + 18 * cos(v * tau), 541 + 219 * t),
            11,
            6,
        )
    for j in range(26):
        t = s * (0.101 + 0.329 * j / 26)
        a = t * tau
        o = V((sin(a), 0, cos(a)))
        p = skirt(t, 0.217)
        q = skirt(t, 0.801) + o * rand(33, 61)
        line(
            [
                p - o * 11,
                p + o * 38 + D * 51,
                q - D * 64 + X * 11,
                q + D * rand(-11, 31),
            ],
            (14, 0.23),
            [hoof, horn, wool][j % 3],
            10,
        )
# The elbow hangs behind the shoulder, with a pronounced muscle belly
# that narrows to tendons where the wrist leaves the second pelt.
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, arms[s])
    b.bone = "Arm" + k
    center = curve([a.lerp(e, -0.25), a, a.lerp(e, 0.431) + Z * 16, e])
    upper = baton(
        center,
        lambda t, v: 41 + 37 * sin(pi * t) ** 0.72 + 7 * cos(v * tau * 4 + t * 4),
        lambda t, v: (149 + 28 * sin(v * tau), 366 + 101 * t),
        34,
        27,
    )
    orb(a, 87, 93, 88, clot, 18)
    for i in range(8):
        line(
            lambda t: upper(t, 0.12 * i + 0.026 * sin(t * 7)),
            lambda t: 4 * sin(t * pi),
            flesh if i % 4 else clot,
            16,
        )
    b.bone = "Forearm" + k
    center = curve([e, e.lerp(w, 0.27) + X * 23 * s, e.lerp(w, 0.71) + X * 14 * s, w])
    lower = baton(
        center,
        lambda t, v: 42
        + 31 * sin(pi * t**0.66) ** 1.1
        + 5 * cos(v * tau * 5 + t * 8)
        + 8 * t**9,
        lambda t, v: (74 + 27 * cos(v * tau), 612 + 233 * t),
        43,
        30,
    )
    orb(e, 61, 61, 59, clot, 15)
    for i in range(13):
        line(
            lambda t: lower(t, 0.076 * i + 0.031 * sin(t * 6)),
            lambda t: 3.57 * sin(pi * t),
            clot if i % 2 else flesh,
            22,
        )
        if i % 3:
            line(
                lambda t: lower(0.21 + 0.73 * t, 0.076 * i + 0.024 * sin(t * 12)),
                lambda t: 1.87 * sin(pi * t),
                flesh,
                18,
            )

    # Torn goat sleeve. Keep the wrist clear on a full elbow bend.
    def sleeve(t, v):
        a = t * tau
        w0 = 69 + 26 * v + 5 * sin(13 * a + 3 * v)
        drop = 79 + 78 * sin(3 * a) ** 4 + 39 * sin(a * 11) - 56 * cos(a)
        return e + V(
            (w0 * sin(a), -77 + v * (drop + 93), w0 * cos(a) + v * (drop + 64))
        )

    grid(
        "Armband",
        sleeve,
        58,
        22,
        panel,
        lambda t, v: (57 + 36 * sin(t * tau), 459 + 93 * v),
    )
    for j in range(22):
        t = j / 22
        p = sleeve(t, 0.714)
        q = sleeve(t, 1)
        path = curve([p, q - X * 7, q + D * rand(17, 68) + Z * rand(11, 45)])
        line(path, (9, 0.24), hoof if j % 4 else wool, 8)
    for j in range(19):
        p = sleeve((j + 0.33) / 19, 0.028)
        line(
            [p, p - D * 11 + Z * 7, p + D * 27 + X * 8],
            (11, 0.33),
            lock if j % 3 else wool,
            7,
        )
# Curl four distinct load-bearing digits back under the palm. All
# knuckles bottom out on y=1120. The thumb wraps from the inside.
for s in (-1, 1):
    b.bone = "Hand." + str(s)
    x, y, z = arms[s][2]

    def fist(t, v):
        a = tau * t
        dx, h, d, r, r2 = rows(
            [
                (0, -41, 0, 26, 31),
                (0, -8, 0, 46, 52),
                (0, 28, 12, 53, 52),
                (-6, 99, 21, 78, 61),
                (-7, 151, 31, 82, 64),
                (-5, 194, 16, 66, 48),
                (1, 216, 8, 27, 19),
            ],
            v,
        )
        ridge = 3.31 * sin(v * 3 + 13 * a) + 2.5 * sin(19 * v + 6 * a)
        return V(
            (x + s * dx + (r + ridge) * sin(a), y + h, z + d + (r2 + ridge) * cos(a))
        )

    grid(
        "Palm",
        fist,
        45,
        26,
        panel,
        lambda t, v: (81 + 32 * sin(t * tau), 847 + 177 * v),
    )
    for j in range(4):
        u = j - 1.5
        p = V((x + 34 * u, 961 + 8 * abs(u), z + 56))
        q = V((x + 39 * u, 1027 - s * u * 6, z + 78 - 9 * u * u))
        r = V((x + 37 * u - s * 7, 1098, z + 62 - 6 * u * u))
        a = r - D * 21 - Z * 57
        tip = a - D * 44 + X * s * 12
        path = curve([p, q, r, a, tip])

        def jointskin(t, v):
            angle = tau * v
            return (79 + 16 * u + 6 * cos(angle), 978 + 121 * t)

        def finger(t, v):
            radius = 22 + 4 * cos(t * 8 * pi) + 1.68 * sin(t * 51 + 3 * v * tau)
            return radius - 4 * t

        baton(path, lambda t, v: min(finger(t, v), 1119 - path(t).y), jointskin, 29, 13)
        orb(q, 24, 24, 22, clot, 11)
        orb(r, 19, 22, 19, clot, 12)
        orb(tip - Z * 12, 14, 17, 6, nail, 11)
        for i in (-1, 1):
            line(
                [
                    V((x + 19 * u, y - 19, z + 44)),
                    p - D * 24 + Z * 9,
                    p + X * 6 * i + Z * 16,
                    q + X * 9 * i + Z * 19,
                ],
                (3, 4),
                clot if i > 0 else flesh,
                15,
            )
        for i in range(3):
            line(
                lambda t: q
                + V(
                    (39 * (t - 0.5), 11 + 4 * i + 3 * sin(7 * t), 16 + 6 * sin(pi * t))
                ),
                1.74,
                clot,
                10,
            )
    p = V((x - 56 * s, 955, z + 11))
    q = V((x - 84 * s, 991, z + 41))
    tip = V((x - 62 * s, 1079, z + 57))
    thumb = curve([p, q, q + D * 32 + Z * 12, tip])
    baton(
        thumb,
        lambda t, v: 26 - 8 * t + 2.7 * cos(14 * t),
        lambda t, v: (146 + 8 * sin(tau * v), 976 + 97 * t),
        21,
        11,
    )
    orb(tip, 14, 21, 16, clot)
    orb(tip + Z * 11, 11, 15, 7, nail)
for s in (-1, 1):
    k = "." + str(s)
    a, e, w = map(V, legs[s])
    b.bone = "Thigh" + k
    orb(a, 76, 95, 72, hoof, 15)
    baton(
        curve([a, a.lerp(e, 0.41) + X * 16 * s, e]),
        lambda t, v: 81 - 24 * t + 9 * sin(v * 7 * tau),
        lambda t, v: (324 + 32 * sin(v * tau), 659 + 143 * t),
        27,
        19,
    )
    b.bone = "Calf" + k
    orb(e, 68, 64, 71, hoof, 14)
    shin = curve([e, e.lerp(w, 0.467) - Z * 37, w])
    baton(
        shin,
        lambda t, v: 56 - 16 * t + 5 * sin(v * 6 * tau),
        lambda t, v: (289 + 19 * sin(tau * v), 879 + 126 * t),
        24,
        17,
    )
    for j in range(18):
        a0 = tau * j / 18
        p = shin(0.391) + V((46 * sin(a0), 0, 47 * cos(a0)))
        line(
            [p, p + D * 39 + X * 12, p + D * 86 + Z * 13],
            (13, 0.21),
            hoof if j % 4 else wool,
            9,
        )
    b.bone = "Foot" + k
    orb(w + D * 23, 52, 59, 65, hoof, 17)
    for side in (-1, 1):

        def hoofpoint(t, v):
            angle = t * tau
            dx, y, d, r, h = rows(
                [
                    (11, 1032, 4, 17, 24),
                    (14, 1058, 12, 31, 49),
                    (24, 1088, 28, 37, 64),
                    (32, 1117, 38, 35, 78),
                    (32, 1120, 38, 35, 78),
                    (32, 1120, 38, 0, 0),
                ],
                v,
            )
            return V(
                (
                    w.x + dx * side + sin(angle) * r + side * 15 * cos(angle),
                    y,
                    w.z + d + h * cos(angle),
                )
            )

        grid(
            "Cleft",
            hoofpoint,
            21,
            13,
            panel,
            lambda t, v: (303 + side * 23 + 16 * sin(t * tau), 1043 + 55 * v),
        )
        for j in range(5):
            line(lambda t: hoofpoint(0.016 * (j + 1), 0.071 + 0.683 * t), 1.6, horn, 12)
    for j in range(25):
        a0 = tau * j / 25
        p = w + V((41 * sin(a0), -17, 45 * cos(a0)))
        q = p + D * rand(39, 68) + V((24 * sin(a0), 0, 24 * cos(a0)))
        line([p, p + D * 34 + X * 6, q], (11, 0.11), wool if j % 4 else hoof, 11)
# Each bronze bell is hollow at the lip. The central clapper and
# stirrup are separate silhouettes, visible as the bell swings away.
for j, (name, p, parent) in enumerate(bells):
    b.bone = parent
    sense = -1 if name.startswith(("Back", "Elbow")) else 1
    line(
        [
            p - Z * sense * (73 if name.startswith("Elbow") else 135) - D * 57,
            p - D * 33 - Z * sense * 21,
            p,
        ],
        (12, 4),
        hoof,
        10,
    )
    line(
        [p - X * 18 - Z * sense * 51, p, p + X * 19 - Z * sense * 51], (4, 3), brass, 11
    )
    b.bone = name
    length = [84, 69, 104, 89, 78, 121][j % 6] + rand(-13, 17)
    line([p, p + D * length], (3.7, 2.17), hoof, 8)
    for i in range(4):
        q = p + D * length * ((i + 0.5) / 4)
        line(lambda t: q + V((5 * cos(t * tau), 11 * sin(t * tau), 0)), 1.71, brass, 9)
    q = p + D * length
    line(lambda t: q + V((6 * cos(t * tau), 8 * sin(t * tau), 0)), 2.66, gold, 12)
    profile(
        "Passing bell",
        [
            (q.x, q.y + y, q.z, w, w)
            for y, w in [
                (3, 1),
                (5, 9),
                (11, 12),
                (33, 14),
                (39, 18),
                (43, 18),
                (43, 15),
                (37, 12),
                (12, 9),
            ]
        ],
        brass,
        n=15,
    )
    for y, w in [(12, 12), (33, 14), (42, 18)]:
        line(lambda t: q + V((w * sin(t * tau), y, w * cos(t * tau))), 1.4, gold, 15)
    line([q + D * 12, q + D * 45], (1.7, 2.8), iron, 4)
    orb(q + D * 44, 5, 7, 5, coal, 8)
# Hemp belt and a loose votive rope around the shoulder blades.
b.bone = "Spine"
for i in range(3):
    line(
        lambda t: pelt(
            (t - 0.5) * 0.318,
            0.527 + 0.211 * sin(t * pi) + 0.008 * cos(t * 114 + i * 2),
        )
        + Z * (17 + 6 * sin(t * 114 + i * 2)),
        5.9,
        horn,
        87,
    )
finish(body, rig, None)
# Blend the spine into the haunches, the pelt into the shoulder
# line and the tendons into the anchored hands.
groups = body.vertex_groups
groups.new(name="Root")
for v in body.data.vertices:
    label = groups[v.groups[0].group].name
    y = 1120 - v.co.z * S
    if label.startswith("Mane."):
        parent = "Spine"
        t = (y - 199) / 167
    elif label == "Spine":
        parent = "Root"
        t = (654 - y) / 163
    elif label == "Skirt":
        parent = "Root"
        t = (y - 522) / 198
    elif label.startswith("Forearm."):
        parent = label.replace("Forearm.", "Hand.")
        t = (913 - y) / 85
    else:
        continue
    t = max(0, min(1, t))
    t = t * t * (3 - 2 * t)
    groups[label].add([v.index], t, "REPLACE")
    groups[parent].add([v.index], 1 - t, "REPLACE")
counts = dict(Idle=98, Move=56, Attack=95, Hit=25, Victory=106, Yield=81)


def pose(name, t, p, key, beat):
    f = round(t * counts[name])
    cycle = float(name in ("Idle", "Move"))
    rise = sin(p) * cycle
    sniff = beat("Idle", 0.12, 0.418, 0.611, 0.89)
    ear = beat("Idle", 0.39, 0.489, 0.511, 0.646)
    move = float(name == "Move")
    step = move * sin(p)
    rock = move * (1 - cos(p))

    def act(a, b, c, d):
        return beat("Attack", a / 95, b / 95, c / 95, d / 95)

    gather = act(0, 21, 26, 41)
    rear = act(19, 41, 43, 55)
    strike = act(42, 57, 57, 71)
    swing = act(44, 57, 58, 74)
    rebound = act(59, 73, 74, 94)
    flinch = beat("Hit", 0, 0.281, 0.284, 0.681)
    shake = beat("Hit", 0.24, 0.511, 0.578, 0.997)
    call = beat("Victory", 0, 0.31, 0.447, 0.685)
    glory = beat("Victory", 0.381, 0.672, 0.749, 0.993)
    reel = beat("Yield", 0, 0.148, 0.159, 0.336)
    sink = beat("Yield", 0.126, 0.623)
    bow = beat("Yield", 0.348, 0.819)
    shift = V(
        (
            0.016 * sniff
            + 0.062 * step
            - 0.047 * gather
            - 0.016 * rear
            - 0.053 * strike
            + 0.038 * flinch
            + 0.062 * call
            - 0.032 * glory
            - 0.08 * reel
            + 0.071 * sink,
            0.023 * rock
            + 0.014 * rise
            + 0.049 * gather
            + 0.052 * rear
            - 0.027 * strike
            + 0.049 * flinch
            - 0.032 * call
            + 0.031 * glory
            + 0.038 * reel
            - 0.089 * sink,
            0.012 * rise
            - 0.034 * step**2
            - 0.041 * rock
            - 0.039 * gather
            + 0.007 * rear
            - 0.072 * strike
            - 0.023 * rebound
            - 0.036 * flinch
            - 0.022 * call
            - 0.017 * glory
            - 0.009 * reel
            - 0.172 * sink
            - 0.027 * bow,
        )
    )
    key("Root", Q(), shift)
    pitch = (
        0.024 * rise
        + 0.049 * step
        + 0.126 * gather
        - 0.193 * rear
        + 0.112 * strike
        + 0.161 * rebound
        - 0.162 * flinch
        + 0.086 * shake
        + 0.057 * call
        - 0.156 * glory
        - 0.079 * reel
        + 0.21 * sink
        + 0.198 * bow
    )
    twist = (
        0.048 * sniff
        + 0.113 * step
        - 0.128 * gather
        + 0.084 * rear
        - 0.061 * strike
        + 0.127 * flinch
        + 0.195 * call
        - 0.153 * glory
        + 0.131 * reel
        - 0.152 * bow
    )
    spine = (
        Q(Z, twist)
        @ Q(X, pitch)
        @ Q(
            Y,
            0.051 * step
            - 0.073 * gather
            + 0.041 * strike
            + 0.114 * flinch
            - 0.136 * glory
            + 0.131 * sink,
        )
    )
    key("Spine", spine)
    head = Q(
        Z,
        -0.206 * sniff
        + 0.053 * step
        + 0.184 * gather
        - 0.141 * rear
        + 0.071 * strike
        - 0.11 * shake
        + 0.226 * sin(3 * p) * call
        + 0.109 * glory
        + 0.144 * sink,
    ) @ Q(
        X,
        0.027 * rise
        + 0.077 * sniff
        + 0.09 * gather
        - 0.219 * rear
        + 0.108 * strike
        + 0.168 * rebound
        - 0.17 * flinch
        - 0.153 * glory
        + 0.173 * bow,
    )
    key("Head", head)
    key(
        "Jaw",
        Q(
            X,
            0.048 * rise
            + 0.113 * sniff
            + 0.14 * rear
            + 0.187 * strike
            + 0.106 * flinch
            + 0.204 * call * (1 + 0.52 * sin(5 * p))
            + 0.213 * glory
            + 0.183 * reel,
        ),
    )
    key(
        "Beard",
        Q(
            X,
            -0.031 * rise
            + 0.072 * step
            - 0.091 * gather
            + 0.267 * rear
            - 0.315 * strike
            + 0.187 * flinch
            + 0.19 * glory
            - 0.23 * bow,
        ),
    )
    halo = Q(
        Z,
        0.133 * sniff
        + 0.102 * step
        - 0.238 * gather
        + 0.088 * rear
        + 0.212 * flinch
        + 0.197 * call
        - 0.229 * glory
        + 0.116 * bow,
    ) @ Q(
        X,
        -0.054 * rise
        - 0.081 * rock
        - 0.118 * gather
        - 0.34 * rear
        - 0.884 * swing
        + 0.05 * rebound
        - 0.261 * flinch
        - 0.202 * shake
        - 0.284 * call
        - 0.35 * glory
        - 0.131 * sink,
    )
    key("Halo", (spine @ head).inverted() @ halo)
    key(
        "Skirt",
        Q(
            X,
            0.119 * step
            + 0.103 * rear
            - 0.141 * strike
            + 0.169 * flinch
            + 0.097 * glory
            - 0.19 * sink,
        ),
        Z * (0.133 * sink),
    )
    for s in (-1, 1):
        k = "." + str(s)
        key(
            "Mane" + k,
            Q(
                Y,
                s
                * (
                    0.018 * rise
                    + 0.049 * step
                    + 0.076 * rear
                    + 0.041 * strike
                    + 0.127 * flinch
                    + 0.125 * glory
                    + 0.116 * bow
                ),
            )
            @ Q(
                X,
                -0.057 * step
                - 0.092 * rear
                + 0.151 * strike
                - 0.082 * flinch
                - 0.128 * sink,
            ),
        )
        key(
            "Ear" + k,
            Q(
                Y,
                s
                * (
                    0.033 * rise
                    - 0.213 * ear
                    + 0.125 * step
                    + 0.177 * rear
                    - 0.286 * strike
                    + 0.143 * flinch
                    + 0.196 * glory
                    - 0.19 * bow
                ),
            ),
        )
        # Put the same-side fist down before the opposite hoof leaves the
        # ground. Solve backward from the wrist and ankle in model space.
        for arm in (True, False):
            a, e, w = map(world, map(V, (arms if arm else legs)[s]))
            if arm:
                up, lo, end = "Arm", "Forearm", "Hand"
                top = world(cage) + spine @ (a - world(cage)) + shift
                parent = spine
                offset = V(
                    (
                        s
                        * (
                            0.024 * abs(step)
                            + 0.053 * rear
                            + 0.031 * strike
                            + 0.052 * sink
                        ),
                        -0.191 * s * step
                        + 0.111 * rear
                        - 0.163 * strike
                        + 0.057 * flinch
                        - 0.036 * call
                        - 0.119 * sink,
                        0.117 * max(0, s * step)
                        + 0.192 * rear
                        + 0.061 * flinch
                        + 0.127 * call * (s > 0)
                        + 0.104 * glory * (s < 0),
                    )
                )
            else:
                up, lo, end = "Thigh", "Calf", "Foot"
                top = a + shift
                parent = Q()
                offset = V((-0.013 * step, 0.118 * s * step, 0.083 * max(0, -s * step)))
            key(end + k, Q(), offset)
            u, v = e - a, w - e
            axis = w + offset - top
            d = axis.length
            n = axis.normalized()
            # Preserve the elbow plane throughout the arm sweep.
            pole = (u + v).rotation_difference(axis) @ u
            h = (d * d + u.length_squared - v.length_squared) / (2 * d)
            mid = n * h + (pole - n * pole.dot(n)).normalized() * sqrt(
                max(1e-9, u.length_squared - h * h)
            )
            upper = u.rotation_difference(mid)
            lower = v.rotation_difference(axis - mid)
            key(up + k, parent.inverted() @ upper)
            key(lo + k, upper.inverted() @ lower)
            assert d <= u.length + v.length + 0.005, (
                name,
                f,
                up,
                k,
                d - u.length - v.length,
            )
    for i, (tag, point, base) in enumerate(bells):
        drift = sin(p * (2 if i % 2 else 1) + 0.59 * i) - sin(0.59 * i)
        key(
            tag,
            Q(
                X,
                0.041 * drift * cycle
                + 0.196 * step
                + 0.226 * gather
                - 0.279 * rear
                + 0.621 * strike
                - 0.351 * rebound
                + 0.49 * flinch
                - 0.217 * shake
                + 0.273 * call
                - 0.308 * glory
                - 0.207 * sink
                + 0.131 * bow,
            )
            @ Q(
                Y,
                0.067 * rise
                - 0.1 * step
                + 0.131 * rear
                + 0.162 * rebound
                + 0.21 * call
                + 0.092 * bow,
            ),
        )


bake(rig, counts.values(), pose)
