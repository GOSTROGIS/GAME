"""Olo Bestwick. Dinner Bell.
Blender 4.3.2 -- olobestwick.py -- olo_bestwick/model.glb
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
rng = random.Random(6847)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Olo Bestwick", bpy.data.armatures.new("Bitter Guard")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.187, 1.641))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.096 * s, 0.007, 0.985))
    k = V((0.146 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.172 * s, 0.011 + 0.077 * s, 0.091))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.206 * s, -0.067, 1.451))
    k = V((-0.361, -0.071, 1.117)) if s < 0 else V((0.421, -0.132, 1.271))
    h = V((-0.174, -0.277, 1.303)) if s < 0 else V((0.496, -0.296, 1.639))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    joint(
        f"Lock.{s}",
        head + X * 0.103 * s + Z * 0.171,
        head + X * 0.196 * s + Z * 0.094,
        "Head",
    )
joint("Hem", V((0, 0, 1.093)), V((0, 0, 0.847)), "Root")
joint("Sash", V((-0.103, -0.164, 1.047)), V((-0.094, -0.204, 0.612)), "Root")
joint("Bell", V((0.167, -0.129, 1.039)), V((0.211, -0.162, 0.876)), "Root")
joint("Beard", head + F * 0.126 + Z * 0.001, head + F * 0.169 - Z * 0.103, "Head")
pack = V((-0.103, 0.194, 1.427))
joint("Sack", pack, pack - Z * 0.418, "Chest")
scrolls = []
for j in range(13):
    a = j * 2.39996
    r = 0.257 * sqrt(j / 13)
    start = V((-0.199 + r * cos(a), 0.317 + 0.647 * r * sin(a), 1.532))
    end = start + V(
        (
            r * cos(a) * 0.68 - 0.027,
            0.052 + r * sin(a) * 0.57,
            0.329 + rand(0.026, 0.18),
        )
    )
    scrolls.append((start, end))
    joint(f"Appeal.{j}", start, start.lerp(end, 0.41), "Sack")
axis = V((-0.348, 0.073, 0.93)).normalized()
scroll = arms[1][2] + F * 0.048
ribbon = scroll + axis * 0.109 + F * 0.037
joint("Ribbon", ribbon, ribbon + F * 0.081 - Z * 0.117, "Hand.1")
joint("Petition", ribbon, ribbon + F * 0.119, "Hand.1")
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
            n = 256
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
            if label == "Porter tan":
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
    "Porter tan", (0.326, 0.152, 0.087), 0.019, 0.646, cloth="linen"
)
shade = surface("Freckle", (0.109, 0.033, 0.009))
rose = surface("Bite", (0.211, 0.061, 0.033))
crease = surface("Umber", (0.041, 0.009, 0.003))
black = surface("Pupil", (0.003, 0.001, 0.001))
white = surface("Old pearl", (0.364, 0.263, 0.177))
iris = surface("Pistachio", (0.119, 0.163, 0.066), 0.11, 0.281)
glint = surface("Streetlamp", (0.966, 0.812, 0.572), light=0.819)
silver = surface("Bright curl", (0.301, 0.073, 0.017), 0.073, 0.431)
ash = surface("Sideburn", (0.049, 0.009, 0.001))
beard = surface("Red lock", (0.177, 0.026, 0.003), 0.084, 0.526)
gold = surface("Old gold", (0.356, 0.211, 0.059), 0.771, 0.337, cloth="iron")
rim = surface("Worn gilt", (0.527, 0.379, 0.141), 0.827, 0.33)
soot = surface("Alter iron", (0.023, 0.017, 0.01), 0.576, 0.432)
steel = surface("Salt Watch", (0.236, 0.217, 0.184), 0.738, 0.388)
wood = surface("Saddle", (0.067, 0.026, 0.009), 0.097, 0.449, cloth="linen")
leather = surface("Heel", (0.124, 0.043, 0.019), 0.2, 0.546)
gray = surface("Cinder stain", (0.095, 0.061, 0.033), 0.073, 0.693)
wool = surface("Sackcloth", (0.167, 0.114, 0.07), 0.059, 0.731, cloth="linen")
cloth = surface("Dirty linen", (0.419, 0.296, 0.169), 0.043, 0.699, cloth="linen")
silk = surface("Hook blue", (0.013, 0.036, 0.044), 0.08, 0.653, cloth="linen")
rust = surface("Livery", (0.183, 0.033, 0.009), 0.076, 0.636, cloth="linen")
cord = surface("Waxed hemp", (0.264, 0.136, 0.046), 0.082, 0.534)
lace = surface("New wraps", (0.531, 0.404, 0.247), 0.107, 0.647)
reed = surface("Burlap", (0.169, 0.084, 0.031), 0.106, 0.766, cloth="linen")
paper = surface("Rag stock", (0.567, 0.398, 0.217), 0.056, 0.681)
ink = surface("Gall", (0.099, 0.031, 0.009))
red = surface("Seal ribbon", (0.224, 0.004, 0.003), 0.074, 0.431)
wax = surface("King's wax", (0.364, 0.017, 0.004), 0.121, 0.282)
light = surface("Final ruling", (0.967, 0.224, 0.017), 0.11, 0.316, 1.76)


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


# One continuous surface from throat to temples, with a convex chin,
# a narrow high bridge and local hollows under the cheekbones.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.042, 0.001, 0.004, 0.081),
        (-0.03, 0.032, 0.042, 0.069),
        (-0.003, 0.066, 0.083, 0.041),
        (0.052, 0.076, 0.092, 0.018),
        (0.116, 0.103, 0.127, -0.002),
        (0.19, 0.107, 0.138, -0.009),
        (0.221, 0.075, 0.095, -0.011),
        (0.244, 0.041, 0.062, -0.007),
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
        0.019 * g(x, 0, 0.046) * g(z, -0.013, 0.029)
        + 0.013 * g(x, 0, 0.052) * g(z, 0.039, 0.03)
        + 0.018 * g(a, 0.064, 0.026) * g(z, 0.085, 0.018)
        - 0.017 * g(a, 0.061, 0.021) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.023 * g(a, 0.037, 0.028) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.053 * g(x, 0, 0.013) * g(z, 0.102, 0.049)
        + 0.038 * g(x, 0.009, 0.015) * g(z, 0.076, 0.013)
        + 0.027 * g(a, 0.021, 0.011) * g(z, 0.068, 0.009)
        - 0.006 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.016, 0.065, 0.0008)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width - 0.0061 * t + 0.0112 * v * width**0.77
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
        t = 0.512 + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0112
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0093, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.136
            + 0.018 * sin(pi * t)
            - 0.009 * t
            + 0.007 * s
            + 0.005 * sin(t * pi)
            + s * 0.00047,
            0.0036,
        )

    line(
        brow,
        lambda t: 0.0054 * (1 - 0.748 * t) * (0.36 + 0.64 * ease(t * 9)),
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
            rng.choice([silver, beard, ash]),
            7,
            4,
        )
    for i in range(3):
        line(
            lambda t: skin_at(
                (0.061 + 0.021 * t) * s,
                0.113 - (i + 0.2) * 0.0043 + (1 - i) * 0.009 * t,
                0.0004,
            ),
            lambda t: 0.00041 * (1 - 0.70 * t),
            face,
            shade,
            12,
            4,
        )
    line(
        lambda t: skin_at((0.022 + 0.024 * t) * s, 0.067 - 0.061 * t, 0.0003),
        lambda t: 0.00068 * sin(pi * t),
        face,
        shade,
        16,
        4,
    )
    e = head + X * 0.096 * s + Z * 0.077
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
for i in range(5):
    line(
        lambda t: skin_at(
            0.113 * (t - 0.5),
            0.159 + 0.009 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    x = (t - 0.5) * 0.084
    return skin_at(
        x,
        0.024
        + 0.00083 * cos(9 * t)
        + 0.009 * (x / 0.039) ** 2
        + 0.005 * x / 0.039
        + 0.001 * sin(7 * t),
        0.0031,
    )


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0036 * j,
        lambda t: (0.0018 if j == 0 else 0.0043) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
for s in sides:
    for j in range(3):
        line(
            lambda t: skin_at(
                s * (0.023 + 0.037 * t),
                0.087 - 0.013 * sin(pi * t) - 0.006 * j,
                0.00054,
            ),
            lambda t: 0.0013 * sin(pi * t),
            face,
            shade,
            13,
            5,
        )
        line(
            lambda t: skin_at(
                s * (0.025 + 0.043 * t), 0.076 - 0.069 * t + 0.006 * j, 0.00053
            ),
            lambda t: 0.0011 * sin(pi * t),
            face,
            shade,
            14,
            5,
        )
    for i in range(87):
        z = rand(0.052, 0.226)
        x = rand(0.001, min(0.074, breadth(z)[0] * 0.91)) * s
        stud(
            skin_at(x, z, 0.00041),
            rand(0.00063, 0.0019),
            face,
            shade if i % 5 else rose,
            5,
        )
    # Wisps curling from either side of a bare crown.
    w = group(f"Lock.{s}")
    for i in range(57):
        a = 0.919 + 2.31 * i / 57
        p = skull(0.201 - 0.016 * cos(a * 9) + rand(-0.017, 0.016), s * a)
        n = V((s * sin(a), -cos(a), 0))
        length = rand(0.104, 0.241)
        offset = rand(0.039, 0.084)

        def strand(t):
            return (
                p
                + n * (offset * sqrt(t) + 0.007 * sin(21 * t + a))
                + X * 0.012 * sin(22 * t + a)
                - Z * (length * t - 0.013 * sin(17 * t + a))
            )

        line(
            strand,
            lambda t: 0.0081 * (1 - 0.984 * t),
            w,
            ash if i % 2 else beard,
            21,
            5,
        )
        line(lambda t: strand(t) + n * 0.006 - Z * 0.002, 0.0012, w, silver, 21, 4)
    for i in range(31):
        a = 0.868 + i * 0.02
        p = skull(rand(0.183, 0.214), s * a)
        q = p + V((s * rand(0.047, 0.118), rand(-0.032, 0.056), rand(-0.037, 0.046)))
        arc(
            [p, p.lerp(q, 0.43) + Z * 0.018, q - Z * 0.033],
            lambda t: 0.0018 * (1 - t),
            w,
            beard,
            9,
            4,
        )
for j in range(38):
    z = 0.182 + 0.055 * j / 38
    line(
        lambda t: skull(z + 0.006 * sin(t * 6), 1.272 + 0.913 * t) + X * 0.0011,
        0.00081,
        face,
        beard,
        9,
        4,
    )
w = group("Beard")
for i in range(33):
    a = tau * i / 33
    s = 1 if cos(a) > 0 else -1
    p = skin_at(0.028 * cos(a), -0.009 + 0.011 * sin(a), 0.002)
    q = p + F * 0.049 - Z * rand(0.071, 0.136) + X * (s * 0.017 - 0.024 * cos(a))
    arc(
        [p, p + F * 0.022 - Z * 0.021, p.lerp(q, 0.71) + Z * 0.007, q],
        lambda t: 0.005 * (1 - t),
        w,
        beard if i % 3 else silver,
        11,
        5,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.076 - 0.116 * t, 1.383 + 0.313 * t)),
    lambda t: 0.091 - 0.022 * t + 0.009 * cos(21 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.31) / 0.551)),
    skin,
    22,
    21,
)


def tunic(t, q):
    z, x, y, d = profile(
        [
            (0.741, 0.307, 0.277, 0.003),
            (0.872, 0.263, 0.217, 0.012),
            (1.054, 0.198, 0.151, -0.01),
            (1.132, 0.228, 0.178, -0.013),
            (1.29, 0.218, 0.172, -0.041),
            (1.429, 0.24, 0.171, -0.067),
            (1.509, 0.142, 0.131, -0.093),
        ],
        t,
    )
    a = tau * q
    r = 0.013 * cos(a * 19 + 7 * t) + 0.009 * sin(9 * a - 16 * t)
    return V(
        (
            (x + r) * sin(a),
            d - (y + r) * cos(a),
            z + 0.028 * sin(23 * a) * max(0, 1 - 4 * t),
        )
    )


def weave(t):
    return (
        mix("Hem", "Root", ease(t / 0.329))
        if t < 0.37
        else mix("Root", "Chest", ease((t - 0.379) / 0.239))
    )


grid(29, 77, lambda t, q: (tunic(t, q), weave(t), (t, q)), wool)
for i in (0, 4, 8, 13):
    q = i / 17
    line(lambda t: tunic(t, q), 0.005, weave, gray, 31, 5)
    for j in range(24):
        t = 0.03 + 0.039 * j
        line(
            lambda v: tunic(t + 0.017 * v, q + 0.019 * (v - 0.5)),
            0.0024,
            weave(t),
            cloth,
            6,
            4,
        )
for i in range(57):
    p = tunic(0, i / 57)
    l = rand(0.011, 0.034)
    line(
        lambda t: p - Z * l * t + X * 0.003 * sin(10 * t),
        lambda t: 0.0028 * (1 - t),
        group("Hem"),
        cloth,
        6,
        4,
    )
for j in range(4):
    line(
        lambda q: tunic(0.287 + 0.039 * j + 0.028 * sin(12 * q + j), q),
        0.024,
        hip,
        rust,
        57,
        8,
    )
w = group("Sash")
for i in range(2):

    def fold(t, q):
        return V(
            (
                -0.102 - 0.047 * i + 0.071 * (q - 0.5) + 0.017 * cos(11 * t + i),
                -0.19 - 0.123 * t + 0.015 * cos(13 * q + 8 * t),
                1.066 - t * (0.291 + 0.143 * i + 0.039 * cos(13 * q)),
            )
        )

    grid(21, 13, lambda t, q: (fold(t, q), w, (q, t)), rust)
    for q in (0.03, 0.97):
        line(lambda t: fold(t, q), 0.003, w, leather, 19, 5)
oval(V((-0.109, -0.19, 1.051)), X * 0.071, Y * 0.049, Z * 0.057, rust, hip, 15, 9)
w = group("Bell")
c = V((0.17, -0.149, 0.992))
loop(c, X * 0.019, Z * 0.041, 0.007, w, gold)
line(
    lambda t: c - Z * (0.033 + 0.103 * t),
    lambda t: 0.031 + 0.021 * t + 0.016 * t**4,
    w,
    gold,
    15,
    21,
)
ring(c - Z * 0.136, Z, 0.066, w, rim, 0.006)
stud(c - Z * 0.146, 0.018, w, soot, 12)


def hood(t, q):
    a = tau * q
    r = 0.183 + 0.081 * t + 0.019 * sin(19 * a - 4 * t)
    return V(
        (
            r * sin(a),
            -0.069 - 0.932 * r * cos(a),
            1.491 + 0.129 * t - 0.128 * cos(a) - 0.071 * t * t + 0.013 * sin(13 * a),
        )
    )


grid(14, 59, lambda t, q: (hood(t, q), body, (t, q)), silk)
for j in (0, 0.641, 1):
    line(lambda v: hood(j, v), 0.018, body, silk, 53, 7)
for j in range(32):
    stud(hood(0.941, j / 32), 0.0048, body, gray, 6)


def strap(t, q):
    p = path(
        [
            V((-0.223, -0.099, 1.027)),
            V((-0.184, -0.23, 1.297)),
            V((-0.239, -0.17, 1.493)),
            V((-0.239, -0.061, 1.572)),
            V((-0.271, 0.103, 1.511)),
        ],
        t,
    )
    return p + X * (q - 0.5) * 0.093


grid(29, 6, lambda t, q: (strap(t, q), body, (q, t)), wood)
for q in (0.061, 0.946):
    line(lambda t: strap(t, q), 0.0041, body, leather, 29, 5)
for i in range(23):
    stud(strap(i / 23, 0.923), 0.0033, body, cord)
p = V((0.145, -0.211, 1.356))


def shield(t, q):
    return p + X * (q - 0.5) * 0.121 * (1 - 0.959 * t**3) - Z * (t - 0.5) * 0.141


grid(12, 4, lambda t, q: (shield(t, q), body, (q, t)), wood)
for s in sides:
    line(lambda t: shield(t, 0.5 + 0.5 * s), 0.004, body, gold, 14, 5)
    c = p + X * 0.032 * s + F * 0.012
    line(lambda t: c + Z * (t - 0.5) * 0.089, 0.014, body, steel, 5, 7)
    ring(c + Z * 0.039, Z, 0.014, body, steel, 0.004, 9)
arc(
    [p - X * 0.029 + F * 0.009, p + Z * 0.017 + F * 0.011, p + X * 0.029 + F * 0.009],
    0.011,
    body,
    steel,
    14,
    6,
)
for j in range(5):
    line(
        lambda t: p + F * 0.012 + X * 0.008 * (j - 2) - Z * 0.033 * t,
        0.0018,
        body,
        gold,
        6,
        4,
    )
for i in range(2):
    c = tunic(0.781 - 0.108 * i, 0.981) + F * 0.011
    oval(c, X * 0.031, Y * 0.008, Z * 0.031, gold, body, 17, 9)
    loop(c + F * 0.008, X * 0.027, Z * 0.027, 0.003, body, rim, 19)
    for j in range(8):
        line(
            lambda t: c
            + F * 0.008
            + V((cos(j * tau / 8), 0, sin(j * tau / 8))) * 0.023 * t,
            0.0022,
            body,
            rim,
            3,
            4,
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
    oval(a, X * r0, Y * r0, Z * r0, m, w, 18, 11)
    line(lambda q: at(0.946, q), 0.007, w, gray, 25, 6)
    return at


for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")

    def knee(t, q):
        r = 0.111 + 0.018 * sin(13 * q * tau + 5 * t) + 0.018 * sin(7 * t)
        return a.lerp(k, t) + r * V((sin(tau * q), -cos(tau * q), 0))

    grid(19, 44, lambda t, q: (knee(t, q), w, (q, t)), wood)
    ring(k, k - a, 0.099, w, leather, 0.022, 21)
    w = group(f"Shin.{s}")
    line(
        lambda t: k.lerp(h, t),
        lambda t: 0.049 + 0.022 * sin(pi * t) + 0.008 * cos(6 * t),
        w,
        skin,
        19,
        17,
    )
    oval(k, X * 0.07, Y * 0.078, Z * 0.083, skin, w, 17, 10)
    for j in range(8):

        def strip(t, q):
            r = 0.076 - 0.0038 * j + 0.003 * cos(tau * t * 5 + j)
            return k.lerp(
                h, 0.533 + 0.066 * j + 0.071 * q + 0.029 * sin(tau * t + j)
            ) + r * V((sin(tau * t), -cos(tau * t), 0))

        grid(21, 4, lambda t, q: (strip(t, q), w, (q, t)), cloth if j % 3 else lace)
        line(lambda t: strip(t, 0), 0.0026, w, gray, 22, 4)
    w = group(f"Foot.{s}")
    ahead = (F + s * 0.261 * X).normalized()
    right = Z.cross(ahead)

    def shoe(t, q):
        d, x, z, r = profile(
            [
                (-0.079, 0.001, 0.069, 0.001),
                (-0.068, 0.052, 0.071, 0.068),
                (0.003, 0.068, 0.076, 0.076),
                (0.074, 0.069, 0.051, 0.049),
                (0.164, 0.082, 0.044, 0.043),
                (0.21, 0.068, 0.037, 0.036),
                (0.243, 0.041, 0.034, 0.031),
                (0.253, 0.003, 0.023, 0.002),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(q * tau)
            + Z * (max(0.0028, z + r * sin(q * tau)) - 0.091)
        )

    grid(28, 21, lambda t, q: (shoe(t, q), w, (q, t)), cloth)
    for i in range(9):

        def wrap(t, q):
            p = shoe(
                0.093 + 0.087 * i + 0.097 * t + 0.048 * cos(q * tau + i), q
            ) + Z * (0.005 * sin(q * tau))
            p.z = max(0.0003, p.z)
            return p

        grid(6, 19, lambda t, q: (wrap(t, q), w, (q, t)), lace if i % 3 else cloth)
        line(lambda q: wrap(0, q * 0.491), 0.0019, w, gray, 13, 4)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.107, 0.081, w, wool)
    for j in range(4):
        ring(a.lerp(k, 0.364 + 0.152 * j), k - a, 0.093 - j * 0.003, w, wool, 0.022, 21)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.068, 0.043, w, skin)
    for j in range(4):
        ring(
            k.lerp(h, 0.017 + 0.081 * j), h - k, 0.096 - 0.004 * j, w, cloth, 0.019, 17
        )
    u, v = axes(h - k)
    for i in range(6):
        a0 = tau * i / 6
        line(
            lambda t: k.lerp(h, t)
            + (0.071 - 0.029 * t) * (u * cos(a0 + 0.219 * t) + v * sin(a0 + 0.219 * t)),
            lambda t: 0.0036 * (1 - 0.71 * t),
            w,
            shade if i % 3 == 2 else skin,
            13,
            4,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.056, Y * 0.038, Z * 0.064, skin, w, 15, 9)
    for i in range(4):
        p = h + Z * (0.026 * i - 0.038)
        if s > 0:
            pts = [
                p,
                p + X * 0.033 + F * 0.041,
                p + F * 0.079 - X * 0.007,
                p + F * 0.064 - X * 0.061,
            ]
        else:
            pts = [
                p,
                p - X * 0.039 + F * 0.014,
                p - X * 0.023 + F * 0.041,
                p + X * 0.052 + F * 0.021,
                p + X * 0.058 - F * 0.023,
            ]
        arc(pts, lambda t: 0.014 - 0.004 * t, w, skin, 14, 7)
        oval(pts[-1] + F * 0.006, X * 0.009, Y * 0.003, Z * 0.007, lace, w, 8, 5)
    arc(
        [
            h - Z * 0.031,
            h - X * 0.061 * s + F * 0.026,
            h - X * 0.046 * s + F * 0.064 + Z * 0.046,
        ],
        0.018,
        w,
        skin,
    )
# Ragged ochre load, patched after the last crossing.
w = group("Sack")


def sack(t, q):
    z, x, y, d = profile(
        [
            (0.784, 0.141, 0.067, 0.286),
            (0.879, 0.303, 0.244, 0.323),
            (1.158, 0.351, 0.306, 0.304),
            (1.437, 0.373, 0.264, 0.317),
            (1.611, 0.332, 0.237, 0.313),
            (1.738, 0.27, 0.184, 0.299),
        ],
        t,
    )
    a = tau * q
    r = 0.012 * cos(19 * a + 7 * t) + 0.006 * sin(9 * a - 11 * t)
    return V(
        (-0.171 + (x + r) * sin(a), d - (y + r) * cos(a), z + 0.024 * sin(15 * a) * t)
    )


grid(34, 68, lambda t, q: (sack(t, q), w, (t, q)), reed)
oval(V((-0.164, 0.316, 0.794)), X * 0.195, Y * 0.117, Z * 0.061, reed, w, 24, 9)
oval(V((-0.177, 0.309, 1.69)), X * 0.286, Y * 0.189, Z * 0.067, wood, w, 23, 9)
for i in range(6):
    line(lambda t: sack(t, i / 6), 0.0037, w, gray, 32, 5)
    for j in range(12):
        line(
            lambda q: sack(0.047 + j * 0.079 + 0.013 * q, i / 6 + 0.026 * (q - 0.5)),
            0.0033,
            w,
            cord,
            5,
            4,
        )
line(lambda v: sack(0.991, v), 0.012, w, cord, 63, 5)
for i, j in ((0.61, 0.388), (0.218, 0.556), (0.488, 0.727)):

    def patch(t, v):
        return (
            sack(i + 0.131 * t + 0.016 * v, j + 0.078 * v + 0.014 * t)
            + V((sin(tau * j), -cos(tau * j), 0)) * 0.009
        )

    grid(9, 7, lambda t, v: (patch(t, v), w, (t, v)), rust if j > 0.7 else wood)
    for k in range(7):
        for u in (0, 1):
            line(
                lambda t: patch(k / 7 + 0.034 * t, u + 0.167 * (t - 0.5)),
                0.0038,
                w,
                cloth,
                5,
                4,
            )
            line(
                lambda t: patch(u + 0.117 * (t - 0.5), k / 7 + 0.051 * t),
                0.0038,
                w,
                cloth,
                5,
                4,
            )


def petition(a, b, r, w, seal=True):
    d = (b - a).normalized()
    u = d.cross(F).normalized()
    v = d.cross(u)

    def roll(t, q):
        angle = tau * q
        return (
            a.lerp(b, t)
            + r * (1.011 + 0.091 * cos(8 * t)) * (u * cos(angle) + v * sin(angle))
            + d * 0.006 * cos(angle * 7) * t
        )

    grid(11, 21, lambda t, q: (roll(t, q), w, (t, q)), paper)
    for p in (a, b):
        line(
            lambda t: p + r * (1 - 0.847 * t) * (u * cos(15 * t) + v * sin(15 * t)),
            0.0046,
            w,
            cloth,
            42,
            4,
        )
    line(lambda t: roll(t, 0.067), 0.0029, w, ink, 13, 4)
    c = a.lerp(b, 0.683)
    for j in range(2):
        ring(c + d * 0.011 * j, d, r * 0.994, w, red, 0.0076, 17)
    if seal:
        p = c + F * r
        oval(p, X * 0.029, Y * 0.012, Z * 0.028, wax, w, 13, 8)
        loop(p + F * 0.01, X * 0.021, Z * 0.022, 0.003, w, red, 13)
        stud(p + F * 0.014, 0.008, w, gold)


for j, (a, b) in enumerate(scrolls):
    petition(a, b, 0.044, group(f"Appeal.{j}"))
petition(V((-0.36, 0.331, 1.444)), V((-0.589, 0.371, 1.582)), 0.058, w, False)
petition(V((-0.176, 0.393, 1.081)), V((-0.563, 0.321, 0.917)), 0.041, w, False)
petition(scroll - axis * 0.169, scroll + axis * 0.236, 0.039, group("Hand.1"), False)
w = group("Ribbon")
for j in sides:
    arc(
        [
            ribbon,
            ribbon + X * 0.065 * j - Z * 0.021,
            ribbon + X * 0.089 * j - Z * 0.126 + Y * 0.024,
            ribbon + X * 0.097 * j - Z * (0.22 - 0.017 * j),
        ],
        lambda t: 0.011 - 0.006 * t,
        w,
        red,
        16,
        6,
    )
w = group("Petition")
oval(ribbon, X * 0.046, Y * 0.013, Z * 0.046, wax, w, 18, 8)
loop(ribbon + F * 0.011, X * 0.039, Z * 0.039, 0.0043, w, light, 21)
for j in range(3):
    line(
        lambda t: ribbon
        + F * 0.016
        + X * 0.019 * (j - 1)
        + Z * (t - 0.5) * (0.039 if j == 1 else 0.048),
        0.0036,
        w,
        rim,
        4,
        5,
    )
line(
    lambda t: ribbon + F * 0.016 + X * 0.041 * (t - 0.5) + Z * 0.011,
    0.003,
    w,
    rim,
    5,
    4,
)
mesh.finish("Dinner Bell")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    warn = cue(2, 13, 17, 29)
    bell = cue(8, 22, 24, 37)
    startle = cue(19, 29, 32, 39)
    pull = cue(24, 35, 38, 46)
    serve = cue(36, 46, 51, 65)
    letter = cue(39, 48, 48, 66)
    retreat = cue(51, 64, 69, 86)
    hit = beat("Hit", 0.014, 0.139, 0.216, 0.516)
    wince = beat("Hit", 0.187, 0.497, 0.631, 0.978)
    ring1 = beat("Victory", 0.022, 0.172, 0.223, 0.367)
    ring2 = beat("Victory", 0.197, 0.353, 0.403, 0.528)
    show = beat("Victory", 0.381, 0.572, 0.673, 0.807)
    grin = beat("Victory", 0.621, 0.807, 0.866, 0.986)
    drop = beat("Yield", 0.028, 0.476)
    hunch = beat("Yield", 0.354, 0.937)
    off = V(
        (
            0.024 * cos(p)
            + 0.049 * walk * cos(p)
            + 0.071 * warn
            - 0.093 * bell
            + 0.061 * startle
            + 0.109 * pull
            - 0.126 * serve
            + 0.097 * retreat
            - 0.119 * hit
            + 0.082 * wince
            - 0.074 * ring1
            + 0.098 * ring2
            - 0.084 * show
            + 0.066 * grin
            - 0.121 * drop,
            0.016 * sin(p)
            + 0.04 * warn
            - 0.068 * bell
            + 0.036 * startle
            + 0.086 * pull
            - 0.152 * serve
            + 0.074 * retreat
            + 0.093 * hit
            - 0.097 * wince
            - 0.049 * ring1
            + 0.04 * ring2
            + 0.067 * show
            - 0.049 * grin
            + 0.113 * hunch,
            -0.066
            - 0.024 * cos(p)
            - 0.084 * walk
            - 0.047 * walk * cos(2 * p)
            - 0.073 * warn
            - 0.101 * bell
            + 0.041 * startle
            - 0.056 * pull
            - 0.158 * serve
            - 0.076 * retreat
            - 0.091 * hit
            - 0.176 * wince
            - 0.086 * ring1
            - 0.112 * ring2
            + 0.048 * show
            - 0.103 * grin
            - 0.193 * drop
            - 0.187 * hunch,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.113 * sin(2 * p)
        + 0.177 * walk * cos(p)
        - 0.113 * warn
        + 0.231 * bell
        - 0.217 * startle
        + 0.13 * pull
        - 0.27 * serve
        + 0.21 * retreat
        - 0.183 * hit
        + 0.164 * wince
        + 0.196 * ring1
        - 0.249 * ring2
        + 0.149 * show
        - 0.214 * grin
        - 0.218 * hunch
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.204 * F * cos(phase) + 0.161 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.237 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Lock.{s}",
            Q(X, 0.081 * sin(2 * phase) + 0.531 * wave)
            @ Q(
                Y,
                0.049 * cos(p)
                - s
                * (
                    0.131 * walk
                    + 0.072 * warn
                    + 0.184 * startle
                    + 0.206 * serve
                    + 0.196 * hit
                    + 0.179 * show
                    + 0.157 * hunch
                ),
            ),
        )
    key(
        "Hem",
        Q(
            X,
            -0.029
            - 0.177 * walk
            - 0.132 * bell
            - 0.184 * serve
            - 0.071 * hit
            - 0.157 * wince
            - 0.192 * ring2
            - 0.262 * drop,
        )
        @ Q(Y, 0.406 * wave),
    )
    key(
        "Sash",
        Q(Y, 0.84 * wave)
        @ Q(
            X,
            -0.198
            + 0.108 * sin(p)
            - 0.257 * walk
            - 0.199 * bell
            - 0.317 * serve
            - 0.187 * hit
            - 0.263 * wince
            - 0.229 * ring1
            - 0.367 * ring2
            - 0.31 * drop,
        ),
    )
    key(
        "Bell",
        Q(
            Y,
            -0.14
            + 0.829 * wave
            - 0.37 * warn
            - 0.691 * bell
            + 0.246 * startle
            - 0.327 * serve
            - 0.281 * hit
            - 0.611 * ring1
            - 0.532 * ring2
            - 0.213 * hunch,
        )
        @ Q(
            X,
            -0.234
            + 0.116 * cos(p)
            - 0.249 * walk
            - 0.547 * bell
            - 0.313 * serve
            - 0.267 * hit
            - 0.383 * wince
            - 0.461 * ring1
            - 0.613 * ring2
            - 0.319 * hunch,
        ),
    )
    bend = Q(
        Z,
        0.083 * cos(p)
        - 0.173 * walk * cos(p)
        - 0.237 * warn
        + 0.236 * bell
        - 0.148 * startle
        + 0.559 * pull
        - 0.563 * serve
        + 0.296 * retreat
        - 0.412 * hit
        + 0.217 * wince
        + 0.274 * ring1
        - 0.329 * ring2
        + 0.23 * show
        - 0.317 * grin
        + 0.293 * hunch,
    ) @ Q(
        X,
        0.081
        + 0.031 * sin(p)
        + 0.193 * walk
        - 0.104 * warn
        + 0.216 * bell
        - 0.116 * startle
        - 0.276 * pull
        + 0.281 * serve
        - 0.163 * retreat
        - 0.341 * hit
        + 0.397 * wince
        + 0.184 * ring1
        + 0.079 * ring2
        - 0.203 * show
        + 0.269 * grin
        + 0.619 * hunch,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.187
            + 0.179 * sin(p)
            + 0.172 * walk * cos(p)
            + 0.463 * warn
            - 0.179 * bell
            + 0.177 * startle
            - 0.689 * pull
            + 0.296 * serve
            - 0.261 * retreat
            + 0.469 * hit
            - 0.386 * wince
            - 0.219 * ring1
            + 0.287 * ring2
            - 0.537 * show
            + 0.417 * grin
            - 0.517 * hunch,
        )
        @ Q(
            X,
            -0.219
            + 0.066 * cos(p)
            - 0.172 * walk
            + 0.19 * warn
            + 0.227 * bell
            - 0.239 * startle
            - 0.029 * pull
            - 0.231 * serve
            + 0.247 * retreat
            + 0.154 * hit
            + 0.272 * wince
            + 0.164 * ring1
            + 0.114 * ring2
            - 0.183 * show
            + 0.157 * grin
            + 0.326 * hunch,
        )
        @ Q(Y, -0.253 + 0.639 * wave),
    )
    key(
        "Beard",
        Q(Y, 0.47 * wave)
        @ Q(
            X,
            0.066 * sin(2 * p)
            + 0.184 * walk
            - 0.116 * warn
            + 0.217 * bell
            - 0.139 * pull
            + 0.196 * serve
            - 0.209 * hit
            + 0.129 * wince
            - 0.103 * show
            + 0.246 * hunch,
        ),
    )
    key(
        "Sack",
        Q(Y, 0.33 * wave)
        @ Q(
            X,
            0.041 * sin(p)
            + 0.091 * walk
            + 0.086 * bell
            - 0.094 * pull
            + 0.149 * serve
            - 0.091 * hit
            + 0.116 * wince
            + 0.073 * ring1
            - 0.087 * show
            + 0.138 * hunch,
        ),
        Z
        * (
            0.014 * cos(2 * p)
            + 0.032 * walk
            + 0.039 * startle
            + 0.042 * serve
            + 0.054 * hit
            + 0.063 * ring2
            + 0.074 * show
        ),
    )
    for j in range(13):
        phase = j * 2.399
        key(
            f"Appeal.{j}",
            Q(Y, 0.049 * sin(2 * p + phase) + 0.151 * wave)
            @ Q(
                X,
                0.037 * cos(p + phase)
                + 0.078 * walk
                - 0.029 * bell
                + 0.057 * startle
                - 0.107 * serve
                + 0.046 * hit
                - 0.049 * ring2
                + 0.063 * show,
            ),
            Z
            * (
                0.008 * sin(p + phase)
                + 0.029 * walk
                + 0.041 * startle
                + 0.064 * serve
                + 0.039 * hit
                + 0.041 * show
            ),
        )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = chest + bend @ (h - chest)
            q = bend @ Q(Y, 0.137 * wave)
        else:
            target = h + V(
                (
                    0.023 * sin(p)
                    - 0.034 * walk
                    - 0.167 * warn
                    + 0.041 * bell
                    + 0.122 * startle
                    + 0.071 * pull
                    - 0.306 * serve
                    + 0.106 * retreat
                    + 0.089 * hit
                    - 0.137 * wince
                    + 0.017 * ring1
                    - 0.143 * ring2
                    - 0.066 * show
                    - 0.173 * grin
                    - 0.053 * drop,
                    0.097 * walk * cos(p)
                    - 0.207 * warn
                    - 0.086 * bell
                    + 0.053 * startle
                    + 0.117 * pull
                    - 0.372 * serve
                    + 0.081 * retreat
                    + 0.076 * hit
                    - 0.164 * wince
                    - 0.127 * ring1
                    - 0.049 * ring2
                    - 0.129 * show
                    - 0.197 * grin
                    + 0.137 * hunch,
                    0.039 * cos(p)
                    - 0.197 * walk
                    - 0.129 * warn
                    - 0.376 * bell
                    - 0.129 * startle
                    + 0.113 * pull
                    - 0.371 * serve
                    + 0.094 * retreat
                    + 0.014 * hit
                    - 0.419 * wince
                    - 0.331 * ring1
                    - 0.279 * ring2
                    + 0.127 * show
                    - 0.261 * grin
                    - 0.567 * hunch,
                )
            )
            q = (
                Q(
                    Z,
                    0.263 * wave
                    - 0.417 * warn
                    + 0.369 * bell
                    + 0.276 * pull
                    - 0.391 * serve
                    + 0.324 * retreat
                    + 0.517 * hit
                    - 0.374 * wince
                    + 0.379 * ring1
                    - 0.391 * ring2
                    + 0.316 * grin
                    + 0.367 * hunch,
                )
                @ Q(
                    X,
                    0.113 * cos(p)
                    + 0.617 * walk
                    + 0.344 * warn
                    + 1.036 * bell
                    - 0.313 * startle
                    - 0.337 * pull
                    + 1.078 * serve
                    - 0.213 * retreat
                    - 0.343 * hit
                    + 0.78 * wince
                    + 1.083 * ring1
                    + 0.956 * ring2
                    - 0.273 * show
                    + 0.633 * grin
                    + 1.197 * hunch,
                )
                @ Q(
                    Y,
                    0.128 * sin(p)
                    + 0.283 * walk
                    + 0.174 * warn
                    - 0.396 * bell
                    + 0.713 * startle
                    + 0.69 * pull
                    - 0.456 * serve
                    + 0.28 * retreat
                    + 0.641 * hit
                    - 0.394 * wince
                    - 0.57 * ring1
                    - 0.817 * ring2
                    + 0.437 * show
                    - 0.737 * grin
                    + 1.027 * hunch,
                )
            )
            key(
                "Ribbon",
                q.inverted()
                @ Q(Y, 0.873 * wave)
                @ Q(
                    X,
                    -0.081
                    + 0.191 * cos(2 * p)
                    - 0.118 * walk
                    - 0.247 * bell
                    + 0.219 * startle
                    - 0.281 * serve
                    + 0.143 * hit
                    - 0.213 * ring2
                    + 0.17 * show
                    - 0.228 * hunch,
                ),
            )
            key(
                "Petition",
                Q(Y, 0.083 * sin(p) + 0.269 * wave + 1.526 * letter),
                (q.inverted() @ (V((0, -2.174, 1.208)) - target - off) - (ribbon - h))
                * letter,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.586 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
