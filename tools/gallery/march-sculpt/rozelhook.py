"""Rozel Hook. First Cry.
Blender 4.3.2 -- rozelhook.py -- rozel_hook/model.glb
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
rng = random.Random(6991)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Rozel Hook", bpy.data.armatures.new("Rivet Hospice")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.061, 1.674))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.103 * s, 0.007, 0.997))
    k = V((0.167 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.202 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.207 * s, 0.014, 1.481))
    k = V((-0.464, -0.081, 1.219)) if s < 0 else V((0.417, -0.088, 1.143))
    h = V((-0.475, -0.251, 1.552)) if s < 0 else V((0.314, -0.391, 1.112))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
joint("Skirt", V((0, 0, 1.089)), V((0, 0, 0.718)), "Root")
joint("Veil", head + Z * 0.179 + Y * 0.147, head + Y * 0.24 - Z * 0.343, "Head")
joint("Keys", V((0, -0.239, 1.137)), V((0, -0.263, 0.876)), "Root")
joint("Blanket", arms[1][2] + Y * 0.119, arms[1][2] + Y * 0.087 - Z * 0.377, "Hand.1")
joint("Elbow", arms[-1][1], arms[-1][1] - Y * 0.089, "Forearm.-1")
fingers = []
for j in range(5):
    p = arms[-1][2] + V((0.009, -0.074 + 0.033 * j, 0.061 + 0.011 * j))
    q = p + V((0.083 + 0.008 * j, -0.007, 0.087 - 0.011 * abs(j - 2)))
    r = q + V((0.078, -0.011, -0.059 + 0.011 * j))
    fingers.append((p, q, r))
    joint(f"Digit.{j}", p, q, "Hand.-1")
whistle = fingers[2][2]
joint("Whistle", whistle, whistle - Z * 0.133, "Digit.2")
joint("Cry", whistle - Z * 0.081, whistle - Z * 0.139, "Whistle")
lens = head + F * 0.139 + Z * 0.119
for s in sides:
    eye = lens + X * 0.067 * s
    joint(f"Iris.{s}", eye, eye + F * 0.032, "Head")
    # Independent dental links suspended from each hinge. The far ends meet the bib.
    for j in range(11):
        p = eye + X * 0.054 * s - Z * (0.038 + 0.041 * j)
        joint(f"Chain.{s}.{j}", p, p - Z * 0.041, "Root")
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
            if label == "Linen pallor":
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
    "Linen pallor", (0.388, 0.206, 0.139), 0.041, 0.598, cloth="linen"
)
shade = surface("Ash brown", (0.14, 0.053, 0.027))
rose = surface("Rosewood", (0.238, 0.068, 0.043))
crease = surface("Bitter line", (0.061, 0.017, 0.009))
black = surface("Blackened", (0.011, 0.005, 0.003), 0.23, 0.454)
glass = surface(
    "Ground glass", (0.294, 0.426, 0.461), 0.343, 0.403, 0.322, cloth="iron"
)
frost = surface("Ice", (0.42, 0.756, 0.944), 0.094, 0.316, 1.114)
glint = surface("Whistle note", (0.417, 0.811, 0.991), 0.146, 0.278, 2.443)
tooth = surface("Milk teeth", (0.667, 0.514, 0.309), 0.139, 0.424)
silver = surface("Pewter", (0.471, 0.424, 0.369), 0.783, 0.263)
ash = surface("Roots", (0.097, 0.058, 0.024))
beard = surface("Wisp", (0.266, 0.174, 0.11), 0.136, 0.539)
gold = surface("Rivets", (0.297, 0.146, 0.051), 0.84, 0.339, cloth="iron")
rim = surface("Molten brass", (0.568, 0.297, 0.073), 0.784, 0.304)
soot = surface("Iron boot", (0.019, 0.013, 0.011), 0.379, 0.471)
wood = surface("Leather", (0.071, 0.028, 0.012), 0.239, 0.412, cloth="linen")
leather = surface("Strap", (0.113, 0.039, 0.013), 0.26, 0.457)
gray = surface("Patina", (0.087, 0.047, 0.027), 0.41, 0.523)
iron = surface("Old cinder", (0.122, 0.044, 0.019), 0.679, 0.388, cloth="iron")
wool = surface("Hospital teal", (0.014, 0.039, 0.044), 0.106, 0.658, cloth="linen")
cloth = surface("Old flax", (0.382, 0.231, 0.124), 0.069, 0.734, cloth="linen")
silk = surface("Cornette", (0.594, 0.448, 0.317), 0.096, 0.629, cloth="linen")
rust = surface("Stitching", (0.198, 0.042, 0.017))
scarlet = surface("Red quilt", (0.149, 0.013, 0.009), 0.107, 0.651, cloth="linen")
weft = surface("Brocade", (0.337, 0.152, 0.04), 0.314, 0.487)
green = surface("Tincture", (0.044, 0.087, 0.014), 0.437, 0.21)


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
        (-0.03, 0.057, 0.049, 0.056),
        (-0.003, 0.095, 0.109, 0.027),
        (0.052, 0.099, 0.114, 0.007),
        (0.116, 0.106, 0.126, -0.002),
        (0.19, 0.103, 0.12, -0.009),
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
        - 0.013 * g(a, 0.073, 0.022) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.018 * g(a, 0.037, 0.026) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.027 * g(x, 0, 0.014) * g(z, 0.102, 0.049)
        + 0.028 * g(x, 0, 0.019) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
        - 0.007 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
    for j in range(4):
        line(
            lambda t: skin_at(
                s * (0.019 + 0.041 * t + 0.006 * j),
                0.074 - 0.072 * t + 0.007 * j,
                0.00047,
            ),
            lambda t: 0.00081 * sin(pi * t),
            face,
            shade,
            14,
            5,
        )
        line(
            lambda t: skin_at(
                s * (0.023 + 0.041 * t + 0.006 * j),
                0.072 - 0.074 * t + 0.007 * j,
                0.00067,
            ),
            lambda t: 0.00138 * sin(pi * t),
            face,
            skin,
            14,
            6,
        )
    for j in range(3):
        line(
            lambda t: skin_at(
                s * (0.038 + 0.037 * t + 0.007 * j),
                0.036 - 0.048 * t + 0.008 * j,
                0.00043,
            ),
            lambda t: 0.00081 * sin(pi * t),
            face,
            shade,
            13,
            4,
        )
    oval(
        head + Z * 0.071 + X * 0.099 * s,
        X * 0.019,
        Y * 0.016,
        Z * 0.042,
        skin,
        face,
        15,
        9,
    )
    for i in range(33):
        p = skin_at(s * rand(0.036, 0.073), rand(0.047, 0.097), 0.00037)
        stud(p, rand(0.00042, 0.0012), face, shade, 5)
for j in range(4):
    line(
        lambda t: skin_at(
            0.164 * (t - 0.5), 0.172 + 0.007 * j + 0.002 * cos(13 * t), 0.00046
        ),
        lambda t: 0.00077 * sin(t * pi),
        face,
        shade,
        23,
        4,
    )
for i in range(11):
    x = 0.007 * (i - 5)
    line(
        lambda t: skin_at(x, 0.03 + 0.021 * t - 0.012 * (x / 0.037) ** 2, 0.00047),
        lambda t: 0.00054 * sin(t * pi),
        face,
        shade,
        9,
        4,
    )


def mouth(t):
    return skin_at(
        0.094 * (t - 0.5),
        0.026 - 0.019 * (2 * t - 1) ** 2 + 0.001 * cos(13 * t),
        0.0031,
    )


for j in sides:
    line(
        lambda t: mouth(t) + Z * 0.0042 * j,
        lambda t: 0.0053 * sin(pi * t) ** 0.672,
        face,
        rose,
        28,
        7,
    )
line(mouth, lambda t: 0.0018 * sin(pi * t) ** 0.43, face, crease, 26, 6)
line(
    lambda t: skin_at((t - 0.5) * 0.069, 0.011 - 0.003 * cos(tau * t), 0.0005),
    lambda t: 0.00092 * sin(pi * t),
    face,
    shade,
    19,
    5,
)
for s in sides:
    # The orbital rims support two rotating frosted dials.
    e = lens + X * s * 0.067
    line(
        lambda t: e + Y * (0.018 + 0.086 * t),
        lambda t: 0.063 - 0.006 * t,
        face,
        iron,
        8,
        23,
    )
    for j in range(3):
        loop(
            e + Y * 0.018 * j,
            X * 0.064,
            Z * 0.064,
            0.0069,
            face,
            gold if not j else gray,
            31,
        )
    for j in range(16):
        a = tau * j / 16
        stud(e + X * 0.065 * cos(a) + Z * 0.065 * sin(a) + F * 0.004, 0.0046, face, rim)
    w = group(f"Iris.{s}")
    oval(e, X * 0.061, Y * 0.015, Z * 0.061, glass, w, 29, 13)
    for j in range(17):
        a = tau * j / 17

        def ray(t):
            d = 0.059 * t
            return e + V(
                (d * cos(a), -0.0158 * sqrt(max(0, 1 - (d / 0.061) ** 2)), d * sin(a))
            )

        line(ray, lambda t: 0.00096 * sin(pi * t), w, gray if j % 3 else frost, 11, 4)
    stud(e + F * 0.015, 0.009, w, frost, 12)
    if s == 1:
        arc(
            [
                e + F * 0.014,
                e + X * 0.018 + F * 0.015 + Z * 0.023,
                e + X * 0.032 + F * 0.011 + Z * 0.021,
                e + X * 0.043 + F * 0.007 + Z * 0.039,
            ],
            0.0018,
            w,
            black,
            14,
            4,
        )
    loop(e + X * s * 0.056 - Z * 0.036, X * 0.012, Z * 0.019, 0.0038, face, gold, 14)
for s in sides:
    arc(
        [lens + X * 0.014 * s, lens + F * 0.029 + Z * 0.011, lens + F * 0.036],
        0.006,
        face,
        gold,
        14,
        7,
    )
for s in sides:
    for j in range(31):
        a = s * (0.863 + 0.074 * j)
        p = skull(0.171 + rand(-0.013, 0.019), a)
        q = p - Z * rand(0.133, 0.231) + Y * 0.041
        arc(
            [p, p + X * s * 0.026 - Z * 0.029, q + Y * 0.024 + Z * 0.037, q],
            lambda t: 0.0062 * (1 - 0.94 * t),
            face,
            ash if j % 3 else beard,
            14,
            5,
        )


# Linen wings gather at a stitched headband, above each temple.
def cap(t, q):
    a = tau * q
    r = 0.142 * cos(t * pi * 0.4997) + 0.004 * sin(17 * a) * sin((1 - t) * pi)
    return head + V(
        (
            r * sin(a),
            0.029 - 1.269 * r * cos(a),
            0.056
            + 0.132 * max(0, cos(a)) ** 2
            + (0.234 - 0.122 * max(0, cos(a)) ** 2) * sin(t * pi * 0.5),
        )
    )


grid(23, 61, lambda t, q: (cap(t, q), face, (t, q)), silk)
for i in (0.018, 0.112, 0.161):
    line(lambda q: cap(i, q), 0.0049, face, cloth, 61, 5)
for s in sides:

    def wing(t, q):
        return head + V(
            (
                s * (0.079 + 0.281 * t + 0.037 * sin(pi * q)),
                0.016 + 0.126 * t + 0.141 * (q - 0.5),
                0.061
                + 0.174 * q
                + 0.144 * t
                + 0.042 * sin(pi * t)
                - 0.106 * q * t
                + 0.009 * cos(11 * t + 6 * q),
            )
        )

    grid(22, 13, lambda t, q: (wing(t, q), face, (t, q)), silk, s == 1)
    for i in (0, 0.122, 0.953, 1):
        line(lambda t: wing(t, i), 0.005, face, cloth, 24)
    for i in range(4):
        line(lambda t: wing(0.183 + 0.213 * i, t), 0.0027, face, cloth, 14)
w = group("Veil")


def veil(t, q):
    a = (q - 0.5) * 3.012
    r = 0.136 + 0.303 * t + 0.023 * sin(a * 11 + 7 * t)
    return head + V(
        (
            r * sin(a),
            0.119 + 0.179 * t + r * 0.563 * cos(a),
            0.219 - t * (1.238 + 0.076 * cos(7 * a)),
        )
    )


def drape(t):
    return mix("Head", "Veil", ease(t / 0.189))


grid(27, 73, lambda t, q: (veil(t, q), drape(t), (t, q)), cloth)
for j in range(12):
    line(lambda t: veil(t, j / 11), 0.0041, drape, silk, 28, 5)
line(lambda q: veil(1, q), 0.0061, w, silk, 73)
for s in sides:
    for j in range(11):
        w = group(f"Chain.{s}.{j}")
        c = lens + X * 0.121 * s - Z * (0.038 + 0.041 * j)
        loop(c - Z * 0.004, X * 0.006, Y * 0.003 + Z * 0.012, 0.0031, w, gold, 13, 4)
        oval(c - Z * 0.021, X * 0.013, Y * 0.009, Z * 0.012, tooth, w, 13, 7)
        for k in sides:
            line(
                lambda t: c - Z * (0.024 + 0.014 * t) + X * 0.006 * k * (1 + 0.376 * t),
                lambda t: 0.0061 * (1 - 0.831 * t),
                w,
                tooth,
                7,
                5,
            )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.029 - 0.034 * t, 1.497 + 0.248 * t)),
    lambda t: 0.094 - 0.026 * t + 0.009 * cos(29 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.281) / 0.651)),
    skin,
    21,
    24,
)
for j in range(6):
    line(
        lambda v: V(
            (
                0.101 * sin(v * tau),
                -0.031 - 0.094 * cos(v * tau),
                1.507 + 0.013 * j + 0.02 * sin(v * tau + j * 0.94),
            )
        ),
        0.012,
        body,
        silk,
        26,
        6,
    )


def dress(t, q):
    z, x, y = profile(
        [
            (0.247, 0.518, 0.479),
            (0.573, 0.439, 0.392),
            (0.93, 0.307, 0.269),
            (1.106, 0.214, 0.192),
            (1.249, 0.249, 0.197),
            (1.381, 0.27, 0.214),
            (1.481, 0.237, 0.187),
            (1.547, 0.121, 0.129),
        ],
        t,
    )
    a = tau * q
    r = 0.019 * (1 - 0.671 * t) * cos(27 * a + 7 * t) + 0.007 * sin(9 * a - 13 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.043 * sin(9 * a) * max(0, 1 - 4 * t),
        )
    )


def wear(t):
    if t < 0.409:
        return mix("Skirt", "Root", ease((t - 0.197) / 0.213))
    return mix("Root", "Chest", ease((t - 0.446) / 0.166))


grid(45, 123, lambda t, v: (dress(t, v), wear(t), (v, t)), wool)
line(lambda q: dress(0.009, q), 0.008, group("Skirt"), gray, 127, 5)


def apron(t, q):
    a = (q - 0.5) * (0.493 - 0.318 * t)
    u = 0.044 + 0.679 * t
    return dress(u, a) + V(
        (0.027 * sin(a * tau), -0.027 * cos(a * tau), 0.009 * cos(q * 49) * (1 - t))
    )


def bib(t):
    return wear(0.044 + 0.679 * t)


grid(39, 68, lambda t, q: (apron(t, q), bib(t), (q, t)), cloth)
for i in range(10):
    line(lambda t: apron(t, (i + 0.323) / 10), 0.0034, bib, silk, 31, 5)
line(lambda v: apron(1, v), 0.006, body, silk, 41, 6)
for a, b in (
    (0.081, 0.167),
    (0.243, 0.619),
    (0.126, 0.371),
    (0.292, 0.171),
    (0.119, 0.781),
):

    def patch(t, q):
        return apron(a + 0.083 * t, b + 0.094 * q) + F * 0.008

    grid(
        8,
        6,
        lambda t, q: (patch(t, q), bib(a + 0.083 * t), (t, q)),
        rust if b < 0.2 or b > 0.7 else silk,
    )
    for j in range(6):
        for v in (0, 1):
            line(
                lambda t: patch((j + 0.156 * t) / 6, v + 0.134 * (t - 0.5)),
                0.0027,
                bib(a + 0.083 * j / 6),
                silk if b < 0.2 else rust,
                4,
                4,
            )
for s in sides:

    def strap(t, q):
        u = 0.421 + 0.579 * t
        a = (0.109 + 0.069 * (q - 0.5) + 0.059 * t) * s
        return dress(u, a) + V((0.024 * sin(a * tau), -0.041 * cos(a * tau), 0.029 * t))

    grid(
        26, 6, lambda t, q: (strap(t, q), wear(0.421 + 0.579 * t), (t, q)), wood, s < 0
    )
    for i in range(8):
        p = strap(0.121 + 0.113 * i, 0.5)
        stud(p + F * 0.007, 0.008, wear(0.491 + 0.066 * i), rim)
    arc(
        [
            strap(0.564, 0.56) + F * 0.006,
            strap(0.593, 0.997) + F * 0.039,
            strap(0.773, 0.926) + F * 0.036,
            strap(0.826, 0.816) + Y * 0.028,
        ],
        0.016,
        body,
        iron,
        17,
        9,
    )
    stud(strap(0.564, 0.56) + F * 0.016, 0.024, body, gold, 11)


def belt(t, q):
    a = tau * q
    return V((0.276 * sin(a), -0.246 * cos(a), 1.082 + 0.078 * t - 0.038 * cos(a)))


grid(5, 39, lambda t, q: (belt(t, q), hip, (q, t)), wood)
for j in range(19):
    stud(belt(0.571, j / 19), 0.008, hip, gold)
c = belt(0.461, 0) + F * 0.007
loop(c, X * 0.066, Z * 0.041, 0.007, hip, gold, 18)
for j in range(3):
    p = V((-0.311 + 0.061 * j, -0.153 - 0.044 * j, 0.978))
    line(
        lambda t: p + Z * (0.139 * t - 0.057),
        lambda t: 0.021 + 0.016 * (1 - ease((t - 0.533) / 0.287)),
        hip,
        green,
        14,
        13,
    )
    line(lambda t: p + Z * (0.081 + 0.014 * t), 0.021, hip, cloth, 4, 9)
    ring(p + Z * 0.071, Z, 0.022, hip, rim, 0.005, 15)
    ring(p, Z, 0.039, hip, wood, 0.014, 18)
w = group("Keys")
loop(c + F * 0.021 - Z * 0.06, X * 0.036, Z * 0.051, 0.006, w, gold, 19)
for i in range(4):
    a = c + F * 0.027 + X * 0.016 * (i - 1.5) - Z * 0.091
    b = a + X * 0.019 * (i - 1.5) - Z * (0.117 + 0.027 * sin(i * 4))
    loop(a, X * 0.014, Z * 0.02, 0.004, w, iron, 14)
    line(lambda t: a.lerp(b, t), 0.005, w, gold)
    for j in range(2):
        line(lambda t: b + Z * 0.011 * j + X * 0.017 * t, 0.004, w, iron, 5)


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
    sleeve(a, k, 0.106, 0.089, group(f"Thigh.{s}"), wool)
    w = group(f"Shin.{s}")
    if s < 0:
        sleeve(k, h, 0.097, 0.063, w, wood)
    else:
        for i in sides:
            arc(
                [
                    k + X * 0.047 * i,
                    k.lerp(h, 0.43) + X * 0.069 * i + F * 0.031,
                    h + X * 0.019 * i,
                ],
                0.022,
                w,
                iron,
                16,
                8,
            )
            for j in range(3):
                stud(
                    k.lerp(h, 0.156 + 0.092 * j) + X * 0.059 * i + F * 0.034,
                    0.009,
                    w,
                    gold,
                )
        line(lambda t: k.lerp(h, t), 0.028, w, soot, 7, 11)
    for j in range(3):
        ring(k.lerp(h, 0.791 + 0.076 * j), h - k, 0.059, w, iron, 0.015, 17)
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
    for i in range(5):
        p = boot(0.287 + 0.058 * i, 0.25)
        arc([p - X * 0.039, p + Z * 0.007, p + X * 0.039], 0.0041, w, leather, 8, 5)
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    u, v = axes(k - a)

    def puff(t, q):
        r = (
            0.119
            - 0.016 * t
            + 0.031 * sin(pi * t)
            + 0.017 * cos(13 * tau * q + 8 * t)
            + 0.011 * sin(21 * t + 10 * q)
        )
        return a.lerp(k, t) + r * (u * cos(tau * q) + v * sin(tau * q))

    grid(25, 52, lambda t, q: (puff(t, q), w, (t, q)), wool)
    oval(a, X * 0.117, Y * 0.131, Z * 0.122, wool, w, 22, 14)
    for j in range(6):
        line(lambda t: puff(t, (j - 0.521 * t) / 6), 0.0044, w, gray, 28, 4)
    for i in range(3):
        ring(a.lerp(k, 0.719 + 0.089 * i), k - a, 0.119, w, wool, 0.017, 21)
    w = group(f"Forearm.{s}")
    if s > 0:
        sleeve(k, h, 0.118, 0.071, w, wool)
        for i in range(3):
            ring(k.lerp(h, 0.837 + 0.071 * i), h - k, 0.076, w, cloth, 0.011, 17)
        w = group("Hand.1")
        oval(h, X * 0.101, Y * 0.033, Z * 0.064, skin, w, 19, 11)
        for j in range(4):
            c = h + Z * (0.026 * j - 0.039)
            pts = [
                c - X * 0.039,
                c - X * 0.092 + F * 0.006 - Z * 0.013,
                c - X * 0.169 + Y * 0.009 - Z * 0.034,
                c - X * 0.201 + Y * 0.046 - Z * 0.046,
            ]
            arc(pts, lambda t: 0.016 - 0.005 * t, w, skin, 13, 7)
            oval(pts[-1] + F * 0.011, X * 0.011, Y * 0.0018, Z * 0.007, silk, w, 8, 4)
            arc(
                [
                    c + X * 0.074 + F * 0.014,
                    c + F * 0.029,
                    c - X * 0.087 + F * 0.014 - Z * 0.009,
                ],
                0.0027,
                w,
                shade,
                11,
                4,
            )
        arc(
            [
                h + X * 0.023 + Z * 0.026,
                h - X * 0.058 + Z * 0.061,
                h - X * 0.119 + Z * 0.071 + Y * 0.019,
            ],
            0.018,
            w,
            skin,
        )

        # An empty quilt folds over the crook of the arm.
        def blanket(t, q):
            a = q * tau
            z, x, y, d = profile(
                [
                    (-0.419, 0.182, 0.094, -0.153),
                    (-0.177, 0.164, 0.124, -0.142),
                    (0.016, 0.19, 0.104, -0.069),
                    (0.125, 0.231, 0.131, -0.01),
                    (0.227, 0.159, 0.121, 0.032),
                    (0.274, 0.041, 0.036, 0.079),
                ],
                t,
            )
            r = 0.024 * cos(11 * a + 7 * t) + 0.016 * sin(21 * t + 8 * a)
            return h + V(
                (
                    d + (x + r) * sin(a),
                    0.151 - (y + r) * cos(a),
                    z + 0.047 * sin(5 * a) * (1 - t) ** 4,
                )
            )

        def fold(t):
            return mix("Blanket", "Hand.1", ease((t - 0.142) / 0.249))

        grid(39, 59, lambda t, q: (blanket(t, q), fold(t), (q, t)), scarlet)
        for i in range(12):
            line(
                lambda t: blanket(t, (i + 0.32 * sin(18 * t)) / 12),
                0.0036,
                fold,
                weft,
                41,
                4,
            )
            for j in range(4):
                t = 0.138 + 0.217 * j
                line(
                    lambda u: blanket(
                        t + 0.034 * sin(tau * u), i / 12 + 0.021 * cos(tau * u)
                    ),
                    0.0027,
                    fold(t),
                    weft,
                    13,
                    4,
                )
        line(lambda v: blanket(0.024, v), 0.009, group("Blanket"), gold, 59, 5)
        oval(
            h + Z * 0.233 + X * 0.058 + Y * 0.156,
            X * 0.138,
            Y * 0.079,
            Z * 0.042,
            scarlet,
            w,
            16,
            8,
        )
    else:
        u, v = axes(h - k)
        line(lambda t: k.lerp(h, t), 0.017, w, soot, 6, 11)
        for j in range(5):
            d = u * cos(j * tau / 5) + v * sin(j * tau / 5)
            arc(
                [k + d * 0.071, k.lerp(h, 0.47) + d * 0.044, h + d * 0.026],
                0.009,
                w,
                gold,
                13,
                7,
            )
            stud(k.lerp(h, 0.47) + d * 0.044, 0.014, w, rim, 10)
            arc(
                [k + d * 0.051, k.lerp(h, 0.5) - d * 0.031, h + d * 0.026],
                0.0042,
                w,
                iron,
                11,
                5,
            )
        ring(h, h - k, 0.035, w, iron, 0.014, 18)
        ring(k, h - k, 0.083, w, iron, 0.019, 21)
        gear = group("Elbow")
        line(lambda t: k + F * (t - 0.5) * 0.119, 0.08, gear, soot, 4, 21)
        loop(k + F * 0.069, X * 0.072, Z * 0.072, 0.011, gear, gold, 26)
        for j in range(15):
            d = X * cos(j * tau / 15) + Z * sin(j * tau / 15)
            line(
                lambda t: k + F * 0.078 + d * (0.013 + 0.067 * t),
                0.004,
                gear,
                rim,
                6,
                5,
            )
            stud(k + F * 0.072 + d * 0.083, 0.011, gear, iron)
        stud(k + F * 0.081, 0.022, gear, rim, 13)
        w = group("Hand.-1")
        for j, (p, q, r) in enumerate(fingers):
            arc([h, p - Z * 0.031, p], 0.0088, w, iron, 8, 6)
            stud(p, 0.016, w, rim, 10)
            b = group(f"Digit.{j}")
            for first, last in ((p, q), (q, r)):
                line(lambda t: first.lerp(last, t), 0.008, b, gold, 7, 7)
                stud(last, 0.012, b, rim, 8)
            if j != 2:
                line(
                    lambda t: r + V((0.011 * t, 0, -0.038 * t)),
                    lambda t: 0.009 * (1 - t),
                    b,
                    iron,
                    6,
                    6,
                )
w = group("Whistle")
c = whistle - Z * 0.046
loop(whistle - Z * 0.012, X * 0.012, Z * 0.021, 0.004, w, silver, 14)
line(lambda t: c + Y * 0.041 * (t - 0.5), 0.027, w, silver, 5, 17)
for s in sides:
    loop(c + Y * s * 0.021, X * 0.019, Z * 0.019, 0.005, w, gray, 16)
line(lambda t: c - Z * 0.078 * t, 0.019, w, silver, 5, 7)
ring(c - Z * 0.074, Z, 0.019, w, soot, 0.004, 11)
w = group("Cry")
for i in range(3):
    loop(
        whistle - Z * 0.081 + Y * 0.007 * i,
        X * (0.006 + 0.004 * i),
        Z * (0.006 + 0.004 * i),
        0.002,
        w,
        glint,
        19,
        5,
    )
mesh.finish("First Cry")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    cradle = cue(1, 11, 15, 28)
    check = cue(7, 18, 21, 33)
    breath = cue(15, 27, 33, 42)
    wake = cue(29, 42, 51, 68)
    note = cue(37, 48, 48, 68)
    settle = cue(51, 66, 72, 86)
    hit = beat("Hit", 0.016, 0.137, 0.231, 0.541)
    rock = beat("Hit", 0.19, 0.52, 0.644, 0.971)
    listen = beat("Victory", 0.027, 0.187, 0.256, 0.479)
    pray = beat("Victory", 0.197, 0.376, 0.497, 0.671)
    release = beat("Victory", 0.427, 0.649, 0.759, 0.961)
    drop = beat("Yield", 0.019, 0.497)
    wrap = beat("Yield", 0.343, 0.937)
    off = V(
        (
            0.016 * cos(p)
            + 0.047 * walk * cos(p)
            + 0.074 * cradle
            - 0.051 * check
            - 0.071 * breath
            + 0.086 * wake
            + 0.057 * settle
            + 0.103 * hit
            - 0.087 * rock
            + 0.06 * listen
            - 0.081 * pray
            + 0.097 * release
            + 0.091 * drop,
            0.008 * sin(p)
            - 0.037 * cradle
            + 0.023 * check
            + 0.041 * breath
            - 0.116 * wake
            + 0.036 * settle
            + 0.091 * hit
            - 0.066 * rock
            - 0.041 * listen
            + 0.069 * pray
            - 0.062 * release
            + 0.093 * wrap,
            -0.028
            - 0.017 * cos(p)
            - 0.066 * walk
            - 0.039 * walk * cos(2 * p)
            - 0.056 * cradle
            - 0.021 * check
            + 0.013 * breath
            - 0.089 * wake
            - 0.037 * settle
            - 0.079 * hit
            - 0.146 * rock
            - 0.073 * listen
            + 0.019 * pray
            - 0.089 * release
            - 0.14 * drop
            - 0.127 * wrap,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.082 * sin(2 * p)
        + 0.183 * walk * cos(p)
        + 0.153 * cradle
        - 0.216 * check
        - 0.137 * breath
        + 0.246 * wake
        - 0.171 * settle
        + 0.223 * hit
        - 0.187 * rock
        + 0.147 * listen
        - 0.187 * pray
        + 0.237 * release
        - 0.159 * wrap
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (
            0.168 * F * cos(phase)
            + (0.124 if s > 0 else 0.151) * Z * max(0, sin(phase)) ** 2
        )
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.229 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Iris.{s}",
            Q(
                Y,
                s
                * (
                    0.13 * sin(p)
                    + 0.176 * walk
                    + 0.268 * cradle
                    - 0.693 * check
                    + 0.81 * breath
                    - 1.049 * wake
                    + 0.431 * settle
                    - 0.807 * hit
                    + 0.253 * rock
                    - 0.497 * listen
                    + 0.749 * pray
                    - 0.968 * release
                    + 0.553 * wrap
                ),
            ),
        )
    key(
        "Skirt",
        Q(
            X,
            -0.048
            - 0.121 * walk
            - 0.046 * check
            - 0.081 * wake
            - 0.074 * hit
            - 0.118 * rock
            - 0.097 * release
            - 0.141 * drop,
        )
        @ Q(Y, 0.267 * wave),
        Z * (0.021 - 0.783 * off.z + 0.019 * walk + 0.039 * rock + 0.104 * drop),
    )
    key(
        "Keys",
        Q(Y, 0.118 * sin(2 * p) + 1.159 * wave)
        @ Q(
            X,
            -0.203
            + 0.119 * sin(p)
            - 0.176 * walk
            - 0.154 * cradle
            - 0.177 * wake
            - 0.213 * hit
            - 0.153 * rock
            - 0.179 * release
            - 0.367 * wrap,
        ),
    )
    bend = Q(
        Z,
        0.071 * sin(p)
        + 0.163 * walk * cos(p)
        + 0.236 * cradle
        - 0.167 * check
        - 0.193 * breath
        + 0.334 * wake
        - 0.129 * settle
        + 0.328 * hit
        - 0.157 * rock
        + 0.277 * listen
        - 0.223 * pray
        + 0.237 * release
        + 0.201 * wrap,
    ) @ Q(
        X,
        0.027
        + 0.021 * sin(p)
        + 0.107 * walk
        + 0.186 * cradle
        - 0.094 * check
        - 0.137 * breath
        + 0.221 * wake
        - 0.136 * settle
        - 0.274 * hit
        + 0.275 * rock
        + 0.187 * listen
        - 0.227 * pray
        + 0.149 * release
        + 0.439 * wrap,
    )
    key("Chest", bend)
    turn = (
        Q(
            Z,
            0.077
            + 0.166 * sin(p)
            - 0.17 * walk * cos(p)
            + 0.223 * cradle
            - 0.317 * check
            + 0.153 * breath
            - 0.381 * wake
            + 0.267 * settle
            - 0.431 * hit
            + 0.351 * rock
            + 0.253 * listen
            - 0.169 * pray
            - 0.413 * release
            + 0.146 * wrap,
        )
        @ Q(
            X,
            -0.168
            + 0.053 * cos(p)
            - 0.137 * walk
            + 0.331 * cradle
            + 0.123 * check
            + 0.186 * breath
            - 0.151 * wake
            + 0.177 * settle
            + 0.133 * hit
            + 0.207 * rock
            + 0.294 * listen
            - 0.161 * pray
            + 0.174 * release
            + 0.223 * wrap,
        )
        @ Q(Y, 0.054 - 0.636 * wave)
    )
    key("Head", turn)
    spin = bend @ turn
    headpoint = chest + bend @ (head - chest)
    key(
        "Veil",
        spin.inverted()
        @ Q(
            X,
            0.123
            + 0.046 * sin(p)
            + 0.194 * walk
            + 0.169 * cradle
            + 0.137 * wake
            + 0.153 * hit
            + 0.167 * rock
            + 0.178 * release
            + 0.139 * wrap,
        )
        @ Q(Y, 0.311 * wave),
        spin.inverted() @ Z * (0.026 * walk + 0.062 * rock + 0.181 * drop),
    )
    # Rotate each tooth about its own link, preserving the separation of the two temple hinges.
    middle = headpoint + spin @ (lens - head - Z * 0.038)
    axis = spin @ X
    run = V(
        (0.051 * sin(p) + 0.173 * wave, -0.203 - 0.11 * walk - 0.141 * wake, -1)
    ).normalized()

    def drape(s, t):
        return (
            middle
            + run * (0.428 * t)
            + axis * (0.121 * s * (1 - t**3.2))
            + F * (0.053 * sin(pi * t))
        )

    for s in sides:
        curve = [drape(s, j / 40) for j in range(41)]
        d = [0]
        for a, b in zip(curve, curve[1:]):
            d.append(d[-1] + (a - b).length)
        i = 1
        points = []
        for j in range(12):
            y = d[-1] * j / 11
            while i < 40 and y > d[i]:
                i += 1
            points.append(
                curve[i - 1].lerp(curve[i], (y - d[i - 1]) / (d[i] - d[i - 1]))
            )
        for j in range(11):
            old = lens + X * 0.121 * s - Z * (0.038 + 0.041 * j)
            key(
                f"Chain.{s}.{j}",
                (-Z).rotation_difference(points[j + 1] - points[j]),
                points[j] - old,
            )
    key(
        "Elbow",
        Q(
            Y,
            0.182 * sin(p)
            + 0.328 * walk
            - 0.49 * cradle
            + 0.62 * check
            + 1.147 * breath
            - 1.082 * wake
            + 0.48 * settle
            + 0.79 * hit
            - 0.413 * rock
            + 0.319 * listen
            + 0.94 * pray
            - 0.828 * release
            + 0.938 * wrap,
        ),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.033 * cos(p)
                    + 0.036 * walk
                    + 0.103 * cradle
                    - 0.069 * check
                    + 0.237 * wake
                    - 0.041 * settle
                    - 0.119 * hit
                    + 0.137 * rock
                    + 0.179 * listen
                    - 0.027 * pray
                    + 0.119 * release
                    + 0.061 * wrap,
                    0.096 * walk * cos(p)
                    - 0.169 * cradle
                    - 0.107 * check
                    - 0.286 * wake
                    + 0.047 * settle
                    + 0.087 * hit
                    - 0.181 * rock
                    - 0.196 * listen
                    - 0.07 * pray
                    - 0.22 * release
                    + 0.148 * wrap,
                    0.039 * sin(p)
                    - 0.239 * walk
                    - 0.226 * cradle
                    + 0.096 * check
                    - 0.173 * wake
                    + 0.073 * settle
                    + 0.117 * hit
                    - 0.296 * rock
                    - 0.249 * listen
                    + 0.193 * pray
                    + 0.117 * release
                    - 0.504 * wrap,
                )
            )
            q = (
                Q(
                    Z,
                    0.311 * wave
                    + 0.131 * walk
                    + 0.142 * cradle
                    - 0.144 * check
                    - 0.143 * breath
                    + 0.213 * wake
                    + 0.291 * hit
                    - 0.093 * listen
                    - 0.186 * pray
                    + 0.141 * release
                    + 0.249 * wrap,
                )
                @ Q(
                    X,
                    0.083 * cos(p)
                    + 0.611 * walk
                    + 0.679 * cradle
                    - 0.226 * check
                    + 0.203 * breath
                    + 0.793 * wake
                    - 0.197 * settle
                    - 0.419 * hit
                    + 0.644 * rock
                    + 0.546 * listen
                    - 0.173 * pray
                    + 0.179 * release
                    + 1.224 * wrap,
                )
                @ Q(
                    Y,
                    0.077 * sin(p)
                    + 0.263 * walk
                    + 0.193 * cradle
                    - 0.447 * check
                    + 0.186 * breath
                    + 0.534 * wake
                    - 0.237 * settle
                    - 0.418 * hit
                    + 0.229 * rock
                    + 0.364 * listen
                    - 0.473 * pray
                    + 0.217 * release
                    - 0.327 * wrap,
                )
            )
            for j in range(5):
                u = 8 + j * 3
                finger = Q(
                    Y,
                    0.156 * sin(2 * p + 0.834 * j)
                    + 0.211 * walk
                    + 0.236 * cradle
                    - 0.347 * cue(u, u + 4, u + 8, u + 12)
                    - 0.144 * breath
                    + 0.29 * wake
                    - 0.114 * settle
                    + 0.417 * hit
                    + 0.227 * rock
                    + 0.371 * listen
                    - 0.417 * pray
                    + 0.264 * release
                    + 0.39 * wrap,
                )
                key(f"Digit.{j}", finger)
                if j == 2:
                    hold = finger
            jointpoint = fingers[2][0]
            anchor = q @ (jointpoint - h + hold @ (whistle - jointpoint))
            swing = Q(
                X,
                0.089 * sin(p)
                + 0.169 * walk
                - 0.261 * cradle
                + 0.217 * check
                - 0.831 * breath
                + 0.333 * wake
                - 0.227 * settle
                + 0.361 * hit
                - 0.246 * rock
                + 0.191 * listen
                - 0.42 * pray
                + 0.47 * release
                + 0.393 * wrap,
            ) @ Q(Y, 0.74 * wave)
            key("Whistle", (q @ hold).inverted() @ swing)
            target = target.lerp(
                headpoint
                + spin @ V((-0.023, -0.169, 0.021))
                - anchor
                + swing @ (Z * 0.121),
                breath,
            )
            key(
                "Cry",
                Q(Y, 0.167 * sin(p) + 0.54 * wave + 1.636 * note),
                (
                    swing.inverted() @ (V((0, -2.217, 1.279)) - target - off - anchor)
                    + Z * 0.081
                )
                * note,
            )
        else:
            target = h + V(
                (
                    0.019 * sin(p)
                    + 0.03 * walk
                    - 0.097 * cradle
                    + 0.069 * check
                    - 0.037 * breath
                    + 0.083 * wake
                    - 0.089 * settle
                    + 0.072 * hit
                    - 0.094 * rock
                    - 0.117 * listen
                    + 0.079 * pray
                    - 0.06 * release
                    - 0.079 * wrap,
                    0.022 * cos(p)
                    - 0.048 * walk * cos(p)
                    - 0.056 * cradle
                    + 0.073 * check
                    - 0.046 * breath
                    + 0.119 * wake
                    + 0.022 * settle
                    + 0.103 * hit
                    - 0.091 * rock
                    - 0.064 * listen
                    + 0.012 * pray
                    - 0.056 * release
                    - 0.067 * wrap,
                    0.021 * sin(p)
                    + 0.061 * walk
                    + 0.173 * cradle
                    - 0.019 * check
                    + 0.073 * breath
                    - 0.071 * wake
                    + 0.119 * settle
                    + 0.156 * hit
                    + 0.043 * rock
                    + 0.197 * listen
                    + 0.063 * pray
                    + 0.133 * release
                    + 0.094 * wrap,
                )
            )
            q = Q(Z, 0.426 * wave) @ Q(
                Y,
                0.096 * cos(p)
                + 0.146 * walk
                - 0.213 * cradle
                + 0.184 * check
                - 0.157 * breath
                + 0.139 * wake
                - 0.187 * settle
                + 0.286 * hit
                - 0.246 * rock
                - 0.283 * listen
                + 0.206 * pray
                - 0.214 * release
                - 0.217 * wrap,
            )
            key(
                "Blanket",
                q.inverted()
                @ Q(
                    X,
                    -0.216
                    + 0.047 * sin(p)
                    - 0.141 * walk
                    - 0.163 * cradle
                    - 0.169 * wake
                    - 0.188 * hit
                    - 0.137 * rock
                    - 0.154 * release
                    - 0.211 * wrap,
                )
                @ Q(Y, 0.534 * wave),
                q.inverted() @ Z * (0.034 * walk + 0.064 * rock + 0.124 * drop),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.41 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
