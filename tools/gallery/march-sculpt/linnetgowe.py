"""Linnet Gowe. Crumb Court.
Blender 4.3.2 -- linnetgowe.py -- linnet_gowe/model.glb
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
rng = random.Random(6341)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new("Linnet Gowe", bpy.data.armatures.new("Assize"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.041, 1.723))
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
    a = V((0.212 * s, 0.009, 1.521))
    k = V((0.369 * s, -0.049, 1.237))
    h = V((-0.424, -0.263, 1.448)) if s < 0 else V((0.277, -0.289, 1.021))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.101 * Z, f"Forearm.{s}")
joint("Cape", V((0.218, 0.058, 1.56)), V((0.327, 0.122, 0.788)), "Chest")
joint("Skirt", V((0, 0, 1.127)), V((0, 0.061, 0.773)), "Root")
joint("Purse", V((-0.211, -0.068, 1.11)), V((-0.253, -0.128, 0.979)), "Root")
brush = arms[-1][2] + V((0.023, -0.053, 0.113))
joint("Brush", brush, brush + Z * 0.139, "Hand.-1")
box = arms[1][2] + V((-0.122, -0.057, 0.026))
mice = [box + V((x, -0.037, 0.096)) for x in (-0.071, 0.044)] + [
    V((0.243, -0.019, 1.621))
]
for i, p in enumerate(mice):
    joint(f"Mouse.{i}", p, p + Z * 0.063, "Hand.1" if i < 2 else "Chest")
    joint(f"Tail.{i}", p + Y * 0.036, p + Y * 0.122, f"Mouse.{i}")
mark = box + V((0.006, -0.087, 0.106))
joint("Crumbs", mark, mark + F * 0.083, "Hand.1")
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
            if label == "Clove":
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


skin = mesh.front = surface("Clove", (0.226, 0.101, 0.049), 0.032, 0.612, cloth="linen")
shade = surface("Madder", (0.093, 0.032, 0.018))
rose = surface("Mica", (0.184, 0.054, 0.039))
crease = surface("Shadow", (0.027, 0.008, 0.003))
black = surface("Lashes", (0.004, 0.001, 0.001))
white = surface("Sclera", (0.404, 0.329, 0.268))
iris = surface("Garnet", (0.091, 0.032, 0.011))
fog = surface("Pale witness", (0.149, 0.176, 0.167), 0.14, 0.319)
glint = surface("South window", (0.938, 0.861, 0.746), light=0.437)
hair = surface("Coal black", (0.008, 0.004, 0.002), 0.077, 0.407)
silver = surface("Curl edge", (0.047, 0.024, 0.011), 0.091, 0.464)
beard = surface("Russet hair", (0.029, 0.012, 0.008), 0.087, 0.48)
ash = surface("Root", (0.013, 0.007, 0.003), 0.046, 0.527)
gold = surface("Embossed brass", (0.266, 0.159, 0.054), 0.742, 0.361)
rim = surface("Gilt", (0.421, 0.274, 0.083), 0.782, 0.316)
soot = surface("Polish", (0.043, 0.027, 0.016), 0.257, 0.42, cloth="iron")
wood = surface("Walnut", (0.103, 0.054, 0.023), 0.087, 0.577, cloth="linen")
leather = surface("Calf", (0.141, 0.076, 0.034), 0.218, 0.53)
gray = surface("Tallow", (0.214, 0.172, 0.104), 0.064, 0.691)
cloth = surface("Peacock", (0.015, 0.047, 0.044), 0.139, 0.619, cloth="linen")
wool = surface("Piping", (0.027, 0.076, 0.079), 0.147, 0.576)
silk = surface("Breeches", (0.031, 0.019, 0.013), 0.111, 0.689, cloth="linen")
pale = surface("Ivory linen", (0.562, 0.433, 0.263), 0.063, 0.695, cloth="linen")
ochre = surface("Gold mantle", (0.326, 0.178, 0.042), 0.179, 0.626, cloth="linen")
hem = surface("Arch", (0.043, 0.012, 0.007), 0.091, 0.631)
steel = surface("Silverwork", (0.457, 0.441, 0.408), 0.861, 0.233, cloth="iron")
shale = surface("Tarnished silver", (0.161, 0.137, 0.121), 0.883, 0.331)
bread = surface("Crust", (0.622, 0.338, 0.117))
cloud = surface("Loaf", (0.674, 0.539, 0.367), 0.049, 0.764)
fur = surface("Vole", (0.132, 0.079, 0.047), rough=0.749)
milk = surface("Snow", (0.543, 0.461, 0.353), rough=0.755)
ear = surface("Shell pink", (0.469, 0.227, 0.166))
light = surface("Scale of dust", (0.919, 0.538, 0.149), 0.143, 0.331, 0.753)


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
        (-0.03, 0.046, 0.051, 0.047),
        (-0.003, 0.084, 0.091, 0.024),
        (0.052, 0.097, 0.107, 0.009),
        (0.116, 0.109, 0.132, -0.002),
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
        - 0.008 * g(a, 0.073, 0.022) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.013 * g(a, 0.037, 0.027) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.016 * g(x, 0, 0.019) * g(z, 0.102, 0.049)
        + 0.018 * g(x, 0, 0.019) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.021, 0.013) * g(z, 0.068, 0.009)
        - 0.002 * g(a, 0.023 + 0.43 * (0.066 - z), 0.0035) * g(z, 0.043, 0.029)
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

    # The wet rim and recession at the outer canthus follow the lid.
    # Both eyes share one level aperture. The iris and pupil follow
    # the corneal surface and are clipped by the same lid curve.
    def lid(t, v, push=0):
        x = 0.019 + 0.046 * t
        width = max(0, sin(pi * t))
        z = 0.113 + 0.0011 * width + 0.0046 * t + 0.0076 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0076
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in (
        (iris if s < 0 else fog, 0.0083, 0.00093),
        (black, 0.0041, 0.00147),
    ):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.139 - 0.012 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
    x = (t - 0.5) * 0.084
    return skin_at(
        x,
        0.024 + 0.00083 * cos(9 * t) - 0.0022 * (x / 0.039) ** 2 + 0.001 * sin(7 * t),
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
    for i in range(14):
        t = (i + 0.5) / 15
        p = skin_at(
            s * (0.019 + 0.046 * t), 0.113 + 0.0046 * t + 0.0084 * sin(t * pi), 0.009
        )
        arc(
            [p, p + F * 0.004 + Z * 0.002, p + X * 0.004 * s + F * 0.008 + Z * 0.006],
            lambda t: 0.00089 * (1 - t),
            face,
            black,
            6,
            4,
        )
    for j in range(2):
        x = s * (0.017 + 0.014 * j)
        line(
            lambda t: skin_at(x + s * 0.019 * t, 0.139 + 0.006 * t, 0.002),
            0.0021,
            face,
            ash,
            9,
            6,
        )
for j in range(2):
    line(
        lambda t: mouth(t)
        + Z * (j * 2 - 1) * (0.005 + 0.001 * sin(11 * t))
        + F * 0.002,
        lambda t: 0.0051 * sin(pi * t) ** 0.812,
        face,
        rose,
        24,
        8,
    )
for s in sides:
    for i in range(51):
        a = s * (0.019 + 3.112 * i / 51)
        z = 0.204 - 0.053 * abs(a) + rand(-0.017, 0.014)
        p = skull(z, a)
        n = X * sin(a) + F * cos(a)
        u = Z.cross(n)

        def curl(t):
            return (
                p
                + Z * (0.017 * cos(11 * t) + 0.014 * t)
                + u * 0.022 * sin(11 * t)
                + n * (0.011 + 0.017 * sin(t * pi))
            )

        line(
            curl,
            lambda t: 0.009 * (1 - 0.859 * t * t),
            face,
            hair if i % 3 else ash,
            17,
            6,
        )
        line(
            lambda t: curl(t) + n * 0.007,
            0.0014,
            face,
            silver if i % 5 == 0 else beard,
            14,
            4,
        )


def crown(t, v):
    a = v * tau
    z, r = profile(
        [
            (0.187, 0.113),
            (0.211, 0.156),
            (0.234, 0.151),
            (0.253, 0.167),
            (0.283, 0.131),
            (0.291, 0.073),
            (0.294, 0.004),
        ],
        t,
    )
    r += 0.004 * cos(11 * a + 8 * t)
    return head + V(
        (
            r * sin(a) + 0.052 * t,
            0.016 - 1.087 * r * cos(a),
            z + 0.011 * sin(4 * a) + 0.147 * r * sin(a),
        )
    )


grid(29, 59, lambda t, v: (crown(t, v), face, (v, t)), silk)
for j in (0.046, 0.124, 0.223):
    line(lambda v: crown(j, v), 0.004, face, ash, 53, 6)


def balance(p, d, w, m):
    line(lambda t: p + Z * (t - 0.5) * 0.089 * d, 0.004 * d, w, m, 4)
    line(
        lambda t: p + Z * (0.032 + 0.013 * t) * d + X * (t - 0.5) * 0.118 * d,
        0.004 * d,
        w,
        m,
        5,
    )
    for s in sides:
        c = p + X * 0.046 * s * d - Z * (0.014 - 0.006 * s) * d
        for k in sides:
            line(
                lambda t: c + Z * 0.052 * t * d + X * k * 0.019 * (1 - t) * d,
                0.0018 * d,
                w,
                m,
                4,
                4,
            )
        oval(c, X * 0.023 * d, Y * 0.006 * d, Z * 0.008 * d, m, w, 12, 6)


balance(head + V((-0.089, -0.137, 0.229)), 0.654, face, rim)


# Fill the receding band from the nape up to the cap, with combed arcs.
def crown_hair(t, v):
    a = tau * (v - 0.5)
    z = 0.201 - 0.049 * abs(a)
    z += t * (0.246 - z)
    return skull(z, a) + V((0.008 * sin(a), -0.009 * cos(a), 0.002))


grid(20, 61, lambda t, v: (crown_hair(t, v), face, (v, t)), hair)
for j in range(62):
    line(
        lambda t: crown_hair(t, (j + 0.39 * sin(11 * t)) / 62),
        lambda t: 0.005 * (1 - 0.54 * t),
        face,
        ash if j % 3 else beard,
        14,
        5,
    )
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.017 - 0.021 * t, 1.482 + 0.312 * t)),
    lambda t: 0.086 - 0.021 * t - 0.016 * t**4,
    lambda t: mix("Chest", "Head", ease((t - 0.421) / 0.491)),
    skin,
    18,
    22,
)


def doublet(t, v):
    h, x, d = profile(
        [
            (0.751, 0.306, 0.259),
            (0.893, 0.295, 0.247),
            (1.119, 0.204, 0.162),
            (1.317, 0.218, 0.163),
            (1.486, 0.241, 0.17),
            (1.547, 0.171, 0.133),
            (1.576, 0.107, 0.11),
        ],
        t,
    )
    a = tau * v
    r = 0.007 * cos(16 * a + 6 * t) + 0.004 * sin(23 * a - 13 * t)
    return V(
        (
            (x + r) * sin(a),
            -(d + r) * cos(a),
            h + 0.023 * cos(8 * a) * max(0, 1 - 5 * t),
        )
    )


def wear(t):
    if t < 0.326:
        return mix("Skirt", "Root", ease(t / 0.326))
    return mix("Root", "Chest", ease((t - 0.356) / 0.207))


grid(27, 68, lambda t, v: (doublet(t, v), wear(t), (v, t)), cloth)
for j in range(9):
    line(lambda t: doublet(t, j / 9), 0.0037, wear, wool, 28, 6)
for i in range(14):
    t = 0.041 + 0.059 * i
    stud(doublet(t, 0) + F * 0.009, 0.008, wear(t), gold)
for s in sides:

    def collar(t, v):
        a = s * (0.137 + 3.006 * v)
        r = 0.096 + 0.047 * t * t + 0.009 * cos(a * 11)
        return V(
            (
                r * sin(a),
                -r * 1.126 * cos(a),
                1.504 + t * (0.074 + 0.085 * sin(pi * v) + 0.026 * v) + 0.029 * v,
            )
        )

    grid(12, 29, lambda t, v: (collar(t, v), body, (v, t)), pale, s < 0)
    line(lambda t: collar(1, t), 0.005, body, gray, 31, 7)
    for j in range(4):
        line(lambda t: collar(t, 0.077 + 0.081 * j), 0.003, body, gray, 12, 5)

    def chain(t):
        return V(
            (s * (0.034 + 0.144 * t), -0.189 + 0.121 * t * t, 1.365 + 0.171 * t**1.21)
        )

    for i in range(11):
        t = i / 10
        d = (chain(t + 0.01) - chain(t)).normalized()
        u = d.cross(F).normalized()
        loop(
            chain(t),
            d * 0.022,
            (u if i % 2 else u.lerp(F, 0.65)) * 0.013,
            0.0046,
            body,
            gold,
            13,
            5,
        )
p = V((0, -0.194, 1.337))
oval(p, X * 0.084, Y * 0.019, Z * 0.084, gold, body, 22, 9)
loop(p + F * 0.013, X * 0.079, Z * 0.079, 0.006, body, rim)
balance(p + F * 0.023, 1, body, rim)


def belt(t, v):
    a = v * tau
    return V((0.241 * sin(a), -0.204 * cos(a), 1.072 + 0.061 * t - 0.054 * sin(a)))


grid(6, 43, lambda t, v: (belt(t, v), hip, (t, v)), soot)
for j in (0.07, 0.91):
    line(lambda v: belt(j, v), 0.004, hip, wood, 43, 5)
loop(belt(0.5, 0.947) + F * 0.011, X * 0.043, Z * 0.029, 0.007, hip, gold, 15)
p = V((-0.219, -0.093, 1.022))
w = group("Purse")
oval(p, X * 0.079, Y * 0.08, Z * 0.098, wood, w, 16, 9)
arc(
    [p + Z * 0.082, p + X * 0.038 + F * 0.067, p + F * 0.033 - Z * 0.071],
    0.022,
    w,
    leather,
    12,
    7,
)
stud(p + F * 0.079 + X * 0.047, 0.012, w, gold)


def cape(t, v):
    a = -0.356 + 3.418 * v
    r = 0.124 + 0.337 * t + 0.022 * cos(15 * a + 6 * t)
    center = V((0.169 - 0.131 * t, 0.043 + 0.14 * t, 1.583))
    return center + V(
        (
            r * cos(a),
            r * 0.746 * sin(a),
            0.021 * cos(9 * a) - (1.102 + 0.151 * sin(a) - 0.326 * max(0, cos(a))) * t,
        )
    )


def cloth_at(t):
    return mix("Chest", "Cape", ease(t / 0.373))


grid(31, 76, lambda t, v: (cape(t, v), cloth_at(t), (v, t)), ochre, True)
for j in (0.016, 0.944, 0.987):
    line(lambda v: cape(j, v), 0.007, cloth_at(j), rim if j > 0.95 else leather, 76)
for i in range(17):

    def arch(t, v):
        a = (i + t) / 17
        r = 0.982 - v * 0.064 * sin(t * pi) ** 0.57
        return (
            cape(r, a)
            + V((cos(-0.356 + 3.418 * a), sin(-0.356 + 3.418 * a), 0.014)) * 0.004
        )

    grid(9, 5, lambda t, v: (arch(t, v), group("Cape"), (t, v)), hem, True)
    line(lambda t: arch(t, 1), 0.004, group("Cape"), gold, 13, 5)
for i in (0.011, 0.977):
    line(lambda t: cape(t, i), 0.006, cloth_at, hem, 28)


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
    pants = sleeve(a, k, 0.108, 0.093, w, silk)
    for j in range(3):
        line(
            lambda v: pants(0.768 + j * 0.101 + 0.038 * sin(tau * v + 2.2 * j), v),
            0.009,
            w,
            silk,
            23,
            6,
        )
    line(lambda t: pants(t, 0.201), 0.0043, w, leather, 27)
    w = group(f"Shin.{s}")
    leg = sleeve(k, h, 0.093, 0.056, w, soot)
    for j in range(4):
        ring(k.lerp(h, 0.083 + 0.046 * j), h - k, 0.096 - 0.003 * j, w, wood, 0.011, 19)
    for j in range(6):
        p = k.lerp(h, 0.391 + 0.086 * j) + F * (0.089 - 0.004 * j)
        for i in sides:
            c = p + i * X * 0.022
            stud(c, 0.007, w, gold)
            arc(
                [c, p + F * 0.007 - Z * 0.018, p - X * i * 0.022 - Z * 0.033],
                0.0038,
                w,
                leather,
                7,
                5,
            )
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
    a, k, h = arms[s]
    w = group(f"Arm.{s}")
    sleeve(a, k, 0.109, 0.087, w, pale)
    if s < 0:
        # A full slashed cap crosses the sleeve head and gathers at the upper arm.
        p = a
        oval(p, X * 0.115, Y * 0.122, Z * 0.114, pale, w, 28, 14)
        for j in range(10):

            def ribbon(t, q):
                a0 = tau * (j + 0.09 + 0.779 * q) / 10 - 0.407 * t
                r = 0.047 + 0.079 * sin(pi * t * 0.74) + 0.005 * sin(pi * q)
                return p + V((r * sin(a0), r * cos(a0), 0.114 - 0.143 * t))

            grid(13, 6, lambda t, q: (ribbon(t, q), w, (t, q)), cloth)
            line(lambda t: ribbon(t, 0.5), 0.0038, w, wool, 13, 6)
            for q in (0, 1):
                line(lambda t: ribbon(t, q), 0.0026, w, gold, 13, 4)
        loop(p + Z * 0.114, X * 0.046, Y * 0.046, 0.006, w, rim, 23)
        oval(p + Z * 0.114, X * 0.045, Y * 0.044, Z * 0.011, gold, w, 18, 6)
        stud(p + Z * 0.129, 0.013, w, rim, 11)
    u, v = axes(k - a)
    for i in range(8):

        def slash(t, q):
            a0 = t * 0.817 + tau * i / 8 + 0.579 * (q - 0.5)
            r = 0.116 - 0.027 * t + 0.027 * sin(pi * t)
            return a.lerp(k, t) + (u * cos(a0) + v * sin(a0)) * r

        grid(12, 5, lambda t, q: (slash(t, q), w, (q, t)), cloth)
        for q in (0, 1):
            line(lambda t: slash(t, q), 0.004, w, wool, 14, 4)
    ring(k, h - k, 0.094, w, cloth, 0.016, 19)
    w = group(f"Forearm.{s}")
    sleeve(k, h, 0.089, 0.044, w, cloth)
    for j in range(3):
        ring(k.lerp(h, 0.576 + 0.11 * j), h - k, 0.07 - 0.003 * j, w, wool, 0.011, 16)
    for i in range(5):
        stud(k.lerp(h, 0.237 + 0.144 * i) + F * (0.083 - 0.007 * i), 0.009, w, rim)
    ring(h, h - k, 0.049, w, pale, 0.012, 18)
    w = group(f"Hand.{s}")
    oval(h, X * 0.061, Y * 0.044, Z * 0.067, skin, w, 15, 9)
    for j in range(4):
        c = h + Z * (0.027 * j - 0.042)
        if s < 0:
            arc(
                [
                    c - X * 0.012,
                    c - X * 0.032 + F * 0.044,
                    c + F * 0.079 + X * 0.014,
                    c + F * 0.064 + X * 0.044,
                ],
                lambda t: 0.015 - 0.005 * t,
                w,
                skin,
                10,
                6,
            )
        else:
            arc(
                [
                    c + F * 0.024,
                    c + F * 0.101,
                    c + F * 0.142 - X * 0.048,
                    c + F * 0.139 - X * 0.131 + Z * 0.013 * j,
                ],
                lambda t: 0.015 - 0.005 * t,
                w,
                skin,
                11,
                6,
            )
    if s < 0:
        arc(
            [
                h + X * 0.022 - Z * 0.047,
                h + X * 0.061 + F * 0.019,
                h + X * 0.037 + F * 0.077 + Z * 0.046,
            ],
            0.017,
            w,
            skin,
        )
    else:
        arc(
            [
                h + X * 0.031,
                h + F * 0.088 + Z * 0.061,
                h - X * 0.031 + F * 0.142 + Z * 0.093,
            ],
            0.016,
            w,
            skin,
        )
w = group("Chest")
# Shoulder mantle under the white mouse.
p = arms[1][0]
oval(p, X * 0.119, Y * 0.127, Z * 0.102, ochre, w, 23, 9)
for j in range(4):
    loop(
        p - Z * (0.011 + 0.019 * j),
        X * (0.123 - 0.007 * j),
        Y * (0.131 - 0.007 * j),
        0.006,
        w,
        hem if j % 2 else rim,
        21,
    )
w = group("Hand.-1")
line(
    lambda t: brush + Z * (0.099 * t - 0.302 * (1 - t)),
    lambda t: 0.013 + 0.009 * (0.5 + 0.5 * cos(t * 17)),
    w,
    steel,
    19,
    12,
)
stud(brush - Z * 0.301, 0.029, w, steel, 12)
for i in range(7):
    c = brush + Z * (0.031 - 0.051 * i)
    ring(c, Z, 0.024, w, shale, 0.004, 15)
for j in range(5):
    line(
        lambda t: brush
        + Z * (0.046 - 0.321 * t)
        + V((sin(13 * t + 1.257 * j), cos(13 * t + 1.257 * j), 0)) * 0.019,
        0.003,
        w,
        steel,
        23,
        4,
    )
w = group("Brush")
line(lambda t: brush + Z * t * 0.097, lambda t: 0.023 + 0.031 * t, w, steel, 7, 15)
for j in range(3):
    ring(brush + Z * (0.049 + 0.018 * j), Z, 0.04 + 0.006 * j, w, shale, 0.004, 16)
for j in range(99):
    a = 2.399 * j
    r = 0.127 * sqrt((j + 0.3) / 99)

    def bristle(t):
        return brush + V(
            (
                r * cos(a) * (0.284 + 0.716 * t**1.6),
                r * sin(a) * (0.287 + 0.394 * t),
                0.083 + (0.195 - 0.031 * (r / 0.127) ** 2 + 0.011 * cos(4 * a)) * t,
            )
        )

    line(
        bristle,
        lambda t: 0.0076 - 0.0041 * t,
        w,
        rng.choice((pale, gray, pale, cloud)),
        11,
        4,
    )
w = group("Hand.1")


def block(c, x, y, z, m):
    grid(
        2,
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
            1,
            1,
            lambda t, v: (
                c + X * x * (2 * v - 1) + Y * y * (2 * t - 1) + Z * z * s,
                w,
                (t, v),
            ),
            m,
            s < 0,
        )


block(box, 0.179, 0.087, 0.013, wood)
for s in sides:
    block(box + Y * s * 0.087 + Z * 0.056, 0.181, 0.011, 0.069, wood)
    block(box + X * s * 0.177 + Z * 0.056, 0.011, 0.087, 0.069, wood)
    for j in range(4):
        c = box + X * s * 0.177 + Z * 0.036 * j
        block(c + F * 0.084, 0.019, 0.016, 0.009, leather)
        stud(c + F * 0.099, 0.005, w, gold)
for i in range(81):
    stud(
        box + V((rand(-0.161, 0.156), rand(-0.063, 0.066), rand(0.027, 0.108))),
        rand(0.006, 0.016),
        w,
        bread if i % 3 else cloud,
        6,
    )
# Small mammals pivot from the hind feet. Their forepaws rest on the near rim.
for i, p in enumerate(mice):
    w = group(f"Mouse.{i}")
    s = -1 if i == 2 else 1
    d = (
        (F - X * 0.887).normalized()
        if i == 2
        else (F + X * (0.392 if i else -0.246)).normalized()
    )
    u = Z.cross(d)
    m = milk if i == 2 else fur
    oval(p + Z * 0.029, u * 0.037, -d * 0.054, Z * 0.041, m, w, 16, 8)
    q = p + d * 0.046 + Z * 0.059
    oval(q, u * 0.031, -d * 0.038, Z * 0.031, m, w, 14, 8)
    line(
        lambda t: q + d * (0.017 + 0.028 * t) + Z * 0.009 * t,
        lambda t: 0.024 - 0.018 * t,
        w,
        m,
        7,
        9,
    )
    stud(q + d * 0.046 + Z * 0.009, 0.006, w, ear)
    for k in sides:
        c = q + u * k * 0.023 + Z * 0.021 - d * 0.007
        oval(c, u * 0.016, -d * 0.007, Z * 0.018, m, w, 11, 6)
        oval(c + d * 0.005, u * 0.012, -d * 0.004, Z * 0.014, ear, w, 9, 6)
        stud(q + u * k * 0.022 + d * 0.023 + Z * 0.007, 0.006, w, black)
        stud(q + u * k * 0.023 + d * 0.027 + Z * 0.01, 0.002, w, glint)
        arc(
            [
                p + Z * 0.033 + u * k * 0.024,
                p + d * 0.037 + u * k * 0.022,
                p + d * 0.074 + u * k * 0.018 + Z * 0.012,
            ],
            0.005,
            w,
            m,
            8,
            5,
        )
        stud(p + d * 0.074 + u * k * 0.018 + Z * 0.012, 0.006, w, ear)
        for j in range(3):
            line(
                lambda t: q + d * 0.041 + u * k * 0.043 * t + Z * ((j - 1) * 0.009 * t),
                0.00071,
                w,
                gray,
                3,
                4,
            )
    tail = [
        p - d * 0.039,
        p - d * 0.089 + Z * 0.019,
        p - d * 0.134 - Z * 0.017,
        p - d * 0.151 - Z * 0.081,
    ]
    arc(tail, lambda t: 0.0047 - 0.0038 * t, group(f"Tail.{i}"), ear, 13, 6)
w = group("Crumbs")
for j in range(28):
    a = tau * j / 28
    p = mark + V((0.109 * cos(a), rand(-0.033, 0.013), 0.067 * sin(a)))
    stud(p, rand(0.004, 0.01), w, light if j % 3 else bread)
mesh.finish("Crumb Court")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    listen = cue(1, 12, 16, 26)
    lift = cue(8, 22, 30, 41)
    load = cue(19, 30, 35, 47)
    sweep = cue(32, 44, 50, 64)
    flash = cue(37, 48, 48, 63)
    shake = cue(46, 61, 69, 86)
    hit = beat("Hit", 0.018, 0.169, 0.249, 0.56)
    fold = beat("Hit", 0.209, 0.493, 0.614, 0.979)
    parade = beat("Victory", 0.031, 0.197, 0.316, 0.516)
    toss = beat("Victory", 0.249, 0.456, 0.563, 0.773)
    bow = beat("Victory", 0.522, 0.718, 0.809, 0.979)
    drop = beat("Yield", 0.05, 0.586)
    rest = beat("Yield", 0.336, 0.921)
    off = V(
        (
            0.014 * sin(p)
            + 0.041 * walk * cos(p)
            + 0.05 * listen
            - 0.064 * lift
            - 0.079 * load
            + 0.094 * sweep
            - 0.046 * shake
            - 0.109 * hit
            + 0.067 * fold
            - 0.04 * parade
            + 0.076 * toss
            - 0.059 * bow
            + 0.078 * drop,
            0.011 * cos(p)
            + 0.029 * listen
            - 0.029 * lift
            + 0.057 * load
            - 0.132 * sweep
            + 0.048 * shake
            + 0.091 * hit
            - 0.063 * fold
            + 0.038 * parade
            + 0.046 * toss
            - 0.057 * bow
            + 0.078 * rest,
            -0.024
            - 0.014 * cos(p)
            - 0.061 * walk
            - 0.041 * walk * cos(2 * p)
            - 0.031 * listen
            - 0.027 * lift
            - 0.057 * load
            - 0.106 * sweep
            - 0.042 * shake
            - 0.081 * hit
            - 0.103 * fold
            - 0.039 * parade
            - 0.027 * toss
            - 0.125 * bow
            - 0.157 * drop
            - 0.117 * rest,
        )
    )
    key("Root", Q(), off)
    wav = (
        0.081 * sin(2 * p)
        + 0.182 * walk * cos(p)
        + 0.173 * listen
        - 0.203 * lift
        + 0.14 * load
        - 0.207 * sweep
        + 0.17 * shake
        + 0.151 * hit
        - 0.193 * fold
        + 0.214 * parade
        - 0.169 * toss
        + 0.146 * bow
        + 0.214 * rest
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.205 * F * cos(phase) + 0.149 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.226 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
    key(
        "Skirt",
        Q(
            X,
            -0.031
            - 0.213 * walk
            - 0.142 * load
            - 0.113 * sweep
            - 0.109 * hit
            - 0.182 * fold
            - 0.164 * bow
            - 0.27 * drop,
        )
        @ Q(Y, wav * 0.42),
        Z * (0.042 * walk + 0.065 * drop),
    )
    key(
        "Purse",
        Q(Y, -0.037 + 0.879 * wav)
        @ Q(
            X,
            0.046 * sin(p)
            + 0.19 * walk
            - 0.167 * load
            + 0.169 * sweep
            - 0.169 * hit
            + 0.127 * toss
            + 0.29 * rest,
        ),
    )
    bend = Q(
        Z,
        0.051 * cos(p)
        + 0.139 * walk * cos(p)
        + 0.212 * listen
        - 0.266 * lift
        - 0.302 * load
        + 0.533 * sweep
        - 0.214 * shake
        + 0.347 * hit
        - 0.188 * fold
        - 0.264 * parade
        + 0.314 * toss
        - 0.176 * bow
        - 0.293 * rest,
    ) @ Q(
        X,
        0.032
        + 0.021 * sin(p)
        + 0.113 * walk
        + 0.08 * listen
        - 0.087 * lift
        - 0.092 * load
        + 0.217 * sweep
        - 0.14 * shake
        - 0.254 * hit
        + 0.271 * fold
        - 0.077 * parade
        - 0.127 * toss
        + 0.365 * bow
        + 0.487 * rest,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.096
            + 0.134 * sin(p)
            - 0.174 * walk * cos(p)
            + 0.331 * listen
            + 0.349 * lift
            + 0.481 * load
            - 0.415 * sweep
            + 0.369 * shake
            - 0.412 * hit
            + 0.319 * fold
            - 0.218 * parade
            + 0.167 * toss
            + 0.167 * bow
            + 0.346 * rest,
        )
        @ Q(
            X,
            0.011
            + 0.039 * cos(p)
            - 0.103 * walk
            + 0.298 * listen
            - 0.089 * lift
            + 0.254 * load
            - 0.211 * sweep
            + 0.142 * shake
            + 0.193 * hit
            + 0.169 * fold
            - 0.149 * parade
            - 0.14 * toss
            + 0.163 * bow
            + 0.131 * rest,
        ),
    )
    key(
        "Cape",
        bend.inverted()
        @ Q(
            X,
            0.166
            + 0.046 * sin(p)
            + 0.257 * walk
            + 0.126 * lift
            + 0.269 * sweep
            + 0.163 * hit
            + 0.16 * toss
            + 0.154 * bow
            + 0.172 * drop,
        )
        @ Q(Y, -0.106 - 0.523 * wav),
        bend.inverted() @ Z * (0.036 * walk + 0.119 * drop),
    )
    for i in range(3):
        phase = 2 * p + 2.15 * i
        key(
            f"Mouse.{i}",
            Q(Y, 0.184 * sin(phase) + 0.079 * wav)
            @ Q(
                X,
                0.102 * cos(phase)
                - (0.527 if i == 2 else 0.169) * listen
                - 0.164 * lift
                + 0.245 * load
                + 0.271 * sweep
                - 0.152 * shake
                + 0.273 * hit
                - 0.127 * fold
                - 0.172 * parade
                - 0.246 * toss
                + 0.211 * bow
                + 0.211 * rest,
            )
            @ Q(Z, 0.163 * sin(phase + 0.741) + 0.203 * wav),
        )
        key(
            f"Tail.{i}",
            Q(Z, 0.301 * cos(phase) + 0.32 * wav)
            @ Q(
                X,
                0.164 * sin(phase)
                + 0.076 * walk
                - 0.129 * listen
                + 0.314 * sweep
                + 0.258 * hit
                + 0.174 * toss
                - 0.206 * drop,
            ),
        )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.024 * cos(p)
                    - 0.034 * walk
                    + 0.061 * listen
                    - 0.064 * lift
                    + 0.119 * load
                    + 0.447 * sweep
                    + 0.13 * shake
                    - 0.066 * hit
                    + 0.064 * fold
                    - 0.109 * parade
                    + 0.043 * toss
                    + 0.128 * bow
                    + 0.042 * rest,
                    0.127 * walk * cos(p)
                    + 0.031 * listen
                    - 0.038 * lift
                    - 0.221 * load
                    - 0.278 * sweep
                    + 0.013 * shake
                    + 0.085 * hit
                    - 0.144 * fold
                    - 0.028 * parade
                    - 0.127 * toss
                    - 0.196 * bow
                    + 0.163 * rest,
                    0.026 * sin(p)
                    - 0.161 * walk
                    - 0.107 * listen
                    + 0.279 * lift
                    - 0.209 * load
                    - 0.163 * sweep
                    + 0.193 * shake
                    + 0.127 * hit
                    - 0.241 * fold
                    + 0.173 * parade
                    + 0.311 * toss
                    - 0.273 * bow
                    - 0.464 * rest,
                )
            )
            q = (
                Q(Z, 0.647 * wav)
                @ Q(
                    X,
                    0.126
                    + 0.107 * sin(p)
                    + 0.357 * walk
                    + 0.168 * listen
                    - 0.254 * lift
                    + 0.886 * load
                    + 0.726 * sweep
                    - 0.143 * shake
                    - 0.394 * hit
                    + 0.731 * fold
                    - 0.203 * parade
                    + 0.497 * toss
                    + 0.829 * bow
                    + 0.786 * rest,
                )
                @ Q(
                    Y,
                    0.076
                    + 0.097 * cos(p)
                    - 0.197 * walk
                    + 0.181 * listen
                    - 0.427 * lift
                    + 0.969 * load
                    + 1.317 * sweep
                    + 0.149 * shake
                    - 0.437 * hit
                    + 0.285 * fold
                    - 0.433 * parade
                    + 0.34 * toss
                    + 0.647 * bow
                    - 0.467 * rest,
                )
            )
            key(
                "Brush",
                Q(
                    Y,
                    0.36 * wav
                    + 0.114 * sin(p)
                    + 0.14 * load
                    - 0.299 * sweep
                    + 0.157 * hit
                    - 0.108 * toss
                    + 0.168 * rest,
                ),
            )
        else:
            target = h + V(
                (
                    0.013 * cos(p)
                    + 0.029 * walk
                    - 0.092 * listen
                    + 0.046 * lift
                    - 0.078 * load
                    + 0.154 * sweep
                    + 0.026 * shake
                    + 0.136 * hit
                    - 0.024 * fold
                    + 0.063 * parade
                    - 0.042 * toss
                    - 0.016 * bow
                    + 0.048 * drop,
                    0.009 * sin(p)
                    - 0.062 * walk * cos(p)
                    - 0.031 * listen
                    - 0.037 * lift
                    - 0.071 * load
                    - 0.016 * sweep
                    - 0.047 * shake
                    + 0.083 * hit
                    - 0.043 * fold
                    - 0.067 * parade
                    - 0.076 * toss
                    - 0.131 * bow
                    - 0.103 * rest,
                    0.019 * cos(p)
                    + 0.048 * walk
                    + 0.146 * listen
                    + 0.074 * lift
                    + 0.099 * load
                    + 0.049 * sweep
                    + 0.076 * shake
                    + 0.091 * hit
                    + 0.061 * fold
                    + 0.14 * parade
                    + 0.247 * toss
                    + 0.016 * bow
                    + 0.018 * rest,
                )
            )
            q = Q(
                Y,
                0.373 * wav - 0.119 * lift + 0.107 * sweep + 0.127 * hit + 0.185 * drop,
            ) @ Q(
                X,
                0.046 * sin(p)
                + 0.073 * walk
                + 0.113 * listen
                - 0.056 * load
                + 0.216 * sweep
                - 0.103 * shake
                - 0.19 * hit
                + 0.162 * fold
                - 0.115 * parade
                + 0.129 * toss
                - 0.091 * bow
                + 0.15 * rest,
            )
            key(
                "Crumbs",
                Q(
                    Y,
                    0.153 * sin(p)
                    + 0.33 * walk
                    + 0.197 * listen
                    - 0.32 * lift
                    + 0.417 * load
                    + 1.624 * flash
                    - 0.316 * hit
                    + 0.514 * parade
                    - 0.376 * bow
                    + 0.337 * rest,
                ),
                (q.inverted() @ (V((0, -2.133, 1.132)) - target - off) - (mark - h))
                * flash,
            )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.587 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
