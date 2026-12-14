"""Jonquil Berrin • Graft nurse. Blender 4.3 -- model.glb."""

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
    "Jonquil Berrin", bpy.data.armatures.new("Root Choir")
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
rng = random.Random(93703)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.891))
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
    elbow = V((s * 0.433, -0.121, 1.319))
    wrist = V((s * 0.011, -0.409, 1.316)) if s < 0 else V((0.266, -0.386, 1.437))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
ball = V((0.129, -0.417, 1.364))
bag = V((0, 0.267, 1.273))
joint("Tree", ball, ball + 0.591 * Z, "Chest")
joint("Kit", bag, bag + 0.446 * Z, "Chest")
joint("Apron", root, root - 0.681 * Z, "Root")
for s in sides:
    bones[f"Hand.{s}"].parent = bones["Tree"]
    q = arms[s][2]
    joint(f"Tie.{s}", q, q - 0.183 * Z, f"Forearm.{s}")
    q = root + s * 0.241 * X
    joint(f"Satchel.{s}", q, q - 0.193 * Z, "Root")
pears = []
for i, (x, y, z) in enumerate(
    [
        (-0.181, -0.041, 0.563),
        (-0.063, 0.014, 0.751),
        (0.069, -0.061, 0.634),
        (0.174, 0.004, 0.834),
        (0.326, 0.039, 0.661),
        (0.261, -0.074, 0.483),
    ]
):
    c = ball + V((x + 0.211, y, z))
    n = "Pear" if i == 2 else f"Pear.{i}"
    pears.append((n, c))
    joint(n, c + 0.109 * Z, c, "Tree")
    joint(f"Jaw.{i}", c - 0.034 * Y + 0.013 * Z, c - 0.083 * Y + 0.013 * Z, n)

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/root_choir/jonquil_berrin.png"
panel = mesh.front = paint(
    "Orchard apron", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.237, 0.124, 0.066))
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
mm = 0.000477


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
    (-281, 1, -131, 0.5),
    (-268, 69, -101, 89),
    (-239, 117, -57, 139),
    (-203, 151, -33, 175),
    (-164, 162, -7, 186),
    (-119, 174, -1, 202),
    (-75, 181, 7, 206),
    (-41, 187, 1, 209),
    (0, 186, 7, 209),
    (65, 183, 11, 213),
    (114, 181, 17, 212),
    (164, 162, 23, 193),
    (211, 139, 26, 171),
    (251, 105, 26, 136),
    (283, 1, 29, 1),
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
    side = x / 186
    x = abs(x)
    nose = (
        27 * g(x, z - 17, 31, 67)
        + 39 * g(x, z + 54, 31, 59)
        + 44 * g(x, z + 81, 31, 21)
        + 43 * g(x - 37, z + 86, 19, 15)
    )
    brow = (
        29 * g(x - 77, z - 54 + 9 * side, 56, 21)
        - 16 * g(x - 77, z, 49, 33)
        + 15 * g(x - 81, z + 5, 31, 17)
    )
    cheek = (
        33 * g(x - 113, z + 47, 54, 41)
        - 9 * g(x - 124, z + 138, 37, 49)
        + 13 * g(x - 98, z + 27, 51, 11)
    )
    lips = (
        27 * g(x, z + 149, 87, 57)
        + 14 * g(x - 21, z + 131, 26, 11)
        + 19 * g(x, z + 162, 59, 14)
    )
    chin = (
        33 * g(x, z + 232, 64, 45)
        - 12 * g(x, z + 192, 51, 13)
        - 16 * g(x, z + 241, 11, 19)
    )
    return -(nose + brow + cheek + lips + chin) + 6 * side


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
    p = np.full(x.shape + (3,), (0.441, 0.294, 0.213))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.536, 0.277, 0.197), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.219, 0.114, 0.089), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.161, 0.089, 0.061), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.793, 0.474, 0.409), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    # The cleft remains visible under the mantle.
    glaze(x, z + 241, 8, 17, (0.09, 0.04, 0.03), 0.53)
    p *= np.array((0.839, 0.796, 0.717))
    return pigment("Orchard dusk", p, 0.613)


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
            s * (37 + 82 * u), -4 + 4 * u + k * (12 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.191, 0.154, 0.131)), s > 0)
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
    center = cornea(0.501 + 0.093 * s, 0.611)[0] + F * 0.00045
    oval(
        center,
        X * 0.0072,
        Y * 0.0025,
        Z * 0.0072,
        finish("Ink", (0.093, 0.047, 0.014), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 47 + 6 * s + 12 * sin(pi * i / 39) + rand(-6, 4)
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
        v = facepos(s * (37 + 82 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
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

flax = finish("Damp linen", (0.559, 0.454, 0.313), 0.071, 0.333)
welt = finish("Root leather", (0.131, 0.069, 0.033))
leaf = finish("Orchard green", (0.114, 0.149, 0.041))
dark = finish("Apron lining", (0.039, 0.046, 0.024))
peach = finish("Tongue", (0.471, 0.093, 0.041))
golden = finish("Gilded skin", (0.873, 0.354, 0.019), 0.334, 0.296)
sap = finish("Glow", (0.991, 0.521, 0.064))
sap.use_nodes = True
bs = sap.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.976, 0.451, 0.036, 1)
bs.inputs["Emission Color"].default_value = (0.991, 0.514, 0.084, 1)
bs.inputs["Emission Strength"].default_value = 1.419
oval(head + 0.037 * Y + 0.033 * Z, 0.113 * X, 0.121 * Y, 0.127 * Z, hair, H, 23, 13)
for j in range(9):
    a = tau * j / 9
    c = head + V((0.089 * sin(a), -0.084 * cos(a) + 0.016, 0.073))
    oval(c, 0.042 * X, 0.046 * Y, 0.059 * Z, hair, H)
    for i in range(6):
        ring(
            c + 0.019 * Z + 0.021 * V((sin(a), -cos(a), 0)),
            0.033 * X,
            0.037 * Y,
            0.003,
            H,
            sable,
        )
for i in range(5):

    def wrap(v):
        a = tau * v
        return head + V(
            (
                0.119 * sin(a),
                -0.126 * cos(a) + 0.009,
                0.034 + 0.069 * cos(a) + 0.013 * i + 0.009 * sin(a * 7 + i),
            )
        )

    tube(wrap, 0.012, H, flax if i != 2 else welt, 74)
for j in range(11):
    a = tau * j / 11
    p = wrap(j / 11)
    arc(
        [p, p + 0.061 * Z - 0.047 * X * sin(a), head + 0.166 * Z + 0.011 * Y],
        0.017,
        H,
        flax,
        13,
        6,
    )
for s in sides:
    for j in range(5):
        p = head + V((0.091 * s, 0.013, -0.109 + 0.026 * j))
        arc(
            [p, p + V((s * 0.027, 0.037, 0.019)), p + 0.097 * Y + 0.061 * Z],
            0.007,
            H,
            sable,
            12,
        )
for s in sides:
    for j in range(3):
        arc(
            [
                facepos(s * x, z, 1.3)
                for x, z in [(91, -16 - 5 * j), (116, -21 - 6 * j), (144, -17 - 7 * j)]
            ],
            lambda t: 0.00051 * sin(pi * t),
            H,
            fold,
            8,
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
        uv(527 + 31 * sin(v * tau), 784 - 316 * u),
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


# The green overskirt opens over two walking side panels. The central
# petticoat can follow the high knee, independently of the embroidered bib.
def skirt(t, v):
    a = tau * v
    r = 0.214 + 0.157 * t + 0.016 * sin(14 * a + 3 * t)
    return V(
        (
            r * sin(a),
            -r * 0.831 * cos(a) - 0.014,
            1.204 - 0.921 * t + 0.021 * t * sin(6 * a),
        )
    )


def skirtbind(t, v):
    side = 1 if sin(tau * v) > 0 else -1
    return mix("Root", f"Tail.{side}", ease(t / 0.446))


grid(
    31,
    57,
    lambda t, v: (
        skirt(t, v),
        skirtbind(t, v),
        uv(318 + 51 * sin(tau * v), 670 + 526 * t),
    ),
    panel,
)
for t in [0.031, 0.047, 0.916, 0.987]:
    tube(lambda v: skirt(t, v), 0.006, lambda v: skirtbind(t, v), welt, 58, 6)
w = group("Apron")


def linen(t, v):
    return V(
        (
            (v - 0.5) * (0.319 + 0.136 * t),
            -0.212 - 0.139 * t + 0.119 * (2 * v - 1) ** 2 + 0.013 * sin(27 * v + t * 5),
            1.281 - 0.804 * t + 0.026 * sin(11 * v + 2 * t),
        )
    )


grid(29, 32, lambda t, v: (linen(t, v), w, uv(463 + 181 * v, 677 + 412 * t)), panel)
for t in [0.154, 0.911, 0.977]:
    tube(lambda v: linen(t, v), 0.004, w, flax, 49)
for j in range(5):
    v = 0.119 + j * 0.193
    tube(lambda t: linen(0.914 - 0.131 * t, v) - 0.002 * Y, 0.003, w, dark, 13)
    for s in sides:
        for i in range(3):
            t = 0.897 - 0.034 * i
            arc(
                [linen(t, v) - 0.003 * Y, linen(t + 0.019, v + 0.044 * s) - 0.003 * Y],
                0.002,
                w,
                dark,
                7,
                4,
            )
for s in sides:
    w = group(f"Satchel.{s}")
    c = root + s * 0.241 * X
    oval(c, 0.059 * X, 0.097 * Y, 0.151 * Z, welt, w)
    ring(c, 0.061 * X, 0.093 * Y, 0.007, w, brass)
    for i in range(5):
        p = c + Y * (0.031 * i - 0.061) + s * 0.031 * X
        q = p + Z * (0.179 + 0.044 * cos(i))
        arc([p, q], 0.009, w, leaf)
        bead(q, 0.019, w, brass)
    p = V((s * 0.156, 0, 1.549))
    tube(
        lambda t: p
        + V((0.031 * sin(t * tau), -0.197 * cos(t * tau), 0.197 * sin(t * tau))),
        0.019,
        torso,
        welt,
        41,
        7,
    )
w = group("Kit")
oval(bag + Z * 0.171, 0.234 * X, 0.141 * Y, 0.311 * Z, welt, w)
for i in range(14):
    t = i / 13
    r = 0.139 + 0.094 * sin(pi * t)
    ring(
        bag + Z * (0.411 * t - 0.021),
        r * X,
        r * 0.633 * Y,
        0.011,
        w,
        brass if i % 5 == 0 else welt,
    )
for j in range(15):
    p = bag + V((rand(-0.209, 0.209), rand(-0.044, 0.091), 0.311))
    q = p + V((p.x * 0.531, rand(0.027, 0.113), rand(0.139, 0.419)))
    arc([p, q], 0.009, w, welt)
    for i in range(3):
        d = q + V((rand(-0.031, 0.031), rand(-0.041, 0.041), rand(-0.021, 0.063)))
        arc([q, d], 0.003, w, leaf)
        bead(d, 0.011, w, golden if i == 0 else flax)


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
            394 + 21 * sin(tau * v),
            314 + 149 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (391, 346))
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
    for j in range(8):
        t = 0.743 + 0.031 * j
        tube(
            lambda v: sleeve(t + 0.017 * sin(21 * v + j), v), 0.011, sw(t), flax, 33, 7
        )
    oval(h, 0.041 * X, 0.041 * Y, 0.043 * Z, skin, w)
    center = h - 0.051 * s * X - 0.071 * Y
    oval(center, 0.077 * X, 0.039 * Y, 0.062 * Z, skin, w)
    for j in range(4):
        p = center + (0.027 * j - 0.041) * Z
        arc(
            [
                p + 0.019 * Y,
                p - 0.041 * Y - 0.039 * s * X,
                p - 0.041 * Y - 0.097 * s * X,
                p - 0.019 * Y - 0.133 * s * X,
            ],
            0.012,
            w,
            skin,
            16,
            7,
        )
        bead(p - 0.041 * Y - 0.039 * s * X, 0.013, w, skin)
    arc(
        [h, h - 0.019 * X * s + 0.071 * Z, center - 0.063 * s * X + 0.069 * Z],
        0.016,
        w,
        skin,
        13,
    )
    for j in range(3):
        p = h + 0.014 * j * Y
        arc(
            [p, p - 0.091 * Z + 0.031 * j * X, p - 0.197 * Z + 0.017 * j * X],
            0.007,
            group(f"Tie.{s}"),
            flax,
            14,
            6,
        )

# Six separate faces and lower lips follow six off-beat breaths. A tangle
# of exposed roots surrounds the soil ball beneath the two slings.
w = group("Tree")
oval(ball, 0.159 * X, 0.121 * Y, 0.143 * Z, dark, w, 26, 15)
for i in range(31):
    a = tau * i / 31
    p = ball + 0.117 * Z
    q = p + V((0.149 * sin(a), -0.131 * cos(a), -0.164))
    r = q + V((0.039 * sin(11 * a), 0.039 * cos(17 * a), rand(-0.416, -0.193)))
    arc(
        [p, q + 0.091 * Z, q, q - 0.093 * Z + 0.041 * sin(16 * a) * X, r],
        lambda t: 0.009 * (1 - t) + 0.001,
        w,
        welt,
        17,
        5,
    )
stem = ball + V((0.167, 0, 0.381))
arc(
    [ball, ball + 0.147 * Z + 0.073 * X, stem - 0.041 * X, stem],
    lambda t: 0.036 - 0.011 * t,
    w,
    welt,
    17,
    8,
)
for i, (n, c) in enumerate(pears):
    w = group("Tree")
    p = c + 0.109 * Z
    k = p.lerp(stem, 0.531) + 0.109 * Z - 0.039 * Y
    arc([stem, k, p + 0.051 * Z, p], lambda t: 0.016 - 0.009 * t, w, welt, 17, 7)
    for j in range(7):
        q = stem.lerp(k, j / 7) + 0.013 * sin(j) * Y
        d = V((rand(-0.086, 0.086), rand(-0.051, 0.051), rand(0.041, 0.131)))
        oval(q + d * 0.5, 0.013 * Y, 0.021 * X, d * 0.5, leaf, w, 9, 5)
        arc([q, q + d], 0.004, w, welt, 7, 5)
    w = group(n)

    def fruit(t, v):
        a = tau * v
        r = mesh.smooth([0.006, 0.024, 0.031, 0.049, 0.061, 0.059, 0.007], t * 6)
        return p + V((r * sin(a), -r * cos(a), -0.146 * t))

    grid(18, 21, lambda t, v: (fruit(t, v), w, (v, t)), golden)
    for j in range(11):
        bead(fruit(rand(0.391, 0.916), rand(-0.331, 0.331)), 0.003, w, sap)
    lip = c - 0.066 * Y + 0.013 * Z
    arc(
        [
            lip - 0.034 * X,
            lip - 0.016 * X + 0.009 * Z,
            lip + 0.007 * Z,
            lip + 0.017 * X + 0.011 * Z,
            lip + 0.034 * X,
        ],
        0.005,
        w,
        peach,
    )
    oval(lip - 0.009 * Z, 0.031 * X, 0.006 * Y, 0.013 * Z, sable, w)
    for j in range(4):
        bead(lip - 0.004 * Z + (j - 1.5) * 0.011 * X - 0.006 * Y, 0.004, w, flax)
    w = group(f"Jaw.{i}")
    arc(
        [
            lip - 0.034 * X,
            lip - 0.031 * X - 0.017 * Z,
            lip - 0.024 * Z,
            lip + 0.031 * X - 0.017 * Z,
            lip + 0.034 * X,
        ],
        0.006,
        w,
        peach,
        16,
    )
    oval(lip - 0.021 * Z, 0.026 * X, 0.009 * Y, 0.007 * Z, sap, w)

mesh.finish("Six voices")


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
            - 0.047 * cast
            - 0.093 * hit
            - 0.073 * kneel,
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
        - 0.159 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.089 * cast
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
            0.141
            + 0.109 * breath
            + 0.259 * gather
            + 0.077 * cast
            - 0.316 * hit
            + 0.471 * examine
            - 0.289 * exchange,
        )
        @ Q(
            X,
            -0.156
            + 0.063 * cos(p)
            + 0.091 * gather
            - 0.139 * cast
            + 0.071 * settle
            - 0.244 * hit
            - 0.129 * examine
            + 0.397 * bow,
        ),
    )
    key(
        "Kit",
        Q(
            X,
            0.036 * sin(p)
            + 0.073 * step
            - 0.066 * focus
            + 0.107 * cast
            - 0.121 * hit
            + 0.103 * examine
            + 0.093 * bow,
        ),
    )
    key(
        "Apron",
        Q(
            X,
            -max(0, clearance - 0.043) * 1.36
            - 0.041 * breath
            - 0.176 * step
            - 0.143 * focus
            - 0.197 * cast
            - 0.119 * hit
            - 0.116 * bow,
        ),
    )
    arch = Q(
        X,
        0.041 * cos(p)
        - 0.123 * gather
        + 0.951 * cast
        - 0.177 * settle
        - 0.231 * hit
        - 0.176 * examine
        + 0.143 * bow,
    ) @ Q(
        Z,
        0.076 * sin(p)
        - 0.217 * focus
        + 0.179 * cast
        - 0.316 * hit
        + 0.416 * exchange
        - 0.141 * bow,
    )
    slide = V(
        (
            0.031 * sin(p)
            + 0.041 * step
            - 0.097 * gather
            - 0.107 * cast
            + 0.077 * hit
            - 0.116 * examine,
            0.029 * cos(p)
            - 0.034 * step
            + 0.069 * gather
            - 0.153 * cast
            + 0.043 * hit
            - 0.041 * examine,
            0.017 * sin(p)
            + 0.069 * step
            + 0.117 * gather
            + 0.231 * focus
            + 0.171 * cast
            + 0.093 * hit
            + 0.157 * examine
            - 0.117 * bow,
        )
    )
    key("Tree", arch, slide)
    for s, (a, k, h) in arms.items():
        phase = p + 0.714 * s
        start = chest + turn @ (a - chest)
        target = chest + turn @ (ball - chest + slide + arch @ (h - ball))
        top, low, extra = solve(
            a, k, h, start, target, s * 0.816 * X - 0.179 * Y - 0.917 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ extra)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", Q())
        key(
            f"Tie.{s}",
            Q(
                X,
                0.123 * sin(phase)
                + 0.147 * step
                - 0.317 * focus
                + 0.437 * cast
                - 0.339 * hit
                + 0.381 * exchange
                + 0.241 * bow,
            ),
        )
        key(
            f"Satchel.{s}",
            Q(
                X,
                0.093 * cos(phase)
                + 0.313 * s * step * cos(p)
                + 0.276 * focus
                - 0.331 * cast
                + 0.216 * hit
                - 0.317 * exchange
                + 0.117 * bow,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.019 * sin(phase)
                    + 0.094 * step
                    + 0.061 * kneel
                    + 0.069 * cast
                    + 0.073 * hit
                ),
            )
            @ Q(X, 0.043 * cos(phase) - max(0, clearance - 0.141) * 0.717),
        )
    for i, (n, c) in enumerate(pears):
        phase = p + tau * i / 6
        call = cue(2 + 6 * i, 8 + 6 * i, 9 + 6 * i, 16 + 6 * i)
        vowel = (0.5 - 0.5 * cos(2 * p + i * 1.047)) ** 2
        key(
            n,
            Q(
                Z,
                0.109 * sin(phase)
                + 0.137 * step
                + 0.271 * call
                + 0.147 * cast
                - 0.316 * hit
                + 0.331 * exchange
                + 0.183 * bow,
            )
            @ Q(
                Y,
                0.116 * cos(phase)
                - 0.096 * step
                + 0.171 * call
                - 0.139 * cast
                + 0.263 * hit
                + 0.311 * examine
                - 0.116 * bow,
            ),
        )
        key(
            f"Jaw.{i}",
            Q(
                X,
                0.147 * vowel
                + 0.367 * call
                + 0.321 * cast
                + 0.071 * step
                + 0.173 * hit
                + 0.257 * examine
                - 0.114 * bow,
            ),
        )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
