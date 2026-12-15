"""Porla Jenk • Maker of listening bowls. Blender 4.3 -- model.glb."""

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
    "Porla Jenk", bpy.data.armatures.new("Choir Beneath the Roots")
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
rng = random.Random(91641)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.902))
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
    elbow = V((s * 0.473, -0.119, 1.312))
    wrist = V((s * 0.469, -0.393, 1.427)) if s < 0 else V((0.369, -0.231, 1.753))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
bowls = {}
for s in sides:
    p = arms[s][2] + V((0.019 * s, -0.136, 0.123))
    bowls[s] = p
    label = "Answer" if s < 0 else "Question"
    joint(label, p, p + 0.147 * Z, f"Hand.{s}")
    joint(f"Whisper.{s}", p, p + 0.192 * Z, label)
    p = head + V((s * 0.081, -0.041, -0.061))
    joint(f"Braid.{s}", p, p - 0.177 * Y - 0.527 * Z, "Chest")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/root_choir/porla_jenk.png"
panel = mesh.front = paint(
    "Maker of listening bowls cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.143, 0.057, 0.029))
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
mm = 0.000499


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
    (-281, 2, -81, 2),
    (-269, 76, -62, 131),
    (-243, 117, -41, 156),
    (-211, 151, -23, 183),
    (-151, 164, -16, 192),
    (-111, 181, -12, 197),
    (-77, 189, -9, 216),
    (-45, 189, 1, 221),
    (0, 181, 2, 219),
    (61, 184, 9, 218),
    (121, 176, 14, 206),
    (171, 158, 23, 182),
    (218, 123, 24, 144),
    (255, 87, 24, 101),
    (274, 49, 24, 63),
    (283, 2, 24, 2),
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
        21 * g(x, z - 12, 32, 58)
        + 49 * g(x - 11 * side, z + 49, 37, 54)
        + 53 * g(x, z + 79, 49, 28)
        + 56 * g(x - 49, z + 91, 32, 17)
    )
    brow = (
        41 * g(x - 78, z - 51 + 0.29 * (x - 65) + 13 * side, 66, 28)
        - 19 * g(x - 77, z, 49, 28)
        + 21 * g(x - 81, z + 5, 31, 17)
    )
    cheek = (
        61 * g(x - 109, z + 51, 51, 43)
        + 23 * g(x - 119, z + 131, 33, 49)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    z -= x * x * 0.0028 + 8 * side
    lips = (
        47 * g(x, z + 143, 73, 37)
        + 16 * g(x - 16, z + 131, 17, 11)
        + 26 * g(x, z + 163, 43, 14)
    )
    chin = 23 * g(x, z + 229, 61, 39) - 12 * g(x, z + 191, 57, 11)
    return (
        -(nose + brow + cheek + lips + chin)
        - 3 * side
        + 3 * g(x - 89, z + 37, 36, 8)
        + 4 * g(x, z - 119 + 9 * sin(x * 0.03), 98, 6)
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
    p = np.full(x.shape + (3,), (0.24, 0.093, 0.046))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.299, 0.09, 0.036), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.149, 0.048, 0.021), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.154, 0.061, 0.026), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.261, 0.092, 0.043), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.319, 0.101, 0.056), 1)
    glaze(x, z + 164, 42, 12, (0.264, 0.103, 0.069), 0.84)
    glaze(x, z + 143 - 0.0028 * x * x - 8 * x / 166, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.293, 0.107, 0.051), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(214):
        a, b = rand(-157, 157), rand(-90, 214)
        r = rand(0.87, 3.37)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    for j in range(3):
        glaze(
            x,
            z - 104 - 19 * j + 0.0019 * x * x + 7 * np.sin(x * 0.031),
            91,
            3,
            (0.157, 0.046, 0.017),
            0.467,
        )
    glaze(x - 4, z + 63, 44, 33, (0.829, 0.664, 0.514), 0.85)
    for j in range(143):
        glaze(
            x - rand(-51, 61),
            z + rand(24, 81),
            rand(1, 4),
            rand(1, 4),
            (0.914, 0.834, 0.711),
            rand(0.31, 0.96),
        )
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Quarrel", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (19 if k > 0 else 12) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.193, 0.141, 0.113)), s > 0)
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
    center = cornea(0.503 + 0.036 * s, 0.571)[0] + F * 0.0014
    oval(
        center,
        X * 0.009,
        Y * 0.00267,
        Z * 0.0086,
        finish("Ink", (0.136, 0.054, 0.011), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0029, X * 0.0057, Y * 0.00114, Z * 0.0058, sable, H)
    bead(center + F * 0.0044 - X * 0.0019 + Z * 0.0016, 0.00117, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 47 - 5 * s - 0.201 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.0013 * (1 - u),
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
    lambda u: facepos(
        96 * u - 48, -143 + 0.0028 * (96 * u - 48) ** 2 + 8 * (96 * u - 48) / 166, 1.52
    ),
    lambda u: 0.00127 * sin(pi * u),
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

slip = finish("Pipeclay", (0.667, 0.537, 0.396))
burnt = finish("Terracotta", (0.244, 0.039, 0.009), 0.117, 0.393)
rim = finish("Slip glaze", (0.353, 0.086, 0.027), 0.124, 0.217)
ochre = finish("Saffron", (0.391, 0.141, 0.009))
voice = finish("Whisper", (0.039, 0.543, 0.549), 0.081, 0.27, 1.719)
for s in sides:
    p = facepos(s * 43, -99, 2)
    oval(p, 0.009 * X, 0.003 * Y, 0.0043 * Z, hair, H, 16, 7)
    q = head + V((s * 0.083, -0.037, -0.034))
    bead(q, 0.011, H, brass)
    w = group(f"Braid.{s}")

    def plait(t):
        return head + V(
            (
                s * (0.091 + 0.087 * t + 0.019 * sin(t * 5)),
                -0.041 - 0.231 * sin(t * 1.517),
                -0.036 - 0.531 * t,
            )
        )

    for i in range(3):
        tube(
            lambda t: plait(t)
            + V(
                (
                    0.017 * sin(47 * t + tau * i / 3),
                    0.016 * cos(47 * t + tau * i / 3),
                    0,
                )
            ),
            lambda t: 0.019 - 0.007 * t,
            w,
            [wood, grey, whisker][i],
            112,
            6,
        )
    for i in range(5):
        ring(
            plait(0.239 + 0.181 * i),
            0.027 * X,
            0.029 * Y,
            0.009,
            w,
            brass if i % 2 else ochre,
            19,
        )
oval(head + 0.057 * Z + 0.057 * Y, 0.117 * X, 0.126 * Y, 0.119 * Z, ochre, H, 33, 14)
for j in range(5):
    arc(
        [head + V((s * 0.119, 0.076 - 0.029 * j, -0.011)) for s in [-1]]
        + [
            head + V((-0.061, -0.046 - 0.014 * j, 0.127)),
            head + V((0.019, -0.047 - 0.016 * j, 0.141)),
            head + V((0.079, -0.043 - 0.011 * j, 0.117)),
            head + V((0.113, 0.076 - 0.029 * j, -0.014)),
        ],
        0.019,
        H,
        ochre,
        34,
        7,
    )
for i in range(36):
    s = (-1) ** i
    p = head + V((s * 0.089, rand(-0.061, 0.061), 0.117))
    tube(
        lambda t: p + V((s * 0.014 * sin(7 * t + i), 0.021 * t, -0.121 * t)),
        lambda t: 0.0036 * (1 - t),
        H,
        grey if i % 3 else whisker,
        18,
        5,
    )
grid(
    21,
    21,
    lambda t, v: (
        head
        + V(
            (
                (v - 0.5) * 0.231 - 0.157 * t,
                0.124 + 0.073 * t + 0.027 * sin(23 * v),
                0.079 - 0.427 * t + 0.071 * sin(9 * v) * t,
            )
        ),
        H,
        uv(492 + 13 * v, 23 + 23 * t),
    ),
    panel,
)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.267, 0.219, 1.279),
            (0.279, 0.21, 1.411),
            (0.263, 0.195, 1.519),
            (0.214, 0.149, 1.608),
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
        uv(611 + 72 * sin(v * tau), 563 - 173 * u),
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


for j in range(3):

    def skirt(t, v):
        a = tau * v
        r = 0.293 + (0.213 - 0.036 * j) * t + 0.011 * sin(23 * a + 4 * t)
        return root + V(
            (
                r * sin(a),
                -0.896 * r * cos(a),
                0.147 - (0.963 - 0.137 * j) * t + 0.027 * t * sin(9 * a),
            )
        )

    def wt(t, v):
        a = tau * v
        bone = (
            "Hem"
            if cos(a) > 0.571
            else "Wrap" if cos(a) < -0.571 else "Tail.1" if sin(a) > 0 else "Tail.-1"
        )
        return mix("Root", bone, ease(t * 2))

    grid(
        27,
        111,
        lambda t, v: (
            skirt(t, v),
            wt(t, v),
            uv(
                (331 if j == 0 else 224) + 36 * sin(v * tau),
                1097 + 144 * t if j == 0 else 721 + 139 * t,
            ),
        ),
        panel,
    )
    tube(lambda v: skirt(1, v), 0.009, lambda v: wt(1, v), leather, 127)


def apron(t, v):
    a = (v - 0.5) * 1.611
    r = 0.296 + 0.171 * t
    return root + V(
        (
            r * sin(a),
            -0.031 - 0.934 * r * cos(a) + 0.014 * sin(v * 21 + t * 9),
            0.153 - 0.694 * t + 0.031 * t * sin(11 * v),
        )
    )


grid(
    26,
    57,
    lambda t, v: (
        apron(t, v),
        mix("Root", "Hem", ease(t * 2)),
        uv(344 + 331 * v, 573 + 441 * t),
    ),
    panel,
)
for s in sides:
    p = jerkin(0.659, s * 0.465, 0.039)
    arc(
        [
            jerkin(0.214, s * 0.476, 0.049),
            p,
            jerkin(0.911, s * 0.913, 0.028),
            jerkin(0.799, s * 2.159, 0.031),
            jerkin(0.214, s * 2.549, 0.047),
        ],
        0.029,
        torso,
        leather,
    )
    ring(p, 0.023 * X, 0.029 * Z, 0.005, torso, brass)
    for j in sides:
        arc(
            [p - 0.063 * Z, p - 0.029 * Z + 0.017 * j * X, p - 0.026 * Z],
            0.009,
            torso,
            copper,
        )
for i in range(3):
    tube(
        lambda t: root
        + V(
            (
                0.291 * sin(t * tau),
                -0.304 * cos(t * tau),
                0.097 + 0.031 * sin(37 * t + i * tau / 3),
            )
        ),
        0.016,
        waist,
        welt,
        134,
        7,
    )
for i in range(14):
    if i in [0, 1, 13]:
        continue
    d = V((sin(i * tau / 14), -cos(i * tau / 14), 0))
    p = root + 0.381 * d - 0.123 * Z
    arc([root + 0.293 * d + 0.097 * Z, p + 0.061 * Z], 0.008, waist, welt)
    oval(p, 0.051 * X, 0.051 * Y, 0.063 * Z, burnt, waist, 19)
    arc([p + 0.024 * Z, p + 0.079 * Z], 0.029, waist, burnt)
    ring(p + 0.079 * Z, 0.034 * X, 0.034 * Y, 0.007, waist, rim, 21)
    oval(p + 0.077 * Z, 0.029 * X, 0.029 * Y, 0.004 * Z, tar, waist)


def collar(t, v):
    a = v * tau
    r = 0.071 + 0.184 * t
    return head + V(
        (
            r * sin(a),
            -0.889 * r * cos(a),
            -0.126 - 0.124 * t + 0.011 * sin(a * 17) * t + 0.037 * t * sin(a) ** 2,
        )
    )


grid(
    13,
    93,
    lambda t, v: (collar(t, v), torso, uv(353 + 17 * sin(v * tau), 314 + 89 * t)),
    panel,
)
tube(lambda v: collar(0.036, v), 0.009, torso, wood, 71)
for i in range(17):
    p = collar(0.61, (i - 8) / 33)
    bead(p, 0.011, torso, brass if i % 3 else burnt)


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
        lambda u, v: (boot(u, v), shoe, uv(341 + 34 * sin(v * tau), 1413 + 43 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (344, 1433))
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
        [0.093, 0.091, 0.085, 0.112, 0.089, 0.057, 0.034, 0.024, 0.019],
        lambda u, v: uv(
            368 + 19 * sin(tau * v),
            337 + 56 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (341, 311))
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
    arc(
        [k, k.lerp(h, 0.729), h],
        lambda t: 0.073 - 0.027 * t,
        group(lower),
        skin,
        21,
        13,
    )
    for i in range(3):
        tube(
            lambda t: sleeve(0.493 + 0.034 * i + 0.019 * sin(tau * 5 * t + i), t),
            0.023,
            group(lower),
            linen,
            37,
            7,
        )
    c = bowls[s]
    arc([h, c - 0.136 * Z], 0.047, w, skin)
    for i in range(4):
        x = (i - 1.5) * 0.031
        p = c + x * X
        arc(
            [
                p - 0.143 * Z,
                p - 0.103 * Y - 0.127 * Z,
                p - 0.141 * Y - 0.073 * Z,
                p - 0.151 * Y - 0.033 * Z,
            ],
            lambda t: 0.016 - 0.004 * t,
            w,
            skin,
            15,
        )
    arc(
        [
            h - 0.029 * s * X,
            c - 0.113 * s * X - 0.11 * Z,
            c - 0.162 * s * X - 0.043 * Z - 0.033 * Y,
        ],
        0.017,
        w,
        skin,
    )
    oval(
        legs[s][2] - 0.129 * Y - 0.061 * Z,
        0.083 * X,
        0.114 * Y,
        0.048 * Z,
        wood,
        shoe,
        24,
        11,
    )

for s in sides:
    c = bowls[s]
    w = group("Answer" if s < 0 else "Question")

    def vessel(t, v):
        a = tau * v
        r = 0.061 + 0.117 * sin(t * 1.479)
        return c + V((r * sin(a), -r * cos(a), -0.106 + 0.159 * t))

    grid(19, 61, lambda t, v: (vessel(t, v), w, (t, v)), burnt)
    grid(19, 61, lambda t, v: (c + (vessel(t, v) - c) * 0.943, w, (t, v)), rim, True)
    ring(c + 0.053 * Z, 0.176 * X, 0.176 * Y, 0.009, w, rim, 51)
    oval(c - 0.107 * Z, 0.071 * X, 0.072 * Y, 0.014 * Z, burnt, w, 24)
    e = c - 0.181 * Y + 0.001 * Z
    oval(e, 0.031 * X, 0.014 * Y, 0.047 * Z, leather, w)
    tube(
        lambda t: e
        + V((s * 0.031 * sin(t * tau) * (1 - 0.517 * t), -0.011, 0.047 * cos(t * tau))),
        0.009,
        w,
        rim,
        33,
    )
    arc(
        [
            e - 0.033 * Z,
            e + 0.013 * s * X - 0.011 * Y,
            e + 0.021 * Z,
            e - 0.011 * s * X + 0.009 * Z,
        ],
        0.006,
        w,
        rim,
    )
    for j in range(17):
        bead(vessel(rand(0.19, 0.936), rand(0.374, 0.667)), rand(0.002, 0.006), w, slip)
    w = group(f"Whisper.{s}")
    for i in range(3):

        def mist(t):
            return c + V(
                (
                    0.069 * sin(8 * t + 0.67 * i) - s * 0.216 * t,
                    0.057 * cos(7 * t + 0.667 * i),
                    -0.036 + 0.213 * t + 0.091 * sin(6 * t + i * 0.361) * t,
                )
            )

        tube(mist, lambda t: 0.0031 * (1 - 0.911 * t), w, voice, 41, 5)
        for j in range(7):
            bead(mist(rand(0.279, 0.993)), 0.003, w, voice)
mesh.finish("A long and tender quarrel")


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
        + -0.497 * gather
        + 0.539 * cast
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
            0.134
            + 0.076 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.431 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.053
            + 0.047 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.329 * examine
            - 0.147 * exchange
            + 0.319 * bow,
        )
        @ Q(
            Y, 0.176 - 0.071 * breath - 0.249 * gather - 0.267 * cast + 0.119 * examine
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
    key("Answer", Q())
    key("Question", Q())
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.036
                    + 0.037 * sin(phase)
                    + 0.071 * step
                    + 0.133 * cast
                    + 0.109 * hit
                    + 0.127 * bow
                ),
            ),
        )
        key(
            f"Braid.{s}",
            Q(
                Y,
                -s
                * (
                    0.071 * sin(phase)
                    + 0.113 * gather
                    + 0.141 * cast
                    + 0.107 * hit
                    + 0.151 * exchange
                ),
            )
            @ Q(
                X,
                -0.041 * breath
                - 0.147 * step
                - 0.153 * cast
                - 0.167 * hit
                - 0.141 * examine,
            ),
        )
        key(
            f"Whisper.{s}",
            Q(
                Z,
                0.269 * sin(phase)
                + 0.37 * step
                - 0.381 * gather
                + 0.541 * cast
                + 0.473 * hit
                + 0.831 * exchange,
            ),
            Z
            * (
                0.037 * sin(p)
                + 0.029 * step
                + 0.036 * gather
                + 0.116 * cast
                + 0.071 * hit
                + 0.121 * examine
            )
            + F * (0.163 * cast + 0.057 * exchange),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.499
                    + 0.031 * sin(phase)
                    - 0.167 * gather
                    + 0.196 * cast
                    - 0.091 * hit
                    + 0.214 * examine,
                    -0.419
                    + 0.121 * step * cos(p)
                    + 0.277 * gather
                    - 0.827 * cast
                    - 0.149 * hit
                    - 0.233 * examine,
                    1.321
                    + 0.059 * sin(phase)
                    + 0.089 * step
                    + 0.371 * gather
                    - 0.097 * cast
                    - 0.149 * hit
                    + 0.403 * examine
                    - 0.169 * exchange
                    - 0.097 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.137
                + 0.046 * sin(phase)
                - 0.211 * gather
                + 0.176 * cast
                + 0.17 * hit
                + 0.137 * examine,
            ) @ Q(
                X,
                0.079
                + 0.041 * breath
                + 0.113 * step
                - 0.393 * gather
                + 0.891 * cast
                + 0.191 * hit
                + 0.039 * examine
                + 0.077 * bow,
            )
        else:
            target = V(
                (
                    0.394
                    + 0.017 * sin(phase)
                    + 0.164 * gather
                    + 0.271 * cast
                    + 0.139 * hit
                    + 0.113 * examine,
                    -0.151
                    - 0.141 * step * cos(p)
                    - 0.312 * gather
                    + 0.213 * cast
                    - 0.253 * hit
                    - 0.374 * examine
                    - 0.219 * bow,
                    1.764
                    + 0.029 * sin(p)
                    - 0.073 * step
                    - 0.271 * gather
                    - 0.389 * cast
                    - 0.213 * hit
                    - 0.442 * examine
                    + 0.163 * exchange
                    - 0.354 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.316
                + 0.093 * breath
                + 0.176 * gather
                + 0.193 * cast
                + 0.116 * hit
                + 0.181 * examine,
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
