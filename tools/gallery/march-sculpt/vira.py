"""Vira Axil. The Fourth Rest.
Blender 4.3.2 -- vira.py -- vira_axil/model.glb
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
rng = random.Random(8102)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Vira Axil", bpy.data.armatures.new("Counterpoint")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.748))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.109 * s, 0.007, 0.997))
    k = V((0.167 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")

    a = V((0.198 * s, 0.009, 1.51))
    k = V((0.477 * s, -0.067, 1.392 if s < 0 else 1.204))
    h = V((0.554 * s, -0.29, 1.701 if s < 0 else 1.313))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
    joint(f"Drape.{s}", k, k - 0.39 * Z, f"Arm.{s}")
    for j in range(6):
        base = h + F * (0.121 - 0.005 * (j - 2.5) ** 2) + X * 0.028 * (j - 2.5) * s
        joint(f"Digit.{s}.{j}", base, base + F * 0.069 - Z * 0.024, f"Hand.{s}")
chords = {}
for j in range(4):
    s = -1 if j < 2 else 1
    c = chords[j] = V(
        (
            s * (0.461 + 0.242 * (j % 2)),
            -0.458 + 0.076 * (j % 2),
            (1.07 if s < 0 else 0.712) - 0.218 * (j % 2),
        )
    )
    joint(f"Chord.{j}", c, c + Z * 0.161, "Root")
joint("Pipes", V((-0.139, -0.15, 1.194)), V((-0.2, -0.19, 0.933)), "Root")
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
            if label == "Cold blush":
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
    "Cold blush", (0.194, 0.103, 0.092), 0.087, 0.632, cloth="linen"
)
shade = surface("Quiet", (0.072, 0.027, 0.018))
rose = surface("Wine", (0.217, 0.031, 0.044))
crease = surface("Sealed", (0.048, 0.007, 0.012))
black = surface("Vacancy", (0.004, 0.001, 0.002))
white = surface("Bloodshot", (0.187, 0.061, 0.073))
iris = surface("Silent cry", (0.954, 0.027, 0.188), light=2.72)
glint = surface("Gleam", (0.953, 0.794, 0.763), light=0.971)
hair = surface("Kohl", (0.021, 0.009, 0.011))
ash = surface("Ash", (0.044, 0.015, 0.012))
gold = surface("Smoked copper", (0.207, 0.098, 0.08), 0.819, 0.338)
rim = surface("Copper tooth", (0.341, 0.193, 0.119), 0.774, 0.366)
soot = surface("Vamp", (0.022, 0.014, 0.023), 0.484, 0.371)
wood = surface("Trim", (0.059, 0.021, 0.024), 0.446, 0.511)
leather = surface("Fray", (0.099, 0.024, 0.046), 0.417, 0.427)
gray = surface("Selvage", (0.107, 0.062, 0.064), 0.357, 0.573)
wool = surface("Black damask", (0.024, 0.007, 0.015), 0.164, 0.61, cloth="linen")
silk = surface("Deep pleats", (0.012, 0.006, 0.009), 0.219, 0.583)
light = surface("First violin", (0.626, 0.008, 0.115), light=1.682)
iron = surface("Funeral jet", (0.028, 0.021, 0.027), 0.689, 0.324, cloth="iron")
bone = surface("Debtors", (0.412, 0.281, 0.239), rough=0.682)
azure = surface("Other voices", (0.041, 0.494, 0.614), 0.651, 0.273, 0.387)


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


face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.033, 0.001, 0.001, 0.095),
        (-0.029, 0.034, 0.035, 0.073),
        (-0.017, 0.057, 0.067, 0.043),
        (0.011, 0.063, 0.091, 0.024),
        (0.049, 0.087, 0.106, 0.007),
        (0.094, 0.111, 0.132, -0.003),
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
        0.023 * g(x, 0, 0.029) * g(z, -0.019, 0.013)
        + 0.014 * g(a, 0.01, 0.026) * g(z, 0.022, 0.026)
        + 0.019 * g(a, 0.064, 0.025) * g(z, 0.084, 0.018)
        - 0.009 * g(a, 0.073, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.017 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.031 * g(x, 0, 0.014) * g(z, 0.099, 0.044)
        + 0.023 * g(x, 0, 0.016) * g(z, 0.071, 0.013)
        + 0.016 * g(a, 0.016, 0.007) * g(z, 0.063, 0.009)
        + 0.004 * g(a, 0.006, 0.0023) * g(z, 0.042, 0.012)
        - 0.0019
        * g(z, 0.088 + 0.017 * ((a - 0.039) / 0.027) ** 2, 0.005)
        * g(a, 0.039, 0.027)
        - 0.0032 * g(a, 0.026 + 0.463 * (0.058 - z), 0.0041) * g(z, 0.027, 0.032)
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
        z = 0.111 + 0.00046 * width + 0.0091 * t + 0.0068 * v * width**0.77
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
        y = 0.146 + sin(tau * u) * r * v / 0.0072
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0103, 0.00063), (black, 0.0034, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.127 + 0.008 * sin(t * pi * 0.938) + 0.011 * t - 0.002 * cos(t * 7),
            0.0027,
        )

    line(brow, lambda t: 0.0047 * sin(0.16 + 2.98 * t) ** 0.65, face, hair, 21, 7)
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
    for j in range(2):

        def furrow(t):
            return skin_at(
                s * (0.018 + 0.052 * t),
                0.092 + 0.006 * t + 0.011 * (t - 0.38) ** 2 - 0.0037 * j,
                0.00037,
            )

        line(furrow, lambda t: 0.00061 * sin(t * pi), face, shade, 17, 5)
    for j in range(2):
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
    for i in range(5):
        p = skin_at(s * rand(0.031, 0.079), rand(0.057, 0.079), 0.00039)
        stud(p, rand(0.00047, 0.00123), face, shade)


def lips(t):
    return skin_at(
        0.092 * (t - 0.5),
        0.022 + 0.0012 * cos(11 * t) + 0.0098 * (2 * t - 1) ** 2,
        0.0029,
    )


for s in sides:
    grid(
        23,
        8,
        lambda t, v: (
            lips(t)
            + Z * s * v * (0.007 if s == 1 else 0.0097) * sin(t * pi) ** 0.72
            + F * (0.0027 * sin(v * pi) - 0.003 * v),
            face,
            (t, v),
        ),
        rose,
        s == 1,
    )
line(lips, lambda t: 0.0014 * sin(pi * t) ** 0.66, face, crease, 19, 5)
# Pins follow the crown curvature, spreading away from her temples.
for j in range(21):
    a = (j - 10) * tau / 21
    z = 0.189 + 0.025 * cos(a)
    p = skull(z, a)
    d = V((sin(a), -cos(a), 1.161 + 0.53 * cos(a))).normalized()
    stud(p, 0.009, face, gold, 9)
    line(
        lambda t: p + d * t * (0.107 + 0.056 * cos(a) + 0.011 * (j % 2)),
        lambda t: 0.0051 * (1 - t**1.8),
        face,
        iron,
        7,
        7,
    )
    if j % 2 == 0:
        stud(p + d * 0.027, 0.005, face, rim)
for s in sides:
    e = head + X * 0.103 * s + Z * 0.078
    arc(
        [
            e + F * 0.015 - Z * 0.01,
            e + F * 0.017 - X * s * 0.001 + Z * 0.007,
            e + F * 0.014 + X * s * 0.009 + Z * 0.019,
        ],
        0.0029,
        face,
        skin,
        9,
        5,
    )
    stud(e + F * 0.014 - Z * 0.022, 0.0041, face, gold)
    loop(head + X * 0.103 * s + Z * 0.041, X * 0.011, Z * 0.019, 0.002, face, rim, 13)
    for j in range(5):
        p = skin_at(s * (0.025 + 0.009 * j), 0.021 + 0.006 * j, 0.0016)
        line(
            lambda t: p
            + Z * 0.021 * (t - 0.51)
            + X * s * 0.007 * t
            + F * 0.001 * sin(t * pi),
            0.0013,
            face,
            iron,
            4,
            5,
        )
        stud(p + Z * 0.011 + X * s * 0.007, 0.0021, face, gold)
    for j in range(4):
        p = skin_at(s * (0.017 + 0.011 * j), 0.158, 0.0013)
        stud(p, 0.003, face, gold)
line(lambda t: lips(t) + F * 0.003, 0.0011, face, light)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.027 * t, 1.491 + 0.315 * t)),
    lambda t: 0.079 - 0.018 * sin(pi * t) - 0.031 * t**4,
    lambda t: mix("Chest", "Head", ease((t - 0.41) / 0.54)),
    skin,
    24,
    29,
)


def dress(t, v, s):
    e = ease((t - 0.27) / 0.359)
    k = ease((v - 0.77) / 0.23) * 0.5
    return ((f"Coat.{s}", (1 - k) * (1 - e)), (f"Coat.{-s}", k * (1 - e)), ("Root", e))


def skirt(t, v, s):
    z, x, y = profile(
        [
            (0.171, 0.574, 0.444),
            (0.31, 0.491, 0.403),
            (0.553, 0.427, 0.354),
            (0.751, 0.362, 0.292),
            (0.951, 0.263, 0.241),
            (1.079, 0.222, 0.198),
            (1.162, 0.182, 0.162),
        ],
        t,
    )
    a = 0.62 - 0.374 * t + (pi - 0.62 + 0.374 * t) * v
    r = 0.015 * sin(14 * a + 2 * t) + 0.008 * cos(9 * a - 4 * t)
    return V(
        (
            s * (x + r) * sin(a),
            -(y + r) * cos(a) + 0.121 * (1 - t) ** 2,
            z + 0.152 * (1 - v) ** 5 * (1 - t) ** 2 + 0.019 * sin(8 * a) * (1 - t),
        )
    )


for s in sides:
    grid(33, 51, lambda t, v: (skirt(t, v, s), dress(t, v, s), (v, t)), wool, s < 0)
    for i in (0, 0.041, 0.071, 0.353, 0.727):
        line(
            lambda t: skirt(t, i, s),
            0.006 if i == 0 else 0.003,
            lambda t: dress(t, i, s),
            gold if i == 0 else leather,
            27,
            5,
        )
    for j in range(12):

        def braid(t):
            u = (j + t) / 12
            v = 0.035 + 0.027 * cos(t * tau) + 0.008 * sin(u * 17)
            return skirt(u, v, s) + F * 0.007

        line(braid, 0.004, lambda t: dress((j + t) / 12, 0.03, s), leather, 12, 5)
        stud(braid(0.5), 0.007, dress((j + 0.5) / 12, 0.03, s), gold)
    line(lambda v: skirt(0.012, v, s), 0.006, lambda v: dress(0.012, v, s), wood, 51, 5)

    def panel(t, v):
        return V(
            (
                s * (0.231 - 0.11 * t) * v,
                -0.226 - 0.031 * (1 - t) + 0.014 * cos(19 * v) + 0.054 * t,
                0.51 + 0.601 * t + 0.027 * sin(11 * v),
            )
        )

    grid(12, 32, lambda t, v: (panel(t, v), hip, (v, t)), silk, s < 0)


def cuirass(t, v):
    z, x, y = profile(
        [
            (1.019, 0.221, 0.183),
            (1.189, 0.156, 0.133),
            (1.32, 0.181, 0.143),
            (1.424, 0.216, 0.161),
            (1.512, 0.217, 0.144),
            (1.571, 0.126, 0.104),
        ],
        t,
    )
    return V((x * sin(tau * v), -y * cos(tau * v), z))


def torso(t):
    return mix("Root", "Chest", ease((t - 0.119) / 0.362))


grid(22, 43, lambda t, v: (cuirass(t, v), torso(t), (t, v)), iron)
for i in range(12):
    t = 0.082 + 0.079 * i
    c = cuirass(t, 0) + F * 0.003
    oval(c, X * 0.022, Y * 0.015, Z * 0.026, gold, torso(t), 11, 6)
    stud(c + F * 0.014, 0.008, torso(t), iron)
    for s in sides:

        def rib(v):
            u = t - 0.084 * v + 0.027 * sin(pi * v)
            return (
                cuirass(u, v * s * 0.439)
                + Z * (0.024 * sin(v * tau) - 0.059 * v * (i < 3))
                + X * s * 0.009 * sin(pi * v)
                + F * 0.011 * cos(pi * v)
            )

        line(
            rib,
            lambda v: 0.012 - 0.006 * v,
            lambda v: torso(t - 0.084 * v + 0.027 * sin(pi * v)),
            gold if i < 3 else gray,
            21,
            7,
        )
        line(
            lambda v: rib(v) + Z * 0.008,
            0.003,
            lambda v: torso(t - 0.084 * v + 0.027 * sin(pi * v)),
            rim if i < 3 else iron,
            21,
            5,
        )
    stud(cuirass(t, 0.5), 0.023, torso(t), gold, 8)
for j in range(27):
    a = tau * j / 27
    radial = X * sin(a) + F * cos(a)
    p = Z * 1.532 + radial * 0.136
    q = Z * (1.653 - 0.031 * cos(a)) + radial * 0.159
    arc(
        [p, p + Z * 0.056 - radial * 0.015, q],
        lambda t: 0.016 - 0.008 * t,
        body,
        iron,
        9,
        7,
    )
    stud(q, 0.009, body, gold)
w = group("Pipes")
for j in range(2):
    p = V((-0.107 - j * 0.049, -0.178, 1.227))
    q = p - 0.279 * Z - 0.071 * X + 0.061 * F
    line(lambda t: p.lerp(q, t), 0.012, w, gold, 4, 8)
    stud(p, 0.019, w, gold, 11)
    stud(p + 0.014 * F, 0.008, w, azure)
    for s in sides:
        arc(
            [
                q + 0.12 * Z + 0.03 * X,
                q + 0.012 * s * X,
                q + X * (0.018 * s - 0.025) - 0.092 * Z,
            ],
            lambda t: 0.006 * (1 - t**5),
            w,
            azure,
            9,
            6,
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
    pants = sleeve(a, k, 0.101, 0.094, w, silk)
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
        ring(k.lerp(h, 0.083 + 0.046 * j), h - k, 0.096 - 0.003 * j, w, wood, 0.011, 19)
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
    sleeve(a, k, 0.094, 0.071, w, wool)
    p = a + 0.19 * X * s + 0.123 * Z
    arc(
        [a - 0.074 * s * X, a + 0.046 * Z, p],
        lambda t: 0.104 * (1 - t * t) + 0.002,
        w,
        iron,
        16,
        16,
    )
    for j in range(3):
        arc(
            [
                a + F * 0.077 - X * s * 0.053 - Z * 0.037 * j,
                a + F * 0.103 + X * s * 0.079 - Z * 0.021 * j,
                p + Z * 0.006,
            ],
            0.005,
            w,
            gold,
            16,
            6,
        )
        stud(
            a + F * 0.1 + X * s * 0.049 - Z * 0.02 * j,
            0.011,
            w,
            light if j == 0 else gold,
        )
    w = group(f"Drape.{s}")

    def train(t, v):
        a = v * tau
        return k + V(
            (
                s * (0.089 + 0.026 * t) * sin(a),
                (0.079 + 0.064 * t) * cos(a) + 0.13 * t,
                -t * (0.486 + 0.174 * cos(a) + 0.028 * sin(5 * a)),
            )
        )

    grid(18, 32, lambda t, v: (train(t, v), w, (v, t)), wool, s < 0)
    for i in (0.33, 0.48, 0.52, 0.77):
        line(lambda t: train(t, i), 0.005, w, leather, 22, 5)
    line(lambda v: train(1, v), 0.007, w, gold, 32, 5)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.062, 0.029, w, skin)
    u, v = axes(h - k)
    for i in range(4):
        line(
            lambda t: k.lerp(h, t)
            + (u * cos(5 * t + 1.571 * i) + v * sin(5 * t + 1.571 * i))
            * (0.061 - 0.032 * t),
            0.004,
            w,
            wood,
        )
    for i in range(4):
        ring(
            k.lerp(h, 0.127 * i + 0.512),
            h - k,
            0.052 - 0.006 * i,
            w,
            iron if i < 3 else gold,
            0.006,
        )
    w = group(f"Hand.{s}")
    oval(h + F * 0.056, X * 0.081, Y * 0.077, Z * 0.032, iron, w, 17, 9)
    stud(h, 0.041, w, iron, 13)
    for j in range(6):
        name = f"Digit.{s}.{j}"
        d = j - 2.5
        base = h + F * (0.121 - 0.005 * d * d) + X * 0.028 * d * s
        arc([h, base.lerp(h, 0.5) + 0.026 * Z, base], 0.014, w, iron, 11, 7)
        wd = group(name)
        m = base + F * (0.093 - 0.007 * d * d) - Z * 0.026 + X * 0.019 * d * s
        n = m + F * 0.037 - Z * (0.084 - 0.005 * d * d) + X * 0.012 * d * s
        tip = n + F * 0.006 - Z * 0.046 + X * 0.006 * d * s
        for l, b, r in [(base, m, 0.013), (m, n, 0.01), (n, tip, 0.008)]:
            line(
                lambda t: l.lerp(b, t),
                lambda t: r * (1 - (0.95 if l == n else 0.29) * t),
                wd,
                iron,
                4,
                8,
            )
            stud(l, r * 1.181, wd, iron, 9)
            ring(l.lerp(b, 0.23), b - l, r, wd, rim, 0.0021, 9)
        if j in (1, 4):
            i = (0 if s < 0 else 2) + (j == 4)
            end = chords[i]
            line(
                lambda t: tip.lerp(end, t),
                0.0021,
                lambda t: mix(name, f"Chord.{i}", t),
                light,
                1,
                6,
            )
            stud(tip, 0.007, wd, light)
for j, c in chords.items():
    w = group(f"Chord.{j}")
    s = -1 if j < 2 else 1
    d = (
        (Z * 0.671 - X * s).normalized()
        if j % 2 == 0
        else (Z * 0.667 + X * s).normalized()
    )
    u = d.cross(F)
    oval(c + 0.079 * d, -u * 0.058, F * 0.026, d * 0.083, bone, w, 16, 9)
    line(lambda t: c + d * (0.057 * t - 0.031), 0.04, w, gold, 5, 11)
    for i in range(3):
        ring(c + d * (0.021 * i - 0.026), d, 0.041, w, rim, 0.006, 11)
    stud(c + F * 0.039, 0.014, w, azure, 11)
    for i in range(5):
        base = c + d * (0.117 if i < 4 else 0.058) + u * 0.023 * (i - 1.5)
        m = base + d * (0.059 - 0.008 * abs(i - 1.5)) + u * 0.013 * (i - 1.5)
        tip = m + F * 0.039 + d * 0.028
        arc([base - 0.033 * d, m, tip], lambda t: 0.013 - 0.005 * t, w, bone, 9, 7)
        stud(tip, 0.008, w, bone)
        ring(m, d + F * 0.61, 0.011, w, gold, 0.0024, 9)
mesh.finish("The Fourth Rest")


def pose(name, t, p, key, beat):
    def count(f, k, l, h):
        return beat("Attack", f / 88, k / 88, l / 88, h / 88)

    walk = float(name == "Move")
    first = count(1, 12, 17, 36)
    second = count(13, 27, 31, 45)
    lift = count(22, 35, 39, 52)
    down = count(36, 47, 54, 71)
    cut = count(54, 68, 71, 87)
    hit = beat("Hit", 0.014, 0.181, 0.244, 0.561)
    mend = beat("Hit", 0.218, 0.489, 0.688, 0.974)
    hush = beat("Victory", 0.012, 0.214, 0.331, 0.581)
    sing = beat("Victory", 0.326, 0.582, 0.747, 0.991)
    loose = beat("Yield", 0.031, 0.479)
    bow = beat("Yield", 0.323, 0.935)
    off = V(
        (
            0.019 * sin(p)
            + 0.052 * walk * cos(p)
            - 0.067 * first
            + 0.073 * second
            - 0.087 * down
            + 0.069 * cut
            + 0.123 * hit
            - 0.075 * mend
            + 0.086 * hush
            - 0.071 * sing
            + 0.114 * loose,
            0.013 * cos(p)
            + 0.072 * first
            + 0.06 * lift
            - 0.131 * down
            + 0.053 * cut
            + 0.113 * hit
            - 0.061 * mend
            - 0.053 * hush
            + 0.067 * sing
            + 0.089 * bow,
            -0.026
            - 0.014 * sin(p)
            - 0.071 * walk
            - 0.049 * walk * cos(2 * p)
            - 0.067 * first
            - 0.048 * second
            - 0.104 * down
            - 0.041 * cut
            - 0.084 * hit
            - 0.09 * mend
            - 0.057 * hush
            - 0.043 * sing
            - 0.168 * loose
            - 0.114 * bow,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.218 * F * cos(phase) + 0.145 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.231 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.018 * sin(phase)
                - 0.13 * walk * cos(phase)
                - 0.073 * first
                + 0.051 * second
                - 0.061 * down
                - 0.117 * hit
                - 0.092 * mend
                - 0.098 * loose,
            )
            @ Q(
                Y,
                -s
                * (
                    0.025
                    + 0.019 * cos(phase)
                    + 0.132 * walk
                    + 0.113 * lift
                    + 0.162 * down
                    + 0.087 * hit
                    + 0.148 * sing
                    + 0.264 * loose
                ),
            ),
            Z
            * (
                0.104 * walk
                + 0.093 * first
                + 0.066 * second
                + 0.104 * down
                + 0.125 * hit
                + 0.083 * mend
                + 0.072 * hush
                + 0.073 * sing
                + 0.289 * loose
            ),
        )
    key(
        "Pipes",
        Q(
            X,
            0.043 * cos(p)
            - 0.216 * walk * cos(p)
            - 0.116 * second
            - 0.093 * down
            - 0.198 * hit
            - 0.119 * hush
            - 0.231 * loose,
        ),
    )
    bend = Q(
        Z,
        0.073 * cos(p)
        + 0.126 * walk * cos(p)
        - 0.324 * first
        + 0.361 * second
        - 0.227 * lift
        + 0.292 * down
        - 0.283 * cut
        - 0.413 * hit
        + 0.231 * mend
        + 0.239 * hush
        - 0.183 * sing
        + 0.197 * loose,
    ) @ Q(
        X,
        0.013
        + 0.028 * sin(p)
        + 0.123 * walk
        + 0.148 * first
        - 0.177 * lift
        + 0.238 * down
        - 0.133 * cut
        - 0.283 * hit
        + 0.234 * mend
        + 0.145 * hush
        - 0.183 * sing
        + 0.439 * bow,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.119 * sin(p)
            - 0.153 * walk * cos(p)
            + 0.411 * first
            - 0.454 * second
            + 0.277 * lift
            - 0.321 * down
            + 0.329 * cut
            + 0.372 * hit
            - 0.313 * mend
            - 0.267 * hush
            + 0.216 * sing
            - 0.35 * bow,
        )
        @ Q(
            X,
            -0.089
            + 0.047 * sin(p)
            - 0.124 * walk
            + 0.222 * first
            + 0.123 * second
            - 0.119 * lift
            + 0.086 * down
            + 0.219 * cut
            + 0.138 * hit
            + 0.174 * mend
            + 0.228 * hush
            - 0.162 * sing
            + 0.196 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        i = first if s < 0 else second
        j = second if s < 0 else first
        target = h + V(
            (
                s
                * (
                    0.036 * sin(p + s)
                    - 0.129 * i
                    + 0.089 * j
                    - 0.112 * lift
                    - 0.241 * down
                    + 0.039 * cut
                    + 0.071 * hit
                    - 0.184 * mend
                    - 0.204 * hush
                    + 0.041 * sing
                    - 0.117 * bow
                ),
                0.041 * cos(p + s)
                + 0.168 * walk * s * cos(p)
                - 0.119 * i
                + 0.083 * j
                - 0.104 * lift
                - 0.283 * down
                + 0.063 * cut
                + 0.073 * hit
                - 0.17 * mend
                - 0.131 * hush
                + 0.037 * sing
                + 0.092 * loose,
                0.063 * sin(p + 0.92 * s)
                + 0.126 * walk * cos(p + s)
                + 0.148 * i
                - 0.081 * j
                + (0.211 if s < 0 else 0.481) * lift
                - (0.277 if s < 0 else 0.089) * down
                + 0.063 * cut
                + 0.129 * hit
                - 0.153 * mend
                + (0.044 if s < 0 else 0.286) * hush
                + (0.173 if s < 0 else 0.423) * sing
                - (0.686 if s < 0 else 0.351) * bow,
            )
        )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + X * 0.973 * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        q = Q(
            Z,
            s
            * (
                0.027
                + 0.141 * sin(p)
                + 0.23 * walk
                + 0.37 * i
                - 0.24 * j
                + 0.119 * lift
                - 0.479 * down
                + 0.46 * cut
                + 0.32 * hit
                - 0.214 * mend
                - 0.33 * hush
                + 0.251 * sing
                + 0.34 * loose
            ),
        ) @ Q(
            X,
            (-0.413 if s < 0 else -0.109)
            + 0.093 * cos(p + s)
            + 0.21 * walk * cos(p + s)
            - 0.262 * i
            + 0.217 * j
            - 0.461 * lift
            + 0.534 * down
            - 0.284 * cut
            + 0.319 * hit
            - 0.177 * mend
            - 0.391 * hush
            - 0.496 * sing
            + 0.983 * bow,
        )
        key(f"Hand.{s}", lo.inverted() @ q)
        drape = Q(
            X,
            0.069 * sin(p + s)
            + 0.171 * walk
            - 0.233 * i
            + 0.217 * lift
            - 0.274 * down
            + 0.131 * cut
            + 0.236 * hit
            - 0.131 * mend
            + 0.122 * hush
            - 0.165 * sing
            - 0.11 * bow,
        ) @ Q(
            Y,
            -s
            * (
                0.098
                + 0.121 * walk
                + 0.21 * i
                + 0.164 * down
                + 0.163 * hit
                + 0.12 * sing
                + 0.18 * bow
            ),
        )
        key(f"Drape.{s}", top.inverted() @ drape)
        for f in range(6):
            c = 38 + f + (4 if s > 0 else 0)
            key(
                f"Digit.{s}.{f}",
                Q(
                    X,
                    0.091
                    + 0.146 * sin(2 * p + f * 0.81 + s)
                    + 0.071 * walk
                    + 0.354 * i
                    - 0.168 * j
                    - 0.267 * lift
                    + 0.597 * count(c, c + 5, c + 11, c + 26)
                    + 0.349 * hit
                    + 0.213 * mend
                    + 0.491 * hush
                    - 0.237 * sing
                    + 0.312 * bow,
                ),
            )
    for j, c in chords.items():
        k = 45 + 3 * j
        snap = count(k - 13, k, k, k + 19)
        s = -1 if j < 2 else 1
        cue = first if s < 0 else second
        shift = V(
            (
                s
                * (
                    0.063 * sin(p + j)
                    + 0.074 * walk
                    - 0.107 * cue
                    + 0.093 * hit
                    + 0.057 * sing
                ),
                0.066 * cos(p + j)
                - 0.116 * walk
                - 0.137 * cue
                - 0.129 * hit
                - 0.061 * hush
                - 0.173 * sing,
                0.061 * sin(p + j)
                + 0.091 * walk
                + 0.197 * cue
                + 0.296 * lift
                - 0.113 * cut
                + 0.172 * hit
                - 0.147 * mend
                + 0.047 * hush
                + 0.341 * sing
                - 0.057 * bow,
            )
        )
        target = V(([-0.137, 0, 0.15, 0.042][j], -2.173, 1.223 + 0.147 * (j - 1)))
        key(
            f"Chord.{j}",
            Q(
                Z,
                0.163 * cos(p + j)
                + 0.171 * walk
                + 0.416 * cue
                + 0.694 * s * snap
                + 0.361 * hit
                - 0.277 * mend
                + 0.277 * hush
                + 0.811 * sing
                - 0.611 * bow,
            )
            @ Q(
                X,
                0.136 * sin(p + j)
                + 0.243 * walk
                + 0.381 * lift
                + 0.812 * snap
                - 0.317 * hit
                + 0.246 * mend
                - 0.367 * hush
                + 0.492 * sing
                - 0.794 * loose,
            ),
            shift.lerp(target - c - off, snap),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
