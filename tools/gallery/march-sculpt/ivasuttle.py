"""Iva Suttle • Tea bearer. Blender 4.3 -- model.glb."""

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
    "Iva Suttle", bpy.data.armatures.new("Penny Mourners")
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
rng = random.Random(89161)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.872))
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
    elbow = V((s * 0.344, 0.01, 1.329))
    wrist = V((s * 0.439, -0.251, 1.081)) if s < 0 else V((0.476, -0.263, 1.068))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
handle = arms[-1][2] - 0.09 * Y - 0.037 * Z
tray = arms[1][2] - 0.109 * Y + 0.041 * Z
cup = tray + 0.044 * Z
joint("Kettle", handle, handle - 0.347 * Z, "Hand.-1")
joint("Steam", handle - 0.098 * Z + 0.231 * X, handle + 0.071 * Z + 0.231 * X, "Kettle")
joint("Tray", tray, tray + 0.044 * Z, "Hand.1")
joint("Sixth", cup, cup + 0.061 * Z, "Tray")
joint("Crystal", cup + 0.031 * Z, cup + 0.119 * Z, "Sixth")
joint("Shawl", chest + 0.127 * Y, chest + 0.316 * Y - 0.691 * Z, "Root")
for i in range(5):
    p = V(((i - 2) * 0.084, -0.237 + 0.014 * (i - 2) ** 2, 1.164))
    joint(f"Cup.{i}", p, p - 0.111 * Z, "Root")
for s in sides:
    p = head + V((s * 0.043, -0.119, 0))
    joint(f"Lens.{s}", p, p + 0.031 * Z, "Head")
    joint(f"Cord.{s}", p + s * 0.039 * X, p + s * 0.051 * X - 0.217 * Z, "Head")
    joint(f"Cuff.{s}", arms[s][2], arms[s][2] - 0.314 * Z, f"Forearm.{s}")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/penny_mourners/iva_suttle.png"
panel = mesh.front = paint(
    "Tea bearer cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.247, 0.139, 0.091))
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
    (-281, 1, -136, 0.5),
    (-269, 51, -111, 94),
    (-246, 81, -77, 139),
    (-211, 94, -49, 151),
    (-151, 119, -27, 167),
    (-111, 129, -16, 183),
    (-77, 149, -4, 197),
    (-45, 154, 2, 206),
    (0, 151, 12, 207),
    (61, 163, 19, 213),
    (121, 171, 17, 214),
    (171, 157, 31, 186),
    (218, 139, 34, 166),
    (255, 89, 33, 111),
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
        49 * g(x, z - 12, 21, 87)
        + 61 * g(x - 7 * side, z + 49, 31, 55)
        + 49 * g(x, z + 81, 26, 19)
        + 39 * g(x - 31, z + 101, 24, 21)
    )
    brow = (
        37 * g(x - 71, z - 51 + 0.27 * (x - 65) + 9 * side, 54, 29)
        - 28 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        36 * g(x - 101, z + 48, 49, 39)
        - 24 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        31 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = 28 * g(x, z + 229, 48, 29) - 12 * g(x, z + 191, 57, 11)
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
    p = np.full(x.shape + (3,), (0.527, 0.377, 0.281))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.473, 0.286, 0.211), 0.71)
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
    glaze(x, z + 56, 27, 54, (0.71, 0.431, 0.317), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.634, 0.371, 0.29), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.677, 0.437, 0.321), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(83):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Pallor", p, 0.613)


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
            s * (31 + 81 * u), -4 + 4 * u + k * (16 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.347, 0.329, 0.284)), s > 0)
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
    center = cornea(0.503 - 0.023 * s, 0.579)[0] + F * 0.00045
    oval(
        center,
        X * 0.0065,
        Y * 0.00196,
        Z * 0.0065,
        finish("Ink", (0.368, 0.391, 0.424), 0.09, 0.211),
        H,
        21,
        9,
    )

    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 51 - 9 * s - 0.239 * (x - 43) + 17 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            whisker,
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
        v = facepos(s * (31 + 81 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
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

milk = finish("Pewter hair", (0.463, 0.389, 0.326), 0.127, 0.39)
silk = finish("Glass cord", (0.039, 0.203, 0.051), 0.147, 0.413)
pine = finish("Velvet", (0.017, 0.039, 0.029), 0.063, 0.337)
gilt = finish("Penny", (0.276, 0.147, 0.064), 0.731, 0.281)
soot = finish("Market black", (0.024, 0.019, 0.017), 0.174, 0.41)
china = finish("Last cup", (0.557, 0.496, 0.451), 0.137, 0.323)
flower = finish("Blue print", (0.067, 0.094, 0.173))
frost = finish("Ice", (0.193, 0.447, 0.811), 0.214, 0.161, 1.413)
white = finish("Rime", (0.481, 0.741, 0.963), 0.161, 0.116, 1.53)
steam = finish("Last breath", (0.173, 0.233, 0.274), 0.096, 0.361)
# Thin waterline around a mouth caught on a high note.
lip = facepos(0, -148, 8)
oval(lip, 0.024 * X, 0.004 * Y, 0.013 * Z, sable, H, 17, 9)
for j in range(6):
    p = lip + V(((j - 2.5) * 0.006, -0.003, 0.008))
    oval(p, 0.0029 * X, 0.0016 * Y, 0.0036 * Z, whisker, H, 9, 5)
for j in range(4):
    tube(
        lambda t: facepos(186 * t - 93, 91 + 16 * j + 7 * sin(t * 7 + j * 0.61), 1),
        lambda t: 0.00091 * sin(pi * t),
        H,
        fold,
        23,
        5,
    )
arc([facepos(x, z, 1.5) for x, z in [(0, 39), (-9, 77), (1, 99)]], 0.001, H, blush)
for s in sides:
    for j in range(5):
        tube(
            lambda t: facepos(s * (86 + t * 37), -11 - 6 * j - 16 * t + 9 * t * t, 2),
            lambda t: 0.00097 * sin(t * pi),
            H,
            fold,
            13,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (41 + 34 * t + j * 13), -89 - 113 * t - j * 7, 1.31),
            lambda t: 0.00121 * sin(t * pi),
            H,
            blush,
            17,
            4,
        )
    c = head + V((s * 0.043, -0.119, 0))
    w = group(f"Lens.{s}")
    ring(c, 0.041 * X, 0.041 * Z, 0.0027, w, brass, 35)
    ring(c - 0.001 * Y, 0.039 * X, 0.039 * Z, 0.0009, w, whisker, 35, 4)
    for j in range(2):
        a = s * (2.74 + j * 0.731)
        arc(
            [
                c + 0.041 * (sin(a) * X + cos(a) * Z),
                c + s * 0.019 * X - 0.017 * Z,
                c + s * 0.021 * X - 0.01 * Z,
                c - 0.007 * s * X + 0.009 * Z,
                c - 0.031 * s * X + 0.014 * Z,
            ],
            0.00057,
            w,
            milk,
            11,
            4,
        )
    p = c + 0.043 * s * X
    bead(p, 0.006, w, gilt)
    arc([p, p + 0.007 * Z + 0.063 * Y, head + s * 0.081 * X], 0.003, w, wood, 11, 5)
    w = group(f"Cord.{s}")
    for j in range(2):
        p1 = p + 0.019 * s * X - 0.033 * Y - (0.241 + 0.039 * j) * Z
        arc(
            [
                p,
                p + 0.021 * s * X - 0.016 * Y - 0.127 * Z,
                p1,
                p1 - 0.041 * s * X - 0.013 * Z,
                p1 - 0.041 * s * X + 0.061 * Z,
                head + 0.083 * s * X + 0.036 * Y,
            ],
            0.004,
            w,
            silk,
            29,
            6,
        )
    ring(p - 0.014 * Z, 0.01 * X, 0.014 * Z, 0.002, w, brass, 19, 4)
arc(
    [
        head + V((-0.014, -0.119, 0.019)),
        head - 0.131 * Y + 0.031 * Z,
        head + V((0.014, -0.119, 0.019)),
    ],
    0.002,
    H,
    brass,
)
p = head + 0.073 * Z + 0.036 * Y
oval(p, 0.11 * X, 0.09 * Y, 0.083 * Z, whisker, H)
bun = p + 0.037 * Y + 0.061 * Z
oval(bun, 0.093 * X, 0.091 * Y, 0.081 * Z, milk, H)
for j in range(41):
    a = j * tau / 41
    arc(
        [
            bun + V((0.041 * sin(a), 0.071, 0.037 * cos(a))),
            bun + V((0.104 * sin(a), -0.049, 0.081 * cos(a))),
            bun + V((0.056 * cos(a), -0.094, 0.036 * sin(a))),
        ],
        0.006,
        H,
        milk if j % 3 else whisker,
        17,
        5,
    )
for s in sides:
    for j in range(37):
        a = j / 37
        q = head + V((s * (0.091 + 0.03 * a), -0.086 + 0.136 * a, 0.064 + 0.043 * a))
        end = head + V((s * 0.071, 0.064, -0.079))
        arc(
            [
                p - 0.113 * Y,
                q - 0.049 * s * X - 0.013 * Y + 0.033 * Z,
                q,
                q - 0.087 * Z + 0.036 * Y,
                end,
                bun,
            ],
            0.005,
            H,
            whisker if j % 2 else milk,
            29,
            4,
        )
    for j in range(2):
        q = bun + V((s * (0.186 + 0.021 * j), -0.017, 0.023 + 0.026 * j))
        arc([bun - 0.083 * Y, q], 0.005, H, soot)
        ring(q - 0.029 * Z, 0.009 * X, 0.027 * Z, 0.002, H, gilt)
        oval(q - 0.066 * Z, 0.019 * X, 0.003 * Y, 0.019 * Z, gilt, H)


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
        uv(539 + 29 * sin(v * tau), 491 - 96 * u),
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


for j in range(4):
    ring(
        head - 0.136 * Z - 0.016 * j * Z,
        (0.077 + 0.018 * j) * X,
        (0.073 + 0.021 * j) * Y,
        0.019,
        torso,
        soot,
        31,
    )
for j in range(10):
    bead(jerkin(0.343 + 0.057 * j, 0, 0.016), 0.011, torso, brass)
for j in range(3):
    tube(
        lambda t: jerkin(0.254 + 0.021 * j, tau * t, 0.016),
        0.019,
        waist,
        wood if j == 1 else soot,
        41,
    )


def dress(t, v):
    a = tau * v
    r = 0.213 + 0.237 * t + 0.031 * sin(23 * a + 4 * t)
    return V((r * sin(a), -r * cos(a), 1.199 - 0.946 * t + 0.041 * t * sin(31 * a)))


def dw(t, v):
    if v < 0.173 or v > 0.827:
        return group("Hem")
    if 0.341 < v < 0.659:
        return group("Shawl")
    return group(f"Tail.{1 if v<.5 else -1}")


grid(
    29,
    104,
    lambda t, v: (
        dress(t, v),
        dw(t, v),
        uv(489 + 63 * sin(v * 5 * tau), 746 + 546 * t),
    ),
    panel,
)
for j in range(36):
    v = j / 36
    tube(lambda t: dress(t, v), 0.006, dw(1, v), soot, 23, 4)
for j in range(211):
    p = dress(rand(0.929, 1), rand(0, 1))
    if p.y < -0.29:
        bead(p - 0.003 * Y, rand(0.002, 0.009), group("Hem"), whisker)


def mantle(t, v):
    a = (v - 0.5) * 4.017
    r = 0.141 + 0.306 * t + 0.076 * sin(t * pi) + 0.029 * sin(17 * a)
    return V(
        (
            r * sin(a),
            0.08 + r * cos(a),
            1.717 - 0.791 * t + 0.067 * t * sin(9 * a) - 0.049 * sin(t * pi),
        )
    )


def mw(t):
    return mix("Chest", "Shawl", ease(t / 0.561))


grid(
    29,
    71,
    lambda t, v: (mantle(t, v), mw(t), uv(851 + 9 * sin(v * 17), 781 + 83 * t)),
    panel,
)
for j in range(19):
    tube(lambda t: mantle(t, j / 18), 0.01, mw, pine, 21)
for i in range(41):
    p = mantle(1, i / 40)
    ring(p - 0.016 * Z, 0.011 * X, 0.019 * Z, 0.003, group("Shawl"), gilt, 11, 4)
    oval(p - 0.041 * Z, 0.016 * X, 0.004 * Y, 0.016 * Z, gilt, group("Shawl"), 9, 5)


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
            687 + 23 * sin(tau * v),
            418 + 34 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (631, 286))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(644, 399 if i < 0.55 else 431, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    w = group(f"Cuff.{s}")
    p = h + 0.127 * Y

    def cuff(t, v):
        return p + V(
            (
                0.081 * sin(tau * v) + 0.113 * t * s,
                -0.076 * cos(v * tau) + 0.267 * t + 0.017 * sin(36 * v),
                -0.416 * t + 0.107 * sin(13 * v) * t,
            )
        )

    grid(
        16,
        33,
        lambda t, v: (cuff(t, v), w, uv(224 + 31 * sin(v * 17), 357 + 53 * t)),
        panel,
    )
    for j in range(7):
        tube(lambda t: cuff(t, j / 7), 0.005, w, pine, 13)
        oval(cuff(1, j / 7) - 0.019 * Z, 0.014 * X, 0.004 * Y, 0.015 * Z, gilt, w)
    for j in range(5):
        tube(
            lambda v: sleeve(0.833 - 0.029 * j + 0.017 * sin(31 * v), v),
            0.017,
            sw(0.811),
            whisker,
            31,
        )
    w = group(f"Hand.{s}")
    c = handle if s < 0 else tray - 0.037 * Z
    arc([h, c], 0.031, w, skin, 13)
    for i in range(4):
        p = c + X * (i - 1.5) * 0.022
        if s < 0:
            arc(
                [
                    p + 0.041 * Y + 0.019 * Z,
                    p + 0.031 * Z,
                    p - 0.037 * Y,
                    p - 0.021 * Y - 0.027 * Z,
                ],
                0.012,
                w,
                skin,
                14,
            )
        else:
            arc([p + 0.038 * Y, p, p - 0.049 * Y + 0.019 * Z], 0.012, w, skin)
    arc(
        [h - s * 0.029 * X, c - s * 0.053 * X, c - s * 0.051 * X + 0.027 * Z],
        0.013,
        w,
        skin,
    )


def porcelain(c, u, v, z, w):
    def side(t, a):
        r = 0.027 + 0.021 * t
        return c + u * r * sin(tau * a) - v * r * cos(tau * a) + z * (t - 0.5) * 0.069

    grid(9, 23, lambda t, a: (side(t, a), w, (a, t)), china)
    ring(c + 0.0345 * z, u * 0.048, v * 0.048, 0.002, w, gilt)
    oval(c - 0.0345 * z, u * 0.03, v * 0.03, z * 0.007, china, w)
    oval(c + 0.028 * z, u * 0.044, v * 0.044, z * 0.004, wood, w)
    ring(c + 0.05 * u + 0.009 * z, 0.019 * u, 0.021 * z, 0.004, w, china, 17, 6)
    for j in range(5):
        a = tau * j / 5
        bead(c - 0.039 * v + 0.009 * (u * sin(a) + z * cos(a)), 0.005, w, flower)


for i in range(5):
    p = V(((i - 2) * 0.084, -0.237 + 0.014 * (i - 2) ** 2, 1.164))
    w = group(f"Cup.{i}")
    ring(p - 0.023 * Z, 0.013 * X, 0.026 * Z, 0.004, w, brass)
    porcelain(p - 0.093 * Z, Z, Y, -X, w)
w = group("Tray")
oval(tray, 0.133 * X, 0.107 * Y, 0.013 * Z, copper, w, 26, 9)
ring(tray + 0.009 * Z, 0.134 * X, 0.107 * Y, 0.006, w, gilt, 29)
porcelain(cup, X, Y, Z, group("Sixth"))
w = group("Crystal")
for j in range(11):
    a = j * tau / 11
    d = sin(a) * X + cos(a) * Y
    p = cup + 0.023 * d + 0.029 * Z
    oval(
        p + Z * 0.041,
        X * 0.013,
        Y * 0.013,
        Z * rand(0.039, 0.086) + 0.02 * d,
        frost,
        w,
        5,
        4,
    )
    tube(lambda t: p + Z * 0.084 * t + 0.017 * d * t, 0.002, w, white, 7, 4)
w = group("Kettle")
p = handle - 0.251 * Z
arc(
    [
        p - 0.123 * X,
        p - 0.144 * X + 0.181 * Z,
        handle,
        p + 0.144 * X + 0.181 * Z,
        p + 0.123 * X,
    ],
    0.013,
    w,
    copper,
    37,
)
grid(
    26,
    41,
    lambda t, v: (
        p + V((0.144 * sin(v * tau), -0.144 * cos(v * tau), 0.15 * (t - 0.5))),
        w,
        uv(269 + 111 * v, 587 - 73 * t),
    ),
    panel,
)
for j in [-1, 1]:
    ring(p + j * 0.073 * Z, 0.141 * X, 0.141 * Y, 0.006, w, copper)
    oval(p + j * 0.073 * Z, 0.143 * X, 0.141 * Y, 0.044 * Z, copper, w, 23, 8)
bead(p + 0.117 * Z, 0.019, w, brass)
spout = handle - 0.098 * Z + 0.231 * X
arc(
    [p, p + 0.166 * X, p + 0.207 * X + 0.121 * Z, spout],
    lambda t: 0.061 - 0.051 * t,
    w,
    copper,
    26,
    9,
)
w = group("Steam")
for j in range(5):
    tube(
        lambda t: spout
        + V(
            (
                0.284 * t + 0.033 * sin(21 * t + j) * t,
                0.014 * cos(13 * t + j),
                0.151 * t + 0.047 * sin(13 * t),
            )
        ),
        lambda t: 0.004 * (1 - t),
        w,
        steam,
        27,
        4,
    )

mesh.finish("The sixth cup")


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
            - 0.06 * cast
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
        + 0.263 * gather
        - 0.171 * cast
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
            0.214
            + 0.119 * sin(p)
            - 0.326 * gather
            + 0.231 * cast
            - 0.119 * hit
            + 0.41 * examine
            - 0.217 * exchange,
        )
        @ Q(
            X,
            -0.193
            + 0.067 * breath
            + 0.114 * step
            + 0.267 * focus
            + 0.191 * cast
            - 0.177 * hit
            - 0.217 * exchange
            + 0.361 * bow,
        ),
    )
    key(
        "Shawl",
        Q(
            X,
            0.036 * cos(p)
            + 0.156 * step
            + 0.071 * gather
            + 0.133 * cast
            + 0.109 * hit
            + 0.231 * examine
            + 0.11 * bow,
        ),
    )
    key(
        "Steam",
        Q(
            Y,
            0.123 * sin(p)
            + 0.227 * gather
            - 0.326 * cast
            + 0.299 * hit
            + 0.319 * examine,
        ),
    )
    key("Tray", Q())
    key(
        "Sixth",
        Q(
            Z,
            0.143 * sin(p)
            - 0.091 * step
            + 0.194 * gather
            - 0.271 * cast
            + 0.146 * hit
            + 0.249 * examine,
        ),
    )
    key(
        "Crystal",
        Q(
            Y,
            0.183 * sin(p)
            + 0.241 * gather
            - 0.546 * cast
            - 0.139 * hit
            + 0.219 * examine,
        ),
        Z
        * (
            0.009 * sin(p)
            + 0.061 * focus
            + 0.143 * cast
            + 0.031 * hit
            + 0.049 * exchange
        ),
    )
    for i in range(5):
        phase = p + i * 1.311
        key(
            f"Cup.{i}",
            Q(
                X,
                0.121 * sin(phase)
                + 0.221 * step * cos(phase)
                - 0.243 * gather
                + 0.374 * cast
                - 0.216 * hit
                + 0.279 * exchange
                - 0.216 * bow,
            ),
        )
    for s, (a, k, h) in arms.items():
        phase = p + 0.721 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.031 * sin(phase)
                    + 0.097 * step
                    + 0.114 * cast
                    + 0.131 * hit
                    + 0.076 * bow
                ),
            ),
        )
        key(f"Lens.{s}", Q(Y, 0.019 * sin(phase) + 0.057 * hit))
        key(
            f"Cord.{s}",
            Q(
                X,
                -0.261
                + 0.067 * cos(phase)
                + 0.137 * step
                - 0.261 * gather
                - 0.219 * cast
                - 0.107 * hit
                + 0.176 * exchange
                - 0.397 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.349
                    + 0.029 * sin(phase)
                    + 0.143 * gather
                    + 0.071 * cast
                    - 0.136 * hit
                    + 0.172 * examine,
                    -0.466
                    + 0.079 * step * cos(p)
                    - 0.121 * gather
                    - 0.536 * cast
                    - 0.063 * hit
                    - 0.176 * examine,
                    1.631
                    + 0.051 * breath
                    - 0.107 * step
                    + 0.166 * gather
                    - 0.236 * cast
                    - 0.213 * hit
                    + 0.279 * examine
                    - 0.261 * bow,
                )
            )
            rotation = Q(
                X,
                0.103 * sin(p)
                - 0.316 * step
                + 0.271 * gather
                - 0.741 * cast
                + 0.249 * hit
                - 0.114 * examine,
            )
            key(
                "Kettle",
                rotation.inverted()
                @ Q(
                    Y,
                    0.094 * sin(p)
                    + 0.981 * gather
                    - 0.471 * cast
                    - 0.217 * hit
                    + 0.531 * examine,
                )
                @ Q(
                    X,
                    0.136 * cos(phase)
                    + 0.231 * step
                    - 0.391 * focus
                    - 1.336 * cast
                    + 0.211 * hit
                    - 0.236 * exchange,
                ),
            )
        else:
            target = V(
                (
                    0.376
                    + 0.023 * sin(phase)
                    - 0.194 * gather
                    + 0.147 * cast
                    - 0.139 * hit
                    - 0.161 * examine,
                    -0.439
                    + 0.051 * step * cos(p)
                    - 0.169 * gather
                    + 0.197 * cast
                    - 0.093 * hit
                    - 0.154 * examine,
                    1.406
                    + 0.031 * sin(p)
                    + 0.049 * step
                    + 0.013 * gather
                    + 0.096 * focus
                    + 0.11 * cast
                    + 0.14 * hit
                    + 0.249 * examine
                    - 0.117 * bow,
                )
            )
            rotation = Q(
                Z,
                0.146 * breath
                - 0.319 * gather
                + 0.161 * cast
                + 0.143 * hit
                - 0.191 * examine,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.697 * X + 0.121 * Y - 0.813 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
        key(
            f"Cuff.{s}",
            low.inverted()
            @ Q(
                X,
                0.121 * cos(phase)
                + 0.131 * step
                + 0.231 * gather
                + 0.271 * cast
                - 0.147 * hit
                + 0.173 * examine
                - 0.139 * bow,
            ),
        )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
