"""Orxa Null. A Familiar Song.
Blender 4.3.2 -- orxanull.py -- orxa_null/model.glb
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
rng = random.Random(64845)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Orxa Null", bpy.data.armatures.new("Canticle"))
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
    a = V((0.214 * s, 0.009, 1.528))
    k = V((-0.338, -0.067, 1.216)) if s < 0 else V((0.541, -0.059, 1.454))
    h = V((-0.571, -0.298, 1.398)) if s < 0 else V((0.716, -0.254, 1.731))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.156 * s + Z * 1.102, X * 0.287 * s + Z * 0.421, "Root")
    joint(
        f"Bell.{s}",
        V((s * 0.323, -0.236, 0.867)),
        V((s * 0.391, -0.262, 0.429)),
        f"Coat.{s}",
    )
fingers = []
for j in range(5):
    p = (
        arms[1][2]
        + X * (0.091 - 0.006 * (j - 2) ** 2)
        + F * (0.031 * (j - 1.5))
        + Z * (0.051 - 0.019 * j)
    )
    fingers.append(p)
    joint(f"Digit.{j}", p, p + X * 0.097, "Hand.1")
fork = arms[-1][2] + F * 0.052
note = fork + Z * 0.428
joint("Note", note, note + Z * 0.047, "Hand.-1")
joint("Crown", head + Z * 0.208 + Y * 0.118, head + Z * 0.339 + Y * 0.118, "Head")
chin = head + Z * 0.014 + F * 0.061
joint("Jaw", chin, chin + F * 0.048, "Head")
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
            if label == "Mercurial glaze":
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
    "Mercurial glaze", (0.322, 0.211, 0.234), 0.087, 0.632, cloth="linen"
)
shade = surface("Quiet", (0.072, 0.027, 0.018))
rose = surface("Wine", (0.256, 0.019, 0.038))
crease = surface("Sealed", (0.033, 0.003, 0.005))
black = surface("Vacancy", (0.004, 0.001, 0.002))
white = surface("Bloodshot", (0.021, 0.007, 0.01))
iris = surface("Echo", (0.009, 0.652, 0.963), light=2.72)
glint = surface("Gleam", (0.953, 0.794, 0.763), light=0.971)
hair = surface("Kohl", (0.021, 0.009, 0.011))
ash = surface("Ash", (0.044, 0.015, 0.012))
gold = surface("Dulled orichalcum", (0.207, 0.098, 0.08), 0.819, 0.338)
rim = surface("Copper tooth", (0.341, 0.193, 0.119), 0.774, 0.366)
soot = surface("Vamp", (0.022, 0.014, 0.023), 0.484, 0.371)
wood = surface("Trim", (0.059, 0.021, 0.024), 0.446, 0.511)
leather = surface("Fray", (0.099, 0.024, 0.046), 0.417, 0.427)
gray = surface("Selvage", (0.107, 0.062, 0.064), 0.357, 0.573)
wool = surface("Tarnished lily", (0.024, 0.007, 0.015), 0.164, 0.61, cloth="linen")
silk = surface("Deep pleats", (0.012, 0.006, 0.009), 0.219, 0.583)
light = surface("Shriek", (0.978, 0.001, 0.242), light=2.078)
iron = surface("Tempered jet", (0.028, 0.021, 0.027), 0.689, 0.324, cloth="iron")
bone = surface("Debtors", (0.412, 0.281, 0.239), rough=0.682)
azure = surface("Pure tone", (0.007, 0.625, 0.946), 0.247, 0.233, 2.5)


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
        (0.011, 0.073, 0.097, 0.026),
        (0.049, 0.083, 0.113, 0.007),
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
        + 0.026 * g(a, 0.064, 0.025) * g(z, 0.084, 0.018)
        - 0.017 * g(a, 0.073, 0.024) * g(z, 0.051, 0.016)
        - 0.009 * g(a, 0.04, 0.021) * g(z, 0.111, 0.016)
        + 0.021 * g(a, 0.034, 0.023) * g(z, 0.142, 0.013)
        + 0.008 * g(x, 0, 0.019) * g(z, 0.129, 0.027)
        + 0.028 * g(x, 0, 0.012) * g(z, 0.099, 0.044)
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
    oval(c, X * 0.0061, Y * 0.0031, Z * 0.0026, crease, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.018 + 0.049 * t
        width = max(0, sin(pi * t))
        z = 0.111 + 0.00046 * width + 0.0041 * t + 0.0074 * v * width**0.77
        p = skin_at(s * x, z)
        p.y -= 0.0028 + 0.0077 * width * (1 - 0.245 * v * v) + push
        return p

    grid(31, 10, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign, 0.00021),
            lambda t: 0.0013 + (0.0028 if sign == 1 else 0.00111) * sin(pi * t),
            face,
            black if sign == 1 else crease,
            23,
            7,
        )

        def fold(t, v):
            a = lid(t, sign)
            z = a.z - head.z + v * 0.009 * sign
            return a.lerp(skin_at(a.x, z, 0.0002), v) + F * 0.003 * sin(v * pi)

        grid(
            25,
            8,
            lambda t, v: (fold(t, v), face, (t, v)),
            shade if sign == 1 else skin,
            s == sign,
        )
        line(
            lambda t: fold(t, 0.719),
            lambda t: 0.00063 * sin(t * pi),
            face,
            shade,
            21,
            4,
        )
    for j in range(14):
        t = 0.214 + 0.761 * j / 14
        p = lid(t, 1, 0.001)
        arc(
            [
                p,
                p + F * 0.004 + Z * 0.003,
                p + F * 0.007 + Z * 0.006 + X * s * 0.009 * t,
            ],
            lambda v: 0.0013 * (1 - v),
            face,
            black,
            6,
            4,
        )
    line(
        lambda t: skin_at(s * (0.054 + 0.031 * t), 0.119 + 0.013 * t, 0.0026),
        lambda t: 0.0038 * (1 - t),
        face,
        black,
        17,
        5,
    )
    line(
        lambda t: skin_at(s * (0.008 + 0.013 * t), 0.059 + 0.004 * sin(pi * t), 0.0012),
        lambda t: 0.0022 * sin(pi * t),
        face,
        crease,
        14,
        6,
    )

    def disc(u, v, r, d):
        t = 0.478 + cos(tau * u) * r * v / 0.049
        y = 0.146 + sin(tau * u) * r * v / (0.0052 if r < 0.005 else 0.0072)
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0103, 0.00063), (black, 0.004, 0.00137)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.011 + 0.068 * t),
            0.132 + 0.016 * sin(t * pi * 0.938) + 0.003 * t - 0.002 * cos(t * 7),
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
# The upper row stays bright while the lower row moves clear of the black gap.
teeth = surface("Harmonic ivory", (0.997, 0.818, 0.762), 0.117, 0.317, 2.778)
lip = surface("Aubergine lacquer", (0.156, 0.002, 0.014), 0.48, 0.247)
void = surface("Anechoic", (0.00041, 0.00012, 0.00032), 0, 0.948)
jaw = group("Jaw")


def mouth(t, v):
    x = 0.094 * (t - 0.5)
    opening = sin(pi * t) ** 0.54
    z = 0.017 - 0.003 * cos(t * tau) + (0.022 * opening * (v - 0.5) * 2)
    return skin_at(x, z, 0.007 + 0.005 * sin(pi * t))


grid(
    43, 18, lambda t, v: (mouth(t, v), mix("Jaw", "Head", ease(v * 2.38)), (t, v)), void
)
for i in range(10):
    t = 0.108 + 0.087 * i
    l = 0.011 + 0.003 * cos((t - 0.5) * pi) + 0.004 * (i in (1, 8))
    a = mouth(t, 0.963) + F * 0.002
    line(
        lambda v: a - Z * l * v - F * 0.002 * v,
        lambda t: 0.004 * (0.684 + 0.382 * sin(0.7 + t * 2.28)),
        face,
        teeth,
        9,
        8,
    )
    a = mouth(t, 0.051)
    oval(a + Z * 0.001, X * 0.0033, Y * 0.002, Z * 0.0033, bone, jaw, 8, 5)
for i in (0, 1):
    w = face if i else jaw

    def lacquer(t, v):
        return (
            mouth(t, i)
            + Z * (2 * i - 1) * v * (0.0086 + 0.002 * cos(15 * t)) * sin(pi * t) ** 0.5
            + F * (0.0029 + 0.0043 * sin(v * pi) - 0.006 * v**3)
        )

    grid(39, 9, lambda t, v: (lacquer(t, v), w, (t, v)), lip, i == 0)
    line(
        lambda t: lacquer(t, 0.271) + F * 0.00141,
        lambda t: 0.0024 * sin(t * pi),
        w,
        rose,
        37,
        6,
    )
    line(
        lambda t: mouth(t, i) + F * 0.0026 + Z * (2 * i - 1) * 0.002,
        lambda t: 0.0046 * sin(pi * t) ** 0.56,
        w,
        lip,
        38,
        7,
    )
for s in sides:
    line(
        lambda t: skin_at(s * (0.043 + 0.013 * t), 0.013 + 0.043 * t, 0.001),
        lambda t: 0.0016 * sin(t * pi),
        face,
        crease,
        17,
        5,
    )
    line(
        lambda t: skin_at(s * (0.046 + 0.013 * t), 0.012 + 0.037 * t, 0.002),
        lambda t: 0.003 * sin(t * pi),
        face,
        skin,
        17,
        7,
    )
# Rhythmic incisions over a swept-back widow's peak.
for j in range(2):
    line(
        lambda t: skin_at(
            0.091 * (t - 0.5),
            0.182 + 0.013 * cos(14 * t + pi * j) * sin(t * pi),
            0.0026,
        ),
        lambda t: 0.00174 * sin(pi * t) ** 0.5,
        face,
        light,
        28,
        5,
    )
line(
    lambda t: skin_at(0, 0.157 + 0.061 * t, 0.0031),
    lambda t: 0.0021 * sin(pi * t),
    face,
    light,
)


def hairline(t, v):
    a = (v - 0.5) * tau
    lo = 0.056 + 0.162 * max(0, cos(0.77 * a)) ** 2 - 0.013 * g(a, 0, 0.16)
    z = lo + (0.259 - lo) * sin(0.5 * pi * t)
    r = 0.009 + 0.002 * sin(53 * a + 11 * t)
    return skull(z, a) + V((sin(a) * r, -cos(a) * r, 0.011 * t))


grid(25, 98, lambda t, v: (hairline(t, v), face, (v, t)), hair)
for j in range(58):
    line(
        lambda t: hairline(t, (j + 0.367 * t) / 58),
        lambda t: 0.0029 * (1 - 0.81 * t),
        face,
        ash,
        18,
        5,
    )
bun = head + Y * 0.151 + Z * 0.181
oval(bun, X * 0.107, Y * 0.067, Z * 0.084, hair, face, 23, 13)
for j in range(20):

    def coil(t):
        a = t * tau * 0.167 + j * tau / 20
        return bun + V(
            (
                0.107 * sin(a) * cos(t * pi * 0.5),
                0.067 * sin(t * pi * 0.5),
                0.084 * cos(a) * cos(t * pi * 0.5),
            )
        )

    line(coil, lambda t: 0.007 * (1 - 0.917 * t), face, ash if j % 3 else hair, 16, 5)
for s in sides:
    points = [
        head + V((s * x, y, z))
        for x, y, z in (
            (0.083, 0.018, 0.147),
            (0.169, 0.016, 0.189),
            (0.189, 0.019, 0.263),
            (0.154, 0.034, 0.362),
            (0.19, 0.048, 0.407),
            (0.317, 0.074, 0.432),
        )
    ]

    def at(t):
        return path(points, t)

    def horn(t, q):
        u = (at(min(1, t + 0.004)) - at(max(0, t - 0.004))).normalized()
        right = u.cross(Y).normalized()
        back = right.cross(u)
        return at(t) + (right * cos(q * tau) + back * sin(q * tau)) * (
            0.072 * (1 - t) ** 1.39 + 0.0013
        ) * (0.947 + 0.087 * cos(122 * t + 4 * q))

    grid(99, 19, lambda t, q: (horn(t, q), face, (q, t)), iron)
    for j in range(18):
        t = 0.08 + 0.049 * j
        line(
            lambda v: horn(t, v),
            0.0045 * (1 - t),
            face,
            gold if j % 4 == 0 else soot,
            18,
            5,
        )
    for j in range(5):
        line(
            lambda t: horn(t, 0.2 * j - 0.074 * t),
            lambda t: 0.00161 * (1 - t),
            face,
            gray,
            38,
            4,
        )
w = group("Crown")
c = head + Y * 0.119 + Z * 0.032
line(
    lambda t: c + X * 0.364 * cos(pi * t) + Z * 0.33 * sin(pi * t),
    lambda t: 0.001 + 0.006 * sin(pi * t),
    w,
    azure,
    54,
    8,
)
c += Z * 0.364
arc(
    [
        c + X * 0.034 + Z * 0.056,
        c + X * 0.034 - Z * 0.043,
        c - Z * 0.064,
        c - X * 0.034 - Z * 0.043,
        c - X * 0.034 + Z * 0.056,
    ],
    0.006,
    w,
    azure,
    26,
    6,
)
line(lambda t: c - Z * (0.061 + 0.047 * t), 0.0047, w, azure)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.006 - 0.042 * t, 1.569 + 0.217 * t)),
    lambda t: 0.076 - 0.019 * t + 0.022 * t**6,
    lambda t: mix("Chest", "Head", ease((t - 0.291) / 0.566)),
    skin,
    16,
    23,
)


def cuirass(t, v):
    z, x, d = profile(
        [
            (0.99, 0.285, 0.217),
            (1.13, 0.211, 0.159),
            (1.214, 0.149, 0.134),
            (1.286, 0.161, 0.133),
            (1.442, 0.248, 0.17),
            (1.512, 0.234, 0.144),
            (1.568, 0.136, 0.128),
        ],
        t,
    )
    a = tau * v
    r = 0.006 * sin(16 * a + 0.24 * cos(8 * t)) + 0.028 * g(t, 0.663, 0.133) * (
        g(sin(a), 0.412, 0.348) + g(sin(a), -0.412, 0.348)
    ) * max(0, cos(a))
    return V(
        (
            sin(a) * (x + r),
            -cos(a) * (d + r),
            z - 0.093 * g(sin(a), 0, 0.371) * (1 - t) ** 4,
        )
    )


def torso(t):
    return mix("Root", "Chest", ease((t - 0.284) / 0.216))


grid(37, 72, lambda t, v: (cuirass(t, v), torso(t), (v, t)), iron)
oval(V((0, 0.027, 1.548)), X * 0.135, Y * 0.116, Z * 0.078, silk, body, 24, 11)
for j in range(5):
    loop(
        V((0, -0.019, 1.611 + 0.016 * j)),
        X * (0.088 - 0.003 * j),
        Y * (0.089 - 0.003 * j),
        0.009,
        body,
        iron if j not in (0, 4) else gold,
    )
for j in range(19):
    line(lambda t: cuirass(t, j / 19 + 0.009 * cos(t * 6)), 0.0039, torso, gold, 38, 5)
for j in (0.016, 0.201, 0.944):
    line(lambda v: cuirass(j, v), 0.009, torso(j), rim, 54)
for s in sides:
    line(lambda t: cuirass(t, 0.036 * s), 0.006, torso, rim, 39)
    for i in range(9):
        t = 0.127 + 0.073 * i
        arc(
            [
                cuirass(t, 0.036 * s),
                cuirass(t, 0.017 * s) + F * 0.019,
                cuirass(t - 0.021, 0) + F * 0.023,
            ],
            0.0038,
            torso(t),
            gold,
            8,
        )
        stud(cuirass(t, 0.036 * s), 0.008, torso(t), rim)
    line(
        lambda v: cuirass(0.771 - 0.386 * v, 0.046 * s + 0.244 * s * v)
        + Z * 0.018 * sin(v * pi),
        0.008,
        body,
        rim,
        22,
        6,
    )


# Pleated collar rises towards the nape leaving the chin free.
def collar(t, v):
    a = tau * v
    r = 0.108 + 0.183 * t + 0.011 * sin(17 * a) * t
    return V(
        (
            r * sin(a),
            -r * cos(a),
            1.518 + 0.136 * t - 0.104 * cos(a) + 0.042 * sin(17 * a) * t,
        )
    )


grid(15, 137, lambda t, v: (collar(t, v), body, (v, t)), silk)
line(lambda v: collar(1, v), 0.005, body, rim, 149)
for j in range(17):
    line(lambda t: collar(t, (j + 0.23) / 17), 0.0039, body, gray, 14)


def bell(p, r, w):
    line(
        lambda t: p + Z * (0.041 - 0.072 * t) * r,
        lambda t: r * (0.011 + 0.016 * sqrt(t) + 0.011 * t**5),
        w,
        gold,
        11,
        15,
    )
    ring(p - Z * 0.031 * r, Z, 0.039 * r, w, rim, 0.003 * r, 16)
    stud(p - Z * 0.041 * r, 0.011 * r, w, iron, 9)


for s in sides:

    def robe(t, v):
        a = 0.135 + 2.99 * v + 0.064 * sin(t * 5)
        r = 0.018 * sin(19 * a + 5 * t) + 0.016 * cos(12 * a - 4 * t)
        return V(
            (
                s * (0.25 + 0.349 * t + r) * sin(a),
                -(0.171 + 0.279 * t + r) * cos(a) + 0.21 * t**2,
                1.112
                - t
                * (0.894 + 0.036 * cos(13 * a) * t + 0.05 * v - 0.378 * (1 - v) ** 12),
            )
        )

    def cloth(t):
        return mix("Root", f"Coat.{s}", ease(t / 0.326))

    grid(31, 63, lambda t, v: (robe(t, v), cloth(t), (v, t)), wool, s < 0)
    for v in (0, 0.018, 0.961, 0.996):
        line(lambda t: robe(t, v), 0.006, cloth, rim, 39)
    line(lambda v: robe(1, v), 0.008, cloth, gold, 79)
    for j in range(7):
        v = 0.07 + 0.135 * j
        line(lambda t: robe(t, v + 0.018 * sin(29 * t)), 0.0038, cloth, gray, 47, 4)
        for i in range(7):
            t = 0.073 + 0.132 * i
            for k in sides:

                def leaf(u, q):
                    h = t + 0.086 * u
                    return robe(
                        h,
                        v
                        + 0.018 * sin(29 * t)
                        + k * (0.044 * u + 0.017 * sin(pi * u) * (q - 0.5) * 2),
                    )

                grid(
                    7,
                    3,
                    lambda u, q: (leaf(u, q), cloth(t + 0.086 * u), (q, u)),
                    gold,
                    k == s,
                )
    w = group(f"Bell.{s}")

    def chain(t):
        return V(
            (
                s * (0.29 + 0.196 * t),
                -0.226 + 0.061 * t * t - 0.05 * sin(pi * t),
                0.912 - 0.579 * t,
            )
        )

    line(chain, 0.0047, w, rim, 29)
    arc(
        [robe(0.143, 0.206), chain(0) + Z * 0.023 - X * s * 0.044, chain(0)],
        0.0067,
        w,
        gold,
        11,
    )
    stud(chain(0), 0.021, w, rim, 9)
    for i in range(26):
        stud(chain(i / 26), 0.007, w, gold)
    for i in range(5):
        bell(chain(0.139 + 0.21 * i), 0.66 + 0.092 * i, w)
    for j in range(3):

        def tasset(t, v):
            return robe(
                0.056 + 0.058 * j + 0.096 * t + 0.047 * cos(pi * v), 0.036 + 0.502 * v
            ) + V((s * (-0.042 + 0.086 * t), -0.011 * t, 0.009))

        grid(7, 28, lambda t, v: (tasset(t, v), hip, (v, t)), iron, s < 0)
        line(lambda v: tasset(1, v), 0.006, hip, rim, 31, 5)
line(lambda t: V((0, -0.217 - 0.061 * t, 1.017 - 0.247 * t)), 0.005, hip, rim)
bell(V((0, -0.281, 0.772)), 1.17, hip)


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


# Limb lames are flared and scalloped along their outer edge.
def lame(a, b, r, R, w, m, depth=0.036):
    d = (b - a).normalized()
    u = d.cross(F).normalized()
    v = d.cross(u)

    def at(t, q):
        p = a.lerp(b, t)
        angle = tau * q
        radius = r * (1 - t) + R * t + 0.014 * sin(pi * t)
        return (
            p
            + radius * (u * cos(angle) + v * sin(angle))
            + d * (depth * cos(3 * angle) * t * t)
        )

    grid(8, 29, lambda t, q: (at(t, q), w, (q, t)), m)
    line(lambda q: at(1, q), 0.0047, w, rim, 34, 5)
    line(lambda t: at(t, 0.237), 0.004, w, gold, 12, 5)
    return at


for s in sides:
    a, k, h = legs[s]
    w = group(f"Thigh.{s}")
    sleeve(a, k, 0.106, 0.087, w, silk)
    for i in range(5):
        lame(
            a.lerp(k, 0.18 * i),
            a.lerp(k, 0.287 + 0.16 * i),
            0.109 - 0.004 * i,
            0.134 - 0.006 * i,
            w,
            iron,
        )
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.088, 0.053, w, soot)
    for i in range(5):
        lame(
            k.lerp(h, 1 - 0.189 * i),
            k.lerp(h, 0.76 - 0.19 * i),
            0.059 + 0.008 * i,
            0.068 + 0.011 * i,
            w,
            iron,
            0.029,
        )

    def knee(t, v):
        return (
            k
            + F * (0.092 + 0.046 * sin(t * pi) * sin(v * pi))
            + Z * (0.166 * (2 * t - 1))
            + X * ((v - 0.5) * 0.176 * sin(pi * t) ** 0.72)
        )

    grid(11, 10, lambda t, v: (knee(t, v), w, (t, v)), iron)
    for j in (0, 0.5, 1):
        line(lambda t: knee(t, j), 0.0041, w, rim, 17)
    w = group(f"Foot.{s}")
    ahead = (F + 0.236 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.068, 0.002, 0.124, 0.002),
                (-0.061, 0.062, 0.144, 0.064),
                (0.006, 0.068, 0.151, 0.072),
                (0.081, 0.068, 0.088, 0.069),
                (0.148, 0.073, 0.067, 0.066),
                (0.195, 0.076, 0.051, 0.051),
                (0.274, 0.043, 0.041, 0.035),
                (0.328, 0.001, 0.012, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.0003, z + r * sin(v * tau)) - 0.166)
        )

    grid(33, 22, lambda t, v: (boot(t, v), w, (v, t)), iron)
    for j in range(4):
        line(
            lambda v: boot(0.376 + j * 0.116 + 0.029 * sin(v * pi), 0.5 * v),
            0.0048,
            w,
            rim,
            18,
        )
    for i in (0, 0.25, 0.5):
        line(lambda t: boot(0.149 + 0.829 * t, i), 0.0046, w, gold, 22)
    line(
        lambda t: h - ahead * 0.034 - Z * (0.041 + 0.114 * t),
        lambda t: 0.019 + 0.016 * (1 - t) ** 2,
        w,
        gold,
        9,
        13,
    )
    oval(
        h - ahead * 0.034 - Z * 0.155, X * 0.022, Y * 0.023, Z * 0.0104, iron, w, 15, 6
    )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.087, 0.064, w, silk)
    for j in range(3):
        lame(
            a.lerp(k, 0.729 - 0.187 * j),
            a.lerp(k, 0.947 - 0.19 * j),
            0.072 + 0.009 * j,
            0.088 + 0.016 * j,
            w,
            iron,
        )
    shoulder = lame(a.lerp(k, -0.144), a.lerp(k, 0.451), 0.129, 0.183, w, iron, 0.057)
    for j in range(3):
        line(
            lambda v: shoulder(0.532 + 0.247 * sin(28 * v + j * 2.0944), v),
            0.0041,
            w,
            light,
            93,
            5,
        )
    line(lambda v: shoulder(0.0, v), 0.006, w, gold, 38)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.071, 0.047, w, soot)
    for i in range(4):
        lame(
            k.lerp(h, 0.29 + 0.232 * i),
            k.lerp(h, 0.049 + 0.231 * i),
            0.069 - 0.006 * i,
            0.089 - 0.008 * i,
            w,
            iron,
            0.019,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h, X * 0.064, Y * 0.043, Z * 0.073, iron, w, 16, 9)
        for j in range(4):
            c = h + Z * (0.027 * j - 0.041)
            arc(
                [
                    c - X * 0.021,
                    c - X * 0.041 + F * 0.048,
                    c + F * 0.087 + X * 0.014,
                    c + F * 0.071 + X * 0.071 - Z * 0.011,
                ],
                lambda t: 0.016 * (1 - 0.99 * t**6),
                w,
                soot,
                12,
                7,
            )
            stud(c + F * 0.079, 0.014, w, gold)
        arc(
            [
                h + X * 0.028 - Z * 0.047,
                h + X * 0.067 + F * 0.022,
                h + X * 0.041 + F * 0.078 + Z * 0.049,
            ],
            0.017,
            w,
            iron,
        )
    else:
        oval(h + X * 0.036, X * 0.082, Y * 0.059, Z * 0.038, soot, w, 17, 9)
        for j, p in enumerate(fingers):
            line(lambda t: h.lerp(p, t), 0.019, w, iron, 8, 7)
            b = group(f"Digit.{j}")
            k = V((0.093, 0.014 * (1.5 - j), 0.066 - 0.032 * j))
            c = p + k
            tip = c + V((0.078, 0.018 * (1 - j), 0.024 - 0.037 * j))
            arc(
                [p, p + k * 0.51, c, tip, tip + X * 0.048 - Z * 0.023],
                lambda t: 0.016 * (1 - 0.997 * t**4),
                b,
                iron,
                14,
                8,
            )
            stud(c, 0.016, b, soot)
            stud(c + Z * 0.013, 0.006, b, light)
w = group("Hand.-1")
line(
    lambda t: fork + Z * (0.837 * t - 0.591),
    lambda t: 0.016 + 0.006 * sin(t * 17) ** 2,
    w,
    gold,
    36,
    15,
)
for i in (0.216, 0.123, 0.092, -0.119, -0.209, -0.492, -0.547):
    ring(fork + Z * i, Z, 0.024, w, rim, 0.007)
    stud(fork + Z * i, 0.031, w, gold, 12)
line(lambda t: fork - Z * (0.576 + 0.093 * t), lambda t: 0.024 * (1 - t), w, rim, 8, 9)
for s in sides:
    c = fork + X * s * 0.069 + Z * 0.272
    arc(
        [fork + Z * 0.139, c - X * s * 0.011 - Z * 0.092, c],
        lambda t: 0.011 + 0.009 * t,
        w,
        rim,
    )
    line(lambda t: c + Z * 0.389 * t, 0.017, w, iron, 8, 9)
    line(lambda t: c + Z * 0.389 * t + F * 0.008, 0.014, w, azure, 8, 9)
    arc([c + F * 0.008, fork + Z * 0.239 + F * 0.008], 0.007, w, azure)
    loop(c - X * s * 0.043 - Z * 0.054, X * 0.024, Z * 0.022, 0.0047, w, gold, 14)
w = group("Note")
stud(note, 0.037, w, light, 22)
for i in sides:
    line(
        lambda t: note + Z * i * (0.034 + 0.074 * t),
        lambda t: 0.004 * (1 - t),
        w,
        rim,
        7,
        6,
    )
loop(note, X * 0.052, Z * 0.077, 0.003, w, light, 31)
mesh.finish("A Familiar Song")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    hiss = cue(2, 11, 16, 29)
    draw = cue(11, 26, 33, 46)
    open_ = cue(19, 31, 43, 53)
    sing = cue(32, 46, 51, 69)
    answer = cue(36, 48, 48, 67)
    recoil = cue(51, 64, 68, 87)
    hit = beat("Hit", 0.031, 0.139, 0.21, 0.56)
    gasp = beat("Hit", 0.191, 0.472, 0.649, 0.981)
    call = beat("Victory", 0.018, 0.191, 0.294, 0.514)
    trill = beat("Victory", 0.196, 0.389, 0.571, 0.767)
    end = beat("Victory", 0.553, 0.767, 0.793, 0.967)
    drop = beat("Yield", 0.026, 0.567)
    hush = beat("Yield", 0.318, 0.947)
    off = V(
        (
            0.021 * cos(p)
            + 0.047 * walk * cos(p)
            - 0.052 * hiss
            - 0.087 * draw
            + 0.097 * sing
            - 0.069 * recoil
            + 0.129 * hit
            - 0.063 * gasp
            - 0.074 * call
            + 0.059 * trill
            - 0.052 * end
            + 0.098 * drop,
            0.014 * sin(p)
            + 0.073 * draw
            - 0.149 * sing
            + 0.074 * recoil
            + 0.118 * hit
            - 0.071 * gasp
            + 0.041 * call
            + 0.032 * trill
            - 0.051 * end
            + 0.081 * hush,
            -0.023
            - 0.012 * cos(p)
            - 0.071 * walk
            - 0.053 * walk * cos(2 * p)
            - 0.034 * hiss
            - 0.037 * draw
            - 0.119 * sing
            - 0.031 * recoil
            - 0.081 * hit
            - 0.14 * gasp
            - 0.032 * call
            - 0.048 * trill
            - 0.121 * end
            - 0.177 * drop
            - 0.141 * hush,
        )
    )
    key("Root", Q(), off)
    ripple = (
        0.079 * sin(2 * p)
        + 0.196 * walk * cos(p)
        + 0.128 * hiss
        - 0.26 * draw
        + 0.346 * sing
        - 0.27 * recoil
        + 0.329 * hit
        - 0.229 * gasp
        - 0.215 * call
        + 0.195 * trill
        - 0.209 * end
        + 0.268 * hush
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.204 * F * cos(phase) + 0.149 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.226 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.051 * sin(phase)
                - 0.187 * walk * cos(phase)
                - 0.07 * draw
                - 0.141 * sing
                - 0.124 * hit
                - 0.167 * gasp
                - 0.148 * end
                - 0.183 * drop,
            )
            @ Q(Y, -s * (0.049 + 0.512 * abs(ripple) + 0.067 * walk + 0.139 * drop)),
            Z
            * (
                0.023
                - 0.951 * off.z
                + 0.045 * walk
                + 0.034 * draw
                + 0.071 * sing
                + 0.084 * hit
                + 0.089 * gasp
                + 0.078 * end
                + 0.096 * drop
            ),
        )
        key(
            f"Bell.{s}",
            Q(X, 0.091 * cos(phase) + 0.849 * ripple)
            @ Q(Y, 0.093 * sin(phase) - 0.31 * ripple),
        )
    bend = Q(
        Z,
        0.076 * cos(p)
        - 0.162 * walk * cos(p)
        + 0.237 * hiss
        - 0.415 * draw
        + 0.467 * sing
        - 0.394 * recoil
        - 0.349 * hit
        + 0.212 * gasp
        + 0.281 * call
        - 0.303 * trill
        + 0.216 * end
        + 0.291 * hush,
    ) @ Q(
        X,
        -0.013
        + 0.026 * sin(p)
        + 0.123 * walk
        - 0.061 * hiss
        - 0.22 * draw
        + 0.233 * sing
        - 0.189 * recoil
        - 0.291 * hit
        + 0.315 * gasp
        - 0.134 * call
        - 0.142 * trill
        + 0.302 * end
        + 0.511 * hush,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.039
            + 0.149 * sin(p)
            + 0.132 * walk * cos(p)
            - 0.451 * hiss
            + 0.537 * draw
            - 0.381 * sing
            + 0.286 * recoil
            + 0.503 * hit
            - 0.363 * gasp
            - 0.492 * call
            + 0.478 * trill
            - 0.283 * end
            - 0.428 * hush,
        )
        @ Q(
            X,
            -0.151
            + 0.069 * cos(p)
            - 0.09 * walk
            + 0.186 * hiss
            - 0.149 * open_
            - 0.147 * sing
            + 0.217 * recoil
            + 0.142 * hit
            + 0.187 * gasp
            - 0.071 * call
            - 0.263 * trill
            + 0.239 * end
            + 0.236 * hush,
        ),
    )
    key(
        "Jaw",
        Q(
            X,
            0.017
            + 0.029 * sin(2 * p)
            + 0.04 * walk
            - 0.061 * hiss
            + 0.145 * open_
            + 0.048 * sing
            - 0.059 * recoil
            + 0.127 * hit
            - 0.062 * gasp
            + 0.058 * call
            + (0.118 + 0.061 * cos(11 * p)) * trill
            - 0.063 * end
            - 0.058 * hush,
        ),
    )
    key(
        "Crown",
        Q(Y, 0.046 * cos(p) + 0.526 * ripple),
        Z
        * (
            0.009 * sin(2 * p)
            + 0.02 * walk
            + 0.039 * open_
            + 0.04 * sing
            - 0.017 * recoil
            + 0.039 * hit
            + 0.063 * trill
            - 0.021 * hush
        ),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.021 * sin(p)
                    + 0.039 * walk
                    + 0.079 * hiss
                    - 0.063 * draw
                    + 0.332 * sing
                    - 0.064 * recoil
                    + 0.129 * hit
                    + 0.031 * gasp
                    + 0.069 * call
                    - 0.073 * trill
                    + 0.126 * end
                    + 0.076 * hush,
                    0.13 * walk * cos(p)
                    - 0.079 * hiss
                    + 0.169 * draw
                    - 0.342 * sing
                    + 0.093 * recoil
                    + 0.091 * hit
                    - 0.129 * gasp
                    - 0.141 * call
                    + 0.066 * trill
                    - 0.153 * end
                    + 0.106 * drop,
                    0.04 * cos(p)
                    - 0.079 * walk
                    + 0.108 * hiss
                    + 0.156 * draw
                    - 0.071 * sing
                    + 0.113 * recoil
                    + 0.137 * hit
                    - 0.188 * gasp
                    + 0.194 * call
                    + 0.118 * trill
                    - 0.151 * end
                    - 0.188 * drop,
                )
            )
            q = (
                Q(Z, 0.19 * sin(p) + 0.52 * ripple)
                @ Q(
                    X,
                    0.058 * sin(p)
                    + 0.157 * walk
                    + 0.117 * hiss
                    - 0.414 * draw
                    + 1.287 * sing
                    - 0.177 * recoil
                    - 0.263 * hit
                    + 0.567 * gasp
                    + 0.216 * call
                    - 0.193 * trill
                    + 0.919 * end
                    + 0.583 * hush,
                )
                @ Q(
                    Y,
                    0.065 * sin(p)
                    - 0.119 * walk
                    + 0.139 * hiss
                    - 0.347 * draw
                    + 0.416 * sing
                    - 0.137 * recoil
                    - 0.457 * hit
                    + 0.027 * gasp
                    + 0.141 * call
                    - 0.437 * trill
                    + 0.079 * end
                    - 0.173 * hush,
                )
            )
            key(
                "Note",
                Q(
                    Y,
                    0.178 * sin(p)
                    + 0.366 * walk
                    + 0.411 * draw
                    + 2.334 * answer
                    + 0.446 * hit
                    + 0.481 * call
                    - 0.491 * trill
                    + 0.217 * hush,
                ),
                (q.inverted() @ (V((0, -2.269, 1.281)) - target - off) - (note - h))
                * answer
                + Z * 0.009 * sin(2 * p) * (1 - answer),
            )
        else:
            target = h + V(
                (
                    0.029 * sin(p)
                    - 0.093 * walk
                    - 0.134 * hiss
                    - 0.284 * draw
                    - 0.063 * sing
                    - 0.117 * recoil
                    - 0.089 * hit
                    - 0.209 * gasp
                    - 0.169 * call
                    - 0.118 * trill
                    - 0.233 * end
                    - 0.241 * hush,
                    -0.147 * walk * cos(p)
                    - 0.098 * hiss
                    - 0.231 * draw
                    + 0.164 * sing
                    - 0.161 * recoil
                    + 0.057 * hit
                    - 0.176 * gasp
                    - 0.146 * call
                    + 0.086 * trill
                    - 0.226 * end
                    + 0.113 * drop,
                    0.046 * cos(p)
                    - 0.277 * walk
                    - 0.092 * hiss
                    - 0.114 * draw
                    - 0.184 * sing
                    + 0.109 * recoil
                    + 0.091 * hit
                    - 0.394 * gasp
                    + 0.103 * call
                    + 0.183 * trill
                    - 0.394 * end
                    - 0.551 * drop
                    - 0.121 * hush,
                )
            )
            q = Q(
                Z,
                -0.211
                + 0.24 * cos(p)
                - 0.441 * walk
                - 0.381 * hiss
                - 0.931 * draw
                + 0.14 * sing
                - 0.429 * recoil
                + 0.416 * hit
                - 0.719 * gasp
                - 0.759 * call
                + 0.103 * trill
                - 1.296 * end
                - 0.313 * hush,
            ) @ Q(
                Y,
                0.096 * sin(p)
                + 0.41 * walk
                - 0.236 * hiss
                + 0.761 * draw
                - 0.116 * sing
                + 0.386 * recoil
                - 0.164 * hit
                + 0.769 * gasp
                - 0.263 * call
                - 0.396 * trill
                + 0.224 * end
                + 1.714 * hush,
            )
            for j in range(5):
                u = 5 + 4 * j
                key(
                    f"Digit.{j}",
                    Q(
                        Y,
                        0.154 * sin(2 * p + 0.938 * j)
                        + 0.126 * walk
                        + 0.567 * cue(u, u + 7, u + 13, u + 28)
                        - 0.153 * sing
                        + 0.296 * recoil
                        + 0.398 * hit
                        + 0.342 * gasp
                        + 0.631 * call
                        + 0.263 * sin(6 * p + 0.813 * j) * trill
                        + 0.331 * end
                        + 0.416 * hush,
                    )
                    @ Q(Z, 0.097 * cos(p + j) + 0.051 * j + 0.09 * ripple),
                )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.567 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
