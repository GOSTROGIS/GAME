"""Ferry Pike · Nabroth's carrier, the Lower Crossing.
blender -b -t 1 -P ferrypike.py -- /tmp/ferry_pike/model.glb
"""

import sys, bpy, random
from pathlib import Path
from math import pi, tau, sin, cos, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as h
from harbor_mesh import (
    oval,
    tube,
    grid,
    paint,
    material,
    group,
    mix,
    joint,
    profile,
    path,
    ease,
)
from performance import X, Y, Z, V, Q, bake

F = -Y
sides = (-1, 1)
rng = random.Random(5339)
rf = rng.uniform
art = Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/ferry_pike.png"
h.front = scale = paint("Dappled bronze", art)


def layer(name, r, m):
    mat = scale.copy()
    mat.name = name
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = r
    shader.inputs["Metallic"].default_value = m
    return mat


scale.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.394
hide = layer("Leopard flanks", 0.361, 0.211)
keel = layer("Tarred chine", 0.443, 0.069)
timber = layer("Wet oars", 0.359, 0.099)
fin = layer("Amber sail", 0.471, 0.148)
coin = layer("Fare", 0.306, 0.568)


def ink(label, col, r=0.48, m=0.0, glow=0.0, alpha=1):
    a = material(label, col)
    a.metallic = m
    a.roughness = r
    if glow or alpha < 1:
        a.use_nodes = True
        b = a.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = m
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = glow
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
            a.surface_render_method = "BLENDED"
    return a


tar = ink("Bitumen", (0.017, 0.011, 0.006), 0.315)
wood = ink("Ash rim", (0.062, 0.032, 0.016))
rush = ink("Reed", (0.083, 0.061, 0.022))
moss = ink("Olive", (0.039, 0.033, 0.017))
ochre = ink("Lichen fleck", (0.225, 0.118, 0.019), 0.426, 0.14)
bronze = ink("Dulled bronze", (0.161, 0.079, 0.017), 0.337, 0.611)
brass = ink("Struck brass", (0.44, 0.239, 0.056), 0.347, 0.623)
gold = ink("Coin light", (0.644, 0.346, 0.051), 0.257, 0.607, 0.046)
flare = ink("Reflected toll", (0.999, 0.581, 0.093), 0.219, 0.36, 2.44)
mouth = ink("Blood gill", (0.048, 0.009, 0.005))
gums = ink("Inner lips", (0.093, 0.028, 0.012))
pink = ink("Tongue", (0.169, 0.063, 0.038))
black = ink("Maw", (0.008, 0.003, 0.001))
tooth = ink("Enamel", (0.529, 0.393, 0.228), 0.341)
bone = ink("Bone", (0.265, 0.156, 0.076))
eye = ink("Amber eye", (0.724, 0.313, 0.023), 0.201, 0.296, 0.218)
pupil = ink("Jet", (0.001, 0.001, 0.001), 0.176)
sun = ink("Eye glint", (0.813, 0.723, 0.588), 0.176, 0.19, 0.448)
water = ink("Brackish water", (0.051, 0.088, 0.091), 0.267, 0.416, 0.03, 0.691)
spray = ink("Spray", (0.402, 0.517, 0.537), 0.181, 0.163, 0.206, 0.628)
air = ink("Bubble", (0.521, 0.616, 0.594), 0.224, 0.199, 0.197, 0.834)


def arc(points, r, w, m, n=12, k=6):
    tube(lambda v: path(points, v), r, w, m, n, k)


def ring(p, x, y, r, w, m, n=25, k=6):
    tube(lambda t: p + x * cos(t * tau) + y * sin(t * tau), r, w, m, n, k)


def bead(p, r, w, m, n=9):
    oval(p, X * r, Y * r, Z * r, m, w, n, max(4, n // 2))


def uv(u, v):
    return u / 570, 1 - v / 380


def at(u, v, x=0):
    return V((x, (u - 275) * 0.00515, 1.206 - v * 0.00515))


# Keep the body arched from keel to eye. The tail progressively loses
# depth on approach to the narrow joint at the base of the fork.
stations = [
    (88, 71, 109, 0.089),
    (115, 59, 123, 0.167),
    (137, 54, 147, 0.227),
    (159, 49, 158, 0.273),
    (196, 47, 173, 0.306),
    (226, 51, 181, 0.321),
    (261, 63, 183, 0.309),
    (301, 87, 181, 0.269),
    (334, 106, 177, 0.221),
    (366, 116, 167, 0.177),
    (403, 122, 153, 0.124),
    (439, 121, 143, 0.083),
    (471, 111, 138, 0.056),
    (494, 102, 137, 0.027),
    (503, 112, 124, 0.002),
]


def sections(u, rows):
    i = 0
    while i < len(rows) - 2 and rows[i + 1][0] < u:
        i += 1
    return profile(
        rows,
        (
            i
            + ease((u - rows[i][0]) / (rows[i + 1][0] - rows[i][0])) * 0.08
            + 0.92 * (u - rows[i][0]) / (rows[i + 1][0] - rows[i][0])
        )
        / (len(rows) - 1),
    )[1:]


def hull(u, a, d=0):
    top, low, w = sections(u, stations)
    return at(u, 0.5 * (top + low - (low - top) * cos(a)), w * sin(a)) + V(
        (d * sin(a), 0, d * cos(a))
    )


arm = bpy.data.armatures.new("Lower crossing")
rig = h.rig = bpy.data.objects.new("Ferry Pike", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = h.bones = arm.edit_bones
home = at(221, 117)
root = bones.new("Root")
root.head = V((0, 0, 0))
root.tail = Z * 0.13
joint("Wake", V((0, 0, 0)), Y * 0.19, "Root")
joint("Body", home, at(144, 93), "Root")
joint("Head", at(144, 93), at(10, 85), "Body")
joint("Jaw", at(114, 98), at(13, 102), "Head")
tail = [270, 318, 361, 401, 442, 475, 514]
for i, u in enumerate(tail):
    p = at(u, [125, 131, 139, 138, 132, 126, 114][i])
    joint(f"Tail.{i}", p, p + Y * 0.14, "Body" if not i else f"Tail.{i-1}")
joint("Dorsal", at(362, 126), at(366, 86), "Tail.1")
oars = {}
for s in sides:
    q = f".{s}"
    p = at(128, 88, s * 0.195)
    joint("Gill" + q, p, p + Y * 0.147, "Head")
    for j, u in enumerate([179, 350]):
        name = f"Oar.{j}{q}"
        p = at(u, [132, 157][j], s * [0.266, 0.183][j])
        d = V((s * [0.527, 0.431][j], [0.491, 0.483][j], [-0.351, -0.228][j]))
        oars[name] = p, d
        joint(name, p, p + d, "Body" if not j else "Tail.1")
for i in range(7):
    joint(f"Toll.{i}", home, home + Z * 0.073, "Root")
for i in range(2):
    joint(f"Splash.{i}", home, home + Z * 0.11, "Root")
    joint(f"Foam.{i}", home, home + Z * 0.088, "Root")
h.sculpt()

body = group("Body")
face = group("Head")
jaw = group("Jaw")


def weight(u):
    if u < 197:
        return mix("Head", "Body", ease((u - 121) / 68))
    for i, p in enumerate(tail):
        if u < p + 23:
            return mix(
                "Body" if i == 0 else f"Tail.{i-1}",
                f"Tail.{i}",
                ease((u - p + 23) / 46),
            )
    return group("Tail.6")


def flank(t, v):
    u = 88 + 415 * t
    a = v * tau
    p = hull(u, a, 0.0015 * cos(71 * a + 34 * t) * sin(pi * t))
    y = (1.206 - p.z) / 0.00515
    top, low, r = sections(u, stations)
    # Keep the painted back and the separate coins in their own layers.
    return (
        p,
        weight(u),
        uv(
            u,
            min(
                top + 2 + (y - top) * 0.647,
                top + (0.398 + 0.022 * sin(u * 0.126)) * (low - top),
            ),
        ),
    )


grid(92, 64, flank, hide)
# Individual dark-edged crescent scales catching light above the money line.
for s in sides:
    for j in range(9):
        for i in range(35):
            u = 143 + i * 8.94 + (j % 2) * 4.4
            a = s * (0.261 + j * 0.147)
            k = 1 - 0.72 * ease((u - 240) / 198)

            def fleck(t):
                return hull(
                    u + 4.31 * k * sin(t * pi), a + s * 0.113 * (2 * t - 1), 0.0027
                )

            tube(
                fleck,
                lambda t: 0.00019 + 0.00139 * k * sin(t * pi),
                weight(u),
                rng.choice([tar, rush, moss, ochre]),
                6,
                3,
            )
            if rf(0, 1) < 0.421:
                pos = hull(u + rf(-0.76, 1.4), a + rf(-0.06, 0.06), 0.0034)
                r = rf(0.0028, 0.0091) * k
                oval(
                    pos,
                    Y * r * 1.4,
                    (X * cos(a) - Z * sin(a)) * r,
                    (Z * cos(a) + X * sin(a)) * r * 0.386,
                    ochre,
                    weight(u),
                    6,
                    4,
                )
# Bill and mandible have independent closed sections and dark oral surfaces.
snout = [
    (9, 79, 81, 0.009),
    (11, 76, 84, 0.048),
    (21, 74, 86, 0.073),
    (52, 72, 89, 0.085),
    (74, 68, 93, 0.109),
    (94, 61, 97, 0.143),
    (106, 58, 103, 0.164),
    (132, 55, 119, 0.21),
    (153, 59, 131, 0.192),
    (159, 78, 104, 0.048),
]
mandible = [
    (12, 99, 101, 0.022),
    (16, 97, 104, 0.05),
    (29, 97, 107, 0.069),
    (55, 96, 113, 0.085),
    (83, 95, 118, 0.117),
    (105, 97, 121, 0.145),
    (119, 93, 118, 0.139),
    (126, 103, 115, 0.072),
]


def bill(u, a, rows):
    high, low, r = sections(u, rows)
    return at(u, 0.5 * (high + low - (low - high) * cos(a)), r * sin(a))


for rows, w in [(snout, face), (mandible, jaw)]:

    def section(t, v):
        u = rows[0][0] + t * (rows[-1][0] - rows[0][0])
        p = bill(u, tau * v, rows)
        return p, w, uv(u, (1.206 - p.z) / 0.00515)

    grid(46, 42, section, scale)
    for s in sides:

        def lip(t):
            u = 12 + 93 * t
            high, low, r = sections(u, rows)
            return at(u, (low - 2 if rows is snout else high + 2), s * r * 0.766)

        tube(lip, 0.009, w, tar, 38, 7)
        tube(
            lambda t: lip(t) + Z * (0.005 if rows is snout else -0.005),
            0.006,
            w,
            bronze if rows is snout else rush,
            32,
            6,
        )
        tube(lambda t: lip(t) - X * s * 0.012, 0.011, w, gums, 31, 6)
        for i in range(20):
            t = 0.042 + 0.045 * i
            sign = 1 if rows is mandible else -1
            p = lip(t) - s * X * 0.006
            d = (
                (Z * sign + Y * 0.362 - s * X * 0.113).normalized()
                * rf(0.018, 0.043)
                * (1 - 0.474 * t)
            )
            if i % 6 == 0:
                d *= 1.33
            tube(
                lambda v: p + d * v + Y * 0.0072 * v * v,
                lambda v: (0.0069 - 0.002 * t) * (1 - 0.98 * v),
                w,
                tooth if i % 3 else bone,
                6,
                6,
            )
    for i in range(7):
        p = lip(0.021)
        p.x = (i - 3) * 0.0112
        tube(
            lambda v: p + Y * 0.008 * v + Z * sign * (0.017 + 0.008 * cos(i)) * v,
            lambda v: 0.0048 * (1 - 0.986 * v),
            w,
            bone,
            5,
            5,
        )
oval(at(65, 86), X * 0.078, Y * 0.249, Z * 0.023, black, face, 18, 10)
oval(at(65, 99), X * 0.077, Y * 0.234, Z * 0.019, mouth, jaw, 21, 10)
oval(at(69, 97), X * 0.046, Y * 0.181, Z * 0.012, pink, jaw, 18, 10)
oval(at(108, 96), X * 0.116, Y * 0.102, Z * 0.042, black, face, 22, 13)
for s in sides:
    k = f".{s}"
    w = group("Gill" + k)
    # Layer the operculum over a dark, ribbed gill chamber.
    p = at(155, 91, s * 0.227)
    oval(p, X * 0.027, Y * 0.097, Z * 0.119, mouth, face, 21, 13)
    for i in range(11):
        arc(
            [
                p + Y * (0.013 * i - 0.093) + Z * 0.116,
                p + Y * (0.013 * i + 0.014) + X * 0.023 * s,
                p + Y * (0.013 * i - 0.019) - Z * 0.127,
            ],
            0.0054,
            face,
            gums,
            12,
        )
    for j in range(3):

        def gill(t, v):
            u = 105 + 2 * j + t * (48 - 2 * j) + 11 * sin(pi * v)
            z = 54 + 12 * j + v * (78 - 11 * j) + 12 * t * t - 7 * sin(pi * t)
            x = (0.139 + 0.148 * t + 0.062 * sin(pi * t) + 0.008 * j) * (
                0.596 + 0.421 * sin(pi * v)
            ) - 0.029 * v**3
            return (
                at(u, z, x * s),
                w,
                uv(99 + t * 53 + 8 * sin(pi * v), 58 + v * 58 + 7 * j),
            )

        grid(17, 17, gill, scale, s < 0)
        tube(lambda v: gill(1, v)[0], 0.0056, w, tar, 16)
        tube(lambda t: gill(t, 0.997)[0], 0.0039, w, rush, 16)
    n = (X * s + F * 0.604 + Z * 0.28).normalized()
    y = Z.cross(n).normalized()
    z = n.cross(y)
    c = at(101, 69, s * 0.127)
    oval(c, y * 0.057, z * 0.049, n * 0.024, tar, face, 19, 13)
    ring(c + n * 0.018, y * 0.043, z * 0.038, 0.008, face, moss, 23)
    oval(c + n * 0.023, y * 0.033, z * 0.033, n * 0.015, eye, face, 22, 13)
    ring(c + n * 0.031, y * 0.028, z * 0.029, 0.0026, face, gold, 24)
    oval(
        c + n * 0.037 + F * 0.003, y * 0.015, z * 0.019, n * 0.005, pupil, face, 22, 13
    )
    bead(c + n * 0.043 + Z * 0.011 + F * 0.008, 0.0049, face, sun)
    tube(
        lambda t: c + n * 0.029 + y * 0.052 * cos(pi * t) + z * 0.038 * sin(pi * t),
        lambda t: 0.007 + 0.009 * sin(pi * t),
        face,
        tar,
        22,
    )
    arc(
        [
            at(19, 77, s * 0.048),
            at(61, 78, s * 0.086),
            at(87, 74, s * 0.111),
            c + Z * 0.041,
            c + Y * 0.107 + Z * 0.029,
        ],
        lambda t: 0.003 + 0.009 * sin(pi * t),
        face,
        moss,
        24,
    )
    p = bill(35, s * 0.957, snout)
    ring(p, Y * 0.017, X * s * 0.009 + Z * -0.009, 0.004, face, bronze, 14)
    oval(p, Y * 0.014, X * 0.012, Z * 0.011, black, face)
    for j in range(4):
        tube(
            lambda t: bill(
                28 + 64 * t, s * (0.263 + 0.205 * j + 0.034 * sin(9 * t + j)), snout
            ),
            lambda t: 0.0032 * sin(pi * t),
            face,
            rush if j % 2 else moss,
            17,
            5,
        )


# Carvel-built belly. Raised strakes are individually pitched, with metal
# hoops standing proud of the chine on either side of the rowlocks.
def strake(t, v):
    u = 113 + 319 * t
    a = pi * (0.5 - v)
    p = hull(u, pi - a, 0.009)
    p.z -= 0.081 * max(0, sin(pi * t)) ** 0.81 * (1 - 0.52 * abs(sin(a)))
    p.x *= 0.946 + 0.127 * sin(pi * t)
    return p, weight(u), uv(204 + 109 * t, 146 + v * 16)


grid(69, 34, strake, keel)


# Close the tarred forefoot behind the hinge of the lower jaw.
def stem(t, v):
    lip = strake(0, v)[0]
    foot = at(97, 105, 0.082 * cos(v * pi))
    return (
        lip.lerp(foot, t) + F * 0.014 * sin(pi * t),
        face,
        uv(114 + 37 * v, 104 + 11 * t),
    )


grid(8, 34, stem, scale)
tube(lambda v: stem(0.021, v)[0], 0.011, face, wood, 36, 6)
tube(lambda v: stem(0.373, v)[0], 0.005, face, bronze, 36, 5)
for j in range(13):
    v = (j + 0.5) / 13
    tube(
        lambda t: strake(t, v)[0],
        0.009 if j != 6 else 0.023,
        lambda t: weight(113 + 319 * t),
        tar,
        52,
    )
    tube(
        lambda t: strake(t, v + 0.024)[0],
        0.0038,
        lambda t: weight(113 + 319 * t),
        wood,
        52,
        4,
    )
for t in [0.088, 0.163, 0.317, 0.499, 0.698, 0.823]:
    w = weight(113 + 319 * t)
    tube(lambda v: strake(t, v)[0], 0.021, w, tar, 33, 7)
    for sign in sides:
        tube(lambda v: strake(t + sign * 0.012, v)[0], 0.0048, w, bronze, 32, 6)
    for j in range(11):
        p = strake(t, j / 10)[0]
        bead(
            p + 0.018 * (X * cos(j * pi / 10) - Z * sin(j * pi / 10)), 0.0064, w, brass
        )


# Rounded bevels, patterned edge milling and the upside-down ferryman's
# arc distinguish the coins from the dark studs below the lateral line.
def fare(p, n, axis, r, w, bright=False, detail=True):
    n = n.normalized()
    x = n.cross(axis).normalized()
    y = n.cross(x)

    def roundel(t, v):
        depth, width = profile(
            [
                (-0.127, 0.001),
                (-0.127, 0.903),
                (-0.091, 0.989),
                (0, 1),
                (0.096, 0.991),
                (0.143, 0.893),
                (0.142, 0.001),
            ],
            t,
        )
        a = v * tau
        return (
            p + r * (n * depth + (x * cos(a) + y * sin(a)) * width),
            w,
            uv(168 + 9 * width * cos(a), 97 + 9 * width * sin(a)),
        )

    grid(7, 21 if detail else 14, roundel, flare if bright else coin)
    top = p + n * r * 0.146
    ring(
        top,
        x * r * 0.883,
        y * r * 0.883,
        0.056 * r,
        w,
        gold if not bright else flare,
        22 if detail else 14,
        5,
    )
    arc(
        [
            top - x * 0.46 * r + y * 0.32 * r,
            top - x * 0.426 * r - y * 0.111 * r,
            top - y * 0.364 * r,
            top + x * 0.426 * r - y * 0.111 * r,
            top + x * 0.46 * r + y * 0.32 * r,
        ],
        0.059 * r,
        w,
        brass if not bright else sun,
        10,
        4,
    )
    if detail:
        for i in range(13):
            q = x * cos(tau * i / 13) + y * sin(tau * i / 13)
            tube(lambda t: top + q * r * (0.671 + 0.121 * t), 0.027 * r, w, brass, 2, 3)
        tube(lambda t: top + y * r * (0.479 - 0.96 * t), 0.043 * r, w, gold, 3, 4)
        bead(top + y * r * 0.456, r * 0.096, w, bronze, 6)


for s in sides:
    for i in range(23):
        u = 171 + i * 12.982
        r = 0.071 * (1 - 0.72 * ease(i / 19)) * (1 - 0.052 * sin(i * 4))
        a = s * (1.372 + 0.248 * sin(i * 0.234) - 0.114 * cos(i * 0.094))
        p = hull(u, a, 0.013)
        n = X * s * 0.922 + F * (0.32 - 0.27 * i / 24) + Z * 0.183
        fare(p, n, Z, r, weight(u), detail=i < 11)
# The oar web fans across separate wooden fingers with rounded tips and
# a brass cuff at its root. The aft pair pivots with the tail stroke.
for name, (p, d) in oars.items():
    w = group(name)
    s = -1 if name.endswith("-1") else 1
    a = d.normalized()
    x = Z.cross(a).normalized()
    z = a.cross(x)
    x = Q(a, 0.668 * s) @ x
    z = a.cross(x)
    size = 0.84 if name.startswith("Oar.1") else 1
    oval(p, X * 0.079, Y * 0.091, Z * 0.091, tar, w, 18, 9)
    tube(
        lambda t: p + d * (0.721 * t - 0.03),
        lambda t: 0.018 + 0.041 * (1 - t) ** 4,
        w,
        timber,
        13,
        13,
        lambda t, v: uv(179 + 41 * t, 135 + 36 * t + 4 * cos(tau * v)),
    )
    for i, t in enumerate([0.037, 0.086, 0.13, 0.157, 0.46, 0.546, 0.566]):
        r = [0.076, 0.063, 0.048, 0.04, 0.024, 0.028, 0.036][i] * size
        ring(
            p + d * t,
            x * r,
            z * r,
            0.009 if i < 4 else 0.0058,
            w,
            brass if i % 3 == 0 else bronze,
            20,
            7,
        )
    for i in range(6):
        v = (i - 2.5) / 2.5

        def stave(t, b):
            span = profile(
                [
                    (0.508, 0.004),
                    (0.56, 0.011),
                    (0.681, 0.016),
                    (0.911, 0.026),
                    (0.97, 0.024),
                    (1, 0.016),
                    (1.009, 0.001),
                ],
                t,
            )
            length, width = span
            q = (
                p
                + d * (length - 0.043 * v * v * t)
                + x * size * v * (0.001 + 0.162 * t)
                + z * size * (0.014 * v * v + 0.022 * t * t)
            )
            return (
                q
                + width * size * 1.315 * (x * sin(tau * b) + z * 0.563 * cos(tau * b)),
                w,
                uv(226 + 62 * length + 7 * v, 187 + 55 * t + 8 * sin(b * tau)),
            )

        grid(16, 9, stave, timber, True)
        tube(lambda t: stave(t, 0.214)[0], 0.0022, w, wood, 14, 4)
        tube(lambda t: stave(t, 0.803)[0], 0.0029, w, tar, 14, 4)
        bead(stave(0.431, 0)[0] + z * 0.002, 0.005, w, brass, 7)
    for u in [0.289, 0.346]:
        tube(
            lambda t: stave(u, 0)[0] - x * 0.102 * t * size + z * 0.009 * sin(pi * t),
            0.005,
            w,
            bronze,
            12,
        )
# Deeply split tail. Curved rays carry the painted membranes to their
# translucent edge. Midline weight passes from the stalk to the two tips.
for s in sides:

    def caudal(t, v):
        # Trace each outline all the way to the notch.
        u0, z0 = profile(
            [(456, 126), (476, 121), (493, 117), (503, 114), (510, 112)], t
        )
        rim = (
            [(454, 114), (479, 94), (506, 63), (537, 48), (564, 42)]
            if s > 0
            else [(454, 141), (482, 147), (521, 158), (549, 166), (562, 174)]
        )
        u1, z1 = profile(rim, t)
        u = u0 + (u1 - u0) * (v**1.28)
        z = z0 + (z1 - z0) * v + 0.35 * sin(44 * v + 2 * t)
        return (
            at(
                u,
                z,
                0.033 * sin(t * 4) * sin(pi * t)
                + 0.013 * sin(4 * v + t)
                + 0.002 * sin(55 * v),
            ),
            weight(u),
            uv(min(557, u), min(164, max(51, z))),
        )

    grid(23, 24, caudal, fin, s < 0)
    for j in range(12):
        v = j / 11
        tube(
            lambda t: caudal(t, v)[0],
            lambda t: 0.0064 - 0.0056 * t,
            lambda t: caudal(t, v)[1],
            bronze if j in [0, 11] else rush,
            21,
            5,
        )


def crest(t, v):
    u = 307 + 105 * t + (21 + 6 * sin(t * pi)) * v
    p = hull(u, 0)
    z = (1.206 - p.z) / 0.00515 - v * (9 + 27 * sin(pi * t))
    return (
        at(u, z, 0.019 * v * sin(5 * t) + 0.005 * sin(41 * t)),
        group("Dorsal"),
        uv(min(413, u), max(89, z)),
    )


grid(26, 15, crest, fin)
for j in range(12):
    tube(
        lambda t: crest(j / 11, t)[0],
        lambda t: 0.0079 - 0.0068 * t,
        group("Dorsal"),
        rush if j % 3 else bronze,
        11,
        5,
    )

# A cutwater below each oar mount ripples out to a soft interrupted
# glassy edge. Anchor to the moving hull's projection, with a low aft wake.
sea = group("Wake")
for s in sides:

    def wash(t, v):
        x = (
            0.121
            + 0.352 * v
            + 0.031 * sin(t * 17 + v * 4)
            + 0.017 * cos(t * 31 - v * 7)
        )
        x *= sin(pi * t) ** 0.49
        h = (
            0.0005
            + (0.349 + 0.017 * cos(t * 57) + 0.061 * sin(29 * t + v * 7))
            * sin(pi * t) ** 0.62
            * (1 - v) ** 2
        )
        return (
            V((s * x, -0.931 + t * 1.603 + 0.019 * sin(21 * v + t * 7), h)),
            sea,
            (0, 0),
        )

    grid(55, 12, wash, water, s > 0)
    for j in range(43):
        u = 0.032 + 0.935 * rng.random()
        p = wash(u, 0.33)[0]
        d = V((s * rf(0.07, 0.179), rf(-0.187, 0.152), rf(0.063, 0.214)))
        tube(
            lambda t: p + d * t - Z * 0.136 * t * t,
            lambda t: 0.0048 * (1 - 0.98 * t),
            sea,
            spray,
            6,
            4,
        )
        for i in range(2):
            q = p + d * rf(0.79, 1.241) + Z * rf(-0.077, 0.051)
            bead(q, rf(0.003, 0.011), sea, spray if i else air, 6)
    for i in range(12):
        a = i / 12
        tube(
            lambda t: wash(0.014 + 0.063 * t + a, 0.596 + 0.082 * sin(i + t * 6))[0],
            lambda t: 0.0051 * sin(pi * t),
            sea,
            spray,
            8,
            4,
        )

# Wake registered to the water surface, with two separate crowns of spray.
for j in range(4):
    r = 0.229 + 0.061 * j
    d = 0.54 + 0.078 * j

    def ripple(t, v):
        a = t * tau
        q = 1 + v * 0.07 + 0.026 * sin(11 * a + j)
        return (
            X * r * sin(a) * q
            + Y * (d * cos(a) * q + 0.073)
            + Z * (0.00045 + (0.003 + 0.009 * cos(7 * a + j) ** 2) * sin(pi * v)),
            sea,
            (0, 0),
        )

    grid(66, 4, ripple, water)
for i in range(7):
    w = group(f"Toll.{i}")
    fare(home, (Z + F * 0.23).normalized(), Y, 0.055, w, True, False)
    for q in [X, Y]:
        oval(
            home + Z * 0.011 + F * 0.006,
            q * 0.113,
            Z * 0.004,
            q.cross(Z) * 0.006,
            flare,
            w,
            9,
            4,
        )
for j in range(2):
    w = group(f"Splash.{j}")
    foam = group(f"Foam.{j}")

    def brim(t, v):
        a = t * tau
        r = 0.222 + 0.301 * v + 0.017 * sin(19 * a)
        z = 0.013 + 0.041 * sin(pi * v) ** 2 * (0.75 + 0.19 * cos(19 * a))
        return home + V((r * cos(a), r * 0.656 * sin(a), z)), foam, (0, 0)

    grid(67, 8, brim, water)
    for i in range(33):
        a = tau * (i + 0.23 * j) / 33
        n = V((cos(a), sin(a) * 0.672, 0))
        x = Z.cross(n)
        height = rf(0.089, 0.411)
        sup = rf(0.221, 0.517)

        def wave(t, v):
            u = 2 * v - 1
            r = 0.156 + (sup - 0.156) * t + 0.026 * cos(5 * u + t)
            point = (
                home
                + n * r
                + x * (0.055 * u * (1 - 0.868 * t))
                + Z * (0.007 + height * t * (1 - 0.146 * u * u))
            )
            return point, w, (0, 0)

        grid(7, 5, wave, water)
        tube(lambda t: wave(t, 0.583)[0], lambda t: 0.0061 - 0.0036 * t, w, spray, 9, 4)
        for k in range(3):
            p = wave(1, 0.51)[0] + V(
                (rf(-0.052, 0.052), rf(-0.062, 0.062), rf(0.027, 0.138))
            )
            r = rf(0.004, 0.019)
            oval(p, X * r, Y * r, Z * r * 1.41, air, w, 7, 4)
for p in h.verts:
    p.z = max(0.0004, p.z)
h.finish("Ferry of the lower crossing")
# Fold the small water effects inside the keel in the unposed bind mesh.
fx = [
    f"{prefix}.{i}"
    for prefix, count in [("Toll", 7), ("Splash", 2), ("Foam", 2)]
    for i in range(count)
]
mesh = next(o for o in bpy.context.scene.objects if o.type == "MESH")
for i, w in enumerate(h.weights):
    if w[0][0] in fx:
        mesh.data.vertices[i].co = home + (h.verts[i] - home) * 0.01
mesh.data.update()
# Keep oar tips above the water by buoyancy of the whole hull. Compute
# the lowest deformed point before applying the body's common translation.
import numpy as np

moving = [b for b in rig.data.bones if b.name not in fx + ["Root", "Wake"]]
rest = {b.name: b.head_local.copy() for b in moving}
arr = np.array(h.verts, dtype=np.float32)
pieces = []
for bone in moving:
    verts = np.array(
        [
            i
            for i, weights in enumerate(h.weights)
            if any(n == bone.name and v > 0 for n, v in weights)
        ]
    )
    weightarray = np.array(
        [dict(h.weights[i])[bone.name] for i in verts], dtype=np.float32
    )
    pieces.append(
        (
            bone.name,
            verts,
            arr[verts] - np.array(rest[bone.name], dtype=np.float32),
            weightarray,
        )
    )
active = np.unique(np.concatenate([p[1] for p in pieces]))
counts = {"Idle": 104, "Move": 36, "Attack": 88, "Hit": 21, "Victory": 76, "Yield": 58}


def pose(name, t, p, key, beat):
    idle = name == "Idle"
    move = name == "Move"
    f = t * counts[name]

    def pulse_at(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    breath = sin(p) * idle
    swim = sin(p) * move
    flare = beat("Idle", 0.14, 0.396, 0.504, 0.807)
    coil = pulse_at(0, 17, 21, 32)
    breach = pulse_at(18, 29, 29, 39)
    bite = pulse_at(28, 39, 39, 51)
    rebound = pulse_at(39, 46, 46, 52)
    second = pulse_at(45, 52, 52, 69)
    sweep = pulse_at(52, 61, 64, 79)
    settle = pulse_at(65, 73, 73, 87)
    hit = beat("Hit", 0, 0.17, 0.227, 0.577)
    flinch = beat("Hit", 0.204, 0.439, 0.481, 1)
    crow = beat("Victory", 0.03, 0.327, 0.426, 0.75)
    turn = beat("Victory", 0.327, 0.646, 0.758, 1)
    sigh = beat("Victory", 0.683, 0.801, 0.836, 0.994)
    stop = beat("Yield", 0, 0.209, 0.246, 0.64)
    hang = beat("Yield", 0.208, 0.767)
    roll = beat("Yield", 0.503, 0.916)
    lift = (
        0.039 * breath
        + 0.068 * move * sin(p) ** 2
        - 0.031 * coil
        + 0.369 * breach
        - 0.136 * bite
        + 0.226 * rebound
        - 0.149 * second
        + 0.084 * sweep
        + 0.033 * settle
        + 0.127 * hit
        - 0.081 * flinch
        + 0.235 * crow
        + 0.062 * turn
        + 0.074 * stop
        - 0.171 * hang
    )
    yaw = (
        0.144 * breath
        + 0.161 * swim
        - 0.271 * coil
        + 0.061 * breach
        + 0.022 * bite
        - 0.163 * rebound
        - 0.034 * second
        + 0.275 * sweep
        - 0.074 * settle
        + 0.399 * hit
        - 0.22 * flinch
        + 0.233 * crow
        - 0.49 * turn
        - 0.463 * stop
        + 0.348 * hang
    )
    pitch = (
        0.036 * breath
        + 0.046 * swim
        + 0.131 * coil
        - 0.266 * breach
        + 0.191 * bite
        - 0.147 * rebound
        + 0.192 * second
        - 0.063 * sweep
        + 0.045 * settle
        - 0.221 * hit
        + 0.183 * flinch
        - 0.258 * crow
        + 0.067 * turn
        + 0.112 * sigh
        - 0.128 * stop
        + 0.156 * hang
        - 0.097 * roll
    )
    bank = (
        0.069 * breath
        + 0.151 * swim
        - 0.142 * coil
        + 0.133 * breach
        - 0.061 * bite
        + 0.164 * rebound
        + 0.058 * second
        - 0.188 * sweep
        + 0.491 * hit
        - 0.217 * flinch
        + 0.257 * crow
        - 0.381 * turn
        + 0.493 * stop
        - 0.38 * hang
        - 0.974 * roll
    )
    bodyq = Q(Z, yaw) @ Q(X, pitch) @ Q(Y, bank)
    target = {"Body": bodyq}
    headq = Q(
        Z,
        -0.59 * yaw
        + 0.14 * flare
        + 0.279 * coil
        - 0.053 * breach
        - 0.023 * bite
        + 0.226 * rebound
        + 0.041 * second
        - 0.19 * sweep
        + 0.17 * hit
        - 0.271 * turn
        - 0.219 * hang,
    ) @ Q(
        X,
        -0.24 * pitch
        - 0.055 * breath
        - 0.14 * coil
        - 0.093 * breach
        + 0.207 * bite
        - 0.12 * rebound
        + 0.171 * second
        + 0.171 * hit
        - 0.13 * crow
        + 0.192 * turn
        + 0.115 * hang,
    )
    target["Head"] = headq
    opening = (
        0.036 * (1 - cos(p)) * idle
        + 0.146 * flare
        + 0.08 * move
        + 0.242 * coil
        + 0.381 * breach
        - 0.021 * bite
        + 0.441 * rebound
        - 0.018 * second
        + 0.097 * sweep
        + 0.23 * hit
        + 0.112 * flinch
        + 0.374 * crow
        + 0.271 * turn
        + 0.21 * stop
        + 0.142 * hang
    )
    target["Jaw"] = Q(X, opening)
    for s in sides:
        target[f"Gill.{s}"] = Q(
            Z,
            -s
            * (
                0.034 * breath
                + 0.128 * flare
                + 0.088 * move
                + 0.182 * coil
                + 0.233 * breach
                + 0.226 * rebound
                + 0.186 * hit
                + 0.219 * crow
                + 0.119 * turn
                + 0.193 * stop
                - 0.036 * hang
            ),
        )
    for i in range(7):
        phase = p - i * 0.413
        target[f"Tail.{i}"] = Q(
            Z,
            (0.123 + 0.011 * i) * sin(phase) * idle
            + 0.238 * move * sin(phase)
            + 0.244 * coil
            - 0.152 * breach
            + 0.083 * bite
            - 0.19 * rebound
            + 0.143 * second
            - 0.297 * sweep
            + 0.139 * settle
            - 0.047 * hit
            + 0.257 * flinch
            + 0.141 * crow
            - 0.233 * turn
            + 0.181 * sigh
            - 0.211 * stop
            - 0.041 * hang,
        ) @ Q(
            X,
            0.035 * cos(phase) * idle
            + 0.043 * move * cos(phase)
            + 0.088 * coil
            - 0.048 * breach
            + 0.047 * bite
            - 0.026 * rebound
            + 0.066 * second
            + 0.037 * sweep
            + 0.082 * hit
            + 0.054 * flinch
            - 0.044 * crow
            + 0.067 * turn
            + 0.086 * stop
            - 0.066 * hang,
        )
    target["Dorsal"] = Q(
        X,
        -0.082 * breath
        - 0.079 * swim
        - 0.23 * coil
        + 0.161 * breach
        - 0.201 * bite
        + 0.246 * rebound
        - 0.176 * second
        - 0.351 * hit
        + 0.116 * crow
        - 0.213 * stop
        - 0.552 * hang,
    )
    for label in oars:
        _, row, side = label.split(".")
        s = int(side)
        aft = int(row)
        wave = p + aft * 1.764 + 0.37 * s
        draw = (
            0.146 * sin(wave) * idle
            + 0.493 * sin(wave) * move
            + 0.416 * coil
            - 0.571 * breach
            + 0.521 * bite
            - 0.451 * rebound
            + 0.469 * second
            + 0.287 * sweep
            - 0.174 * settle
            + 0.275 * s * hit
            - 0.266 * flinch
            + 0.426 * crow
            - 0.49 * turn
            + 0.385 * s * stop
            + 0.773 * hang
        )
        rollup = (
            -0.056
            + 0.091 * cos(wave) * idle
            + 0.218 * move * (0.57 + 0.43 * cos(wave))
            + 0.119 * coil
            + 0.23 * breach
            + 0.096 * bite
            + 0.243 * rebound
            + 0.044 * second
            + 0.113 * sweep
            + 0.224 * hit
            + 0.144 * flinch
            + 0.266 * crow
            + 0.163 * turn
            + 0.297 * stop
            + 0.594 * hang
        )
        target[label] = (
            Q(Z, s * draw)
            @ Q(Y, -s * rollup)
            @ Q(
                oars[label][1].normalized(),
                s
                * (
                    0.171 * breath
                    + 0.379 * swim
                    - 0.369 * coil
                    + 0.406 * breach
                    - 0.429 * bite
                    + 0.385 * rebound
                    - 0.262 * second
                    + 0.618 * hit
                    + 0.592 * turn
                    + 0.803 * hang
                ),
            )
        )
    world = {}
    for bone in moving:
        label = bone.name
        parent = bone.parent.name
        if label == "Body":
            world[label] = (home, bodyq)
        else:
            c, q = world[parent]
            world[label] = (c + q @ (rest[label] - rest[parent]), q @ target[label])
    heights = np.zeros(len(arr), np.float32)
    for label, idx, pts, weights in pieces:
        c, q = world[label]
        heights[idx] += weights * (
            c.z + np.einsum("ij,j->i", pts, np.array(q.to_matrix()[2], np.float32))
        )
    high = max(lift, 0.006 - float(heights[active].min()))
    c, q = world["Head"]
    nose = c + q @ (at(9, 80) - rest["Head"])
    align = bite + second
    shift = V(
        (
            0.077 * swim
            + 0.119 * coil
            - 0.139 * breach
            + 0.119 * rebound
            + 0.17 * sweep
            + 0.136 * hit
            - 0.146 * turn
            - 0.217 * roll
            - nose.x * align,
            0.05 * breath
            + 0.061 * swim
            + 0.21 * coil
            - 0.472 * breach
            - 0.193 * rebound
            - 0.072 * sweep
            + 0.21 * hit
            + 0.06 * flinch
            - 0.079 * crow
            + 0.11 * turn
            + 0.078 * hang
            - (2.317 + nose.y) * align,
            high,
        )
    )
    key("Root")
    key("Wake", Q(Z, yaw * 0.71), V((shift.x * 0.773, shift.y * 0.785, 0)))
    for label, q in target.items():
        key(label, q, shift if label == "Body" else V())

    def effect(label, point, size, rot):
        value = max(0.001, size)
        key(label, rot, point - home if value > 0.0011 else shift)
        bone = rig.pose.bones[label]
        bone.scale = V((100 * value,) * 3)
        bone.keyframe_insert("scale", frame=round(f))

    for i in range(7):
        u = i / 6
        pulse = pulse_at(6 + 2 * i, 9 + 2 * i, 13 + 2 * i, 18 + 2 * i)
        effect(
            f"Toll.{i}",
            V((0, -0.516 - 1.794 * u, 0.072 + 0.039 * pulse)),
            pulse,
            Q(Z, 0.523 * i + 0.284 * pulse) @ Q(X, 0.291 * pulse),
        )
    for j, frame in enumerate([39, 52]):
        burst = pulse_at(frame - 2, frame, frame + 2, frame + 9)
        ebb = pulse_at(frame - 2, frame, frame + 4, frame + 11)
        effect(
            f"Splash.{j}",
            V(
                (
                    0,
                    -2.303,
                    0.013
                    + 0.197 * pulse_at(frame + 1, frame + 6, frame + 6, frame + 9),
                )
            ),
            burst,
            Q(Z, 0.124 * burst),
        )
        effect(f"Foam.{j}", V((0, -2.303, 0.043)), ebb, Q(Z, 0.106 * ebb))


bake(rig, tuple(counts.values()), pose)
