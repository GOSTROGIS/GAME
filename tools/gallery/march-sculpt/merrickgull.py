"""Merrick Gull. Forbidden Note.
Blender 4.3.2 -- merrickgull.py -- merrick_gull/model.glb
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
rng = random.Random(7841)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Merrick Gull", bpy.data.armatures.new("Feeder"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.064, 1.762))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.106 * s, 0.007, 1.041))
    k = V((0.146 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.174 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.21 * s, -0.011, 1.574))
    k = V((0.399 * s, -0.136, 1.273))
    h = V((-0.183, -0.391, 1.188)) if s < 0 else V((0.539, -0.386, 1.498))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + X * s * 0.098 + Z * 0.113 + Y * 0.013
    joint(f"Lock.{s}", p, p + X * s * 0.211, "Head")
    p = V((-0.184, 0.093, 1.604 + 0.036 * s))
    joint(f"Scarf.{s}", p, p - X * 0.294, "Chest")
    joint(f"Tail.{s}", p - X * 0.294, p - X * 0.594, f"Scarf.{s}")
joint("Coat", V((0, 0.023, 1.061)), V((0, 0.022, 0.571)), "Root")
bag = arms[-1][2] + F * 0.011 - Z * 0.091
joint("Purse", bag, bag - Z * 0.269, "Hand.-1")
for j in range(5):
    a = 0.617 + j * 0.264
    p = V((0.389 * sin(a), -0.359 * cos(a), 0.446 - 0.143 * j / 4))
    joint(f"Bell.{j}", p, p - Z * 0.094, "Coat")
rook = arms[1][2] + V((0.09, -0.077, 0.136))
joint("Rook", rook, rook + Z * 0.113, "Hand.1")
neck = rook + V((-0.063, 0.006, 0.083))
joint("Peck", neck, neck - X * 0.136, "Rook")
joint("Fan", rook + X * 0.089, rook + X * 0.304, "Rook")
for s in sides:
    p = rook + V((-0.031, 0.069 * s, 0.039))
    joint(f"Wing.{s}", p, p + V((0.054, 0.181 * s, 0.143)), "Rook")
    p += V((0.054, 0.181 * s, 0.143))
    joint(f"Flight.{s}", p, p + V((0.286, 0.143 * s, -0.051)), f"Wing.{s}")
note = head + V((0, -0.037, 0.046))
joint("Note", note, note + F * 0.081, "Head")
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
            if label == "Tealeaf":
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
    "Tealeaf", (0.299, 0.124, 0.047), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Hazel", (0.146, 0.083, 0.027), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Rowan", (0.036, 0.011, 0.003), 0.037, 0.418)
ash = surface("Kohl", (0.009, 0.004, 0.002))
beard = surface("Horsehair", (0.104, 0.043, 0.011), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Ivy", (0.016, 0.051, 0.023), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Canary", (0.599, 0.294, 0.019), 0.092, 0.608, cloth="linen")
blue = surface("Snuff", (0.081, 0.029, 0.009), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Damask", (0.186, 0.031, 0.003), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Note", (0.781, 0.479, 0.117), 0.191, 0.349, 1.744)
bird = surface("Rook", (0.004, 0.005, 0.008), 0.231, 0.537)
pinion = surface("Blue black", (0.009, 0.018, 0.047), 0.279, 0.437)
oil = surface("Oil", (0.033, 0.019, 0.043), 0.31, 0.443)
bill = surface("Grey beak", (0.146, 0.133, 0.117), 0.186, 0.457)
seed = surface("Barley", (0.82, 0.471, 0.154), 0.056, 0.661)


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
        (-0.03, 0.031, 0.059, 0.069),
        (-0.003, 0.066, 0.089, 0.029),
        (0.052, 0.091, 0.106, 0.018),
        (0.116, 0.104, 0.126, -0.002),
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
        + 0.024 * g(x, 0, 0.038) * g(z, 0.039, 0.03)
        + 0.018 * g(a, 0.064, 0.026) * g(z, 0.085, 0.018)
        - 0.014 * g(a, 0.071, 0.023) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.027 * g(x, 0, 0.015) * g(z, 0.102, 0.049)
        + 0.034 * g(x, 0, 0.016) * g(z, 0.066, 0.019)
        + 0.017 * g(a, 0.019, 0.014) * g(z, 0.068, 0.009)
        - 0.004 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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


# Map the actual cheek and brow positions into the cylindrical face UVs.
flush = surface("Firelight", (0.437, 0.196, 0.104), 0.022, 0.71)
flush.use_nodes = True
tree = flush.node_tree
n = 512
ty, tx = np.mgrid[0:n, 0:n]
z = -0.042 + 0.294 * ty / n
x = np.asarray([breadth(-0.042 + 0.294 * i / n)[0] for i in range(n)])[
    :, None
] * np.sin((tx / n - 0.5) * tau)
a = np.abs(x)
front = np.clip(2 * np.cos((tx / n - 0.5) * tau), 0, 1)
noise = np.random.default_rng(819)


def flecks(f):
    raw = noise.normal(0, 1, (f, f))
    i, j = tx * f / n, ty * f / n
    b, c = i.astype(int), j.astype(int)
    u, v = i - b, j - c
    return (1 - u) * ((1 - v) * raw[b, c] + v * raw[b, (c + 1) % f]) + u * (
        (1 - v) * raw[(b + 1) % f, c] + v * raw[(b + 1) % f, (c + 1) % f]
    )


grit = flecks(17) * 0.41 + flecks(44) * 0.32 + flecks(143) * 0.21 + flecks(512) * 0.14
pigment = np.full((n, n, 4), 1.0, dtype=np.float32)
pigment[:, :, :3] = np.array([0.587, 0.381, 0.239])[None, None, :] * (
    1 + 0.117 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.299 + 0.181 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.749, 0.294, 0.161],
)
wash(
    0.297 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.713, 0.294, 0.153],
)
pic = bpy.data.images.new("Winter", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    flush,
)
for s in sides:
    c = skin_at(s * 0.018, 0.061, 0.0008)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0071 * t + 0.0074 * v * width**0.77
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
        t = 0.512 + 0.149 * s + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0074
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0088, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 + 0.126 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.143
            - 0.008 * t
            + 0.006 * sin(t * pi)
            + s * 0.003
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
        lambda t: 0.00042 * sin(pi * t),
        face,
        shade,
        16,
        4,
    )
    e = head + X * 0.099 * s + Z * 0.077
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
            0.16 + 0.006 * i + 0.0011 * sin(t * 4 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00041 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t, v):
    x = 0.043 * (t - 0.5)
    return skin_at(
        x,
        0.026 + 0.0013 * cos(t * 8) + v * 0.0076 * sin(t * pi) ** 0.72,
        0.004 + 0.011 * sin(t * pi),
    )


grid(28, 8, lambda t, q: (mouth(t, q * 2 - 1), face, (t, q)), crease)
for j in sides:
    line(
        lambda t: mouth(t, j), lambda t: 0.0054 * sin(t * pi) ** 0.74, face, rose, 27, 7
    )

    def curl(t, v):
        a = mouth(t, j)
        return a.lerp(
            skin_at(a.x, a.z - head.z + 0.009 * j, 0.0001), v
        ) + F * 0.004 * sin(pi * v)

    grid(22, 8, lambda t, v: (curl(t, v), face, (t, v)), skin, j < 0)
for s in sides:
    for i in range(5):
        line(
            lambda t: skin_at(
                s * (0.021 + 0.019 * t), 0.026 + 0.006 * (i - 2) * (1 + t), 0.0023
            ),
            lambda t: 0.00081 * sin(t * pi),
            face,
            shade,
            12,
            5,
        )
    p = head + X * 0.117 * s + Z * 0.031
    loop(p - Z * 0.014, X * 0.017, Z * 0.027, 0.003, face, rim)
    for i in range(51):
        q = skin_at(s * rand(0.03, 0.061), rand(0.027, 0.081), 0.00034)
        stud(q, rand(0.00047, 0.00121), face, shade, 6)
    w = group(f"Lock.{s}")
    for j in range(31):
        a = rand(0.959, 1.769)
        p = skull(rand(0.054, 0.141), s * a)
        length = rand(0.081, 0.173)
        v = rand(-0.041, 0.097)
        rise = rand(-0.051, 0.064)

        def lock(t):
            return p + V(
                (
                    s * (length * t + 0.013 * sin(12 * t + j)),
                    t * v + 0.019 * sin(17 * t + j),
                    rise * t + 0.021 * sin(9 * t + j),
                )
            )

        line(
            lock,
            lambda t: (0.0079 + 0.0019 * cos(j * 9)) * (1 - t) ** 0.814,
            lambda t: mix("Head", f"Lock.{s}", ease(t * 2.9)),
            rng.choice([ash, silver]),
            23,
            6,
        )
        line(
            lambda t: lock(t) + F * 0.006 * (1 - t),
            lambda t: 0.0013 * (1 - t),
            lambda t: mix("Head", f"Lock.{s}", ease(t * 2.9)),
            beard,
            23,
            4,
        )
oval(head + Z * 0.123 + Y * 0.061, X * 0.131, Y * 0.127, Z * 0.157, ash, face, 29, 16)
for i in range(39):
    a = i * tau / 39

    def strand(t):
        return head + V(
            (
                0.117 * sin(a + 0.591 * t) * t**0.436,
                0.027 - 0.129 * cos(a + 0.591 * t) * t**0.414,
                0.251 - (0.113 - 0.093 * cos(a)) * t + 0.011 * sin(t * 15 + i),
            )
        )

    line(
        strand, lambda t: 0.014 - 0.011 * t * t, face, rng.choice([ash, silver]), 24, 6
    )
    line(
        lambda t: strand(t) + Z * 0.009 * (1 - t),
        lambda t: 0.0019 * (1 - t),
        face,
        beard,
        23,
        4,
    )


# Bell-shaped finials on the feeder's little coronet.
def crown(t, q):
    a = q * tau
    return head + V(
        (
            (0.143 + 0.019 * t) * sin(a),
            0.017 - (0.154 + 0.017 * t) * cos(a),
            0.194 + 0.048 * t + 0.024 * sin(a),
        )
    )


grid(12, 57, lambda t, q: (crown(t, q), face, (t, q)), gold)
for j in (0, 1):
    line(lambda q: crown(j, q), 0.006, face, rim, 47, 6)
for i in range(11):
    c = crown(1, i / 11)
    d = X * cos(i * tau / 11) + Y * sin(i * tau / 11)
    arc(
        [
            c - d * 0.031,
            c + Z * 0.013,
            c + Z * 0.069,
            c + Z * 0.013 + d * 0.003,
            c + d * 0.031,
        ],
        0.006,
        face,
        rim,
        21,
    )
    loop(c + Z * 0.031, d * 0.017, Z * 0.021, 0.004, face, rim, 17, 5)
    stud(c + Z * 0.071, 0.009, face, gold)
    stud(crown(0.47, i / 11), 0.013, face, red)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.021 - 0.041 * t, 1.461 + 0.326 * t)),
    lambda t: 0.092 - 0.019 * t,
    lambda t: mix("Chest", "Head", ease((t - 0.19) / 0.719)),
    skin,
    21,
    19,
)


def coat(t, q):
    z, x, y = profile(
        [
            (0.282, 0.381, 0.346),
            (0.704, 0.336, 0.312),
            (0.946, 0.243, 0.219),
            (1.107, 0.189, 0.167),
            (1.309, 0.203, 0.171),
            (1.488, 0.224, 0.167),
            (1.579, 0.231, 0.136),
            (1.634, 0.124, 0.114),
        ],
        t,
    )
    a = q * tau
    r = 0.016 * cos(17 * a + 6 * t) + 0.011 * sin(14 * t + 13 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + (0.041 * cos(a * 5) + 0.183 * cos(a)) * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    if t < 0.417:
        return mix("Coat", "Root", ease((t - 0.107) / 0.286))
    return mix("Root", "Chest", ease((t - 0.493) / 0.209))


def seam(t, q):
    gap = 0.066 + 0.051 * max(0, 1 - 3 * t)
    return coat(t, gap + q * (1 - 2 * gap))


grid(41, 91, lambda t, q: (seam(t, q), wear(t), (q, t)), wool)
for i in (0, 1):
    line(lambda t: seam(t, i), 0.007, wear, leather, 41)
for i in range(6):
    line(lambda q: seam(i * 0.014, q), 0.003, wear(0.016), iron, 86, 5)
for i in range(31):
    q = i / 31
    line(
        lambda t: seam(0.073 + 0.024 * sin(t * tau), q + t / 31),
        0.0037,
        wear(0.07),
        gold,
        14,
        4,
    )
grid(
    29,
    25,
    lambda t, q: (
        coat(0.171 + 0.823 * t, (q - 0.5) * 0.276) + Y * 0.021,
        wear(0.171 + 0.823 * t),
        (q, t),
    ),
    red,
)
for i in range(12):
    t = 0.237 + 0.056 * i
    stud(coat(t, 0) + Y * 0.011, 0.014, wear(t), gold)


def bell(c, r, w):
    grid(
        11,
        17,
        lambda t, q: (
            c
            + r
            * V(
                (
                    (0.139 + 0.336 * t * t) * sin(tau * q),
                    (0.139 + 0.336 * t * t) * cos(tau * q),
                    -t,
                )
            ),
            w,
            (q, t),
        ),
        gold,
    )
    loop(c - Z * r, X * 0.474 * r, Y * 0.474 * r, 0.004, w, rim)
    stud(c - Z * r * 1.044, 0.131 * r, w, rim)


for j in range(5):
    a = 0.617 + j * 0.264
    p = V((0.389 * sin(a), -0.359 * cos(a), 0.446 - 0.143 * j / 4))
    arc([coat(0.057, a / tau), p + Z * 0.011, p], 0.0046, group("Coat"), gold, 13, 5)
    bell(p, 0.066, group(f"Bell.{j}"))


def cape(t, q):
    a = tau * q
    r = 0.334 - 0.181 * t + 0.013 * cos(10 * a + 7 * t)
    return V(
        (
            r * sin(a),
            -0.86 * r * cos(a),
            1.403 + 0.219 * t + 0.061 * cos(a) + 0.037 * cos(4 * a) * (1 - t),
        )
    )


grid(22, 71, lambda t, q: (cape(t, q), body, (q, t)), blue)
for i in range(3):
    line(lambda q: cape(0.016 + 0.047 * i, q), 0.004, body, iron, 72)
for i in range(24):
    q = i / 24
    line(
        lambda t: cape(0.214 + 0.142 * sin(t * pi), q + 0.041 * t),
        0.003,
        body,
        gold,
        15,
        5,
    )
bell(V((0.176, -0.219, 1.536)), 0.078, body)
for j in range(3):
    line(
        lambda q: V(
            (
                0.226 * sin(q * tau),
                -0.198 * cos(q * tau),
                1.029 + 0.023 * j + 0.049 * sin(q * tau),
            )
        ),
        0.024,
        hip,
        leather,
        45,
        7,
    )
for i in range(19):
    stud(
        V(
            (
                0.246 * sin(tau * i / 19),
                -0.219 * cos(tau * i / 19),
                1.052 + 0.049 * sin(tau * i / 19),
            )
        ),
        0.008,
        hip,
        gold,
    )
for i in range(7):
    a = 0.866 * i + 0.513
    p = V((0.226 * sin(a), -0.198 * cos(a), 1.052 + 0.049 * sin(a)))
    n = V((sin(a), -cos(a), 0))
    arc(
        [
            p - n * 0.064 + Z * 0.041,
            p + n * 0.011 + Z * 0.061,
            p + n * 0.024,
            p + n * 0.011 - Z * 0.061,
            p - n * 0.064 - Z * 0.041,
        ],
        0.012,
        hip,
        blue,
        13,
        5,
    )
    stud(p + n * 0.031, 0.009, hip, gold)
for i in range(6):

    def scarf(q):
        a = q * tau
        return V(
            (
                (0.204 + 0.023 * sin(4 * a + i)) * sin(a),
                -(0.21 + 0.033 * sin(3 * a + i)) * cos(a),
                1.561 + 0.029 * i - 0.051 * cos(a) + 0.014 * sin(7 * a + i),
            )
        )

    line(scarf, 0.039, body, silk, 59, 9)
    for j in range(27):
        q = j / 27
        stud(
            scarf(q) + V((0.038 * sin(q * tau), -0.038 * cos(q * tau), 0)),
            0.006,
            body,
            leather,
            5,
        )
for s in sides:
    p = V((-0.184, 0.093, 1.604 + 0.036 * s))

    def silkstrip(t, q):
        return p + V(
            (
                -0.607 * t,
                0.074 * t + 0.081 * sin(7 * t + s) + 0.014 * sin(q * 18 + 9 * t),
                0.106 * s * t + 0.049 * sin(10 * t + 4 * s) + 0.084 * (q - 0.5),
            )
        )

    def clothat(t):
        return mix(f"Scarf.{s}", f"Tail.{s}", ease((t - 0.341) / 0.263))

    grid(34, 17, lambda t, q: (silkstrip(t, q), clothat(t), (t, q)), silk)
    for j in range(47):
        t = rand(0, 1)
        stud(silkstrip(t, rand(0.006, 0.994)), rand(0.003, 0.007), clothat(t), wood, 6)
    for q in (0.031, 0.937):
        line(lambda t: silkstrip(t, q), 0.0038, clothat, gold, 37)
    for j in range(9):
        p0 = silkstrip(0.991, j / 9)
        arc(
            [p0, p0 - X * 0.019, p0 - X * rand(0.041, 0.087) + Y * 0.013 - Z * 0.013],
            0.0031,
            clothat(1),
            silk,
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
    sleeve(a, k, 0.103, 0.089, group(f"Thigh.{s}"), smoke)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.079, 0.072, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.296 + 0.204 * j), h - k, 0.082 - 0.002 * j, w, wood, 0.014, 18)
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
    for i in range(4):
        p = boot(0.341 + 0.071 * i, 0.25)
        arc([p - X * 0.05, p + Z * 0.011, p + X * 0.05], 0.004, w, cloth, 7, 4)
    for j in sides:
        loop(
            h + Z * 0.011 + F * 0.071 + X * 0.041 * j,
            X * 0.044,
            Y * 0.021,
            0.004,
            w,
            leather,
            14,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.119, 0.096, w, wool)
    for j in range(7):
        ring(
            a.lerp(k, 0.397 + 0.09 * j),
            k - a,
            0.124 - 0.003 * j,
            w,
            blue if j % 2 else wool,
            0.017,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.093, 0.057, w, leather)
    for j in range(7):
        ring(k.lerp(h, 0.157 + 0.134 * j), h - k, 0.096 - 0.004 * j, w, wood, 0.011)
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h, X * 0.079, Y * 0.046, Z * 0.063, leather, w, 21, 11)
        for j in range(4):
            p = h + X * (0.029 * j - 0.047)
            arc(
                [
                    p + Y * 0.033,
                    p + Z * 0.049 + F * 0.027,
                    p + F * 0.051 - Z * 0.041,
                    p + Y * 0.013 - Z * 0.056,
                ],
                0.017,
                w,
                leather,
            )
        arc(
            [
                h + X * 0.049,
                h + F * 0.047 + X * 0.079,
                h + X * 0.013 - Z * 0.034 + F * 0.061,
            ],
            0.021,
            w,
            leather,
        )
    else:
        oval(h + X * 0.066, X * 0.116, Y * 0.09, Z * 0.049, leather, w, 21, 12)
        for j in range(4):
            p = h + X * 0.133 + Y * (0.027 * j - 0.049)
            arc(
                [
                    p,
                    p + X * 0.067 + Z * 0.014,
                    p + X * (0.106 + 0.019 * sin(j)) + Z * 0.059,
                ],
                0.016,
                w,
                leather,
            )
        arc(
            [
                h + Y * 0.037,
                h + Y * 0.097 + X * 0.051,
                h + Y * 0.091 + X * 0.12 + Z * 0.036,
            ],
            0.021,
            w,
            leather,
        )
        for j in range(41):
            p = (
                h
                + X * rand(0.014, 0.11)
                + F * rand(0.011, 0.066)
                + Z * rand(0.04, 0.056)
            )
            oval(p, X * 0.008, Y * 0.004, Z * 0.004, seed, w, 7, 5)
w = group("Purse")


def pouch(t, q):
    r = 0.046 + 0.071 * sin(pi * t) ** 0.514 + 0.009 * sin(13 * tau * q + 3 * t)
    return bag + V((r * sin(q * tau), -r * cos(q * tau), -0.263 * t))


grid(26, 33, lambda t, q: (pouch(t, q), w, (q, t)), blue)
for i in range(3):
    line(lambda q: pouch(0.061 + 0.036 * i, q), 0.004, w, gold, 36, 5)
bell(bag + V((0, -0.124, -0.091)), 0.076, w)
for s in sides:
    arc([bag, bag + X * 0.087 * s, bag + X * 0.136 * s - Z * 0.126], 0.004, w, cloth)
    for i in range(11):
        line(
            lambda t: bag
            + X * (0.136 * s + 0.004 * (i - 5) * t)
            - Z * (0.121 + 0.104 * t),
            0.003,
            w,
            gold,
            7,
            4,
        )
# Rook stays on its toes. Each elbow and primary fan moves on its own pivot.
w = group("Rook")
for s in sides:
    p = arms[1][2] + X * 0.134 + Y * 0.049 * s + Z * 0.044
    arc(
        [p, p + X * 0.033 + Z * 0.063, rook + X * 0.041 + Y * 0.031 * s],
        0.009,
        group("Hand.1"),
        gray,
    )
    for j in range(3):
        arc(
            [
                p,
                p - X * 0.041 + Y * (j - 1) * 0.017,
                p - X * 0.051 - Z * 0.013 + Y * (j - 1) * 0.027,
            ],
            0.005,
            group("Hand.1"),
            soot,
        )
oval(rook + Z * 0.031, X * 0.157, Y * 0.097, Z * 0.1, bird, w, 29, 17)


def feather(p, u, v, w, m):
    def at(t, q):
        return (
            p
            + u * t
            + v * (2 * q - 1) * sin(t * pi) ** 0.587
            + Z * (0.027 * sin(t * pi) - 0.011 * abs(q - 0.5))
        )

    grid(14, 6, lambda t, q: (at(t, q), w, (q, t)), m)
    line(lambda t: at(t, 0.511), lambda t: 0.0027 * (1 - t), w, bird, 17, 4)


for j in range(12):
    feather(
        rook + X * 0.077 + Z * 0.067,
        X * rand(0.179, 0.249) - Z * rand(0.101, 0.161) + Y * 0.011 * (j - 6),
        Y * 0.019,
        group("Fan"),
        rng.choice([bird, pinion, oil]),
    )
for s in sides:
    p = rook + V((-0.031, 0.069 * s, 0.039))
    w = group(f"Wing.{s}")
    u = V((0.054, 0.181 * s, 0.143))
    oval(p + u * 0.49, X * 0.084, u * 0.623, Z * 0.039, pinion, w, 23, 13)
    for j in range(14):
        feather(
            p + u * (j / 14) + Z * 0.017,
            X * 0.191 + Y * 0.034 * s - Z * 0.079,
            u * 0.116,
            w,
            rng.choice([bird, pinion, oil]),
        )
    w = group(f"Flight.{s}")
    for j in range(19):
        t = j / 18
        feather(
            p + u - X * 0.038 + Z * 0.011 * t,
            X * (0.223 + 0.136 * t)
            + Y * s * (0.254 * t - 0.041)
            - Z * (0.063 + 0.129 * (1 - t)),
            Y * 0.031 * s + Z * 0.016,
            w,
            rng.choice([bird, pinion, oil]),
        )
w = group("Peck")
p = neck + V((-0.016, 0.011, 0.031))
oval(p, X * 0.079, Y * 0.066, Z * 0.071, bird, w, 25, 14)
for s in sides:
    c = p + Y * s * 0.058 - X * 0.023 + Z * 0.007
    stud(c, 0.014, w, gray, 13)
    stud(c + Y * s * 0.006, 0.012, w, black, 12)
    stud(c + Y * s * 0.017 + Z * 0.004, 0.0023, w, glint)
oval(p - X * 0.059 - Z * 0.023, X * 0.041, Y * 0.046, Z * 0.044, bill, w, 19, 13)
for s in sides:
    arc(
        [
            p - X * 0.076 - Z * 0.021,
            p - X * 0.107 - Z * 0.051 + Z * 0.004 * s,
            p - X * 0.144 - Z * 0.103,
        ],
        lambda t: 0.024 * (1 - t) + 0.001,
        w,
        bill if s > 0 else gray,
        19,
        9,
    )
w = group("Note")
for j in range(3):
    loop(
        note + F * 0.014 * j,
        X * (0.019 + 0.011 * j),
        Z * (0.009 + 0.006 * j),
        0.0018,
        w,
        light,
        21,
    )
mesh.finish("Forbidden Note")


def pose(name, t, p, key, beat):
    def tell(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    feed = tell(2, 11, 15, 26)
    warn = tell(11, 22, 27, 36)
    call = tell(22, 34, 39, 47)
    fly = tell(35, 47, 54, 66)
    sound = tell(38, 48, 48, 64)
    hush = tell(54, 67, 72, 87)
    flinch = beat("Hit", 0.019, 0.149, 0.234, 0.49)
    hide = beat("Hit", 0.121, 0.426, 0.617, 0.953)
    palm = beat("Victory", 0.011, 0.17, 0.249, 0.417)
    present = beat("Victory", 0.214, 0.449, 0.584, 0.741)
    bow = beat("Victory", 0.516, 0.718, 0.81, 0.991)
    sink = beat("Yield", 0.011, 0.467)
    hushbird = beat("Yield", 0.281, 0.957)
    off = V(
        (
            0.022 * sin(p)
            - 0.063 * step * cos(p)
            - 0.041 * feed
            + 0.079 * warn
            + 0.113 * call
            - 0.143 * fly
            + 0.091 * hush
            - 0.129 * flinch
            + 0.096 * hide
            - 0.071 * palm
            + 0.093 * present
            - 0.114 * bow
            + 0.136 * sink
            - 0.057 * hushbird,
            0.021 * cos(p)
            - 0.039 * step
            - 0.081 * feed
            - 0.054 * warn
            + 0.107 * call
            - 0.147 * fly
            + 0.034 * hush
            + 0.119 * flinch
            - 0.101 * hide
            - 0.081 * palm
            + 0.063 * present
            - 0.111 * bow
            + 0.104 * sink
            - 0.143 * hushbird,
            -0.039
            + 0.014 * cos(p)
            - 0.061 * step
            - 0.039 * step * cos(2 * p)
            - 0.037 * feed
            - 0.061 * warn
            + 0.013 * call
            - 0.116 * fly
            - 0.067 * hush
            - 0.074 * flinch
            - 0.138 * hide
            - 0.033 * palm
            + 0.017 * present
            - 0.151 * bow
            - 0.157 * sink
            - 0.143 * hushbird,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.076 * sin(p)
        - 0.177 * step * cos(p)
        - 0.169 * feed
        + 0.174 * warn
        + 0.217 * call
        - 0.249 * fly
        + 0.164 * hush
        - 0.276 * flinch
        + 0.221 * hide
        - 0.194 * palm
        + 0.171 * present
        - 0.173 * bow
        + 0.207 * sink
        - 0.141 * hushbird
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + step * (0.227 * F * cos(phase) + 0.163 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.181 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Coat",
        Q(Y, 0.174 * wave)
        @ Q(
            X,
            0.037 * sin(p)
            + 0.117 * step
            - 0.091 * feed
            + 0.114 * fly
            - 0.131 * flinch
            + 0.086 * hide
            - 0.093 * present
            + 0.076 * bow
            + 0.16 * hushbird,
        ),
        Z
        * (
            0.026
            - 0.841 * off.z
            + 0.069 * step
            + 0.073 * fly
            + 0.064 * hide
            + 0.101 * bow
            + 0.107 * sink
            + 0.073 * hushbird
        ),
    )
    key(
        "Purse",
        Q(Y, 0.163 * cos(p) + 0.791 * wave)
        @ Q(
            X,
            -0.234
            + 0.123 * sin(p)
            - 0.159 * step
            - 0.207 * feed
            - 0.256 * fly
            + 0.166 * flinch
            - 0.239 * hide
            - 0.196 * palm
            - 0.317 * bow
            - 0.239 * hushbird,
        ),
    )
    for i in range(5):
        key(
            f"Bell.{i}",
            Q(Y, 0.139 * cos(2 * p + i) + 0.717 * wave)
            @ Q(
                X,
                0.184 * sin(p + i)
                + 0.234 * step * cos(p)
                + 0.247 * warn
                - 0.17 * call
                + 0.419 * fly
                - 0.271 * flinch
                + 0.317 * hide
                + 0.163 * palm
                - 0.274 * bow
                + 0.18 * hushbird,
            ),
        )
    bend = Q(
        Z,
        0.161
        + 0.087 * sin(p)
        - 0.161 * step * cos(p)
        - 0.329 * feed
        + 0.177 * warn
        + 0.367 * call
        - 0.271 * fly
        + 0.314 * hush
        - 0.47 * flinch
        + 0.213 * hide
        - 0.371 * palm
        + 0.217 * present
        - 0.34 * bow
        + 0.139 * hushbird,
    ) @ Q(
        X,
        0.043
        + 0.029 * cos(p)
        + 0.147 * step
        + 0.21 * feed
        + 0.141 * warn
        - 0.227 * call
        + 0.231 * fly
        - 0.116 * hush
        - 0.246 * flinch
        + 0.317 * hide
        + 0.138 * palm
        - 0.161 * present
        + 0.409 * bow
        + 0.127 * sink
        + 0.283 * hushbird,
    )
    key("Chest", bend)
    nod = (
        Q(
            Z,
            0.351
            + 0.147 * sin(p)
            + 0.164 * step * cos(p)
            - 0.241 * feed
            + 0.246 * warn
            - 0.479 * call
            - 0.246 * fly
            + 0.134 * hush
            - 0.426 * flinch
            + 0.216 * hide
            - 0.174 * palm
            + 0.177 * present
            - 0.036 * bow
            + 0.234 * hushbird,
        )
        @ Q(
            X,
            -0.069
            + 0.053 * cos(p)
            - 0.146 * step
            + 0.147 * feed
            + 0.19 * warn
            - 0.179 * call
            - 0.146 * fly
            + 0.184 * hush
            + 0.194 * flinch
            + 0.077 * hide
            + 0.187 * palm
            - 0.196 * present
            + 0.121 * bow
            + 0.211 * sink
            + 0.071 * hushbird,
        )
        @ Q(Y, -0.441 * wave)
    )
    key("Head", nod)
    throat = chest + off + bend @ (head - chest)
    key(
        "Note",
        Q(Y, 0.213 * sin(p) + 0.669 * wave + 3.893 * sound),
        ((bend @ nod).inverted() @ (V((0, -2.209, 1.451)) - throat) - (note - head))
        * sound,
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, 0.191 * s * sin(2 * p + s) + 0.697 * wave)
            @ Q(
                Z,
                s
                * (
                    0.141 * sin(p)
                    + 0.461 * step
                    + 0.156 * feed
                    - 0.179 * call
                    + 0.374 * fly
                    - 0.194 * flinch
                    + 0.261 * hide
                    + 0.137 * bow
                    + 0.207 * hushbird
                ),
            ),
        )
        key(
            f"Scarf.{s}",
            Q(
                Z,
                -0.173
                + 0.076 * sin(p + s)
                - 0.436 * step
                - 0.214 * feed
                + 0.16 * call
                - 0.381 * fly
                + 0.181 * flinch
                - 0.244 * hide
                - 0.127 * palm
                + 0.144 * present
                - 0.291 * bow
                - 0.273 * hushbird,
            )
            @ Q(Y, 0.126 * cos(p + s) - 0.109 * s + 0.677 * wave),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -0.411
                + 0.159 * sin(2 * p + s)
                + 0.319 * step
                + 0.161 * feed
                - 0.173 * call
                + 0.531 * fly
                - 0.27 * flinch
                + 0.46 * hide
                + 0.149 * present
                + 0.241 * bow
                - 0.316 * hushbird,
            )
            @ Q(Z, 0.159 * sin(p + s) + 0.764 * wave),
        )
        if s < 0:
            target = h + V(
                (
                    0.021 * cos(p)
                    - 0.087 * step
                    + 0.173 * feed
                    - 0.117 * warn
                    - 0.139 * call
                    - 0.261 * fly
                    + 0.163 * hush
                    - 0.119 * flinch
                    + 0.079 * hide
                    + 0.146 * palm
                    - 0.171 * present
                    + 0.082 * bow
                    - 0.171 * sink
                    + 0.134 * hushbird,
                    -0.096 * step * cos(p)
                    - 0.204 * feed
                    + 0.093 * warn
                    - 0.084 * call
                    + 0.123 * fly
                    - 0.151 * hush
                    + 0.073 * flinch
                    - 0.136 * hide
                    - 0.213 * palm
                    + 0.061 * present
                    - 0.206 * bow
                    - 0.077 * sink
                    - 0.221 * hushbird,
                    0.029 * sin(p)
                    - 0.069 * step
                    + 0.168 * feed
                    - 0.111 * warn
                    + 0.094 * call
                    - 0.127 * fly
                    + 0.121 * hush
                    + 0.307 * flinch
                    + 0.083 * hide
                    + 0.124 * palm
                    + 0.169 * present
                    - 0.083 * bow
                    - 0.137 * sink
                    + 0.169 * hushbird,
                )
            )
            q = Q(
                Z,
                0.091 * sin(p)
                + 0.516 * wave
                + 0.19 * feed
                - 0.219 * fly
                + 0.177 * hide
                + 0.243 * palm
                - 0.311 * present
                + 0.236 * bow,
            ) @ Q(
                X,
                0.084 * cos(p)
                + 0.137 * step
                + 0.216 * feed
                - 0.161 * call
                + 0.21 * fly
                - 0.281 * flinch
                + 0.194 * hide
                + 0.241 * palm
                - 0.113 * present
                + 0.261 * bow
                + 0.193 * hushbird,
            )
        else:
            target = h + V(
                (
                    0.026 * sin(p)
                    + 0.063 * step
                    - 0.236 * feed
                    - 0.127 * warn
                    + 0.089 * call
                    + 0.076 * fly
                    - 0.119 * hush
                    + 0.106 * flinch
                    - 0.231 * hide
                    - 0.263 * palm
                    + 0.076 * present
                    - 0.109 * bow
                    + 0.134 * sink
                    - 0.271 * hushbird,
                    0.079 * step * cos(p)
                    - 0.031 * feed
                    - 0.137 * warn
                    + 0.169 * call
                    - 0.134 * fly
                    + 0.143 * hush
                    + 0.077 * flinch
                    - 0.183 * hide
                    - 0.047 * palm
                    + 0.137 * present
                    - 0.213 * bow
                    + 0.129 * sink
                    - 0.149 * hushbird,
                    0.017 * cos(p)
                    - 0.164 * step
                    - 0.103 * feed
                    + 0.036 * warn
                    + 0.113 * call
                    + 0.206 * fly
                    - 0.163 * hush
                    + 0.143 * flinch
                    - 0.169 * hide
                    - 0.169 * palm
                    + 0.213 * present
                    - 0.143 * bow
                    - 0.246 * sink
                    + 0.046 * hushbird,
                )
            )
            q = Q(
                Z,
                0.079 * cos(p)
                + 0.569 * wave
                + 0.231 * feed
                - 0.19 * warn
                - 0.146 * fly
                + 0.213 * flinch
                + 0.167 * hide
                + 0.196 * palm
                - 0.196 * present
                + 0.173 * bow
                - 0.176 * hushbird,
            ) @ Q(Y, 0.091 * wave)
            flap = (
                0.136 * sin(p * 3)
                + 0.316 * step * sin(4 * p)
                + 0.137 * feed
                - 0.223 * warn
                + 0.217 * call
                + 0.911 * fly * cos(10 * p)
                + 0.491 * flinch
                - 0.261 * hide
                + 0.114 * palm
                + 0.647 * present * cos(8 * p)
                + 0.114 * bow
                - 0.174 * hushbird
            )
            key(
                "Rook",
                Q(
                    Y,
                    0.061 * sin(p)
                    + 0.161 * flap
                    + 0.089 * feed
                    - 0.104 * fly
                    + 0.091 * palm
                    - 0.096 * present,
                ),
            )
            key(
                "Peck",
                Q(
                    Y,
                    -0.734
                    - 0.381 * cos(2 * p)
                    + 0.276 * step
                    - 0.34 * feed
                    + 0.194 * warn
                    + 0.83 * call
                    + 0.409 * fly
                    + 0.846 * flinch
                    + 0.161 * hide
                    - 0.314 * palm
                    + 0.662 * present
                    - 0.226 * bow
                    + 0.29 * hushbird,
                )
                @ Q(Z, 0.149 * sin(p) + 0.433 * wave),
            )
            key(
                "Fan",
                Q(
                    Y,
                    0.131 * cos(p)
                    - 0.52 * flap
                    + 0.143 * warn
                    - 0.156 * hush
                    + 0.137 * hide
                    + 0.108 * bow,
                ),
            )
            for side in sides:
                key(
                    f"Wing.{side}",
                    Q(X, side * flap) @ Q(Y, 0.164 * sin(p + side) + 0.536 * wave),
                )
                key(
                    f"Flight.{side}",
                    Q(X, side * (0.241 * sin(3 * p - 0.86) + 0.671 * flap))
                    @ Q(Y, 0.096 * cos(p + side) - 0.361 * flap),
                )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.649 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
