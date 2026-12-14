"""Rinna Cowl. Rain Clerk.
Blender 4.3.2 -- rinnacowl.py -- rinna_cowl/model.glb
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
rng = random.Random(7342)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Rinna Cowl", bpy.data.armatures.new("Gate"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.079, 1.709))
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
    a = V((0.214 * s, 0.003, 1.521))
    k = V((0.404 * s, -0.023, 1.237))
    h = V((-0.489, -0.296, 1.512)) if s < 0 else V((0.196, -0.441, 1.218))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = k.lerp(h, 0.527)
    joint(f"Train.{s}", p, p - Z * 0.574, f"Forearm.{s}")
    p = head + X * 0.177 * s + F * 0.197 - Z * 0.008
    joint(f"Vial.{s}", p, p - Z * 0.197, "Head")
    p = V((0.161 * s, 0.174, 1.551))
    joint(f"Shawl.{s}", p, p - Z * 0.836, "Chest")
    p = V((-0.204 + 0.039 * s, -0.219 - 0.024 * s, 0.973))
    joint(f"Record.{s}", p, p - Z * 0.303, "Root")
joint("Skirt", V((0, 0, 1.046)), V((0, 0, 0.521)), "Root")
joint("Strap", V((0.051, -0.217, 1.076)), V((0.051, -0.217, 0.584)), "Root")
book = arms[1][2] + V((0.061, 0.083, 0.132))
joint("Marker", book - Z * 0.187, book - Z * 0.358, "Hand.1")
drop = arms[-1][2] + V((-0.009, -0.121, 0.169))
joint("Voice", drop, drop + Z * 0.079, "Hand.-1")
for j in range(4):
    p = arms[-1][2] + F * 0.094 + X * (0.031 * j - 0.046)
    joint(f"Finger.{j}", p, p + F * 0.11, "Hand.-1")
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


skin = mesh.front = surface("Cameo", (0.129, 0.054, 0.032), 0.022, 0.613, cloth="linen")
shade = surface("Charcoal", (0.033, 0.009, 0.005))
rose = surface("Blush", (0.172, 0.046, 0.039))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Sepia", (0.092, 0.037, 0.016), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Jet", (0.017, 0.009, 0.011), 0.037, 0.418)
ash = surface("Kohl", (0.004, 0.003, 0.004))
beard = surface("Satin", (0.047, 0.031, 0.032), 0.086, 0.531)
gold = surface("Gutter", (0.431, 0.122, 0.041), 0.759, 0.326)
rim = surface("Penny", (0.681, 0.281, 0.124), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Indigo", (0.024, 0.015, 0.066), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Raincloud", (0.063, 0.067, 0.126), 0.092, 0.608, cloth="linen")
blue = surface("Kidskin", (0.211, 0.264, 0.362), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Ledger", (0.158, 0.014, 0.009), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Laughter", (0.737, 0.891, 0.946), 0.191, 0.349, 1.744)
plum = surface("Plum", (0.076, 0.009, 0.039), 0.071, 0.594, cloth="linen")
glass = surface("Tarn", (0.086, 0.168, 0.237), 0.584, 0.163)
wet = surface("Drops", (0.347, 0.421, 0.479), 0.293, 0.213, 0.249)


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
        (-0.03, 0.054, 0.054, 0.049),
        (-0.003, 0.088, 0.102, 0.021),
        (0.052, 0.099, 0.118, 0.005),
        (0.116, 0.112, 0.13, -0.002),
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
        + 0.017 * g(x, 0, 0.021) * g(z, 0.102, 0.049)
        + 0.024 * g(x, 0, 0.024) * g(z, 0.076, 0.013)
        + 0.023 * g(a, 0.026, 0.017) * g(z, 0.068, 0.009)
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
pigment[:, :, :3] = np.array([0.397, 0.258, 0.198])[None, None, :] * (
    1 + 0.066 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.274 + 0.093 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.519, 0.251, 0.189],
)
wash(
    0.283 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.521, 0.291, 0.246],
)
pic = bpy.data.images.new("Cold rain", width=n, height=n)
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
    c = skin_at(s * 0.023, 0.063, 0.0008)
    oval(c, X * 0.008, Y * 0.0024, Z * 0.0027, crease, face, 12, 7)

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0036 * t + 0.0091 * v * width**0.77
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
        t = 0.512 - 0.092 * s + cos(tau * u) * r * v / 0.046
        y = 0.034 + sin(tau * u) * r * v / 0.0091
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0109, 0.00093), (black, 0.0051, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.14 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.149 - 0.009 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
    for i in range(1):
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
    x = (t - 0.5) * 0.091
    return skin_at(
        x,
        0.024
        + 0.00083 * cos(9 * t)
        - 0.0041 * (x / 0.039) ** 2
        + 0.0018 * x / 0.039
        + 0.001 * sin(7 * t),
        0.0031,
    )


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0079 * j,
        lambda t: (0.0043 if j == 0 else 0.0067) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
for s in sides:
    for i in range(14):
        t = (i + 0.5) / 15
        p = skin_at(
            s * (0.019 + 0.046 * t), 0.113 + 0.0036 * t + 0.0096 * sin(t * pi), 0.009
        )
        arc(
            [p, p + F * 0.004 + Z * 0.002, p + X * 0.004 * s + F * 0.008 + Z * 0.006],
            lambda t: 0.00089 * (1 - t),
            face,
            black,
            6,
            4,
        )
# A broken thread of rain clings to the cheek.
for j in range(16):
    p = skin_at(0.053 + 0.003 * cos(j * 0.31), 0.105 - 0.0061 * j, 0.0012)
    oval(
        p,
        X * 0.00112,
        Y * 0.00144,
        Z * (0.0013 + 0.0014 * abs(cos(5 * j))),
        wet,
        face,
        8,
        4,
    )
    if j in (2, 9, 14):
        stud(p + F * 0.001, 0.00086, face, light)
oval(head + Y * 0.037 + Z * 0.128, X * 0.122, Y * 0.116, Z * 0.137, ash, face, 33, 19)
for s in sides:
    for j in range(9):
        for d in range(3):

            def braid(t):
                a = 33 * t + tau * d / 3
                return head + V(
                    (
                        s * (0.128 * sin(t * 2.46) + 0.003 * cos(a)),
                        0.023 - 0.137 * cos(t * 2.46) - 0.006 * sin(a),
                        0.183 + 0.009 * j - 0.121 * t + 0.004 * cos(a),
                    )
                )

            line(braid, 0.0058, face, ash if j % 2 else silver, 33, 5)
            if j % 3 == 0:
                line(lambda t: braid(t) + F * 0.0047, 0.0013, face, beard, 32, 4)


# Copper channel and embossed lilies, made in local arc coordinates.
def arch(t, u, v):
    a = pi * (t - 0.5)
    r = 0.216 + 0.043 * u
    return (
        head
        + X * r * sin(a)
        + Z * (0.113 + r * cos(a))
        + F * (0.066 + 0.097 * v - 0.033 * cos(a) + 0.011 * u * u)
    )


grid(69, 18, lambda t, v: (arch(t, 2 * v - 1, 1), face, (t, v)), gold)
for sign in sides:
    grid(69, 11, lambda t, v: (arch(t, sign, v), face, (t, v)), gold)
    line(lambda t: arch(t, sign, 1), 0.008, face, rim, 56, 6)
    line(lambda t: arch(t, sign, 0), 0.008, face, gold, 56, 6)
for j in range(15):
    t = (j + 0.5) / 15
    c = arch(t, -0.339, 1.093)
    a = pi * (t - 0.5)
    u = X * cos(a) - Z * sin(a)
    v = Z * cos(a) + X * sin(a)
    for k in (-1, 0, 1):
        l = v * (0.049 - 0.019 * abs(k)) + u * 0.023 * k
        arc(
            [c, c + l * 0.5 - u * 0.0065, c + l, c + l * 0.5 + u * 0.0065, c],
            0.0027,
            face,
            rim,
            14,
            5,
        )
    stud(c, 0.006, face, gold)
for s in sides:
    p = head + X * 0.177 * s + F * 0.197 - Z * 0.008
    for j in range(11):
        u = j / 10
        q = arch(0.5 + 0.5 * s, 2 * u - 1, 1)
        arc(
            [
                q,
                q - Z * 0.061,
                q - X * s * (0.017 + 0.029 * u) - Z * (0.076 + 0.039 * u),
                p - X * s * 0.021 + Z * 0.021,
                p - X * s * 0.021 - Z * 0.009,
                p,
            ],
            0.007,
            face,
            rim if j in (0, 10) else gold,
            22,
            6,
        )
    loop(p, X * 0.016, Z * 0.019, 0.005, face, gold)
    w = group(f"Vial.{s}")
    for j in range(3):
        loop(
            p - Z * (0.013 + 0.018 * j),
            X * 0.009 if j % 2 else Y * 0.009,
            Z * 0.014,
            0.003,
            w,
            gold,
            12,
            5,
        )

    def bottle(t, q):
        z, r = profile(
            [
                (0.052, 0.019),
                (0.068, 0.014),
                (0.082, 0.015),
                (0.117, 0.038),
                (0.144, 0.041),
                (0.171, 0.031),
                (0.183, 0.017),
                (0.187, 0.003),
            ],
            t,
        )
        return p + V((r * sin(tau * q), r * cos(tau * q), -z))

    grid(23, 28, lambda t, q: (bottle(t, q), w, (q, t)), glass)
    for t in (0.003, 0.449, 0.878):
        line(lambda q: bottle(t, q), 0.004, w, rim if t != 0.449 else wet, 19, 6)
    line(lambda t: bottle(0.409 + 0.232 * t, 0.418), 0.0027, w, wet)
    stud(bottle(0.629, 0.463), 0.004, w, glint)
oval(head + Y * 0.079 + Z * 0.103, X * 0.173, Y * 0.148, Z * 0.215, wool, face, 29, 16)


# A lining sewn into the channel keeps the crown attached behind the braid.
def lining(t, q):
    a = pi * (q - 0.5)
    r = 0.193 + 0.008 * sin(48 * q + 6 * t) - 0.038 * t + 0.006 * cos(9 * t)
    return (
        head
        + X * r * sin(a)
        + Z * (0.112 + r * cos(a) - 0.014 * t)
        + Y * (-0.092 + 0.239 * t + 0.033 * cos(a))
    )


grid(33, 79, lambda t, q: (lining(t, q), face, (q, t)), wool)
for i in range(17):
    line(lambda t: lining(t, i / 16), 0.0039, face, silk, 18, 6)
oval(head + Z * 0.194 + Y * 0.037, X * 0.141, Y * 0.136, Z * 0.092, ash, face, 34, 19)


def lining_back(t, q):
    c = head + Y * 0.219 + Z * 0.098
    return lining(1, q).lerp(c, t) + Y * 0.039 * sin(t * pi)


grid(17, 47, lambda t, q: (lining_back(t, q), face, (q, t)), wool)
for s in sides:

    def veil(t, q):
        p = lining(q, 0.5 + 0.5 * s)
        end = (
            head
            + Z * (-0.094 + 0.027 * sin(q * 17))
            + Y * (-0.043 + 0.282 * q)
            + X * s * (0.161 + 0.027 * sin(q * 5) + 0.009 * sin(23 * q))
        )
        return p.lerp(end, t) + X * s * 0.011 * sin(11 * t + 21 * q) * t

    grid(23, 29, lambda t, q: (veil(t, q), face, (q, t)), wool)
    for i in range(8):
        line(lambda t: veil(t, i / 7), 0.004, face, silk)
    grid(
        17,
        8,
        lambda t, q: (
            veil(t, 0).lerp(
                head + Z * 0.113 + X * s * 0.114 - Z * 0.187 * t + F * 0.044, q
            ),
            face,
            (q, t),
        ),
        wool,
    )
    grid(
        17,
        8,
        lambda t, q: (
            veil(t, 1).lerp(head + Y * 0.219 + Z * (0.098 - 0.191 * t), q),
            face,
            (q, t),
        ),
        wool,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.029 - 0.057 * t, 1.438 + 0.317 * t)),
    lambda t: 0.086 - 0.014 * t,
    lambda t: mix("Chest", "Head", ease((t - 0.361) / 0.493)),
    skin,
    23,
    21,
)


def gown(t, q):
    z, x, y = profile(
        [
            (0.169, 0.448, 0.473),
            (0.531, 0.401, 0.392),
            (0.918, 0.292, 0.291),
            (1.069, 0.226, 0.191),
            (1.199, 0.231, 0.198),
            (1.381, 0.249, 0.209),
            (1.523, 0.219, 0.174),
            (1.594, 0.123, 0.118),
        ],
        t,
    )
    a = tau * q
    r = 0.027 * cos(19 * a + 6 * t) + 0.006 * sin(21 * t + 23 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) + 0.041 * max(0, 1 - 2 * t),
            z + 0.039 * (cos(8 * a) + cos(a)) * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    if t < 0.42:
        return mix("Skirt", "Root", ease((t - 0.123) / 0.276))
    return mix("Root", "Chest", ease((t - 0.437) / 0.283))


grid(39, 108, lambda t, q: (gown(t, q), wear(t), (q, t)), wool)
for j in range(19):
    line(lambda t: gown(t, (j - 0.953 * t) / 19), 0.0038, wear, silk, 34, 4)
line(lambda t: gown(0.009, t), 0.007, wear(0.009), silk, 109, 5)


def mantle(t, q):
    a = tau * q
    z, x, y = profile(
        [
            (1.404, 0.303, 0.269),
            (1.493, 0.327, 0.236),
            (1.568, 0.243, 0.211),
            (1.604, 0.137, 0.139),
            (1.653, 0.128, 0.123),
            (1.673, 0.147, 0.136),
        ],
        t,
    )
    r = 0.011 * cos(29 * a + 3 * t)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a) - 0.044 * t,
            z + 0.033 * (1 - t) * cos(9 * a),
        )
    )


grid(28, 137, lambda t, q: (mantle(t, q), body, (q, t)), silk)
for j in range(29):
    line(lambda t: mantle(t, (j - 0.477 * t) / 29), 0.0044, body, wool, 21, 5)
for i in range(136):
    t = rand(0.056, 0.798)
    stud(mantle(t, rand(0, 1)), rand(0.001, 0.0036), body, wet, 5)
line(lambda t: mantle(0.993, t), 0.0037, body, blue, 117, 5)
for s in sides:
    w = group(f"Shawl.{s}")

    def shawl(t, q):
        a = (q - 0.264) * 2.06
        return V(
            (
                s * (0.182 + 0.22 * t + 0.017 * cos(57 * q + t)) * sin(a),
                (0.192 + 0.311 * t + 0.022 * sin(5 * t + 41 * q)) * cos(a),
                1.599 - 1.349 * t + 0.038 * t * cos(19 * q),
            )
        )

    grid(31, 41, lambda t, q: (shawl(t, q), w, (q, t)), silk)
    for q in (0, 0.987):
        line(lambda t: shawl(t, q), 0.008, w, plum, 26, 6)


def pages(c, u, v, w):
    for s in sides:

        def page(t, q):
            return (
                c + s * u * t + v * (2 * q - 1) + F * (0.216 * u.length * sin(t * pi))
            )

        grid(9, 5, lambda t, q: (page(t, q), w, (t, q)), gold, s < 0)
        for i in range(3):
            line(lambda t: page(t, 0.276 + 0.219 * i), 0.0017, w, rim, 7, 4)


def chain(t):
    a = (t - 0.5) * 2.01
    return V((0.327 * sin(a), -0.307 * cos(a), 1.424 + 0.108 * a * a))


for i in range(39):
    p = chain(i / 39)
    d = chain((i + 1) / 39) - p
    loop(
        p + d * 0.497,
        d * 0.694,
        Z * 0.009 if i % 2 else Y * 0.011,
        0.0029,
        body,
        gold,
        12,
        4,
    )
for i in range(5):
    p = chain(0.143 + i * 0.178)
    loop(p - Z * 0.013, X * 0.008, Z * 0.017, 0.003, body, gold, 12, 5)
    pages(p - Z * 0.056, X * 0.031, Z * 0.029, body)


def belt(t, q):
    return V(
        (
            0.264 * sin(q * tau),
            -0.238 * cos(q * tau),
            1.014 + 0.061 * t - 0.017 * sin(q * tau),
        )
    )


grid(6, 47, lambda t, v: (belt(t, v), hip, (t, v)), leather)
for j in range(27):
    stud(belt(0.55, j / 27), 0.006, hip, gray)
c = belt(0.5, 0.036)
arc(
    [
        c + X * x + Z * z
        for x, z in (
            (-0.041, -0.036),
            (-0.041, 0.036),
            (0.041, 0.036),
            (0.041, -0.036),
            (-0.041, -0.036),
        )
    ],
    0.005,
    hip,
    gold,
    26,
)
grid(
    17,
    6,
    lambda t, q: (
        V((0.051 + 0.054 * (q - 0.5), -0.249 - 0.178 * t, 1.076 - 0.481 * t)),
        group("Strap"),
        (q, t),
    ),
    leather,
)
arc(
    [c, c - X * 0.134 + F * 0.028 - Z * 0.061, V((-0.212, -0.239, 0.921))],
    0.021,
    hip,
    leather,
)
for s in sides:
    w = group(f"Record.{s}")
    p = V((-0.204 + 0.039 * s, -0.219 - 0.024 * s, 0.973))
    length = 0.294 - 0.061 * s
    line(lambda t: p - Z * t * length, 0.039, w, cloth, 14, 19)
    for j in range(3):
        ring(p - Z * length * (0.077 + 0.422 * j), Z, 0.042, w, gold, 0.006)
    line(
        lambda t: p
        - Z * length
        + t * 0.042 * (X * cos(t * tau * 3) + Y * sin(t * tau * 3)),
        0.004,
        w,
        lace,
        49,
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
                (0.221, 0.053, 0.051, 0.048),
                (0.281, 0.032, 0.049, 0.046),
                (0.319, 0.001, 0.039, 0.001),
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
            + ahead * (0.112 + 0.19 * cos(v * tau))
            + right * 0.082 * sin(v * tau)
            - Z * 0.159
        )

    grid(5, 31, lambda t, v: (sole(v) + Z * 0.022 * t, w, (v, t)), wood)
    oval(
        h + ahead * 0.112 - Z * 0.15,
        ahead * 0.19,
        right * 0.082,
        Z * 0.015,
        soot,
        w,
        29,
        8,
    )
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.124, 0.108, w, wool)
    u, v = axes(k - a)

    def puff(t, q):
        a0 = q * tau
        r = 0.129 + 0.017 * sin(15 * a0 + 12 * t) + 0.014 * cos(28 * t + 4 * a0)
        return a.lerp(k, 0.086 + 0.974 * t) + r * (u * cos(a0) + v * sin(a0))

    grid(29, 57, lambda t, q: (puff(t, q), w, (q, t)), silk)
    for j in range(3):
        line(lambda q: puff(0.149 + 0.36 * j, q), 0.006, w, wool, 61, 5)
    for i in range(73):
        stud(puff(rand(0, 1), rand(0, 1)), rand(0.0011, 0.0031), w, wet, 6)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.085, 0.053, w, blue)
    for j in range(8):
        ring(k.lerp(h, 0.493 + 0.062 * j), h - k, 0.075 - 0.002 * j, w, blue, 0.009, 19)
    w = group(f"Train.{s}")
    p = k.lerp(h, 0.527)

    def bell(t, q):
        a0 = tau * q
        r = 0.126 + 0.031 * sin(9 * a0 + 7 * t) + 0.043 * sin(pi * t)
        return p + V(
            (
                (r + 0.051 * t) * sin(a0),
                r * cos(a0) + 0.241 * t,
                0.087 - (0.674 + 0.093 * sin(4 * a0)) * t,
            )
        )

    grid(32, 53, lambda t, q: (bell(t, q), w, (q, t)), silk)
    grid(9, 53, lambda t, q: (p.lerp(bell(0, q), t), w, (q, t)), silk)
    line(lambda t: bell(0, t), 0.008, w, wool, 58, 6)

    def lining(t, q):
        a0 = (q - 0.5) * 0.391
        return bell(t, 0.5 + a0) + V(
            (0.043 * sin(-a0 * tau), -0.022 * cos(a0 * tau), -0.013)
        )

    grid(26, 26, lambda t, q: (lining(t, q), w, (q, t)), plum)
    line(lambda t: lining(t, 0.014), 0.004, w, red, 21, 5)
    line(lambda q: bell(0.991, q), 0.006, w, wool, 58, 5)
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h + F * 0.051, X * 0.062, Y * 0.079, Z * 0.043, blue, w, 24, 13)
        arc(
            [
                h + X * 0.041,
                h + X * 0.081 + F * 0.061 + Z * 0.043,
                h + X * 0.068 + F * 0.116 + Z * 0.083,
            ],
            0.017,
            w,
            blue,
        )
        for j in range(4):
            c = h + F * 0.094 + X * (0.031 * j - 0.046)
            w = group(f"Finger.{j}")
            last = c + F * (0.087 + 0.024 * sin(j)) + Z * (0.061 + 0.026 * sin(j))
            arc(
                [c, c + F * 0.049 + Z * 0.009, last - F * 0.021 - Z * 0.039, last],
                lambda t: 0.016 - 0.005 * t,
                w,
                blue,
                17,
                8,
            )
            stud(last, 0.011, w, blue, 11)
            for i in range(3):
                ring(
                    c + F * (0.031 + 0.007 * i) + Z * 0.009,
                    F + Z * 0.281,
                    0.014,
                    w,
                    silk,
                    0.0016,
                    12,
                )
    else:
        oval(h, X * 0.079, Y * 0.049, Z * 0.077, blue, w, 21, 13)
        for j in range(4):
            c = h + Z * (0.031 * j - 0.047)
            pts = [
                c + X * 0.018,
                c - X * 0.046 + F * 0.036,
                c - X * 0.098 + F * 0.019,
                c - X * 0.105 + Y * 0.059,
            ]
            arc(pts, lambda t: 0.018 - 0.005 * t, w, blue, 17, 8)
            stud(pts[-1], 0.013, w, blue)
            for i in range(3):
                ring(pts[1] + X * (0.007 * i - 0.009), X, 0.016, w, silk, 0.0014, 12)
        arc(
            [h + X * 0.061, h + X * 0.009 + Z * 0.079, h - X * 0.053 + Z * 0.086],
            0.021,
            w,
            blue,
        )


def binding(c, x, y, z, w, m):
    for u, v, d in (
        (X * x, Y * y, Z * z),
        (Y * y, Z * z, X * x),
        (Z * z, X * x, Y * y),
    ):
        for s in sides:
            grid(
                5,
                5,
                lambda t, q: (c + u * (2 * t - 1) + v * (2 * q - 1) + d * s, w, (q, t)),
                m,
                s < 0,
            )


w = group("Hand.1")
binding(book, 0.121, 0.049, 0.207, w, cloth)
for s in sides:
    binding(book + Y * 0.054 * s, 0.134, 0.009, 0.218, w, red)
    for k in sides:
        binding(
            book + Y * 0.064 * s + X * 0.116 * k + Z * 0.192,
            0.018,
            0.004,
            0.021,
            w,
            gold,
        )
line(lambda t: book - X * 0.128 + Z * 0.437 * (t - 0.5), 0.066, w, red, 13, 17)
for j in range(4):
    ring(book - X * 0.128 + Z * (0.121 * j - 0.18), Z, 0.069, w, gold, 0.009)
pages(book + F * 0.067 + Z * 0.049, X * 0.066, Z * 0.049, w)
for i in range(24):
    a = i * tau / 24
    stud(
        book + F * 0.066 + Z * (0.047 + 0.093 * cos(a)) + X * 0.087 * sin(a),
        0.0048,
        w,
        rim,
    )
w = group("Marker")
grid(
    11,
    6,
    lambda t, q: (
        book
        + X * (q - 0.5) * 0.036
        - Z * (0.191 + 0.243 * t)
        + F * (0.02 + 0.014 * cos(11 * t)),
        w,
        (t, q),
    ),
    gold,
)
w = group("Voice")


def rain(t, q):
    z, r = profile(
        [
            (-0.031, 0.002),
            (-0.027, 0.019),
            (-0.009, 0.024),
            (0.001, 0.021),
            (0.026, 0.011),
            (0.063, 0.002),
        ],
        t,
    )
    return drop + V((r * sin(tau * q), r * cos(tau * q), z))


grid(19, 23, lambda t, q: (rain(t, q), w, (q, t)), glass)
line(lambda t: rain(0.147 + 0.629 * t, 0.619), 0.0024, w, light, 16, 5)
loop(drop - Z * 0.016, X * 0.024, Y * 0.024, 0.002, w, rim, 21)
stud(drop - Z * 0.019 + F * 0.019, 0.006, w, light)
mesh.finish("Rain Clerk")


def pose(name, t, p, key, beat):
    def call(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    gait = float(name == "Move")
    catch = call(2, 12, 16, 26)
    hear = call(11, 23, 27, 36)
    know = call(23, 34, 37, 45)
    cast = call(34, 46, 53, 66)
    fling = call(39, 48, 48, 61)
    empty = call(51, 64, 72, 86)
    recoil = beat("Hit", 0.013, 0.136, 0.239, 0.492)
    close = beat("Hit", 0.174, 0.374, 0.621, 0.946)
    lift = beat("Victory", 0.013, 0.196, 0.274, 0.426)
    listen = beat("Victory", 0.267, 0.437, 0.581, 0.746)
    trace = beat("Victory", 0.489, 0.761, 0.854, 0.993)
    sink = beat("Yield", 0.017, 0.477)
    mourn = beat("Yield", 0.312, 0.967)
    off = V(
        (
            0.018 * sin(p)
            + 0.047 * gait * cos(p)
            - 0.056 * catch
            - 0.067 * hear
            + 0.113 * know
            + 0.141 * cast
            - 0.084 * empty
            + 0.132 * recoil
            - 0.107 * close
            - 0.041 * lift
            - 0.076 * listen
            + 0.073 * trace
            - 0.112 * sink
            + 0.046 * mourn,
            0.013 * cos(p)
            - 0.021 * gait
            - 0.057 * catch
            - 0.073 * hear
            + 0.079 * know
            - 0.159 * cast
            + 0.034 * empty
            + 0.107 * recoil
            - 0.087 * close
            - 0.059 * lift
            - 0.097 * listen
            - 0.078 * trace
            + 0.091 * sink
            - 0.136 * mourn,
            -0.029
            + 0.016 * sin(p)
            - 0.057 * gait
            - 0.031 * gait * cos(2 * p)
            - 0.033 * catch
            - 0.056 * hear
            + 0.009 * know
            - 0.117 * cast
            - 0.067 * empty
            - 0.078 * recoil
            - 0.136 * close
            + 0.011 * lift
            - 0.061 * listen
            - 0.082 * trace
            - 0.147 * sink
            - 0.156 * mourn,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.079 * sin(p)
        + 0.137 * gait * cos(p)
        - 0.121 * catch
        - 0.147 * hear
        + 0.241 * know
        + 0.261 * cast
        - 0.221 * empty
        + 0.279 * recoil
        - 0.233 * close
        - 0.146 * lift
        - 0.193 * listen
        + 0.117 * trace
        - 0.227 * sink
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + gait * (0.171 * F * cos(phase) + 0.151 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.193 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Skirt",
        Q(Y, 0.18 * wave)
        @ Q(
            X,
            0.033 * sin(2 * p)
            + 0.067 * gait
            - 0.057 * hear
            + 0.074 * cast
            - 0.083 * recoil
            + 0.054 * close
            + 0.127 * mourn,
        ),
        Z * (0.021 - 0.784 * off.z + 0.067 * gait + 0.079 * sink + 0.093 * mourn),
    )
    key(
        "Strap",
        Q(Y, 0.066 * sin(p) + 0.571 * wave)
        @ Q(
            X,
            -0.149
            + 0.061 * cos(p)
            - 0.147 * gait
            - 0.129 * hear
            - 0.183 * cast
            - 0.173 * recoil
            - 0.127 * close
            - 0.119 * trace
            - 0.347 * sink
            - 0.386 * mourn,
        ),
    )
    key(
        "Marker",
        Q(Y, 0.079 * sin(p) + 0.79 * wave)
        @ Q(
            X,
            0.063 * cos(p)
            - 0.194 * gait
            - 0.153 * catch
            - 0.186 * hear
            + 0.107 * know
            - 0.253 * cast
            + 0.174 * recoil
            - 0.266 * close
            + 0.124 * lift
            - 0.183 * trace
            - 0.241 * mourn,
        ),
    )
    bend = Q(
        Z,
        -0.156
        + 0.117 * cos(p)
        + 0.174 * gait * cos(p)
        - 0.216 * catch
        - 0.274 * hear
        - 0.151 * know
        + 0.571 * cast
        - 0.224 * empty
        + 0.471 * recoil
        - 0.227 * close
        - 0.169 * lift
        - 0.236 * listen
        + 0.327 * trace
        + 0.193 * mourn,
    ) @ Q(
        X,
        0.037
        + 0.027 * sin(p)
        + 0.113 * gait
        + 0.092 * catch
        + 0.176 * hear
        - 0.168 * know
        + 0.211 * cast
        - 0.149 * empty
        - 0.217 * recoil
        + 0.263 * close
        - 0.117 * lift
        + 0.184 * listen
        + 0.149 * trace
        + 0.131 * sink
        + 0.241 * mourn,
    )
    key("Chest", bend)
    nod = (
        Q(
            Z,
            -0.322
            + 0.193 * sin(p)
            + 0.327 * gait
            + 0.041 * catch
            + 0.173 * hear
            + 0.447 * know
            - 0.079 * cast
            + 0.276 * empty
            + 0.184 * recoil
            + 0.346 * close
            + 0.081 * lift
            + 0.171 * listen
            + 0.173 * trace
            + 0.083 * mourn,
        )
        @ Q(
            X,
            -0.091
            + 0.047 * cos(p)
            - 0.106 * gait
            + 0.136 * catch
            - 0.206 * hear
            - 0.158 * know
            - 0.153 * cast
            + 0.221 * empty
            + 0.161 * recoil
            + 0.193 * close
            - 0.263 * lift
            - 0.174 * listen
            + 0.161 * trace
            + 0.184 * sink
            + 0.041 * mourn,
        )
        @ Q(Y, 0.057 + 0.496 * wave + 0.263 * hear + 0.207 * listen)
    )
    key("Head", nod)
    for s, (a, k, h) in arms.items():
        key(
            f"Vial.{s}",
            (bend @ nod).inverted()
            @ Q(Y, 0.086 * sin(2 * p + s) + 0.649 * wave)
            @ Q(
                X,
                -0.193
                + 0.072 * cos(p + s)
                - 0.104 * gait
                - 0.127 * hear
                - 0.271 * cast
                + 0.109 * recoil
                - 0.161 * close
                - 0.091 * listen
                - 0.184 * mourn,
            ),
        )
        key(
            f"Shawl.{s}",
            bend.inverted()
            @ Q(Y, 0.234 * wave - 0.071 * s)
            @ Q(
                X,
                0.147
                + 0.066 * sin(p + s)
                + 0.177 * gait
                + 0.123 * hear
                - 0.083 * know
                + 0.211 * cast
                - 0.118 * recoil
                + 0.157 * close
                + 0.119 * listen
                + 0.113 * trace
                + 0.203 * mourn,
            ),
            bend.inverted() @ (Z * (-0.407 * off.z + 0.097 * sink + 0.117 * mourn)),
        )
        key(
            f"Record.{s}",
            Q(Y, 0.133 + 0.097 * cos(p + s) + 0.613 * wave)
            @ Q(
                X,
                -0.346
                + 0.067 * sin(p + s)
                - 0.097 * gait
                - 0.146 * hear
                - 0.149 * cast
                - 0.179 * recoil
                - 0.179 * close
                - 0.166 * trace
                - 0.26 * sink
                - 0.314 * mourn,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.029 * cos(p)
                    - 0.043 * gait
                    + 0.109 * catch
                    + 0.147 * hear
                    - 0.041 * know
                    + 0.439 * cast
                    - 0.093 * empty
                    + 0.101 * recoil
                    + 0.343 * close
                    + 0.036 * lift
                    + 0.121 * listen
                    + 0.449 * trace
                    + 0.061 * sink
                    + 0.214 * mourn,
                    0.107 * gait * cos(p)
                    - 0.143 * catch
                    + 0.119 * hear
                    + 0.163 * know
                    - 0.371 * cast
                    + 0.133 * empty
                    - 0.119 * recoil
                    - 0.139 * close
                    - 0.153 * lift
                    + 0.146 * listen
                    - 0.23 * trace
                    + 0.041 * sink
                    - 0.154 * mourn,
                    0.036 * sin(p)
                    - 0.286 * gait
                    - 0.153 * catch
                    + 0.129 * hear
                    + 0.174 * know
                    - 0.224 * cast
                    - 0.33 * empty
                    + 0.136 * recoil
                    - 0.149 * close
                    + 0.224 * lift
                    + 0.108 * listen
                    - 0.233 * trace
                    - 0.379 * sink
                    + 0.157 * mourn,
                )
            )
            q = (
                Q(
                    Z,
                    -0.113
                    + 0.073 * cos(p)
                    + 0.197 * gait
                    + 0.26 * catch
                    + 0.636 * hear
                    - 0.216 * know
                    + 0.161 * cast
                    - 0.193 * empty
                    + 0.266 * recoil
                    + 0.721 * close
                    + 0.118 * lift
                    + 0.796 * listen
                    + 0.719 * trace
                    - 0.197 * mourn,
                )
                @ Q(
                    X,
                    -0.172
                    + 0.064 * sin(p)
                    + 0.263 * gait
                    + 0.119 * catch
                    - 0.127 * hear
                    - 0.287 * know
                    + 0.471 * cast
                    + 0.546 * empty
                    - 0.474 * recoil
                    + 0.336 * close
                    - 0.347 * lift
                    - 0.231 * listen
                    + 0.394 * trace
                    + 0.591 * sink
                    + 0.211 * mourn,
                )
                @ Q(Y, 0.559 * wave - 0.127 * hear + 0.647 * close + 0.467 * trace)
            )
            for j in range(4):
                key(
                    f"Finger.{j}",
                    Q(
                        X,
                        0.104 * sin(2 * p + j)
                        + 0.104 * gait
                        + 0.217 * catch
                        - 0.389 * hear
                        - 0.204 * know
                        + 0.224 * cast
                        - 0.277 * empty
                        - 0.456 * recoil
                        - 0.224 * close
                        + 0.126 * lift
                        - 0.498 * listen
                        + 0.174 * trace
                        - 0.396 * mourn,
                    )
                    @ Q(
                        Z,
                        (j - 1.5)
                        * (0.096 + 0.031 * sin(p) + 0.091 * cast + 0.067 * recoil),
                    ),
                )
            key(
                "Voice",
                Q(Y, 0.19 * wave) @ Q(X, 0.119 * sin(p) + 1.467 * fling),
                (q.inverted() @ (V((0, -2.174, 1.227)) - target - off) - (drop - h))
                * fling
                + q.inverted()
                @ (
                    Z
                    * (1 - fling)
                    * (
                        0.023 * sin(2 * p)
                        + 0.113 * catch
                        - 0.074 * hear
                        + 0.133 * know
                        + 0.087 * lift
                        - 0.059 * listen
                    )
                ),
            )
        else:
            target = h + V(
                (
                    0.017 * sin(p)
                    + 0.064 * gait
                    - 0.044 * catch
                    + 0.137 * hear
                    + 0.068 * know
                    + 0.191 * cast
                    - 0.103 * empty
                    + 0.153 * recoil
                    - 0.081 * close
                    + 0.093 * lift
                    + 0.076 * listen
                    - 0.081 * trace
                    + 0.134 * sink
                    - 0.062 * mourn,
                    -0.067 * gait * cos(p)
                    - 0.051 * catch
                    - 0.027 * hear
                    + 0.113 * know
                    + 0.041 * cast
                    - 0.057 * empty
                    + 0.156 * recoil
                    - 0.127 * close
                    + 0.067 * lift
                    - 0.041 * listen
                    - 0.117 * trace
                    - 0.083 * sink
                    - 0.129 * mourn,
                    0.016 * cos(p)
                    - 0.041 * gait
                    + 0.091 * catch
                    - 0.133 * hear
                    + 0.113 * know
                    - 0.043 * cast
                    + 0.097 * empty
                    + 0.143 * recoil
                    + 0.021 * close
                    + 0.07 * lift
                    - 0.107 * listen
                    - 0.098 * trace
                    - 0.127 * sink
                    + 0.096 * mourn,
                )
            )
            target += V((0.079 + 0.049 * close + 0.026 * recoil, -0.038, -0.024))
            q = (
                Q(
                    Z,
                    0.526 * wave
                    + 0.086 * gait
                    + 0.119 * cast
                    - 0.141 * empty
                    + 0.197 * recoil
                    - 0.156 * close
                    + 0.183 * lift
                    - 0.133 * listen
                    + 0.184 * trace
                    - 0.164 * mourn,
                )
                @ Q(
                    X,
                    0.107
                    + 0.052 * sin(p)
                    - 0.17 * know
                    + 0.143 * cast
                    - 0.137 * recoil
                    + 0.114 * close
                    - 0.161 * lift
                    + 0.19 * listen
                    + 0.297 * trace
                    + 0.166 * mourn,
                )
                @ Q(
                    Y,
                    0.239
                    + 0.467 * wave
                    + 0.276 * hear
                    - 0.134 * know
                    + 0.193 * cast
                    + 0.193 * recoil
                    - 0.176 * close
                    + 0.154 * listen
                    - 0.206 * trace,
                )
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.679 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        key(
            f"Train.{s}",
            lo.inverted()
            @ Q(Y, 0.424 * wave - 0.126 * s)
            @ Q(
                X,
                0.087 * sin(p + s)
                + 0.179 * gait
                + 0.19 * catch
                - 0.137 * hear
                + 0.257 * cast
                - 0.16 * recoil
                + 0.146 * close
                + 0.129 * listen
                + 0.173 * trace
                + 0.276 * mourn,
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
