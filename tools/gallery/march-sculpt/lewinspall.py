"""Lewin Spall • Hopper boy. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
from measured import paint

bpy.ops.wm.read_factory_settings(use_empty=True)
import harbor_mesh as mesh
from harbor_mesh import (
    group,
    mix,
    grid,
    oval,
    tube,
    path,
    profile,
    ease,
    joint,
    solve,
    material,
    bead,
    ink,
    umber,
    jet,
    gold,
    bronze,
    shine,
)

rig = mesh.rig = bpy.data.objects.new(
    "Lewin Spall", bpy.data.armatures.new("Hearthmere Roll")
)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(71801)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.898))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.656))
    elbow = V((s * 0.436, -0.013, 1.331))
    wrist = V((s * 0.523, -0.314, 1.293)) if s < 0 else V((0.396, -0.344, 1.332))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.097 * Y - 0.027 * Z
axle = arms[1][2] - 0.111 * Y + 0.111 * Z
binp = chest + 0.414 * Y + 0.267 * Z
bread = root - 0.177 * X - 0.266 * Y - 0.119 * Z
joint("Rasp", grip, grip - 0.811 * Z, "Hand.-1")
joint("Axle", axle, axle - 0.109 * Y, "Hand.1")
joint("Wheel", axle, axle + 0.243 * Z, "Axle")
joint("Hopper", binp, binp + 0.551 * Z, "Chest")
joint("Flour", binp + 0.551 * Z - 0.299 * X, binp - 0.411 * X, "Hopper")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
joint("Loaf", bread + 0.147 * Z, bread, "Root")
joint("Cap", head + 0.129 * Z, head + 0.144 * Z + 0.176 * X, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/ember_ledger/lewin_spall.png"
panel = mesh.front = paint(
    "Hopper boy cloth", source if source.exists() else base / source.name
)
texture = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
texture.scale(640, 960)
texture.pack()

shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Harbour ice", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


def arc(points, r, w, m, n=10, k=6, tex=None):
    tube(lambda u: path(points, u), r, w, m, n, k, tex)


def ring(c, a, b, r, w, m, n=24, k=6):
    tube(lambda u: c + cos(tau * u) * a + sin(tau * u) * b, r, w, m, n, k)


def stitch(fn, w, m, count, r=0.0011):
    for j in range(count):
        tube(
            lambda t: fn((j + 0.16 + 0.67 * t) / count),
            r,
            w((j + 0.5) / count) if callable(w) else w,
            m,
            2,
            4,
        )


def sampled(x, y, a, b):
    return lambda u, v: uv(x + a * v, y + b * u)


def textile(c, dx, dy, dz, w, sample, n=16, m=10):
    oval(c, dx, dy, dz, panel, w, n, m, uv(*sample))


skin = finish("Soot shadow", (0.361, 0.163, 0.091))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.024, 0.017, 0.013))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000511


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


import numpy as np


# Bake dye, seams and patina into portable textures so the exported
# player keeps them in the Yard without any procedural shaders.
def pigment(name, pixels, rough=0.76):
    image = bpy.data.images.new(
        name, width=pixels.shape[1], height=pixels.shape[0], alpha=False
    )
    image.colorspace_settings.name = "sRGB"
    rgba = np.ones((*pixels.shape[:2], 4), dtype="float32")
    rgba[:, :, :3] = np.clip(pixels, 0, 1)
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    image.pack()
    mat = finish(name, (0.18, 0.1, 0.07), rough=rough)
    mat.use_nodes = True
    bs = mat.node_tree
    tex = bs.nodes.new("ShaderNodeTexImage")
    tex.image = image
    bs.links.new(tex.outputs["Color"], bs.nodes["Principled BSDF"].inputs["Base Color"])
    bs.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.197
    return mat


noise = np.random.default_rng(7412)
velvet = finish("Burgundy", (0.086, 0.027, 0.029), 0.026, 0.716)
welt = finish("Saddle stitch", (0.196, 0.124, 0.069))
tar = finish("Oiled hide", (0.049, 0.031, 0.022))
cream = finish("Cotton", (0.459, 0.349, 0.247))
grey = finish("Iron grey", (0.211, 0.181, 0.159))
white = finish("Snow at the temples", (0.384, 0.338, 0.319))
golden = finish("Brass", (0.521, 0.321, 0.135), 0.621, 0.389)
rose = finish("Distillate", (0.589, 0.109, 0.186), 0.279, 0.262, 0.087)
ruby = finish("Wineglass", (0.191, 0.027, 0.045), 0.113, 0.217, 0.27)
mirror = finish("Flare", (0.631, 0.179, 0.235), 0.153, 0.261, 0.17)

profiles = [
    (-281, 1, -111, 0.5),
    (-269, 91, -71, 114),
    (-246, 133, -42, 153),
    (-211, 144, -34, 163),
    (-151, 157, -28, 174),
    (-111, 165, -29, 193),
    (-77, 175, -11, 211),
    (-45, 175, 1, 219),
    (0, 167, 7, 218),
    (61, 181, 17, 227),
    (121, 174, 21, 221),
    (171, 172, 29, 197),
    (218, 131, 36, 166),
    (255, 89, 39, 113),
    (283, 1, 31, 1),
]


def section(z):
    for i in range(len(profiles) - 1):
        if z <= profiles[i + 1][0]:
            u = (z - profiles[i][0]) / (profiles[i + 1][0] - profiles[i][0])
            return [
                spline(values, (i + u) / (len(profiles) - 1))
                for values in zip(*profiles)
            ][1:]
    return profiles[-1][1:]


def g(x, z, w, h):
    return exp(-((x / w) ** 2 + (z / h) ** 2))


def feature(x, z):
    side = x / 166
    x = abs(x)
    nose = (
        57 * g(x, z - 12, 29, 71)
        + 61 * g(x - 4 * side, z + 49, 33, 57)
        + 51 * g(x, z + 76, 27, 23)
        + 46 * g(x - 42, z + 91, 29, 21)
    )
    brow = (
        49 * g(x - 78, z - 51 - 0.23 * (x - 65) + 7 * side, 66, 28)
        - 23 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        39 * g(x - 101, z + 48, 49, 39)
        - 13 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        31 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = 22 * g(x, z + 229, 49, 32) - 12 * g(x, z + 191, 57, 11)
    return (
        -(nose + brow + cheek + lips + chin)
        - 3 * side
        + 6 * g(x - 89, z + 37, 36, 8)
        + 4 * g(x, z - 119 + 12 * sin(x * 0.03), 98, 6)
    )


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


def skull(u, v):
    z = u * 564 - 281
    a = tau * v - 0.68 * sin(tau * v)
    w, y, d = section(z)
    x = w * sin(a)
    return pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )


def complexion():
    z, x = np.mgrid[-281:283:626j, -197:197:492j]
    p = np.full(x.shape + (3,), (0.561, 0.326, 0.211))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.639, 0.264, 0.21), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.324, 0.224, 0.191), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.216, 0.149, 0.171), 0.52)
    glaze(
        u - 69,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.104, 0.081, 0.071),
        0.94,
    )
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.274)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.791, 0.437, 0.337), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.737, 0.426, 0.319), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.743, 0.491, 0.349), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(239):
        a, b = rand(-157, 157), rand(-77, 196)
        r = rand(0.61, 3.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    for i in range(76):
        a = rand(11, 174)
        glaze(
            x - a,
            z + 236 - 0.0057 * a * a + rand(-17, 19),
            rand(4, 17),
            rand(3, 17),
            (0.064, 0.046, 0.041),
            rand(0.21, 0.81),
        )
        glaze(
            x + 154,
            z + 118 + rand(-49, 39),
            rand(6, 21),
            rand(3, 13),
            (0.117, 0.071, 0.053),
            rand(0.1, 0.271),
        )
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Flour and soot", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(118, 137, portrait, face)
for s in sides:
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (31 + 92 * u), -4 + 4 * u + k * (16 if k > 0 else 12) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.271, 0.221, 0.198)), s > 0)
    for k in [-1, 1]:
        tube(
            lambda u: lid(u, k),
            lambda u: (0.0016 if k > 0 else 0.00091) * sin(pi * u) ** 0.55,
            H,
            sable if k > 0 else blush,
            25,
            6,
        )
        arc(
            [lid(t, k) + k * Z * 0.003 - Y * 0.0007 for t in [0, 0.25, 0.55, 0.81, 1]],
            lambda u: 0.0015 * sin(pi * u),
            H,
            skin if k > 0 else blush,
            23,
            6,
        )
    center = cornea(0.485 - 0.017 * s, 0.561)[0] + F * 0.00045
    oval(
        center,
        X * 0.0081,
        Y * 0.00196,
        Z * 0.0081,
        finish("Ink", (0.081, 0.096, 0.103), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0046, Y * 0.00114, Z * 0.0047, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 38 + 9 * s + 0.113 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            hair if i % 3 else whisker,
            6,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(12, -99), (22, -95), (36, -99)]],
        lambda t: 0.00107 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(96 * u - 48, -143 + 0.0033 * (96 * u - 48) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (31 + 92 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )
for s in sides:
    p = facepos(s * 25, -89, 2)
    oval(p, 0.005 * X, 0.0016 * Y, 0.002 * Z, fold, H, 12, 6)
    arc(
        [
            facepos(s * x, z, 1.26)
            for x, z in [(38, -99), (43, -92), (42, -84), (37, -79)]
        ],
        0.00061,
        H,
        blush,
        12,
        5,
    )


def box(c, x, y, z, w, m):
    for u, v, r in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                2,
                2,
                lambda a, b: (c + u * (2 * a - 1) + v * (2 * b - 1) + s * r, w, (a, b)),
                m,
                s < 0,
            )


flour = finish("Hearth flour", (0.603, 0.479, 0.364))
wheat = finish("Fresh crust", (0.267, 0.101, 0.029))
purple = finish("Violet felt", (0.069, 0.011, 0.053))
iron = finish("Wheel tread", (0.071, 0.041, 0.031), 0.579, 0.236)
steel = finish("Filing", (0.169, 0.137, 0.109), 0.461, 0.374)
p = facepos(0, -146, 6)
oval(p, 0.043 * X, 0.011 * Y, 0.011 * Z, fold, H)
for s in sides:
    oval(
        p + s * 0.0067 * X + 0.011 * F - 0.005 * Z,
        0.0061 * X,
        0.006 * Y,
        0.0119 * Z,
        cream,
        H,
    )
    for i in range(3):
        oval(
            p + (0.016 + i * 0.008) * s * X + 0.009 * F + 0.003 * Z,
            0.004 * X,
            0.004 * Y,
            0.006 * Z,
            linen,
            H,
        )
    for i in range(31):
        a = facepos(s * rand(4, 63), rand(-129, -109), 9)
        arc(
            [
                a,
                a - 0.013 * Y - 0.003 * Z,
                p + 0.037 * s * X - 0.006 * Y + Z * rand(-0.011, 0.014),
            ],
            lambda t: 0.0017 * (1 - t),
            H,
            whisker,
        )
    for i in range(91):
        a = facepos(s * rand(7, 126), rand(-214, -181), 2)
        arc([a, a + F * 0.004 - Z * rand(0.003, 0.016)], 0.00073, H, hair, 3, 4)
    for i in range(23):
        p0 = head + V((s * 0.079, rand(-0.069, 0.086), 0.079))
        tube(
            lambda t: p0
            + V((s * 0.014 * sin(12 * t + i) + 0.013 * s, 0.023 * t, -0.113 * t)),
            lambda t: 0.0063 * (1 - t),
            H,
            whisker if i % 3 else wood,
            21,
            5,
        )
    for i in range(41):
        bead(
            facepos(s * rand(71, 136), rand(-119, -33), 1.51),
            rand(0.00041, 0.00186),
            H,
            flour,
        )
oval(head + 0.094 * Z + 0.014 * Y, 0.114 * X, 0.117 * Y, 0.106 * Z, purple, H)
for i in range(4):
    ring(
        head + (0.059 + 0.009 * i) * Z,
        0.117 * X,
        0.121 * Y + 0.013 * Z,
        0.009,
        H,
        purple,
        49,
    )
w = group("Cap")
arc(
    [
        head + 0.126 * Z,
        head + 0.141 * X + 0.191 * Z,
        head + 0.213 * X + 0.079 * Z,
        head + 0.267 * X - 0.061 * Z,
    ],
    lambda t: 0.084 * (1 - t**0.93) + 0.011,
    w,
    purple,
    33,
    17,
)
bead(head + 0.267 * X - 0.061 * Z, 0.017, w, purple)
for i in range(4):
    ring(
        head + V((0.191 + 0.011 * i, 0, 0.126 - i * 0.027)),
        X * (0.059 - 0.009 * i) + Z * 0.017,
        Y * (0.049 - 0.006 * i),
        0.011,
        w,
        purple,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.159, 0.124, 1.279),
            (0.185, 0.145, 1.411),
            (0.211, 0.157, 1.519),
            (0.208, 0.138, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(523 + 31 * sin(v * tau), 549 - 173 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.246 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


for s in sides:
    arc(
        [
            binp,
            s * 0.209 * X + head - 0.167 * Z,
            jerkin(0.849, 0.79 * s, 0.013),
            jerkin(0.221, 0.951 * s, 0.023),
        ],
        0.023,
        torso,
        leather,
    )
    p = jerkin(0.653, 0.847 * s, 0.027)
    ring(p, X * 0.027, Z * 0.031, 0.004, torso, brass)
for i in range(3):
    tube(lambda t: jerkin(0.179 + i * 0.023, tau * t, 0.013), 0.017, waist, wood, 51)
for i in range(181):
    p = jerkin(rand(0.21, 0.816), rand(-1.4, 0.961), 0.007)
    bead(p, rand(0.002, 0.006), torso, flour)
w = group("Hopper")


def hopper(t, v):
    r = 0.134 + 0.181 * t + 0.008 * cos(v * 23 * tau)
    return binp + V(
        (r * sin(v * tau) - 0.09 * t, r * cos(v * tau) + 0.139 * t, 0.597 * t)
    )


grid(
    13,
    113,
    lambda t, v: (hopper(t, v), w, uv(301 + 43 * sin(v * 11 * tau), 281 - 164 * t)),
    panel,
)
for i in range(21):
    tube(lambda t: hopper(t, i / 21), 0.004, w, wood)
for t in [0.017, 0.514, 0.861]:
    tube(lambda v: hopper(t, v), 0.023, w, iron, 77, 8)
    for i in range(27):
        bead(
            hopper(t, i / 27) + 0.019 * V((sin(tau * i / 27), cos(tau * i / 27), 0)),
            0.008,
            w,
            brass,
        )
oval(
    binp + V((-0.091, 0.139, 0.581)), 0.311 * X, 0.314 * Y, 0.051 * Z, flour, w, 33, 15
)
for j in range(3):
    w = group("Flour")
    for i in range(61):
        c = hopper(0.993, 0.743) + V(
            (rand(-0.036, 0.016), rand(-0.161, 0.039), rand(-0.591, 0.036))
        )
        bead(c, rand(0.002, 0.009), w, flour)
w = group("Loaf")
oval(bread, 0.147 * X, 0.096 * Y, 0.101 * Z, wheat, w, 23, 11)
for j in range(3):
    p = bread + X * (j - 1) * 0.066
    oval(p + 0.061 * Z, 0.051 * X, 0.067 * Y, 0.056 * Z, wheat, w)
    arc([p - 0.09 * Y, p - 0.047 * Y + 0.081 * Z, p + 0.087 * Z], 0.004, w, flour)
ring(bread, X * 0.149, Y * 0.1, 0.006, w, linen)
ring(bread, Y * 0.099, Z * 0.117, 0.006, w, linen)
arc([bread + 0.079 * Z, root - 0.171 * X - 0.21 * Y + 0.144 * Z], 0.009, w, linen)


def apron(t, v):
    a = (v - 0.5) * 2.726
    return root + V(
        (
            (0.277 + 0.097 * t) * sin(a),
            -(0.23 + 0.136 * t + 0.011 * sin(26 * a)) * cos(a),
            0.111 - 0.576 * t + 0.023 * t * sin(7 * a),
        )
    )


grid(
    19,
    71,
    lambda t, v: (apron(t, v), group("Hem"), uv(363 + 221 * v, 643 + 369 * t)),
    panel,
)
for s in sides:
    p = binp + 0.113 * s * X
    q = jerkin(0.091, pi + s * 0.441, 0.017)
    arc(
        [
            q,
            p - 0.041 * Z,
            p,
            p + 0.119 * Z - 0.311 * Y,
            jerkin(0.718, pi + s * 0.671, 0.016),
        ],
        0.021,
        torso,
        wood,
    )
    for i in range(3):
        ring(
            p + V((0, -0.109 * i, 0.039 * i)), 0.024 * X, 0.024 * Z, 0.006, torso, brass
        )
arc([binp - 0.154 * X, binp + 0.154 * X], 0.031, torso, iron)


def limb(start, knee, end, upper, lower, radii, patch):
    def point(u, v):
        c = path([start, knee, end], u)
        d = (
            path([start, knee, end], min(1, u + 0.001))
            - path([start, knee, end], max(0, u - 0.001))
        ).normalized()
        a = X.cross(d).normalized()
        h = a * cos(tau * v) + d.cross(a) * sin(tau * v)
        r = mesh.smooth(radii, (len(radii) - 1) * u)
        return c + h * (
            r
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
    return point, weights


for s in sides:
    a, k, h = legs[s]
    shoe = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(411 + 31 * sin(v * tau), 1024 + 127 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.55 * t * t
        return h + V(
            (
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(327 + 23 * sin(v * tau), 1281 + 149 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (413, 1339))
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.059 * k,
                        -0.116 + 0.019 * i,
                        0.025 - 0.011 * i + 0.028 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.005,
            shoe,
            tar,
            9,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.093, 0.091, 0.085, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            336 + 23 * sin(tau * v),
            323 + 91 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 334))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(337, 511 if i < 0.55 else 556, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for i in range(7):
        tube(
            lambda t: sleeve(0.496 + 0.054 * i, t),
            0.017,
            group(lower),
            leather if i % 3 else wood,
            23,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        arc([h, grip + 0.019 * Y, grip + 0.017 * X], 0.046, w, skin)
        for j in range(4):
            p = grip + Z * (0.026 * j - 0.039)
            arc(
                [
                    p - 0.031 * X,
                    p - 0.046 * Y,
                    p + 0.029 * X - 0.033 * Y,
                    p + 0.031 * X,
                ],
                0.014,
                w,
                skin,
            )
        arc(
            [
                h + 0.029 * X,
                grip + 0.039 * X + 0.046 * Z,
                grip + 0.013 * X + 0.026 * Z - 0.039 * Y,
            ],
            0.017,
            w,
            skin,
        )
    else:
        q = axle - 0.109 * Y - 0.127 * Z
        arc([h, h + 0.133 * X - 0.139 * Y, q], 0.049, w, skin, 21)
        for i in range(4):
            p = q - 0.013 * X + 0.029 * i * Z - 0.039 * Z
            arc(
                [p, p - 0.061 * X - 0.019 * Y, p - 0.117 * X - 0.011 * Y + 0.019 * Z],
                0.014,
                w,
                skin,
            )
        arc([q + 0.016 * X, q + 0.061 * Z, q - 0.067 * X + 0.091 * Z], 0.017, w, skin)

w = group("Rasp")
arc([grip + 0.147 * Z, grip - 0.117 * Z], 0.027, w, wood)
for s in sides:
    ring(grip + s * 0.123 * Z, 0.029 * X, 0.029 * Y, 0.007, w, brass)
box(grip - 0.581 * Z, 0.031 * X, 0.012 * Y, 0.463 * Z, w, steel)
for i in range(44):
    p = grip - 0.159 * Z - i * 0.019 * Z
    for s in sides:
        box(p + s * 0.014 * Y, X * 0.029 + 0.009 * Z, 0.003 * Y, 0.003 * Z, w, iron)
w = group("Axle")
arc([axle + 0.111 * Y, axle - 0.076 * Y], 0.029, w, brass)
w = group("Wheel")
oval(axle, X * 0.223, Y * 0.036, Z * 0.223, wood, w, 53, 14)
for i in range(30):
    a = i * tau / 30
    n = X * sin(a) + Z * cos(a)
    d = X * cos(a) - Z * sin(a)
    if i % 10 != 0:
        box(axle + 0.239 * n, d * 0.014, 0.039 * Y, 0.021 * n, w, brass)
    if i % 5 == 0:
        box(axle - 0.034 * Y + 0.116 * n, d * 0.019, Y * 0.013, n * 0.093, w, leather)
    bead(axle - 0.053 * Y + 0.211 * n, 0.006, w, brass)
ring(axle - 0.034 * Y, X * 0.218, Z * 0.218, 0.011, w, copper, 63)
oval(axle - 0.051 * Y, X * 0.061, Y * 0.017, Z * 0.061, brass, w)
mesh.finish("A loaf in ten")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 19, 26, 46)
    focus = cue(11, 30, 36, 49)
    cast = cue(34, 50, 50.01, 81)
    settle = cue(52, 64, 75, 94)
    gleam = cue(27, 44, 55, 72)
    hit = beat("Hit", 0.012, 0.232, 0.291, 0.833)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.031, 0.33, 0.716, 0.991)
    exchange = beat("Victory", 0.302, 0.537, 0.612, 0.859)
    kneel = beat("Yield", 0.012, 0.936)
    bow = beat("Yield", 0.391, 0.961)
    breath = sin(p)
    offset = V(
        (
            0.013 * breath
            + 0.052 * step * cos(p)
            - 0.032 * gather
            + 0.014 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.039 * gather - 0.168 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.062 * step
            - 0.023 * step * cos(p * 2)
            - 0.019 * gather
            - 0.054 * cast
            - 0.093 * hit
            - 0.081 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.208 * cos(phase) * F + 0.086 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.079) * 1.9)))
    turn = Q(
        Z,
        0.028 * breath
        + 0.052 * step * sin(p)
        + -0.367 * gather
        + 0.396 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.197 * cast
        + 0.034 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.107
            + 0.109 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.511 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.213 * examine
            - 0.147 * exchange
            + 0.319 * bow,
        ),
    )
    key(
        "Wrap",
        Q(
            X,
            0.041 * breath
            + 0.194 * step
            + 0.153 * gather
            + 0.243 * cast
            + 0.183 * hit
            + 0.136 * examine
            + 0.113 * bow,
        ),
    )
    key("Rasp", Q())
    key(
        "Axle",
        Q(
            Z,
            0.063 * breath
            + 0.126 * step
            + 0.157 * gather
            - 0.093 * cast
            + 0.131 * hit
            - 0.113 * exchange,
        ),
    )
    key(
        "Wheel",
        Q(
            Y,
            0.153 * sin(p)
            + 0.247 * step * cos(p)
            - 0.416 * gather
            + 3.017 * cast
            + 0.319 * hit
            + 3.047 * exchange,
        ),
    )
    key(
        "Hopper",
        Q(
            Y,
            0.047 * breath
            + 0.093 * step
            - 0.021 * gather
            + 0.141 * cast
            + 0.113 * hit
            - 0.117 * exchange,
        ),
    )
    key(
        "Flour",
        Q(
            Y,
            0.143 * sin(p)
            + 0.261 * step
            + 0.211 * gather
            + 0.167 * cast
            + 0.139 * hit
            - 0.139 * examine,
        ),
        -Z * (0.069 * breath + 0.23 * cast + 0.147 * exchange),
    )
    key(
        "Loaf",
        Q(
            Y,
            0.163 * breath
            + 0.171 * step
            + 0.191 * gather
            - 0.197 * cast
            + 0.181 * hit
            - 0.237 * exchange,
        ),
    )
    key(
        "Cap",
        Q(
            Y,
            0.174 * sin(p)
            + 0.246 * step
            + 0.213 * gather
            - 0.251 * cast
            + 0.311 * hit
            - 0.316 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.071 * sin(phase)
                    + 0.129 * step
                    + 0.213 * cast
                    + 0.117 * hit
                    + 0.131 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.539
                    + 0.037 * sin(phase)
                    - 0.131 * gather
                    + 0.247 * cast
                    - 0.121 * hit
                    - 0.067 * examine,
                    -0.297
                    + 0.151 * step * cos(p)
                    + 0.091 * gather
                    - 0.721 * cast
                    - 0.131 * hit
                    - 0.169 * examine,
                    1.311
                    + 0.039 * breath
                    + 0.056 * step
                    + 0.339 * gather
                    + 0.181 * focus
                    + 0.093 * cast
                    + 0.191 * hit
                    + 0.087 * examine
                    + 0.113 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.061
                + 0.071 * sin(p)
                - 0.113 * gather
                + 0.171 * cast
                + 0.139 * hit
                - 0.067 * examine,
            ) @ Q(
                X,
                -0.141
                + 0.101 * sin(phase)
                + 0.134 * step * cos(p)
                - 0.113 * gather
                - 0.217 * focus
                - 1.561 * cast
                - 0.139 * settle
                - 0.239 * hit
                - 0.371 * exchange
                + 0.111 * bow,
            )
        else:
            target = V(
                (
                    0.286
                    + 0.016 * sin(phase)
                    + 0.117 * gather
                    + 0.223 * cast
                    - 0.083 * hit
                    - 0.119 * examine
                    - 0.051 * bow,
                    -0.346
                    + 0.057 * step * cos(p)
                    - 0.127 * gather
                    + 0.029 * cast
                    - 0.131 * hit
                    - 0.237 * examine
                    - 0.191 * bow,
                    1.333
                    + 0.017 * sin(p)
                    + 0.069 * step
                    + 0.096 * gather
                    - 0.034 * cast
                    + 0.061 * settle
                    + 0.146 * hit
                    + 0.199 * examine
                    + 0.071 * exchange
                    - 0.126 * bow,
                )
            )
            rotation = Q(
                Z,
                0.056 * sin(phase)
                - 0.113 * gather
                + 0.137 * cast
                + 0.099 * hit
                - 0.201 * examine,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.691 * X + 0.196 * Y - 0.713 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)


bake(rig, (116, 48, 94, 26, 112, 76), pose)
