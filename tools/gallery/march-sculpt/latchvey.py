"""Latch Vey. Nullstreet goes last.
Blender 4.3.2 -- latchvey.py -- latch_vey_counterfactual_lamplighter/model.glb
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
rng = random.Random(76131)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Latch Vey", bpy.data.armatures.new("Seven shutters")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.957))
chest = V((0, 0.004, 1.174))
head = V((0, -0.034, 1.706))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.118 * s, 0.017, 0.988))
    k = V((0.156 * s, -0.117 + 0.07 * s, 0.538))
    h = V((0.191 * s, 0.013 + 0.113 * s, 0.149))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.186 * F, f"Shin.{s}")
    a = V((0.207 * s, 0, 1.51))
    k = V((0.281 * s, -0.042, 1.226))
    h = V((0.401 * s, -0.125, 0.976))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.139 * Z, f"Forearm.{s}")
    joint(
        f"Cape.{s}", V((0.171 * s, 0.136, 1.336)), V((0.273 * s, 0.206, 0.549)), "Chest"
    )
    joint(
        f"Skirt.{s}", V((0.198 * s, 0.038, 0.986)), V((0.231 * s, 0.041, 0.547)), "Root"
    )
    joint(
        f"Pouch.{s}",
        V((0.179 * s, -0.131, 1.014)),
        V((0.218 * s, -0.193, 0.748)),
        "Root",
    )
    joint(f"Lock.{s}", head + X * 0.088 * s, head + X * 0.124 * s - Z * 0.067, "Head")
handle = arms[-1][-1] + V((0.001, -0.018, -0.093))
lamp = handle - Z * 0.243
joint("Lantern.-1", handle, lamp, "Hand.-1")
joint("Refuge", lamp, lamp + 0.09 * Z, "Lantern.-1")
for i in range(7):
    a = V((-0.092 + i * 0.043, -0.204 + 0.004 * i, 1.008 - 0.021 * sin(i * 0.61)))
    joint(f"Key.{i}", a, a - Z * (0.149 + 0.041 * sin(2 * i)), "Root")
joint("Atlas", V((0, 0.172, 1.349)), V((0, 0.309, 1.358)), "Chest")
pole = V((-0.236, 0.209, 1.541))
joint("Post", pole, pole + Z * 0.398 - X * 0.11, "Atlas")
joint(
    "Chime", pole + V((-0.164, 0.002, 0.364)), pole + V((-0.164, 0.002, 0.293)), "Post"
)
joint("Tally", V((-0.114, -0.198, 1.064)), V((-0.183, -0.229, 0.862)), "Root")
joint("Red sash", V((-0.044, -0.198, 0.974)), V((-0.063, -0.241, 0.468)), "Root")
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
            if label == "Brick rose":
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
    "Brick rose", (0.356, 0.192, 0.138), rough=0.646, cloth="linen"
)
shade = surface("Furnace tan", (0.157, 0.067, 0.038))
rose = surface("Lip", (0.251, 0.088, 0.061))
crease = surface("Underlip", (0.06, 0.016, 0.009))
black = surface("Coal", (0.012, 0.007, 0.005))
white = surface("Sclera", (0.486, 0.392, 0.304))
iris = surface("Mahogany", (0.138, 0.055, 0.019))
glint = surface("Ember", (0.948, 0.799, 0.57), light=0.581)
hair = surface("Roan", (0.049, 0.031, 0.024), 0.079, 0.512)
silver = surface("Gray temples", (0.169, 0.134, 0.113), 0.057, 0.536)
ash = surface("Coffee", (0.029, 0.017, 0.012))
gold = surface("Copper", (0.314, 0.145, 0.051), 0.773, 0.414)
rim = surface("Watch brass", (0.56, 0.323, 0.104), 0.765, 0.326)
tin = surface("Rain silver", (0.363, 0.319, 0.26), 0.779, 0.446)
wood = surface("Key fob", (0.124, 0.067, 0.039), 0.126, 0.568, cloth="iron")
soot = surface("Brownstone", (0.054, 0.031, 0.019), 0.161, 0.572, cloth="iron")
felt = surface("Rain cape", (0.051, 0.043, 0.041), 0.239, 0.463, cloth="linen")
wool = surface("Aubergine", (0.093, 0.062, 0.058), 0.071, 0.746, cloth="linen")
linen = surface("Docket", (0.343, 0.261, 0.193), 0.121, 0.679, cloth="linen")
red = surface("Signal red", (0.179, 0.043, 0.034), 0.141, 0.617, cloth="linen")
yellow = surface("Watch band", (0.46, 0.241, 0.062), 0.117, 0.626, cloth="linen")
glass = surface("Honey glass", (0.394, 0.111, 0.024), 0.171, 0.287, 0.576)
fire = surface("Lantern", (0.992, 0.399, 0.071), 0.11, 0.293, 3.14)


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


# Lower-set outer brows and a square chin, with a slight hollow above
# the corners of the mouth and a sun-worn fold beneath each eye.
face = group("Head")


def g(x, a, b):
    return exp(-(((x - a) / b) ** 2))


def breadth(z):
    rows = [
        (-0.037, 0.002, 0.003, 0.076),
        (-0.029, 0.046, 0.053, 0.047),
        (-0.007, 0.073, 0.081, 0.018),
        (0.044, 0.084, 0.103, 0.003),
        (0.089, 0.096, 0.11, -0.004),
        (0.126, 0.095, 0.116, -0.006),
        (0.159, 0.096, 0.111, -0.008),
        (0.194, 0.087, 0.098, -0.012),
        (0.221, 0.062, 0.072, -0.009),
        (0.24, 0.003, 0.003, -0.01),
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
        0.017 * g(x, 0, 0.044) * g(z, -0.009, 0.016)
        + 0.014 * g(x, 0, 0.04) * g(z, 0.029, 0.024)
        + 0.012 * g(a, 0.058, 0.022) * g(z, 0.078, 0.021)
        - 0.012 * g(a, 0.061, 0.023) * g(z, 0.039, 0.02)
        - 0.009 * g(a, 0.038, 0.021) * g(z, 0.104, 0.015)
        + 0.009 * g(a, 0.032, 0.023) * g(z, 0.131, 0.01)
        + 0.007 * g(x, 0, 0.013) * g(z, 0.124, 0.023)
        + 0.023 * g(x, 0, 0.013) * g(z, 0.093, 0.046)
        + 0.024 * g(x, 0, 0.017) * g(z, 0.067, 0.012)
        + 0.014 * g(a, 0.017, 0.008) * g(z, 0.06, 0.008)
        - 0.003 * g(a, 0.023 + 0.43 * (0.058 - z), 0.004) * g(z, 0.044, 0.023)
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
    lambda t, v: (skull(-0.037 + 0.277 * t, (v - 0.5) * tau), face, (v, t)),
    skin,
)
for s in sides:
    c = skin_at(s * 0.015, 0.06, 0.001)
    oval(c, X * 0.0052, Y * 0.0022, Z * 0.0022, shade, face, 11, 7)

    def lid(t, v, push=0):
        x = 0.017 + 0.044 * t
        width = max(0, sin(pi * t))
        z = 0.106 + 0.00127 * width - 0.0021 * t + 0.0063 * v * width**0.77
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
        t = 0.478 + cos(tau * u) * r * v / 0.044
        y = 0.087 + sin(tau * u) * r * v / 0.0063
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0073, 0.00063), (black, 0.0042, 0.0011)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.478 - 0.048 * s, 0.449, 0.0017), 0.00112, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.061 * t),
            0.132 + 0.005 * sin(t * pi) - 0.009 * t + 0.0021 * s,
            0.0026,
        )

    line(
        brow,
        lambda t: 0.0052 * (1 - 0.39 * t) * sin(0.159 + 2.971 * t) ** 0.54,
        face,
        hair,
        21,
        7,
    )
    for i in range(18):
        t = i / 21
        arc(
            [brow(t), brow(t + 0.033) + F * 0.005 + Z * 0.003, brow(t + 0.111)],
            lambda u: 0.0012 * (1 - 0.964 * u),
            face,
            ash,
            6,
            4,
        )
    for i in range(2):
        line(
            lambda t: skin_at(
                s * (0.062 + 0.016 * t), 0.106 - 0.004 * i + 0.004 * sin(5 * t), 0.0002
            ),
            lambda t: 0.00042 * sin(pi * t),
            face,
            shade,
            11,
            4,
        )
    e = head + X * 0.092 * s + Z * 0.076
    oval(e, X * 0.018, Y * 0.018, Z * 0.039, skin, face, 17, 11)
    oval(
        e + X * 0.008 * s + F * 0.012,
        X * 0.009,
        Y * 0.004,
        Z * 0.024,
        rose,
        face,
        13,
        8,
    )
    arc(
        [
            e + F * 0.012,
            e + X * 0.007 * s + F * 0.011 + Z * 0.034,
            e + X * 0.016 * s + Z * 0.027,
            e + X * 0.017 * s - Z * 0.005,
            e - Z * 0.031,
        ],
        0.0044,
        face,
        skin,
    )
    stud(e - Z * 0.029 + F * 0.014, 0.0052, face, gold)
for j in range(2):
    line(
        lambda t: skin_at(
            (t - 0.5) * 0.102, 0.147 + j * 0.01 + 0.0014 * cos(15 * t), 0.00034
        ),
        lambda t: 0.00052 * sin(pi * t),
        face,
        shade,
        18,
        4,
    )


def lip(t):
    x = 0.073 * (t - 0.5)
    return skin_at(x, 0.024 + 0.0011 * cos(12 * t) - 0.004 * (x / 0.039) ** 2, 0.004)


for s in sides:

    def curve(t, v):
        v1 = (0.009 if s == 1 else 0.01) * sin(t * pi) ** 0.639
        return lip(t) + Z * (v1 * s * v) + F * (0.0027 * sin(pi * v) - 0.003 * v)

    grid(25, 7, lambda t, v: (curve(t, v), face, (t, v)), rose, s == 1)
line(lip, lambda t: 0.00143 * sin(t * pi) ** 0.6, face, crease, 21, 5)


# Hair pinned against rain, with an uneven lower bun and wet flyaways.
def scalp(t, a):
    z = 0.24 - (0.189 - 0.14 * g(abs(a), 0, 1.497)) * t
    q = 0.009 + 0.002 * cos(31 * a + 7 * t)
    return skull(z, a) + V((sin(a) * q, -cos(a) * q, 0.01))


grid(42, 104, lambda t, v: (scalp(t, (v - 0.5) * tau), face, (v, t)), hair, True)
for s in sides:
    for j in range(67):
        a = 0.021 + (j + rand(0, 0.79)) * 0.043

        def strand(t):
            b = (a + 0.963 * t + 0.046 * sin(9 * t)) * s
            return scalp(0.976 - 0.91 * t, b) + V(
                (sin(b), -cos(b), 0.61)
            ) * 0.008 * sin(t * pi)

        line(
            strand,
            lambda t: 0.0029 * sin(0.032 + 3.101 * t) ** 0.671,
            face,
            rng.choice([hair, hair, silver, ash]),
            15,
            5,
        )
    for j in range(24):
        a = 0.341 + j * 0.039
        pts = [
            scalp(0.63, s * a),
            scalp(0.787, s * (a + 0.298)) + X * 0.008 * s,
            skull(0.112, (a + 0.609) * s) + F * 0.009 + X * 0.017 * s,
            skull(0.058, (a + 0.642) * s) + X * 0.021 * s,
        ]
        pts.append(pts[-1] + V((rand(-0.016, 0.016), 0.037, rand(-0.069, -0.006))))
        arc(
            pts,
            lambda u: 0.0048 * sin(0.117 + 3.009 * u) ** 0.667,
            group(f"Lock.{s}"),
            rng.choice([hair, hair, ash, silver]),
            19,
            6,
        )
bun = head + V((-0.04, 0.114, 0.143))
oval(bun, X * 0.083, Y * 0.076, Z * 0.094, hair, face, 28, 17)
for j in range(37):
    a = tau * j / 37
    line(
        lambda t: bun
        + V(
            (
                0.082 * sin(a + 1.131 * t) * sin(t * pi),
                0.081 * cos(a + 1.131 * t) * sin(t * pi),
                -0.094 * cos(t * pi),
            )
        ),
        lambda t: 0.0087 * sin(0.079 + 3.027 * t) ** 0.648,
        face,
        hair if j % 5 else ash,
        17,
        6,
    )
line(lambda t: bun + V((-0.113 + 0.226 * t, 0, -0.049 + 0.11 * t)), 0.0046, face, wood)
stud(bun + V((-0.113, 0, -0.049)), 0.011, face, gold)
# The two volumes of the folding district atlas have real page edges.
body = group("Chest")
hip = group("Root")


def plane(c, x, y, w, m):
    grid(3, 3, lambda t, v: (c + x * (2 * t - 1) + y * (2 * v - 1), w, (t, v)), m, True)


def box(c, x, y, z, w, m):
    for u, v, d in ((x, y, z), (z, x, y), (y, z, x)):
        for s in sides:
            plane(c + d * s, u * s, v, w, m)


def frame(c, x, y, w, m, r=0.004):
    for s in sides:
        line(lambda t: c + x * s + y * (2 * t - 1), r, w, m, 9, 5)
        line(lambda t: c + y * s + x * (2 * t - 1), r, w, m, 9, 5)


def folio(c, x, y, z, w, n):
    box(c, x, y, z, w, wood)
    for j in range(n):
        p = c + y * ((1.76 * j) / (n - 1) - 0.876)
        box(
            p,
            x * 0.997 + X * 0.002 * sin(j),
            y * (0.789 / n),
            z * 0.986 + Z * 0.002 * cos(j),
            w,
            linen if j % 3 else wool,
        )
    box(c + y, x * 1.04, y * 0.124, z * 1.019, w, soot)
    frame(c + y * 1.143, x * 0.91, z * 0.919, w, gold)


w = group("Atlas")
case = V((0, 0.268, 1.424))
folio(case - Y * 0.048, X * 0.243, Y * 0.051, Z * 0.251, w, 9)
folio(case + Y * 0.066, X * 0.247, Y * 0.059, Z * 0.258, w, 9)
p = case + Y * 0.138
plane(p, X * 0.215, Z * 0.23, w, linen)
frame(p, X * 0.217, Z * 0.229, w, rim)
for j in range(12):
    for k in range(8):
        if (j + k) % 5:
            c = p + V(((k - 3.5) * 0.047, 0.004, (j - 5.5) * 0.034))
            box(
                c,
                X * rand(0.011, 0.023),
                Y * 0.004,
                Z * rand(0.008, 0.015),
                w,
                wood if k % 3 else wool,
            )
arc(
    [
        p + V((-0.16, 0.013, -0.199)),
        p + V((0.046, 0.013, -0.093)),
        p + V((0.113, 0.013, 0.079)),
        p + V((0.019, 0.013, 0.181)),
    ],
    0.006,
    w,
    red,
    27,
)
for s in sides:
    c = p + X * 0.14 * s + Y * 0.022
    box(c, X * 0.021, Y * 0.006, Z * 0.268, w, wood)
    frame(c + Y * 0.008, X * 0.024, Z * 0.031, w, gold)
    for j in range(3):
        line(
            lambda t: c + Z * (0.093 * j - 0.101) + Y * (-0.307 * t), 0.011, w, soot, 10
        )
d = case + Z * 0.324
line(lambda t: d + X * (0.531 * t - 0.267), 0.059, w, linen, 18, 17)
for s in sides:
    q = d + X * 0.266 * s
    ring(q, X, 0.06, w, wood, 0.005)
    line(
        lambda t: q + 0.056 * t * (Y * sin(t * tau * 3) + Z * cos(t * tau * 3)),
        0.0037,
        w,
        wool,
        35,
        4,
    )
    ring(d + X * 0.163 * s, X, 0.062, w, wood, 0.013)
w = group("Post")
direction = Z * 0.398 - X * 0.11
line(lambda t: pole + direction * t, 0.0123, w, wood, 19, 11)
for j in range(6):
    ring(pole + direction * (0.009 + 0.183 * j), direction, 0.014, w, gold, 0.0047)
c = pole + direction
arc([c, c - X * 0.035, c - X * 0.057 - Z * 0.034], 0.005, w, gold)
stud(c, 0.018, w, rim, 13)


def bell(c, w):
    def at(t, v):
        z, r = profile(
            [
                (-0.083, 0.037),
                (-0.076, 0.033),
                (-0.048, 0.029),
                (-0.027, 0.023),
                (-0.019, 0.012),
                (-0.018, 0.001),
            ],
            t,
        )
        return c + V((r * cos(tau * v), r * sin(tau * v), z))

    grid(12, 22, lambda t, v: (at(t, v), w, (v, t)), gold)
    line(lambda v: at(0, v), 0.004, w, rim, 23, 5)
    loop(c - Z * 0.01, X * 0.009, Z * 0.014, 0.002, w, gold)
    stud(c - Z * 0.078, 0.007, w, soot)


bell(pole + V((-0.164, 0.002, 0.364)), group("Chime"))


def wrap(a, b, r0, r1, w, m):
    u, v = axes(b - a)

    def at(t, q):
        r = (
            r0 * (1 - t)
            + r1 * t
            + 0.007 * sin(28 * t - 3 * q * tau) * sin(pi * t)
            + 0.003 * cos(11 * q * tau)
        )
        return a.lerp(b, t) + r * (u * cos(tau * q) + v * sin(tau * q))

    grid(25, 19, lambda t, q: (at(t, q), w, (q, t)), m)
    line(lambda q: at(0.943, q), 0.0057, w, soot, 17, 5)
    stud(a, r0, w, m, 16)
    return at


def torso(t):
    return mix("Root", "Chest", ease((t - 0.296) / 0.341))


def jerkin(t, v):
    z, x, y, d = profile(
        [
            (0.759, 0.228, 0.142, 0.014),
            (0.942, 0.188, 0.146, 0.008),
            (1.164, 0.163, 0.134, 0.016),
            (1.369, 0.204, 0.164, -0.006),
            (1.511, 0.204, 0.116, 0.004),
            (1.579, 0.089, 0.073, -0.026),
        ],
        t,
    )
    a = tau * v
    return V((x * sin(a), d - y * cos(a), z))


grid(31, 41, lambda t, v: (jerkin(t, v), torso(t), (v, t)), wool)
line(
    lambda t: V((0, -0.026, 1.49 + 0.271 * t)),
    lambda t: 0.089 - 0.029 * sin(pi * t),
    body,
    skin,
    19,
    14,
)
for j in range(5):

    def scarf(t):
        a = t * tau
        r = 0.157 + 0.026 * sin(6 * a + j * 0.467)
        return V(
            (
                r * sin(a),
                -0.031 - r * 0.827 * cos(a),
                1.524 + 0.021 * j - 0.039 * cos(a) + 0.017 * sin(a + j * 0.64),
            )
        )

    line(scarf, 0.029, body, red if j > 2 else felt, 39, 11)
    line(
        lambda t: scarf(t) + V((sin(t * tau), -cos(t * tau), 0.13)) * 0.027,
        0.003,
        body,
        wool,
        34,
        4,
    )
for j in range(5):

    def belt(t):
        a = tau * t
        return V(
            (
                0.204 * sin(a),
                -0.161 * cos(a),
                1.047 + 0.032 * j + 0.026 * cos(2 * a + j * 1.649),
            )
        )

    line(belt, 0.027, hip, soot if j % 2 else wood, 37, 9)
frame(
    V((0.079, -0.179, 1.149)),
    X * 0.044 + Z * 0.013,
    Z * 0.031 - X * 0.008,
    hip,
    gold,
    0.007,
)
for s in sides:
    a, k, h = legs[s]
    wrap(a, k, 0.113, 0.089, group(f"Thigh.{s}"), felt)
    w = group(f"Shin.{s}")
    wrap(k, h, 0.081, 0.056, w, soot)
    for j in range(5):
        t = 0.14 + j * 0.174
        p = k.lerp(h, t)
        ring(p, k - h, 0.083 - 0.023 * t, w, wood, 0.012)
        if j in (0, 1, 4):
            frame(p + X * (0.096 - 0.021 * t) * s, Y * 0.022, Z * 0.016, w, rim)
    w = group(f"Foot.{s}")
    ahead = (F + X * 0.28 * s).normalized()
    right = Z.cross(ahead)

    def shoe(t, v):
        d, x, z, r = profile(
            [
                (-0.09, 0.001, 0.078, 0.001),
                (-0.071, 0.049, 0.081, 0.081),
                (-0.008, 0.066, 0.091, 0.099),
                (0.063, 0.061, 0.069, 0.07),
                (0.129, 0.065, 0.056, 0.056),
                (0.184, 0.063, 0.051, 0.057),
                (0.237, 0.041, 0.044, 0.036),
                (0.241, 0.001, 0.033, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00021, z + r * sin(v * tau)) - 0.149)
        )

    grid(26, 19, lambda t, v: (shoe(t, v), w, (t, v)), soot)
    for j in range(4):
        line(lambda v: shoe(0.263 + 0.057 * j, 0.5 * v), 0.006, w, wood, 17)
    for j in (0, 0.5):
        line(lambda t: shoe(0.164 + 0.743 * t, j), 0.004, w, wood, 17, 5)
    for j in range(3):

        def panel(t, v):
            a = 0.017 + j * 1.044 + 1.123 * v
            z = (
                1.074
                - t * (0.428 + 0.039 * sin(a * 3) + 0.044 * s - 0.039 * j)
                + 0.013 * t * t * sin(a * 17)
            )
            r = 0.229 + 0.087 * t + 0.02 * sin(9 * a + 3 * t)
            return V((s * r * sin(a), 0.023 - (r - 0.029) * cos(a), z))

        w = group(f"Skirt.{s}")
        grid(
            19,
            19,
            lambda t, v: (panel(t, v), w, (v, t)),
            wool if j % 2 else felt,
            s > 0,
        )
        for v in (0.013, 0.922):
            line(lambda t: panel(t, v), 0.004, w, wood, 21, 4)
        for i in range(15):
            p = panel(1, (i + 0.3) / 15)
            q = p + V((rand(-0.012, 0.012), rand(-0.007, 0.007), rand(-0.029, -0.008)))
            line(lambda t: p.lerp(q, t), lambda t: 0.0021 - 0.0019 * t, w, wood, 4, 4)

    def cloak(t, v):
        q = 0.926 + 2.259 * v
        r = 0.245 + 0.171 * t + 0.021 * sin(11 * q + 3 * t)
        return V(
            (
                s * r * sin(q),
                0.253 * t - r * cos(q),
                1.537
                - t * (1.008 + 0.089 * sin(4 * q) + 0.043 * sin(24 * q))
                - 0.113 * v,
            )
        )

    def weight(t):
        return mix("Chest", f"Cape.{s}", ease((t - 0.113) / 0.291))

    grid(31, 39, lambda t, v: (cloak(t, v), weight(t), (v, t)), felt, s > 0)
    for v in (0.016, 0.283, 0.779):
        line(lambda t: cloak(t, v), 0.0041, weight, wood, 31, 4)

    def hood(t, v):
        q = 0.177 + 3.001 * v
        r = 0.196 + 0.147 * t + 0.014 * cos(q * 9)
        return V(
            (
                s * r * sin(q),
                -0.014 - (r - 0.073) * cos(q),
                1.592 - 0.228 * t + 0.023 * sin(q * 3) + 0.052 * sin(q),
            )
        )

    grid(15, 29, lambda t, v: (hood(t, v), body, (v, t)), felt, s > 0)
    line(lambda v: hood(1, v), 0.007, body, soot, 31, 6)

    def strap(t):
        return path(
            [
                V((0.187 * s, 0.204, 1.26)),
                V((0.189 * s, 0.117, 1.519)),
                V((0.181 * s, 0.042, 1.649)),
                V((0.184 * s, -0.129, 1.578)),
                V((0.129 * s, -0.197, 1.402)),
                V((0.126 * s, -0.139, 1.172)),
            ],
            t,
        )

    line(strap, 0.023, body, soot, 31, 9)
    frame(strap(0.634) + F * 0.023, X * 0.03, Z * 0.021, body, gold)
    for j in range(7):
        stud(strap(0.583 + 0.048 * j) + F * 0.021, 0.004, body, rim)
    w = group(f"Pouch.{s}")
    p = V((s * 0.231, -0.192, 0.854 if s < 0 else 0.789))
    box(p, X * 0.082, Y * 0.036, Z * 0.105, w, soot)
    box(p + F * 0.036 + Z * 0.029, X * 0.081, Y * 0.015, Z * 0.069, w, wood)
    line(lambda t: p + F * 0.063 + Z * (0.046 - 0.129 * t), 0.014, w, soot)
    frame(p + F * 0.078, X * 0.021, Z * 0.014, w, gold)
    if s == 1:
        a = p + X * 0.063 + Z * 0.121
        b = a - X * 0.13 - F * 0.038
        line(lambda t: a.lerp(b, t), 0.053, w, linen, 12, 15)
        ring(a.lerp(b, 0.5), b - a, 0.056, w, wood, 0.011)
        line(
            lambda t: b + 0.047 * t * (Y * cos(t * 18) + Z * sin(t * 18)),
            0.003,
            w,
            wood,
            29,
            5,
        )
# Seven shutters, seven bows and wardings. A chalk tally hangs between
# the first key and the pouch, in rows readable under a thumb.
p = V((-0.166, -0.274, 1.002))
w = group("Tally")
box(p, X * 0.059, Y * 0.009, Z * 0.114, w, wood)
plane(p + F * 0.01, X * 0.049, Z * 0.103, w, felt)
for j in range(5):
    for k in range(3 + j % 3):
        q = p + F * 0.012 + X * (0.016 * k - 0.034) + Z * (0.067 - 0.033 * j)
        line(lambda t: q + Z * 0.016 * t + X * 0.003 * t, 0.002, w, linen, 4, 4)
loop(p + Z * 0.101, X * 0.011, Z * 0.023, 0.003, w, gold)
c = V((-0.044, -0.198, 0.974))
w = group("Red sash")
for i in sides:

    def scarf(t, v):
        return c + V(
            (
                0.041 * i * t + 0.094 * (v - 0.5),
                -0.047 * t + 0.032 * sin(11 * v),
                -0.572 * t + 0.016 * sin(v * 12) + 0.047 * i * t,
            )
        )

    grid(21, 12, lambda t, v: (scarf(t, v), w, (v, t)), red, True)
    for v in (0, 1):
        line(lambda t: scarf(t, v), 0.002, w, wool, 23, 4)
for i in range(7):
    c = V((-0.092 + i * 0.043, -0.204 + 0.004 * i, 1.008 - 0.021 * sin(i * 0.61)))
    w = group(f"Key.{i}")
    m = (tin, rim, gold, wood, rim, tin, gold)[i]
    angle = (i % 3) * 0.373
    loop(c + Z * 0.013, Y * 0.018, Z * 0.031, 0.004, hip, wood)
    loop(c + F * 0.018, X * 0.012, Z * 0.016, 0.003, w, gold)
    p = c + F * 0.029 - Z * 0.027
    n = (1, 3, 1, 2, 4, 1, 3)[i]
    for j in range(n):
        a = tau * j / n
        r = 0.018 if n == 1 else 0.009
        loop(
            p + (0.0 if n == 1 else 0.012) * (Z * sin(a) + X * cos(a)),
            X * r,
            Z * r,
            0.0037,
            w,
            m,
            14,
        )
    d = 0.102 + 0.031 * cos(i * 1.97)
    line(lambda t: p - (0.014 + (d - 0.014) * t) * Z, 0.0059, w, m, 9, 8)
    ring(p - Z * 0.031, Z, 0.007, w, m, 0.0026, 9)
    for j in range(1 + i % 3):
        q = p - Z * (d - 0.009 - 0.012 * j)
        box(q + X * 0.009, X * (0.009 + 0.003 * (i % 2)), Y * 0.004, Z * 0.004, w, m)
for s, (a, k, h) in arms.items():
    w = group(f"Arm.{s}")
    wrap(a, k, 0.091, 0.073, w, felt)
    if s == -1:
        wrap(a.lerp(k, 0.348), a.lerp(k, 0.734), 0.092, 0.083, w, yellow)
        p = a.lerp(k, 0.551) + F * 0.088
        frame(p, X * 0.016, Z * 0.021, w, black, 0.0029)
        line(lambda t: p + Z * (0.031 - 0.062 * t), 0.0028, w, black)
        loop(p + Z * 0.026, X * 0.011, Z * 0.014, 0.002, w, black)
    fore = group(f"Forearm.{s}")
    wrap(k, h, 0.069, 0.037, fore, skin)
    wrap(k, h.lerp(k, 0.378), 0.084, 0.067, fore, wool)
    ring(h.lerp(k, 0.348), k - h, 0.067, fore, linen, 0.017)
    w = group(f"Hand.{s}")
    c = h - Z * 0.054
    oval(c, X * 0.032, Y * 0.049, Z * 0.067, skin, w, 17, 9)
    for j in range(4):
        p = c + Y * (0.023 * j - 0.032)
        b = p - Z * 0.046
        if s < 0:
            b += X * -0.027
            e = b + X * 0.047 - Z * 0.019
            points = [p, b, b + V((0.021, 0, -0.033)), e]
        else:
            e = b + V((-0.026, 0.004, -(0.071, 0.079, 0.074, 0.064)[j]))
            points = [p, b, b - Z * 0.039, e]
        arc(points, lambda t: 0.0134 - 0.005 * t, w, skin, 13, 9)
        stud(b, 0.012, w, skin, 8)
        stud(e, 0.009, w, skin, 8)
        oval(e + X * 0.007, Z * 0.007, Y * 0.005, X * 0.003, white, w, 9, 6)
    p = c + V((-0.014 * s, -0.034, 0.03))
    q = c + V((-0.025 * s, -0.062, -0.037))
    arc(
        [p, p + V((-0.016 * s, -0.021, -0.026)), q],
        lambda t: 0.019 - 0.009 * t,
        w,
        skin,
        11,
        9,
    )
    stud(q, 0.011, w, skin)
# The bail turns inside a closed hand. Its hinge, crown and burner
# follow the handle, never the light that escapes through a shutter.
w = group("Lantern.-1")
line(
    lambda t: handle + Y * 0.053 * cos(t * tau) + Z * 0.056 * (sin(t * tau) - 1),
    0.006,
    w,
    gold,
    32,
)
c = lamp
line(lambda t: c + Z * (0.094 + 0.048 * t), 0.022, w, wood, 7, 12)


def lamp_shell(t, v):
    z, r = profile(
        [
            (-0.119, 0.001),
            (-0.114, 0.067),
            (-0.092, 0.063),
            (-0.084, 0.056),
            (0.082, 0.046),
            (0.091, 0.059),
            (0.119, 0.011),
        ],
        t,
    )
    return c + V((r * sin(tau * v), -r * cos(tau * v), z))


grid(21, 24, lambda t, v: (lamp_shell(t, v), w, (v, t)), glass)
for z, r in ((-0.111, 0.066), (-0.089, 0.061), (0.078, 0.049), (0.092, 0.058)):
    ring(c + Z * z, Z, r, w, gold, 0.006, 24)
for j in range(8):
    a = tau * j / 8
    line(
        lambda t: c
        + V(
            (
                sin(a) * (0.064 - 0.011 * t),
                -cos(a) * (0.064 - 0.011 * t),
                -0.089 + 0.176 * t,
            )
        ),
        0.0042,
        w,
        soot,
        9,
        6,
    )
    loop(
        c + 0.057 * V((sin(a), -cos(a), 0)),
        0.021 * V((cos(a), sin(a), 0)),
        Z * 0.041,
        0.0029,
        w,
        rim,
        17,
        4,
    )
for j in range(8):
    a = tau * (j + 0.5) / 8
    p = c + 0.0584 * V((sin(a), -cos(a), 0))
    oval(
        p,
        0.006 * V((sin(a), -cos(a), 0)),
        0.013 * V((cos(a), sin(a), 0)),
        Z * 0.024,
        fire,
        w,
        12,
        7,
    )
w = group("Refuge")
oval(c, X * 0.031, Y * 0.031, Z * 0.058, fire, w, 19, 11)
for i in range(3):
    a = i * tau / 3
    line(
        lambda t: c + 0.037 * V((sin(tau * t + a), cos(tau * t + a), sin(t * 2 * tau))),
        0.0039,
        w,
        fire,
        21,
        5,
    )
mesh.finish("Nullstreet goes last")


def pose(name, t, p, key, beat):
    def alarm(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    walk = float(name == "Move")
    hear = alarm(3, 17, 22, 39)
    show = alarm(13, 35, 48, 69)
    flare = alarm(32, 46, 46, 61)
    shut = alarm(48, 63, 68, 83)
    duck = beat("Hit", 0.021, 0.191, 0.283, 0.628)
    recover = beat("Hit", 0.237, 0.604, 0.695, 0.961)
    warn = beat("Victory", 0.067, 0.284, 0.506, 0.827)
    beckon = beat("Victory", 0.374, 0.6, 0.782, 0.959)
    sit = beat("Yield", 0.021, 0.589)
    lower = beat("Yield", 0.347, 0.965)
    off = V(
        (
            0.013 * cos(p)
            + 0.049 * walk * cos(p)
            + 0.075 * hear
            - 0.053 * show
            + 0.087 * shut
            - 0.089 * duck
            + 0.067 * recover
            - 0.066 * warn
            + 0.079 * sit,
            0.008 * sin(p)
            + 0.074 * hear
            - 0.179 * show
            + 0.116 * shut
            + 0.124 * duck
            - 0.046 * recover
            - 0.032 * beckon
            + 0.118 * sit,
            -0.039
            + 0.018 * sin(p)
            - 0.083 * walk
            - 0.037 * walk * cos(p * 2)
            - 0.138 * hear
            - 0.051 * show
            - 0.096 * shut
            - 0.102 * duck
            - 0.113 * recover
            - 0.042 * warn
            - 0.094 * beckon
            - 0.177 * sit
            - 0.104 * lower,
        )
    )
    key("Root", Q(), off)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        goal = h + walk * (0.214 * F * cos(phase) + 0.117 * Z * max(0, sin(phase)) ** 2)
        top, low, slide = solve(a, k, h, a + off, goal, F + X * s * 0.327)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ low)
        key(f"Foot.{s}", low.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.028
                    + 0.027 * sin(p)
                    + 0.139 * walk
                    + 0.078 * show
                    + 0.094 * duck
                    + 0.192 * warn
                    + 0.319 * sit
                ),
            )
            @ Q(
                X,
                0.041 * cos(phase)
                - 0.237 * walk * cos(phase)
                + 0.149 * show
                - 0.144 * shut
                + 0.127 * duck
                - 0.123 * beckon
                - 0.28 * lower,
            ),
        )
        key(
            f"Pouch.{s}",
            Q(
                X,
                0.048 * sin(phase)
                + 0.146 * walk * cos(phase)
                - 0.102 * hear
                + 0.09 * show
                - 0.119 * shut
                + 0.109 * duck
                - 0.127 * warn
                - 0.221 * lower,
            )
            @ Q(
                Y,
                -s * (0.066 + 0.117 * walk + 0.071 * show + 0.131 * duck + 0.147 * sit),
            ),
        )
        key(
            f"Lock.{s}",
            Q(
                X,
                0.048 * cos(2 * p + s)
                + 0.139 * walk
                - 0.127 * hear
                + 0.229 * show
                - 0.154 * shut
                - 0.214 * duck
                + 0.184 * beckon
                + 0.287 * lower,
            ),
        )
    key(
        "Red sash",
        Q(
            X,
            0.036 * sin(2 * p)
            - 0.187 * walk
            - 0.123 * hear
            + 0.144 * show
            - 0.221 * shut
            + 0.263 * duck
            - 0.135 * warn
            - 0.354 * sit,
        )
        @ Q(
            Y,
            0.074 * cos(p) - 0.242 * show + 0.233 * duck + 0.133 * warn - 0.327 * lower,
        ),
        Z * (0.046 * walk + 0.117 * sit),
    )
    key(
        "Tally",
        Q(
            X,
            0.053 * cos(p)
            + 0.132 * walk
            - 0.181 * hear
            + 0.074 * show
            - 0.193 * shut
            - 0.178 * duck
            - 0.267 * lower,
        ),
    )
    for i in range(7):
        key(
            f"Key.{i}",
            Q(
                X,
                -0.076
                + 0.089 * sin(2 * p + i * 0.427)
                + 0.263 * walk * cos(p - 0.14 * i)
                - 0.138 * hear
                + 0.116 * show
                - 0.23 * shut
                + 0.193 * duck
                - 0.154 * warn
                - 0.406 * sit,
            )
            @ Q(
                Y,
                0.061 * cos(p + 0.231 * i)
                - 0.112 * hear
                + 0.157 * show
                - 0.201 * duck
                + 0.147 * beckon
                - 0.11 * lower,
            ),
        )
    bend = Q(
        Z,
        0.033
        + 0.067 * sin(p)
        + 0.126 * walk * cos(p)
        + 0.336 * hear
        - 0.229 * show
        + 0.427 * shut
        - 0.523 * duck
        + 0.273 * recover
        + 0.308 * warn
        - 0.363 * beckon
        + 0.319 * lower,
    ) @ Q(
        X,
        0.059
        + 0.028 * cos(p)
        + 0.101 * walk
        + 0.173 * hear
        - 0.137 * show
        + 0.094 * shut
        - 0.347 * duck
        + 0.291 * recover
        - 0.133 * warn
        + 0.217 * beckon
        + 0.604 * lower,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.046
            + 0.112 * sin(p + 0.62)
            - 0.118 * walk * cos(p)
            - 0.493 * hear
            + 0.238 * show
            - 0.317 * shut
            + 0.464 * duck
            - 0.539 * warn
            + 0.491 * beckon
            - 0.36 * lower,
        )
        @ Q(
            X,
            -0.073
            + 0.038 * sin(p)
            - 0.109 * walk
            + 0.219 * hear
            - 0.092 * show
            + 0.186 * shut
            + 0.213 * duck
            - 0.129 * warn
            + 0.179 * beckon
            + 0.336 * lower,
        ),
    )
    pack = Q(
        X,
        0.026 * cos(p)
        + 0.074 * walk * sin(2 * p)
        + 0.111 * hear
        - 0.123 * show
        + 0.133 * shut
        - 0.167 * duck
        + 0.179 * beckon
        + 0.17 * lower,
    )
    key("Atlas", pack)
    key(
        "Post",
        Q(
            X,
            0.024 * sin(2 * p)
            + 0.094 * walk
            + 0.089 * show
            - 0.083 * duck
            - 0.114 * beckon
            + 0.082 * lower,
        ),
    )
    key(
        "Chime",
        (bend @ pack).inverted()
        @ Q(
            X,
            0.11 * sin(2 * p)
            + 0.291 * walk * cos(p)
            - 0.124 * hear
            + 0.241 * show
            - 0.171 * shut
            + 0.193 * duck
            - 0.221 * warn
            + 0.319 * lower,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Cape.{s}",
            bend.inverted().slerp(Q(), 0.39)
            @ Q(
                Y,
                -s
                * (
                    0.022 * sin(p + s)
                    + 0.094 * walk
                    + 0.103 * show
                    + 0.146 * duck
                    + 0.209 * warn
                    + 0.253 * sit
                ),
            )
            @ Q(
                X,
                0.044 * cos(p + s)
                + 0.223 * walk
                - 0.117 * hear
                + 0.241 * show
                - 0.213 * shut
                + 0.161 * duck
                + 0.171 * beckon
                + 0.363 * lower,
            ),
            Z * (0.052 * walk + 0.079 * sit + 0.087 * lower),
        )
        start = chest + bend @ (a - chest)
        if s == -1:
            goal = V(
                (
                    -0.404
                    - 0.021 * sin(p)
                    - 0.066 * walk
                    - 0.119 * hear
                    + 0.267 * show
                    - 0.127 * shut
                    - 0.103 * duck
                    - 0.101 * warn
                    - 0.194 * sit,
                    -0.217
                    + 0.061 * cos(p)
                    - 0.116 * walk * cos(p)
                    - 0.304 * hear
                    - 0.414 * show
                    - 0.083 * shut
                    - 0.139 * duck
                    - 0.194 * warn
                    - 0.284 * lower,
                    0.961
                    + 0.028 * sin(p)
                    + 0.053 * walk
                    + 0.264 * hear
                    + 0.559 * show
                    + 0.147 * shut
                    + 0.152 * duck
                    + 0.897 * warn
                    + 0.104 * lower,
                )
            )
        else:
            goal = V(
                (
                    0.389
                    + 0.043 * cos(p)
                    + 0.062 * walk
                    - 0.191 * hear
                    + 0.241 * show
                    - 0.381 * shut
                    + 0.157 * duck
                    - 0.24 * recover
                    + 0.201 * warn
                    - 0.313 * beckon
                    - 0.099 * lower,
                    -0.169
                    + 0.041 * sin(p)
                    + 0.158 * walk * cos(p)
                    - 0.291 * hear
                    + 0.137 * show
                    - 0.333 * shut
                    - 0.079 * duck
                    - 0.281 * recover
                    - 0.089 * warn
                    - 0.411 * beckon
                    - 0.211 * lower,
                    0.931
                    + 0.052 * sin(p)
                    + 0.116 * walk
                    + 0.539 * hear
                    + 0.267 * show
                    + 0.461 * shut
                    + 0.228 * duck
                    + 0.418 * recover
                    + 0.097 * warn
                    + 0.741 * beckon
                    - 0.068 * sit,
                )
            )
        v = goal - start
        goal -= v.normalized() * max(
            0, v.length - (a - k).length - (h - k).length + 0.001
        )
        upper, lower_rot, slide = solve(
            a, k, h, start, goal, X * s * 0.701 + Y * 0.441 - Z
        )
        key(f"Arm.{s}", bend.inverted() @ upper)
        key(f"Forearm.{s}", upper.inverted() @ lower_rot)
        hand = Q(
            X,
            -0.082
            + 0.067 * cos(p + s)
            + 0.123 * walk
            - 0.468 * hear
            - 0.472 * show
            - 0.619 * shut
            + 0.253 * duck
            - 0.674 * warn
            - 0.531 * beckon
            + 0.181 * sit,
        ) @ Q(
            Y,
            s
            * (
                0.093 * sin(p)
                + 0.18 * hear
                - 0.319 * show
                + 0.221 * duck
                + 0.239 * warn
                - 0.331 * lower
            ),
        )
        key(f"Hand.{s}", lower_rot.inverted() @ hand)
        if s == -1:
            swing = Q(
                X,
                0.105 * sin(2 * p)
                + 0.313 * walk * cos(p)
                - 0.437 * hear
                + 0.171 * show
                - 0.426 * shut
                + 0.372 * duck
                - 0.164 * warn
                - 0.292 * lower,
            ) @ Q(
                Y,
                0.058 * cos(p)
                + 0.172 * hear
                - 0.211 * show
                + 0.223 * duck
                - 0.301 * warn
                + 0.267 * sit,
            )
            key("Lantern.-1", hand.inverted() @ swing)
            start = goal + off + hand @ (handle - h) + swing @ (lamp - handle)
            goal = V((0, -2.119, 1.116))
            key(
                "Refuge",
                Q(
                    Z,
                    0.163 * sin(3 * p)
                    + 0.289 * walk
                    + 0.129 * hear
                    + 0.661 * show
                    + 2.34 * flare
                    - 0.397 * duck
                    + 0.243 * warn
                    + 0.167 * sit,
                ),
                swing.inverted() @ ((goal - start) * flare),
            )


bake(rig, (116, 44, 86, 26, 122, 96), pose)
