"""Pera Knell • Architect of the Word Before. Blender 4.3 -- model.glb."""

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
    "Pera Knell", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(88179)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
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
    elbow = V((s * 0.343, -0.048, 1.338))
    wrist = V((s * 0.443, -0.245, 1.081)) if s < 0 else V((0.431, -0.357, 1.262))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
bowl = arms[1][2] + V((-0.082, -0.071, 0.084))
joint("Vessel", bowl, bowl + Z * 0.281, "Hand.1")
for s in sides:
    p = bowl + X * s * 0.101 + Z * 0.093
    joint(f"Handle.{s}", p, p - 0.152 * Z, "Vessel")
    p = head + X * s * 0.106 + Z * 0.041
    joint(f"Veil.{s}", p, p - 0.253 * Z, "Head")
purse = V((-0.211, -0.168, 1.251))
joint("Purse", purse, purse - Z * 0.179, "Root")
seal = V((-0.139, -0.201, 1.173))
joint("Bell", seal, seal - 0.221 * Z, "Root")
for i in range(4):
    p = V((0.101 + 0.054 * i, -0.218 + 0.017 * i, 1.186 + 0.016 * i))
    joint(f"Stone.{i}", p, p - Z * 0.312, "Root")
joint("Train", V((0, 0.157, 1.671)), V((0, 0.436, 0.891)), "Chest")
for s in sides:
    shoulder = arms[s][0]
    joint(f"Ruffle.{s}", shoulder, shoulder + 0.219 * s * X - Z * 0.226, f"Arm.{s}")
    p = V((s * 0.231, 0.161, 1.396))
    joint(f"Robe.{s}", p, p + V((s * 0.226, 0.186, -0.741)), "Root")
for i in range(3):
    axis = V((-0.136, -0.772, 0.62)).normalized()
    lip = bowl + 0.071 * Z + 0.224 * axis
    joint(f"Voice.{i}", lip, lip + axis * 0.109, "Vessel")

mesh.sculpt()
panel = mesh.front = paint(
    "Monastic chalk",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-pera_knell_architect_word_before.webp",
)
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
    return (x / 658, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.362, 0.207, 0.157))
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
mm = 0.000473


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
    (-267, 61, -117, 72),
    (-248, 97, -69, 121),
    (-211, 126, -43, 155),
    (-167, 141, -21, 177),
    (-114, 149, -9, 196),
    (-71, 164, -3, 198),
    (-44, 171, -1, 207),
    (0, 174, 7, 203),
    (65, 177, 11, 211),
    (118, 172, 17, 207),
    (171, 156, 23, 179),
    (219, 135, 26, 151),
    (258, 93, 26, 107),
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
    side = x / 174
    x = abs(x)
    nose = (
        39 * g(x, z - 17, 23, 61)
        + 56 * g(x, z + 58, 28, 59)
        + 44 * g(x, z + 81, 23, 22)
        + 27 * g(x - 28, z + 83, 17, 18)
    )
    brow = (
        21 * g(x - 69, z - 47 + 8 * side, 54, 22)
        - 17 * g(x - 81, z, 47, 29)
        + 12 * g(x - 79, z + 6, 29, 17)
    )
    cheek = (
        32 * g(x - 111, z + 42, 53, 32)
        - 18 * g(x - 114, z + 119, 38, 47)
        + 11 * g(x - 97, z + 27, 46, 8)
    )
    lips = (
        21 * g(x, z + 146, 69, 51)
        + 11 * g(x - 19, z + 131, 22, 13)
        + 12 * g(x, z + 162, 49, 11)
    )
    chin = 24 * g(x, z + 231, 63, 43) - 11 * g(x, z + 196, 49, 14)
    line = 8 * g(x - 66 + 0.443 * (z + 144), z + 141, 7, 57) + 6 * g(
        x - 71 + 0.189 * (z + 161), z + 176, 11, 36
    )
    return -(nose + brow + cheek + lips + chin) + line + 4 * side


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
    p = np.full(x.shape + (3,), (0.684, 0.529, 0.441))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.674, 0.396, 0.301), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.442, 0.272, 0.231), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.52)
    glaze(
        u - 69,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        53,
        12,
        (0.164, 0.111, 0.091),
        0.94,
    )
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.274)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.463, 0.249, 0.204), 1)
    glaze(x, z + 164, 42, 12, (0.621, 0.376, 0.327), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.682, 0.517, 0.421), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(3):
        glaze(
            x,
            z - 81 - 22 * j - 4 * np.sin(x * 0.079 + j * 0.441),
            109,
            2,
            (0.193, 0.126, 0.084),
            0.364,
        )
        glaze(
            u - 132,
            z + 12 + 11 * j - (u - 116) * (0.663 - 0.345 * j),
            32,
            1.61,
            (0.169, 0.067, 0.044),
            0.574,
        )
    glaze(u - 68 + 0.443 * (z + 144), z + 141, 4, 51, (0.193, 0.107, 0.084), 0.486)
    glaze(u - 68 + 0.146 * (z + 176), z + 176, 6, 42, (0.247, 0.108, 0.074), 0.457)
    glaze(x, z + 183, 53, 9, (0.341, 0.177, 0.149), 0.424)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Chalk lines", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (37 + 82 * u), -4 + 4 * u + k * (10 if k > 0 else 9.5) * sin(pi * u), 3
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
    center = cornea(0.492 + 0.031 * s, 0.568)[0] + F * 0.00045
    oval(
        center,
        X * 0.0072,
        Y * 0.0025,
        Z * 0.0072,
        finish("Ink", (0.079, 0.066, 0.049), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 41 - 7 * s + 12 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00112 * (1 - u),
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
    lambda u: facepos(107 * u - 53, -143 - 0.0021 * (107 * u - 53) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (37 + 82 * u), -4 + 4 * u + 10 * sin(pi * u), 2)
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

# A swept centre part. Ash-grey flyaway locks terminate behind the
# bronze ear trumpets, leaving an uninterrupted space beneath the jaw.
ash = finish("Architect grey", (0.125, 0.103, 0.094))
streak = finish("Pewter streak", (0.286, 0.247, 0.226))
coif = finish("Lead silk", (0.372, 0.346, 0.301))
keymetal = finish("Stone brass", (0.331, 0.224, 0.117), 0.66, 0.349)
oval(head + 0.049 * Y + 0.032 * Z, 0.093 * X, 0.083 * Y, 0.108 * Z, ash, H, 33, 19)
for s in sides:
    for j in range(42):
        a = j / 42
        x = 0.101 * sin(pi * a)
        p = head + V((s * 0.001, -0.073 + 0.161 * a, 0.144 - 0.041 * (2 * a - 1) ** 2))
        q = head + V((s * 0.073, -0.096 + 0.206 * a, 0.129 - 0.059 * a))
        r = head + V((s * 0.096, -0.067 + 0.194 * a, 0.048 - 0.096 * a))
        b = head + V((s * 0.069, -0.023 + 0.129 * a, -0.093 - 0.036 * a))

        def lock(t):
            return path([p, q, r, b], t) + V(
                (
                    s * 0.008 * cos(t * 13 + 4 * a),
                    0.009 * sin(t * 11 + 6 * a),
                    0.008 * cos(t * 16 + 3 * a),
                )
            )

        tube(lock, lambda t: 0.011 * (1 - t**4), H, ash, 28, 6)
        for i in range(2):
            tube(
                lambda t: lock(t)
                + V(
                    (
                        s * 0.009 * sin(t * pi),
                        0.004 * sin(19 * t + i * 1.917),
                        0.011 * cos(pi * t),
                    )
                ),
                lambda t: 0.00163 * (1 - t**4),
                H,
                streak if (i + j) % 4 == 0 else hair,
                24,
                4,
            )
    p = head + V((0.108 * s, -0.011, -0.033))
    n = V((s * 0.848, -0.529, 0))
    u = V((s * 0.529, 0.848, 0))
    oval(p, n * 0.034, u * 0.041, Z * 0.058, keymetal, H, 23, 15)
    for i in range(3):
        ring(
            p + n * 0.027,
            (0.021 + 0.014 * i) * u,
            Z * (0.027 + 0.014 * i),
            0.004,
            H,
            brass,
        )
    for i in range(13):
        a = tau * i / 13
        bead(p + n * 0.036 + 0.028 * (u * cos(a) + Z * sin(a)), 0.006, H, tar)
    ring(p - Z * 0.079, X * 0.019, Z * 0.022, 0.004, H, keymetal)
    knot = head + V((s * 0.112, 0.009, 0.049))
    arc([p + 0.053 * Z, knot, knot + 0.038 * s * X], 0.011, H, brass)
    bead(knot, 0.014, H, keymetal)
    w = group(f"Veil.{s}")

    def veil(t, v):
        return knot + V(
            (
                s
                * (
                    0.048 * t + 0.052 * sin(t * 1.857) + 0.016 * cos(v * 14 + t * 3) * t
                ),
                (0.023 + 0.154 * t) * (v - 0.5)
                - 0.117 * t
                + 0.018 * cos(16 * v + 2 * t),
                -0.248 * t - 0.052 * t * v + 0.011 * sin(v * 27) * t**4,
            )
        )

    grid(34, 31, lambda t, v: (veil(t, v), w, (v, t)), coif, s < 0)
    for j in range(3):
        tube(
            lambda v: veil(0.691 + j * 0.064 - 0.111 * sin(pi * v), v) + X * s * 0.002,
            0.0023,
            w,
            pearl,
            23,
            5,
        )
    for j in range(18):
        p = veil(0.944, j / 18)
        bead(p, 0.0047, w, tar if j % 3 == 1 else pearl)
        arc([p, p - Z * 0.016, p - Z * rand(0.011, 0.037)], 0.0017, w, coif, 4)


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
        uv(367 + 14 * sin(v * tau), 524 - 146 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.211 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


y, x = np.mgrid[0:512, 0:512]
weave = (
    0.017 * np.sin(x * 2.151 + y * 0.29)
    + 0.021 * np.cos(y * 2.03)
    + noise.normal(0, 0.016, x.shape)
)
nap = (np.sin(x * 0.173 + y * 0.031) + np.cos(y * 0.021)) * 0.014
serge = pigment(
    "Abbey chalk", np.array((0.617, 0.541, 0.461)) + (weave + nap)[:, :, None]
)
mantle = pigment(
    "Abbey basalt", np.array((0.298, 0.274, 0.264)) + (weave + nap)[:, :, None]
)
papyrus = pigment(
    "Mortar",
    np.array((0.593, 0.478, 0.391))
    + (weave + 0.031 * np.sin(x * 0.031 + np.sin(y * 0.047) * 0.573))[:, :, None],
)
pale = finish("White linen", (0.532, 0.419, 0.291))
hide = finish("Satchel skin", (0.052, 0.031, 0.024))
thread = finish("Old braid", (0.282, 0.197, 0.123), 0.282, 0.519)
sealwax = finish("Bloodstone", (0.174, 0.036, 0.034), 0.089, 0.471)
# Double strap with pierced bronze slide.
for i in range(2):

    def belt(v):
        t = tau * v
        return V(
            (
                (0.239 - 0.021 * i) * sin(t),
                -0.033 - (0.211 - 0.019 * i) * cos(t),
                1.181 + 0.07 * i + 0.027 * sin(t + i * 2.87),
            )
        )

    for j in range(-3, 4):
        tube(
            lambda v: belt(v) + Z * j * 0.009,
            0.0079,
            waist,
            welt if abs(j) == 3 else hide,
            56,
        )
    c = belt(0.031) + F * 0.011
    ring(c, X * 0.043, Z * 0.028, 0.005, waist, brass, 23)
    arc([c + F * 0.011 - 0.039 * X, c + F * 0.018 + 0.043 * X], 0.004, waist, brass)
    for j in range(8):
        bead(belt(0.071 + j * 0.024) + F * 0.007, 0.005, waist, thread)


def floss_fringe(fn, w, count):
    for i in range(count):
        t = (i + 0.5) / count
        p = fn(t)
        r = rand(0.006, 0.033)
        arc(
            [p, p + F * 0.009 - Z * r * 0.63, p + X * rand(-0.009, 0.009) - Z * r],
            lambda t: 0.0023 * (1 - t),
            w(t),
            thread if i % 4 == 0 else pale,
            5,
            4,
        )


for s in sides:

    def bind(t, v):
        low = ease((t - 0.222) / 0.417)
        side = ease((0.694 - v) / 0.39)
        return [
            ("Chest", 1 - low),
            ("Train", low * (1 - side)),
            (f"Robe.{s}", low * side),
        ]

    # Torn mantle and the upper edge of the abbey sleeve.
    def veil(t, v):
        a = (1.051 + 0.417 * t) * (1 - v) + pi * v
        r = (
            0.181
            + 0.233 * t**0.719
            + 0.053 * sin(pi * t)
            + 0.021 * sin(23 * v + 3.44 * t)
        )
        length = (
            0.837
            + 0.211 * v
            + 0.206 * sin(v * 6.19 + s * 0.949)
            + (0.034 * sin(37 * v) + 0.021 * cos(v * 91)) * t**9
        )
        return V((s * r * sin(a), 0.047 - (r - 0.054) * cos(a), 1.736 - length * t))

    grid(41, 78, lambda t, v: (veil(t, v), bind(t, v), (v, t * 1.981)), mantle, s < 0)
    floss_fringe(lambda v: veil(1, v), lambda v: bind(1, v), 42)
    for i in range(2):

        def apron(t, v):
            a = s * (0.146 + 0.081 * t + 0.187 * i + v * (1.851 + 0.326 * t))
            r = 0.21 + 0.049 * i + 0.109 * t + 0.021 * cos(v * 21 + 4 * t)
            h = (
                0.751
                - 0.166 * i
                + 0.097 * s
                + 0.084 * cos(7 * v + 3.14 * i)
                + 0.031 * t**9 * sin(94 * v)
            )
            return V((sin(a) * r, -0.027 - (r - 0.016) * cos(a), 1.221 - h * t))

        def split(t):
            return mix("Root", f"Tail.{s}", ease((t - 0.043) / 0.516))

        grid(
            33,
            72,
            lambda t, v: (apron(t, v), split(t), (v, t)),
            serge if i == 1 else mantle,
            s > 0,
        )
        tube(lambda t: apron(t, 0.016), 0.0038, split, thread, 34, 6)
        floss_fringe(lambda v: apron(1, v), lambda v: split(1), 38)
    a, k, h = arms[s]

    def shoulder(t, v):
        r = 0.106 + 0.042 * t + 0.008 * cos(17 * v)
        return a.lerp(k, 0.843 * t) + V(
            (
                r * cos(v * tau),
                r * sin(v * tau),
                0.061 - 0.047 * t + 0.041 * cos(tau * v) * s,
            )
        )

    w = group(f"Ruffle.{s}")
    grid(32, 52, lambda t, v: (shoulder(t, v), w, (v, t)), mantle)
    for i in range(9):
        for j in range(2):
            tube(
                lambda v: shoulder(
                    0.892 - 0.461 * sin(v * pi) ** 0.719 + 0.061 * j, (i + v) / 9
                ),
                0.00291,
                w,
                pale,
                21,
                6,
            )
    for j in [0.914, 0.962]:
        tube(lambda v: shoulder(j, v), 0.006, w, thread, 53)

    def yoke(t, v):
        angle = v * pi
        r = 0.121 + 0.214 * t + 0.014 * sin(15 * v - 4 * t)
        return V(
            (
                s * r * sin(angle),
                0.023 - (0.154 + 0.097 * t) * cos(angle),
                1.784 - 0.193 * t + 0.021 * sin(16 * v + t) + 0.049 * sin(pi * v),
            )
        )

    grid(18, 53, lambda t, v: (yoke(t, v), torso, (v, t)), mantle, s < 0)
    floss_fringe(lambda v: yoke(1, v), lambda v: torso, 31)


# Double nave embroidered down the vertical orphrey.
def orphrey(t, v):
    return V(
        (
            0.046 + (v - 0.5) * 0.184,
            -0.238 - 0.147 * t + 0.009 * sin(v * 16),
            1.175 - 0.852 * t + 0.051 * v * t,
        )
    )


w = group("Hem")
grid(47, 32, lambda t, v: (orphrey(t, v), w, (v, t)), mantle)
for i in range(4):
    for j in range(3):
        for k in sides:

            def arch(t):
                return (
                    orphrey(
                        0.211 + i * 0.193 - 0.144 * t,
                        0.5 + 0.277 * (j - 1) + k * 0.133 * (1 - t**6),
                    )
                    + F * 0.009
                )

            tube(arch, 0.0031, w, coif, 21)
    tube(lambda v: orphrey(0.211 + i * 0.193, v) + F * 0.007, 0.0029, w, coif, 31)
for v in [0.04, 0.96]:
    tube(lambda t: orphrey(t, v) + F * 0.009, 0.0037, w, coif, 33)
floss_fringe(lambda v: orphrey(1, v), lambda v: w, 37)
wine = finish("Oxide neckcloth", (0.113, 0.033, 0.023))
for i in range(5):

    def cowl(v):
        a = v * tau
        return V(
            (
                (0.149 - 0.008 * i) * sin(a),
                -0.021 - (0.184 - 0.012 * i) * cos(a),
                1.661 + 0.024 * i - 0.073 * cos(a) + 0.017 * cos(a * 3 + i),
            )
        )

    tube(cowl, 0.019, torso, wine if i % 2 else hide, 44, 9)
for i in range(5):
    arc(
        [
            V((0.181, -0.174, 1.709)),
            V((0.043, -0.244, 1.486)),
            V((-0.091, -0.224, 1.287)),
            purse,
        ],
        0.029 - 0.004 * i,
        torso,
        hide if i < 4 else welt,
        31,
    )
ring(
    V((0.066, -0.269, 1.511)),
    0.046 * X + 0.031 * Z,
    Z * 0.043 - X * 0.027,
    0.007,
    torso,
    keymetal,
    5,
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
        lambda u, v: uv(413 + 11 * sin(v * tau), 801 + 76 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(444 + 17 * sin(v * tau), 914 + 42 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (428, 925))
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
            214 + 17 * sin(tau * v),
            229 + 187 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (237, 214))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(217, 251 if i < 0.55 else 267, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for j in range(5):
        t = 0.613 + j * 0.026
        tube(
            lambda v: sleeve(t + 0.011 * sin(21 * v + j), v),
            0.014,
            sw(t),
            papyrus,
            33,
            7,
        )
    for j in range(6):
        t = 0.624 + 0.058 * j
        a, b = leg(t, 0.382), leg(t + 0.054, 0.607)
        arc([a, a.lerp(b, 0.5) + F * 0.051, b], 0.003, lw(t), welt)
        a, b = leg(t, 0.607), leg(t + 0.054, 0.382)
        arc([a, a.lerp(b, 0.5) + F * 0.051, b], 0.003, lw(t), welt)
    oval(h, 0.038 * X, 0.039 * Y, 0.044 * Z, skin, w, 18, 11)
    if s < 0:
        oval(h - 0.058 * Z, 0.033 * X, 0.049 * Y, 0.073 * Z, skin, w, 21, 13)
        for j in range(4):
            q = h + Y * (j - 1.5) * 0.021
            a = q - 0.094 * Z - X * 0.013
            b = q - (0.161 - 0.011 * j) * Z + X * (0.003 + 0.011 * j)
            c = b - (0.039 - 0.006 * j) * Z + X * (0.014 + 0.006 * j)
            arc([q - 0.044 * Z, a, b, c], lambda t: 0.0129 - 0.004 * t, w, skin, 17, 8)
            bead(a, 0.0121, w, skin)
            oval(
                c - 0.007 * X + 0.009 * Z,
                0.003 * X,
                0.006 * Y,
                0.009 * Z,
                blush,
                w,
                9,
                7,
            )
            if j == 1:
                ring(a - 0.023 * Z, 0.015 * X, 0.015 * Y, 0.004, w, brass, 14)
                bead(a - 0.017 * X - Z * 0.022, 0.007, w, sealwax)
        arc(
            [
                h,
                h - 0.009 * X - 0.062 * Y - 0.062 * Z,
                h + 0.021 * X - 0.059 * Y - 0.126 * Z,
            ],
            lambda t: 0.022 - 0.01 * t,
            w,
            skin,
            17,
            9,
        )
    else:
        # Palm follows the underside. Fingers lie in the channels
        # between the raised mouldings and return around the front.
        p = bowl + V((0.027, -0.038, -0.119))
        oval(p, 0.071 * X, 0.071 * Y, 0.027 * Z, skin, w, 21, 11)
        arc([h, p + 0.048 * X + 0.041 * Y, p], 0.034, w, skin, 21, 11)
        for j in range(4):
            z = -0.103 + 0.021 * j
            x = 0.114 - 0.013 * j
            r = 0.139 * (1 - (z / 0.154) ** 2) ** 0.5

            def cup(t):
                a = 1.653 - t * (1.835 + 0.212 * j)
                return bowl + V((r * sin(a), -r * cos(a), z + 0.009 * t))

            arc([h, h - 0.039 * Y, cup(0)], 0.015, w, skin, 15, 8)
            tube(cup, lambda t: 0.0134 - 0.0036 * t, w, skin, 21, 8)
            bead(cup(0.721), 0.012, w, skin)
            oval(
                cup(0.956) + F * 0.009, 0.012 * X, 0.003 * Y, 0.008 * Z, blush, w, 11, 6
            )
        arc(
            [
                h,
                h + 0.061 * X - 0.066 * Y + 0.059 * Z,
                bowl + X * 0.144 + Y * 0.021 + Z * 0.067,
                bowl + X * 0.131 - Y * 0.046 + Z * 0.084,
            ],
            lambda t: 0.021 - 0.011 * t,
            w,
            skin,
            21,
            9,
        )

w = group("Vessel")
votive = finish("Old stoneware", (0.342, 0.263, 0.221), 0.074, 0.382)
shadow = finish("Air column", (0.041, 0.019, 0.009))
# Both lips are integral with an open fluted tube. A narrow rim
# bridges the inside to the outside but never crosses the aperture.
oval(bowl, 0.132 * X, 0.129 * Y, 0.154 * Z, votive, w, 49, 34)
axis = V((-0.136, -0.772, 0.62)).normalized()
width = axis.cross(Z).normalized()
lift = axis.cross(width)
start = bowl + 0.071 * Z
mouth = start + axis * 0.224


def flute(t, v, inside=False):
    a = tau * v
    r = 0.058 + 0.051 * t**3 + 0.0051 * cos(a * 24)
    return (
        start
        + 0.224 * axis * t
        + (0.012 if inside else 0) * axis
        + (r - (0.011 if inside else 0)) * (width * cos(a) + lift * sin(a))
    )


for i in [False, True]:
    grid(39, 97, lambda t, v: (flute(t, v, i), w, (v, t)), shadow if i else votive, i)
grid(3, 97, lambda t, v: (flute(1, v).lerp(flute(1, v, True), t), w, (v, t)), coif)
tube(lambda v: flute(1, v), 0.006, w, keymetal, 81, 7)
for j in range(24):
    tube(lambda t: flute(t, j / 24, True), lambda t: 0.003 * t, w, thread, 31, 5)
for j in range(3):
    ring(
        bowl + Z * (0.052 + j * 0.012),
        X * (0.128 - 0.006 * j),
        Y * (0.126 - 0.006 * j),
        0.0049,
        w,
        keymetal,
    )
for s in sides:
    p = bowl + s * 0.101 * X + 0.093 * Z
    ring(p, s * X * 0.024, Y * 0.021, 0.006, w, keymetal)
    h = group(f"Handle.{s}")
    arc(
        [
            p,
            p + s * 0.051 * X - 0.031 * Z,
            p + s * 0.068 * X - 0.098 * Z,
            p + s * 0.039 * X - 0.171 * Z,
            p - 0.171 * Z,
        ],
        0.008,
        h,
        keymetal,
        29,
        8,
    )
    for j in range(7):
        p = bowl + V((s * 0.076, -0.107, 0.043 - 0.016 * j))
        bead(p, 0.007, w, thread)
for i in range(3):
    c = bowl + F * 0.129
    ring(c, (0.011 + 0.012 * i) * X, (0.012 + 0.012 * i) * Z, 0.0026, w, pale)
for j in range(3):
    w = group(f"Voice.{j}")
    ring(mouth, width * 0.103, lift * 0.103, 0.0037, w, pearl, 39)
# Four carved tablets with staggered pivot points and arch motifs on
# both faces. Each hangs from the same iron belt as the service bell.
for i in range(4):
    p = V((0.101 + 0.054 * i, -0.218 + 0.017 * i, 1.186 + 0.016 * i))
    w = group(f"Stone.{i}")
    c = p + V((0.069 + i * 0.014, -0.134 - i * 0.029, -0.304 - 0.067 * i))
    for dx in [-0.042, 0.042]:
        arc([p, c + X * dx + Z * 0.164], 0.0047, w, keymetal)
    for s in sides:

        def slab(t, v):
            return c + X * (v - 0.5) * 0.184 + Z * (t - 0.5) * 0.309 + Y * s * 0.021

        grid(4, 7, lambda t, v: (slab(t, v), w, (t, v)), mantle, s < 0)
        for t in [0, 1]:
            arc([slab(t, 0), slab(t, 1)], 0.009, w, keymetal)
            arc([slab(0, t), slab(1, t)], 0.009, w, keymetal)
            grid(
                3,
                9,
                lambda u, v: (
                    (slab(t, v) if s < 0 else slab(v, t)) + Y * (-s * 0.042 * u),
                    w,
                    (u, v),
                ),
                thread,
            )
        for j in range(3):
            for k in sides:
                tube(
                    lambda t: slab(
                        0.147 + 0.686 * t,
                        0.5 + 0.284 * (j - 1) + 0.127 * k * (1 - t**6),
                    )
                    + Y * s * 0.004,
                    0.0032,
                    w,
                    thread,
                    18,
                )
        for t in [0.141, 0.861]:
            arc([slab(t, 0.05), slab(t, 0.95)], 0.005, w, thread)
w = group("Purse")
oval(purse - 0.121 * Z, X * 0.086, Y * 0.054, Z * 0.137, hide, w, 21, 13)
arc([purse - 0.13 * Z, purse + 0.131 * Z + 0.033 * X], 0.041, w, papyrus, 19, 13)
ring(purse + 0.131 * Z + 0.033 * X, X * 0.039, Y * 0.038, 0.003, w, thread)
oval(purse - 0.111 * Z + F * 0.041, X * 0.091, Y * 0.029, Z * 0.069, leather, w, 21, 13)
w = group("Bell")
for i in range(16):
    p = seal - Z * 0.018 * i + F * 0.007 * i
    ring(p, Z * 0.017, (X if i % 2 else Y) * 0.011, 0.003, w, keymetal, 9, 5)
grid(
    19,
    29,
    lambda t, v: (
        p
        - Z * 0.084 * t
        + (0.011 + 0.029 * t * t) * (X * cos(tau * v) + Y * sin(tau * v)),
        w,
        (v, t),
    ),
    keymetal,
)
bead(p - 0.091 * Z, 0.011, w, brass)

mesh.finish("The word before")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(6, 24, 34, 45)
    focus = cue(13, 29, 33, 49)
    cast = cue(32, 45, 52, 81)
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
            - 0.061 * cast
            - 0.073 * hit
            - 0.118 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.169 * cos(phase) * F + 0.083 * swing**2 * Z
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
        + 0.314 * gather
        - 0.384 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.103 * cast
        + 0.026 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.047
            + 0.088 * breath
            + 0.369 * gather
            - 0.244 * cast
            - 0.323 * hit
            + 0.447 * examine
            - 0.739 * exchange,
        )
        @ Q(
            X,
            -0.116
            + 0.026 * sin(2 * p)
            - 0.099 * gather
            + 0.122 * cast
            + 0.096 * settle
            - 0.241 * hit
            + 0.091 * return_to_stance
            + 0.196 * examine
            + 0.509 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.516 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.019 * sin(phase)
                    + 0.159 * step
                    + 0.095 * kneel
                    + 0.094 * cast
                    + 0.063 * hit
                ),
            )
            @ Q(X, 0.055 * cos(phase) - max(0, clearance - 0.107) * 1.95),
        )
        start = chest + turn @ (a - chest)
        # Wait, take the note from the vessel and trace it in air.
        if s < 0:
            target = h + V(
                (
                    -0.014 * sin(p)
                    + 0.386 * gather
                    + 0.136 * focus
                    - 0.182 * cast
                    - 0.093 * hit
                    + 0.351 * examine
                    - 0.133 * exchange
                    + 0.185 * bow,
                    0.131 * step * cos(p)
                    - 0.144 * gather
                    - 0.066 * focus
                    - 0.331 * cast
                    - 0.227 * settle
                    - 0.171 * hit
                    - 0.241 * examine
                    + 0.217 * exchange
                    - 0.243 * bow,
                    0.018 * cos(p)
                    + 0.066 * step
                    + 0.714 * gather
                    + 0.068 * focus
                    + 0.312 * cast
                    + 0.406 * settle
                    + 0.299 * hit
                    + 0.601 * examine
                    + 0.172 * exchange
                    + 0.196 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    -0.042 * breath
                    + 0.817 * gather
                    - 0.326 * cast
                    - 0.217 * hit
                    + 0.563 * examine,
                )
                @ Q(
                    X,
                    0.027 * sin(phase)
                    - 2.492 * gather
                    - 0.451 * focus
                    - 0.963 * cast
                    - 0.841 * settle
                    - 1.051 * hit
                    - 1.461 * examine
                    - 0.818 * exchange
                    + 0.211 * bow,
                )
                @ Q(
                    Y,
                    0.029 * cos(p)
                    - 0.647 * gather
                    - 0.251 * focus
                    + 0.384 * hit
                    - 1.219 * examine
                    - 0.077 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.009 * breath
                    - 0.098 * gather
                    + 0.063 * focus
                    + 0.163 * hit
                    - 0.061 * examine
                    + 0.146 * exchange
                    + 0.057 * bow,
                    -0.057 * step * cos(p)
                    - 0.018 * gather
                    - 0.081 * focus
                    - 0.162 * settle
                    - 0.134 * hit
                    - 0.167 * examine
                    + 0.024 * exchange
                    - 0.106 * bow,
                    0.016 * sin(p)
                    + 0.041 * step
                    + 0.211 * gather
                    + 0.107 * focus
                    + 0.171 * settle
                    + 0.129 * hit
                    + 0.186 * examine
                    + 0.109 * exchange
                    - 0.062 * bow,
                )
            )
            target = target.lerp(V((0.201, -0.734, 1.359)), cast)
            rotation = (
                Q(
                    Z,
                    0.061 * sin(p)
                    - 0.374 * gather
                    + 0.154 * focus
                    + 0.114 * cast
                    + 0.281 * hit
                    - 0.424 * examine
                    + 0.201 * exchange,
                )
                @ Q(
                    X,
                    0.039 * sin(p)
                    - 0.153 * gather
                    + 0.077 * focus
                    + 0.441 * cast
                    + 0.136 * settle
                    - 0.193 * hit
                    - 0.183 * examine
                    + 0.316 * bow,
                )
                @ Q(
                    Y,
                    0.051
                    + 0.037 * cos(p)
                    - 0.179 * gather
                    + 0.127 * focus
                    - 0.057 * cast
                    + 0.186 * hit
                    - 0.148 * exchange,
                )
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.679 + Y * 0.337 - Z * 0.642
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        key(
            f"Ruffle.{s}",
            Q().slerp(top.inverted() @ turn, 0.163)
            @ Q(
                X,
                0.021 * breath
                + 0.06 * step * sin(phase)
                - 0.033 * gather
                - 0.067 * cast
                + 0.093 * hit
                + 0.016 * exchange,
            ),
        )
        key(
            f"Robe.{s}",
            Q(
                Y,
                -s
                * (
                    0.059
                    + 0.036 * sin(phase)
                    + 0.083 * step
                    + 0.029 * gather
                    + 0.081 * cast
                    + 0.061 * hit
                ),
            )
            @ Q(
                X,
                0.063
                + 0.127 * step * cos(phase)
                + 0.117 * gather
                + 0.298 * cast
                + 0.134 * hit
                + 0.169 * kneel,
            ),
        )
    key(
        "Train",
        Q(
            X,
            0.164
            + 0.042 * breath
            + 0.143 * step
            + 0.236 * cast
            + 0.087 * settle
            + 0.191 * hit
            + 0.217 * exchange
            + 0.206 * bow,
        )
        @ Q(Y, 0.031 * sin(p) - 0.074 * gather + 0.111 * cast + 0.075 * hit),
    )
    key("Vessel", Q())
    c = target + offset + rotation @ (bowl - h)
    # Three rings of sound disperse ahead of the open lip. Collapse
    # their scale before returning each to the inside of the vessel.
    start = c + rotation @ (mouth - bowl)
    for i in range(3):
        trigger = 36 + i * 3
        end = 50 + i * 3
        wave = cue(trigger, end, end + 0.1, end + 11)
        r = 1 + 0.63 * wave
        r += (0.001 - r) * cue(end, end + 5, end + 12, end + 19)
        q = f"Voice.{i}"
        key(
            q,
            Q(),
            rotation.inverted()
            @ (V((0.038 * i, -1.589 + 0.064 * i, 1.421 + 0.094 * i)) - start)
            * wave,
        )
        part = rig.pose.bones[q]
        part.scale = (r,) * 3
        (
            part.keyframe_insert("scale", frame=round(t * 94))
            if name == "Attack"
            else part.keyframe_insert("scale", frame=round(t * counts[name]))
        )
    for s in sides:
        phase = p + 0.721 * s
        key(
            f"Handle.{s}",
            Q(
                X,
                0.116 * sin(phase)
                + 0.176 * step
                + 0.267 * gather
                - 0.231 * cast
                + 0.229 * hit
                + 0.134 * exchange
                - 0.169 * bow,
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                X,
                0.091 * sin(phase)
                + 0.169 * step
                + 0.351 * gather
                + 0.061 * focus
                - 0.423 * cast
                + 0.231 * settle
                + 0.397 * hit
                - 0.193 * exchange
                - 0.447 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.082
                    + 0.047 * cos(phase)
                    + 0.161 * focus
                    + 0.218 * cast
                    + 0.073 * hit
                    + 0.034 * examine
                ),
            ),
        )
    for i in range(4):
        key(
            f"Stone.{i}",
            Q(
                X,
                -0.066
                + 0.036 * sin(p + i * 0.621)
                - 0.094 * step * cos(p)
                - 0.073 * gather
                - 0.149 * cast
                - 0.129 * hit
                - 0.207 * kneel,
            )
            @ Q(
                Y,
                -0.027 * i - 0.044 * sin(p) - 0.148 * step - 0.183 * cast - 0.091 * hit,
            ),
        )
    key(
        "Purse",
        Q(
            Y,
            0.071 * sin(p)
            + 0.143 * step * cos(p)
            + 0.093 * gather
            + 0.186 * cast
            - 0.073 * hit
            + 0.091 * exchange,
        )
        @ Q(
            X,
            -0.061
            + 0.049 * breath
            - 0.299 * step
            - 0.217 * gather
            - 0.291 * cast
            - 0.169 * hit
            - 0.543 * kneel,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            -0.194
            + 0.164 * sin(p)
            - 0.107 * step * cos(p)
            + 0.163 * gather
            - 0.211 * cast
            + 0.264 * settle
            + 0.137 * hit
            + 0.061 * bow,
        )
        @ Q(
            Y,
            0.079 * cos(p)
            - 0.289 * focus
            + 0.276 * cast
            - 0.301 * hit
            - 0.114 * exchange,
        ),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
