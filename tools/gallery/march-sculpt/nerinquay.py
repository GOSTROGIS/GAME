"""Nerin Quay. The echo below the bell floor.
Blender 4.3.2 -- nerinquay.py -- nerin_quay_diver_missing_toll/model.glb
"""

import bpy, sys
from math import exp, atan2, sin, cos, pi, tau, sqrt
from pathlib import Path
import random
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, V, Q, bake

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    tube,
    path,
    oval,
    joint,
    solve,
    profile,
    ease,
    material,
)

F = -Y
rng = random.Random(481113)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Nerin Quay", bpy.data.armatures.new("Low water"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.923))
chest = V((0, 0.004, 1.162))
head = V((0, -0.026, 1.658))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.123 * s, 0.007, 0.964))
    k = V((0.158 * s, -0.078 + 0.029 * s, 0.534))
    h = V((0.186 * s, 0.021 + 0.106 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.208 * s, 0.016, 1.505))
    k = V((0.328 * s, 0.003, 1.207))
    h = V((0.444 * s, -0.081, 0.957))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")
    joint(f"Grip.{s}", h - 0.099 * Z, h - 0.173 * Z, f"Hand.{s}")
    joint(
        f"Wet hair.{s}", head + 0.102 * X * s + Z * 0.174, head + 0.126 * X * s, "Head"
    )
    joint(
        f"Tail.{s}",
        0.196 * s * X + 0.041 * Y + Z * 1.114,
        0.366 * s * X + Z * 0.531,
        "Root",
    )
    joint(f"Net.{s}", a + X * s * 0.055, k + X * s * 0.094, f"Arm.{s}")
plates = []
for j, (x, y, z) in enumerate(
    [
        (-0.171, -0.199, 1.026),
        (-0.257, -0.097, 0.991),
        (-0.059, -0.229, 0.931),
        (-0.196, -0.226, 0.836),
        (0.29, -0.123, 0.941),
        (0.162, 0.204, 1.023),
        (-0.081, 0.217, 0.964),
    ]
):
    p = V((x, y, z))
    plates.append(p)
    joint(f"Slate.{j}", p, p - 0.188 * Z, "Root")
case = V((0.133, -0.343, 0.971))
joint("Case", case, case + X * 0.161, "Root")
joint("Stream", case, case + X * 0.109 - Z * 0.293, "Case")
chime = V((-0.02, -0.238, 1.456))
joint("Bell", chime, chime + F * 0.112, "Chest")
joint("Echo", chime, chime + F * 0.088, "Bell")
for j in range(9):
    joint(f"Foam.{j}", chime, chime + Z * 0.058, "Echo")
mesh.sculpt()


def surface(label, c, metal=0.0, rough=0.57, light=0, cloth=False):
    m = material(label, c)
    m.metallic = metal
    m.roughness = rough
    if light or cloth:
        m.use_nodes = True
        tree = m.node_tree
        bs = tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if light:
            bs.inputs["Base Color"].default_value = (*c, 1)
            bs.inputs["Emission Color"].default_value = (*c, 1)
            bs.inputs["Emission Strength"].default_value = light
        if cloth:
            n = 512
            y, x = np.mgrid[:n, :n]

            def octave(size):
                val = np.random.default_rng(751 + size).normal(size=(size, size))
                i = x * size / n
                j = y * size / n
                a = i.astype(int)
                b = j.astype(int)
                u = i - a
                v = j - b
                return (1 - u) * (
                    (1 - v) * val[a, b] + v * val[a, (b + 1) % size]
                ) + u * (
                    (1 - v) * val[(a + 1) % size, b]
                    + v * val[(a + 1) % size, (b + 1) % size]
                )

            d = (
                octave(6) * 0.101
                + octave(24) * 0.133
                + octave(91) * 0.109
                + octave(512) * 0.083
            )
            if cloth == "iron":
                d += (
                    np.maximum(octave(126) - 1, 0) * 0.25
                    + np.maximum(octave(173) - 1.96, 0) * 0.68
                )
            else:
                d += np.cos((x + y) * tau / 5) * 0.046 + np.sin(x * tau / 4) * 0.041
            if label == "Quayside bronze":
                d *= 0.276
            image = bpy.data.images.new(label + " · patina", width=n, height=n)
            pixels = np.ones((n, n, 4), np.float32)
            pixels[:, :, :3] = np.clip((1 + d[:, :, None]) * np.power(c, 1 / 2.2), 0, 1)
            image.pixels.foreach_set(pixels.ravel())
            image.pack()
            tint = tree.nodes.new("ShaderNodeTexImage")
            tint.image = image
            tree.links.new(tint.outputs[0], bs.inputs["Base Color"])
    return m


skin = mesh.front = surface(
    "Quayside bronze", (0.336, 0.18, 0.128), rough=0.636, cloth="linen"
)
shade = surface("Crow shade", (0.146, 0.061, 0.037))
rose = surface("Stone rose", (0.267, 0.101, 0.077))
crease = surface("Crease", (0.066, 0.026, 0.017))
black = surface("Lashes", (0.011, 0.007, 0.004))
white = surface("Sclera", (0.383, 0.313, 0.263))
iris = surface("Soundings", (0.07, 0.033, 0.017))
glint = surface("Window", (0.953, 0.879, 0.793), light=0.415)
hair = surface("Wet umber", (0.027, 0.013, 0.009), 0.071, 0.487)
silver = surface("Beach strands", (0.096, 0.051, 0.024), 0.033, 0.526)
ash = surface("Peat", (0.049, 0.026, 0.014), 0.117, 0.571)
gold = surface("Aged brass", (0.37, 0.236, 0.118), 0.73, 0.388)
rim = surface("Bell polish", (0.558, 0.433, 0.287), 0.761, 0.372)
soot = surface("Stand ash", (0.043, 0.026, 0.017), 0.164, 0.466, cloth="iron")
wood = surface("Alder", (0.086, 0.046, 0.026), 0.126, 0.521, cloth="linen")
leather = surface("Road dust", (0.133, 0.094, 0.066), 0.094, 0.66, cloth="iron")
gray = surface("Pearl oil", (0.288, 0.245, 0.212), 0.093, 0.757, cloth="linen")
cloth = surface("Brown kelp", (0.124, 0.108, 0.091), 0.067, 0.741, cloth="linen")
pale = surface("Fretwork", (0.443, 0.37, 0.279), 0.072, 0.61, cloth="linen")
wool = surface("Oilskin", (0.064, 0.061, 0.066), 0.081, 0.783, cloth="linen")
silk = surface("Channel silt", (0.026, 0.022, 0.019), 0.128, 0.59, cloth="linen")
red = surface("Red cloth", (0.241, 0.027, 0.018), 0.284, 0.293)


def line(fn, r, w, m, n=16, k=6):
    tube(fn, r, w, m, n, k)


def arc(points, r, w, m, n=14, k=6):
    line(lambda t: path(points, t), r, w, m, n, k)


def loop(c, a, b, r, w, m, n=28, k=6):
    line(lambda t: c + a * cos(t * tau) + b * sin(t * tau), r, w, m, n, k)


def stud(c, r, w, m, n=7):
    oval(c, X * r, Y * r, Z * r, m, w, n, 4)


def studs(fn, w, num, r=0.006, m=gold):
    for i in range(num):
        stud(fn((i + 0.5) / num), r, w, m)


def axes(d):
    u = d.orthogonal().normalized()
    return u, d.normalized().cross(u)


def ring(c, d, r, w, m=gold, gauge=0.006, n=22):
    u, v = axes(d)
    loop(c, r * u, r * v, gauge, w, m, n, 5)


slate = surface("Slick slate", (0.113, 0.113, 0.121), 0.28, 0.478, cloth="iron")
shell = surface("Spiny shell", (0.36, 0.154, 0.081), 0.294, 0.423, cloth="iron")
pearl = surface("Nacre", (0.453, 0.409, 0.348), 0.37, 0.333)
green = surface("Verdigris", (0.067, 0.142, 0.123), 0.442, 0.461, cloth="iron")
foam = surface("Undertow", (0.184, 0.619, 0.681), 0.22, 0.29, 0.821)
# Flatten the chin plane above a short neck, leaving room for the oilcloth.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.036, 0.001, 0.001, 0.092),
        (-0.033, 0.039, 0.03, 0.072),
        (-0.022, 0.069, 0.059, 0.046),
        (0.012, 0.081, 0.086, 0.022),
        (0.049, 0.093, 0.109, 0.002),
        (0.094, 0.108, 0.122, -0.006),
        (0.139, 0.104, 0.127, -0.011),
        (0.179, 0.105, 0.123, -0.014),
        (0.217, 0.088, 0.1, -0.019),
        (0.248, 0.057, 0.064, -0.023),
        (0.259, 0.002, 0.004, -0.021),
    ]
    for i in range(len(rows) - 1):
        if z <= rows[i + 1][0]:
            return profile(
                rows,
                (i + (z - rows[i][0]) / (rows[i + 1][0] - rows[i][0]))
                / (len(rows) - 1),
            )[1:]
    return rows[-1][1:]


def soft(x, z):
    a = abs(x)
    return (
        0.013 * g(x, 0, 0.029) * g(z, -0.019, 0.013)
        + 0.018 * g(a, 0.01, 0.023) * g(z, 0.022, 0.026)
        + 0.014 * g(a, 0.071, 0.025) * g(z, 0.084, 0.018)
        - 0.004 * g(a, 0.066, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.013 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.019 * g(x, 0, 0.012) * g(z, 0.099, 0.044)
        + 0.024 * g(x, 0, 0.018) * g(z, 0.071, 0.013)
        + 0.018 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.003 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
    )


def skull(z, a):
    w, h, d = breadth(z)
    x = w * sin(a)
    return (
        head + X * x + Z * z + F * (d + h * cos(a) + soft(x, z) * max(0, cos(a)) ** 2)
    )


def skin_at(x, z, t=0):
    w, h, d = breadth(z)
    f = sqrt(max(0, 1 - (x / w) ** 2))
    return head + X * x + Z * z + F * (d + h * f + soft(x, z) * f * f + t)


grid(
    87,
    121,
    lambda t, v: (skull(-0.036 + 0.295 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.112 + 0.00084 * width + 0.0032 * t + 0.0088 * v * width**0.77
        p = skin_at(s * x, z)
        p.y -= 0.0028 + 0.0077 * width * (1 - 0.245 * v * v) + push
        return p

    grid(31, 10, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign, 0.00021),
            lambda t: 0.00082 + (0.00142 if sign == 1 else 0.00069) * sin(pi * t),
            face,
            rose if sign < 0 else crease,
            23,
            7,
        )

        def fold(t, v):
            a = lid(t, sign)
            z = a.z - head.z + v * 0.009 * sign
            return a.lerp(skin_at(a.x, z, 0.0002), v) + F * 0.003 * sin(v * pi)

        grid(25, 8, lambda t, v: (fold(t, v), face, (t, v)), skin, s == sign)
        line(
            lambda t: fold(t, 0.719),
            lambda t: 0.00063 * sin(t * pi),
            face,
            shade,
            21,
            4,
        )

    def disc(u, v, r, d):
        t = 0.478 + cos(tau * u) * r * v / 0.049
        y = 0.146 + sin(tau * u) * r * v / 0.0088
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0097, 0.00063), (black, 0.0059, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.131 + 0.012 * sin(t * pi * 0.94) + 0.0051 * t,
            0.0027,
        )

    line(brow, lambda t: 0.0053 * sin(0.16 + 2.98 * t) ** 0.65, face, soot, 21, 7)
    for j in range(17):
        t = j / 19
        arc(
            [brow(t), brow(t + 0.043) + F * 0.004 + Z * 0.003, brow(t + 0.087)],
            lambda t: 0.0011 * (1 - 0.967 * t),
            face,
            ash,
            6,
            4,
        )
    for j in range(2):
        line(
            lambda t: skin_at(
                s * (0.056 + 0.023 * t),
                0.112 - 0.0032 * j + 0.004 * sin(t * pi),
                0.0003,
            ),
            lambda t: 0.00047 * sin(t * pi),
            face,
            shade,
            11,
            4,
        )
    e = head + X * 0.103 * s + Z * 0.078
    oval(e, X * 0.019, Y * 0.016, Z * 0.043, skin, face, 17, 11)
    oval(
        e + X * s * 0.007 + F * 0.013,
        X * 0.011,
        Y * 0.004,
        Z * 0.022,
        rose,
        face,
        14,
        8,
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.039,
            e + X * 0.016 * s + Z * 0.036,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.033,
        ],
        0.0048,
        face,
        skin,
    )
    loop(e - Z * 0.039, X * 0.008, Z * 0.013, 0.0021, face, gold, 17)
    for j in range(39):
        x = rand(0.011, 0.089)
        z = rand(0.054, 0.094)
        p = skin_at(x * s, z, 0.00051)
        stud(p, rand(0.00039, 0.00121), face, shade if j % 6 else crease, 5)


def mouth(t):
    x = 0.064 * (t - 0.5)
    return skin_at(x, 0.023 + 0.0009 * cos(9 * t) - 0.003 * (2 * t - 1) ** 2, 0.0028)


for s in sides:

    def lip(t, v):
        rise = 0.009 + 0.0026 * cos(18 * t) if s == 1 else 0.011
        return (
            mouth(t)
            + Z * s * rise * sin(t * pi) ** 0.67 * v
            + F * (0.0029 * sin(pi * v) - 0.004 * v)
        )

    grid(25, 9, lambda t, v: (lip(t, v), face, (t, v)), rose, s == 1)
line(mouth, lambda t: 0.0015 * sin(pi * t) ** 0.71, face, crease, 19, 5)


# The hair is wet. Short curls cross the temples, longer loops twist
# into loose knots at the back under mother-of-pearl pins.
def cap(t, a):
    z0 = 0.007 + 0.186 * g(abs(a), 0, 1.476) + 0.007 * cos(a * 7)
    z = z0 + (0.259 - z0) * t
    q = 0.011 + 0.003 * cos(32 * a - 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.012 + 0.003 * sin(t * pi)))


grid(37, 109, lambda t, v: (cap(t, (v - 0.5) * tau), face, (v, t)), hair)
for s in sides:
    for j in range(88):
        a = (j + rng.random()) / 88 * pi

        def coil(t):
            q = s * (a + 1.56 * t + 0.046 * sin(12 * t + 3 * a))
            return cap(
                0.71 * sin(t * pi) + 0.054 * sin(18 * t + a * 7) * sin(t * pi), q
            ) + V((sin(q), -cos(q), 0.74)) * (
                0.013 + 0.011 * sin(13 * t + 6 * a)
            ) * sin(
                t * pi
            )

        line(
            coil,
            lambda t: 0.0046 * sin(pi * t) ** 0.704 + 0.0001,
            face,
            rng.choice([ash, ash, hair, silver, hair]),
            23,
            5,
        )
    bun = head + V((s * 0.071, 0.113, 0.105 + s * 0.027))
    oval(bun, X * 0.073, Y * 0.059, Z * 0.085, hair, face, 23, 17)
    for j in range(31):
        a = j * tau / 31
        line(
            lambda t: bun
            + V(
                (
                    0.078 * sin(a + 4 * t) * sin(t * pi),
                    0.065 * cos(a + 4 * t) * sin(t * pi),
                    -0.091 * cos(t * pi),
                )
            ),
            lambda t: 0.009 * sin(t * pi) ** 0.6,
            face,
            ash if j % 4 else silver,
            21,
            5,
        )
    for j in range(5):
        stud(
            bun + V((s * 0.071, 0.015 * sin(j), 0.024 * j - 0.049)),
            0.007 + (j % 3) * 0.003,
            face,
            pearl if j % 2 else gold,
            9,
        )
    w = group(f"Wet hair.{s}")
    for j in range(19):
        a = 0.419 + j * 0.063
        b = rand(0.162, 0.306)

        def lock(t):
            q = s * (a + 0.378 * sin(3 * t) + 0.13 * sin(13 * t + 3 * a))
            r = 0.131 + 0.023 * sin(16 * t + a * 7) * t
            return cap(0.24, a * s).lerp(
                head + V((r * sin(q), -r * cos(q), 0.194 - t * b)), min(1, 3 * t)
            )

        line(
            lock,
            lambda t: 0.0047 * (1 - t) ** 0.62,
            face if j < 3 else w,
            ash if j % 2 else hair,
            27,
            6,
        )
# A smooth arcing neck passes through a tightly wrapped silk scarf.
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.013 - 0.018 * t, 1.484 + 0.222 * t)),
    lambda t: 0.087 - 0.023 * sin(pi * t),
    body,
    skin,
    16,
    21,
)


def section(t, q):
    z, x, y, d = profile(
        [
            (0.902, 0.193, 0.143, 0.002),
            (1.109, 0.161, 0.146, 0.011),
            (1.269, 0.176, 0.142, 0.006),
            (1.366, 0.205, 0.174, -0.008),
            (1.488, 0.233, 0.151, 0.008),
            (1.536, 0.193, 0.105, 0.002),
            (1.579, 0.077, 0.063, -0.017),
        ],
        t,
    )
    a = tau * q
    r = 0.007 * cos(12 * a + 6 * t) + 0.008 * cos(3 * a - 33 * t)
    return V(((x + r) * sin(a), d - (y + r) * cos(a), z))


grid(
    41,
    39,
    lambda t, v: (
        section(t, v),
        mix("Root", "Chest", ease((t - 0.217) / 0.311)),
        (v, t),
    ),
    wool,
)
for j in range(6):

    def belt(t):
        a = t * tau
        return V(
            (
                0.199 * sin(a),
                -0.176 * cos(a),
                1.044 + 0.021 * j + 0.021 * sin(3 * a + 1.18 * j),
            )
        )

    line(belt, 0.021, hip, wood if j % 2 else leather, 31, 9)
line(
    lambda t: V((0.038 * cos(t * tau) ** 3, -0.202, 1.109 + 0.031 * sin(t * tau) ** 3)),
    0.006,
    hip,
    gold,
    30,
    6,
)
for j in range(5):

    def scarf(t, v):
        a = t * tau
        r = 0.137 + 0.023 * j + 0.037 * v + 0.011 * sin(6 * a + v * 5)
        return V(
            (
                r * sin(a),
                -0.013 - r * 0.893 * cos(a),
                1.611
                - 0.017 * j
                + 0.062 * sin(a + 0.397 * j)
                - 0.048 * cos(a)
                - 0.069 * v
                + 0.008 * sin(6 * v + 2 * a),
            )
        )

    grid(49, 12, lambda t, v: (scarf(t, v), body, (t, v)), gray if j % 2 else slate)
    for v in (0.05, 0.91):
        line(lambda t: scarf(t, v), 0.0034, body, pearl, 46, 5)
    for i in range(17):
        t = (i + 0.416) / 17
        stud(scarf(t, 0.83), 0.004, body, rim if i % 2 else pearl)


def pipe(t):
    return path(
        [
            chime,
            V((-0.148, -0.218, 1.478)),
            V((-0.199, -0.103, 1.563)),
            V((-0.158, 0.066, 1.59)),
            V((-0.134, 0.172, 1.482)),
            V((-0.144, 0.144, 1.276)),
        ],
        t,
    )


line(pipe, 0.026, body, soot, 46, 11)
for j in range(39):
    t = 0.097 + 0.896 * j / 39
    ring(
        pipe(t),
        pipe(t + 0.002) - pipe(t),
        0.026,
        body,
        gold if j % 5 == 0 else slate,
        0.0046,
        14,
    )
w = group("Bell")
d = (F - Z * 0.218).normalized()
line(
    lambda t: chime + d * (0.123 * t - 0.041),
    lambda t: 0.049 + 0.008 * cos(t * 16),
    w,
    leather,
    21,
    18,
)
for i in range(4):
    ring(chime + d * (0.033 * i - 0.023), d, 0.053, w, gold if i % 2 else green, 0.007)
oval(chime + d * 0.085, X * 0.049, Z * 0.049, Y * 0.012, soot, w, 19, 9)
for i in range(-3, 4):
    x = i * 0.012
    a = chime + X * x + d * 0.094
    line(lambda t: a + Z * (t - 0.5) * 2 * sqrt(0.046**2 - x * x), 0.0023, w, rim, 7, 5)
# The last warning travels in separated arcs of foam.
e = group("Echo")
stud(chime, 0.019, e, foam)
for j in range(9):
    w = group(f"Foam.{j}")

    def crescent(t):
        a = (j + t * 0.861) * tau / 9
        return chime + V((0.028 * cos(a), 0.005 * sin(11 * t), 0.028 * sin(a)))

    line(crescent, lambda t: 0.003 + 0.004 * sin(pi * t), w, foam, 12)
    stud(crescent(0.27) + F * 0.009, 0.005, w, foam)
# A diagonal strap crosses the shoulder and doubles back over the spine.
for s in sides:

    def strap(t, v):
        return path(
            [
                V((-0.143, s * 0.143, 1.086)),
                V((-0.052, s * 0.184, 1.229)),
                V((0.097, s * 0.181, 1.413)),
                V((0.156, s * 0.142, 1.516)),
                V((0.174, 0, 1.594)),
            ],
            t,
        ) + V((0.078, 0, -0.039)) * (v - 0.5)

    wt = lambda t: mix("Root", "Chest", ease((t - 0.024) / 0.464))
    grid(33, 7, lambda t, v: (strap(t, v), wt(t), (t, v)), leather, s == -1)
    for v in (0, 1):
        line(lambda t: strap(t, v), 0.004, wt, wood, 28, 6)
    for j in range(16):
        p = strap(0.125 + j * 0.051, 0.134)
        stud(p, 0.003, wt(0.125 + j * 0.051), gold)
    loop(
        strap(0.329, 0.5) + s * Y * 0.014, X * 0.044, Z * 0.039, 0.006, wt(0.329), gold
    )
# Asymmetric rag panels leave the slate ties visible.
for s in sides:
    for j in range(7):
        w = group(f"Tail.{s}")

        def tail(t, v):
            a = 0.079 + j * 0.439 + 0.566 * v
            r = 0.205 + 0.167 * t + 0.011 * cos(11 * a + 3 * t)
            z = (
                1.071
                - (
                    0.351
                    + 0.071 * cos(2 * a)
                    + 0.057 * sin(5 * a)
                    + 0.073 * v
                    + 0.011 * sin(v * 26)
                )
                * t
            )
            return V((s * r * sin(a), -(r - 0.044) * cos(a), z))

        grid(
            21,
            17,
            lambda t, v: (tail(t, v), w, (v, t)),
            [gray, cloth, wool, wood][j % 4],
            s < 0,
        )
        line(lambda t: tail(t, 0.021), 0.003, w, wood, 21, 5)
        for i in range(8):
            a = i / 8
            p = tail(1, a)
            q = p + V((s * 0.006, 0.006, -rand(0.012, 0.041)))
            line(lambda t: p.lerp(q, t), lambda t: 0.0027 - 0.0025 * t, w, gray, 6, 4)
# Tied drilled slate rather than a solid badge. The radial map runs
# from the circular lashing hole out to a chipped, near-square rim.
for j, p in enumerate(plates):
    w = group(f"Slate.{j}")
    n = V((p.x * 0.741, p.y, 0)).normalized()
    q = p + n * 0.097 - Z * (0.063 + 0.031 * (j % 2))
    u = Z.cross(n)

    def edge(t, v):
        a = v * tau
        c, d = cos(a), sin(a)
        r = 1 / (abs(c) ** 8 + abs(d) ** 8) ** 0.125
        r += 0.021 * sin(19 * a) + 0.016 * cos(13 * a)
        return (
            q
            + u * c * (0.014 * (1 - t) + 0.063 * r * t)
            + Z * (d * (0.014 * (1 - t) + 0.091 * r * t) - 0.049 * t)
        )

    for s in sides:
        grid(5, 37, lambda t, v: (edge(t, v) + s * n * 0.011, w, (t, v)), slate, s < 0)
    for a in (0, 1):
        grid(
            4,
            37,
            lambda t, v: (edge(a, v) + n * 0.022 * (t - 0.5), w, (t, v)),
            soot,
            a == 0,
        )
        line(
            lambda t: edge(a, t) + n * 0.011, 0.0024, w, gold if a == 0 else gray, 37, 4
        )
    for i in range(17):
        a = rand(0.101, 0.94)
        stud(
            edge(a, rng.random()) + n * 0.011,
            rand(0.001, 0.004),
            w,
            rim if i % 3 else green,
        )
    arc([p, q + n * 0.039, Z * 0.009 + q, q - n * 0.041, p], 0.008, w, pale, 23)
    ring(q + Z * 0.063, Z, 0.014, w, wood, 0.008, 12)
    line(lambda t: p.lerp(p - n * 0.125, t), 0.009, hip, pale, 11)
# Hollow through both mouths. The interior is a separate dark surface
# with radius slightly smaller than the cast bronze shell.
w = group("Case")
axis = V((1, 0.014, -0.216)).normalized()
up = axis.cross(Y)


def wall(t, v, inside=False):
    a = tau * v
    r = 0.062 + 0.011 * cos(pi * 2 * t) + 0.006 * cos(pi * 4 * t) - inside * 0.011
    return case + axis * ((t - 0.5) * 0.367) + r * (up * sin(a) + Y * cos(a))


for k in (0, 1):
    grid(36, 29, lambda t, v: (wall(t, v, k), w, (t, v)), soot if k else green, k == 1)
    grid(5, 29, lambda t, v: (wall(k, v, t), w, (t, v)), gold, k == 0)
for t in (0, 0.047, 0.142, 0.208, 0.821, 0.884, 0.953, 1):
    line(lambda v: wall(t, v), 0.0056, w, rim if t in (0, 1) else wood, 27, 7)
for j in range(6):
    line(
        lambda t: wall(0.194 + t * 0.641, j / 6 + 0.049 * sin(t * 11)),
        0.0031,
        w,
        gold,
        29,
        6,
    )
for t in (0.219, 0.842):
    p = case + axis * ((t - 0.5) * 0.367)
    ring(p, axis, 0.073, w, leather, 0.011)
    arc(
        [p + F * 0.074, p + Z * 0.093, p + Z * 0.176 + Y * 0.164], 0.012, w, leather, 16
    )
    ring(p + Z * 0.108, Y, 0.023, w, gold, 0.006)
for j in range(2):
    w = group("Stream")

    def fly(t, v):
        return case + V(
            (
                0.037 * j - 0.081 + 0.049 * sin(t * 5) + 0.043 * v,
                -0.081 - 0.012 * cos(13 * t + 2 * v),
                -0.383 * t + 0.051 * j * t + 0.033 * v,
            )
        )

    grid(21, 9, lambda t, v: (fly(t, v), w, (v, t)), red)
    line(lambda t: fly(t, 0.101), 0.0016, w, rim, 19, 4)


def sleeve(a, b, r0, r1, w, m):
    u, v = axes(b - a)

    def at(t, q):
        r = (
            r0 * (1 - t)
            + r1 * t
            + 0.006 * sin(31 * t + q * tau * 2)
            + 0.006 * cos(17 * t - 4 * q * tau)
        )
        return a.lerp(b, t) + r * (u * cos(q * tau) + v * sin(q * tau))

    grid(28, 19, lambda t, q: (at(t, q), w, (q, t)), m)
    stud(a, r0, w, m, 16)
    line(lambda q: at(0.946, q), 0.007, w, gray, 25, 6)
    return at


for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    pants = sleeve(a, k, 0.123, 0.119, w, wool if s == 1 else cloth)
    for j in range(3):
        line(
            lambda v: pants(0.768 + j * 0.101 + 0.038 * sin(tau * v + 2.2 * j), v),
            0.016,
            w,
            wool,
            27,
            7,
        )
    line(lambda t: pants(t, 0.201), 0.0043, w, leather, 27)
    w = group(f"Shin.{s}")
    leg = sleeve(k, h, 0.093, 0.056, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.083 + 0.071 * j), h - k, 0.094 - 0.004 * j, w, wood, 0.014, 19)
    for j in range(6):
        p = k.lerp(h, 0.391 + 0.086 * j) + F * (0.089 - 0.004 * j)
        for i in sides:
            c = p + i * X * 0.022
            stud(c, 0.007, w, gold)
            arc(
                [c, p + F * 0.007 - Z * 0.018, p - X * i * 0.022 - Z * 0.033],
                0.0038,
                w,
                leather,
                7,
                5,
            )
    w = group(f"Foot.{s}")
    ahead = (F + 0.231 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.089, 0.001, 0.061, 0.001),
                (-0.081, 0.063, 0.10, 0.089),
                (0.006, 0.071, 0.111, 0.114),
                (0.089, 0.068, 0.081, 0.071),
                (0.172, 0.073, 0.059, 0.057),
                (0.221, 0.076, 0.051, 0.048),
                (0.264, 0.057, 0.049, 0.046),
                (0.273, 0.001, 0.039, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00021, z + r * sin(v * tau)) - 0.166)
        )

    grid(26, 23, lambda t, v: (boot(t, v), w, (v, t)), soot)
    for j in range(2):
        line(lambda v: boot(0.576 + j * 0.031, 0.5 * v), 0.005, w, leather, 16)
    for i in (0, 0.5):
        line(lambda t: boot(0.149 + 0.702 * t, i), 0.0037, w, wood, 23)

    def sole(v):
        return (
            h
            + ahead * (0.091 + 0.179 * cos(v * tau))
            + right * 0.082 * sin(v * tau)
            - Z * 0.159
        )

    grid(5, 31, lambda t, v: (sole(v) + Z * 0.022 * t, w, (v, t)), wood)
    oval(
        h + ahead * 0.091 - Z * 0.15,
        ahead * 0.179,
        right * 0.082,
        Z * 0.015,
        soot,
        w,
        29,
        8,
    )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    top = sleeve(a, k, 0.099, 0.106, w, wool)
    line(lambda v: top(0.901, v), 0.014, w, leather, 29)
    w = group(f"Forearm.{s}")
    fn = sleeve(k, h, 0.086, 0.044, w, cloth)
    for j in range(7):
        line(
            lambda v: fn(0.183 + 0.114 * j + 0.024 * cos(v * tau + j * 1.3), v),
            0.013,
            w,
            wood if j % 2 else leather,
            26,
            7,
        )
    w = group(f"Hand.{s}")
    c = h - Z * 0.049
    oval(c, X * 0.033, Y * 0.051, Z * 0.069, soot, w, 18, 11)
    arc(
        [
            c + F * 0.026,
            c + F * 0.057 - Z * 0.018,
            c + F * 0.071 - X * s * 0.021 - Z * 0.061,
        ],
        0.016,
        w,
        skin,
        12,
        9,
    )
    f = group(f"Grip.{s}")
    for i in range(4):
        p = c + Y * (0.023 * i - 0.033)
        a1 = p - Z * 0.056
        a2 = a1 - Z * (0.057 + 0.014 * sin(i * 1.191)) - X * s * 0.023
        line(lambda t: p.lerp(a1, t), 0.014, w, soot, 7, 9)
        arc([a1, a1 - Z * 0.044, a2], lambda t: 0.012 - 0.003 * t, f, skin, 11, 9)
        stud(a2, 0.009, f, skin, 8)
        oval(
            a2 + X * s * 0.009 + Z * 0.004,
            X * 0.002,
            Y * 0.005,
            Z * 0.007,
            rose,
            f,
            9,
            5,
        )
    w = group(f"Net.{s}")
    a, k, h = arms[s]
    if s < 0:
        # Each diamond remains open, with separate knotted intersections.
        def net(t, v):
            d = pi * (v - 0.5)
            return a.lerp(k, t) + V(
                (-0.136 * cos(d), 0.141 * sin(d), 0.074 - 0.137 * t - 0.051 * cos(d))
            )

        for j in range(12):
            for i in range(7):
                if (i + j) % 2:
                    continue
                p = net(j / 12, i / 6)
                stud(p, 0.007, w, leather, 6)
                for u in sides:
                    if 0 <= i + u <= 6:
                        q = net((j + 1) / 12, (i + u) / 6)
                        line(lambda t: p.lerp(q, t), 0.0043, w, pale, 6, 5)
        for i in range(7):
            p = net(1, i / 6)
            arc([p, p - X * 0.014, p - Z * 0.051], 0.0049, w, pale, 9, 5)
    else:
        # Three spiny listening vanes curve from breast to back on the right.
        for i in range(3):
            p = a.lerp(k, i * 0.366) + s * X * 0.089 + Z * 0.071

            def vane(t, v):
                q = -1.709 + 3.42 * v
                r = 0.071 + 0.061 * t + 0.027 * sin(t * pi) + 0.009 * cos(16 * q) * t**5
                return p + V(
                    (
                        r * cos(q),
                        (0.103 + 0.083 * t) * sin(q),
                        -0.118 * t - 0.028 * sin(q) ** 2,
                    )
                )

            grid(21, 39, lambda t, v: (vane(t, v), w, (v, t)), shell)
            for t in (0.01, 1):
                line(lambda v: vane(t, v), 0.0053, w, rim, 46, 5)
            for j in range(13):
                v = (j + 0.5) / 13
                line(lambda t: vane(t, v), 0.0027, w, leather if j % 2 else gold, 16, 5)
                stud(vane(0.913, v), 0.006, w, pearl if j % 2 else green)
            for v in (0, 1):
                loop(vane(0.347, v), X * 0.014, Z * 0.019, 0.004, w, gold, 12, 5)
mesh.finish("The echo below the bell floor")


def pose(name, t, p, key, beat):
    def wake(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    catch = wake(2, 16, 21, 36)
    listen = wake(11, 27, 32, 44)
    sound = wake(26, 43, 49, 66)
    surge = wake(37, 48, 48, 61)
    loose = wake(48, 63, 68, 86)
    struck = beat("Hit", 0.023, 0.179, 0.243, 0.611)
    brace = beat("Hit", 0.241, 0.553, 0.664, 0.931)
    breathe = beat("Victory", 0.034, 0.237, 0.301, 0.518)
    rise = beat("Victory", 0.289, 0.574, 0.738, 0.961)
    sink = beat("Yield", 0.054, 0.578)
    bow = beat("Yield", 0.357, 0.952)
    off = V(
        (
            0.016 * sin(p)
            + 0.051 * walk * cos(p)
            - 0.079 * catch
            + 0.073 * listen
            - 0.049 * sound
            + 0.084 * loose
            + 0.104 * struck
            - 0.078 * brace
            - 0.075 * breathe
            + 0.066 * rise
            - 0.098 * bow,
            0.008 * sin(p)
            + 0.092 * catch
            - 0.207 * sound
            + 0.047 * loose
            + 0.117 * struck
            - 0.074 * brace
            - 0.082 * breathe
            + 0.073 * rise
            + 0.07 * bow,
            -0.039
            - 0.021 * cos(p)
            - 0.078 * walk
            - 0.031 * walk * cos(2 * p)
            - 0.137 * catch
            + 0.027 * listen
            - 0.107 * sound
            - 0.046 * loose
            - 0.086 * struck
            - 0.126 * brace
            - 0.126 * breathe
            + 0.022 * rise
            - 0.229 * sink
            - 0.107 * bow,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s == 1) * pi
        goal = h + walk * (0.218 * F * cos(phase) + 0.122 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, F + X * 0.327 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.058
                    + 0.032 * cos(phase)
                    + 0.117 * walk
                    + 0.136 * catch
                    + 0.162 * sound
                    + 0.162 * struck
                    + 0.088 * rise
                    + 0.329 * sink
                ),
            )
            @ Q(
                X,
                0.049 * sin(phase)
                - 0.216 * walk * cos(phase)
                - 0.118 * catch
                + 0.139 * sound
                - 0.174 * struck
                + 0.086 * breathe
                - 0.206 * bow,
            ),
        )
        key(
            f"Wet hair.{s}",
            Q(
                X,
                0.031 * cos(p + s)
                + 0.091 * walk
                - 0.14 * listen
                + 0.193 * sound
                - 0.212 * struck
                + 0.169 * breathe
                - 0.17 * rise
                + 0.27 * bow,
            ),
        )
    for j in range(7):
        key(
            f"Slate.{j}",
            Q(
                X,
                0.037 * sin(p + j * 0.71)
                - 0.122 * walk * cos(p + j)
                - 0.117 * catch
                + 0.173 * sound
                - 0.139 * loose
                - 0.164 * struck
                + 0.179 * brace
                - 0.186 * rise
                - 0.307 * sink,
            )
            @ Q(
                Y,
                0.067 * cos(p + j * 0.33)
                + 0.069 * walk
                + 0.081 * listen
                - 0.092 * sound
                + 0.128 * struck
                + 0.153 * breathe
                - 0.137 * bow,
            ),
        )
    key(
        "Case",
        Q(
            Y,
            0.041 * cos(p)
            + 0.114 * walk * cos(p)
            + 0.147 * catch
            - 0.11 * sound
            + 0.171 * loose
            - 0.163 * struck
            + 0.171 * rise
            + 0.237 * bow,
        )
        @ Q(
            Z,
            0.027 * sin(p)
            + 0.132 * walk
            - 0.193 * catch
            + 0.167 * sound
            - 0.174 * struck
            + 0.165 * breathe
            - 0.256 * bow,
        ),
        F * (0.039 * walk + 0.056 * catch + 0.072 * struck + 0.137 * sink)
        + Z * 0.117 * sink,
    )
    key(
        "Stream",
        Q(
            X,
            0.082 * sin(2 * p)
            + 0.243 * walk
            - 0.237 * catch
            + 0.201 * sound
            - 0.297 * loose
            - 0.297 * struck
            + 0.207 * breathe
            - 0.372 * sink,
        )
        @ Q(
            Y,
            0.034 * cos(p)
            - 0.193 * walk
            + 0.219 * listen
            - 0.196 * sound
            + 0.221 * struck
            - 0.238 * rise
            + 0.217 * bow,
        ),
    )
    bend = Q(
        Z,
        0.062 * sin(p)
        + 0.163 * walk * cos(p)
        - 0.31 * catch
        + 0.497 * listen
        - 0.267 * sound
        + 0.247 * loose
        - 0.511 * struck
        + 0.344 * brace
        + 0.279 * breathe
        - 0.362 * rise
        + 0.327 * bow,
    ) @ Q(
        X,
        0.039 * cos(p)
        + 0.101 * walk
        + 0.241 * catch
        - 0.198 * listen
        + 0.181 * sound
        - 0.157 * loose
        - 0.303 * struck
        + 0.411 * brace
        + 0.303 * breathe
        - 0.168 * rise
        + 0.497 * bow,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.106
            + 0.173 * sin(p)
            - 0.139 * walk * cos(p)
            + 0.526 * catch
            - 0.171 * listen
            + 0.263 * sound
            - 0.327 * loose
            + 0.613 * struck
            - 0.414 * brace
            - 0.382 * breathe
            + 0.754 * rise
            - 0.33 * sink,
        )
        @ Q(
            X,
            -0.099
            + 0.048 * sin(p)
            - 0.082 * walk
            + 0.262 * catch
            - 0.129 * listen
            + 0.139 * sound
            - 0.177 * loose
            + 0.226 * struck
            + 0.157 * brace
            + 0.352 * breathe
            - 0.262 * rise
            + 0.379 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        tuck = listen if s < 0 else catch
        signal = breathe if s < 0 else rise
        upper = Q(
            Y,
            -s
            * (
                0.073
                + 0.043 * sin(p + s)
                + 0.047 * walk
                + 0.223 * catch
                + 0.318 * sound
                + 0.68 * loose
                + 0.427 * struck
                + 0.306 * signal
                + 0.197 * bow
            ),
        ) @ Q(
            X,
            0.057 * cos(p + s)
            - 0.439 * s * walk * cos(p)
            - 0.694 * tuck
            - 0.972 * sound
            - 0.114 * loose
            + 0.217 * struck
            - 0.378 * brace
            - 0.746 * signal
            - 0.23 * bow,
        )
        fore = Q(
            Z,
            -s
            * (
                0.063
                + 0.057 * cos(p)
                + 0.084 * walk
                + 1.038 * tuck
                + 0.153 * sound
                - 0.213 * loose
                + 0.347 * struck
                + 0.531 * brace
                + 0.39 * signal
                + 0.117 * sink
            ),
        ) @ Q(
            X,
            -0.127
            + 0.067 * sin(p)
            - 0.063 * walk
            - 0.976 * tuck
            - 0.451 * sound
            - 0.387 * loose
            - 0.303 * struck
            - 0.746 * brace
            - 0.827 * signal
            - 0.251 * bow,
        )
        key(f"Arm.{s}", upper)
        key(f"Forearm.{s}", fore)
        key(
            f"Net.{s}",
            Q(
                Y,
                -s
                * (
                    0.027 * sin(2 * p + s)
                    + 0.048 * walk
                    + 0.061 * listen
                    + 0.069 * sound
                    - 0.062 * struck
                    + 0.06 * signal
                    + 0.082 * bow
                ),
            ),
        )
        key(
            f"Hand.{s}",
            Q(
                Y,
                s
                * (
                    0.157 * sin(p)
                    + 0.271 * walk
                    - 0.466 * tuck
                    + 0.817 * sound
                    - 0.391 * loose
                    + 0.416 * struck
                    - 0.391 * signal
                    + 0.287 * bow
                ),
            ),
        )
        key(
            f"Grip.{s}",
            Q(
                Y,
                s
                * (
                    0.183
                    + 0.116 * cos(p + s)
                    + 0.328 * walk
                    + 0.997 * tuck
                    - 0.251 * sound
                    + 0.287 * loose
                    + 0.667 * struck
                    + 0.442 * brace
                    + 0.76 * signal
                    - 0.154 * sink
                ),
            ),
        )
    bell = Q(
        X,
        0.062 * sin(p)
        + 0.166 * walk
        - 0.231 * catch
        - 0.217 * sound
        + 0.242 * loose
        + 0.267 * struck
        + 0.182 * breathe
        - 0.236 * rise
        - 0.399 * bow,
    )
    key("Bell", bell)
    origin = off + chest + bend @ (chime - chest)
    world = bend @ bell
    target = V((0, -2.179, 1.367))
    rot = world.inverted().slerp(Q(), 1 - surge)
    key("Echo", rot, world.inverted() @ ((target - origin) * surge))
    for j in range(9):
        a = tau * (j + 0.43) / 9
        key(
            f"Foam.{j}",
            Q(
                Y,
                sin(p * 2 + j) * 0.108
                + 0.191 * walk
                + 0.23 * catch
                + 0.311 * sound
                - 0.263 * struck
                - 0.19 * rise
                + 0.267 * bow,
            ),
            V((cos(a), 0, sin(a))) * (0.251 * surge),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
