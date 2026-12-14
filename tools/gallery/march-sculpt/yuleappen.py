"""Yule Appen • Road drummer. Blender 4.3 -- model.glb."""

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
    "Yule Appen", bpy.data.armatures.new("Blind Caravan")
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
rng = random.Random(61929)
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
    elbow = V((s * 0.367, 0.01, 1.333))
    wrist = V((s * 0.431, -0.25, 1.047)) if s < 0 else V((0.431, -0.25, 1.047))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
table = V((0, -0.418, 1.232))
joint("Tabor", table, table - 0.261 * Z, "Root")
joint("Cover", table, table + 0.052 * Z, "Tabor")
joint("Gourds", V((-0.211, -0.067, 1.193)), V((-0.381, -0.137, 0.831)), "Root")
joint("Shroud", chest + 0.147 * Y, chest + 0.337 * Y - 0.54 * Z, "Root")
tips = {}
for s in sides:
    a, k, h = arms[s]
    c = h - 0.081 * Y
    tips[s] = c + V((-0.241 * s, -0.143, -0.071))
    joint(f"Beater.{s}", c, tips[s], f"Hand.{s}")
    p = head + V((s * 0.027, -0.081, -0.121))
    joint(f"Plait.{s}", p, p - 0.117 * Z, "Head")
    joint(f"Fringe.{s}", a, a + 0.173 * s * X - 0.137 * Z, "Chest")
    joint(f"Knock.{s}", tips[s], tips[s] + 0.035 * Z, f"Beater.{s}")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/brine_caravan/yule_appen.png"
panel = mesh.front = paint(
    "Drum road", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.205, 0.089, 0.046))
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
mm = 0.000468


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
    (-269, 84, -82, 113),
    (-246, 124, -51, 149),
    (-211, 141, -33, 166),
    (-151, 157, -20, 186),
    (-111, 162, -9, 197),
    (-77, 177, -1, 203),
    (-45, 176, 1, 208),
    (0, 167, 7, 211),
    (61, 176, 16, 216),
    (121, 181, 17, 223),
    (171, 174, 24, 191),
    (218, 146, 32, 163),
    (255, 99, 33, 108),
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
        47 * g(x + 7 * side, z - 12, 29, 71)
        + 55 * g(x - 9 * side, z + 49, 33, 57)
        + 49 * g(x, z + 81, 26, 19)
        + 34 * g(x - 33, z + 91, 29, 19)
    )
    brow = (
        45 * g(x - 78, z - 46 - 0.25 * (x - 65) + 7 * side, 66, 28)
        - 25 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        41 * g(x - 101, z + 48, 49, 39)
        - 14 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        37 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = 22 * g(x, z + 229, 49, 32) - 12 * g(x, z + 191, 57, 11)
    return -(nose + brow + cheek + lips + chin) - 3 * side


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
    p = np.full(x.shape + (3,), (0.48, 0.299, 0.221))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.443, 0.249, 0.193), 0.71)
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
    glaze(x, z + 56, 27, 54, (0.677, 0.419, 0.293), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.529, 0.298, 0.191), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.59, 0.343, 0.253), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Sun blindness", p, 0.613)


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
            s * (39 + 88 * u), -4 + 4 * u + k * (14 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.324, 0.289, 0.26)), s > 0)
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
    center = cornea(0.511 - 0.023 * s, 0.479)[0] + F * 0.00045
    oval(
        center,
        X * 0.0072,
        Y * 0.0025,
        Z * 0.0072,
        finish("Leukoma", (0.36, 0.296, 0.287), 0.09, 0.211),
        H,
        21,
        9,
    )

    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 25 + 0.271 * (x - 21) - 5 * s + 19 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            hair,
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
    lambda u: facepos(96 * u - 48, -143 - 0.0013 * (96 * u - 48) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (39 + 88 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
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

blue = finish("Salt midnight", (0.023, 0.023, 0.037), 0.127)
hemp = finish("Saffron", (0.361, 0.163, 0.037))
rust = finish("Henna", (0.078, 0.012, 0.002))
cord = finish("Madder", (0.174, 0.016, 0.006))
pelt = finish("Hide", (0.44, 0.291, 0.183))
# Ridges of sun scarring split at the tear trough.
for s in sides:
    for j in range(3):
        arc(
            [
                facepos(s * x, z, 2)
                for x, z in [
                    (49 + 13 * j, 11),
                    (61 + 12 * j, 34),
                    (52 + 19 * j, 63),
                    (71 + 17 * j, 87 + 23 * j),
                ]
            ],
            0.00072,
            H,
            pelt,
            13,
            5,
        )
    arc(
        [
            facepos(s * x, z, 2.53)
            for x, z in [(61, -12), (67, -26), (57, -42), (84, -69), (82, -81)]
        ],
        lambda t: 0.0014 * (1 - t * 0.71),
        H,
        pelt,
        13,
    )
    for i in range(2):
        tube(
            lambda t: facepos(
                s * (19 + 109 * t), 93 + 24 * i + 9 * t + 3 * sin(12 * t), 2
            ),
            0.00071,
            H,
            fold,
            19,
            5,
        )
oval(head + 0.063 * Z + 0.031 * Y, 0.094 * X, 0.093 * Y, 0.091 * Z, hair, H, 23, 13)
for i in range(231):
    a = rand(0, tau)
    b = rand(0.021, 1.946 - 0.499 * cos(a))
    q = head + V(
        (
            0.097 * sin(a) * sin(b),
            0.031 - 0.096 * cos(a) * sin(b),
            0.063 + 0.096 * cos(b),
        )
    )
    r = rand(0.006, 0.013)
    oval(q, 0.013 * X, 0.014 * Y, 0.012 * Z, hair, H, 7, 5)
    tube(
        lambda t: q + (r * cos(9 * t)) * X + (r * sin(9 * t)) * Y + 0.012 * Z * t,
        0.003,
        H,
        hair if i % 12 else whisker,
        9,
        4,
    )
for s in sides:
    c = head + V((s * 0.027, -0.081, -0.121))
    oval(c + 0.013 * Z + 0.017 * Y, 0.024 * X, 0.029 * Y, 0.036 * Z, hair, H, 17, 12)
    for j in range(41):
        p = facepos(s * (3 + 1.11 * j), -116 - j * 0.391, 2)
        q = facepos(s * (69 + rand(-7, 7)), -154 - rand(1, 19), 9)
        arc(
            [p, p + F * 0.007 - 0.009 * Z, q + 0.004 * Z, q],
            lambda t: 0.0027 * (1 - t * 0.641),
            H,
            hair if j % 17 else whisker,
            12,
            5,
        )
        a = j * 0.022
        p = facepos(s * (3 + 147 * a), -167 + 132 * a * a, 4)
        q = c + V((rand(-0.02, 0.02), rand(-0.012, 0.007), -0.004))
        arc(
            [p, p + V((0.002 * s, -0.011, -0.018)), q + 0.012 * s * X, q],
            lambda t: 0.0033 * (1 - 0.51 * t),
            H,
            hair if j % 31 else whisker,
            13,
            5,
        )
    w = group(f"Plait.{s}")
    for j in range(4):
        ring(c - 0.006 * j * Z, 0.016 * X, 0.018 * Y, 0.004, w, brass, 13)
    for j in range(3):
        tube(
            lambda t: c
            + V(
                (
                    0.008 * sin(13 * t + j * tau / 3) + 0.007 * t * cos(t * 9),
                    0.009 * cos(13 * t + j * tau / 3) - 0.013 * t,
                    -0.109 * t,
                )
            ),
            lambda t: 0.009 * (1 - t * 0.83),
            w,
            hair,
            21,
            6,
        )
for i in range(89):
    x = rand(-99, 99)
    s = 1 if x > 0 else -1
    q = head + V((0.027 * s, -0.081, -0.121))
    p = facepos(x, -171 + 0.04 * abs(x) + rand(-9, 9), 5)
    m = p + V((-0.007 * s, -0.007, rand(-0.031, -0.016)))
    arc(
        [p, m, q + V((rand(-0.017, 0.016), rand(-0.013, 0.003), -0.009))],
        lambda t: 0.0038 * (1 - t * 0.713),
        H,
        whisker if i % 31 == 0 else hair,
        11,
        5,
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
        uv(581 + 19 * sin(v * tau), 494 - 127 * u),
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


for j in range(7):
    tube(
        lambda t: jerkin(0.249 + j * 0.011, tau * t, 0.013),
        0.009,
        waist,
        leather if j not in (0, 6) else copper,
        56,
        6,
    )
# Diagonal baldric and diamond clasp
for i in range(7):
    tube(
        lambda t: jerkin(
            0.251 + t * 0.617, -1.107 + 2.276 * t + 0.053 * (i - 3), 0.012
        ),
        0.009,
        lambda u: jw(0.251 + u * 0.617),
        leather if i not in (0, 6) else wood,
        31,
    )
b = jerkin(0.566, 0.037, 0.027)
arc(
    [b + 0.053 * Z, b + 0.051 * X, b - 0.053 * Z, b - 0.051 * X, b + 0.053 * Z],
    0.007,
    torso,
    brass,
    21,
)
for j in range(9):
    p = jerkin(0.319 + 0.054 * j, 0.062, 0.014)
    arc([p - 0.039 * X, p + 0.017 * Z], 0.003, torso, wood, 11, 5)
for s in sides:
    a = arms[s][0]
    w = group(f"Fringe.{s}")
    for j in range(17):
        b = head - 0.157 * Z + 0.082 * s * X + (0.017 * j - 0.093) * Y
        q = a + V((s * rand(0.104, 0.155), 0.018 * j - 0.128, rand(-0.149, -0.026)))
        arc(
            [b, b + 0.097 * s * X + 0.013 * Z, q + 0.137 * Z, q],
            lambda t: 0.022 * (1 - t**3),
            w,
            blue if j % 5 else hemp,
            16,
        )
    for j in range(3):
        tube(
            lambda t: jerkin(
                0.866 - 0.571 * t, s * (1.01 - 0.276 * t + 0.067 * j), 0.014
            ),
            0.009,
            lambda u: jw(0.866 - 0.571 * u),
            wood,
            22,
        )

    def tail(t, v):
        a = 0.271 + v * 3.09
        r = 0.217 + 0.159 * t + 0.034 * sin(14 * a + 2 * t) + 0.076 * t * cos(a)
        return V(
            (
                s * r * sin(a),
                -r * cos(a),
                1.16
                - 0.722 * t
                - 0.109 * t * cos(a * 4)
                + 0.073 * t * sin(8 * a)
                + 0.043 * t * t * sin(28 * a),
            )
        )

    w = group(f"Tail.{s}")
    grid(
        26,
        63,
        lambda t, v: (tail(t, v), w, uv(393 + 43 * sin(21 * v), 964 + t * 153)),
        panel,
        s < 0,
    )
    for t in [0.917, 0.931, 0.943, 0.99]:
        tube(lambda v: tail(t, v), 0.008, w, hemp if t < 0.98 else blue, 84, 5)
    for j in range(11):
        v = j / 10
        p = tail(1, v)
        arc(
            [p, p - 0.041 * Z + 0.013 * X, p - rand(0.031, 0.061) * Z],
            lambda t: 0.011 * (1 - t),
            w,
            blue,
            8,
            5,
        )


def back(t, v):
    a = (v - 0.5) * 2.481
    return V(
        (
            (0.264 + 0.103 * t) * sin(a) - 0.129 * t,
            0.063 + (0.153 + 0.231 * t) * cos(a) + 0.044 * sin(7 * a + 8 * t),
            1.671 - 0.929 * t + 0.094 * v + 0.133 * t * sin(37 * v),
        )
    )


grid(
    27,
    47,
    lambda t, v: (
        back(t, v),
        mix("Chest", "Shroud", ease(t / 0.629)),
        uv(201 + 19 * sin(v * 31), 509 + t * 119),
    ),
    panel,
)
for j in range(11):
    tube(
        lambda t: back(t, j / 10),
        0.006,
        lambda t: mix("Chest", "Shroud", ease(t / 0.629)),
        blue if j % 4 else hemp,
        26,
    )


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
        lambda u, v: uv(604 + 17 * sin(v * tau), 941 + 183 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(529 + 32 * sin(v * tau), 1228 + 137 * u)),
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
            689 + 122 * sin(pi * u * 0.807) + 19 * sin(tau * v),
            334 + 226 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (303, 322))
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
    w = group(f"Hand.{s}")
    # Raised rings, serpentine paths and sunbursts stained on the arms.
    for j in range(2):
        b = 0.329 + 0.344 * j
        for r in (0.029, 0.047, 0.072):
            tube(
                lambda t: sleeve(b + r * cos(t * tau), 0.5 + r * sin(t * tau)),
                0.0034,
                sw(b),
                rust,
                23,
                4,
            )
        for i in range(12):
            q = i * tau / 12
            tube(
                lambda t: sleeve(
                    b + (0.077 + 0.039 * t) * cos(q),
                    0.5 + (0.077 + 0.039 * t) * sin(q + 0.168 * sin(6 * t)),
                ),
                0.003,
                sw(b),
                rust,
                7,
                4,
            )
    for j in range(3):
        tube(
            lambda t: sleeve(
                0.576 + t * 0.311, 0.112 + 0.131 * sin(10 * t) + 0.024 * j
            ),
            0.0038,
            lambda t: sw(0.576 + t * 0.311),
            rust,
            27,
        )
    c = h - 0.081 * Y
    oval(h - 0.047 * Y, 0.047 * X, 0.068 * Y, 0.042 * Z, skin, w, 13, 11)
    axis = (tips[s] - c).normalized()
    perp = axis.cross(Z).normalized()
    for j in range(4):
        p = c + axis * (j * 0.026 - 0.039)
        arc(
            [
                p + 0.032 * perp,
                p + 0.039 * Z,
                p + 0.038 * perp - 0.023 * Z,
                p - 0.025 * Z,
                p - 0.019 * perp - 0.008 * Z,
            ],
            lambda t: 0.014 - 0.004 * t,
            w,
            skin,
            17,
            7,
        )
    arc(
        [h - 0.033 * s * X, c + 0.043 * Z, c - 0.028 * s * X + 0.014 * Z],
        0.017,
        w,
        skin,
        11,
    )

w = group("Tabor")
for s in sides:
    p = V((s * 0.191, 0.044, 1.718))
    q = table + 0.239 * s * X
    arc([p, p - 0.149 * Y, q + 0.086 * Z + 0.031 * Y, q], 0.019, w, wood, 21)
    ring(q, 0.031 * X, 0.041 * Z, 0.007, w, brass)
    c = arms[s][2] - 0.081 * Y
    d = tips[s]
    v = (d - c).normalized()
    shaft = group(f"Beater.{s}")
    arc([c - 0.093 * v, d], 0.013, shaft, wood)
    for j in range(6):
        bead(d - v * (0.047 + j * 0.005), 0.018, shaft, cord if j % 2 else brass)
    knob = group(f"Knock.{s}")
    oval(d, 0.046 * X, 0.046 * Y, 0.046 * Z, pelt, knob, 15, 9)
    for j in range(5):
        ring(
            d,
            (X * cos(0.628 * j) + Y * sin(0.628 * j)) * 0.046,
            Z * 0.046,
            0.002,
            knob,
            hemp,
            18,
            4,
        )
# A hollow, double-skinned tabor. The upper membrane responds independently.
cover = group("Cover")


def circle(a):
    return cos(a) * X + sin(a) * Y


def leatherhead(t, v):
    return table + 0.244 * t * circle(v * tau)


grid(
    14,
    64,
    lambda t, v: (
        leatherhead(t, v),
        mix("Cover", "Tabor", ease(t)),
        uv(515 + t * 96 * cos(tau * v), 677 + t * 31 * sin(tau * v)),
    ),
    panel,
)
grid(
    17,
    63,
    lambda t, v: (
        table + 0.246 * circle(v * tau) - 0.262 * t * Z,
        w,
        uv(541 + 21 * sin(9 * tau * v), 773 + 96 * t),
    ),
    panel,
)
oval(table - 0.259 * Z, 0.241 * X, 0.241 * Y, 0.008 * Z, pelt, w, 29, 7)
for z in (0, 0.231):
    for j in range(5):
        ring(
            table - (z + 0.006 + j * 0.006) * Z,
            0.244 * X,
            0.244 * Y,
            0.008,
            w,
            brass if j in (0, 4) else copper,
            53,
            5,
        )
for j in range(13):
    a = tau * j / 13
    u = circle(a)
    v = circle(a + pi / 2)
    b = table + 0.251 * u - 0.129 * Z
    ring(b, 0.036 * v, 0.036 * Z, 0.003, w, copper, 16, 4)
    bead(b, 0.014, w, brass)
    for g in range(8):
        d = cos(g * pi / 4) * v + sin(g * pi / 4) * Z
        arc([b, b + 0.036 * d], 0.002, w, brass, 4, 4)
    b = table + 0.26 * u - 0.019 * Z
    bead(b, 0.015, w, cord)
    for s in sides:
        q = table + 0.26 * circle(a + s * pi / 13) - 0.239 * Z
        arc([b, q], 0.0064, w, cord, 8)
        bead(q, 0.014, w, cord)
w = group("Gourds")
for j in range(3):
    b = V((-0.221, -0.071, 1.214))
    q = b + V((-0.119 - 0.047 * sin(3 * j), -0.094 * j, -0.179 - 0.084 * j))
    arc([b, q + 0.077 * Z, q], 0.007, w, leather)
    oval(q, 0.059 * X, 0.062 * Y, 0.07 * Z, hemp, w, 16, 11)
    oval(q - 0.017 * Y + 0.067 * Z, 0.026 * X, 0.03 * Y, 0.047 * Z, amber, w)
    p = q - 0.059 * Y + 0.013 * Z
    ring(p, 0.019 * X, 0.023 * Z, 0.004, w, leather)
    oval(p, 0.019 * X, 0.007 * Y, 0.023 * Z, sable, w)

mesh.finish("Drum in the dark")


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
            - 0.062 * cast
            - 0.069 * hit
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
        + 0.263 * gather
        - 0.113 * cast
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
            0.126 * sin(p)
            - 0.218 * gather
            + 0.284 * settle
            - 0.464 * hit
            + 0.296 * exchange,
        )
        @ Q(
            Y,
            0.137
            + 0.081 * cos(p)
            - 0.121 * cast
            + 0.291 * hit
            - 0.143 * examine
            - 0.313 * bow,
        )
        @ Q(
            X,
            -0.141
            + 0.041 * sin(p)
            + 0.131 * cast
            - 0.226 * hit
            - 0.077 * exchange
            + 0.531 * bow,
        ),
    )
    key(
        "Shroud",
        Q(
            X,
            0.086 * cos(p)
            + 0.164 * step
            + 0.123 * gather
            + 0.186 * cast
            + 0.204 * hit
            + 0.211 * examine
            + 0.196 * bow,
        ),
    )
    key(
        "Gourds",
        Q(
            Y,
            0.086 * sin(p)
            + 0.113 * step
            + 0.179 * gather
            + 0.231 * cast
            + 0.164 * hit
            + 0.317 * examine
            + 0.152 * bow,
        )
        @ Q(
            X,
            0.069 * cos(p)
            + 0.177 * step * cos(p)
            - 0.236 * gather
            + 0.219 * cast
            - 0.195 * hit
            + 0.449 * exchange
            - 0.124 * bow,
        ),
    )
    key(
        "Tabor",
        Q(
            Z,
            0.062 * breath
            + 0.114 * step * cos(p)
            + 0.089 * gather
            - 0.126 * cast
            + 0.183 * hit
            - 0.145 * examine
            + 0.113 * bow,
        ),
    )
    key(
        "Cover",
        Q(),
        -Z * (0.002 * (1 + cos(2 * p)) + 0.013 * cast + 0.005 * hit + 0.012 * exchange),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.819 * s
        key(
            f"Plait.{s}",
            Q(
                X,
                -0.263
                + 0.161 * sin(phase)
                + 0.271 * step
                - 0.243 * gather
                + 0.313 * cast
                - 0.334 * hit
                + 0.231 * examine
                - 0.326 * bow,
            ),
        )
        key(
            f"Fringe.{s}",
            Q(
                Y,
                -s
                * (
                    0.09 * sin(phase)
                    + 0.146 * step
                    + 0.176 * gather
                    + 0.349 * cast
                    + 0.271 * hit
                    + 0.373 * examine
                    - 0.119 * bow
                ),
            ),
        )
        # Work backwards from the centre of the padded head, keeping the grip rigid.
        start = chest + turn @ (a - chest)
        tap = (1 + s * cos((2 if step else 1) * p)) * 0.5
        if name == "Attack":
            tap = (
                1 - cue(10, 19, 19.01, 37) - 0.831 * cue(39, 61, 79, 94)
                if s > 0
                else 1 - cue(0, 31, 31.01, 43)
            )
        if name == "Victory":
            tap = 0.5 + 0.5 * cos(5 * p + s * pi / 2)
        if name == "Hit":
            tap = 0.5 + hit * 0.3
        if name == "Yield":
            tap = 0.31 + 0.18 * bow
        lift = (
            0.391 * tap
            + 0.097 * gather * tap
            + 0.128 * hit
            + 0.196 * examine * (1 - exchange)
            + 0.058 * bow
        )
        reach = cast if s < 0 else 0
        rotation = Q(Z, s * (1.171 * reach - 0.046 * tap)) @ Q(
            X,
            -1.131 * tap
            - 0.294 * gather
            - 0.37 * hit
            - 0.279 * examine
            - 0.312 * reach
            + 0.06 * bow,
        )
        drum = table + 0.089 * s * X + 0.021 * Y + 0.046 * Z
        tip = drum + V(
            (
                s
                * (
                    0.354 * tap
                    + 0.087 * gather
                    + 0.091 * hit
                    + 0.114 * examine
                    - 0.17 * reach
                ),
                0.029 * tap - 0.101 * hit - 0.936 * reach,
                lift + 0.144 * reach,
            )
        )
        target = tip - rotation @ (tips[s] - h)
        line = target - start
        target -= line.normalized() * max(
            0, line.length - (a - k).length - (h - k).length + 0.005
        )
        top, low, slide = solve(
            a, k, h, start, target, 0.851 * s * X + 0.039 * Y - 1.461 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
        key(f"Beater.{s}", Q())
        key(f"Knock.{s}", Q(X, 0.039 * breath + 0.317 * reach))
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.067
                    + 0.023 * sin(phase)
                    + 0.129 * step
                    + 0.121 * cast
                    + 0.193 * hit
                    + 0.107 * bow
                ),
            )
            @ Q(X, 0.071 * cos(phase) - max(0, clearance - 0.099) * 1.73),
        )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
