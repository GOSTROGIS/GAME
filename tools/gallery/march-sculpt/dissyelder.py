"""Dissy Elder. Cold Comfort.
Blender 4.3.2 -- dissyelder.py -- dissy_elder/model.glb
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
rng = random.Random(7055)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Dissy Elder", bpy.data.armatures.new("Cold Ash"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.864))
chest = V((0, 0.004, 1.139))
head = V((0, -0.039, 1.516))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.113 * s, 0.007, 0.879))
    k = V((0.171 * s, -0.063 + 0.028 * s, 0.497))
    h = V((0.191 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.208 * s, 0.008, 1.353))
    k = V((-0.394, -0.077, 1.102)) if s < 0 else V((0.429, -0.117, 1.046))
    h = V((-0.419, -0.286, 1.361)) if s < 0 else V((0.307, -0.432, 1.018))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
joint("Skirt", V((0, 0, 0.985)), V((0, 0, 0.561)), "Root")
joint(
    "Tie", head + V((-0.109, 0.063, 0.093)), head + V((-0.169, 0.087, -0.094)), "Head"
)
joint("Shears", V((-0.176, -0.21, 0.979)), V((-0.182, -0.231, 0.719)), "Root")
for i in range(3):
    p = V((-0.093 + 0.042 * i, -0.264, 0.98))
    joint(f"Spool.{i}", p, p - Z * 0.189, "Root")
bundle = arms[1][2] + V((0.037, 0.043, 0.121))
for j in range(3):
    c = bundle + V((0.147, -0.146, 0.047 + 0.129 * j))
    joint(f"Tag.{j}", c, c - Z * 0.083, "Hand.1")
stamp = arms[-1][2] + V((0.019, -0.046, 0.158))
cross = stamp + F * 0.061
joint("Reject", cross, cross + F * 0.091, "Hand.-1")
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
            if label == "Hearth":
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
    "Hearth", (0.437, 0.196, 0.104), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Tea", (0.086, 0.027, 0.007), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Ringlet", (0.052, 0.018, 0.009), 0.037, 0.418)
ash = surface("Black hair", (0.008, 0.004, 0.002))
beard = surface("Highlights", (0.107, 0.034, 0.009), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Marigold", (0.436, 0.138, 0.009), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Kerchief", (0.271, 0.037, 0.006), 0.092, 0.608, cloth="linen")
blue = surface("Winter", (0.114, 0.129, 0.137), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Cross", (0.227, 0.007, 0.002), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Rejected", (0.938, 0.061, 0.004), 0.191, 0.349, 1.744)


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
        (-0.03, 0.062, 0.062, 0.053),
        (-0.003, 0.098, 0.106, 0.024),
        (0.052, 0.119, 0.119, 0.014),
        (0.116, 0.118, 0.142, -0.002),
        (0.19, 0.109, 0.128, -0.009),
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
        + 0.016 * g(a, 0.071, 0.028) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.034) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.021 * g(x, 0, 0.017) * g(z, 0.102, 0.049)
        + 0.024 * g(x, 0, 0.018) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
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
stains = surface("Kiln dust", (0.437, 0.196, 0.104), 0.022, 0.71)
stains.use_nodes = True
tree = stains.node_tree
n = 512
ty, tx = np.mgrid[0:n, 0:n]
z = -0.042 + 0.294 * ty / n
x = np.asarray([breadth(-0.042 + 0.294 * i / n)[0] for i in range(n)])[
    :, None
] * np.sin((tx / n - 0.5) * tau)
a = np.abs(x)
front = np.clip(2 * np.cos((tx / n - 0.5) * tau), 0, 1)
noise = np.random.default_rng(1075)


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
pigment[:, :, :3] = np.array([0.684, 0.477, 0.346])[None, None, :] * (
    1 + 0.089 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(0.577 + 0.302 * grit + 0.144 * np.sin(x * 113 + z * 19), [0.133, 0.113, 0.107])
wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.778 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.684 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(
    (0.834 + 0.078 * grit)
    * np.clip(11 * (1 - (x / 0.022) ** 2 - ((z - 0.18) / 0.019) ** 2), 0, 1),
    [0.048, 0.039, 0.034],
)
pic = bpy.data.images.new("Soot and flush", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.294 * t, (v - 0.5) * tau), face, (v, t)),
    stains,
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
        z = 0.113 + 0.0011 * width + 0.0021 * t + 0.0086 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0086
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0089, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.147 + 0.007 * sin(pi * t) - 0.016 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
                (0.068 + 0.021 * t) * s,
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
    e = head + X * 0.114 * s + Z * 0.077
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
for i in range(2):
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
        + 0.0064 * (x / 0.039) ** 2
        + 0.0026 * x / 0.039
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
    line(
        lambda t: skin_at(s * (0.054 + 0.008 * sin(4 * t)), 0.106 - 0.061 * t, 0.001),
        lambda t: 0.0011 * (1 - 0.58 * t),
        face,
        glint,
        19,
        5,
    )
    oval(
        skin_at(s * 0.048, 0.046, 0.0014),
        X * 0.0022,
        Y * 0.002,
        Z * 0.0041,
        glint,
        face,
        8,
        5,
    )
    for i in range(3):
        line(
            lambda t: skin_at(
                s * (0.066 + 0.031 * t), 0.118 + 0.009 * t - 0.006 * i, 0.00041
            ),
            lambda t: 0.00096 * sin(pi * t),
            face,
            shade,
            13,
            4,
        )
    for i in range(27):
        p = skin_at(s * rand(0.019, 0.077), rand(0.017, 0.091), 0.00046)
        stud(p, rand(0.00052, 0.00133), face, ash, 5)
    for i in range(26):
        a = s * (0.634 + 0.101 * i)
        p = skull(0.19 - 0.036 * i / 26, a)
        n = V((sin(a), -cos(a), 0))
        u = Z.cross(n)
        length = rand(0.181, 0.32)

        def curl(t):
            return (
                p
                + n * (0.021 + 0.015 * sin((21 + i % 7) * t + i) - 0.059 * exp(-t * 18))
                + u * (0.013 * cos((21 + i % 7) * t + i) + 0.011 * sin(9 * t + 2 * i))
                + Z * (0.006 * cos(24 * t + i) - t * length)
            )

        line(curl, lambda t: 0.011 * (1 - 0.936 * t**3), face, ash, 49, 8)
        line(
            lambda t: curl(t) + n * 0.01,
            lambda t: 0.0019 * (1 - 0.71 * t),
            face,
            silver,
            49,
            4,
        )


def cap(t, q):
    a = tau * q
    r = 0.147 * cos(t * pi * 0.499) + 0.009 * sin(17 * a + 11 * t) * sin(pi * t)
    return head + V(
        (
            r * sin(a) - 0.036 * t,
            0.039 - r * 1.23 * cos(a) + 0.023 * t,
            0.024
            + 0.194 * max(0, cos(a)) ** 2
            + (0.272 - 0.194 * max(0, cos(a)) ** 2) * sin(t * pi * 0.5),
        )
    )


grid(29, 63, lambda t, q: (cap(t, q), face, (q, t)), silk)
for t in (0.041, 0.227, 0.389):
    line(lambda q: cap(t, q), 0.009, face, silk, 69, 6)
w = group("Tie")
p = head + V((-0.139, 0.087, 0.089))
oval(p, X * 0.051, Y * 0.061, Z * 0.038, silk, w, 17, 9)
for i in range(2):

    def end(t, q):
        return p + V(
            (
                -0.041 * t + 0.041 * (q - 0.5) + 0.017 * sin(11 * t + i),
                0.071 * t - 0.019 * q,
                -(0.183 + 0.054 * i) * t + 0.031 * q,
            )
        )

    grid(16, 6, lambda t, q: (end(t, q), w, (q, t)), silk)
    line(lambda t: end(t, 0.17), 0.004, w, red, 18)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.019 - 0.029 * t, 1.346 + 0.249 * t)),
    lambda t: 0.104 - 0.024 * t + 0.007 * cos(14 * t),
    lambda t: mix("Chest", "Head", ease((t - 0.237) / 0.649)),
    skin,
    19,
    19,
)


def dress(t, q):
    z, x, y = profile(
        [
            (0.247, 0.481, 0.439),
            (0.587, 0.436, 0.381),
            (0.836, 0.358, 0.306),
            (0.989, 0.267, 0.224),
            (1.083, 0.298, 0.237),
            (1.246, 0.299, 0.231),
            (1.364, 0.232, 0.176),
            (1.416, 0.116, 0.124),
        ],
        t,
    )
    a = tau * q
    r = 0.02 * cos(18 * a + 6 * t) + 0.004 * sin(17 * t + 23 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.026 * cos(13 * a) * max(0, 1 - 6 * t),
        )
    )


def wear(t):
    if t < 0.42:
        return mix("Skirt", "Root", ease((t - 0.133) / 0.283))
    return mix("Root", "Chest", ease((t - 0.433) / 0.213))


grid(36, 81, lambda t, q: (dress(t, q), wear(t), (q, t)), wool)
for t in (0.011, 0.058, 0.896):
    line(lambda q: dress(t, q), 0.006, wear(t), leather if t > 0.7 else cloth, 87, 5)
for i in range(18):
    line(lambda t: dress(0.959, i / 18 + 0.027 * t), 0.004, body, leather, 9, 4)


def apron(t, q):
    v = (q - 0.5) * (0.416 - 0.314 * t**2)
    h = 0.051 + 0.73 * t
    return dress(h, v) + V(
        (0.026 * sin(v * tau), -0.034 * cos(v * tau), 0.009 * sin(q * 48))
    )


def bind(t):
    return wear(0.051 + 0.73 * t)


grid(37, 57, lambda t, q: (apron(t, q), bind(t), (q, t)), blue)
for j in range(15):
    line(lambda t: apron(t, j / 14), 0.0019, bind, cloth, 39, 4)
for j in range(16):
    line(lambda v: apron(j / 15, v), 0.0019, bind(j / 15), cloth, 42, 4)
for t, q in ((0.069, 0.204), (0.134, 0.812), (0.37, 0.649), (0.651, 0.169)):
    grid(
        8,
        6,
        lambda u, v: (
            apron(t + 0.063 * u, q + 0.091 * v) + F * 0.006,
            bind(t + 0.063 * u),
            (u, v),
        ),
        smoke,
    )
    for i in range(5):
        line(
            lambda v: apron(t + 0.014 * i, q + 0.032 * (v - 0.5)) + F * 0.009,
            0.0022,
            bind(t + 0.014 * i),
            lace,
            4,
            4,
        )
for s in sides:
    arc(
        [
            apron(0.973, 0.5 + 0.47 * s),
            V((0.167 * s, -0.183, 1.359)),
            V((0.173 * s, 0.021, 1.418)),
            V((0.149 * s, 0.214, 1.199)),
            V((0.173 * s, 0.204, 0.989)),
        ],
        0.016,
        body,
        leather,
        29,
        7,
    )
for i in range(4):
    line(
        lambda q: dress(0.417 + 0.023 * i + 0.014 * sin(13 * q + i), q)
        + V((0.018 * sin(tau * q), -0.018 * cos(tau * q), 0)),
        0.022,
        hip,
        blue,
        69,
        6,
    )


def belt(t, q):
    return V(
        (
            0.327 * sin(tau * q),
            -0.281 * cos(tau * q),
            0.937 + 0.061 * t - 0.017 * sin(tau * q),
        )
    )


grid(6, 39, lambda t, v: (belt(t, v), hip, (t, v)), leather)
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
p = V((-0.241, 0.178, 0.988))
oval(p, X * 0.076, Y * 0.079, Z * 0.059, blue, hip, 18, 9)
for i in range(2):

    def bow(t, q):
        return p + V(
            (
                -0.128 * sin(t * pi) - 0.047 * t,
                0.141 * sin(t * pi + i),
                0.046 * (q - 0.5) - 0.272 * t,
            )
        )

    grid(18, 7, lambda t, v: (bow(t, v), hip, (t, v)), blue)
    for v in (0, 1):
        line(lambda t: bow(t, v), 0.0027, hip, lace, 18, 4)
w = group("Shears")
p = V((-0.172, -0.271, 0.899))
for s in sides:
    loop(p + X * 0.029 * s, X * 0.032, Z * 0.051, 0.007, w, gray, 18)
    line(
        lambda t: p + X * s * (0.024 - 0.044 * t) - Z * (0.045 + 0.182 * t),
        lambda t: 0.012 * (1 - t),
        w,
        gray,
        11,
        7,
    )
stud(p + F * 0.013 - Z * 0.109, 0.015, w, gold, 12)
arc(
    [p + Z * 0.033, p + Z * 0.079 + Y * 0.014, p + Z * 0.086 + Y * 0.067],
    0.014,
    w,
    leather,
)
for i, m in enumerate((red, blue, lace)):
    w = group(f"Spool.{i}")
    c = V((-0.093 + 0.046 * i, -0.331, 0.774 + 0.056 * (i % 2 == 0)))
    line(lambda t: c.lerp(V((-0.061, -0.286, 0.984)), t), 0.0039, w, lace, 9)
    line(lambda t: c + Z * 0.041 * (2 * t - 1), 0.031, w, m, 7, 13)
    for s in sides:
        line(lambda t: c + Z * s * (0.036 + 0.013 * t), 0.036, w, wood, 4, 13)
    for j in range(5):
        ring(c + Z * (0.013 * j - 0.026), Z, 0.031, w, m, 0.0037, 14)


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
    sleeve(a, k, 0.119, 0.081, w, wool)
    for i in range(5):
        ring(a.lerp(k, 0.121 + 0.189 * i), k - a, 0.119 - 0.009 * i, w, wool, 0.021, 17)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.088, 0.047, w, skin)
    for i in range(3):
        ring(
            k.lerp(h, 0.017 + 0.081 * i), h - k, 0.102 - 0.005 * i, w, cloth, 0.017, 19
        )
    sleeve(k.lerp(h, 0.411), h, 0.086, 0.063, w, leather)
    u, v = axes(h - k)
    for j in range(6):

        def lace_at(t):
            a = tau * (0.12 + 0.08 * (j % 2) + 0.091 * t)
            return k.lerp(h, 0.43 + 0.077 * (j + t)) + (0.093 - 0.004 * j) * (
                u * sin(a) + v * cos(a)
            )

        line(lace_at, 0.0036, w, cloth, 7, 4)
    w = group(f"Hand.{s}")
    oval(h, X * 0.071, Y * 0.051, Z * 0.073, leather, w, 18, 10)
    for i in range(4):
        c = h + Z * (0.028 * i - 0.044)
        if s < 0:
            pts = [
                c - X * 0.021,
                c - X * 0.034 + F * 0.039,
                c + F * 0.084,
                c + X * 0.041 + F * 0.077,
                c + X * 0.059 + F * 0.037,
            ]
        else:
            pts = [
                c + F * 0.016,
                c + F * 0.097,
                c - X * 0.038 + F * 0.148,
                c - X * 0.107 + F * 0.127 + Z * 0.017,
            ]
        arc(pts, lambda t: 0.017 - 0.005 * t, w, skin, 12, 7)
        stud(pts[1], 0.017, w, shade)
        stud(pts[-1], 0.012, w, skin, 11)
        if s > 0:
            oval(pts[-1] + F * 0.01, X * 0.009, Y * 0.0027, Z * 0.007, cloth, w, 8, 5)
        if s < 0:
            oval(pts[3] + F * 0.011, X * 0.009, Y * 0.0027, Z * 0.007, cloth, w, 8, 5)
    arc(
        [
            h - Z * 0.037,
            h + X * 0.067 + F * 0.027,
            h + X * 0.037 + F * 0.063 + Z * 0.079,
        ],
        0.019,
        w,
        skin,
    )


def panel(c, x, y, z, w, m):
    grid(
        3,
        4,
        lambda t, v: (
            c
            + X * x * (1 if v == 0 or v > 0.5 else -1)
            + Y * y * (1 if v >= 0.5 and v < 1 else -1)
            + Z * z * (2 * t - 1),
            w,
            (t, v),
        ),
        m,
        True,
    )
    for s in sides:
        grid(
            2,
            2,
            lambda t, v: (
                c + X * x * (2 * v - 1) + Y * y * (2 * t - 1) + Z * z * s,
                w,
                (t, v),
            ),
            m,
            s < 0,
        )


w = group("Hand.-1")
line(lambda t: stamp + Z * (0.026 - 0.264 * t), 0.022, w, wood, 9, 13)
for i in range(3):
    ring(stamp - Z * (0.067 + 0.073 * i), Z, 0.024, w, iron, 0.004, 16)
panel(stamp, 0.058, 0.051, 0.059, w, gray)
for s in sides:
    for j in sides:
        stud(stamp + F * 0.051 + X * 0.046 * s + Z * 0.047 * j, 0.004, w, gold)
    line(
        lambda t: stamp + F * 0.054 + (X + Z * s) * 0.087 * (t - 0.5),
        0.009,
        w,
        iron,
        8,
        5,
    )
    line(
        lambda t: cross + (X + Z * s) * 0.089 * (t - 0.5),
        0.005,
        group("Reject"),
        light,
        9,
        6,
    )
w = group("Hand.1")
for j, m in enumerate((blue, smoke, wool)):
    p = bundle + Z * 0.129 * j

    def rolled(t, q):
        def soft(x):
            return (1 if x >= 0 else -1) * abs(x) ** 0.362

        a = tau * q
        r = 0.23 + 0.021 * sin(5 * t + 2 * j) + 0.009 * sin(19 * t)
        return p + V(
            (
                (2 * t - 1) * r,
                0.143 * soft(cos(a)),
                0.064 * soft(sin(a)) - 0.014 * sin(pi * t) + 0.008 * cos(4 * a + 9 * t),
            )
        )

    grid(23, 37, lambda t, q: (rolled(t, q), w, (t, q)), m)
    for i in (0, 1):
        grid(
            8,
            29,
            lambda t, q: (rolled(i, q).lerp(p + X * 0.204 * (2 * i - 1), t), w, (t, q)),
            m,
            i == 0,
        )
        line(lambda q: rolled(i, q), 0.008, w, m, 41, 6)
        for u in (0.053, 0.964):
            line(lambda q: rolled(u, q), 0.0032, w, cloth, 33)
        line(
            lambda q: rolled(i, 0.49 * q + 0.02).lerp(rolled(i, 0.55 + 0.43 * q), 0.51),
            0.008,
            w,
            gray,
            19,
            5,
        )
    for i in range(8):
        for s in sides:
            line(
                lambda t: rolled(0.031 + 0.116 * i + 0.057 * t, 0.454 + 0.067 * t * s),
                0.0029,
                w,
                lace,
                9,
                4,
            )
    b = group(f"Tag.{j}")
    c = p + F * 0.156 + X * 0.147 - Z * 0.004
    panel(c, 0.038, 0.004, 0.041, b, lace)
    for s in sides:
        line(
            lambda t: c + F * 0.006 + (X + Z * s) * 0.047 * (t - 0.5),
            0.0036,
            b,
            red,
            7,
            5,
        )
    stud(c + F * 0.006 + Z * 0.034, 0.004, b, iron)
    arc(
        [c + Z * 0.037, c + Z * 0.076 + Y * 0.011, p + Z * 0.063 + X * 0.136],
        0.0037,
        w,
        cloth,
        9,
        4,
    )
arc(
    [
        bundle + F * 0.131 - Z * 0.059,
        bundle + F * 0.152 + Z * 0.079,
        bundle + F * 0.156 + Z * 0.262,
        bundle + F * 0.134 + Z * 0.333,
        bundle + Z * 0.327,
        bundle + Y * 0.129 + Z * 0.327,
        bundle + Y * 0.156,
        bundle + Y * 0.127 - Z * 0.057,
    ],
    0.009,
    w,
    cloth,
    49,
    6,
)
for s in sides:
    loop(bundle + Z * 0.344 + X * 0.047 * s, X * 0.053, Z * 0.026, 0.006, w, cloth, 14)
mesh.finish("Cold Comfort")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    tally = cue(2, 12, 17, 27)
    test = cue(9, 21, 26, 34)
    raise_ = cue(22, 33, 37, 46)
    strike = cue(34, 46, 51, 63)
    mark = cue(38, 48, 48, 62)
    release = cue(47, 62, 69, 86)
    hit = beat("Hit", 0.013, 0.157, 0.243, 0.546)
    hug = beat("Hit", 0.164, 0.413, 0.673, 0.947)
    offer = beat("Victory", 0.027, 0.213, 0.334, 0.521)
    hide = beat("Victory", 0.228, 0.431, 0.589, 0.782)
    sign = beat("Victory", 0.516, 0.723, 0.814, 0.976)
    drop = beat("Yield", 0.014, 0.478)
    cry = beat("Yield", 0.329, 0.957)
    off = V(
        (
            0.019 * sin(p)
            + 0.047 * walk * cos(p)
            + 0.046 * tally
            + 0.071 * test
            - 0.116 * raise_
            + 0.091 * strike
            - 0.07 * release
            + 0.124 * hit
            - 0.089 * hug
            + 0.062 * offer
            - 0.058 * hide
            + 0.091 * sign
            + 0.134 * drop,
            0.016 * cos(p)
            - 0.029 * tally
            - 0.047 * test
            + 0.068 * raise_
            - 0.137 * strike
            + 0.054 * release
            + 0.118 * hit
            - 0.081 * hug
            - 0.087 * offer
            + 0.048 * hide
            - 0.087 * sign
            + 0.114 * cry,
            -0.036
            - 0.016 * cos(p)
            - 0.061 * walk
            - 0.036 * walk * cos(2 * p)
            - 0.023 * tally
            - 0.064 * test
            + 0.011 * raise_
            - 0.113 * strike
            - 0.044 * release
            - 0.089 * hit
            - 0.133 * hug
            - 0.041 * offer
            - 0.031 * hide
            - 0.129 * sign
            - 0.129 * drop
            - 0.133 * cry,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.076 * sin(2 * p)
        + 0.161 * walk * cos(p)
        - 0.127 * tally
        + 0.207 * test
        - 0.237 * raise_
        + 0.269 * strike
        - 0.19 * release
        + 0.207 * hit
        - 0.227 * hug
        + 0.146 * offer
        - 0.223 * hide
        + 0.198 * sign
        - 0.214 * cry
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.174 * F * cos(phase) + 0.142 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.213 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Skirt",
        Q(Y, 0.286 * wave)
        @ Q(
            X,
            -0.029
            + 0.073 * walk * cos(p)
            - 0.093 * test
            - 0.106 * strike
            - 0.093 * hit
            - 0.084 * hug
            - 0.134 * cry,
        ),
        Z
        * (
            0.014
            - 0.829 * off.z
            + 0.046 * walk
            + 0.039 * strike
            + 0.046 * hug
            + 0.084 * drop
        ),
    )
    key(
        "Tie",
        Q(Y, 0.157 * sin(2 * p) + 0.643 * wave)
        @ Q(
            X,
            0.097 * sin(p)
            + 0.16 * walk
            - 0.099 * tally
            + 0.131 * raise_
            - 0.229 * strike
            + 0.211 * hit
            - 0.156 * hug
            + 0.197 * hide
            + 0.127 * cry,
        ),
    )
    key(
        "Shears",
        Q(Y, -0.207 + 0.649 * wave)
        @ Q(
            X,
            -0.242
            + 0.086 * sin(p)
            - 0.147 * walk
            - 0.181 * test
            - 0.136 * strike
            - 0.194 * hit
            - 0.138 * hug
            - 0.144 * sign
            - 0.254 * cry,
        ),
    )
    for j in range(3):
        key(
            f"Spool.{j}",
            Q(Y, 0.11 * sin(2 * p + 0.5 * j) + 0.873 * wave)
            @ Q(
                X,
                -0.123
                + 0.051 * cos(p + j)
                - 0.194 * walk
                - 0.167 * test
                - 0.241 * strike
                - 0.134 * hit
                - 0.124 * hug
                - 0.192 * sign
                - 0.254 * drop,
            ),
        )
    bend = Q(
        Z,
        0.071 * cos(p)
        - 0.127 * walk * cos(p)
        + 0.171 * tally
        + 0.387 * test
        - 0.337 * raise_
        + 0.361 * strike
        - 0.223 * release
        - 0.386 * hit
        + 0.227 * hug
        - 0.236 * offer
        + 0.357 * hide
        - 0.228 * sign
        + 0.241 * cry,
    ) @ Q(
        X,
        0.046
        + 0.021 * sin(p)
        + 0.083 * walk
        + 0.067 * tally
        + 0.123 * test
        - 0.197 * raise_
        + 0.243 * strike
        - 0.139 * release
        - 0.241 * hit
        + 0.326 * hug
        + 0.173 * offer
        - 0.183 * hide
        + 0.279 * sign
        + 0.414 * cry,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            -0.061
            + 0.122 * sin(p)
            + 0.136 * walk * cos(p)
            + 0.364 * tally
            - 0.034 * test
            + 0.477 * raise_
            - 0.371 * strike
            + 0.319 * release
            + 0.417 * hit
            + 0.136 * hug
            + 0.191 * offer
            - 0.467 * hide
            + 0.311 * sign
            - 0.217 * cry,
        )
        @ Q(
            X,
            -0.181
            + 0.054 * cos(p)
            - 0.086 * walk
            + 0.264 * tally
            + 0.257 * test
            - 0.133 * raise_
            - 0.113 * strike
            + 0.199 * release
            + 0.183 * hit
            + 0.194 * hug
            + 0.187 * offer
            - 0.114 * hide
            + 0.132 * sign
            + 0.231 * cry,
        )
        @ Q(Y, -0.057 + 0.528 * wave),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.023 * cos(p)
                    - 0.041 * walk
                    + 0.097 * tally
                    + 0.393 * test
                    - 0.094 * raise_
                    + 0.193 * strike
                    - 0.069 * release
                    - 0.089 * hit
                    + 0.293 * hug
                    - 0.047 * offer
                    - 0.093 * hide
                    + 0.263 * sign
                    + 0.017 * cry,
                    0.116 * walk * cos(p)
                    + 0.038 * tally
                    - 0.273 * test
                    + 0.107 * raise_
                    - 0.301 * strike
                    - 0.023 * release
                    + 0.077 * hit
                    - 0.249 * hug
                    + 0.101 * offer
                    + 0.214 * hide
                    - 0.246 * sign
                    + 0.096 * cry,
                    0.031 * sin(p)
                    - 0.213 * walk
                    + 0.029 * tally
                    - 0.126 * test
                    + 0.226 * raise_
                    - 0.207 * strike
                    + 0.066 * release
                    + 0.127 * hit
                    - 0.103 * hug
                    - 0.173 * offer
                    - 0.227 * hide
                    - 0.237 * sign
                    - 0.394 * cry,
                )
            )
            q = (
                Q(
                    Z,
                    0.12 * cos(p)
                    + 0.446 * wave
                    + 0.737 * test
                    - 0.137 * raise_
                    + 0.17 * strike
                    + 0.231 * hit
                    + 0.461 * hug
                    - 0.433 * hide
                    + 0.371 * sign,
                )
                @ Q(
                    X,
                    0.164 * sin(p)
                    + 0.591 * walk
                    + 0.149 * tally
                    + 0.516 * test
                    - 0.336 * raise_
                    + 0.811 * strike
                    - 0.079 * release
                    - 0.411 * hit
                    + 0.473 * hug
                    + 0.483 * offer
                    - 0.383 * hide
                    + 0.791 * sign
                    + 0.747 * cry,
                )
                @ Q(
                    Y,
                    0.084 * cos(p)
                    + 0.117 * tally
                    + 0.742 * test
                    - 0.394 * raise_
                    + 0.381 * strike
                    + 0.116 * release
                    - 0.313 * hit
                    + 0.983 * hug
                    - 0.344 * offer
                    - 0.347 * hide
                    + 0.489 * sign
                    - 0.964 * cry,
                )
            )
            key(
                "Reject",
                Q(Y, 0.159 * sin(p) + 0.58 * wave + 1.614 * mark),
                (q.inverted() @ (V((0, -1.986, 1.224)) - target - off) - (cross - h))
                * mark,
            )
        else:
            target = h + V(
                (
                    0.017 * sin(p)
                    + 0.034 * walk
                    - 0.019 * tally
                    + 0.093 * test
                    + 0.026 * raise_
                    + 0.123 * strike
                    - 0.024 * release
                    + 0.087 * hit
                    - 0.087 * hug
                    - 0.047 * offer
                    + 0.063 * hide
                    + 0.049 * sign
                    - 0.116 * cry,
                    -0.052 * walk * cos(p)
                    - 0.067 * tally
                    - 0.043 * test
                    - 0.047 * raise_
                    + 0.082 * strike
                    - 0.029 * release
                    + 0.061 * hit
                    - 0.089 * hug
                    - 0.143 * offer
                    + 0.073 * hide
                    - 0.064 * sign
                    - 0.067 * cry,
                    0.013 * cos(p)
                    + 0.043 * walk
                    + 0.14 * tally
                    + 0.037 * test
                    + 0.077 * raise_
                    + 0.029 * strike
                    + 0.107 * release
                    + 0.111 * hit
                    + 0.045 * hug
                    + 0.046 * offer
                    + 0.139 * hide
                    - 0.089 * sign
                    + 0.056 * cry,
                )
            )
            q = (
                Q(Z, 0.371 * wave)
                @ Q(
                    Y,
                    0.042 * sin(p)
                    + 0.073 * walk
                    + 0.064 * tally
                    + 0.043 * test
                    - 0.087 * raise_
                    + 0.093 * strike
                    - 0.087 * release
                    + 0.167 * hit
                    - 0.147 * hug
                    + 0.081 * offer
                    - 0.136 * hide
                    + 0.127 * sign
                    - 0.216 * cry,
                )
                @ Q(
                    X,
                    0.046 * cos(p)
                    + 0.073 * walk
                    - 0.071 * tally
                    + 0.076 * test
                    - 0.097 * raise_
                    - 0.126 * strike
                    + 0.071 * release
                    - 0.093 * hit
                    + 0.12 * hug
                    + 0.1 * offer
                    - 0.077 * hide
                    + 0.166 * sign
                    + 0.117 * cry,
                )
            )
            for j in range(3):
                key(
                    f"Tag.{j}",
                    Q(Y, 0.097 * sin(2 * p + j) + 0.634 * wave)
                    @ Q(
                        X,
                        0.097
                        + 0.056 * cos(p + j)
                        + 0.176 * walk
                        + 0.093 * tally
                        + 0.257 * test
                        + 0.219 * strike
                        + 0.231 * hit
                        + 0.127 * offer
                        + 0.163 * cry,
                    ),
                )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.562 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
