"""Lysanne Chip. The Third Refusal.
Blender 4.3.2 -- lysannechip.py -- lysanne_chip/model.glb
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
rng = random.Random(7937)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Lysanne Chip", bpy.data.armatures.new("Reckoning")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.758))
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
    k = V((0.148 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.183 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.213 * s, -0.011, 1.576))
    k = V((0.377 * s, -0.074, 1.224))
    h = V((-0.291, -0.379, 1.147)) if s < 0 else V((0.481, -0.364, 1.476))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    p = k.lerp(h, 0.34)
    joint(f"Cuff.{s}", p, p - Z * 0.367, f"Forearm.{s}")
    p = V((0.216 * s, 0.076, 1.526))
    joint(f"Cape.{s}", p, p + Y * 0.197 - Z * 0.896, "Chest")
    p = V((0.092 * s, -0.327, 0.819))
    joint(f"Sun.{s}", p, p - Z * 0.167, "Root")
joint("Gown", V((0, 0, 1.097)), V((0, 0, 0.476)), "Root")
abacus = arms[-1][2] + V((-0.031, 0.047, 0.113))
for j in range(11):
    p = abacus + Z * j * 0.039
    joint(f"Count.{j}", p, p + X * 0.071, "Hand.-1")
orrery = arms[1][2] + V((0.017, -0.093, 0.161))
for j in range(3):
    joint(f"Orbit.{j}", orrery, orrery + Z * 0.117, "Hand.1")
joint("Dawn", orrery, orrery + F * 0.087, "Hand.1")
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
            if label == "Smoked pearl":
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
    "Smoked pearl", (0.396, 0.203, 0.134), 0.022, 0.613, cloth="linen"
)
shade = surface("Charcoal", (0.073, 0.024, 0.012))
rose = surface("Blush", (0.362, 0.083, 0.058))
crease = surface("Umber", (0.046, 0.013, 0.004))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Damp pearl", (0.386, 0.283, 0.226))
iris = surface("Smoke", (0.117, 0.148, 0.167), 0.109, 0.357)
glint = surface("Tears", (0.843, 0.698, 0.54), 0.061, 0.226, 0.414)
silver = surface("Charcoal", (0.023, 0.013, 0.009), 0.037, 0.418)
ash = surface("Coal black", (0.006, 0.004, 0.004))
beard = surface("Lamp black", (0.049, 0.031, 0.024), 0.086, 0.531)
gold = surface("Spool rim", (0.348, 0.193, 0.047), 0.759, 0.326)
rim = surface("Bright brass", (0.521, 0.316, 0.085), 0.764, 0.337)
soot = surface("Clogs", (0.021, 0.011, 0.007), 0.171, 0.333, cloth="iron")
wood = surface("Black oak", (0.041, 0.016, 0.006), 0.193, 0.386)
leather = surface("Thick hide", (0.087, 0.03, 0.009), 0.26, 0.482, cloth="linen")
gray = surface("Dirty iron", (0.074, 0.047, 0.031), 0.643, 0.414)
iron = surface("Rough cast", (0.178, 0.077, 0.019), 0.578, 0.498, cloth="iron")
wool = surface("Velvet", (0.011, 0.007, 0.008), 0.087, 0.714, cloth="linen")
cloth = surface("Old linen", (0.392, 0.231, 0.119), 0.088, 0.623, cloth="linen")
silk = surface("Lace", (0.653, 0.487, 0.301), 0.092, 0.608, cloth="linen")
blue = surface("Gilt mantle", (0.146, 0.053, 0.009), 0.079, 0.663, cloth="linen")
smoke = surface("Cold kiln", (0.051, 0.034, 0.021), 0.084, 0.683, cloth="linen")
red = surface("Rust", (0.263, 0.037, 0.003), 0.042, 0.579)
lace = surface("String", (0.572, 0.384, 0.207), 0.091, 0.639)
light = surface("Dawn", (0.956, 0.079, 0.003), 0.191, 0.349, 1.744)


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
        (-0.03, 0.044, 0.059, 0.044),
        (-0.003, 0.081, 0.102, 0.026),
        (0.052, 0.097, 0.112, 0.006),
        (0.116, 0.111, 0.124, -0.002),
        (0.19, 0.117, 0.137, -0.006),
        (0.238, 0.091, 0.106, -0.012),
        (0.267, 0.071, 0.081, -0.01),
        (0.285, 0.042, 0.049, -0.004),
        (0.29, 0.017, 0.021, -0.001),
        (0.291, 0.001, 0.002, 0),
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
        - 0.011 * g(a, 0.073, 0.027) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.019 * g(x, 0, 0.017) * g(z, 0.102, 0.049)
        + 0.019 * g(x, 0, 0.017) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
        - 0.0029 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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
z = -0.042 + 0.333 * ty / n
x = np.asarray([breadth(-0.042 + 0.333 * i / n)[0] for i in range(n)])[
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
pigment[:, :, :3] = np.array([0.677, 0.477, 0.379])[None, None, :] * (
    1 + 0.119 * grit[:, :, None]
)


def wash(mask, c):
    w = np.clip(front * mask, 0, 1)[:, :, None]
    pigment[:, :, :3] = pigment[:, :, :3] * (1 - w) + w * np.array(c)[None, None, :]


wash(
    0.447 * np.exp(-(((a - 0.043) / 0.031) ** 2) - ((z - 0.112) / 0.018) ** 2),
    [0.084, 0.046, 0.024],
)
wash(
    (0.19 + 0.143 * grit)
    * np.exp(-(((a - 0.067) / 0.029) ** 2) - ((z - 0.073) / 0.026) ** 2),
    [0.787, 0.363, 0.249],
)
wash(
    0.246 * np.exp(-((a / 0.023) ** 2) - ((z - 0.068) / 0.019) ** 2),
    [0.751, 0.334, 0.216],
)
wash(
    (0.693 + 0.632 * grit)
    * np.exp(
        -(((x + 0.076 + 0.016 * np.sin(z * 69)) / 0.034) ** 2)
        - ((z - 0.061) / 0.044) ** 2
    ),
    [0.071, 0.049, 0.041],
)
wash(
    (0.629 + 0.479 * grit)
    * np.exp(-(((x - 0.091) / 0.016) ** 2) - ((z - 0.124) / 0.046) ** 2),
    [0.036, 0.029, 0.027],
)
wash(
    (0.271 + 0.249 * grit) * np.exp(-(((z - 0.184) / 0.033) ** 2)),
    [0.077, 0.057, 0.047],
)
pic = bpy.data.images.new("Lampblack", width=n, height=n)
pic.pixels.foreach_set(pigment.ravel())
pic.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = pic
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
grid(
    92,
    117,
    lambda t, v: (skull(-0.042 + 0.333 * t, (v - 0.5) * tau), face, (v, t)),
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
        z = 0.113 + 0.0011 * width + 0.0026 * t + 0.0089 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0089
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0093, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.144 - 0.008 * t + 0.005 * sin(t * pi) + 0.005 * sin(t * pi) + s * 0.00047,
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


def mouth(t):
    x = (t - 0.5) * 0.084
    return skin_at(
        x,
        0.024
        + 0.00083 * cos(9 * t)
        - 0.0056 * (x / 0.039) ** 2
        + 0.0017 * x / 0.039
        + 0.001 * sin(7 * t),
        0.0031,
    )


for j, m in ((1, rose), (-1, rose), (0, crease)):
    line(
        lambda t: mouth(t) + Z * 0.0041 * j,
        lambda t: (0.0018 if j == 0 else 0.0043) * sin(t * pi) ** 0.6,
        face,
        m,
        22,
        8,
    )
# Two rows of reckoning cut across the curved forehead.
for row, start, counts in ((0, -0.079, (4, 3, 5, 2, 4)), (1, -0.066, (5, 2, 4, 3))):
    x = start
    for count in counts:
        z = 0.169 + 0.027 * row + 0.002 * sin(x * 29)
        for j in range(min(4, count)):
            line(
                lambda t: skin_at(
                    x + 0.008 * j - 0.004 * t,
                    z + 0.019 * t + 0.001 * cos(7 * t + j),
                    0.0014,
                ),
                0.00163,
                face,
                black,
                9,
                4,
            )
        if count >= 4:
            line(
                lambda t: skin_at(x - 0.006 + 0.034 * t, z + 0.003 + 0.009 * t, 0.0017),
                0.0014,
                face,
                black,
                9,
                4,
            )
        x += 0.008 * min(4, count) + 0.009
for i in range(51):
    x = rand(-0.094, 0.087)
    z = rand(0.137, 0.211)
    stud(skin_at(x, z, 0.00061), rand(0.00033, 0.00107), face, ash, 6)
oval(head + Y * 0.092 + Z * 0.146, X * 0.138, Y * 0.173, Z * 0.149, ash, face, 29, 21)
c = head + Y * 0.193 + Z * 0.124
oval(c, X * 0.134, Y * 0.106, Z * 0.127, silver, face, 24, 14)
for j in range(5):
    line(
        lambda t: c
        + V(
            (
                0.124 * sin(tau * t),
                0.037 + 0.039 * cos(17 * tau * t + j * tau / 5),
                0.103 * cos(tau * t) + 0.024 * sin(17 * tau * t + j * tau / 5),
            )
        ),
        0.022,
        face,
        ash if j % 2 else silver,
        111,
        6,
    )
for s in sides:
    for i in range(39):
        # Start each lock inside its own hairline, then sweep it
        # around the temple to join the braided coil at the nape.
        a0 = 0.047 + 1.359 * i / 38
        z = 0.236 - 0.099 * (i / 38) ** 1.61 + 0.003 * sin(i * 2.3)
        base = skull(z, s * a0) + Y * 0.004
        ridge = base + V((s * (0.007 + 0.017 * i / 38), 0.014, 0.018))
        crown = head + V(
            (s * (0.041 + 0.094 * sin(a0)), 0.044, z + 0.053 - 0.053 * i / 38)
        )
        sweep = head + V(
            (s * (0.046 + 0.084 * sin(a0)), 0.143, z + 0.026 - 0.081 * i / 38)
        )
        end = head + V((s * 0.037, 0.229, 0.147 - 0.091 * i / 38))
        n = V((s * sin(a0), -0.16, cos(a0)))

        def braid(t):
            return path([base, ridge, crown, sweep, end], t) + n * 0.007 * sin(
                14 * t + i
            ) * sin(pi * t)

        line(
            braid,
            lambda t: 0.013 * (0.071 + 0.929 * sin(pi * t) ** 0.69),
            face,
            rng.choice([ash, silver]),
            25,
            6,
        )
        line(
            lambda t: braid(t) + n * 0.012 * sin(pi * t) ** 0.74,
            lambda t: 0.0021 * sin(pi * t),
            face,
            beard,
            25,
            4,
        )


def sun(c, u, v, w, spokes=17):
    loop(c, u * 0.63, v * 0.63, 0.0037, w, gold, 23)
    loop(c, u * 0.49, v * 0.49, 0.0026, w, rim, 19)
    for j in range(spokes):
        a = j * tau / spokes
        d = u * cos(a) + v * sin(a)
        line(
            lambda t: c + d * (0.069 + 0.943 * t),
            lambda t: 0.0036 - 0.0031 * t,
            w,
            gold if j % 3 else rim,
            7,
            4,
        )
    stud(c, 0.144 * u.length, w, rim)


sun(head - X * 0.093 + Y * 0.116 + Z * 0.286, X * 0.101, Z * 0.101, face)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.011 - 0.034 * t, 1.509 + 0.297 * t)),
    lambda t: 0.091 - 0.014 * t,
    lambda t: mix("Chest", "Head", ease((t - 0.273) / 0.644)),
    skin,
    21,
    19,
)


def gown(t, q):
    z, x, y = profile(
        [
            (0.134, 0.411, 0.443),
            (0.526, 0.379, 0.369),
            (0.846, 0.316, 0.293),
            (1.109, 0.191, 0.164),
            (1.237, 0.206, 0.171),
            (1.436, 0.251, 0.196),
            (1.56, 0.224, 0.157),
            (1.637, 0.127, 0.117),
        ],
        t,
    )
    a = q * tau
    r = 0.019 * cos(23 * a + 6 * t) + 0.006 * cos(29 * t + 17 * a)
    return V(
        (
            (x + r) * sin(a),
            -(y + r) * cos(a),
            z + 0.026 * cos(7 * a) * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    if t < 0.427:
        return mix("Gown", "Root", ease((t - 0.117) / 0.309))
    return mix("Root", "Chest", ease((t - 0.433) / 0.269))


grid(39, 109, lambda t, q: (gown(t, q), wear(t), (q, t)), wool)
for i in range(4):
    line(lambda q: gown(0.009 + 0.026 * i, q), 0.004, wear(0.011), iron, 101, 5)
for i in range(28):
    a = i * tau / 28
    c = gown(0.056, i / 28) + V((0.018 * sin(a), -0.018 * cos(a), 0))
    sun(c, (X * cos(a) + Y * sin(a)) * 0.034, Z * 0.041, wear(0.056), 9)
for i in range(3):
    line(lambda t: gown(t, 0.006 * (i - 1)), 0.011, wear, red if i != 1 else iron, 52)
for i in range(41):
    t = 0.017 + 0.023 * i
    stud(gown(t, 0) + F * 0.006, 0.006, wear(t), rim)


def collar(t, q):
    a = tau * (q - 0.5) * 0.927 + pi
    r = 0.196 - 0.061 * t + 0.021 * cos(6 * t) + 0.008 * sin(16 * a + 11 * t)
    return V((r * sin(a), -r * cos(a), 1.764 - 0.254 * t - 0.073 * cos(a)))


grid(19, 51, lambda t, q: (collar(t, q), body, (q, t)), blue)
for q in (0.009, 0.987):
    line(lambda t: collar(t, q), 0.011, body, rim)
for j in range(17):
    line(lambda t: collar(t, (j + 0.5) / 17), 0.0031, body, gold, 19, 5)


def mantle(t, q):
    a = tau * (0.069 + 0.862 * q)
    r = 0.347 - 0.199 * t + 0.016 * cos(14 * a + 6 * t)
    return V(
        (
            r * sin(a),
            -0.861 * r * cos(a),
            1.433 + 0.187 * t + 0.047 * cos(a) + 0.01 * sin(17 * q),
        )
    )


grid(24, 63, lambda t, q: (mantle(t, q), body, (q, t)), blue)
for i in range(3):
    line(lambda q: mantle(0.061 * i, q), 0.005, body, gold, 67, 5)
for s in sides:
    sun(V((0.197 * s, -0.236, 1.522)), X * 0.069 + Y * 0.053 * s, Z * 0.081, body)


def cape(t, q):
    a = tau * (0.159 + 0.682 * q)
    r = 0.016 * sin(17 * a + 6 * t) + 0.019 * sin(11 * a + 9 * t)
    return V(
        (
            (0.281 + 0.274 * t + r) * sin(a),
            -(0.226 + 0.326 * t + r) * cos(a) + 0.11 * t,
            1.56 - 1.371 * t + 0.046 * sin(29 * q + 8 * t),
        )
    )


def wrap(t, q):
    x = ease((t - 0.133) / 0.249)
    y = ease((q - 0.419) / 0.161)
    return (("Chest", 1 - x), ("Cape.1", x * (1 - y)), ("Cape.-1", x * y))


grid(37, 91, lambda t, q: (cape(t, q), wrap(t, q), (q, t)), blue)
for q in (0.023, 0.977):
    for j in range(3):
        line(
            lambda t: cape(t, q + 0.012 * (j - 1)),
            0.005,
            lambda t: wrap(t, q),
            gold,
            47,
            6,
        )
    for j in range(19):
        t = j / 19
        line(
            lambda v: cape(t + v / 19, q + 0.006 * cos(v * tau)),
            0.0034,
            lambda v: wrap(t + v / 19, q),
            rim,
            14,
            5,
        )
for j in range(16):
    q = (j + 0.5) / 16
    a = (0.159 + 0.682 * q) * tau
    sun(
        cape(0.934, q) + V((0.01 * sin(a), -0.01 * cos(a), 0)),
        (X * cos(a) + Y * sin(a)) * 0.057,
        Z * 0.054,
        wrap(0.934, q),
        13,
    )


def panel(c, x, y, z, w, m):
    for u, v, d in (
        (X * x, Y * y, Z * z),
        (Y * y, Z * z, X * x),
        (Z * z, X * x, Y * y),
    ):
        for s in sides:
            grid(
                4,
                4,
                lambda t, q: (c + u * (2 * t - 1) + v * (2 * q - 1) + d * s, w, (q, t)),
                m,
                s < 0,
            )


for i in range(3):
    line(
        lambda q: V(
            (
                0.231 * sin(q * tau),
                -0.198 * cos(q * tau),
                1.061 + 0.019 * i + 0.019 * sin(q * tau),
            )
        ),
        0.019,
        hip,
        leather,
        49,
    )
for s in sides:
    p = V((0.226 * s, -0.176, 0.921))
    arc([V((0.134 * s, -0.166, 1.101)), p + Z * 0.071, p], 0.021, hip, wood)
    panel(p, 0.083, 0.071, 0.119, hip, leather)
    panel(p + F * 0.071 + Z * 0.059, 0.079, 0.011, 0.047, hip, blue)
    sun(p + F * 0.089, X * 0.046, Z * 0.046, hip)
    if s > 0:
        for j in range(3):
            c = p + X * 0.047 * (j - 1)
            line(lambda t: c + Z * t * (0.26 + 0.047 * cos(7 * j)), 0.023, hip, silk)
            ring(c + Z * 0.201, Z, 0.024, hip, iron, 0.004)
    p = V((0.092 * s, -0.327, 0.819))
    w = group(f"Sun.{s}")
    c = p + V((0, -0.047, -0.163))
    line(lambda t: p.lerp(c, t), 0.004, w, rim, 7, 5)
    sun(c, X * 0.054, Z * 0.054, w)
    for j in range(13):
        loop(
            p.lerp(c, j / 13),
            X * 0.008 if j % 2 else Y * 0.008,
            Z * 0.01,
            0.0028,
            w,
            gold,
            11,
            4,
        )
for k in range(2):

    def chain(t):
        return V(
            (
                (t - 0.5) * 0.46,
                -0.254 - 0.077 * sin(pi * t),
                0.989 - (0.178 + 0.041 * k) * sin(pi * t),
            )
        )

    for j in range(28):
        loop(
            chain(j / 28),
            X * 0.011,
            Z * 0.011 if j % 2 else Y * 0.011,
            0.0031,
            hip,
            gold,
            12,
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
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.107, 0.096, w, cloth)
    for j in range(6):
        ring(a.lerp(k, 0.059 + 0.164 * j), k - a, 0.119 - 0.003 * j, w, blue, 0.029, 21)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.091, 0.047, w, silk)
    sleeve(k.lerp(h, 0.487), h, 0.074, 0.049, w, wool)
    for i in range(8):
        ring(k.lerp(h, 0.533 + 0.064 * i), h - k, 0.077 - 0.003 * i, w, ash, 0.006, 26)
    w = group(f"Cuff.{s}")
    p = k.lerp(h, 0.34)

    def cuff(t, q):
        a0 = tau * q
        r = 0.133 + 0.046 * t + 0.016 * sin(18 * a0 + 6 * t)
        return p + V(
            (
                r * sin(a0),
                r * cos(a0) + 0.103 * t,
                0.047 - 0.361 * t + 0.071 * t * cos(8 * a0),
            )
        )

    grid(21, 59, lambda t, q: (cuff(t, q), w, (q, t)), cloth)
    line(lambda q: cuff(0.981, q), 0.008, w, silk, 61)
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h, X * 0.071, Y * 0.044, Z * 0.069, ash, w, 19, 14)
        for i in range(4):
            p = h + Z * (i * 0.028 - 0.044)
            arc(
                [
                    p - X * 0.031,
                    p + F * 0.047 - X * 0.019,
                    p + X * 0.044 + F * 0.053,
                    p + X * 0.076 + F * 0.014,
                ],
                0.017,
                w,
                skin,
                14,
                7,
            )
        arc(
            [h + X * 0.044, h + X * 0.069 + Z * 0.079, h + Z * 0.057 + F * 0.036],
            0.019,
            w,
            skin,
        )
    else:
        oval(h + F * 0.064, X * 0.079, Y * 0.114, Z * 0.037, ash, w, 21, 12)
        for i in range(4):
            p = h + X * (i * 0.037 - 0.061) + F * 0.099
            end = p + F * 0.109 + Z * (0.117 + 0.026 * sin(6 * i))
            arc(
                [p, p + F * 0.074 + Z * 0.033, end + Y * 0.011 - Z * 0.046, end],
                lambda t: 0.016 - 0.006 * t,
                w,
                skin,
                19,
                8,
            )
            stud(end, 0.011, w, skin, 9)
            oval(end + F * 0.009, X * 0.007, Y * 0.003, Z * 0.009, cloth, w, 9, 5)
        arc(
            [
                h + X * 0.047,
                h + X * 0.117 + F * 0.027 + Z * 0.041,
                h + X * 0.12 + F * 0.061 + Z * 0.117,
            ],
            0.018,
            w,
            skin,
        )
w = group("Hand.-1")
for s in sides:
    panel(abacus + X * 0.089 * s + Z * 0.161, 0.012, 0.019, 0.287, w, wood)
    for z in (-0.091, 0.436):
        stud(abacus + X * 0.089 * s + Z * z + F * 0.021, 0.007, w, gold)
    panel(abacus + Z * (0.167 + 0.264 * s), 0.099, 0.019, 0.014, w, leather)
panel(abacus - Z * 0.051, 0.087, 0.014, 0.04, w, wood)
for j in range(11):
    p = abacus + Z * j * 0.039
    line(lambda t: p + X * 0.176 * (t - 0.5), 0.0039, w, gold, 5)
    for i in range(4):
        c = p + X * (0.024 * i - 0.036)
        oval(
            c,
            X * 0.011,
            Y * 0.016,
            Z * 0.016,
            wool if j % 6 < 3 else silk,
            group(f"Count.{j}"),
            13,
            7,
        )
w = group("Hand.1")
loop(orrery, X * 0.137, Z * 0.137, 0.007, w, gold, 38)
for j in range(3):
    a = j * pi / 3
    b = group(f"Orbit.{j}")
    u = X * cos(a) + Z * sin(a)
    loop(orrery, u * (0.104 + 0.011 * j), Y * (0.104 + 0.011 * j), 0.006, b, rim, 38, 7)
    for i in range(8):
        r = i * pi / 4
        stud(orrery + (u * cos(r) + Y * sin(r)) * (0.104 + 0.011 * j), 0.007, b, gold)
for s in sides:
    ring(orrery + Z * 0.133 * s, Z, 0.026, w, rim, 0.007)
    stud(orrery + Z * 0.149 * s, 0.013, w, iron)
b = group("Dawn")
oval(orrery, X * 0.033, Y * 0.033, Z * 0.044, light, b, 17, 12)
for j in range(11):
    a = j * tau / 11
    d = X * cos(a) + Z * sin(a)
    line(
        lambda t: orrery + d * (0.029 + 0.044 * t),
        lambda t: 0.004 * (1 - t),
        b,
        light,
        7,
        5,
    )
mesh.finish("The Third Refusal")


def pose(name, t, p, key, beat):
    def count(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    sum_ = count(1, 12, 17, 28)
    weigh = count(13, 23, 28, 38)
    raise_ = count(22, 34, 39, 46)
    send = count(36, 47, 53, 67)
    flare = count(38, 48, 48, 63)
    dim = count(51, 63, 69, 87)
    hit = beat("Hit", 0.011, 0.149, 0.231, 0.468)
    guard = beat("Hit", 0.133, 0.394, 0.639, 0.934)
    record = beat("Victory", 0.017, 0.167, 0.283, 0.439)
    test = beat("Victory", 0.223, 0.407, 0.578, 0.732)
    empty = beat("Victory", 0.533, 0.743, 0.842, 0.987)
    sink = beat("Yield", 0.017, 0.461)
    mourn = beat("Yield", 0.316, 0.957)
    off = V(
        (
            0.017 * sin(p)
            - 0.054 * walk * cos(p)
            - 0.068 * sum_
            + 0.084 * weigh
            + 0.113 * raise_
            - 0.151 * send
            + 0.086 * dim
            - 0.129 * hit
            + 0.073 * guard
            - 0.047 * record
            + 0.073 * test
            - 0.104 * empty
            + 0.131 * sink
            - 0.044 * mourn,
            0.016 * cos(p)
            - 0.02 * walk
            - 0.041 * sum_
            - 0.066 * weigh
            + 0.079 * raise_
            - 0.147 * send
            + 0.047 * dim
            + 0.114 * hit
            - 0.118 * guard
            - 0.073 * record
            + 0.079 * test
            - 0.089 * empty
            + 0.081 * sink
            - 0.134 * mourn,
            -0.031
            + 0.014 * cos(p)
            - 0.053 * walk
            - 0.036 * walk * cos(2 * p)
            - 0.044 * sum_
            - 0.056 * weigh
            + 0.011 * raise_
            - 0.101 * send
            - 0.067 * dim
            - 0.076 * hit
            - 0.136 * guard
            - 0.031 * record
            + 0.018 * test
            - 0.131 * empty
            - 0.154 * sink
            - 0.129 * mourn,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.071 * sin(p)
        - 0.147 * walk * cos(p)
        - 0.137 * sum_
        + 0.167 * weigh
        + 0.21 * raise_
        - 0.243 * send
        + 0.171 * dim
        - 0.276 * hit
        + 0.211 * guard
        - 0.176 * record
        + 0.173 * test
        - 0.146 * empty
        + 0.237 * sink
        - 0.119 * mourn
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.167 * F * cos(phase) + 0.137 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.176 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Gown",
        Q(Y, 0.139 * wave)
        @ Q(
            X,
            0.026 * sin(p)
            + 0.066 * walk
            - 0.037 * sum_
            + 0.073 * send
            - 0.083 * hit
            + 0.057 * guard
            + 0.093 * mourn,
        ),
        Z
        * (
            0.019
            - 0.86 * off.z
            + 0.079 * walk
            + 0.073 * send
            + 0.086 * empty
            + 0.087 * sink
            + 0.083 * mourn
        ),
    )
    bend = Q(
        Z,
        0.016
        + 0.096 * cos(p)
        - 0.186 * walk * cos(p)
        - 0.324 * sum_
        + 0.196 * weigh
        + 0.467 * raise_
        - 0.536 * send
        + 0.183 * dim
        - 0.447 * hit
        + 0.294 * guard
        - 0.336 * record
        + 0.236 * test
        - 0.317 * empty
        + 0.187 * mourn,
    ) @ Q(
        X,
        0.031
        + 0.017 * sin(p)
        + 0.091 * walk
        + 0.137 * sum_
        + 0.119 * weigh
        - 0.173 * raise_
        + 0.211 * send
        - 0.117 * dim
        - 0.221 * hit
        + 0.274 * guard
        + 0.136 * record
        - 0.161 * test
        + 0.279 * empty
        + 0.117 * sink
        + 0.263 * mourn,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.107
            + 0.211 * sin(p)
            + 0.169 * walk * cos(p)
            - 0.314 * sum_
            + 0.239 * weigh
            - 0.536 * raise_
            + 0.376 * send
            + 0.297 * dim
            + 0.447 * hit
            - 0.267 * guard
            - 0.286 * record
            + 0.174 * test
            - 0.017 * empty
            + 0.243 * mourn,
        )
        @ Q(
            X,
            -0.093
            + 0.056 * cos(p)
            - 0.036 * walk
            + 0.296 * sum_
            + 0.197 * weigh
            - 0.174 * raise_
            - 0.174 * send
            + 0.219 * dim
            + 0.136 * hit
            + 0.273 * guard
            + 0.274 * record
            - 0.193 * test
            + 0.197 * empty
            + 0.136 * sink
            + 0.171 * mourn,
        )
        @ Q(Y, -0.434 * wave),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Cape.{s}",
            bend.inverted()
            @ Q(Y, 0.137 * wave - 0.074 * s)
            @ Q(
                X,
                0.061
                + 0.054 * sin(p + s)
                + 0.129 * walk
                + 0.143 * weigh
                - 0.047 * raise_
                + 0.136 * send
                - 0.087 * hit
                + 0.137 * guard
                + 0.131 * record
                - 0.071 * test
                + 0.131 * empty
                + 0.211 * mourn,
            ),
            bend.inverted() @ (Z * (-0.513 * off.z + 0.137 * sink + 0.146 * mourn)),
        )
        key(
            f"Sun.{s}",
            Q(Y, 0.131 * sin(2 * p + s) + 0.57 * wave - 0.137 * s)
            @ Q(
                X,
                -0.236
                + 0.083 * cos(p + s)
                - 0.143 * walk
                - 0.097 * sum_
                - 0.193 * send
                - 0.121 * hit
                - 0.137 * guard
                - 0.114 * empty
                - 0.26 * sink
                - 0.183 * mourn,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    0.026 * sin(p)
                    - 0.076 * walk
                    - 0.131 * sum_
                    + 0.139 * weigh
                    - 0.073 * raise_
                    - 0.217 * send
                    + 0.123 * dim
                    - 0.136 * hit
                    + 0.201 * guard
                    - 0.179 * record
                    + 0.091 * test
                    - 0.117 * empty
                    - 0.146 * sink
                    + 0.093 * mourn,
                    0.079 * walk * cos(p)
                    - 0.114 * sum_
                    - 0.147 * weigh
                    + 0.094 * raise_
                    + 0.168 * send
                    - 0.159 * dim
                    + 0.119 * hit
                    - 0.153 * guard
                    - 0.161 * record
                    - 0.076 * test
                    - 0.081 * empty
                    + 0.129 * sink
                    - 0.136 * mourn,
                    0.024 * cos(p)
                    - 0.067 * walk
                    + 0.149 * sum_
                    - 0.137 * weigh
                    + 0.19 * raise_
                    - 0.136 * send
                    + 0.036 * dim
                    + 0.197 * hit
                    + 0.016 * guard
                    + 0.183 * record
                    - 0.073 * test
                    - 0.078 * empty
                    - 0.177 * sink
                    - 0.071 * mourn,
                )
            )
            q = (
                Q(
                    Z,
                    0.131 * sin(p)
                    + 0.267 * sum_
                    - 0.146 * weigh
                    - 0.291 * raise_
                    + 0.176 * send
                    + 0.281 * hit
                    + 0.179 * guard
                    + 0.264 * record
                    - 0.219 * test
                    + 0.166 * empty,
                )
                @ Q(
                    X,
                    0.083 * cos(p)
                    + 0.136 * walk
                    - 0.113 * sum_
                    + 0.514 * weigh
                    - 0.17 * raise_
                    + 0.263 * send
                    + 0.161 * dim
                    - 0.211 * hit
                    + 0.387 * guard
                    - 0.184 * record
                    + 0.277 * test
                    + 0.369 * empty
                    + 0.241 * mourn,
                )
                @ Q(
                    Y,
                    -0.176
                    + 0.431 * wave
                    + 0.113 * sum_
                    - 0.21 * send
                    + 0.167 * hit
                    + 0.461 * guard
                    + 0.239 * test
                    - 0.211 * mourn,
                )
            )
            for i in range(11):
                x = 0.026 * sin(
                    p
                    + i * 0.83
                    + 4 * sum_
                    + 1.6 * weigh
                    - 1.7 * raise_
                    + 3.1 * send
                    + 1.2 * hit
                    - 1.6 * guard
                    + 5 * record
                    + 2 * test
                    - 2 * empty
                    + 3 * mourn
                )
                key(f"Count.{i}", Q(X, 0.371 * wave + 11 * x), X * x)
        else:
            target = h + V(
                (
                    0.031 * cos(p)
                    + 0.044 * walk
                    + 0.042 * sum_
                    - 0.211 * weigh
                    + 0.071 * raise_
                    - 0.413 * send
                    + 0.076 * dim
                    + 0.076 * hit
                    - 0.167 * guard
                    - 0.116 * record
                    + 0.117 * test
                    - 0.276 * empty
                    + 0.063 * sink
                    - 0.161 * mourn,
                    -0.091 * walk * cos(p)
                    + 0.147 * sum_
                    - 0.096 * weigh
                    + 0.164 * raise_
                    - 0.293 * send
                    + 0.143 * dim
                    + 0.087 * hit
                    - 0.186 * guard
                    - 0.061 * record
                    + 0.136 * test
                    - 0.223 * empty
                    + 0.096 * sink
                    - 0.163 * mourn,
                    0.019 * sin(p)
                    - 0.173 * walk
                    - 0.206 * sum_
                    - 0.078 * weigh
                    + 0.227 * raise_
                    - 0.259 * send
                    - 0.269 * dim
                    + 0.111 * hit
                    - 0.143 * guard
                    - 0.166 * record
                    + 0.193 * test
                    - 0.367 * empty
                    - 0.227 * sink
                    - 0.147 * mourn,
                )
            )
            q = (
                Q(
                    Z,
                    0.071 * sin(p)
                    + 0.571 * wave
                    + 0.23 * sum_
                    - 0.19 * weigh
                    - 0.146 * send
                    + 0.213 * hit
                    + 0.167 * guard
                    + 0.196 * record
                    - 0.196 * test
                    + 0.173 * empty
                    - 0.176 * mourn,
                )
                @ Q(Y, 0.391 * wave)
                @ Q(
                    X,
                    0.116 * cos(p)
                    + 0.166 * walk
                    + 0.176 * sum_
                    - 0.119 * weigh
                    - 0.181 * raise_
                    + 0.266 * send
                    + 0.133 * dim
                    - 0.176 * hit
                    + 0.179 * guard
                    + 0.197 * empty
                    + 0.134 * mourn,
                )
            )
            for j in range(3):
                key(
                    f"Orbit.{j}",
                    Q(
                        Z,
                        (j + 1) * p
                        + 1.9 * weigh
                        + 4.1 * raise_
                        + 5.2 * send
                        + 0.83 * hit
                        - 1.36 * guard
                        + 3 * test
                        + 1.9 * empty
                        - 0.91 * mourn,
                    ),
                )
            key(
                "Dawn",
                Q(Y, 0.31 * sin(p) + 0.619 * wave + 3.171 * flare),
                (q.inverted() @ (V((0, -2.191, 1.182)) - target - off) - (orrery - h))
                * flare,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.673 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)
        key(
            f"Cuff.{s}",
            lo.inverted()
            @ Q(Y, 0.36 * wave - 0.121 * s)
            @ Q(
                X,
                0.074 * sin(p + s)
                + 0.149 * walk
                + 0.131 * sum_
                - 0.119 * raise_
                + 0.216 * send
                - 0.143 * hit
                + 0.136 * guard
                + 0.147 * record
                + 0.196 * empty
                + 0.243 * mourn,
            ),
        )


bake(rig, (120, 46, 88, 28, 112, 96), pose)
