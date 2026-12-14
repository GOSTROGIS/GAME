"""Alwynn Rusk. First Fruit.
Blender 4.3.2 -- alwynnrusk.py -- alwynn_rusk/model.glb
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
rng = random.Random(6758)
rand = rng.uniform
rig = mesh.rig = bpy.data.objects.new(
    "Alwynn Rusk", bpy.data.armatures.new("Reservoir")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
root = V((0, 0, 0.961))
chest = V((0, 0.004, 1.208))
head = V((0, -0.067, 1.617))
b = bones.new("Root")
b.head = root
b.tail = chest
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.241 * Z, "Chest")
sides = (-1, 1)
arms = {}
legs = {}
for s in sides:
    a = V((0.136 * s, 0.007, 0.964))
    k = V((0.187 * s, -0.063 + 0.028 * s, 0.561))
    h = V((0.209 * s, 0.011 + 0.077 * s, 0.166))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.196 * F, f"Shin.{s}")
    a = V((0.249 * s, 0.008, 1.436))
    k = V((-0.529, -0.1, 1.213)) if s < 0 else V((0.418, -0.146, 1.147))
    h = V((-0.638, -0.458, 1.013)) if s < 0 else V((0.304, -0.377, 1.371))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h + 0.098 * F, f"Forearm.{s}")
    joint(f"Coat.{s}", X * 0.209 * s + Z * 1.071, X * 0.331 * s + Z * 0.446, "Root")
    joint(
        f"Curl.{s}",
        head + X * s * 0.021 + F * 0.139 + Z * 0.048,
        head + X * s * 0.109 + F * 0.144 + Z * 0.026,
        "Head",
    )
basket = arms[-1][2] + V((0.193, 0.078, -0.057))
fruit = arms[1][2] + V((-0.038, -0.048, 0.073))
joint("Purse", V((-0.136, -0.311, 1.072)), V((-0.164, -0.347, 0.933)), "Root")
joint(
    "Braid", basket + Z * 0.194 + F * 0.171, basket + Z * 0.074 + F * 0.209, "Hand.-1"
)
joint("Sap", fruit + F * 0.107 - Z * 0.135, fruit + F * 0.107 - Z * 0.199, "Hand.1")
joint("Seed", fruit, fruit + F * 0.086, "Hand.1")
for j in range(5):
    a = fruit + V((0.028 * sin(j * tau / 5), -0.058, 0.023 * cos(j * tau / 5)))
    joint(f"Pit.{j}", a, a - Z * 0.028, "Seed")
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
            if label == "Orchard tan":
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
    "Orchard tan", (0.271, 0.092, 0.043), 0.011, 0.577, cloth="linen"
)
shade = surface("Dune", (0.097, 0.022, 0.007))
rose = surface("Burn", (0.183, 0.051, 0.024))
crease = surface("Buried", (0.028, 0.006, 0.001))
black = surface("Soot", (0.003, 0.001, 0.001))
white = surface("Veiled", (0.249, 0.186, 0.129))
iris = surface("Coffee", (0.038, 0.014, 0.004), 0.056, 0.337)
glint = surface("West light", (0.827, 0.738, 0.583), light=0.512)
silver = surface("White coil", (0.653, 0.519, 0.376), 0.126, 0.431)
ash = surface("Streak", (0.071, 0.038, 0.016))
beard = surface("Silverback", (0.302, 0.218, 0.136), 0.108, 0.539)
gold = surface("Old gilt", (0.392, 0.211, 0.055), 0.768, 0.346, cloth="iron")
rim = surface("Seed gold", (0.62, 0.317, 0.074), 0.805, 0.347)
soot = surface("Heel", (0.022, 0.008, 0.003), 0.211, 0.411)
wood = surface("Boot leather", (0.084, 0.024, 0.007), 0.169, 0.389, cloth="iron")
leather = surface("Tack", (0.141, 0.048, 0.011), 0.286, 0.462)
gray = surface("Dust", (0.161, 0.063, 0.034), 0.073, 0.683)
wool = surface("Aubergine damask", (0.103, 0.014, 0.019), 0.093, 0.63, cloth="linen")
cloth = surface("Cashmere", (0.068, 0.022, 0.011), 0.122, 0.641, cloth="linen")
silk = surface("Dried thyme", (0.044, 0.047, 0.009), 0.129, 0.61, cloth="linen")
russet = surface("Russet", (0.209, 0.048, 0.013), 0.076, 0.639)
cap = surface("Orris", (0.406, 0.127, 0.012), 0.14, 0.589, cloth="linen")
lace = surface("Drawn thread", (0.591, 0.388, 0.214), 0.139, 0.548)
pebble = surface("Wellstone", (0.677, 0.594, 0.436), 0.063, 0.726)
reed = surface("Willow", (0.251, 0.093, 0.027), 0.099, 0.53)
leaf = surface("Velour moss", (0.079, 0.091, 0.003), 0.017, 0.733)
pale = surface("Spores", (0.227, 0.19, 0.016), 0.121, 0.597)
plum = surface("Fig skin", (0.091, 0.021, 0.038), 0.194, 0.369, cloth="linen")
bloom = surface("Frost", (0.187, 0.079, 0.092), 0.094, 0.478)
red = surface("Conserve", (0.327, 0.007, 0.004), 0.113, 0.218)
sap = surface("Honey", (0.914, 0.292, 0.007), 0.363, 0.193, 0.477)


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
        (-0.03, 0.072, 0.061, 0.041),
        (-0.003, 0.104, 0.114, 0.021),
        (0.052, 0.117, 0.129, 0.009),
        (0.116, 0.119, 0.137, -0.002),
        (0.19, 0.112, 0.143, -0.009),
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
        + 0.011 * g(a, 0.073, 0.025) * g(z, 0.046, 0.033)
        - 0.013 * g(a, 0.041, 0.029) * g(z, 0.114, 0.016)
        + 0.026 * g(a, 0.037, 0.029) * g(z, 0.145 - 0.066 * a, 0.011)
        + 0.007 * g(x, 0, 0.017) * g(z, 0.149, 0.02)
        + 0.037 * g(x, 0, 0.022) * g(z, 0.102, 0.049)
        + 0.023 * g(x, 0, 0.022) * g(z, 0.076, 0.013)
        + 0.018 * g(a, 0.021, 0.016) * g(z, 0.068, 0.009)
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
        z = 0.113 + 0.0011 * width - 0.0076 * t + 0.0064 * v * width**0.77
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
        y = 0.034 + sin(tau * u) * r * v / 0.0064
        return lid(t, max(-0.93, min(0.93, y)), d)

    for m, r, d in ((iris, 0.0076, 0.00093), (black, 0.0041, 0.00147)):
        grid(23, 6, lambda u, v: (disc(u, v, r, d), face, (u, v)), m, s < 0)
    stud(lid(0.512 - 0.048 * s, 0.449, 0.0021), 0.00128, face, glint)

    def brow(t):
        return skin_at(
            s * (0.014 + 0.066 * t),
            0.136 + 0.007 * sin(pi * t) - 0.007 * t + 0.005 * sin(t * pi) + s * 0.00047,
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
    e = head + X * 0.119 * s + Z * 0.077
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
for i in range(4):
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
        0.024 + 0.00083 * cos(9 * t) - 0.008 * (x / 0.039) ** 2 + 0.001 * sin(7 * t),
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
    for i in range(2):
        line(
            lambda t: skin_at(
                s * (0.021 + 0.046 * t + 0.006 * i + 0.01 * sin(pi * t)),
                0.079 - 0.066 * t,
                0.0008,
            ),
            lambda t: 0.00066 * sin(pi * t),
            face,
            rose,
            19,
            5,
        )
    for i in range(2):
        line(
            lambda t: skin_at(
                s * (0.044 + 0.021 * t + 0.002 * i), 0.028 - 0.047 * t, 0.0013
            ),
            lambda t: 0.00066 * sin(pi * t),
            face,
            shade,
            17,
            5,
        )
    for i in range(39):
        x = s * rand(0.008, 0.078)
        z = rand(-0.018, 0.061)
        stud(skin_at(x, z, 0.00039), rand(0.00036, 0.0011), face, beard)
    # The last turn of each moustache stays clear of the cheek.
    for j in range(21):
        u = j / 23
        p = skin_at(s * (0.013 + 0.069 * u), 0.137 + 0.008 * sin(pi * u), 0.004)
        arc(
            [
                p,
                p + X * 0.006 * s + F * 0.006 + Z * 0.006,
                p + X * 0.014 * s + F * 0.001 + Z * 0.004,
            ],
            lambda v: 0.0023 * (1 - v),
            face,
            ash if j % 4 else beard,
            8,
            5,
        )
    w = group(f"Curl.{s}")
    points = [
        skin_at(s * 0.001, 0.045, 0.005),
        skin_at(s * 0.028, 0.039, 0.012),
        skin_at(s * 0.052, 0.014, 0.036),
        head + V((s * 0.087, -0.151, -0.009)),
        head + V((s * 0.119, -0.143, -0.006)),
        head + V((s * 0.136, -0.14, 0.018)),
        head + V((s * 0.123, -0.143, 0.036)),
        head + V((s * 0.105, -0.148, 0.033)),
        head + V((s * 0.102, -0.149, 0.021)),
        head + V((s * 0.109, -0.146, 0.017)),
    ]
    line(
        lambda t: path(points, t),
        lambda t: (0.017 + 0.004 * sin(t * 9)) * (1 - 0.952 * t),
        w,
        silver,
        43,
        9,
    )
    for i in range(19):
        a = tau * i / 19

        def strand(t):
            d = (
                path(points, min(1, t + 0.007)) - path(points, max(0, t - 0.007))
            ).normalized()
            u = F.cross(d).normalized()
            return path(points, t) + (0.016 + 0.004 * sin(9 * t)) * (1 - 0.952 * t) * (
                u * cos(a + t * 3) + F * sin(a + t * 3)
            )

        line(
            strand,
            lambda t: 0.0023 * (1 - 0.97 * t),
            w,
            beard if i % 5 == 0 else silver,
            34,
            4,
        )
    stud(path(points, 0.414) + F * 0.013, 0.0027, w, sap)


# White side curls are swept from each temple down to a thick nape.
def mane(t, v):
    a = (v - 0.5) * 4.327 + pi
    z = 0.211 * (1 - t) + t * (-0.062 + 0.163 * (2 * v - 1) ** 4)
    return head + V(((0.126 + 0.004 * sin(a * 21)) * sin(a), 0.019 - 0.136 * cos(a), z))


grid(19, 56, lambda t, v: (mane(t, v), face, (v, t)), beard)
for i in range(58):
    v = i / 57
    a = (v - 0.5) * 4.327 + pi
    n = V((sin(a), -cos(a), 0))

    def strand(t):
        return (
            mane(t, v + 0.038 * sin(17 * t + i))
            + 0.011 * n * cos(t * 19 + i)
            + Z * 0.014 * sin(15 * t + i)
        )

    line(strand, lambda t: 0.013 * (1 - 0.8 * t**3), face, beard, 23)
    for j in range(2):
        line(
            lambda t: strand(t) + n * 0.011 + Z * 0.006 * j,
            lambda t: 0.0028 * (1 - t * t),
            face,
            silver,
            21,
            4,
        )


def beret(t, v):
    z, r = profile(
        [
            (0.17, 0.115),
            (0.193, 0.151),
            (0.209, 0.149),
            (0.242, 0.184),
            (0.281, 0.142),
            (0.306, 0.077),
            (0.303, 0.003),
        ],
        t,
    )
    a = tau * v
    r += 0.009 * sin(15 * a + 9 * t) * sin(t * pi)
    return head + V(
        (
            r * sin(a) - 0.057 * t,
            0.017 - 1.124 * r * cos(a),
            z + (-0.021 * sin(a) + 0.011 * cos(7 * a + 4 * t)) * (1 - t**7),
        )
    )


grid(27, 64, lambda t, v: (beret(t, v), face, (t, v)), cap)
for j in (0.081, 0.251):
    line(lambda v: beret(j, v), 0.006, face, gold, 61)
p = beret(0.186, 0.091) + F * 0.009
oval(p, X * 0.033, Y * 0.012, Z * 0.031, gold, face, 19, 8)
for j in range(9):
    stud(
        p + F * 0.013 + X * 0.021 * cos(j * tau / 9) + Z * 0.021 * sin(j * tau / 9),
        0.005,
        face,
        rim,
    )
stud(p + F * 0.016, 0.012, face, sap, 13)
body = group("Chest")
hip = group("Root")
line(
    lambda t: V((0, -0.023 - 0.054 * t, 1.437 + 0.222 * t)),
    lambda t: 0.117 - 0.022 * t + 0.012 * t**3,
    lambda t: mix("Chest", "Head", ease((t - 0.231) / 0.641)),
    skin,
    18,
    26,
)


def doublet(t, v):
    z, x, y, d = profile(
        [
            (0.793, 0.338, 0.313, -0.031),
            (0.896, 0.332, 0.297, -0.018),
            (1.042, 0.312, 0.273, -0.022),
            (1.167, 0.337, 0.296, -0.032),
            (1.341, 0.327, 0.268, -0.021),
            (1.456, 0.294, 0.187, -0.017),
            (1.519, 0.136, 0.132, -0.031),
        ],
        t,
    )
    a = tau * v
    r = 0.006 * sin(19 * a + 3 * t) + 0.004 * cos(9 * t + 11 * a)
    return V(
        (
            (x + r) * sin(a),
            d - (y + r) * cos(a),
            z + 0.021 * cos(a * 11) * max(0, 1 - 6 * t),
        )
    )


def binding(t):
    return mix("Root", "Chest", ease((t - 0.363) / 0.294))


grid(28, 63, lambda t, v: (doublet(t, v), binding(t), (v, t)), wool)
line(lambda t: doublet(t, 0), 0.006, binding, rose, 31)
for i in range(12):
    t = 0.037 + 0.081 * i
    stud(doublet(t, 0) + F * 0.009, 0.012, binding(t), gold, 10)
    for s in sides:
        line(
            lambda v: doublet(t + 0.028 * sin(v * 9), s * (0.021 + 0.111 * v)),
            0.003,
            binding(t),
            rose,
            16,
            4,
        )


def collar(t, v):
    a = tau * v
    r = 0.114 + 0.026 * t + 0.008 * cos(17 * a + 2 * t)
    return V(
        (
            r * sin(a),
            -0.043 - 1.08 * r * cos(a),
            1.462 + 0.081 * t + 0.018 * cos(17 * a) * t - 0.021 * cos(a),
        )
    )


grid(11, 109, lambda t, v: (collar(t, v), body, (v, t)), lace)
line(lambda q: collar(0.989, q), 0.0036, body, gold, 141, 4)
for j in range(17):
    line(lambda t: collar(t, j / 17), 0.0024, body, cloth, 11, 4)


def belt(t, q):
    a = tau * q
    return V(
        (0.349 * sin(a), -0.022 - 0.312 * cos(a), 1.027 + 0.081 * t - 0.029 * sin(a))
    )


grid(7, 48, lambda t, v: (belt(t, v), hip, (v, t)), wood)
for t in (0.043, 0.958):
    line(lambda v: belt(t, v), 0.005, hip, leather, 46)
for i in range(15):
    stud(belt(0.527, i / 15), 0.006, hip, gold)
p = belt(0.437, 0.04) + F * 0.006
arc(
    [
        p + X * x + Z * z
        for x, z in (
            (-0.053, -0.048),
            (-0.053, 0.048),
            (0.053, 0.048),
            (0.053, -0.048),
            (-0.053, -0.048),
        )
    ],
    0.007,
    hip,
    rim,
    29,
)
line(lambda t: p + X * t * 0.067, 0.005, hip, gold)
# The open purse bears the water wage.
w = group("Purse")
p = V((-0.129, -0.373, 0.953))
arc(
    [p + Y * 0.058, p + Y * 0.073 + Z * 0.123, p + Y * 0.031 + Z * 0.067],
    0.014,
    w,
    leather,
)


def bag(t, q):
    a = tau * q
    r, z = profile(
        [
            (0.007, -0.083),
            (0.081, -0.071),
            (0.098, 0.001),
            (0.082, 0.052),
            (0.094, 0.083),
        ],
        t,
    )
    return p + V((r * sin(a), -r * 0.921 * cos(a), z - 0.041 * t * t * cos(a)))


grid(18, 27, lambda t, v: (bag(t, v), w, (t, v)), wood)
line(lambda v: bag(1, v), 0.006, w, gold, 31)
for i in range(26):
    a = 2.399 * i
    r = 0.066 * sqrt(i / 26)
    stud(
        p + V((r * sin(a), -r * cos(a), 0.086 - 0.047 * i / 26 - 0.026 * cos(a))),
        rand(0.013, 0.023),
        w,
        pebble,
    )
for s in sides:

    def mantle(t, v):
        if t < 0.571:
            q = t / 0.571
            a = s * (0.539 + 2.633 * v - 0.083 * q)
            r = 0.016 * sin(16 * a + 5 * t)
            return V(
                (
                    (0.523 - 0.171 * q + r) * sin(a),
                    0.086 * (1 - q) - (0.469 - 0.154 * q + r) * cos(a),
                    0.314 + 0.798 * q + 0.029 * cos(a * 11) * (1 - q),
                )
            )
        u = 0.451 + 0.547 * ((t - 0.571) / 0.429)
        a = s * (0.089 + 0.407 * v)
        return doublet(u, a) + V((0.023 * sin(tau * a), -0.026 * cos(tau * a), 0.017))

    def coat(t):
        if t < 0.599:
            return mix(f"Coat.{s}", "Root", ease((t - 0.278) / 0.299))
        return mix("Root", "Chest", ease((t - 0.601) / 0.147))

    grid(34, 53, lambda t, v: (mantle(t, v), coat(t), (t, v)), cloth, s < 0)
    for v in (0.008, 0.117, 0.972):
        line(lambda t: mantle(t, v), 0.006, coat, gold, 41, 5)
    line(lambda v: mantle(0.009, v), 0.008, coat(0.009), gold, 57, 5)
    for j in (0, 1, 2, 3):
        v = 0.061 + j * 0.263
        line(lambda t: mantle(t, v + 0.013 * sin(42 * t)), 0.0029, coat, reed, 47, 4)
        for i in range(9):
            t = 0.024 + 0.106 * i
            for k in sides:

                def figleaf(u, q):
                    return mantle(
                        t + 0.079 * u,
                        v
                        + 0.013 * sin(42 * t)
                        + k
                        * (
                            0.029 * u
                            + 0.022
                            * sin(u * pi) ** 0.66
                            * (2 * q - 1)
                            * (0.83 + 0.261 * cos(17 * u))
                        ),
                    )

                grid(
                    10,
                    4,
                    lambda u, q: (figleaf(u, q), coat(t + 0.079 * u), (q, u)),
                    gold if j == 0 else leather,
                    k == s,
                )
                line(
                    lambda u: figleaf(u, 0.5),
                    0.0022,
                    coat(t + 0.032),
                    rim if j == 0 else reed,
                    13,
                    4,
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

    def hose(t, v):
        r = 0.131 + 0.039 * sin(t * pi) + 0.009 * cos(13 * tau * v + 8 * t)
        return a.lerp(k, t) + V(
            (r * sin(tau * v), -r * cos(tau * v), 0.021 * sin(7 * v))
        )

    grid(21, 52, lambda t, v: (hose(t, v), w, (t, v)), wood)
    for j in range(13):
        grid(
            17,
            4,
            lambda t, u: (hose(t, (j - 0.097 + 0.404 * u - 0.79 * t) / 13), w, (u, t)),
            russet,
        )
    w = group(f"Shin.{s}")
    sleeve(k, h, 0.114, 0.071, w, wood)
    for i in range(4):
        c = k.lerp(h, 0.117 + 0.11 * i)
        ring(c, h - k, 0.117 - 0.005 * i, w, leather, 0.014, 19)
        stud(c + F * (0.132 - 0.005 * i), 0.008, w, rim)
    for i in range(4):
        ring(k.lerp(h, 0.68 + 0.092 * i), h - k, 0.081 - 0.003 * i, w, wood, 0.011, 17)
    w = group(f"Foot.{s}")
    ahead = (F + 0.233 * s * X).normalized()
    right = Z.cross(ahead)

    def boot(t, v):
        d, x, z, r = profile(
            [
                (-0.092, 0.001, 0.064, 0.001),
                (-0.082, 0.067, 0.117, 0.089),
                (0.006, 0.081, 0.119, 0.116),
                (0.089, 0.081, 0.081, 0.071),
                (0.172, 0.088, 0.067, 0.062),
                (0.221, 0.079, 0.064, 0.057),
                (0.257, 0.069, 0.05, 0.044),
                (0.276, 0.001, 0.039, 0.001),
            ],
            t,
        )
        return (
            h
            + ahead * d
            + right * x * cos(v * tau)
            + Z * (max(0.00031, z + r * sin(v * tau)) - 0.166)
        )

    grid(26, 23, lambda t, v: (boot(t, v), w, (v, t)), wood)
    for j in range(3):
        line(lambda v: boot(0.438 + j * 0.077, 0.5 * v), 0.006, w, leather, 16)

    def sole(v):
        return (
            h
            + ahead * (0.091 + 0.182 * cos(v * tau))
            + right * 0.091 * sin(v * tau)
            - Z * 0.161
        )

    grid(5, 32, lambda t, v: (sole(v) + Z * 0.023 * t, w, (v, t)), soot)
    oval(
        h + ahead * 0.091 - Z * 0.15,
        ahead * 0.181,
        right * 0.089,
        Z * 0.0157,
        soot,
        w,
        28,
        8,
    )
    a, k, h = arms[s]
    for j in (0, 1):
        p, q = (a, k) if j == 0 else (k, h)
        w = group(("Arm." if j == 0 else "Forearm.") + str(s))
        u, v = axes(q - p)

        def cuff(t, f):
            r = (
                (0.128 - 0.02 * t if j == 0 else 0.109 - 0.041 * t)
                + 0.022 * sin(pi * t)
                + 0.014 * sin(12 * tau * f + 8 * t)
                + 0.007 * cos(28 * t + 9 * f)
            )
            return p.lerp(q, t) + r * (u * cos(f * tau) + v * sin(f * tau))

        grid(25, 49, lambda t, f: (cuff(t, f), w, (f, t)), silk)
        for i in range(6):
            line(lambda t: cuff(t, (i - 0.52 * t) / 6), 0.0037, w, reed, 23, 4)
        for i in range(2):
            line(lambda f: cuff(0.211 + 0.519 * i, f), 0.0037, w, gold, 51, 4)
        oval(
            p,
            X * (0.131 - 0.022 * j),
            Y * (0.134 - 0.021 * j),
            Z * (0.131 - 0.024 * j),
            silk,
            w,
            21,
            12,
        )
        if j:
            line(
                lambda t: p.lerp(q, 0.753 + 0.26 * t),
                lambda t: 0.086 - 0.009 * t,
                w,
                wool,
                6,
                19,
            )
            ring(h, h - k, 0.071, w, lace, 0.012, 22)
            for i in range(15):

                def frill(t):
                    a = tau * (i + t) / 15
                    return (
                        h
                        + 0.076 * (u * cos(a) + v * sin(a))
                        + 0.074 * sin(t * pi) * (h - k)
                    )

                line(frill, 0.006, w, lace, 7, 4)
    w = group(f"Hand.{s}")
    oval(h, X * 0.067, Y * 0.049, Z * 0.073, skin, w, 18, 10)
    for i in range(4):
        p = h + Z * (0.028 * i - 0.043)
        if s < 0:
            pts = [p]
            for j in range(1, 6):
                a = -1.178 + (0.902 - 0.039 * (i - 2) ** 2) * j / 5
                z = 0.019 + 0.029 * i + 0.009 * sin(0.69 * j)
                r = 0.157 + 0.058 * z / 0.227 + 0.024 * sin(pi * z / 0.227) + 0.016
                pts.append(basket + V((r * sin(a), -r * cos(a), z)))
        else:
            pts = [
                p,
                p + X * 0.038 + F * 0.048,
                p - X * 0.012 + F * 0.113,
                p - X * 0.083 + F * 0.109 + Z * 0.019 * i,
            ]
        arc(pts, lambda t: 0.0165 - 0.005 * t, w, skin, 13, 6)
        oval(pts[-1] + F * 0.011, X * 0.009, Y * 0.002, Z * 0.006, rose, w, 9, 5)
    arc(
        [
            h - Z * 0.028,
            h - X * s * 0.041 + F * 0.062,
            h - X * 0.083 * s + F * 0.054 + Z * 0.079,
        ],
        0.022,
        w,
        skin,
    )


def fig(p, r, w, split=False):
    def point(t, a):
        z, d = profile(
            [
                (-0.871, 0.003),
                (-0.693, 0.616),
                (-0.136, 0.918),
                (0.417, 0.696),
                (0.81, 0.296),
                (1.033, 0.119),
            ],
            t,
        )
        return p + r * V((d * sin(a), -d * cos(a) + 0.009 * sin(11 * a), z))

    grid(15, 18, lambda t, v: (point(t, tau * v), w, (v, t)), plum)
    for j in range(7):
        line(lambda t: point(t, j * tau / 7 + 0.136 * t), r * 0.021, w, bloom, 12, 4)
    line(
        lambda t: p + Z * r * (0.937 + 0.362 * t) + X * 0.136 * r * t,
        r * 0.076,
        w,
        reed,
        6,
        6,
    )
    if split:

        def core(t, v):
            a = tau * v
            d = t * (0.627 - 0.122 * sin(a))
            return p + r * V(
                (
                    d * cos(a),
                    -0.966 + 0.387 * t**2 + 0.112 * sin(a) * t * t,
                    0.02 + 0.722 * t * sin(a),
                )
            )

        grid(11, 23, lambda t, v: (core(t, v), w, (t, v)), red)
        line(lambda v: core(1, v), r * 0.051, w, lace, 27)
        for i in range(31):
            a = (i * 0.3819) % 1
            stud(
                core(0.93 * sqrt(i / 31), a),
                r * 0.048,
                w,
                sap if i % 3 == 0 else rose,
                6,
            )


w = group("Hand.-1")


def wicker(t, v):
    a = tau * v
    r = 0.157 + 0.058 * t + 0.024 * sin(pi * t)
    return basket + V((r * sin(a), -r * cos(a), 0.227 * t))


grid(14, 43, lambda t, v: (wicker(t, v), w, (v, t)), wood)
oval(basket, X * 0.161, Y * 0.161, Z * 0.014, wood, w, 23, 6)
for j in range(14):
    line(
        lambda v: wicker(0.034 + 0.071 * j + 0.011 * cos(v * tau * 17 + j * pi), v),
        0.0084,
        w,
        reed if j % 3 else leather,
        63,
        5,
    )
for j in range(17):
    line(lambda t: wicker(t, j / 17), 0.007, w, leather, 16, 5)
for j in range(3):

    def braid(v):
        a = tau * v
        b = 31 * a + j * tau / 3
        return wicker(1, v) + 0.009 * V((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))

    line(braid, 0.008, w, reed if j else leather, 137, 5)
oval(basket + Z * 0.213, X * 0.219, Y * 0.211, Z * 0.061, leaf, w, 24, 10)
for j in range(109):
    a = 2.399 * j
    p = basket + V((0.191 * sin(a), -0.189 * cos(a), 0.234 + rand(-0.013, 0.033)))
    stud(p, rand(0.013, 0.028), w, leaf if j % 3 else pale, 6)
for i in range(9):
    a = i * 2.399
    d = 0.17 * sqrt(i / 9)
    fig(
        basket + V((d * cos(a), d * sin(a), 0.331 - 0.073 * i / 9)),
        0.053,
        w,
        i in (1, 2, 5, 7),
    )
w = group("Braid")
for j in range(14):
    x = rand(-0.062, 0.064)
    p = basket + F * 0.183 + X * x + Z * 0.253
    l = rand(0.058, 0.126)
    line(
        lambda t: p
        + F * (0.061 * sin(t * pi * 0.61))
        + X * 0.009 * sin(13 * t)
        - Z * l * t,
        lambda t: 0.009 * (1 - t),
        w,
        leaf if j % 2 else pale,
        11,
        4,
    )
w = group("Hand.1")
fig(fruit, 0.077, w, True)
p = fruit + F * 0.053 - Z * 0.046
arc(
    [p + Z * 0.019, p, p - Z * 0.089 + F * 0.054],
    lambda t: 0.007 - 0.004 * t,
    w,
    sap,
    13,
)
w = group("Sap")
line(
    lambda t: p + F * 0.054 - Z * (0.091 + 0.062 * t),
    lambda t: 0.004 - 0.002 * t,
    w,
    sap,
    9,
)
oval(p + F * 0.054 - Z * 0.153, X * 0.007, Y * 0.007, Z * 0.013, sap, w, 11, 7)
loop(fruit, X * 0.054, Z * 0.049, 0.005, group("Seed"), sap, 18)
for j in range(5):
    a = j * tau / 5
    p = fruit + V((0.028 * sin(a), -0.058, 0.023 * cos(a)))
    oval(p, X * 0.007, Y * 0.009, Z * 0.011, sap, group(f"Pit.{j}"), 9, 6)
mesh.finish("First Fruit")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    walk = float(name == "Move")
    offer = cue(1, 13, 17, 28)
    tilt = cue(9, 23, 32, 43)
    wind = cue(19, 32, 37, 46)
    spill = cue(34, 45, 53, 68)
    burst = cue(38, 48, 48, 66)
    shake = cue(46, 61, 69, 86)
    hit = beat("Hit", 0.016, 0.163, 0.221, 0.529)
    wince = beat("Hit", 0.197, 0.479, 0.616, 0.979)
    weigh = beat("Victory", 0.031, 0.193, 0.302, 0.479)
    toast = beat("Victory", 0.226, 0.437, 0.542, 0.726)
    taste = beat("Victory", 0.529, 0.713, 0.805, 0.957)
    drop = beat("Yield", 0.029, 0.549)
    kneel = beat("Yield", 0.344, 0.94)
    off = V(
        (
            0.019 * sin(p)
            + 0.046 * walk * cos(p)
            - 0.044 * offer
            - 0.071 * tilt
            + 0.134 * wind
            - 0.106 * spill
            + 0.079 * shake
            + 0.117 * hit
            - 0.081 * wince
            - 0.089 * weigh
            + 0.096 * toast
            + 0.037 * taste
            - 0.104 * drop,
            0.013 * cos(p)
            - 0.037 * offer
            + 0.036 * tilt
            + 0.084 * wind
            - 0.146 * spill
            + 0.081 * shake
            + 0.123 * hit
            - 0.062 * wince
            - 0.013 * weigh
            + 0.056 * toast
            - 0.049 * taste
            + 0.079 * kneel,
            -0.031
            - 0.014 * cos(p)
            - 0.071 * walk
            - 0.042 * walk * cos(2 * p)
            - 0.046 * offer
            - 0.037 * tilt
            - 0.073 * wind
            - 0.131 * spill
            - 0.052 * shake
            - 0.081 * hit
            - 0.129 * wince
            - 0.087 * weigh
            + 0.013 * toast
            - 0.048 * taste
            - 0.117 * drop
            - 0.144 * kneel,
        )
    )
    key("Root", Q(), off)
    wave = (
        0.071 * sin(2 * p)
        + 0.197 * walk * cos(p)
        - 0.119 * offer
        + 0.146 * tilt
        - 0.197 * wind
        + 0.241 * spill
        - 0.137 * shake
        + 0.221 * hit
        - 0.139 * wince
        + 0.143 * weigh
        - 0.194 * toast
        + 0.132 * taste
        - 0.183 * kneel
    )
    for s, (a, k, h) in legs.items():
        phase = p + (s < 0) * pi
        goal = h + walk * (0.187 * F * cos(phase) + 0.147 * Z * max(0, sin(phase)) ** 2)
        top, lo, slide = solve(a, k, h, a + off, goal, F + X * 0.213 * s)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ lo)
        key(f"Foot.{s}", lo.inverted())
        key(
            f"Coat.{s}",
            Q(
                X,
                0.041 * sin(phase)
                - 0.132 * walk * cos(phase)
                - 0.084 * tilt
                - 0.124 * spill
                - 0.134 * hit
                - 0.135 * wince
                - 0.133 * drop,
            )
            @ Q(Y, -s * (0.046 + 0.526 * abs(wave) + 0.096 * walk + 0.182 * drop)),
            Z * (0.072 * walk + 0.062 * spill + 0.073 * wince + 0.186 * drop),
        )
        key(
            f"Curl.{s}",
            Q(X, 0.043 * sin(2 * p + s) + 0.391 * wave)
            @ Q(
                Y,
                s
                * (
                    0.041 * sin(2 * p)
                    + 0.073 * walk
                    + 0.061 * tilt
                    - 0.091 * spill
                    + 0.071 * hit
                    - 0.057 * toast
                    + 0.081 * kneel
                ),
            ),
        )
    key(
        "Purse",
        Q(Y, 0.681 * wave)
        @ Q(
            X,
            -0.013
            + 0.026 * sin(p)
            - 0.093 * walk
            - 0.103 * tilt
            - 0.149 * spill
            - 0.124 * hit
            - 0.129 * weigh
            - 0.168 * kneel,
        ),
    )
    bend = Q(
        Z,
        0.057 * cos(p)
        + 0.123 * walk * cos(p)
        - 0.153 * offer
        + 0.227 * tilt
        + 0.337 * wind
        - 0.426 * spill
        + 0.257 * shake
        + 0.291 * hit
        - 0.239 * wince
        + 0.123 * weigh
        - 0.197 * toast
        + 0.217 * taste
        - 0.182 * kneel,
    ) @ Q(
        X,
        0.047
        + 0.029 * sin(p)
        + 0.118 * walk
        + 0.084 * offer
        - 0.079 * tilt
        - 0.183 * wind
        + 0.261 * spill
        - 0.139 * shake
        - 0.287 * hit
        + 0.284 * wince
        + 0.117 * weigh
        - 0.203 * toast
        + 0.139 * taste
        + 0.401 * kneel,
    )
    key("Chest", bend)
    key(
        "Head",
        Q(
            Z,
            0.051
            + 0.137 * sin(p)
            - 0.124 * walk * cos(p)
            + 0.389 * offer
            - 0.467 * tilt
            - 0.239 * wind
            + 0.417 * spill
            - 0.147 * shake
            - 0.461 * hit
            + 0.311 * wince
            - 0.481 * weigh
            + 0.415 * toast
            - 0.143 * taste
            - 0.169 * kneel,
        )
        @ Q(
            X,
            -0.068
            + 0.053 * cos(p)
            - 0.131 * walk
            + 0.083 * offer
            + 0.286 * tilt
            - 0.093 * wind
            - 0.193 * spill
            + 0.183 * shake
            + 0.133 * hit
            + 0.218 * wince
            + 0.213 * weigh
            - 0.156 * toast
            + 0.154 * taste
            + 0.197 * kneel,
        )
        @ Q(Y, 0.102 - 0.514 * wave),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            target = h + V(
                (
                    0.01 * sin(p)
                    - 0.034 * walk
                    - 0.033 * offer
                    - 0.094 * tilt
                    - 0.038 * wind
                    - 0.087 * spill
                    - 0.019 * shake
                    - 0.078 * hit
                    - 0.053 * wince
                    - 0.089 * weigh
                    - 0.019 * toast
                    - 0.039 * taste
                    - 0.029 * kneel,
                    0.043 * walk * cos(p)
                    - 0.041 * offer
                    - 0.051 * tilt
                    - 0.067 * wind
                    + 0.034 * spill
                    - 0.077 * shake
                    - 0.083 * hit
                    - 0.049 * wince
                    - 0.104 * weigh
                    + 0.021 * toast
                    - 0.057 * taste
                    + 0.062 * kneel,
                    0.021 * sin(p)
                    + 0.057 * walk
                    + 0.043 * offer
                    + 0.143 * tilt
                    + 0.076 * wind
                    + 0.107 * spill
                    + 0.062 * shake
                    + 0.157 * hit
                    + 0.071 * wince
                    + 0.226 * weigh
                    - 0.017 * toast
                    + 0.078 * taste
                    - 0.021 * drop,
                )
            )
            q = (
                Q(Z, 0.27 * wave)
                @ Q(
                    Y,
                    -0.037
                    + 0.068 * sin(p)
                    - 0.076 * walk
                    - 0.096 * offer
                    + 0.122 * tilt
                    - 0.098 * wind
                    - 0.173 * spill
                    + 0.147 * shake
                    - 0.176 * hit
                    + 0.13 * wince
                    + 0.157 * weigh
                    - 0.129 * toast
                    + 0.087 * taste
                    - 0.182 * kneel,
                )
                @ Q(
                    X,
                    0.053 * cos(p)
                    + 0.081 * walk
                    - 0.116 * tilt
                    + 0.121 * spill
                    - 0.17 * hit
                    + 0.098 * weigh
                    + 0.127 * kneel,
                )
            )
            key(
                "Braid",
                Q(Y, 0.176 * sin(p) + 0.86 * wave)
                @ Q(
                    X,
                    -0.076
                    + 0.091 * cos(p)
                    - 0.128 * walk
                    - 0.193 * spill
                    - 0.143 * hit
                    - 0.127 * weigh
                    - 0.29 * kneel,
                ),
            )
        else:
            target = h + V(
                (
                    0.024 * cos(p)
                    + 0.077 * walk
                    + 0.063 * offer
                    - 0.127 * tilt
                    + 0.261 * wind
                    - 0.207 * spill
                    + 0.114 * shake
                    + 0.151 * hit
                    - 0.069 * wince
                    + 0.083 * weigh
                    + 0.164 * toast
                    - 0.182 * taste
                    + 0.169 * kneel,
                    -0.106 * walk * cos(p)
                    - 0.169 * offer
                    - 0.076 * tilt
                    + 0.123 * wind
                    - 0.268 * spill
                    + 0.062 * shake
                    + 0.091 * hit
                    - 0.108 * wince
                    - 0.053 * weigh
                    + 0.041 * toast
                    + 0.018 * taste
                    + 0.161 * drop,
                    0.031 * sin(p)
                    - 0.119 * walk
                    + 0.081 * offer
                    + 0.136 * tilt
                    + 0.231 * wind
                    - 0.183 * spill
                    + 0.146 * shake
                    + 0.177 * hit
                    - 0.217 * wince
                    - 0.099 * weigh
                    + 0.339 * toast
                    + 0.172 * taste
                    - 0.373 * kneel,
                )
            )
            q = (
                Q(
                    Z,
                    0.097 * cos(p)
                    + 0.236 * walk
                    - 0.177 * offer
                    - 0.237 * tilt
                    + 0.267 * wind
                    - 0.226 * spill
                    + 0.171 * shake
                    + 0.193 * hit
                    - 0.291 * wince
                    + 0.121 * weigh
                    - 0.173 * toast
                    - 0.431 * taste
                    + 0.313 * kneel,
                )
                @ Q(
                    X,
                    0.077 * sin(p)
                    + 0.191 * walk
                    + 0.14 * offer
                    + 0.29 * tilt
                    - 0.433 * wind
                    + 0.974 * spill
                    - 0.233 * shake
                    + 0.313 * hit
                    + 0.649 * wince
                    + 0.493 * weigh
                    - 0.103 * toast
                    + 0.153 * taste
                    + 0.84 * kneel,
                )
                @ Q(
                    Y,
                    0.071 * sin(p)
                    - 0.413 * tilt
                    + 0.496 * wind
                    - 0.777 * spill
                    + 0.227 * shake
                    + 0.319 * hit
                    - 0.216 * weigh
                    + 0.317 * toast
                    - 0.429 * taste
                    + 0.953 * kneel,
                )
            )
            key("Sap", q.inverted() @ Q(Y, 0.131 * cos(2 * p) + 1.18 * wave))
            key(
                "Seed",
                Q(Y, 0.107 * sin(p) + 0.438 * wave + 1.738 * burst),
                (q.inverted() @ (V((0, -1.947, 1.119)) - target - off) - (fruit - h))
                * burst,
            )
            for i in range(5):
                a0 = tau * i / 5
                key(
                    f"Pit.{i}",
                    Q(X, 0.173 * sin(2 * p + i) + 1.711 * burst + 0.246 * wave),
                    V((0.101 * sin(a0), 0.027 * cos(a0 * 2), 0.101 * cos(a0))) * burst,
                )
        start = chest + bend @ (a - chest)
        top, lo, slide = solve(a, k, h, start, target, -Z + 0.649 * X * s)
        key(f"Arm.{s}", bend.inverted() @ top, bend.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ lo)
        key(f"Hand.{s}", lo.inverted() @ q)


bake(rig, (120, 46, 88, 28, 112, 96), pose)
