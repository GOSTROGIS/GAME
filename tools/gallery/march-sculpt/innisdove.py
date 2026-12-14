"""Innis Dove. Last Spring.
Blender 4.3.2 -- innisdove.py -- innis_dove/model.glb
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
rng = random.Random(7583)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Innis Dove", bpy.data.armatures.new("Wreck"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.187, 1.646))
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
    k = V((0.146 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.187 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.216 * s, -0.043, 1.466))
    k = V((0.418 * s, -0.139, 1.184))
    h = V((-0.091, -0.383, 1.348)) if s < 0 else V((0.487, -0.394, 1.437))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + V((0.024 * s, -0.146, 0.049))
    joint(f"Whisker.{s}", p, p - Z * 0.134, "Head")
    p = V((0.227 * s, 0.009, 1.547))
    joint(f"Mantle.{s}", p, p + Y * 0.207 - Z * 0.719, "Chest")
    p = V((0.037 * s, -0.243, 1.039))
    joint(f"Sash.{s}", p, p - Z * 0.391, "Root")
wheel = V((-0.151, 0.319, 1.441))
joint("Wheel", wheel, wheel + Z * 0.511, "Chest")
joint("Wrap", V((0, 0, 1.061)), V((0, 0, 0.713)), "Root")
staff = arms[1][2] + V((0, -0.042, 0))
tip = staff - Z * 1.421
joint("Heel", tip, tip + Z * 0.064, "Hand.1")
for j in range(3):
    p = staff + X * (0.044 * j + 0.009) + Y * (0.056 * j - 0.057) - Z * 0.131
    joint(f"Gourd.{j}", p, p - Z * 0.32, "Hand.1")
flask = arms[-1][2] + V((0.049, 0.043, 0.076))
joint("Stopper", flask + Z * 0.068, flask + Z * 0.108, "Hand.-1")
joint("Mirage", flask + Z * 0.091, flask + Z * 0.094 + F * 0.076, "Hand.-1")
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
            if label == "Dune":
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


skin = mesh.front = surface("Dune", (0.274, 0.091, 0.031), 0.022, 0.613, cloth="linen")
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Reed", (0.203, 0.134, 0.069), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("White hairs", (0.564, 0.449, 0.316), 0.037, 0.418)
ash = surface("Stone hairs", (0.143, 0.102, 0.067))
beard = surface("Hoar", (0.724, 0.613, 0.468), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Ruin", (0.247, 0.039, 0.006), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Salt", (0.788, 0.723, 0.614), 0.092, 0.608, cloth="linen")
blue = surface("Twilight", (0.014, 0.026, 0.057), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Red dust", (0.153, 0.018, 0.004), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Mirage", (0.079, 0.866, 0.669), 0.191, 0.349, 1.744)
oak = surface("Rim", (0.174, 0.069, 0.018), 0.129, 0.564, cloth="iron")
flax = surface("Canvas", (0.494, 0.346, 0.179), 0.057, 0.743, cloth="linen")
dry = surface("Gourd", (0.439, 0.171, 0.026), 0.163, 0.423, cloth="iron")
glass = surface("Spring", (0.011, 0.237, 0.174), 0.363, 0.193, 0.36)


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
        (-0.03, 0.044, 0.061, 0.044),
        (-0.003, 0.078, 0.107, 0.024),
        (0.052, 0.088, 0.118, 0.009),
        (0.116, 0.107, 0.129, -0.002),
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
        - 0.019 * g(a, 0.069, 0.023) * g(z, 0.046, 0.033)
        - 0.024 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.024 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.03 * g(x, 0, 0.017) * g(z, 0.102, 0.049)
        + 0.032 * g(x, 0, 0.022) * g(z, 0.071, 0.017)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
        - 0.005 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
pigment[:, :, :3] = np.array([0.537, 0.321, 0.186])[None, None, :] * (
    1 + 0.129 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.376 + 0.176 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.686, 0.216, 0.107],
)
wash(
    0.397 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.663, 0.241, 0.106],
)
pic = bpy.data.images.new("Saltburn", width=n, height=n)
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
    c = skin_at(s * 0.016, 0.065, 0.0008)
    oval(c, X * 0.006, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0019 * t + 0.0058 * v * width**0.77
        p = skin_at(s * x, z)
        p.y -= 0.0028 + 0.0077 * width * (1 - 0.245 * v * v) + push
        return p

    grid(31, 10, lambda t, v: (lid(t, 2 * v - 1), face, (t, v)), white, s == 1)
    for sign in sides:
        line(
            lambda t: lid(t, sign, 0.00021),
            lambda t: 0.00082 + (0.00142 if sign == 1 else 0.00069) * sin(pi * t),
            face,
            rose if sign < 0 else shade,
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
        y = 0.034 + sin(tau * u) * r * v / 0.0058
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0089, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.138 + 0.008 * t + 0.005 * sin(t * pi) + s * 0.00047,
            0.0036,
        )

    line(
        brow,
        lambda t: 0.0091 * (1 - 0.571 * t) * (0.36 + 0.64 * ease(t * 9)),
        face,
        ash,
        21,
    )
    for i in range(34):
        t = i / 38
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
    e = head + X * 0.103 * s + Z * 0.077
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
            0.131 * (t - 0.5),
            0.152 + 0.0073 * i + 0.0026 * sin(t * 6 * pi) - 0.001 * sin(t * pi),
            0.00019,
        ),
        lambda t: 0.00082 * sin(pi * t),
        face,
        shade,
        25,
        4,
    )


def mouth(t):
    x = (t - 0.5) * 0.084
    return skin_at(
        x,
        0.024 + 0.00083 * cos(9 * t) - 0.0092 * (x / 0.039) ** 2 + 0.001 * sin(7 * t),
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
    for j in range(7):
        line(
            lambda t: skin_at(
                s * (0.031 + 0.047 * t),
                0.102 - 0.0046 * j - 0.009 * sin(pi * t) + 0.0031 * sin(9 * t + j),
                0.00054,
            ),
            lambda t: 0.00069 * sin(t * pi),
            face,
            shade,
            23,
            4,
        )
        line(
            lambda t: skin_at(
                s * (0.031 + 0.047 * t),
                0.104 - 0.0046 * j - 0.009 * sin(pi * t) + 0.0031 * sin(9 * t + j),
                0.00024,
            ),
            lambda t: 0.00049 * sin(t * pi),
            face,
            skin,
            23,
            4,
        )
    for i in range(33):
        p = skin_at(s * rand(0.047, 0.084), rand(0.048, 0.123), 0.00051)
        stud(p, rand(0.00049, 0.00181), face, shade, 5)
    for i in range(36):
        p = skin_at(
            s * (0.016 + 0.062 * i / 38), 0.143 + 0.004 * sin(6 * i / 36), 0.006
        )
        arc(
            [
                p,
                p + X * s * 0.021 + F * 0.011 + Z * rand(0.009, 0.017),
                p + X * s * rand(0.034, 0.06) + F * 0.007 + Z * rand(-0.021, 0.024),
            ],
            lambda t: 0.0028 * (1 - t),
            face,
            rng.choice([ash, silver, beard]),
            9,
            5,
        )
    for i in range(61):
        p = skin_at(rand(-0.036, 0.036), rand(-0.031, 0.002), 0.002)
        arc(
            [
                p,
                p + F * 0.006,
                p + X * rand(-0.01, 0.01) + F * 0.008 - Z * rand(0.013, 0.049),
            ],
            lambda t: 0.003 * (1 - t),
            face,
            rng.choice([ash, silver]),
            7,
            4,
        )
    # Two independently moving tapered locks around the mouth.
    for i in range(68):
        p = skin_at(s * rand(0.002, 0.033), rand(0.034, 0.061), 0.003)
        d = rand(0.043, 0.101)
        l = rand(0.076, 0.211)
        k = rand(0.019, 0.057)

        def switch(t):
            return (
                p
                + X * s * (d * sin(pi * t * 0.619) + 0.003 * sin(t * 14 + i))
                + F * (k * t + 0.016 * sin(t * pi) + 0.003 * cos(i + t * 7))
                - Z * l * t**1.36
            )

        line(
            switch,
            lambda t: (0.0031 + 0.0016 * cos(i * 12)) * (1 - 0.934 * t**2),
            lambda t: mix("Head", f"Whisker.{s}", ease((t - 0.106) / 0.477)),
            rng.choice([ash, silver, silver, beard]),
            16,
            5,
        )
for j in range(53):
    a = 0.894 + 4.527 * j / 53
    r = rand(0.107, 0.154)
    h = rand(0.117, 0.237)
    o = rand(0, 6.28)

    def curl(t):
        return (
            head
            + V((sin(a), -cos(a), 0)) * (r + 0.017 * sin(t * 14 + o))
            + V((cos(a), sin(a), 0)) * 0.013 * cos(t * 14 + o)
            + Z * (0.211 - t * h + 0.014 * sin(t * 9 + o))
        )

    line(
        curl,
        lambda t: 0.013 * (1 - 0.984 * t * t),
        face,
        rng.choice([silver, ash, ash]),
        23,
        6,
    )
    line(
        lambda t: curl(t) + V((sin(a), -cos(a), 0)) * 0.011 * (1 - t * t),
        lambda t: 0.0016 * (1 - t),
        face,
        beard,
        23,
        4,
    )
oval(head + Z * 0.23 + Y * 0.021, X * 0.184, Y * 0.163, Z * 0.116, wool, face, 29, 17)
for j in range(8):

    def turban(q):
        a = tau * q
        return head + V(
            (
                0.183 * sin(a) - 0.036 * j / 8,
                0.019 - 0.156 * cos(a),
                0.18 + 0.017 * j + 0.034 * cos(a) + 0.039 * sin(a + j * 0.294),
            )
        )

    line(turban, 0.031, face, red if j % 3 == 1 else wool, 41, 9)
    for k in sides:
        line(
            lambda q: turban(q)
            + V((0.029 * sin(q * tau), -0.029 * cos(q * tau), k * 0.014)),
            0.0026,
            face,
            gold,
            54,
            5,
        )
    for i in range(38):
        q = i / 38
        p = turban(q) + V((0.031 * sin(q * tau), -0.031 * cos(q * tau), 0))
        stud(p, 0.0036, face, iron, 5)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.039 - 0.143 * t, 1.405 + 0.293 * t)),
    lambda t: 0.109 - 0.027 * t + 0.006 * cos(t * 16),
    lambda t: mix("Chest", "Head", ease((t - 0.257) / 0.573)),
    skin,
    21,
    19,
)


def robe(t, q):
    z, x, y = profile(
        [
            (0.597, 0.379, 0.327),
            (0.913, 0.297, 0.257),
            (1.037, 0.247, 0.201),
            (1.173, 0.236, 0.166),
            (1.351, 0.264, 0.197),
            (1.454, 0.234, 0.163),
            (1.517, 0.123, 0.137),
        ],
        t,
    )
    a = tau * q
    r = 0.026 * cos(17 * a + 5 * t) + 0.009 * cos(13 * a + 17 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.043 * t,
            z
            + (0.066 * cos(9 * a) + 0.013 * sin(67 * a) + 0.074 * cos(a))
            * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    if t < 0.302:
        return mix("Wrap", "Root", ease((t - 0.111) / 0.173))
    return mix("Root", "Chest", ease((t - 0.327) / 0.249))


grid(37, 91, lambda t, q: (robe(t, q), wear(t), (q, t)), wool)
for i in range(4):
    line(
        lambda q: robe(0.014 + 0.017 * i, q),
        0.006,
        wear(0.014 + 0.017 * i),
        gold if i % 2 else red,
        92,
        5,
    )
for i in range(63):
    q = i / 63
    line(
        lambda t: robe(0.041 + 0.024 * sin(t * tau), q + t / 63),
        0.003,
        wear(0.031),
        iron,
        9,
        5,
    )
    p = robe(0.007, q)
    randlen = rand(0.033, 0.087)
    line(
        lambda t: p - Z * t * randlen + X * 0.004 * sin(13 * t),
        0.0019,
        wear(0),
        wood,
        7,
        4,
    )
for s in sides:
    w = group(f"Mantle.{s}")

    def scarf(t, q):
        a = pi * (q - 0.416)
        r = 0.138 + 0.113 * t + 0.026 * sin(37 * q + 7 * t)
        return V(
            (
                s * (0.156 + 0.151 * t + r * cos(a)),
                0.097 * t + 0.177 * sin(a) + 0.019 * sin(8 * t + 12 * q),
                1.579 - 1.087 * t + 0.113 * sin(8 * q) * t + 0.037 * t * sin(71 * q),
            )
        )

    grid(31, 62, lambda t, q: (scarf(t, q), w, (q, t)), flax)
    for q in (0.013, 0.058, 0.916, 0.975):
        line(lambda t: scarf(t, q), 0.009, w, cloth, 33)
    for i in range(34):
        p = scarf(0.974, i / 34)
        arc(
            [p, p + Y * 0.017 - Z * 0.029, p + X * 0.011 - Z * rand(0.034, 0.102)],
            0.003,
            w,
            flax,
            9,
            4,
        )
    arc(
        [
            V((0.184 * s, -0.163, 1.184)),
            V((0.196 * s, -0.208, 1.443)),
            V((0.213 * s, -0.04, 1.575)),
            wheel + X * 0.237 * s + Z * 0.187,
        ],
        0.031,
        body,
        leather,
        23,
        9,
    )
for j in range(6):
    line(
        lambda q: V(
            (
                0.267 * sin(q * tau),
                -0.233 * cos(q * tau),
                0.973 + 0.021 * j + 0.019 * cos(3 * tau * q + j),
            )
        ),
        0.031,
        hip,
        blue,
        61,
        8,
    )
for s in sides:
    w = group(f"Sash.{s}")

    def sash(t, q):
        return V(
            (
                0.037 * s + 0.149 * (q - 0.5) + 0.077 * s * t,
                -0.243 - 0.138 * t + 0.011 * sin(17 * q + 9 * t),
                1.051 - (0.416 + 0.053 * s) * t + 0.017 * sin(41 * q),
            )
        )

    grid(22, 26, lambda t, q: (sash(t, q), w, (q, t)), blue)
    for j in range(3):
        line(lambda q: sash(0.743 + 0.079 * j, q), 0.004, w, gold, 26, 5)
    for j in range(7):
        line(
            lambda t: sash(0.771 + 0.034 * sin(t * tau), (j + t) / 7),
            0.003,
            w,
            iron,
            9,
            5,
        )
# Broken rim. Truncated upper-left spokes and exposed fibres mark
# where the salvager pulled the felloe from the salt.
w = group("Wheel")
for j in range(3):
    line(lambda t: wheel + Y * (0.172 * t - 0.081), 0.159 - 0.031 * j, w, oak, 6, 27)
    ring(wheel + Y * (0.069 * j - 0.031), Y, 0.159 - 0.006 * j, w, gray, 0.013, 28)
stud(wheel + Y * 0.111, 0.073, w, soot, 16)
for j in range(16):
    a = tau * j / 16
    d = X * sin(a) + Z * cos(a)
    end = wheel + d * (0.276 if j in (14, 15) else 0.563)
    line(lambda t: wheel.lerp(end, t), 0.023, w, oak, 8, 13)
    ring(wheel + d * 0.17, d, 0.027, w, gray, 0.007, 14)
    if j in (14, 15):
        for k in range(12):
            p = end + Y * rand(-0.016, 0.016) + Y.cross(d) * rand(-0.016, 0.016)
            r = rand(0.01, 0.081)
            line(lambda t: p + d * r * t, lambda t: 0.006 * (1 - t), w, wood, 5, 5)
    else:
        line(lambda t: wheel + d * 0.543 + Y * (t - 0.5) * 0.149, 0.031, w, gray, 4, 12)
        stud(wheel + d * 0.543 + Y * 0.074, 0.014, w, iron, 9)


def rimat(t, q):
    a = 5.327 * t - 0.257
    return (
        wheel
        + (X * sin(a) + Z * cos(a)) * (0.553 + 0.051 * cos(q * tau))
        + Y * 0.059 * sin(q * tau)
    )


grid(109, 16, lambda t, q: (rimat(t, q), w, (t, q)), oak)
for q in (0, 0.227, 0.494, 0.751):
    line(lambda t: rimat(t, q), 0.006, w, wood, 99, 5)
for i in range(267):
    t = rand(0, 1)
    if cos(5.327 * t - 0.257) > -0.324 or i % 5 == 1:
        stud(rimat(t, rand(-0.173, 0.251)), rand(0.003, 0.016), w, silk, 6)
for end in (0, 1):
    for i in range(32):
        a = 5.327 * end - 0.257
        d = (X * cos(a) - Z * sin(a)) * (2 * end - 1)
        p = rimat(end, i / 32)
        amount = rand(0.017, 0.122)
        line(
            lambda t: p + d * t * amount,
            lambda t: 0.015 * (1 - t),
            w,
            rng.choice([oak, wood]),
            6,
            5,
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
    sleeve(a, k, 0.129, 0.133, w, soot)
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.103, 0.063, w, smoke)
    for j in range(9):
        ring(
            k.lerp(h, 0.29 + 0.086 * j),
            h - k + X * 0.119 * cos(j * 7),
            0.094 - 0.0039 * j,
            w,
            cloth,
            0.019,
            23,
        )
    w = group(f"Foot.{s}")
    u = (F + 0.201 * s * X).normalized()
    v = Z.cross(u)

    def bottom(q):
        return (
            h + u * (0.086 + 0.176 * cos(q * tau)) + v * 0.086 * sin(q * tau) - Z * 0.15
        )

    oval(
        h + u * 0.086 - Z * 0.14979, u * 0.176, v * 0.087, Z * 0.016, leather, w, 27, 14
    )
    line(bottom, 0.013, w, cloth, 39, 6)
    for i in range(31):
        line(
            lambda t: bottom((i + 0.123 * t) / 31)
            + Z * 0.013 * cos(t * tau)
            + v * 0.012 * sin(t * tau),
            0.003,
            w,
            wood,
            11,
            4,
        )
    oval(h - Z * 0.054 + u * 0.051, u * 0.14, v * 0.067, Z * 0.083, skin, w, 22, 13)
    for i in range(5):
        p = h - Z * 0.109 + u * (0.209 - 0.008 * i) + v * (i * 0.03 - 0.054) * s
        oval(
            p,
            u * (0.036 - 0.002 * i),
            v * (0.021 - 0.001 * i),
            Z * 0.026,
            skin,
            w,
            13,
            7,
        )
        oval(p + Z * 0.025, u * 0.014, v * 0.011, Z * 0.003, cloth, w, 9, 5)
    for i in range(3):
        line(
            lambda t: bottom(0.124 + 0.034 * i + (1 - 0.248 - 0.068 * i) * t)
            + Z * 0.013,
            0.005,
            w,
            cloth,
            33,
            5,
        )
    for d in sides:
        arc(
            [
                h + v * 0.067 * d - Z * 0.039,
                h + u * 0.103 - Z * 0.013,
                h + u * 0.197 + v * 0.041 * (-d) - Z * 0.116,
            ],
            0.013,
            w,
            leather,
        )
        arc(
            [
                h + v * 0.067 * d - Z * 0.124,
                h + v * 0.074 * d - Z * 0.036,
                h - u * 0.054 + Z * 0.012,
                h - v * 0.074 * d - Z * 0.036,
            ],
            0.009,
            w,
            cloth,
            21,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.091, 0.079, w, wool)
    u, v = axes(k - a)

    def bell(t, q):
        a0 = q * tau
        r = 0.113 + 0.044 * t + 0.013 * sin(15 * a0 + 7 * t)
        return (
            a.lerp(k, 0.063 + 0.914 * t)
            + r * (u * cos(a0) + v * sin(a0))
            + V((0, 0.09, -0.236)) * t * t
        )

    grid(22, 57, lambda t, q: (bell(t, q), w, (q, t)), flax if s < 0 else wool)
    for j in range(3):
        line(lambda q: bell(0.856 + 0.041 * j, q), 0.006, w, iron, 57, 5)
    for j in range(29):
        p = bell(0.983, j / 29)
        arc(
            [
                p,
                p + Y * 0.006 - Z * 0.019,
                p + X * rand(-0.011, 0.011) - Z * rand(0.041, 0.089),
            ],
            0.0029,
            w,
            cloth,
            7,
            5,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.074, 0.049, w, skin)
    sleeve(k, k.lerp(h, 0.461), 0.104, 0.097, w, wool)
    for j in range(3):
        ring(k.lerp(h, 0.301 + 0.066 * j), h - k, 0.103, w, iron, 0.006)
    for i in range(9):
        p = k.lerp(h, 0.796 + 0.019 * i)
        ring(p, h - k, 0.054, w, skin, 0.0036, 19)
    w = group(f"Hand.{s}")
    oval(h, X * 0.073, Y * 0.047, Z * 0.079, skin, w, 17, 12)
    for j in range(4):
        p = h + Z * (0.029 * j - 0.043)
        if s > 0:
            pts = [
                p + X * 0.036,
                p + X * 0.053 + F * 0.051,
                p - X * 0.016 + F * 0.093,
                p - X * 0.056 + F * 0.049,
            ]
        else:
            pts = [
                p - X * 0.041,
                p + F * 0.042,
                p + X * 0.079 + F * 0.018,
                p + X * 0.114 + Y * 0.036,
            ]
        arc(pts, lambda t: 0.017 - 0.004 * t, w, skin, 17, 7)
        oval(pts[-1], X * 0.013, Y * 0.014, Z * 0.014, skin, w, 11, 6)
        for k0 in range(2):
            line(
                lambda t: pts[2]
                + V((0.007 * k0 - 0.007, 0.016, 0.016 * (t - 0.5))) * -1,
                0.00144,
                w,
                shade,
                6,
                4,
            )
    arc(
        [
            h - X * 0.056 * s,
            h - X * 0.036 * s + Z * 0.081,
            h + X * 0.041 * s + Z * 0.076 + Y * 0.029,
        ],
        0.019,
        w,
        skin,
    )
w = group("Hand.-1")


def phial(t, q):
    z, r = profile(
        [
            (-0.074, 0.002),
            (-0.07, 0.043),
            (-0.029, 0.061),
            (0.013, 0.059),
            (0.032, 0.026),
            (0.065, 0.019),
            (0.072, 0.023),
            (0.077, 0.004),
        ],
        t,
    )
    return flask + V((r * sin(q * tau), r * cos(q * tau), z))


grid(23, 21, lambda t, q: (phial(t, q), w, (q, t)), glass)
for t in (0.217, 0.673, 0.893):
    line(lambda q: phial(t, q), 0.0048, w, gold, 23, 6)
stud(flask + Z * 0.088, 0.019, group("Stopper"), oak)
w = group("Mirage")
p = flask + Z * 0.091
loop(p, X * 0.029, Z * 0.029, 0.004, w, light)
stud(p, 0.013, w, light)
w = group("Hand.1")


def staff_at(t):
    return staff.lerp(tip, t) + V(
        (0.031 * sin(t * 11) + 0.008 * sin(t * 23), 0.044 * t + 0.012 * sin(t * 17), 0)
    ) * sin(pi * t)


line(staff_at, lambda t: 0.029 + 0.004 * cos(t * 31), w, oak, 43, 13)
for i in range(4):
    line(
        lambda t: staff_at(t)
        + V((0.027 * cos(t * 7 + i * 1.57), 0.027 * sin(t * 7 + i * 1.57), 0)),
        0.0039,
        w,
        wood,
        37,
        5,
    )
arc(
    [
        staff - Z * 0.017,
        staff + Z * 0.103,
        staff + Z * 0.187 + X * 0.081,
        staff + Z * 0.224 + X * 0.149,
        staff + Z * 0.189 + X * 0.219,
        staff + Z * 0.13 + X * 0.229,
    ],
    lambda t: 0.031 - 0.017 * t**2,
    w,
    oak,
    31,
    11,
)
for j in range(6):
    ring(staff_at(0.071 + 0.009 * j), Z, 0.038, w, cloth, 0.011, 21)
line(lambda t: tip + Z * (0.059 * t - 0.011), 0.029, group("Heel"), gray, 4, 17)
for j in range(3):
    p = staff + X * (0.044 * j + 0.009) + Y * (0.056 * j - 0.057) - Z * 0.131
    arc([staff_at(0.094), p + X * 0.011, p], 0.009, w, cloth)
    b = group(f"Gourd.{j}")
    c = p + X * (j * 0.046 + 0.048) - Z * (0.411 - 0.122 * j)
    line(lambda t: p.lerp(c, t), 0.007, b, cloth)
    r = 0.083 - 0.014 * j

    def gourd(t, q):
        z, a = profile(
            [
                (-0.894, 0.002),
                (-0.814, 0.473),
                (-0.363, 0.947),
                (0.164, 0.91),
                (0.561, 0.537),
                (0.89, 0.248),
                (1.319, 0.183),
                (1.476, 0.034),
            ],
            t,
        )
        return c + r * V((a * sin(q * tau), a * cos(q * tau), z))

    grid(19, 21, lambda t, q: (gourd(t, q), b, (q, t)), dry)
    oval(
        c + F * 0.916 * r - Z * 0.226 * r,
        X * 0.314 * r,
        Y * 0.079 * r,
        Z * 0.299 * r,
        black,
        b,
        16,
        9,
    )
    loop(
        c + F * 0.936 * r - Z * 0.226 * r,
        X * 0.314 * r,
        Z * 0.299 * r,
        0.005,
        b,
        oak,
        21,
        6,
    )
    ring(c + Z * 1.261 * r, Z, 0.233 * r, b, gold, 0.006)
mesh.finish("Last Spring")


def pose(name, t, p, key, beat):
    def ask(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    look = ask(1, 12, 15, 26)
    guard = ask(9, 22, 26, 37)
    spill = ask(22, 33, 38, 46)
    trick = ask(35, 47, 54, 66)
    flash = ask(38, 48, 48, 64)
    drink = ask(53, 67, 73, 86)
    startle = beat("Hit", 0.011, 0.151, 0.239, 0.463)
    press = beat("Hit", 0.146, 0.419, 0.613, 0.967)
    shake = beat("Victory", 0.009, 0.201, 0.271, 0.409)
    wet = beat("Victory", 0.224, 0.457, 0.579, 0.719)
    turn = beat("Victory", 0.519, 0.754, 0.846, 0.991)
    lean = beat("Yield", 0.019, 0.493)
    ache = beat("Yield", 0.357, 0.956)
    off = V(
        (
            0.027 * sin(p)
            + 0.071 * step * cos(p)
            + 0.047 * look
            - 0.086 * guard
            + 0.119 * spill
            + 0.083 * trick
            - 0.091 * drink
            - 0.147 * startle
            + 0.126 * press
            + 0.061 * shake
            - 0.081 * wet
            + 0.119 * turn
            + 0.136 * lean
            - 0.044 * ache,
            0.019 * cos(p)
            - 0.034 * step
            - 0.047 * look
            + 0.063 * guard
            + 0.041 * spill
            - 0.137 * trick
            - 0.057 * drink
            + 0.116 * startle
            - 0.107 * press
            - 0.063 * shake
            + 0.066 * wet
            - 0.071 * turn
            + 0.091 * lean
            - 0.151 * ache,
            -0.047
            + 0.023 * cos(p)
            - 0.074 * step
            - 0.043 * step * cos(2 * p)
            - 0.057 * look
            - 0.069 * guard
            + 0.019 * spill
            - 0.146 * trick
            - 0.091 * drink
            - 0.108 * startle
            - 0.159 * press
            - 0.063 * shake
            + 0.013 * wet
            - 0.087 * turn
            - 0.151 * lean
            - 0.163 * ache,
        )
    )
    key("Root", Q(), off)
    sway = (
        0.097 * sin(p)
        + 0.167 * step * cos(p)
        + 0.137 * look
        - 0.139 * guard
        + 0.214 * spill
        + 0.242 * trick
        - 0.177 * drink
        - 0.271 * startle
        + 0.261 * press
        + 0.157 * shake
        - 0.113 * wet
        + 0.136 * turn
        + 0.191 * lean
        - 0.231 * ache
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + step * (0.162 * F * cos(phase) + 0.141 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.196 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Wrap",
        Q(Y, 0.244 * sway)
        @ Q(
            X,
            0.078 * cos(p)
            + 0.167 * step
            - 0.073 * guard
            + 0.166 * trick
            - 0.146 * startle
            + 0.117 * press
            - 0.114 * wet
            + 0.147 * ache,
        ),
        Z * (-0.231 * off.z),
    )
    bend = Q(
        Z,
        0.051
        + 0.119 * cos(p)
        + 0.194 * step * cos(p)
        + 0.354 * look
        - 0.397 * guard
        - 0.266 * spill
        + 0.414 * trick
        - 0.164 * drink
        - 0.469 * startle
        + 0.27 * press
        + 0.274 * shake
        - 0.213 * wet
        + 0.449 * turn
        + 0.184 * ache,
    ) @ Q(
        X,
        0.167
        + 0.036 * sin(p)
        + 0.084 * step
        + 0.153 * look
        - 0.086 * guard
        - 0.227 * spill
        + 0.147 * trick
        + 0.033 * drink
        - 0.326 * startle
        + 0.214 * press
        + 0.059 * shake
        - 0.294 * wet
        + 0.136 * turn
        + 0.093 * lean
        + 0.231 * ache,
    )
    key("Chest", bend)
    nod = (
        Q(
            Z,
            -0.118
            + 0.227 * sin(p)
            - 0.177 * step * cos(p)
            + 0.346 * look
            + 0.221 * guard
            + 0.36 * spill
            - 0.433 * trick
            - 0.144 * drink
            + 0.487 * startle
            - 0.321 * press
            + 0.287 * shake
            + 0.316 * wet
            - 0.627 * turn
            + 0.133 * lean
            - 0.226 * ache,
        )
        @ Q(
            X,
            -0.187
            + 0.043 * cos(p)
            - 0.036 * step
            - 0.148 * look
            + 0.317 * guard
            - 0.141 * spill
            - 0.124 * trick
            + 0.244 * drink
            + 0.174 * startle
            + 0.273 * press
            + 0.127 * shake
            - 0.153 * wet
            + 0.116 * turn
            + 0.132 * lean
            + 0.213 * ache,
        )
        @ Q(Y, 0.479 * sway)
    )
    key("Head", nod)
    key(
        "Wheel",
        Q(Y, 0.071 * sin(p) + 0.326 * sway)
        @ Q(
            Z,
            0.047 * cos(p)
            + 0.077 * step * sin(p)
            - 0.081 * guard
            + 0.119 * trick
            + 0.137 * startle
            - 0.061 * press
            + 0.113 * turn
            - 0.092 * ache,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Whisker.{s}",
            Q(
                X,
                0.123 * cos(p + s)
                + 0.149 * step
                + 0.147 * look
                - 0.134 * guard
                + 0.173 * trick
                - 0.279 * startle
                + 0.186 * press
                - 0.286 * wet
                + 0.184 * ache,
            )
            @ Q(Y, 0.117 * sin(p * 2 + s) + 0.737 * sway),
        )
        key(
            f"Mantle.{s}",
            Q(Y, -0.057 * s + 0.203 * sway)
            @ Q(
                X,
                0.046 * sin(p + s)
                + 0.147 * step
                + 0.074 * look
                - 0.099 * guard
                + 0.144 * trick
                - 0.129 * startle
                + 0.095 * press
                - 0.116 * wet
                + 0.093 * turn
                + 0.074 * ache,
            ),
            Z * (-0.619 * off.z + 0.101 * ache),
        )
        key(
            f"Sash.{s}",
            Q(Y, 0.116 * sin(p + s) + 0.649 * sway)
            @ Q(
                X,
                -0.157
                + 0.119 * sin(p * 2 + s)
                - 0.162 * step
                - 0.107 * guard
                - 0.246 * trick
                - 0.184 * startle
                - 0.127 * press
                - 0.103 * turn
                - 0.261 * lean
                - 0.137 * ache,
            ),
        )
        if s > 0:
            q = (
                Q(Z, 0.086 * cos(p) + 0.369 * sway)
                @ Q(
                    Y,
                    -0.041
                    + 0.061 * sin(p)
                    + 0.17 * step * cos(p)
                    - 0.133 * look
                    + 0.163 * guard
                    - 0.247 * spill
                    + 0.127 * trick
                    - 0.143 * startle
                    + 0.173 * press
                    - 0.171 * shake
                    + 0.219 * turn
                    + 0.107 * lean,
                )
                @ Q(
                    X,
                    0.021
                    + 0.081 * cos(p)
                    - 0.126 * step * sin(p)
                    + 0.097 * look
                    - 0.086 * guard
                    + 0.123 * spill
                    + 0.158 * trick
                    - 0.083 * drink
                    - 0.126 * startle
                    + 0.174 * press
                    + 0.068 * shake
                    - 0.126 * wet
                    + 0.149 * turn
                    + 0.239 * lean
                    + 0.224 * ache,
                )
            )
            # The crook stays planted between steps while the wrist carries the shaft.
            heel = tip + V(
                (
                    0.019 * step * sin(p)
                    + 0.164 * spill
                    - 0.118 * trick
                    - 0.107 * startle
                    + 0.093 * turn,
                    0.202 * step * sin(p)
                    - 0.073 * look
                    + 0.16 * spill
                    - 0.211 * trick
                    + 0.17 * startle
                    - 0.119 * turn
                    - 0.129 * lean,
                    0.014
                    + 0.159 * step * max(0, cos(p)) ** 2
                    + 0.127 * spill
                    + 0.081 * startle
                    + 0.106 * shake
                    + 0.093 * turn,
                )
            )
            target = heel - off - q @ (tip - h)
            key("Heel", Q(Z, 0.079 * sin(p) + 0.167 * step + 0.491 * sway))
            for i in range(3):
                key(
                    f"Gourd.{i}",
                    q.inverted()
                    @ Q(Y, -0.121 + 0.079 * sin(2 * p + 0.21 * i) + 0.439 * sway)
                    @ Q(
                        X,
                        0.023
                        + 0.109 * cos(p + 0.226 * i)
                        + 0.219 * step * cos(p)
                        + 0.147 * look
                        - 0.183 * guard
                        + 0.19 * spill
                        - 0.234 * trick
                        + 0.213 * startle
                        - 0.126 * press
                        + 0.319 * shake
                        - 0.191 * turn
                        + 0.138 * ache,
                    ),
                )
        else:
            target = h + V(
                (
                    0.022 * sin(p)
                    - 0.036 * step
                    - 0.197 * look
                    - 0.041 * guard
                    - 0.311 * spill
                    + 0.038 * trick
                    - 0.141 * drink
                    - 0.177 * startle
                    + 0.057 * press
                    - 0.251 * shake
                    - 0.096 * wet
                    + 0.067 * turn
                    - 0.214 * lean
                    + 0.041 * ache,
                    -0.071 * step * cos(p)
                    - 0.023 * look
                    - 0.076 * guard
                    + 0.116 * spill
                    - 0.336 * trick
                    - 0.073 * drink
                    + 0.039 * startle
                    - 0.181 * press
                    - 0.096 * shake
                    - 0.039 * wet
                    - 0.124 * turn
                    - 0.061 * lean
                    - 0.27 * ache,
                    0.023 * sin(p)
                    - 0.036 * step
                    - 0.177 * look
                    + 0.047 * guard
                    + 0.264 * spill
                    - 0.129 * trick
                    + 0.167 * drink
                    + 0.217 * startle
                    - 0.086 * press
                    - 0.117 * shake
                    + 0.227 * wet
                    - 0.219 * turn
                    - 0.291 * lean
                    - 0.106 * ache,
                )
            )
            q = (
                Q(
                    Z,
                    0.466 * sway
                    + 0.117 * look
                    - 0.137 * guard
                    - 0.276 * spill
                    + 0.196 * trick
                    + 0.164 * startle
                    - 0.113 * press
                    + 0.267 * wet
                    - 0.119 * turn,
                )
                @ Q(
                    X,
                    0.083 * sin(p)
                    + 0.174 * step
                    + 0.117 * look
                    - 0.126 * guard
                    - 0.236 * spill
                    + 0.311 * trick
                    - 0.471 * drink
                    - 0.136 * startle
                    + 0.237 * press
                    + 0.341 * shake
                    - 0.679 * wet
                    + 0.239 * turn
                    + 0.389 * ache,
                )
                @ Q(
                    Y,
                    -0.189
                    + 0.513 * sway
                    - 0.271 * spill
                    + 0.331 * drink
                    + 0.387 * wet
                    - 0.341 * ache,
                )
            )
            key(
                "Stopper",
                Q(
                    Y,
                    0.119 * sin(2 * p)
                    + 0.537 * sway
                    + 0.629 * spill
                    + 0.741 * trick
                    + 0.878 * drink
                    + 0.779 * wet
                    + 0.649 * ache,
                ),
            )
            key(
                "Mirage",
                Q(Y, 0.163 * sin(p) + 0.597 * sway + 2.939 * flash),
                (
                    q.inverted() @ (V((0, -2.176, 1.029)) - target - off)
                    - (flask + Z * 0.091 - h)
                )
                * flash,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.614 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
