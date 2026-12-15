"""Cale Pinner. Pilgrim Last.
Blender 4.3.2 -- calepinner.py -- cale_pinner/model.glb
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
rng = random.Random(8052)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Cale Pinner", bpy.data.armatures.new("Hospice"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.864))
chest = V((0, 0.004, 1.139))
head = V((0, -0.039, 1.539))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.127 * s, 0.007, 0.879))
    k = V((0.171 * s, -0.063 + 0.028 * s, 0.497))
    h = V((0.191 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.231 * s, 0.008, 1.353))
    k = V((-0.416, -0.141, 1.161)) if s < 0 else V((0.429, -0.117, 1.046))
    h = V((-0.362, -0.441, 1.372)) if s < 0 else V((0.287, -0.408, 1.213))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
joint("Tunic", V((0, 0, 0.985)), V((0, 0, 0.561)), "Root")
joint(
    "Bonnet",
    head + V((-0.109, 0.063, 0.093)),
    head + V((-0.169, 0.087, -0.094)),
    "Head",
)
knot = V((0.047, -0.287, 0.981))
for j in range(4):
    joint(f"Last.{j}", knot, knot - Z * 0.166, "Root")
heel = arms[-1][2] + F * 0.157 + X * 0.027 - Z * 0.033
joint("Plan", heel, heel + Z * 0.08, "Hand.-1")
reel = arms[1][2] + F * 0.067 - X * 0.041
joint("Reel", reel, reel + Z * 0.097, "Hand.1")
joint("Thread", reel - Z * 0.051, reel - Z * 0.143, "Hand.1")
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
silver = surface("Ringlet", (0.156, 0.052, 0.009), 0.037, 0.418)
ash = surface("Umber wool", (0.043, 0.011, 0.002))
beard = surface("Highlights", (0.276, 0.126, 0.039), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Blanket", (0.431, 0.328, 0.199), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Kerchief", (0.484, 0.362, 0.203), 0.092, 0.608, cloth="linen")
blue = surface("Kip", (0.116, 0.022, 0.008), 0.079, 0.663, cloth="linen")
smoke = surface("Hops", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Indigo", (0.017, 0.027, 0.064), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Lantern route", (0.944, 0.43, 0.063), 0.191, 0.349, 1.393)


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
        (0.052, 0.127, 0.129, 0.014),
        (0.116, 0.124, 0.147, -0.002),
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
        + 0.019 * g(a, 0.071, 0.028) * g(z, 0.046, 0.033)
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
stains = surface("Scissor scar", (0.437, 0.196, 0.104), 0.022, 0.71)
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
noise = np.random.default_rng(8052)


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


wash(
    0.271 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.49 + 0.127 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.904, 0.341, 0.314],
)
wash(
    0.49 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.784, 0.301, 0.261],
)
wash(
    0.633
    * np.exp(
        -(((x + 0.007 - 0.153 * (z - 0.034)) / 0.0025) ** 2) - ((z - 0.05) / 0.016) ** 2
    ),
    [1.0, 0.737, 0.503],
)
wash(0.31 * np.clip((0.036 - z) * 27, 0, 1), [0.173, 0.082, 0.021])
pic = bpy.data.images.new("Rose and sand", width=n, height=n)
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
        z = 0.113 + 0.0011 * width + 0.0021 * t + 0.0069 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0069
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
    e = head + X * 0.12 * s + Z * 0.077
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
    x = (t - 0.5) * 0.096
    return skin_at(
        x,
        0.023 + 0.0011 * cos(9 * t) + 0.012 * (x / 0.039) ** 2 + 0.0025 * x / 0.039,
        0.0031,
    )


for j, m in ((1, rose), (-1, rose), (0, crease)):

    def cleft(t):
        return g(t, 0.427, 0.044)

    line(
        lambda t: mouth(t) + Z * (0.0039 * j + max(j, 0) * 0.0063 * cleft(t)),
        lambda t: (0.0018 if j == 0 else 0.0043)
        * sin(t * pi) ** 0.6
        * (1 - 0.79 * max(j, 0) * cleft(t)),
        face,
        m,
        56,
        8,
    )
for s in sides:
    line(
        lambda t: skin_at(
            -0.007 + 0.003 * t + s * (0.004 - 0.003 * t), 0.03 + 0.031 * t, 0.0017
        ),
        lambda t: 0.00134 * (1 - 0.65 * t),
        face,
        skin if s > 0 else rose,
        15,
        5,
    )
    line(
        lambda t: skin_at(s * (0.031 + 0.021 * t), 0.062 - 0.026 * t, 0.00061),
        lambda t: 0.00131 * sin(t * pi),
        face,
        shade,
        15,
        4,
    )
    for i in range(77):
        x = s * rand(0.003, 0.089)
        z = rand(-0.017, 0.011 + 0.31 * abs(x))
        line(
            lambda t: skin_at(x + s * 0.0031 * t, z - 0.005 * t, 0.00071),
            lambda t: 0.00076 * (1 - 0.71 * t),
            face,
            rng.choice([ash, beard, silver]),
            4,
            4,
        )
    for i in range(24):
        a = s * (0.851 + 0.101 * i)
        rimz = 0.064 + 0.122 * max(0, cos(a)) ** 2
        p = head + V((0.124 * sin(a), 0.021 - 0.145 * cos(a), rimz + 0.036))
        n = V((sin(a), -cos(a), 0))
        u = Z.cross(n)
        length = rand(0.095, 0.145) + 0.017 * abs(sin(a))

        def curl(t):
            z = 0.009 * cos(17 * t + i) - t * length
            spread = ease((-z - 0.032) / 0.049)
            return (
                p
                + n * (-0.006 + spread * (0.042 + 0.014 * sin((17 + i % 6) * t + i)))
                + spread
                * u
                * (0.009 * cos((17 + i % 6) * t + i) + 0.008 * sin(9 * t + 2 * i))
                + Z * z
            )

        line(
            curl,
            lambda t: 0.011 * (1 - 0.977 * t**3),
            face,
            silver if i % 5 else ash,
            37,
            8,
        )
        line(
            lambda t: curl(t) + n * 0.01 * (1 - 0.977 * t**3),
            lambda t: 0.0021 * (1 - 0.92 * t),
            face,
            beard,
            37,
            4,
        )


def cap(t, q):
    a = tau * q
    r = 0.163 * cos(t * pi * 0.499) + 0.014 * sin(16 * a + 6 * t) * sin(pi * t)
    return head + V(
        (
            r * sin(a) - 0.042 * t,
            0.021 - r * 1.17 * cos(a) + 0.073 * t,
            0.064
            + 0.122 * max(0, cos(a)) ** 2
            + (0.248 - 0.122 * max(0, cos(a)) ** 2) * sin(t * pi * 0.5)
            + 0.04 * t,
        )
    )


grid(27, 62, lambda t, q: (cap(t, q), face, (q, t)), silk)
for t in (0.021, 0.157):
    line(lambda q: cap(t, q), 0.011, face, cloth, 68, 6)
w = group("Bonnet")
p = head + V((-0.126, 0.121, 0.133))
oval(p, X * 0.051, Y * 0.061, Z * 0.044, silk, w, 17, 9)
for i in range(2):

    def end(t, q):
        return p + V(
            (
                -0.02 * t + 0.063 * (q - 0.5) + 0.015 * sin(11 * t + i),
                0.107 * t - 0.023 * q,
                -(0.133 + 0.057 * i) * t + 0.031 * q,
            )
        )

    grid(16, 6, lambda t, v: (end(t, v), w, (v, t)), silk)
    line(lambda t: end(t, 0.17), 0.004, w, cloth, 18)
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
            (0.419, 0.399, 0.362),
            (0.643, 0.383, 0.341),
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
        return mix("Tunic", "Root", ease((t - 0.133) / 0.283))
    return mix("Root", "Chest", ease((t - 0.433) / 0.213))


grid(36, 81, lambda t, q: (dress(t, q), wear(t), (q, t)), wool)
for t in (0.011, 0.058, 0.896):
    line(lambda q: dress(t, q), 0.006, wear(t), leather if t > 0.7 else cloth, 87, 5)
for i in range(18):
    line(lambda t: dress(0.959, i / 18 + 0.027 * t), 0.004, body, leather, 9, 4)


def apron(t, q):
    v = (q - 0.5) * (0.387 - 0.249 * t**2)
    h = 0.037 + 0.78 * t
    return dress(h, v) + V(
        (0.026 * sin(v * tau), -0.034 * cos(v * tau), 0.009 * sin(q * 48))
    )


def bind(t):
    return wear(0.037 + 0.78 * t)


grid(37, 57, lambda t, q: (apron(t, q), bind(t), (q, t)), blue)
for v in (0.017, 0.983):
    line(lambda t: apron(t, v), 0.0039, bind, wood, 46)
for i in range(23):
    stud(apron(0.017, 0.043 + 0.041 * i), 0.005, bind(0.017), gold)
for i in range(14):
    for q in (0.047, 0.953):
        stud(apron(0.069 + 0.047 * i, q), 0.0047, bind(0.069 + 0.047 * i), gold)


def pocket(t, q):
    return (
        apron(0.347 + 0.209 * t, 0.256 + 0.163 * q)
        + F * (0.006 + 0.039 * t * sin(q * pi))
        + 0.017 * Z * (q - 0.5)
    )


grid(16, 12, lambda t, v: (pocket(t, v), hip, (v, t)), leather)
for q in (0, 1):
    line(lambda t: pocket(t, q), 0.0046, hip, wood)
line(lambda q: pocket(1, q), 0.0046, hip, wood)
for i in range(3):
    c = pocket(0.957, 0.211 + 0.303 * i) + Y * 0.011
    line(
        lambda t: c + Z * 0.114 * t + X * (i - 1) * t * 0.023,
        lambda t: 0.008 + 0.009 * sin(pi * t),
        hip,
        gray if i == 1 else wood,
    )
    ring(c + Z * 0.031, Z, 0.014, hip, rim, 0.004)


def belt(q):
    a = tau * q
    return V(
        (
            (0.304 + 0.016 * sin(a)) * sin(a),
            -(0.252 + 0.034 * max(0, cos(a))) * cos(a),
            0.981 - 0.021 * sin(a),
        )
    )


def facing(q, t):
    a = tau * q
    return belt(q) - V((sin(a), -cos(a), 0)) * 0.081 * t


for s in sides:
    grid(
        8, 77, lambda t, q: (facing(q, t) + Z * 0.024 * s, hip, (q, t)), leather, s < 0
    )
line(belt, 0.033, hip, leather, 73, 8)
for i in range(27):
    stud(
        belt(i / 27) + V((0.029 * sin(tau * i / 27), -0.029 * cos(tau * i / 27), 0)),
        0.0052,
        hip,
        iron,
    )
loop(knot + F * 0.031, X * 0.046, Z * 0.041, 0.008, hip, gold)
for j in range(4):
    w = group(f"Last.{j}")
    d = V((0.084 * (j - 1.5), -0.116, -0.196 - 0.049 * (j % 2)))
    p = knot + d
    for s in sides:
        line(lambda t: knot.lerp(p, t) + s * 0.016 * t * X, 0.0039, w, lace, 6)
    m = [cloth, blue, wood, smoke][j]
    oval(p - Z * 0.051 + F * 0.017, X * 0.037, Y * 0.048, Z * 0.068, m, w, 18, 11)
    oval(p - Z * 0.069 + F * 0.062, X * 0.042, Y * 0.061, Z * 0.039, m, w, 19, 11)
    oval(p - Z * 0.103 + F * 0.037, X * 0.047, Y * 0.091, Z * 0.011, soot, w, 19, 9)
    loop(p - Z * 0.014, X * 0.029, Y * 0.034, 0.005, w, leather)
    for i in range(3):
        line(
            lambda t: p
            - Z * (0.023 + 0.012 * i)
            + F * (0.043 + 0.013 * i)
            + X * (t - 0.5) * 0.041,
            0.0031,
            w,
            cloth,
            5,
        )


def mantle(t, q):
    a = tau * q
    return V(
        (
            (0.129 + 0.237 * t + 0.011 * sin(a * 21)) * sin(a),
            -(0.133 + 0.167 * t + 0.009 * cos(a * 17)) * cos(a),
            1.513 - 0.219 * t + 0.019 * cos(17 * a) * t + 0.077 * t * sin(a) ** 2,
        )
    )


grid(24, 69, lambda t, q: (mantle(t, q), body, (q, t)), wool)
for i in (0, 1):
    line(lambda q: mantle(i, q), 0.009, body, lace, 87)
for j in range(3):
    line(lambda q: mantle(0.084 + 0.047 * j, q), 0.02, body, silk, 61, 8)
oval(mantle(0.413, 0), X * 0.043, Y * 0.027, Z * 0.046, gold, body, 18, 11)
oval(mantle(0.413, 0) + F * 0.019, X * 0.031, Y * 0.019, Z * 0.034, iron, body, 18, 11)
for s in sides:

    def badge(x, y):
        return mantle(x, s * (0.113 + y)) + 0.011 * V((s, -1, 0))

    for fn in (
        lambda t: badge(0.323 + 0.453 * t, 0),
        lambda t: badge(0.504, (t - 0.5) * 0.063),
    ):
        line(fn, 0.007, body, gold)
        for t in (0, 0.5, 1):
            stud(fn(t), 0.012, body, rim)

    def tether(t):
        a = 0.5 + s * (0.143 * t - 0.086)
        h = 0.875 - 0.447 * t
        r = V((sin(tau * a), -cos(tau * a), 0))
        return dress(h, a) + r * (0.014 + 0.022 * g(t, 0.601, 0.115) * (s > 0))

    def anchored(t):
        return wear(0.875 - 0.447 * t)

    line(tether, 0.022, anchored, blue, 67, 9)
    for u in sides:
        line(
            lambda t: tether(t) + Y * 0.017 + X * 0.011 * u,
            0.0022,
            anchored,
            leather,
            64,
            5,
        )
    for j in range(4):
        stud(
            tether(0.687 + 0.079 * j) + Y * 0.022,
            0.005,
            anchored(0.687 + 0.079 * j),
            gold,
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
    sleeve(a, k, 0.113, 0.109, w, wool)
    for i in range(4):
        ring(
            a.lerp(k, 0.366 + 0.176 * i),
            k - a,
            0.113 + 0.004 * i,
            w,
            cloth if i == 3 else wool,
            0.021,
            17,
        )
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.088, 0.047, w, skin)
    sleeve(k, k.lerp(h, 0.753), 0.129, 0.086, w, wool)
    for i in range(3):
        ring(
            k.lerp(h, 0.563 + 0.079 * i),
            h - k,
            0.11 - 0.006 * i,
            w,
            cloth if i == 1 else wool,
            0.021,
            19,
        )
    w = group(f"Hand.{s}")
    oval(h, X * 0.079, Y * 0.052, Z * 0.078, skin, w, 18, 11)
    for i in range(4):
        c = h + Z * (0.036 * i - 0.054)
        if s < 0:
            pts = [
                c - X * 0.021,
                c - X * 0.064 + F * 0.069,
                c - X * 0.056 + F * 0.141,
                c - X * 0.026 + F * 0.166,
                c - X * 0.009 + F * 0.159,
            ]
        else:
            pts = [
                c + F * 0.016,
                c + F * 0.091,
                c - X * 0.036 + F * 0.131,
                c - X * 0.084 + F * 0.119,
                c - X * 0.091 + F * 0.083,
            ]
        arc(pts, lambda t: 0.019 - 0.005 * t, w, skin, 16, 8)
        stud(pts[-1], 0.014, w, skin, 11)
        oval(pts[3] + F * 0.014, X * 0.01, Y * 0.003, Z * 0.009, cloth, w, 9, 6)
    arc(
        [
            h - Z * 0.037,
            h - X * s * 0.071 + F * 0.021,
            h - X * s * 0.092 + F * 0.084 + Z * 0.043,
        ],
        0.021,
        w,
        skin,
    )
w = group("Hand.1")
line(lambda t: reel + Z * (t - 0.5) * 0.254, 0.044, w, red, 9, 19)
for s in sides:
    line(lambda t: reel + Z * s * (0.121 + 0.019 * t), 0.061, w, wood, 5, 18)
for j in range(23):
    ring(
        reel + Z * (0.0104 * j - 0.113),
        Z,
        0.046,
        group("Reel"),
        red if j % 6 else smoke,
        0.0047,
        19,
    )
line(
    lambda t: reel + V((0.044 * sin(11 * t), -0.046 * cos(11 * t), -0.081 + 0.139 * t)),
    0.003,
    group("Reel"),
    cloth,
    33,
)
w = group("Thread")
loop(reel + F * 0.069 - Z * 0.129, X * 0.054 + Y * 0.031, Z * 0.093, 0.003, w, lace, 32)
w = group("Hand.-1")


def sole(t, v):
    z, x = profile(
        [
            (-0.066, 0.047),
            (-0.051, 0.054),
            (0.037, 0.056),
            (0.123, 0.074),
            (0.176, 0.071),
            (0.213, 0.061),
            (0.248, 0.044),
            (0.261, 0.011),
        ],
        t,
    )
    return heel + X * (v * x + 0.014 * t) + Z * (z + 0.023 * (1 - v * v) * (2 * t - 1))


for s in (0, 1):
    grid(
        26,
        19,
        lambda t, v: (sole(t, 2 * v - 1) + Y * 0.027 * s, w, (t, v)),
        leather,
        s > 0,
    )
for s in sides:
    grid(26, 4, lambda t, v: (sole(t, s) + Y * 0.027 * v, w, (t, v)), wood, s < 0)
    grid(
        5,
        19,
        lambda t, v: (sole(0.5 + 0.5 * s, 2 * v - 1) + Y * 0.027 * t, w, (t, v)),
        wood,
        s < 0,
    )
    line(lambda t: sole(t, s * 0.911) + F * 0.0016, 0.0027, w, wood, 29, 5)
    for j in range(19):
        stud(sole(0.034 + j * 0.051, 0.893 * s) + F * 0.003, 0.0027, w, gold)
oval(heel + Y * 0.077 + Z * 0.158, X * 0.071, Y * 0.061, Z * 0.116, blue, w, 25, 15)
oval(heel + Y * 0.066 + Z * 0.059, X * 0.054, Y * 0.048, Z * 0.117, leather, w, 18, 11)
for j in range(6):
    loop(
        heel + Z * (0.071 + 0.019 * j) + Y * 0.069,
        X * 0.054,
        Y * 0.057,
        0.004,
        w,
        cloth,
        18,
    )


def road(x, z):
    return heel + F * 0.005 + X * x + Z * z


for s in sides:
    line(lambda t: road(0.024 * s, -0.039 + 0.229 * t), 0.0022, w, rim, 14, 5)
    for j in range(6):
        d = 0.016 + j * 0.032
        c = road(0.024 * s, d)
        arc(
            [c, c + X * 0.019 * s, c + X * 0.019 * s + Z * 0.02, c + Z * 0.02],
            0.002,
            w,
            gold,
            9,
            5,
        )
line(lambda t: road(0, -0.047 + 0.284 * t), 0.0022, w, rim)
for d in (-0.037, 0.078, 0.19):
    line(lambda t: road((t - 0.5) * 0.064, d), 0.0023, w, rim)
w = group("Plan")
loop(heel + F * 0.009, X * 0.032, Z * 0.032, 0.003, w, light, 24)
for a in (X, Z):
    line(lambda t: heel + F * 0.009 + a * (t - 0.5) * 0.082, 0.0041, w, light, 9, 7)
mesh.finish("Pilgrim Last")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    spool = cue(1, 11, 16, 31)
    unroll = cue(14, 26, 31, 42)
    read = cue(24, 36, 39, 47)
    show = cue(37, 47, 53, 67)
    flash = cue(39, 48, 48, 61)
    close = cue(54, 66, 71, 87)
    hit = beat("Hit", 0.011, 0.163, 0.219, 0.462)
    hug = beat("Hit", 0.184, 0.419, 0.659, 0.962)
    pin = beat("Victory", 0.013, 0.181, 0.306, 0.499)
    trace = beat("Victory", 0.187, 0.414, 0.547, 0.743)
    offer = beat("Victory", 0.484, 0.693, 0.831, 0.987)
    halt = beat("Yield", 0.017, 0.419)
    sigh = beat("Yield", 0.237, 0.917)
    off = V(
        (
            0.014 * sin(p)
            + 0.062 * walk * cos(p)
            + 0.086 * spool
            - 0.079 * unroll
            - 0.093 * read
            + 0.141 * show
            - 0.071 * close
            + 0.144 * hit
            - 0.061 * hug
            - 0.093 * pin
            + 0.071 * trace
            + 0.109 * offer
            - 0.105 * halt
            + 0.081 * sigh,
            0.019 * cos(p)
            - 0.039 * walk
            - 0.053 * spool
            + 0.067 * unroll
            - 0.049 * read
            - 0.176 * show
            + 0.073 * close
            + 0.123 * hit
            - 0.097 * hug
            - 0.076 * pin
            + 0.073 * trace
            - 0.107 * offer
            + 0.084 * halt
            - 0.141 * sigh,
            -0.034
            + 0.019 * sin(p)
            - 0.052 * walk
            - 0.032 * walk * cos(2 * p)
            - 0.081 * spool
            + 0.006 * unroll
            - 0.086 * read
            - 0.121 * show
            - 0.058 * close
            - 0.067 * hit
            - 0.176 * hug
            - 0.081 * pin
            + 0.011 * trace
            - 0.129 * offer
            - 0.153 * halt
            - 0.144 * sigh,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.079 * cos(p)
        + 0.196 * walk * cos(p)
        + 0.173 * spool
        - 0.183 * unroll
        - 0.214 * read
        + 0.246 * show
        - 0.173 * close
        + 0.219 * hit
        - 0.131 * hug
        - 0.196 * pin
        + 0.136 * trace
        + 0.227 * offer
        - 0.237 * halt
        + 0.169 * sigh
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.159 * F * cos(phase) + 0.143 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.239 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Tunic",
        Q(Y, 0.273 * wave)
        @ Q(
            X,
            -0.052
            + 0.057 * sin(p)
            - 0.061 * walk
            - 0.057 * read
            - 0.116 * show
            - 0.097 * hug
            - 0.121 * offer
            - 0.163 * sigh,
        ),
        Z * (-0.641 * off.z + 0.059 * walk),
    )
    key(
        "Bonnet",
        Q(X, 0.187 * sin(p) + 0.347 * wave)
        @ Q(
            Y,
            0.159 * cos(p)
            + 0.136 * walk
            + 0.14 * show
            + 0.167 * hit
            - 0.189 * offer
            + 0.29 * sigh,
        ),
    )
    for i in range(4):
        key(
            f"Last.{i}",
            Q(Y, 0.051 * sin(2 * p + 0.46 * i) + 0.807 * wave)
            @ Q(
                X,
                -0.191
                + 0.041 * cos(p + i)
                - 0.196 * walk
                - 0.093 * spool
                - 0.114 * read
                - 0.216 * show
                - 0.161 * hit
                - 0.169 * hug
                - 0.123 * pin
                - 0.207 * offer
                - 0.273 * sigh,
            ),
        )
    bend = Q(
        Z,
        -0.031
        + 0.096 * cos(p)
        - 0.127 * walk * cos(p)
        + 0.26 * spool
        - 0.179 * unroll
        - 0.374 * read
        + 0.483 * show
        - 0.169 * close
        - 0.373 * hit
        + 0.289 * hug
        - 0.297 * pin
        + 0.241 * trace
        + 0.296 * offer
        - 0.23 * sigh,
    ) @ Q(
        X,
        0.011
        + 0.037 * sin(p)
        + 0.14 * walk
        + 0.183 * spool
        - 0.163 * unroll
        + 0.157 * read
        + 0.223 * show
        - 0.116 * close
        - 0.241 * hit
        + 0.341 * hug
        + 0.137 * pin
        - 0.137 * trace
        + 0.242 * offer
        + 0.09 * halt
        + 0.321 * sigh,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(Y, -0.126 + 0.534 * wave)
        @ Q(
            Z,
            -0.127
            + 0.149 * sin(p)
            + 0.169 * walk * cos(p)
            + 0.17 * spool
            - 0.241 * unroll
            + 0.19 * read
            - 0.341 * show
            - 0.197 * close
            + 0.317 * hit
            - 0.19 * hug
            + 0.166 * pin
            - 0.311 * trace
            - 0.154 * offer
            + 0.329 * sigh,
        )
        @ Q(
            X,
            -0.037
            + 0.057 * sin(p)
            - 0.124 * walk
            + 0.211 * spool
            - 0.071 * unroll
            + 0.147 * read
            - 0.171 * show
            + 0.216 * close
            + 0.097 * hit
            + 0.163 * hug
            + 0.198 * pin
            - 0.117 * trace
            - 0.179 * offer
            + 0.321 * sigh,
        ),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.021 * sin(p)
                    - 0.034 * walk
                    + 0.097 * spool
                    - 0.123 * unroll
                    + 0.234 * read
                    + 0.291 * show
                    - 0.079 * close
                    - 0.097 * hit
                    + 0.177 * hug
                    + 0.199 * pin
                    - 0.121 * trace
                    + 0.286 * offer
                    - 0.167 * halt
                    + 0.121 * sigh,
                    0.074 * walk * cos(p)
                    - 0.071 * spool
                    + 0.149 * unroll
                    - 0.066 * read
                    - 0.269 * show
                    + 0.121 * close
                    + 0.084 * hit
                    - 0.063 * hug
                    - 0.131 * pin
                    + 0.139 * trace
                    - 0.171 * offer
                    + 0.141 * halt
                    - 0.091 * sigh,
                    0.019 * cos(p)
                    - 0.176 * walk
                    - 0.243 * spool
                    + 0.053 * unroll
                    - 0.041 * read
                    - 0.114 * show
                    - 0.277 * close
                    + 0.094 * hit
                    - 0.151 * hug
                    - 0.176 * pin
                    + 0.066 * trace
                    - 0.063 * offer
                    - 0.189 * halt
                    - 0.216 * sigh,
                )
            )
            q = (
                Q(
                    Z,
                    0.043 * sin(p)
                    - 0.173 * walk
                    + 0.416 * spool
                    - 0.126 * unroll
                    + 1.236 * read
                    - 0.083 * show
                    + 0.311 * close
                    - 0.421 * hit
                    + 0.936 * hug
                    + 0.613 * pin
                    - 0.196 * trace
                    + 0.096 * offer
                    - 0.513 * sigh,
                )
                @ Q(
                    Y,
                    -0.081
                    + 0.473 * wave
                    - 0.236 * unroll
                    + 0.147 * hit
                    - 0.243 * trace
                    - 0.223 * halt,
                )
                @ Q(
                    X,
                    0.037 * sin(p)
                    + 0.214 * walk
                    + 0.387 * spool
                    - 0.153 * unroll
                    + 0.319 * read
                    - 0.073 * show
                    + 0.319 * close
                    - 0.276 * hit
                    + 0.167 * hug
                    + 0.367 * pin
                    - 0.133 * trace
                    + 0.147 * offer
                    + 0.614 * sigh,
                )
            )
            key(
                "Plan",
                Q(Y, 0.316 * sin(p) + 0.43 * wave + 3.141 * flash),
                (q.inverted() @ (V((0, -2.231, 1.124)) - target - off) - (heel - h))
                * flash,
            )
        else:
            target = h + V(
                (
                    0.034 * cos(p)
                    + 0.049 * walk
                    - 0.117 * spool
                    + 0.281 * unroll
                    - 0.114 * read
                    + 0.191 * show
                    - 0.149 * close
                    + 0.157 * hit
                    - 0.084 * hug
                    - 0.169 * pin
                    + 0.216 * trace
                    + 0.099 * offer
                    + 0.144 * halt
                    - 0.217 * sigh,
                    -0.097 * walk * cos(p)
                    - 0.129 * spool
                    + 0.104 * unroll
                    - 0.147 * read
                    + 0.136 * show
                    - 0.084 * close
                    + 0.044 * hit
                    - 0.099 * hug
                    - 0.131 * pin
                    + 0.176 * trace
                    - 0.046 * offer
                    + 0.149 * halt
                    - 0.177 * sigh,
                    0.031 * cos(p)
                    + 0.051 * walk
                    + 0.239 * spool
                    + 0.166 * unroll
                    - 0.091 * read
                    + 0.169 * show
                    + 0.119 * close
                    - 0.099 * hit
                    + 0.097 * hug
                    + 0.071 * pin
                    + 0.217 * trace
                    - 0.167 * offer
                    - 0.211 * halt
                    + 0.091 * sigh,
                )
            )
            q = Q(
                Y,
                0.267
                + 0.31 * sin(p)
                - 0.51 * spool
                + 0.387 * unroll
                - 0.26 * read
                + 0.317 * show
                - 0.46 * close
                + 0.35 * hit
                - 0.49 * hug
                - 0.431 * pin
                + 0.471 * trace
                + 0.223 * offer
                + 0.397 * sigh,
            ) @ Q(
                X,
                0.123 * sin(p)
                + 0.167 * walk
                - 0.114 * spool
                + 0.29 * unroll
                + 0.213 * read
                - 0.147 * show
                + 0.276 * hit
                - 0.19 * hug
                + 0.263 * offer
                + 0.341 * sigh,
            )
            key(
                "Reel",
                Q(
                    Z,
                    3 * p
                    + 5.7 * spool
                    + 2.2 * unroll
                    + 4.13 * show
                    + 0.87 * hit
                    - 1.39 * hug
                    + 3.1 * pin
                    + 1.7 * trace
                    - 2 * sigh,
                ),
            )
            key(
                "Thread",
                Q(Y, 0.279 * sin(2 * p) + 1.12 * wave)
                @ Q(
                    X,
                    -0.168
                    + 0.13 * cos(p)
                    + 0.217 * walk
                    + 0.184 * unroll
                    - 0.137 * show
                    + 0.374 * hit
                    - 0.311 * hug
                    - 0.274 * offer
                    - 0.229 * sigh,
                ),
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.659 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
