"""Mora Quay. Forty dry places.
Blender 4.3.2 -- moraquay.py -- mora_quay_dry_berth_steward/model.glb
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
rng = random.Random(36119)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Mora Quay", bpy.data.armatures.new("One berth for one soul")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.673))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.117 * s, 0.007, 0.997))
    k = V((0.167 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.212 * s, 0.009, 1.518))
    k = V((0.32 * s, -0.013, 1.221))
    h = V((0.441 * s, -0.099, 0.971))
    if s == -1:
        h = V((-0.429, -0.243, 1.013))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.099 * Z, f"Forearm.{s}")

    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
    joint(f"Curl.{s}", head + Z * 0.146 + X * 0.101 * s, head + X * 0.126 * s, "Head")
joint("Fingers", arms[1][-1] - Z * 0.104, arms[1][-1] - Z * 0.176, "Hand.1")
grip = V((-0.436, -0.304, 1.001))
hook = grip + V((0.121, 0, 0.891))
joint("Crook", grip, grip + Z * 0.531, "Hand.-1")
joint("Bell", hook, hook - Z * 0.129, "Crook")
joint("Bead", hook - Z * 0.041, hook - Z * 0.131, "Bell")
for j in range(4):
    a = V((-0.164 + 0.102 * j, -0.227 + 0.021 * cos(j * 1.7), 1.171))
    joint(f"Berth.{j}", a, a - Z * 0.247, "Root")
joint("Coil", V((-0.216, -0.086, 1.146)), V((-0.309, -0.127, 0.767)), "Root")
joint("Book", V((0.203, -0.131, 1.183)), V((0.302, -0.183, 0.931)), "Root")
joint("Token", V((0.049, -0.216, 1.457)), V((0.051, -0.233, 1.301)), "Chest")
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
            if label == "Sun lines":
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
    "Sun lines", (0.323, 0.196, 0.124), rough=0.636, cloth="linen"
)
shade = surface("Crow shade", (0.146, 0.061, 0.037))
rose = surface("Stone rose", (0.267, 0.101, 0.077))
crease = surface("Crease", (0.066, 0.026, 0.017))
black = surface("Lashes", (0.011, 0.007, 0.004))
white = surface("Sclera", (0.383, 0.313, 0.263))
iris = surface("Soundings", (0.07, 0.033, 0.017))
glint = surface("Window", (0.953, 0.879, 0.793), light=0.415)
hair = surface("Salt and pepper", (0.072, 0.051, 0.032), 0.071, 0.487)
silver = surface("Silver hair", (0.274, 0.242, 0.221), 0.033, 0.526)
ash = surface("Peat", (0.049, 0.026, 0.014), 0.117, 0.571)
gold = surface("Aged brass", (0.37, 0.236, 0.118), 0.73, 0.388)
rim = surface("Bell polish", (0.558, 0.433, 0.287), 0.761, 0.372)
soot = surface("Stand ash", (0.043, 0.026, 0.017), 0.164, 0.466, cloth="iron")
wood = surface("Alder", (0.086, 0.046, 0.026), 0.126, 0.521, cloth="linen")
leather = surface("Road dust", (0.133, 0.094, 0.066), 0.094, 0.66, cloth="iron")
gray = surface("Turned cuff", (0.288, 0.245, 0.212), 0.093, 0.757, cloth="linen")
cloth = surface("Patch cloth", (0.133, 0.109, 0.078), 0.067, 0.741, cloth="linen")
pale = surface("Fretwork", (0.443, 0.37, 0.279), 0.072, 0.61, cloth="linen")
wool = surface("Treated sail", (0.083, 0.077, 0.049), 0.081, 0.783, cloth="linen")
silk = surface("Channel silt", (0.026, 0.022, 0.019), 0.128, 0.59, cloth="linen")
red = surface("Oxblood", (0.104, 0.034, 0.021), 0.284, 0.293)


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


slate = surface("Lead gray", (0.113, 0.113, 0.121), 0.28, 0.478, cloth="iron")
shell = surface("Spiny shell", (0.36, 0.154, 0.081), 0.294, 0.423, cloth="iron")
pearl = surface("Nacre", (0.453, 0.409, 0.348), 0.37, 0.333)
green = surface("Verdigris", (0.067, 0.142, 0.123), 0.442, 0.461, cloth="iron")
foam = surface("Undertow", (0.184, 0.619, 0.681), 0.22, 0.29, 0.821)
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.033, 0.001, 0.001, 0.095),
        (-0.029, 0.041, 0.031, 0.071),
        (-0.017, 0.064, 0.061, 0.041),
        (0.011, 0.073, 0.084, 0.022),
        (0.049, 0.082, 0.106, 0.004),
        (0.094, 0.103, 0.121, -0.006),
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
        0.018 * g(x, 0, 0.027) * g(z, -0.019, 0.013)
        + 0.014 * g(a, 0.01, 0.026) * g(z, 0.022, 0.026)
        + 0.014 * g(a, 0.071, 0.025) * g(z, 0.084, 0.018)
        - 0.013 * g(a, 0.066, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.013 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.027 * g(x, 0, 0.013) * g(z, 0.099, 0.044)
        + 0.029 * g(x, 0, 0.017) * g(z, 0.071, 0.013)
        + 0.018 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.004 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
        - 0.0036
        * g(z, 0.088 + 0.017 * ((a - 0.039) / 0.027) ** 2, 0.005)
        * g(a, 0.039, 0.027)
        - 0.005 * g(a, 0.026 + 0.463 * (0.058 - z), 0.0041) * g(z, 0.027, 0.032)
        - 0.002 * g(z, 0.172 + 0.006 * cos(61 * x), 0.003) * g(x, 0, 0.064)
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
    lambda t, v: (skull(-0.033 + 0.292 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.112 + 0.00084 * width + 0.0032 * t + 0.0061 * v * width**0.77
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
        y = 0.146 + sin(tau * u) * r * v / 0.0061
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0097, 0.00063), (black, 0.0059, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.127 + 0.011 * sin(t * pi * 0.94) + 0.0051 * t,
            0.0027,
        )

    line(brow, lambda t: 0.0041 * sin(0.16 + 2.98 * t) ** 0.65, face, hair, 21, 7)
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
    for j in range(3):

        def furrow(t):
            return skin_at(
                s * (0.018 + 0.052 * t),
                0.092 + 0.006 * t + 0.011 * (t - 0.38) ** 2 - 0.0037 * j,
                0.00037,
            )

        line(furrow, lambda t: 0.00061 * sin(t * pi), face, shade, 17, 5)
    for j in range(4):
        line(
            lambda t: skin_at(
                s * (0.061 + 0.024 * t),
                0.117 - 0.005 * j + (0.007 - 0.003 * j) * t,
                0.00041,
            ),
            lambda t: 0.00059 * sin(t * pi),
            face,
            shade,
            12,
            5,
        )
    for i in range(11):
        p = skin_at(s * rand(0.031, 0.079), rand(0.057, 0.079), 0.00039)
        stud(p, rand(0.00047, 0.00123), face, shade)


def lips(t):
    return skin_at(
        0.072 * (t - 0.5),
        0.023 + 0.0014 * cos(9 * t) - 0.0053 * (2 * t - 1) ** 2,
        0.0029,
    )


for s in sides:
    grid(
        23,
        8,
        lambda t, v: (
            lips(t)
            + Z * s * v * (0.006 if s == 1 else 0.009) * sin(t * pi) ** 0.72
            + F * (0.0027 * sin(v * pi) - 0.003 * v),
            face,
            (t, v),
        ),
        rose,
        s == 1,
    )
line(lips, lambda t: 0.0014 * sin(pi * t) ** 0.66, face, crease, 19, 5)


def cap(t, a):
    z0 = 0.031 + 0.182 * g(abs(a), 0, 1.293) + 0.005 * sin(5 * a)
    z = z0 + (0.259 - z0) * t
    q = 0.008 + 0.002 * cos(32 * a - 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.009 + 0.003 * sin(t * pi)))


grid(39, 121, lambda t, v: (cap(t, (v - 0.5) * tau), face, (v, t)), hair)
for j in range(119):
    a = (j + rng.random()) / 119 * tau - pi
    flow = (1 if a >= 0 else -1) * rand(0.616, 1.167)

    def lock(t):
        b = a + flow * t
        return cap(0.173 * sin(t * pi) + 0.397 * t, b) + V(
            (sin(b), -cos(b), 0.47)
        ) * 0.005 * sin(t * pi)

    line(
        lock,
        lambda t: 0.0024 * sin(pi * t) ** 0.704 + 0.0001,
        face,
        rng.choice([ash, hair, silver]),
        16,
        5,
    )
for j in range(41):
    t = j / 41
    a = 0.062 + 0.711 * t
    arc(
        [
            cap(0.16, a),
            cap(0.64, a + 0.51) + Z * 0.008,
            cap(0.347, a + 1.131) + X * 0.006,
            cap(0.016, a + 1.332) + Y * 0.029,
        ],
        lambda u: 0.0036 * sin(0.076 + 3.061 * u) ** 0.741,
        face,
        rng.choice([ash, hair, silver]),
        14,
        6,
    )
bun = head + V((-0.092, 0.088, 0.202))
w = group("Head")
oval(bun, X * 0.076, Y * 0.073, Z * 0.074, hair, w, 28, 17)
for j in range(34):
    a = j * tau / 34
    line(
        lambda t: bun
        + V(
            (
                0.076 * sin(a + 3 * t) * sin(t * pi),
                0.077 * cos(a + 3 * t) * sin(t * pi),
                -0.073 * cos(t * pi),
            )
        ),
        lambda t: 0.005 * sin(t * pi) ** 0.65,
        w,
        ash if j % 2 else silver,
        15,
        5,
    )
arc(
    [
        cap(0.026, -0.479),
        head + V((-0.093, -0.052, 0.234)),
        bun + V((-0.017, -0.045, 0.051)),
        bun + V((-0.079, -0.012, 0.018)),
    ],
    0.013,
    w,
    wood,
    27,
)
for j in range(19):
    p = path(
        [
            cap(0.026, -0.479),
            head + V((-0.093, -0.052, 0.234)),
            bun + V((-0.017, -0.045, 0.051)),
            bun + V((-0.079, -0.012, 0.018)),
        ],
        j / 18,
    )
    oval(p, X * 0.016, Y * 0.011, Z * 0.011, gold if j % 4 == 0 else ash, w, 9, 6)
oval(bun + V((-0.073, -0.023, 0.014)), X * 0.018, Y * 0.019, Z * 0.021, gold, w, 11, 8)
# Fine escaped curls break across the temples and travel toward the nape.
for s in sides:
    for j in range(17):
        d = (j - 8) * 0.0011
        arc(
            [
                cap(0.17, s * (0.487 + j * 0.021)),
                head + V((s * (0.089 + d), -0.097, 0.194 + d)),
                head + V((s * (0.109 + d), -0.054, 0.143 + d)),
                head + V((s * (0.094 + d), -0.045, 0.099 + d)),
                head + V((s * (0.101 + d), -0.049, 0.057 + d)),
                head + V((s * (0.097 + d), -0.028, -0.011 + d * 3)),
            ],
            lambda t: 0.0024 * (1 - 0.937 * t),
            group(f"Curl.{s}"),
            [silver, hair, silver, hair][j % 4],
            27,
            5,
        )
for j in range(3):
    line(
        lambda t: skin_at(
            0.124 * (t - 0.5), 0.162 + 0.01 * j + 0.002 * cos(11 * t), 0.00031
        ),
        lambda t: 0.00063 * sin(t * pi),
        face,
        shade,
        27,
        5,
    )
for j in range(36):
    s = (-1) ** j
    a = head + V((s * 0.084, 0.04, 0.147))
    arc(
        [
            a,
            a + V((s * 0.036, -0.019, 0.021)),
            a + V((s * 0.057, 0.023, -0.042)),
            a + V((s * 0.039, 0.024, -0.107)),
            a + V((s * 0.067, 0.038, -0.154 - 0.041 * sin(j))),
        ],
        lambda t: 0.0027 * (1 - 0.96 * t),
        group(f"Curl.{s}"),
        silver if j % 4 == 0 else hair,
        18,
        5,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.027 * t, 1.492 + 0.224 * t)),
    lambda t: 0.083 - 0.021 * sin(pi * t),
    body,
    skin,
    17,
    19,
)


def coat(t, v, s):
    z, x, y, g = profile(
        [
            (0.411, 0.369, 0.364, 0.316),
            (0.721, 0.342, 0.334, 0.297),
            (1.049, 0.236, 0.236, 0.116),
            (1.204, 0.183, 0.171, 0.024),
            (1.398, 0.239, 0.181, 0.014),
            (1.514, 0.222, 0.121, 0.003),
            (1.593, 0.104, 0.088, 0.004),
        ],
        t,
    )
    a = g + (pi + 0.032 - g) * v
    r = 0.009 * sin(11 * a + 3 * t) + 0.006 * cos(7 * a - 6 * t)
    return V(
        (
            s * (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.021 * cos(6 * a) * max(0, 1 - t * 3),
        )
    )


for s in sides:

    def dress(t):
        if t < 0.481:
            return mix(f"Coat.{s}", "Root", ease((t - 0.221) / 0.26))
        return mix("Root", "Chest", ease((t - 0.481) / 0.198))

    grid(49, 45, lambda t, v: (coat(t, v, s), dress(t), (v, t)), wool, s < 0)
    for v in (0.006, 0.384, 0.711, 0.948):
        line(lambda t: coat(t, v, s), 0.004, dress, cloth, 49, 5)
    for j in range(31):
        line(
            lambda t: coat(0.01, (j + 0.61 * t) / 31, s),
            0.0019,
            dress(0.01),
            pale,
            6,
            4,
        )
    for i in range(4):
        a = 0.058 + 0.22 * i
        b = 0.034 + 0.11 * ((i + s) % 2)

        def patch(t, v):
            r = b + 0.107 * t + 0.019 * v
            q = coat(r, a + 0.096 * v - 0.019 * t, s)
            return q + V((q.x, q.y, 0)).normalized() * 0.007, dress(r)

        grid(
            11,
            9,
            lambda t, v: (*patch(t, v), (v, t)),
            [cloth, red, slate, leather][(i + s) % 4],
            s < 0,
        )
        for j in range(9):
            for k in (0, 1):
                line(
                    lambda t: patch((j + t * 0.54) / 9, k)[0],
                    0.0019,
                    patch(j / 9, k)[1],
                    pale,
                    5,
                    4,
                )

    def mantle(t, v):
        a = 0.197 + t * 3.091
        r = 0.136 + 0.21 * v + 0.014 * sin(8 * a + v)
        return V(
            (
                s * r * sin(a),
                -0.014 - 0.81 * r * cos(a),
                1.608 - 0.201 * v + 0.059 * sin(a) - 0.017 * sin(6 * a + v),
            )
        )

    grid(37, 14, lambda t, v: (mantle(t, v), body, (t, v)), wool, s < 0)
    for v in (0.031, 0.126, 0.941):
        line(lambda t: mantle(t, v), 0.0047, body, leather, 31, 6)
    stud(mantle(0.126, 0.894), 0.018, body, gold)
    for i in range(2):

        def strap(t):
            return path(
                [
                    V((-0.171 * s, -0.147, 1.192)),
                    V((0.013 * s, -0.221, 1.419)),
                    V((0.167 * s, -0.15, 1.568)),
                    V((0.181 * s, 0.037, 1.609)),
                    V((0.144 * s, 0.142, 1.438)),
                    V((-0.111 * s, 0.177, 1.178)),
                ],
                t,
            )

        grid(
            28,
            7,
            lambda t, v: (
                strap(t) + X * (v - 0.5) * 0.058 + Z * 0.02 * v - ((Y * 0.004 * i)),
                body,
                (v, t),
            ),
            leather,
        )
for j in range(5):
    line(
        lambda t: V(
            (
                (0.143 + 0.012 * j) * sin(t * tau),
                -0.029 - (0.104 + 0.012 * j) * cos(t * tau),
                1.631 - 0.018 * j - 0.047 * cos(t * tau) + 0.022 * sin(t * tau + 2 * j),
            )
        ),
        0.023,
        body,
        red if j % 2 else wood,
        32,
        8,
    )
c = V((0.049, -0.216, 1.457))
w = group("Token")
loop(c, X * 0.021, Z * 0.022, 0.005, w, gold)
line(lambda t: c - Z * (0.026 + 0.096 * t), lambda t: 0.012 + 0.009 * t, w, rim, 13, 11)
ring(c - Z * 0.116, Z, 0.021, w, gold, 0.004)
for j in range(3):
    loop(V((0, 0.0, 1.137 + 0.031 * j)), X * 0.226, Y * 0.209, 0.023, hip, wood)
loop(V((-0.034, -0.231, 1.166)), X * 0.039, Z * 0.029, 0.006, hip, gold)
# One boat face per crew, two rows of five marks apiece.
for j in range(4):
    a = V((-0.164 + 0.102 * j, -0.227 + 0.021 * cos(j * 1.7), 1.171))
    w = group(f"Berth.{j}")
    p = a + F * 0.084 - Z * 0.161
    arc([a + Y * 0.074, a, p + Z * 0.082], 0.007, w, wood)
    loop(p + Z * 0.114, X * 0.018, Z * 0.019, 0.004, w, gold)

    def faceplate(t, v):
        h, x = profile(
            [(-0.113, 0.001), (-0.074, 0.041), (0.059, 0.042), (0.101, 0.009)], t
        )
        return p + V((x * cos(v * tau), 0.012 * sin(v * tau), h))

    grid(19, 12, lambda t, v: (faceplate(t, v), w, (v, t)), pale)
    for v in (0, 0.5):
        line(lambda t: faceplate(t, v), 0.004, w, leather, 17, 5)
    for i in range(2):
        for k in range(5):
            c = p + F * 0.013 + X * (0.011 * k - 0.022) + Z * (0.046 - 0.049 * i)
            d = X * 0.027 + Z * 0.014 if k == 4 else Z * 0.017
            if k == 4:
                c -= X * 0.028
            line(lambda t: c + d * (2 * t - 1), 0.0027, w, soot, 6, 5)
    line(
        lambda t: p
        + F * 0.014
        + X * (0.064 * t - 0.032)
        + Z * (-0.056 + 0.006 * sin(12 * t)),
        0.007,
        w,
        green,
        15,
        6,
    )
w = group("Coil")
for j in range(5):
    c = V((-0.31 - j * 0.009, -0.112, 0.903 - 0.021 * j))
    loop(c, (X + Y) * 0.069, Z * 0.201, 0.012, w, leather if j % 2 else pale, 29, 7)
line(lambda t: V((-0.246 - 0.073 * t, -0.09, 1.181 - 0.123 * t)), 0.014, w, wood)
w = group("Book")
p = V((0.297, -0.219, 1.107))


def volume(p, u, v, d, m):
    for s in sides:

        def at(t, q):
            a = tau * q
            r = 1 / (cos(a) ** 10 + sin(a) ** 10) ** 0.1
            return p + t * r * (u * cos(a) + v * sin(a)) + d * s

        grid(4, 33, lambda t, q: (at(t, q), w, (q, t)), m, s == 1)
    grid(8, 33, lambda t, q: (at(1, q) - d * 2 * t, w, (q, t)), leather)


volume(p, X * 0.069 + Z * 0.017, Z * 0.169 - X * 0.041, Y * 0.037, pale)
volume(p + F * 0.043, X * 0.074 + Z * 0.017, Z * 0.171 - X * 0.041, Y * 0.011, wood)
volume(
    p + F * 0.064 + Z * 0.051,
    X * 0.077 + Z * 0.017,
    Z * 0.023 - X * 0.005,
    Y * 0.008,
    leather,
)
volume(p + F * 0.069 - Z * 0.139, X * 0.086, Z * 0.097, Y * 0.047, leather)
volume(p + F * 0.119 - Z * 0.106, X * 0.083, Z * 0.052, Y * 0.013, wood)
loop(p + F * 0.139 - Z * 0.151, X * 0.022, Z * 0.016, 0.005, w, gold)
for s in sides:
    arc(
        [p + X * s * 0.064, p + X * s * 0.042 + Z * 0.081, V((0.211, -0.07, 1.159))],
        0.011,
        w,
        wood,
    )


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
    fn = sleeve(k, h, 0.081, 0.042, w, skin)
    for j in range(4):
        line(
            lambda v: fn(0.064 + 0.071 * j + 0.024 * cos(v * tau + j * 1.3), v),
            0.013,
            w,
            wood if j % 2 else leather,
            26,
            7,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        line(lambda t: h.lerp(grip, t), 0.046, w, skin, 8, 12)
        oval(grip + Y * 0.029, X * 0.046, Y * 0.034, Z * 0.059, skin, w, 17, 11)
        for i in range(4):
            c = grip + Z * (0.037 - 0.024 * i)
            arc(
                [
                    c + Y * 0.021 - X * 0.032,
                    c - X * 0.044 - Y * 0.017,
                    c - X * 0.021 - Y * 0.043,
                    c + X * 0.017 - Y * 0.031,
                ],
                0.013,
                w,
                skin,
                13,
                9,
            )
            stud(c + X * 0.017 - Y * 0.031, 0.012, w, skin, 9)
        arc(
            [
                grip + Y * 0.039 + X * 0.024,
                grip + X * 0.043 + Z * 0.03,
                grip + X * 0.027 - Y * 0.031 + Z * 0.019,
            ],
            0.017,
            w,
            skin,
            11,
            8,
        )
    else:
        c = h - Z * 0.057
        oval(c, X * 0.033, Y * 0.049, Z * 0.074, skin, w, 19, 11)
        f = group("Fingers")
        for i in range(4):
            a = c + Y * (0.023 * i - 0.034)
            b = a - Z * 0.047
            d = b - X * 0.016 - Z * (0.081, 0.094, 0.088, 0.074)[i]
            line(lambda t: a.lerp(b, t), 0.013, w, skin, 8, 9)
            arc([b, b - Z * 0.051, d], lambda t: 0.0127 - 0.004 * t, f, skin, 12, 9)
            stud(b, 0.013, f, skin)
            stud(d, 0.009, f, skin)
            oval(d + X * 0.008, X * 0.002, Y * 0.006, Z * 0.008, white, f, 8, 6)
        arc(
            [
                c + F * 0.031,
                c + F * 0.057 - X * 0.023 - Z * 0.027,
                c + F * 0.067 - X * 0.036 - Z * 0.056,
            ],
            0.014,
            w,
            skin,
            13,
            9,
        )
    for j in range(5):
        ring(
            h.lerp(k, 0.059 + 0.056 * j),
            h - k,
            0.054 + j * 0.002,
            group(f"Forearm.{s}"),
            soot,
            0.011,
        )
# The carved count remains readable even when the clapper swings wide.
w = group("Crook")
line(
    lambda t: grip + Z * (1.846 * t - 0.984),
    lambda t: 0.024 + 0.007 * t + 0.002 * cos(23 * t),
    w,
    wood,
    48,
    14,
)
for j in range(8):
    for k in range(5):
        c = grip + Z * (0.271 + 0.069 * j) + X * (k * 0.011 - 0.019) + F * 0.031
        if k == 4:
            c -= X * 0.028
        d = Z * 0.017 if k < 4 else X * 0.024 + Z * 0.009
        line(lambda t: c + d * (t * 2 - 1), 0.003, w, soot, 6, 5)
for a in (-0.946, -0.897, -0.497, 0.127, 0.829, 0.878):
    ring(grip + Z * a, Z, 0.031, w, gold, 0.007)
for a in (-0.551, 0.143):
    for j in range(4):
        ring(grip + Z * (a + 0.011 * j), Z, 0.033, w, pale, 0.006)
line(
    lambda t: grip
    + V((0.061 - 0.061 * cos(t * pi), 0, 0.849 + 0.039 * t + 0.074 * sin(t * pi))),
    lambda t: 0.027 - 0.016 * t,
    w,
    gold,
    31,
    11,
)
loop(hook, X * 0.016, Z * 0.016, 0.006, w, rim)
w = group("Bell")
loop(hook - Z * 0.019, Y * 0.013, Z * 0.014, 0.004, w, gold)


def brass(t, v):
    z, r = profile(
        [
            (0.033, 0.003),
            (0.044, 0.033),
            (0.061, 0.036),
            (0.101, 0.038),
            (0.126, 0.048),
            (0.129, 0.044),
            (0.082, 0.031),
            (0.052, 0.026),
            (0.045, 0.001),
        ],
        t,
    )
    return hook - Z * z + r * (X * sin(tau * v) + Y * cos(tau * v))


grid(29, 27, lambda t, v: (brass(t, v), w, (v, t)), gold)
for t in (0.191, 0.319, 0.478):
    line(lambda v: brass(t, v), 0.0041, w, rim, 26)
w = group("Bead")
line(lambda t: hook - Z * (0.039 + 0.094 * t), 0.005, w, soot)
stud(hook - Z * 0.129, 0.015, w, wood, 11)
mesh.finish("Forty dry places")


def pose(name, t, p, key, beat):
    def toll(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    count = toll(3, 16, 21, 37)
    hook = toll(14, 31, 33, 46)
    strike = toll(30, 48, 48, 61)
    clear = toll(49, 63, 67, 84)
    snap = beat("Hit", 0.013, 0.148, 0.271, 0.639)
    check = beat("Hit", 0.217, 0.513, 0.684, 0.926)
    hush = beat("Victory", 0.032, 0.244, 0.399, 0.64)
    dock = beat("Victory", 0.328, 0.571, 0.728, 0.962)
    sink = beat("Yield", 0.044, 0.582)
    end = beat("Yield", 0.367, 0.935)
    off = V(
        (
            0.014 * sin(p)
            + 0.041 * walk * cos(p)
            - 0.093 * count
            + 0.077 * hook
            - 0.12 * strike
            + 0.073 * clear
            + 0.096 * snap
            - 0.091 * check
            + 0.057 * hush
            - 0.07 * dock
            + 0.103 * end,
            0.009 * cos(p)
            + 0.114 * count
            - 0.046 * hook
            - 0.21 * strike
            + 0.079 * clear
            + 0.166 * snap
            - 0.043 * check
            - 0.067 * hush
            + 0.019 * dock
            + 0.079 * end,
            -0.031
            - 0.014 * sin(p)
            - 0.074 * walk
            - 0.044 * walk * cos(2 * p)
            - 0.113 * count
            + 0.018 * hook
            - 0.117 * strike
            - 0.062 * clear
            - 0.073 * snap
            - 0.124 * check
            - 0.061 * hush
            - 0.084 * dock
            - 0.224 * sink
            - 0.104 * end,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.231 * F * cos(phase) + 0.143 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, F + X * 0.259 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.027 * cos(phase)
                - 0.142 * walk
                - 0.327 * walk * cos(phase)
                - 0.194 * count
                + 0.073 * hook
                - 0.086 * strike
                - 0.144 * clear
                - 0.219 * snap
                - 0.188 * check
                - 0.174 * dock
                - 0.413 * sink,
            )
            @ Q(
                Y,
                -s
                * (
                    0.046
                    + 0.023 * sin(phase)
                    + 0.135 * walk
                    + 0.14 * hook
                    + 0.208 * strike
                    + 0.176 * snap
                    + 0.139 * dock
                    + 0.361 * sink
                ),
            ),
            Z * (0.041 * walk + 0.042 * check + 0.131 * sink),
        )
        key(
            f"Curl.{s}",
            Q(
                Y,
                -s
                * (
                    0.041 * sin(p + s)
                    + 0.083 * walk
                    + 0.112 * hook
                    - 0.083 * strike
                    + 0.137 * snap
                    + 0.126 * hush
                    + 0.111 * end
                ),
            ),
        )
    for j in range(4):
        key(
            f"Berth.{j}",
            Q(
                X,
                -0.077
                + 0.041 * sin(p + 0.48 * j)
                - 0.118 * walk * cos(p + j * 0.316)
                - 0.096 * count
                + 0.07 * strike
                - 0.134 * clear
                - 0.217 * snap
                + 0.09 * hush
                - 0.229 * sink,
            )
            @ Q(
                Y,
                0.051 * cos(p + j * 0.22)
                + 0.062 * walk
                - 0.115 * hook
                + 0.139 * strike
                - 0.12 * snap
                - 0.107 * dock
                + 0.119 * end,
            ),
        )
    key(
        "Coil",
        Q(
            Y,
            0.064 * cos(p)
            + 0.131 * walk
            + 0.143 * count
            - 0.107 * strike
            + 0.143 * clear
            + 0.188 * snap
            - 0.167 * hush
            + 0.281 * end,
        ),
    )
    key(
        "Book",
        Q(
            X,
            -0.067
            + 0.053 * sin(p)
            - 0.189 * walk * cos(p)
            - 0.133 * count
            + 0.077 * strike
            - 0.127 * snap
            - 0.197 * dock
            - 0.272 * end,
        ),
    )
    bend = Q(
        Z,
        0.044 * cos(p)
        + 0.133 * walk * cos(p)
        + 0.383 * count
        + 0.227 * hook
        - 0.493 * strike
        + 0.312 * clear
        + 0.45 * snap
        - 0.376 * check
        - 0.443 * hush
        + 0.328 * dock
        + 0.412 * end,
    ) @ Q(
        X,
        0.047
        + 0.026 * sin(p)
        + 0.131 * walk
        + 0.122 * count
        - 0.172 * hook
        + 0.271 * strike
        - 0.229 * clear
        - 0.389 * snap
        + 0.33 * check
        - 0.184 * hush
        + 0.137 * dock
        + 0.591 * end,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.087
            + 0.134 * sin(p)
            - 0.136 * walk * cos(p)
            - 0.514 * count
            + 0.248 * hook
            + 0.526 * strike
            - 0.274 * clear
            - 0.517 * snap
            + 0.479 * hush
            - 0.659 * dock
            - 0.391 * end,
        )
        @ Q(
            X,
            -0.083
            + 0.046 * sin(p)
            - 0.071 * walk
            + 0.269 * count
            - 0.139 * hook
            - 0.217 * strike
            + 0.279 * clear
            + 0.143 * snap
            + 0.197 * check
            - 0.154 * hush
            + 0.232 * dock
            + 0.226 * end,
        ),
    )
    key(
        "Token",
        bend.inverted().slerp(Q(), 0.431)
        @ Q(
            X,
            0.082 * cos(p)
            - 0.142 * walk
            + 0.187 * count
            - 0.194 * strike
            + 0.193 * snap
            - 0.217 * hush
            - 0.281 * end,
        ),
    )
    a, k, h = arms[-1]
    station = grip + V(
        (
            -0.042 * walk
            - 0.121 * count
            - 0.056 * hook
            - 0.092 * clear
            + 0.142 * snap
            - 0.044 * hush
            - 0.127 * dock
            + 0.135 * end,
            0.127 * walk * cos(p)
            + 0.079 * count
            - 0.161 * hook
            + 0.117 * clear
            + 0.139 * snap
            - 0.048 * hush
            - 0.174 * dock
            - 0.11 * end,
            0.093 * walk * (1 + cos(p))
            + 0.074 * count
            + 0.437 * hook
            + 0.186 * clear
            + 0.117 * snap
            + 0.244 * hush
            + 0.061 * dock
            + 0.041 * sink
            - 0.175 * end,
        )
    )
    q = Q(
        Y,
        0.041 * sin(p)
        + 0.09 * walk
        + 0.319 * count
        - 0.142 * hook
        - 0.482 * clear
        + 0.331 * snap
        + 0.171 * hush
        - 0.367 * dock
        + 0.938 * end,
    ) @ Q(
        X,
        0.044 * cos(p)
        - 0.135 * walk * cos(p)
        + 0.188 * count
        - 0.618 * hook
        - 0.328 * clear
        - 0.364 * snap
        - 0.291 * hush
        + 0.133 * dock
        - 0.663 * end,
    )
    q = q.slerp((-Z).rotation_difference(V((0.26, -0.939, -0.137))), strike)
    station = station.lerp(V((-0.261, -0.767, 1.277)), strike)
    wrist = station - off - q @ (grip - h)
    start = chest + bend @ (a - chest)
    top, low, slide = solve(a, k, h, start, wrist, -Z - 0.543 * X)
    key("Arm.-1", bend.inverted() @ top, bend.inverted() @ slide)
    key("Forearm.-1", top.inverted() @ low)
    key("Hand.-1", low.inverted() @ q)
    key("Crook", Q())
    key(
        "Bell",
        q.inverted()
        @ Q(
            X,
            0.117 * sin(2 * p)
            + 0.231 * walk * cos(p)
            + 0.213 * count
            - 0.441 * hook
            + 0.594 * strike
            - 0.339 * clear
            + 0.483 * snap
            - 0.396 * hush
            + 0.267 * dock
            + 0.317 * end,
        ),
    )
    key(
        "Bead",
        Q(
            X,
            0.189 * cos(3 * p)
            + 0.313 * walk
            - 0.311 * count
            + 0.359 * hook
            - 0.429 * strike
            + 0.441 * clear
            - 0.398 * snap
            + 0.248 * hush
            - 0.381 * dock
            - 0.431 * end,
        ),
    )
    key(
        "Arm.1",
        Q(
            Y,
            -0.12
            + 0.063 * cos(p)
            - 0.074 * walk
            - 0.119 * count
            - 0.793 * hook
            - 0.399 * strike
            - 0.217 * clear
            - 0.316 * snap
            - 0.943 * hush
            - 0.292 * dock
            - 0.119 * end,
        )
        @ Q(
            X,
            0.093 * sin(p)
            + 0.381 * walk * cos(p)
            - 0.457 * count
            + 0.096 * hook
            + 0.417 * strike
            - 0.52 * clear
            + 0.211 * snap
            - 0.467 * check
            - 0.681 * hush
            - 0.911 * dock
            - 0.31 * end,
        ),
    )
    key(
        "Forearm.1",
        Q(
            Z,
            -0.047
            - 0.714 * count
            + 0.374 * hook
            + 0.174 * strike
            - 0.772 * clear
            - 0.517 * snap
            + 0.32 * hush
            - 0.863 * dock
            + 0.141 * end,
        )
        @ Q(
            X,
            -0.13
            + 0.083 * sin(p)
            - 0.088 * walk
            - 0.811 * count
            - 0.18 * hook
            - 0.327 * strike
            - 0.813 * clear
            - 0.123 * snap
            - 0.741 * check
            - 0.677 * hush
            - 0.493 * dock
            - 0.177 * end,
        ),
    )
    key(
        "Hand.1",
        Q(
            Y,
            0.157 * cos(p)
            + 0.417 * count
            - 0.313 * hook
            + 0.411 * strike
            - 0.263 * clear
            + 0.371 * snap
            - 0.667 * hush
            + 0.287 * dock
            - 0.37 * end,
        ),
    )
    key(
        "Fingers",
        Q(
            Y,
            0.179
            + 0.127 * sin(p)
            + 0.219 * walk
            + 0.487 * count
            - 0.267 * hook
            + 0.514 * strike
            - 0.216 * clear
            + 0.514 * snap
            - 0.22 * hush
            + 0.634 * dock
            - 0.194 * end,
        ),
    )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
