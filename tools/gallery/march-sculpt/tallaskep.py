"""Talla Skep. Two for One.
Blender 4.3.2 -- tallaskep.py -- talla_skep/model.glb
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
rng = random.Random(7138)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Talla Skep", bpy.data.armatures.new("Night Run"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.061, 1.694))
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
    k = V((0.139 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.176 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.201 * s, -0.005, 1.536))
    k = V((0.347 * s, -0.027, 1.187))
    h = V((-0.372, -0.374, 1.044)) if s < 0 else V((0.262, -0.394, 1.338))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = head + X * s * 0.096 + Z * 0.168 + F * 0.058
    joint(f"Lock.{s}", p, p + X * 0.12 * s, "Head")
    p = V((0.36 * s, 0.207, 1.553))
    q = V((0.368 * s, 0.314, 1.318))
    joint(f"Stole.{s}", p, q, "Chest")
    joint(f"Fringe.{s}", q, q + V((-0.027 * s, 0.069, -0.291)), f"Stole.{s}")
joint("Skirt", V((0, 0, 1.03)), V((0, 0, 0.517)), "Root")
joint("Apron", V((0, -0.168, 1.077)), V((0, -0.197, 0.527)), "Root")
for j in range(5):
    p = V((0.219 + 0.019 * j, -0.239 + 0.016 * j, 0.964 + 0.009 * j))
    joint(f"Key.{j}", p, p - Z * 0.181, "Root")
warmer = V((0, 0.241, 1.438))
joint("Pan", warmer, warmer + Z * 0.272, "Chest")
joint("Clasp", warmer + Z * 0.32, warmer + Z * 0.382, "Pan")
glow = arms[1][2] + V((0, -0.187, 0.14))
joint("Alms", glow, glow + F * 0.071, "Hand.1")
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
            if label == "Cameo":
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


skin = mesh.front = surface("Cameo", (0.437, 0.196, 0.104), 0.022, 0.613, cloth="linen")
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Lavender", (0.107, 0.132, 0.163), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.247, 0.059, 0.011), 0.037, 0.418)
ash = surface("Auburn", (0.093, 0.017, 0.003))
beard = surface("Highlights", (0.578, 0.153, 0.033), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Abbey serge", (0.078, 0.124, 0.176), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Pearl wool", (0.651, 0.527, 0.406), 0.092, 0.608, cloth="linen")
blue = surface("Towelling", (0.302, 0.221, 0.159), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Cross", (0.227, 0.007, 0.002), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Hearth", (0.978, 0.107, 0.003), 0.191, 0.349, 1.744)
brick = surface("Burnt clay", (0.577, 0.039, 0.002), 0.024, 0.742, 0.219, "iron")
spark = surface("Coals", (0.93, 0.441, 0.048), 0.061, 0.243, 2.732)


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
        (-0.03, 0.041, 0.057, 0.044),
        (-0.003, 0.076, 0.1, 0.018),
        (0.052, 0.09, 0.113, 0.006),
        (0.116, 0.101, 0.124, -0.002),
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
        + 0.002 * g(a, 0.068, 0.023) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.026 * g(x, 0, 0.014) * g(z, 0.102, 0.049)
        + 0.022 * g(x, 0, 0.018) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
        - 0.001 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
pigment[:, :, :3] = np.array([0.768, 0.544, 0.439])[None, None, :] * (
    1 + 0.089 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.611 + 0.136 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.927, 0.306, 0.274],
)
wash(
    0.416 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
pic = bpy.data.images.new("Sunburn", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
for i in range(187):
    x = rand(0.018, 0.084) * rng.choice(sides)
    z = rand(0.065, 0.099)
    r = rand(0.00042, 0.00102)
    p = skin_at(x, z, 0.00018)
    oval(p, X * r, Y * 0.00069, Z * r, rng.choice([rose, silver, shade]), face, 6, 4)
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
        z = 0.113 + 0.0011 * width + 0.0018 * t + 0.0091 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0091
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0095, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.151 - 0.018 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
        lambda t: 0.00027 * sin(pi * t),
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
for i in range(1):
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
    x = (t - 0.5) * 0.073
    return skin_at(
        x,
        0.024
        + 0.00083 * cos(9 * t)
        - 0.0037 * (x / 0.039) ** 2
        + 0.0012 * x / 0.039
        + 0.001 * sin(7 * t),
        0.0031,
    )


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0044 * j,
        lambda t: (0.0018 if j == 0 else 0.0043) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
for s in sides:
    for i in range(14):
        t = (i + 0.5) / 15
        p = skin_at(
            s * (0.019 + 0.046 * t), 0.113 + 0.0018 * t + 0.0096 * sin(t * pi), 0.009
        )
        arc(
            [p, p + F * 0.004 + Z * 0.002, p + X * 0.004 * s + F * 0.008 + Z * 0.006],
            lambda t: 0.00089 * (1 - t),
            face,
            black,
            6,
            4,
        )
# Wool sling with its ribbing wrapped from chin to crown.
oval(head + Y * 0.072 + Z * 0.103, X * 0.131, Y * 0.117, Z * 0.166, silk, face, 36, 21)
oval(head + Z * 0.189 + Y * 0.004, X * 0.107, Y * 0.099, Z * 0.066, ash, face, 29, 16)


def sling(t, q):
    a = q * tau
    v = t - 0.5
    r = 0.009 * cos(a * 29) + 0.011 * cos(11 * pi * t + 3 * a)
    return (
        head
        + Z * 0.107
        + X * (0.128 + 0.022 * v * v + 0.39 * r) * sin(a)
        + Z * (0.157 + 0.022 * v * v + 0.47 * r) * cos(a)
        + Y * (0.033 + 0.196 * v - 0.041 * cos(2 * a))
    )


grid(51, 79, lambda t, q: (sling(t, q), face, (q, t)), silk)
for i in range(27):
    line(lambda v: sling(i / 27, v), 0.0032, face, cloth if i % 6 == 5 else silk, 65, 4)
for i in range(73):
    line(
        lambda t: sling(t, (i + 0.37 * sin(31 * t)) / 73)
        + V((0.003 * sin(i * tau / 73), 0, 0.003 * cos(i * tau / 73))),
        0.00186,
        face,
        silk,
        19,
        4,
    )
for s in sides:
    for i in range(19):
        j = i / 18

        def bang(t):
            return (
                head
                + X * s * (0.003 + 0.092 * t + 0.017 * j)
                + F * (0.131 - 0.077 * t**2 - 0.046 * j + 0.007 * sin(12 * t + i))
                + Z * (0.205 + 0.033 * j - 0.046 * t + 0.013 * sin(10 * t + 0.067 * i))
            )

        line(
            bang,
            lambda t: (0.009 - 0.006 * t),
            face,
            rng.choice([ash, silver, silver]),
            24,
            6,
        )
        line(lambda t: bang(t) + F * (0.008 - 0.006 * t), 0.00135, face, beard, 24, 4)
    w = group(f"Lock.{s}")
    for i in range(26):
        a = rand(0, 6.28)
        y = rand(-0.042, 0.064)
        z = rand(-0.113, 0.028)
        r = rand(0.008, 0.022)
        k = rand(0.071, 0.151)

        def curl(t):
            return (
                head
                + X * s * (0.093 + t * k - 0.036 * exp(-31 * t))
                + F * (0.065 - t * y + r * sin(15 * t + a))
                + Z * (0.173 + t * z + 0.011 * sin(7 * t) + r * cos(15 * t + a))
            )

        line(
            curl,
            lambda t: (0.0028 + i % 4 * 0.0016) * (1 - t**2) + 0.00027,
            w,
            rng.choice([silver, ash, beard, silver]),
            29,
            6,
        )
        line(
            lambda t: curl(t) + F * (0.0024 + i % 4 * 0.0014) * (1 - t**2),
            lambda t: 0.0012 * (1 - t),
            w,
            beard,
            27,
            4,
        )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.015 - 0.055 * t, 1.473 + 0.267 * t)),
    lambda t: 0.094 - 0.014 * t + 0.006 * cos(51 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.364) / 0.449)),
    silk,
    34,
    21,
)
for i in range(14):
    t = i / 15
    w = mix("Chest", "Head", ease((t - 0.364) / 0.449))
    loop(
        V((0, -0.015 - 0.055 * t, 1.473 + 0.267 * t)),
        X * (0.098 - 0.014 * t),
        Y * (0.104 - 0.014 * t) - Z * 0.022,
        0.011,
        w,
        cloth if i % 5 == 2 else silk,
    )


def shape(t, q):
    z, x, y = profile(
        [
            (0.238, 0.391, 0.398),
            (0.693, 0.362, 0.341),
            (0.912, 0.285, 0.277),
            (1.071, 0.193, 0.149),
            (1.193, 0.209, 0.172),
            (1.382, 0.242, 0.203),
            (1.541, 0.248, 0.164),
            (1.604, 0.126, 0.109),
        ],
        t,
    )
    a = tau * q
    r = 0.023 * cos(14 * a + 6 * t) + 0.008 * sin(21 * t + 16 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) + 0.057 * max(0, 1 - 2 * t),
            z + (0.061 * cos(6 * a) + 0.006 * cos(81 * a)) * max(0, 1 - 5 * t),
        )
    )


def gown(t):
    if t < 0.42:
        return mix("Skirt", "Root", ease((t - 0.113) / 0.295))
    return mix("Root", "Chest", ease((t - 0.483) / 0.219))


grid(43, 97, lambda t, q: (shape(t, q), gown(t), (q, t)), wool)
for t in (0.008, 0.052, 0.694, 0.897):
    line(lambda v: shape(t, v), 0.006, gown(t), blue, 96, 5)
for i in range(73):
    q = i / 73
    p = shape(0.003, q)
    line(
        lambda t: p
        + V((0.003 * cos(23 * t), 0.007 * t, -0.041 * t * (1.2 + sin(59 * i)))),
        0.0019,
        gown(0.003),
        cloth,
        9,
        4,
    )


def apron(t, q):
    a = (q - 0.5) * (0.681 - 0.203 * t) + 0.019 * cos(t * 6)
    v = 0.074 + 0.354 * t + 0.013 * sin(7 * q + 0.7 * t)
    return shape(v, a) + V(
        (0.053 * sin(a * tau), -0.048 * cos(a * tau), 0.006 * cos(81 * q))
    )


def bind(t):
    return mix("Apron", "Root", ease((t - 0.386) / 0.546))


grid(29, 72, lambda t, q: (apron(t, q), bind(t), (q, t)), cloth)
for i in range(3):
    line(lambda q: apron(0.027 * i, q), 0.0056, bind(0.027 * i), blue, 83, 5)
for j in range(15):
    line(lambda t: apron(t, j / 14), 0.003, bind, blue, 27, 4)
for t, q in (
    (0.096, 0.371),
    (0.386, 0.668),
    (0.16, 0.176),
    (0.641, 0.044),
    (0.156, 0.866),
):

    def patch(u, v):
        return apron(t + 0.207 * u, q + 0.069 * v) + V(
            (0.012 * sin((q - 0.5) * 4), -0.009 * cos((q - 0.5) * 4), 0)
        )

    grid(11, 12, lambda u, v: (patch(u, v), bind(t + 0.207 * u), (u, v)), wool)
    for i in range(6):
        for l in (0, 1):
            line(
                lambda v: patch(i / 6, l + 0.199 * v - 0.096),
                0.003,
                bind(t + 0.207 * i / 6),
                silk,
                4,
                4,
            )
for s in sides:
    arc(
        [
            V((0.208 * s, -0.098, 1.207)),
            V((0.178 * s, -0.167, 1.517)),
            V((0.177 * s, 0.001, 1.629)),
            warmer + X * s * 0.194,
        ],
        0.036,
        body,
        leather,
        26,
        9,
    )
    c = V((0.178 * s, -0.194, 1.49))
    arc(
        [
            c + X * x + Z * z
            for x, z in (
                (-0.038, -0.036),
                (-0.038, 0.036),
                (0.038, 0.036),
                (0.038, -0.036),
                (-0.038, -0.036),
            )
        ],
        0.006,
        body,
        gold,
        26,
    )

    def stole(t, q):
        x, y, z, r = profile(
            [
                (0.166, 0.017, 1.637, 0.076),
                (0.314, 0.116, 1.604, 0.059),
                (0.36, 0.207, 1.553, 0.051),
                (0.371, 0.286, 1.412, 0.069),
                (0.368, 0.314, 1.318, 0.081),
                (0.341, 0.383, 1.027, 0.093),
            ],
            t,
        )
        a = (q - 0.5) * r * 2
        return V(
            (
                s * (x + a * sin(t * 2.4)),
                y + a * cos(t * 2.4) + 0.018 * sin(5 * t + q * 28),
                z + 0.009 * sin(7 * t + q * 26) + 0.022 * t**3 * sin(q * 57),
            )
        )

    def clothWeight(t):
        if t < 0.51:
            return mix("Chest", f"Stole.{s}", ease((t - 0.272) / 0.228))
        return mix(f"Stole.{s}", f"Fringe.{s}", ease((t - 0.679) / 0.204))

    grid(31, 36, lambda t, q: (stole(t, q), clothWeight(t), (q, t)), blue)
    for q in (0.016, 0.986):
        line(lambda t: stole(t, q), 0.005, clothWeight, silk, 33, 5)
    for i in range(21):
        c = stole(0.992, i / 21)
        line(
            lambda t: c - Z * t * (0.024 + 0.013 * cos(i * 9)) + Y * 0.013 * t,
            0.0024,
            group(f"Fringe.{s}"),
            silk,
            5,
            4,
        )
for i in range(5):
    line(
        lambda q: V(
            (
                (0.212 + 0.014 * i) * sin(q * tau),
                -(0.182 + 0.014 * i) * cos(q * tau),
                1.562 + 0.012 * i - 0.054 * cos(q * tau) + 0.017 * sin(17 * q + i),
            )
        ),
        0.024,
        body,
        silk if i % 2 else cloth,
        54,
        8,
    )


def cross(c, u, v, w, m):
    for i in range(4):
        l = cos(i * pi / 2) * u + sin(i * pi / 2) * v
        r = cos(i * pi / 2) * v - sin(i * pi / 2) * u

        def ray(t, q):
            a, x = profile([(0, 0.221), (0.51, 0.126), (0.751, 0.316), (1, 0.129)], t)
            return c + l * a + r * x * (q * 2 - 1)

        grid(14, 6, lambda t, q: (ray(t, q), w, (q, t)), m)
        for j in (0, 1):
            line(lambda t: ray(t, j), 0.0039, w, gold, 13, 5)
        for j in range(5):
            line(lambda t: ray(0.13 + 0.151 * j, t), 0.0017, w, silk, 4, 4)
    stud(c, 0.017, w, rim)


oval(V((0, -0.199, 1.374)), X * 0.075, Y * 0.035, Z * 0.076, wool, body, 28, 12)
cross(V((0, -0.235, 1.374)), X * 0.11, Z * 0.116, body, silk)
for i in range(3):
    line(
        lambda q: V(
            (
                0.277 * sin(q * tau),
                -0.257 * cos(q * tau),
                1.047 + 0.021 * i + 0.019 * cos(12 * q + i),
            )
        ),
        0.024,
        hip,
        leather,
        61,
        8,
    )
arc(
    [V((0.177, -0.177, 1.077)), V((0.242, -0.209, 1.069)), V((0.269, -0.174, 1.041))],
    0.021,
    hip,
    leather,
)
loop(V((0.251, -0.207, 1.032)), X * 0.049 + Y * 0.041, Z * 0.079, 0.008, hip, gold)
for j in range(5):
    p = V((0.219 + 0.019 * j, -0.239 + 0.016 * j, 0.964 + 0.009 * j))
    w = group(f"Key.{j}")
    loop(p - Z * 0.019, X * 0.019, Z * 0.021, 0.005, w, gold)
    a = p - Z * (0.159 + 0.029 * sin(8 * j))
    line(lambda t: (p - Z * 0.039).lerp(a, t), 0.008, w, rim)
    for i in range(3):
        line(
            lambda t: a + Z * i * 0.013 + X * t * (0.019 + 0.007 * cos(i + j)),
            0.005,
            w,
            gold,
            5,
        )
    ring(a + Z * 0.051, Z, 0.011, w, gold, 0.005, 11)
w = group("Pan")
oval(warmer, X * 0.289, Y * 0.088, Z * 0.291, gold, w, 38, 21)
for i in range(7):
    loop(
        warmer + Y * (0.083 - i * 0.008),
        X * (0.129 + 0.026 * i),
        Z * (0.129 + 0.026 * i),
        0.007,
        w,
        rim if i % 3 == 2 else gold,
        51,
    )
for j in range(19):
    a = j * tau / 19
    d = Z * cos(a) + X * sin(a)
    e = Y.cross(d)
    for i in range(4):
        oval(
            warmer
            + 0.196 * d
            + 0.068 * Y
            + 0.019 * (d * cos(i * pi / 2) + e * sin(i * pi / 2)),
            X * 0.011,
            Y * 0.005,
            Z * 0.011,
            soot,
            w,
            8,
            5,
        )
    stud(warmer + d * 0.251 + Y * 0.055, 0.009, w, rim)
cross(warmer + Y * 0.091, X * 0.122, Z * 0.122, w, rim)
line(lambda t: warmer + Z * (0.261 + t * 0.072), 0.022, w, gold)
w = group("Clasp")
p = warmer + Z * 0.32
line(lambda t: p + Z * t * 0.167, 0.013, w, gold)
for j in (0, 0.21, 0.93):
    ring(p + Z * 0.167 * j, Z, 0.016, w, rim)
stud(p + Z * 0.168, 0.028, w, rim, 15)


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
    for j in range(7):
        stud(boot(0.871, 0.064 + j * 0.063), 0.0046, w, rim)
    for j in range(4):
        c = k.lerp(h, 0.296 + 0.204 * j) + F * 0.081
        arc(
            [
                c + X * x + Z * z
                for x, z in (
                    (-0.022, -0.018),
                    (-0.022, 0.018),
                    (0.022, 0.018),
                    (0.022, -0.018),
                    (-0.022, -0.018),
                )
            ],
            0.004,
            group(f"Shin.{s}"),
            gold,
            14,
        )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.105, 0.096, w, wool)
    u, v = axes(k - a)

    def bell(t, q):
        r = 0.106 + 0.031 * t + 0.011 * sin(13 * tau * q + 7 * t)
        return a.lerp(k, 0.073 + 0.692 * t) + r * (u * cos(q * tau) + v * sin(q * tau))

    grid(24, 42, lambda t, q: (bell(t, q), w, (t, q)), wool)
    line(lambda v: bell(0.972, v), 0.006, w, blue, 46, 5)
    cross(
        a.lerp(k, 0.313) + V((0.083 * s, -0.114, 0.019)),
        X * 0.053 + Y * 0.039 * s,
        Z * 0.061,
        w,
        silk,
    )
    w = group(f"Forearm.{s}")
    fn = sleeve(k, h, 0.109, 0.069, w, cloth)
    for j in range(6):
        line(
            lambda t: fn(0.261 + 0.107 * j + 0.028 * sin(21 * t + j), t),
            0.013,
            w,
            cloth,
            38,
            6,
        )
    ring(h, h - k, 0.083, w, blue, 0.022, 28)
    ring(h - (h - k) * 0.162, h - k, 0.076, w, leather, 0.011, 23)
    w = group(f"Hand.{s}")
    palm = h + F * 0.081
    oval(palm, X * 0.093, Y * 0.148, Z * 0.077, cloth, w, 27, 16)
    for j in range(2):
        for i in range(9):

            def quilt(t):
                a = t * pi
                z = tau * i / 9 + (1 - 2 * j) * 2 * t
                return palm + V(
                    (0.093 * cos(a), 0.149 * sin(a) * cos(z), 0.078 * sin(a) * sin(z))
                )

            line(quilt, 0.0028, w, smoke, 23, 5)
    c = h - X * 0.084 * s + F * 0.062
    oval(c, X * 0.04, Y * 0.067, Z * 0.051, cloth, w, 17, 12)
    for i in range(4):
        loop(c + X * (0.013 * i - 0.019), Y * 0.064, Z * 0.049, 0.002, w, blue, 17)
    # Rounded rectangle section with an iron cradle, corner eyes and binding wire.
    p = h + F * 0.092 + Z * 0.136

    def tile(t, q):
        a = tau * q
        z, r = profile(
            [
                (-0.062, 0.002),
                (-0.062, 0.937),
                (-0.053, 1),
                (0.053, 1),
                (0.062, 0.937),
                (0.062, 0.002),
            ],
            t,
        )
        return p + V(
            (
                0.136 * cos(a) * r / (0.02 + cos(a) ** 2) ** 0.413,
                0.091 * sin(a) * r / (0.02 + sin(a) ** 2) ** 0.413,
                z,
            )
        )

    grid(22, 41, lambda t, q: (tile(t, q), w, (q, t)), brick)
    for i in range(68):
        j = rand(0.39, 0.61)
        u = rand(0, 1)
        stud(tile(j, u), rand(0.002, 0.008), w, spark if i % 7 == 0 else light, 5)
    for z in (-0.059, -0.034):
        line(lambda t: tile(0.5, t) + Z * z, 0.008, w, soot, 43, 6)
    for l in sides:
        c = p + X * 0.134 * l
        loop(c + Z * 0.047, Y * 0.021, Z * 0.027, 0.006, w, gray, 16)
        arc([c + Z * 0.039, c - Z * 0.059, p - Z * 0.066], 0.009, w, soot, 14)
        for i in sides:
            arc(
                [
                    p + V((l * 0.064 + i * 0.047, -0.089, -0.047)),
                    p + V((l * 0.064 - i * 0.047, -0.089, 0.056)),
                    p + V((l * 0.064, -0.012, 0.071)),
                    p + V((l * 0.064 + i * 0.047, 0.089, 0.056)),
                    p + V((l * 0.064 - i * 0.047, 0.089, -0.047)),
                ],
                0.003,
                w,
                soot,
                31,
            )
w = group("Alms")
for i in range(4):
    a = i * pi / 2
    u = X * cos(a) + Z * sin(a)
    v = Y.cross(u)
    loop(glow + u * 0.026, u * 0.027, v * 0.011, 0.003, w, light, 19)
    stud(glow + 0.057 * u, 0.006, w, spark)
stud(glow, 0.013, w, spark)
mesh.finish("Two for One")


def pose(name, t, p, key, beat):
    def ask(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    run = float(name == "Move")
    fee = ask(2, 13, 16, 24)
    swap = ask(12, 24, 28, 37)
    draw = ask(21, 33, 38, 46)
    gift = ask(36, 47, 53, 68)
    heat = ask(39, 48, 48, 64)
    cool = ask(53, 67, 74, 87)
    shock = beat("Hit", 0.003, 0.177, 0.282, 0.553)
    save = beat("Hit", 0.157, 0.447, 0.599, 0.969)
    count = beat("Victory", 0.014, 0.161, 0.231, 0.402)
    dawn = beat("Victory", 0.223, 0.497, 0.637, 0.819)
    bow = beat("Victory", 0.566, 0.781, 0.872, 0.996)
    sink = beat("Yield", 0.011, 0.467)
    lay = beat("Yield", 0.342, 0.958)
    off = V(
        (
            0.022 * cos(p)
            + 0.066 * run * sin(p)
            - 0.064 * fee
            + 0.082 * swap
            + 0.083 * draw
            - 0.147 * gift
            + 0.081 * cool
            - 0.112 * shock
            + 0.081 * save
            + 0.064 * count
            - 0.061 * dawn
            + 0.078 * bow
            - 0.116 * sink
            + 0.047 * lay,
            0.017 * sin(p)
            - 0.042 * run
            - 0.058 * fee
            - 0.056 * swap
            + 0.086 * draw
            - 0.156 * gift
            + 0.071 * cool
            + 0.102 * shock
            - 0.088 * save
            - 0.069 * count
            + 0.084 * dawn
            - 0.136 * bow
            + 0.077 * sink
            - 0.158 * lay,
            -0.034
            + 0.017 * sin(p)
            - 0.064 * run
            - 0.048 * run * sin(2 * p)
            - 0.026 * fee
            - 0.071 * swap
            + 0.009 * draw
            - 0.123 * gift
            - 0.051 * cool
            - 0.083 * shock
            - 0.116 * save
            - 0.043 * count
            + 0.007 * dawn
            - 0.131 * bow
            - 0.169 * sink
            - 0.196 * lay,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.071 * sin(p)
        + 0.184 * run * cos(p)
        + 0.131 * fee
        - 0.156 * swap
        + 0.201 * draw
        - 0.274 * gift
        + 0.146 * cool
        - 0.236 * shock
        + 0.247 * save
        - 0.163 * count
        + 0.121 * dawn
        - 0.196 * bow
        + 0.264 * sink
        - 0.109 * lay
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + run * (0.246 * F * cos(phase) + 0.197 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.192 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Skirt",
        Q(Y, 0.296 * wave)
        @ Q(
            X,
            0.048
            + 0.219 * run
            + 0.053 * cos(2 * p)
            + 0.148 * gift
            - 0.179 * cool
            - 0.136 * shock
            + 0.138 * save
            - 0.119 * dawn
            + 0.119 * bow
            + 0.243 * lay,
        ),
        Z * (0.023 - 0.728 * off.z + 0.076 * run + 0.076 * sink + 0.124 * lay),
    )
    key(
        "Apron",
        Q(Y, 0.372 * wave)
        @ Q(
            X,
            -0.069
            - 0.057 * sin(p)
            - 0.119 * run
            - 0.056 * fee
            - 0.083 * swap
            - 0.164 * gift
            - 0.177 * shock
            - 0.096 * save
            - 0.121 * bow
            - 0.206 * sink
            - 0.047 * lay,
        ),
        Z
        * (
            0.016
            - 0.717 * off.z
            + 0.041 * run
            + 0.041 * gift
            + 0.071 * bow
            + 0.109 * lay
        ),
    )
    for j in range(5):
        key(
            f"Key.{j}",
            Q(
                Y,
                -0.254
                + 0.109 * sin(2 * p + j)
                + 0.841 * wave
                - 0.21 * run
                - 0.171 * shock
                - 0.181 * save
                - 0.213 * sink
                - 0.422 * lay,
            )
            @ Q(
                X,
                -0.338
                + 0.084 * sin(p + j)
                - 0.173 * run
                - 0.117 * fee
                - 0.127 * gift
                - 0.117 * shock
                - 0.151 * save
                - 0.166 * bow
                - 0.217 * sink
                - 0.286 * lay,
            ),
        )
    bend = Q(
        Z,
        -0.073
        + 0.127 * cos(p)
        + 0.286 * run * cos(p)
        + 0.241 * fee
        - 0.247 * swap
        + 0.617 * draw
        - 0.457 * gift
        + 0.221 * cool
        - 0.389 * shock
        + 0.274 * save
        + 0.303 * count
        - 0.166 * dawn
        + 0.304 * bow
        - 0.197 * lay,
    ) @ Q(
        X,
        0.071
        + 0.041 * cos(p)
        + 0.229 * run
        + 0.097 * fee
        + 0.112 * swap
        - 0.179 * draw
        + 0.173 * gift
        - 0.132 * cool
        - 0.274 * shock
        + 0.257 * save
        + 0.142 * count
        - 0.156 * dawn
        + 0.357 * bow
        + 0.147 * sink
        + 0.429 * lay,
    )
    key("Chest", bend)
    key(
        "Pan",
        Q(Y, -0.264 + 0.539 * wave)
        @ Q(
            Z,
            0.047 * sin(p)
            + 0.121 * run * cos(p)
            + 0.097 * draw
            - 0.121 * gift
            + 0.089 * save
            - 0.112 * lay,
        ),
    )
    key("Clasp", Q(Y, 0.124 * sin(2 * p) + 0.849 * wave))
    key(
        "Head",
        Q(
            Z,
            0.093
            + 0.123 * sin(p)
            - 0.231 * run * cos(p)
            - 0.503 * fee
            + 0.492 * swap
            - 0.594 * draw
            + 0.456 * gift
            - 0.376 * cool
            + 0.356 * shock
            - 0.384 * save
            - 0.491 * count
            + 0.091 * dawn
            - 0.327 * bow
            + 0.236 * lay,
        )
        @ Q(
            X,
            -0.176
            + 0.057 * cos(p)
            - 0.184 * run
            + 0.266 * fee
            + 0.173 * swap
            + 0.116 * draw
            - 0.137 * gift
            + 0.173 * cool
            + 0.179 * shock
            + 0.116 * save
            + 0.223 * count
            - 0.24 * dawn
            + 0.184 * bow
            + 0.253 * sink
            + 0.087 * lay,
        )
        @ Q(Y, 0.584 * wave),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Lock.{s}",
            Q(Y, 0.183 * s * cos(2 * p) + 0.759 * wave)
            @ Q(
                Z,
                s
                * (
                    0.129 * sin(p)
                    + 0.611 * run
                    + 0.131 * fee
                    - 0.196 * draw
                    + 0.411 * gift
                    - 0.243 * shock
                    + 0.179 * save
                    - 0.194 * dawn
                    + 0.264 * bow
                    - 0.184 * lay
                ),
            ),
        )
        key(
            f"Stole.{s}",
            Q(
                X,
                0.086
                + 0.071 * sin(p + s)
                + 0.357 * run
                + 0.19 * fee
                + 0.17 * swap
                - 0.103 * draw
                + 0.164 * gift
                - 0.076 * shock
                + 0.147 * save
                - 0.026 * dawn
                + 0.174 * bow
                + 0.186 * lay,
            )
            @ Q(Y, -0.087 * s + 0.13 * wave),
        )
        key(
            f"Fringe.{s}",
            Q(
                X,
                0.129
                + 0.146 * cos(2 * p + s)
                + 0.391 * run
                + 0.237 * fee
                - 0.148 * swap
                + 0.136 * draw
                + 0.297 * gift
                - 0.137 * cool
                + 0.183 * shock
                - 0.154 * save
                + 0.172 * count
                + 0.181 * dawn
                + 0.281 * lay,
            )
            @ Q(Y, 0.117 * sin(p + s) + 0.421 * wave),
        )
        if s < 0:
            target = h + V(
                (
                    0.017 * sin(p)
                    - 0.043 * run
                    + 0.151 * fee
                    - 0.077 * swap
                    + 0.127 * draw
                    - 0.157 * gift
                    + 0.053 * cool
                    - 0.061 * shock
                    + 0.155 * save
                    + 0.121 * count
                    - 0.207 * dawn
                    + 0.082 * bow
                    + 0.031 * sink
                    + 0.136 * lay,
                    -0.126 * run * cos(p)
                    - 0.113 * fee
                    + 0.078 * swap
                    - 0.096 * draw
                    + 0.214 * gift
                    - 0.087 * cool
                    + 0.117 * shock
                    - 0.152 * save
                    - 0.103 * count
                    - 0.061 * dawn
                    - 0.095 * bow
                    + 0.046 * sink
                    - 0.244 * lay,
                    0.026 * cos(p)
                    + 0.204 * run
                    + 0.379 * fee
                    + 0.041 * swap
                    + 0.241 * draw
                    + 0.029 * gift
                    + 0.356 * cool
                    + 0.183 * shock
                    + 0.213 * save
                    + 0.278 * count
                    + 0.463 * dawn
                    + 0.058 * bow
                    + 0.029 * sink
                    - 0.269 * lay,
                )
            )
        else:
            target = h + V(
                (
                    0.019 * cos(p)
                    + 0.046 * run
                    + 0.167 * fee
                    + 0.143 * swap
                    - 0.314 * gift
                    + 0.181 * cool
                    + 0.209 * shock
                    - 0.091 * save
                    + 0.116 * count
                    + 0.293 * dawn
                    - 0.133 * bow
                    + 0.096 * sink
                    - 0.09 * lay,
                    0.123 * run * cos(p)
                    + 0.069 * fee
                    - 0.137 * swap
                    + 0.263 * draw
                    - 0.293 * gift
                    + 0.092 * cool
                    + 0.116 * shock
                    - 0.124 * save
                    + 0.112 * count
                    - 0.043 * dawn
                    - 0.196 * bow
                    - 0.063 * sink
                    - 0.181 * lay,
                    0.033 * sin(p)
                    - 0.183 * run
                    - 0.241 * fee
                    + 0.073 * swap
                    + 0.236 * draw
                    - 0.164 * gift
                    - 0.146 * cool
                    + 0.202 * shock
                    - 0.041 * save
                    - 0.284 * count
                    + 0.183 * dawn
                    - 0.287 * bow
                    - 0.226 * sink
                    - 0.309 * lay,
                )
            )
        q = (
            Q(
                Z,
                0.361 * wave
                - 0.089 * s
                + 0.127 * run * cos(p)
                - 0.091 * fee
                + 0.142 * gift
                + 0.127 * shock
                - 0.236 * dawn * s
                + 0.148 * lay * s,
            )
            @ Q(
                X,
                0.063 * cos(p)
                + 0.132 * run * s
                + 0.147 * fee
                - 0.151 * swap
                - 0.247 * draw
                + 0.238 * gift
                - 0.134 * cool
                - 0.184 * shock
                + 0.171 * save
                + 0.132 * count
                - 0.176 * dawn
                + 0.178 * bow
                + 0.129 * lay,
            )
            @ Q(
                Y,
                0.082 * sin(p)
                + 0.106 * s * run
                + 0.171 * swap
                - 0.213 * draw
                + 0.196 * gift
                - 0.161 * cool
                + 0.263 * shock
                + 0.136 * count
                + 0.19 * s * dawn
                - 0.117 * lay,
            )
        )
        if s > 0:
            key(
                "Alms",
                Q(Y, 0.129 * sin(p) + 0.63 * wave + 3.137 * heat),
                (q.inverted() @ (V((0, -2.164, 1.195)) - target - off) - (glow - h))
                * heat,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.691 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
