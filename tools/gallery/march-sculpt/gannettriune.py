"""Gannet Triune. Three councils at one well.
Blender 4.3.2 -- gannettriune.py -- gannet_triune_veto_clerk/model.glb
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
rng = random.Random(48276)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Gannet Triune", bpy.data.armatures.new("Three votes")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 1.031))
chest = V((0, 0.012, 1.257))
head = V((0, -0.066, 1.829))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.107 * s, 0, 1.052))
    k = V((0.174 * s, -0.133 + 0.055 * s, 0.582))
    h = V((0.229 * s, 0.003 + 0.137 * s, 0.146))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.191 * F, f"Shin.{s}")
    a = V((0.232 * s, 0.003, 1.648))
    k = V((0.304 * s, -0.04, 1.327))
    h = V((0.347 * s, -0.124, 1.054))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - Z * 0.118, f"Forearm.{s}")
    joint(f"Fingers.{s}", h - Z * 0.113, h - Z * 0.204, f"Hand.{s}")
    joint(
        f"Coat.{s}", V((0.197 * s, 0.029, 1.109)), V((0.243 * s, 0.083, 0.594)), "Root"
    )
cuff = V((0.099, -0.226, 0.979))
joint("Gauntlet", cuff, cuff - 0.114 * Z, "Root")
joint("Vote", cuff - 0.114 * Z, cuff - 0.197 * Z, "Gauntlet")
knot = V((0.169, -0.124, 1.312))
joint("Rust", knot, knot - Z * 0.241, "Chest")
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
            if label == "Weathered sienna":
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
    "Weathered sienna", (0.331, 0.181, 0.125), rough=0.677, cloth="linen"
)
shade = surface("Crease", (0.153, 0.069, 0.041))
rose = surface("Lower lid", (0.239, 0.088, 0.061))
crease = surface("Deep shadow", (0.057, 0.019, 0.013))
black = surface("Kohl", (0.007, 0.003, 0.002))
white = surface("Warm sclera", (0.39, 0.303, 0.221))
iris = surface("Hazel moss", (0.083, 0.071, 0.039))
glint = surface("Window", (0.896, 0.811, 0.62), light=0.23)
hair = surface("Wet umber", (0.019, 0.014, 0.012), 0.06, 0.647)
ash = surface("Soot", (0.012, 0.01, 0.009))
silver = surface("Lead streak", (0.123, 0.102, 0.081))
gold = surface("Worn buckle", (0.293, 0.171, 0.079), 0.732, 0.393)
rim = surface("Polished edge", (0.466, 0.357, 0.221), 0.811, 0.303)
felt = surface("Barrister wool", (0.043, 0.04, 0.037), 0.091, 0.727, cloth="linen")
weft = surface("Ribbed waistcoat", (0.026, 0.026, 0.029), 0.144, 0.721, cloth="linen")
soot = surface("Black glove", (0.031, 0.024, 0.019), 0.127, 0.412, cloth="iron")
leather = surface("Sorrel", (0.131, 0.062, 0.034), 0.139, 0.486, cloth="iron")
third = surface("Empty glove", (0.096, 0.067, 0.044), 0.128, 0.463, cloth="iron")
linen = surface("Worn lining", (0.139, 0.117, 0.099), 0.033, 0.671, cloth="linen")
red = surface("Rusted cord", (0.247, 0.073, 0.038))
blue = surface("Pitch blue", (0.047, 0.069, 0.079))
ivory = surface("Tallow rope", (0.396, 0.311, 0.194))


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


# A long, sharply cut jaw, squared cheekbones, brows that drop into
# the bridge. The two sides are offset where the old break healed.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.049, 0.003, 0.006, 0.078),
        (-0.039, 0.05, 0.045, 0.063),
        (-0.018, 0.076, 0.083, 0.031),
        (0.015, 0.082, 0.101, 0.003),
        (0.065, 0.089, 0.109, -0.005),
        (0.092, 0.104, 0.117, -0.005),
        (0.149, 0.102, 0.119, -0.009),
        (0.184, 0.099, 0.116, -0.012),
        (0.221, 0.076, 0.091, -0.009),
        (0.238, 0.051, 0.064, -0.004),
        (0.252, 0.001, 0.002, 0),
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
        0.018 * g(x, 0, 0.038) * g(z, -0.023, 0.016)
        + 0.017 * g(x, 0, 0.041) * g(z, 0.023, 0.022)
        + 0.016 * g(a, 0.067, 0.021) * g(z, 0.084, 0.017)
        - 0.015 * g(a, 0.065, 0.019) * g(z, 0.041, 0.031)
        + 0.008 * g(a, 0.059, 0.017) * g(z, -0.009, 0.018)
        - 0.012 * g(a, 0.042, 0.028) * g(z, 0.104, 0.015)
        + 0.021 * g(a, 0.038, 0.035) * g(z, 0.128 + 0.13 * a, 0.01)
        + 0.011 * g(x, 0, 0.018) * g(z, 0.134, 0.024)
        + 0.035 * g(x, 0.002, 0.013) * g(z, 0.087, 0.048)
        + 0.031 * g(x, 0.003, 0.013) * g(z, 0.061, 0.013)
        + 0.021 * g(a, 0.015, 0.008) * g(z, 0.058, 0.01)
        - 0.004 * g(a, 0.022 + 0.531 * (0.062 - z), 0.0036) * g(z, 0.033, 0.023)
        - 0.003 * g(a, 0.011, 0.0029) * g(z, 0.145, 0.016)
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
    92,
    117,
    lambda t, v: (skull(-0.049 + 0.301 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.016, 0.054, 0.0008)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    def lid(t, v):
        x = 0.02 + 0.048 * t
        z = (
            0.104
            + 0.0023 * sin(pi * t)
            + 0.0009 * s
            + 0.001 * t
            + (0.0063 * v) * sin(pi * t) ** 0.78
        )
        return skin_at(x * s, z, 0.0028 + 0.006 * sin(pi * t) * (1 - 0.21 * v * v))

    grid(25, 8, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign),
            lambda t: 0.001 + 0.0013 * sin(pi * t),
            face,
            rose if sign < 0 else crease,
            21,
            6,
        )

        def fold(t, v):
            a = lid(t, sign)
            z = a.z - head.z + v * (0.009 if sign > 0 else -0.009)
            return a.lerp(skin_at(a.x, z, 0.0002), v) + F * 0.003 * sin(v * pi)

        grid(21, 8, lambda t, v: (fold(t, v), face, (t, v)), skin, s == sign)
        line(
            lambda t: fold(t, 0.689), lambda t: 0.0009 * sin(t * pi), face, shade, 18, 4
        )
    c = lid(0.486, 0.027)
    for m, r, y in ((iris, 0.0067, 0.0001), (black, 0.0038, 0.0017)):
        oval(c + F * y, X * r, Y * 0.0027, Z * r, m, face, 17, 7)
    stud(c + F * 0.004 + Z * 0.0034 - X * 0.0026, 0.00132, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.07 * t),
            0.126 + 0.003 * t + 0.007 * sin(t * pi) + s * 0.0021,
            0.0036,
        )

    line(
        brow,
        lambda t: 0.0054 * (1 - 0.748 * t) * (0.4 + 0.6 * ease(9 * t)),
        face,
        ash,
        21,
    )
    for i in range(27):
        t = i / 31
        p = brow(t) + F * 0.0038 + Z * rand(-0.003, 0.003)
        arc(
            [
                p,
                p + X * s * 0.006 + Z * 0.003,
                brow(t + 0.107) + F * 0.0038 + Z * rand(-0.002, 0.004),
            ],
            lambda u: 0.0013 - 0.0012 * u,
            face,
            rng.choice([hair, hair, ash]),
            7,
            4,
        )
    for i in range(3):
        line(
            lambda t: skin_at(
                (0.061 + 0.021 * t) * s,
                0.104 - (i + 0.2) * 0.0043 + (1 - i) * 0.009 * t,
                0.0004,
            ),
            lambda t: 0.00038 * (1 - 0.77 * t),
            face,
            shade,
            12,
            4,
        )

    e = head + X * 0.104 * s + Z * 0.073
    oval(e, X * 0.021, Y * 0.017, Z * 0.042, skin, face, 21, 13)
    oval(
        e + X * s * 0.006 + F * 0.014,
        X * 0.011,
        Y * 0.004,
        Z * 0.024,
        rose,
        face,
        17,
        9,
    )
    arc(
        [
            e + F * 0.013 + Z * 0.011,
            e + X * 0.006 * s + F * 0.011 + Z * 0.039,
            e + X * 0.016 * s + Z * 0.034,
            e + X * 0.018 * s - Z * 0.002,
            e - Z * 0.034,
        ],
        0.0054,
        face,
        skin,
    )
for i in range(3):
    line(
        lambda t: skin_at(
            0.113 * (t - 0.5),
            0.159 + 0.009 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00054 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    x = (t - 0.5) * 0.084
    return skin_at(x, 0.015 - 0.00094 * cos(11 * t) - 0.0027 * (x / 0.039) ** 2, 0.0031)


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0032 * j,
        lambda t: (0.0013 if j == 0 else 0.0039) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
# Stubble thins from the jaw to the cheek hollows. Strong wind has
# blown the long forelock to one side, behind the other ear.
for j in range(354):
    a = rand(-1.227, 1.227)
    z = rand(-0.031, 0.007 + 0.039 * abs(a))
    if abs(a) < 0.428 and z > -0.001:
        continue
    c = skull(z, a)
    line(
        lambda t: c + V((0.0009 * t, -0.00084 * t, -0.0016 * t)),
        0.00033,
        face,
        shade,
        3,
        3,
    )


def crown(t, v):
    a = t * tau
    z = 0.252 - (0.231 - 0.186 * g(min(t, 1 - t), 0, 0.159)) * v
    return skull(z, a) + V((sin(a) * 0.006, -cos(a) * 0.006, 0.009))


grid(42, 21, lambda t, v: (crown(t, v), face, (t, v)), hair)


def lock(pts, r, m=hair):
    def surface(t, v):
        p = path(pts, t)
        d = (path(pts, min(1, t + 0.01)) - path(pts, max(0, t - 0.01))).normalized()
        normal = (p - head - Z * 0.113).normalized()
        across = normal.cross(d).normalized()
        depth = d.cross(across)
        a = tau * v
        return p + r * (1 - 0.99 * t * t) * (
            across * cos(a) + depth * (0.37 * sin(a) + 0.021 * cos(5 * a))
        )

    grid(15, 10, lambda t, v: (surface(t, v), face, (v, t)), m)
    line(
        lambda t: surface(t, 0.245),
        lambda t: 0.0013 * (1 - 0.968 * t),
        face,
        rng.choice([hair, hair, silver, ash]),
        15,
        4,
    )


for s in sides:
    for i in range(37):
        t = i / 37
        x = 0.027 + 0.064 * t
        pts = [
            head + V((0.034 + 0.017 * t, -0.039 + 0.099 * t, 0.239)),
            head
            + V((s * x, -0.102 + 0.203 * t, 0.239 - 0.044 * t + rand(-0.006, 0.013))),
            head + V((0.116 * s, -0.062 + 0.188 * t, 0.176 - 0.077 * t)),
            head + V((s * 0.117, 0.006 + 0.098 * t, 0.121 - 0.067 * t)),
            head
            + V(
                (
                    s * (0.102 - 0.031 * t),
                    0.044 + 0.087 * t,
                    rand(-0.027, 0.023) + 0.096 * (1 - t) ** 2,
                )
            ),
        ]
        lock(pts, rand(0.012, 0.023), rng.choice([hair, hair, ash]))
for j in range(29):
    t = j / 29
    pts = [
        head + V((0.059 - 0.013 * t, -0.059, 0.235)),
        head + V((-0.013 - 0.043 * t, -0.082 - 0.028 * t, 0.257 - 0.039 * t)),
        head + V((-0.096 + 0.048 * t, -0.092 - 0.047 * t, 0.187 + 0.033 * t)),
        head + V((-0.118 + 0.062 * t, -0.064 - 0.079 * t, 0.132 + 0.031 * t)),
        head
        + V((-0.119 + 0.076 * t, -0.084 - 0.048 * t, rand(0.081, 0.14) + 0.028 * t)),
    ]
    lock(pts, 0.009 + 0.011 * sin(t * pi), hair)


# Heavy waistcoat and open charcoal riding coat, cut back from both boots.
def sheath(c, rows, w, m, n=26, k=29):
    def fn(t, v):
        z, x, y, d = profile(rows, t)
        a = v * tau
        f = 1 + 0.027 * sin(11 * a + 1.36 * t) + 0.013 * sin(7 * a - 1.936 * t)
        return c + V((x * f * sin(a), d - y * f * cos(a), z))

    grid(n, k, lambda t, v: (fn(t, v), w(t) if callable(w) else w, (v, t)), m)
    return fn


body = group("Chest")
hip = group("Root")
sheath(
    V(),
    [
        (1.59, 0.126, 0.109, -0.015),
        (1.728, 0.074, 0.076, -0.048),
        (1.873, 0.073, 0.072, -0.069),
    ],
    body,
    skin,
)


def tunic(t):
    return mix("Root", "Chest", ease((t - 0.149) / 0.371))


vest = sheath(
    V(),
    [
        (0.903, 0.181, 0.137, 0.018),
        (1.105, 0.188, 0.143, 0.016),
        (1.271, 0.166, 0.132, 0.011),
        (1.536, 0.233, 0.143, -0.008),
        (1.652, 0.216, 0.136, -0.013),
        (1.718, 0.094, 0.091, -0.021),
    ],
    tunic,
    weft,
)


def patch(c, x, y, w, m):
    grid(7, 8, lambda t, v: (c + x * (2 * t - 1) + y * (2 * v - 1), w, (t, v)), m, True)
    for j in (-1, 1):
        line(lambda t: c + x * j + y * (2 * t - 1), 0.0024, w, linen, 13, 4)
        line(lambda t: c + y * j + x * (2 * t - 1), 0.0024, w, linen, 13, 4)


def buckle(c, x, y, w):
    for j in sides:
        line(lambda t: c + x * j + y * (2 * t - 1), 0.0048, w, gold, 6, 6)
        line(lambda t: c + y * j + x * (2 * t - 1), 0.0048, w, gold, 6, 6)
    line(lambda t: c + x * t, 0.0041, w, rim, 6, 6)


def plait(fn, u, v, w, m, r, n):
    for j in range(3):
        line(
            lambda t: fn(t)
            + r
            * 0.41
            * (u * cos(tau * (t * n + j / 3)) + v * sin(tau * (t * n + j / 3))),
            r * 0.57,
            w,
            m,
            5 * n,
            4,
        )


for i in range(7):
    t = 0.276 + i * 0.073
    p = vest(t, 0.004)
    oval(p, X * 0.011, F * 0.007, Z * 0.011, gold, tunic(t), 11, 7)
    stud(p + F * 0.007, 0.004, tunic(t), rim)
for i in range(6):

    def scarf(t):
        q = t * tau
        r = 0.116 + 0.021 * sin(q * 3 + i * 0.748)
        return V(
            (
                r * sin(q),
                -0.038 - r * cos(q),
                1.657 + 0.016 * i - 0.049 * cos(q) + 0.021 * sin(q + i * 0.721),
            )
        )

    line(scarf, 0.024, body, linen if i % 4 == 0 else felt, 38, 9)
belt = sheath(
    V(),
    [
        (1.037, 0.206, 0.157, 0.012),
        (1.051, 0.207, 0.159, 0.012),
        (1.106, 0.206, 0.156, 0.012),
        (1.131, 0.198, 0.15, 0.012),
    ],
    hip,
    soot,
)
for j in (0.087, 0.837):
    line(lambda t: belt(j, t), 0.005, hip, third, 39, 6)
buckle(V((-0.026, -0.157, 1.085)), X * 0.042, Z * 0.036, hip)
for s in sides:
    for i in range(4):
        u = s * (0.091 + 0.113 * i)
        line(lambda t: belt(t, u) + V((s * 0.008, 0, 0)), 0.012, hip, third, 9, 6)

    def coat(t, v):
        z, x, y, d, a = profile(
            [
                (0.389, 0.377, 0.276, 0.085, 0.679),
                (0.551, 0.347, 0.236, 0.064, 0.719),
                (0.921, 0.279, 0.196, 0.027, 0.786),
                (1.127, 0.224, 0.169, 0.011, 0.697),
                (1.304, 0.196, 0.164, 0.012, 0.652),
                (1.589, 0.282, 0.175, -0.012, 0.539),
                (1.671, 0.243, 0.143, 0, 0.724),
                (1.718, 0.133, 0.112, -0.006, 0.781),
            ],
            t,
        )
        theta = (a + (pi + 0.017 - a) * v) * s
        f = 0.011 * sin(12 * theta + t * 3) + 0.007 * sin(6 * theta - 9 * t)
        return V(
            (
                (x + f) * sin(theta),
                d - (y + f) * cos(theta),
                z + 0.013 * sin(9 * theta + 4 * t),
            )
        )

    def lining(t):
        return mix(f"Coat.{s}", "Chest", ease((t - 0.361) / 0.274))

    grid(48, 33, lambda t, v: (coat(t, v), lining(t), (v, t)), felt, s < 0)
    for t in (0.011, 0.031):
        line(lambda v: coat(t, v), 0.004, lining(t), third, 44, 5)
    for v in (0.0, 0.023, 0.287, 0.566, 0.991):
        line(lambda t: coat(t, v), 0.004, lining, third if v == 0.0 else weft, 44, 5)
    for j in range(5):
        p = coat(0.363 + 0.082 * j, 0.022)
        stud(p + F * 0.003, 0.009, lining(0.363 + 0.082 * j), gold, 11)

    def lapel(t, v):
        return path(
            [
                V((0.084 * s, -0.167, 1.413)),
                V(((0.113 + 0.101 * v) * s, -0.167 - 0.021 * v, 1.581)),
                V(((0.104 + 0.099 * v) * s, -0.116, 1.702)),
                V(((0.081 + 0.063 * v) * s, -0.032, 1.782)),
                V((0.088 * s, 0.093, 1.72)),
            ],
            t,
        )

    grid(19, 10, lambda t, v: (lapel(t, v), body, (t, v)), weft, s < 0)
    for v in (0.04, 0.977):
        line(lambda t: lapel(t, v), 0.004, body, third, 19)
    patch(
        coat(0.321, 0.143),
        V((s * 0.064, 0.039, 0)),
        Z * 0.104,
        group(f"Coat.{s}"),
        third,
    )
# Three council bindings, one level, one drawn tight around the vest,
# the last allowed to hang free on the right.
for j, (m, z) in enumerate(((ivory, 1.548), (blue, 1.424), (red, 1.32))):

    def cord(t):
        q = t * tau
        # Flatten the front of each cord over the lapels, carrying
        # the return behind the coat at the inner edge of each sleeve.
        side = sin(q)
        front = cos(q)
        x = (0.228 - 0.019 * j) * side
        y = (
            -(0.188 - 0.013 * j) * front * (1 + 0.511 * side**2 + 0.397 * side**4)
            if front >= 0
            else -(0.168 + 0.008 * j) * front
        )
        drop = (0.013 + 0.004 * j) * front + 0.007 * j * front**3
        return V((x, y, z + 0.019 * side - drop))

    plait(cord, Z, Y, body, m, 0.0081, 53)
    c = cord((0.063, -0.024, 0.164)[j])
    for i in range(3):
        loop(c + X * (i - 1) * 0.011, Y * 0.015, Z * 0.017, 0.006, body, m)
arc([c, knot, knot + V((0.025, -0.013, -0.077))], 0.007, body, red)
w = group("Rust")
arc(
    [
        knot,
        knot + V((0.011, 0, -0.176)),
        knot + V((0.092, -0.007, -0.222)),
        knot + V((0.067, 0.001, -0.076)),
        knot,
    ],
    0.006,
    w,
    red,
    28,
)
for d in (-1, 1):
    arc(
        [
            knot,
            knot + V((d * 0.026, -0.041, -0.066)),
            knot + V((d * 0.011, -0.058, -0.134)),
        ],
        0.005,
        w,
        red,
    )


def wrap(a, b, r0, r1, w, m, count):
    u, v = axes(b - a)

    def radius(t):
        return r0 * (1 - t) + r1 * t + 0.0037 * cos(count * t * tau)

    def cloth(t, q):
        d = q * tau
        return a.lerp(b, t) + (u * cos(d) + v * sin(d)) * radius(t)

    grid(4 * count + 1, 17, lambda t, q: (cloth(t, q), w, (q, t)), m)
    for j in range(count):
        if m == felt and j % 3 == 0:
            continue
        line(
            lambda q: cloth(
                (j + 0.277 * cos(q * tau + j) + 0.132 * sin(q * tau * 2)) / count, q
            ),
            0.0034,
            w,
            m,
            19,
            4,
        )
    stud(a, r0, w, m, 16)


for s in sides:
    a, k, h = legs[s]
    wrap(a, k, 0.11, 0.079, group(f"Thigh.{s}"), felt, 6)
    w = group(f"Shin.{s}")
    wrap(k, h, 0.083, 0.059, w, felt, 6)
    w = group(f"Foot.{s}")
    u = (F + 0.224 * s * X).normalized()
    v = Z.cross(u)

    def boot(t, a):
        d, x, z, r = profile(
            [
                (-0.092, 0.0002, 0.089, 0.0001),
                (-0.061, 0.059, 0.084, 0.084),
                (0.012, 0.071, 0.081, 0.087),
                (0.073, 0.06, 0.069, 0.069),
                (0.127, 0.069, 0.053, 0.053),
                (0.197, 0.068, 0.044, 0.053),
                (0.253, 0.056, 0.044, 0.038),
                (0.273, 0.001, 0.041, 0.001),
            ],
            t,
        )
        return (
            h
            + u * d
            + v * x * cos(a * tau)
            + Z * (max(0.00021, z + r * sin(a * tau)) - 0.146)
        )

    grid(26, 21, lambda t, a: (boot(t, a), w, (a, t)), soot)
    for j in range(4):
        t = 0.301 + 0.054 * j
        line(lambda a: boot(t, 0.5 * a), 0.007, w, leather, 17)
    w = group(f"Shin.{s}")
    wrap(h + Z * 0.211, h, 0.081, 0.063, w, soot, 3)
    for d, r in ((0.188, 0.082), (0.088, 0.071)):
        ring(h + Z * d, Z, r, w, third, 0.012)
        buckle(h + Z * d + X * r * s, Y * 0.028, Z * 0.014, w)
    w = group(f"Thigh.{s}")
    patch(k + Z * 0.14 + F * 0.079, X * 0.049, Z * 0.09, w, weft)
    for n in range(6):
        p = k + Z * (0.06 + 0.028 * n) + F * 0.084
        line(lambda t: p + X * (0.083 * t - 0.041), 0.0016, w, linen, 8, 4)
    a, k, h = arms[s]
    wrap(a, k, 0.094, 0.068, group(f"Arm.{s}"), felt, 5)
    w = group(f"Forearm.{s}")
    wrap(k, h, 0.079, 0.056, w, felt, 5)
    wrap(h.lerp(k, 0.298), h, 0.083, 0.078, w, weft, 1)
    ring(h, k - h, 0.081, w, third, 0.005)
    studs(
        lambda t: h.lerp(k, 0.146) + X * 0.081 * s + Y * (t * 0.09 - 0.05),
        w,
        4,
        0.007,
        gold,
    )


# Three votes. The two worn gloves flex at the large knuckle.
# The third has a real open cuff and hangs from the belt by one loop.
def glove(h, x, y, w, f, m, n):
    def palm(t, v):
        z, u, d, o = profile(
            [
                (0.042, 0.064, 0.059, 0),
                (0.007, 0.048, 0.043, 0),
                (-0.044, 0.036, 0.057, 0.003),
                (-0.096, 0.034, 0.063, 0.009),
                (-0.123, 0.025, 0.058, 0.011),
            ],
            t,
        )
        return h + Z * z + x * (o + u * cos(v * tau)) + y * (d * sin(v * tau))

    grid(19, 24, lambda t, v: (palm(t, v), w, (v, t)), m, x.cross(y).z > 0)
    loop(h + Z * 0.041, x * 0.065, y * 0.06, 0.005, w, third)
    loop(h - Z * 0.006, x * 0.052, y * 0.047, 0.007, w, soot)
    buckle(h - Z * 0.018 + x * 0.051, y * 0.026, Z * 0.018, w)
    oval(h - Z * 0.061, x * 0.033, y * 0.055, Z * 0.064, m, w, 16, 11)
    for j in range(4):
        p = h - Z * 0.097 + y * (0.028 * j - 0.039) + x * 0.011
        length = (0.092, 0.107, 0.102, 0.082)[j]
        points = [
            p,
            p - Z * 0.031,
            p - Z * 0.062 - x * 0.003,
            p - Z * length - x * 0.029,
        ]
        arc(points, lambda t: 0.015 - 0.0031 * t, f, m, 13, 9)
        stud(points[-1], 0.0124, f, m, 10)
        line(
            lambda t: p.lerp(h + Z * 0.009 + y * (0.019 * j - 0.029), t) + x * 0.034,
            0.0029,
            w,
            linen,
            9,
            4,
        )
        for i in range(2):
            q = points[i + 1] + x * 0.012
            if n == -1 or j == 2:
                oval(q, x * 0.006, y * 0.011, Z * 0.014, gold, f, 9, 6)
                stud(q + x * 0.006, 0.004, f, rim)
            else:
                ring(points[i + 1], Z, 0.014, f, third, 0.0023, 11)
    p = h - Z * 0.036 - y * 0.047
    q = p - Z * 0.093 - x * 0.046 - y * 0.012
    arc(
        [p, p - Z * 0.042 - x * 0.017 - y * 0.024, q],
        lambda t: 0.024 - 0.011 * t,
        w,
        m,
        13,
        8,
    )
    stud(q, 0.013, w, m, 9)


for s in sides:
    glove(
        arms[s][-1],
        X * s,
        Y,
        group(f"Hand.{s}"),
        group(f"Fingers.{s}"),
        leather if s > 0 else soot,
        s,
    )
glove(cuff, F, X, group("Gauntlet"), group("Vote"), third, 0)
anchor = V((0.079, -0.146, 1.067))
loop(anchor, X * 0.019, Z * 0.027, 0.004, hip, gold)
for i in (-1, 1):
    start = anchor + X * 0.014 * i
    end = cuff + X * 0.057 * i + Z * 0.036
    # Skin by end weights so the loose ends remain attached as the
    # empty glove swings from the belt across the courtyard.
    line(
        lambda t: start.lerp(end, t) + Y * 0.01 * sin(t * pi),
        0.0049,
        lambda t: mix("Root", "Gauntlet", t),
        red,
        34,
        7,
    )
mesh.finish("Three councils at one well")


def pose(name, t, p, key, beat):
    def vote(a, b, c, d):
        return beat("Attack", a / 85, b / 85, c / 85, d / 85)

    walk = float(name == "Move")
    first = vote(1, 13, 28, 44)
    second = vote(12, 25, 35, 48)
    third = vote(27, 45, 45, 67)
    snatch = vote(49, 65, 69, 81)
    flinch = beat("Hit", 0.011, 0.215, 0.263, 0.671)
    duck = beat("Hit", 0.247, 0.531, 0.629, 0.94)
    write = beat("Victory", 0.023, 0.282, 0.538, 0.799)
    deny = beat("Victory", 0.451, 0.673, 0.788, 0.937)
    kneel = beat("Yield", 0.031, 0.554)
    shame = beat("Yield", 0.418, 0.951)
    off = V(
        (
            0.016 * sin(p)
            + 0.043 * walk * cos(p)
            + 0.073 * first
            - 0.091 * second
            + 0.067 * third
            - 0.103 * flinch
            + 0.031 * duck
            - 0.062 * deny
            + 0.099 * kneel,
            0.014 * cos(p)
            + 0.128 * second
            - 0.146 * third
            - 0.072 * snatch
            + 0.125 * flinch
            - 0.058 * duck
            - 0.054 * write
            + 0.09 * deny
            + 0.107 * kneel,
            -0.042
            - 0.014 * sin(p)
            - 0.083 * walk
            - 0.039 * walk * cos(2 * p)
            - 0.13 * second
            - 0.101 * third
            - 0.054 * snatch
            - 0.117 * flinch
            - 0.163 * duck
            - 0.063 * write
            - 0.094 * deny
            - 0.191 * kneel
            - 0.151 * shame,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        lift = max(0, sin(phase))
        target = h + walk * (0.251 * F * cos(phase) + 0.144 * Z * lift**2)
        top, low, slide = solve(a, k, h, a + off, target, F + X * 0.288 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        tail = Q(
            X,
            0.027 * cos(phase)
            + 0.157 * walk
            - 0.202 * walk * cos(phase)
            + 0.144 * first
            - 0.081 * second
            + 0.306 * third
            - 0.097 * snatch
            + 0.164 * flinch
            - 0.184 * duck
            + 0.123 * deny
            + 0.219 * shame,
        ) @ Q(
            Y,
            -s
            * (
                0.041
                + 0.027 * sin(phase)
                + 0.196 * walk
                + 0.127 * first
                + 0.196 * third
                + 0.236 * flinch
                + 0.141 * write
                + 0.254 * kneel
            ),
        )
        key(
            f"Coat.{s}",
            tail,
            Z * (0.062 * walk + 0.071 * flinch + 0.11 * kneel + 0.128 * shame),
        )
    bend = Q(
        Z,
        0.057
        + 0.081 * cos(p)
        + 0.113 * walk * cos(p)
        - 0.362 * first
        + 0.692 * second
        - 0.429 * third
        + 0.247 * snatch
        + 0.442 * flinch
        - 0.381 * duck
        + 0.263 * write
        - 0.416 * deny
        - 0.352 * shame,
    ) @ Q(
        X,
        0.023 * sin(p)
        + 0.074 * walk
        - 0.171 * first
        + 0.177 * second
        + 0.231 * third
        - 0.19 * snatch
        - 0.396 * flinch
        + 0.428 * duck
        + 0.231 * write
        - 0.253 * deny
        + 0.547 * shame,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.097
            + 0.139 * sin(p)
            - 0.139 * walk * cos(p)
            + 0.219 * first
            - 0.497 * second
            + 0.323 * third
            - 0.163 * snatch
            - 0.452 * flinch
            + 0.119 * duck
            - 0.333 * write
            + 0.5 * deny
            + 0.303 * kneel,
        )
        @ Q(
            X,
            0.033
            + 0.061 * sin(p)
            - 0.076 * walk
            + 0.091 * first
            + 0.164 * second
            - 0.227 * third
            + 0.212 * snatch
            + 0.317 * flinch
            - 0.097 * duck
            + 0.219 * write
            - 0.186 * deny
            + 0.267 * shame,
        ),
    )
    key(
        "Rust",
        bend.inverted()
        @ Q(
            X,
            0.094 * sin(2 * p)
            - 0.171 * walk
            + 0.107 * first
            - 0.089 * second
            + 0.273 * third
            - 0.226 * snatch
            - 0.279 * flinch
            + 0.262 * deny
            - 0.176 * shame,
        ),
    )
    for s, (a, k, h) in arms.items():
        call = first if s == 1 else second
        sway = second if s == 1 else first
        seal = write if s == 1 else deny
        recover = snatch if s == 1 else duck
        upper = Q(
            Y,
            -s
            * (
                0.065
                + 0.041 * sin(p + s)
                + 0.093 * walk
                + 0.263 * call
                + 0.176 * sway
                + 0.917 * third
                - 0.083 * recover
                + 0.283 * flinch
                + 0.163 * seal
                + 0.11 * shame
            ),
        ) @ Q(
            X,
            -0.041
            + 0.091 * cos(p + s)
            + 0.397 * s * walk * cos(p)
            - 0.819 * call
            - 0.086 * sway
            + 0.173 * third
            - 0.293 * recover
            + 0.159 * flinch
            - 0.639 * seal
            - 0.193 * shame,
        )
        low = Q(
            Z,
            -s
            * (
                0.06
                + 0.074 * sin(p + s)
                + 0.637 * call
                + 0.185 * sway
                - 0.114 * third
                + 0.337 * recover
                + 0.236 * flinch
                + 0.537 * seal
                - 0.084 * shame
            ),
        ) @ Q(
            X,
            -0.216
            + 0.093 * cos(p + s)
            - 0.154 * walk
            - 0.826 * call
            - 0.19 * sway
            + 0.106 * third
            - 0.735 * recover
            - 0.173 * flinch
            - 0.897 * seal
            + 0.09 * shame,
        )
        key(f"Arm.{s}", upper)
        key(f"Forearm.{s}", low)
        key(
            f"Hand.{s}",
            Q(
                X,
                0.096 * sin(p + s)
                - 0.792 * call
                - 0.134 * sway
                + 0.271 * third
                + 0.384 * recover
                - 0.376 * flinch
                - 0.628 * seal
                + 0.281 * shame,
            )
            @ Q(
                Z,
                s
                * (
                    0.119
                    + 0.711 * call
                    - 0.411 * third
                    - 0.339 * recover
                    + 0.278 * seal
                    + 0.149 * shame
                ),
            ),
        )
        key(
            f"Fingers.{s}",
            Q(
                Y,
                s
                * (
                    0.174
                    + 0.157 * sin(p + s)
                    + 0.303 * walk
                    - 0.276 * call
                    + 0.432 * sway
                    + 0.719 * third
                    + 0.517 * recover
                    + 0.183 * flinch
                    - 0.25 * seal
                    - 0.114 * shame
                ),
            ),
        )
    # The forged vote crosses last, with two lines leading back to his belt.
    q = Q(
        X,
        -0.159
        + 0.098 * cos(p)
        - 0.141 * walk
        + 0.148 * first
        - 0.398 * second
        - 0.287 * snatch
        + 0.259 * flinch
        - 0.277 * duck
        - 0.139 * write
        + 0.153 * deny
        - 0.328 * kneel,
    ) @ Q(
        Y,
        0.142 * sin(2 * p)
        + 0.26 * walk * cos(p)
        - 0.183 * first
        + 0.274 * second
        - 0.329 * snatch
        - 0.261 * flinch
        + 0.257 * deny
        + 0.112 * shame,
    )
    goal = V((0, -1.712, 1.137))
    shift = V(
        (
            0.021 * sin(p),
            -0.039 * walk - 0.065 * second - 0.083 * duck - 0.11 * kneel,
            0.041 * walk - 0.123 * snatch - 0.096 * shame,
        )
    )
    key("Gauntlet", q.slerp(Q(X, -pi / 2), third), shift.lerp(goal - cuff - off, third))
    key(
        "Vote",
        Q(
            Y,
            0.092 * sin(p)
            + 0.271 * walk
            + 0.38 * first
            + 0.61 * second
            + 0.503 * snatch
            + 0.291 * flinch
            + 0.118 * deny
            + 0.307 * shame,
        ).slerp(Q(), third),
    )


bake(rig, (117, 41, 85, 25, 124, 94), pose)
