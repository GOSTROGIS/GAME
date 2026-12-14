"""Pel Reed • Safe Cell Keeper. Blender 4.3 -- model.glb."""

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
    "Pel Reed", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(47396)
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
    elbow = V((s * 0.333, 0.021, 1.323))
    wrist = V((s * 0.437, -0.184, 1.024)) if s < 0 else V((0.432, -0.212, 1.039))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
hood = V((0.242, -0.199, 1.198))
joint("Hood", hood, hood - Z * 0.441, "Root")
for s in sides:
    p = hood + V((s * 0.066, -0.146, -0.539))
    joint(f"Tassel.{s}", p, p - Z * 0.157, "Hood")
purse = V((-0.264, -0.043, 1.154))
joint("Purse", purse, purse - Z * 0.191, "Root")
for i in range(4):
    p = V((-0.217 + 0.093 * i, -0.172 - 0.024 * i, 1.181 + 0.019 * i))
    joint(f"Cell.{i}", p, p - Z * 0.329, "Root")
joint("Train", V((0, 0.157, 1.671)), V((0, 0.436, 0.891)), "Chest")
for s in sides:
    shoulder = arms[s][0]
    joint(f"Ruffle.{s}", shoulder, shoulder + 0.219 * s * X - Z * 0.226, f"Arm.{s}")
    p = V((s * 0.231, 0.161, 1.396))
    joint(f"Robe.{s}", p, p + V((s * 0.226, 0.186, -0.741)), "Root")
    joint(
        f"Epaulet.{s}",
        shoulder + Z * 0.063,
        shoulder + s * 0.141 * X - Z * 0.14,
        f"Ruffle.{s}",
    )

mesh.sculpt()
panel = mesh.front = paint(
    "Safe cell canvas",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-pel_reed_safe_cell_keeper.webp",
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
    return (x / 660, 1 - y / 1000)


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
hair = finish("Coal", (0.064, 0.051, 0.043))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000502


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
    (-281, 1, -147, 0.5),
    (-269, 81, -99, 83),
    (-243, 119, -63, 134),
    (-205, 148, -33, 166),
    (-152, 157, -9, 185),
    (-122, 169, -5, 196),
    (-78, 178, -2, 199),
    (-44, 181, -1, 209),
    (0, 183, 6, 207),
    (65, 184, 11, 212),
    (114, 179, 17, 207),
    (164, 161, 23, 187),
    (211, 133, 26, 161),
    (251, 96, 26, 123),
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
    side = x / 183
    x = abs(x)
    nose = (
        37 * g(x, z - 17, 29, 63)
        + 52 * g(x, z + 54, 32, 47)
        + 45 * g(x, z + 82, 28, 23)
        + 33 * g(x - 31, z + 92, 21, 16)
    )
    brow = (
        36 * g(x - 73, z - 42 + 4 * side, 62, 23)
        - 19 * g(x - 77, z, 49, 32)
        + 16 * g(x - 81, z + 5, 28, 16)
    )
    cheek = (
        32 * g(x - 113, z + 38, 62, 46)
        - 15 * g(x - 117, z + 127, 37, 44)
        + 9 * g(x - 98, z + 27, 51, 9)
    )
    lips = (
        28 * g(x, z + 141, 74, 57)
        + 9 * g(x - 17, z + 131, 23, 11)
        + 19 * g(x, z + 161, 51, 12)
    )
    chin = (
        27 * g(x, z + 241, 72, 46)
        - 11 * g(x, z + 195, 61, 13)
        - 5 * g(x, z + 228, 9, 27)
    )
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
    p = np.full(x.shape + (3,), (0.594, 0.422, 0.339))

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
        59,
        14,
        (0.081, 0.063, 0.047),
        0.94,
    )
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.274)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.411, 0.192, 0.147), 1)
    glaze(x, z + 164, 42, 12, (0.602, 0.329, 0.269), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.529, 0.391, 0.317), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(4):
        glaze(
            x,
            z - 82 - 18 * j - 3 * np.sin(x * 0.073 + j * 0.441),
            109,
            2.4,
            (0.16, 0.086, 0.041),
            0.291,
        )
        glaze(
            u - 132,
            z + 12 + 11 * j - (u - 116) * (0.663 - 0.345 * j),
            32,
            2,
            (0.139, 0.047, 0.024),
            0.484,
        )
    glaze(u - 73 + 0.503 * (z + 144), z + 141, 7, 54, (0.193, 0.107, 0.084), 0.486)
    glaze(u - 69 + 0.146 * (z + 176), z + 176, 6, 42, (0.247, 0.108, 0.074), 0.457)
    glaze(x, z + 237, 134, 81, (0.186, 0.142, 0.107), 0.924)
    glaze(u - 137, z + 175, 51, 124, (0.196, 0.152, 0.121), 0.82)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Weathered bronze", p, 0.613)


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
            s * (37 + 82 * u), -4 + 4 * u + k * (9 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.0024 * sin(pi * v) * sin(pi * u), H, (u, v)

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
        z = 38 - 6 * s + 14 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(112 * u - 56, -143 - 0.0023 * (112 * u - 56) ** 2, 1.52),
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

grey = finish("Warden silver", (0.156, 0.131, 0.112))
ash = finish("Weathered beard", (0.108, 0.094, 0.084))
# Split beard and moustache. Paint only the backing shadow, comb
# individual greying strands in the direction of the jaw.
for s in sides:
    for i in range(391):
        x, z = rand(0, 154), rand(-249, -63)
        if z > -187 + 0.0027 * x * x or z < -232 and x > 99:
            continue
        p = facepos(x * s, z, rand(0.1, 4.9))
        length = rand(0.011, 0.033) + 0.007 * sin(x * 0.076)
        arc(
            [p, p + F * 0.006 - Z * 0.006, p + F * 0.009 - Z * length - X * 0.004 * s],
            lambda t: 0.0036 * (1 - t),
            H,
            [hair, grey, ash, ash][i % 4],
            7,
            5,
        )
    for i in range(51):
        x = i * 1.383
        p = facepos(x * s, -107 - 0.0027 * x * x, 3)
        arc(
            [
                p,
                p + X * s * 0.007 + F * 0.005 - Z * 0.007,
                p + X * s * 0.017 + F * 0.007 - Z * rand(0.011, 0.021),
            ],
            lambda t: 0.0029 * (1 - t),
            H,
            grey if i % 3 else hair,
            9,
            5,
        )
oval(head + 0.041 * Y + 0.031 * Z, 0.091 * X, 0.079 * Y, 0.111 * Z, hair, H, 34, 22)
for s in sides:
    for i in range(58):
        v = i / 57
        p = head + V((s * 0.018, -0.057 + 0.163 * v, 0.136 - 0.046 * v))
        q = head + V((s * 0.081, -0.087 + 0.206 * v, 0.114 - 0.061 * v))
        r = head + V((s * 0.108, -0.056 + 0.187 * v, 0.039 - 0.071 * v))
        b = head + V((s * 0.095, -0.036 + 0.199 * v, -0.084 - 0.031 * sin(11 * v)))

        def lock(t):
            return path([p, q, r, b], t) + V(
                (
                    0.013 * s * sin(14 * t + 7 * v) + 0.006 * s * sin(17 * t + 91 * v),
                    0.017 * cos(12 * t + 9 * v) + 0.006 * cos(41 * v + t * 7),
                    0.014 * sin(17 * t + 15 * v) + 0.008 * cos(7 * t + 66 * v),
                )
            )

        tube(lock, lambda t: 0.016 * (1 - t**4), H, hair, 28, 7)
        for j in range(2):
            tube(
                lambda t: lock(t)
                + 0.012
                * (X * s * sin(t * pi) + Y * cos(t * 16 + j * 2.71) + Z * cos(t * pi)),
                lambda t: 0.0027 * (1 - t**4),
                H,
                [ash, sable, hair, grey][(i + j) % 4],
                26,
                5,
            )
for i in range(8):

    def tuft(t):
        return path(
            [
                pt(12, -114, 263),
                pt(91, -181, 207),
                pt(144, -172, 128),
                pt(182, -153, -17),
            ],
            t,
        ) + V(
            (
                0.013 * cos(t * 11 + i * 0.77),
                0.009 * cos(t * 16 + i * 0.53),
                0.007 * sin(t * 15 + i * 0.843),
            )
        )

    tube(tuft, lambda t: 0.007 * (1 - t), H, ash if i % 3 else hair, 31, 6)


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
        uv(287 + 17 * sin(v * tau), 438 - 114 * u),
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
serge = pigment("Flax", np.array((0.414, 0.338, 0.247)) + (weave + nap)[:, :, None])
mantle = pigment(
    "Prisoners' cloth", np.array((0.297, 0.243, 0.179)) + (weave + nap)[:, :, None]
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

    # Tobacco coloured mantle with shorter lining and rounded seams.
    for j in range(2):

        def mantle_cut(t, v):
            a = (1.019 + 0.41 * t - 0.057 * s) * (1 - v) + pi * v
            r = (
                0.189
                + 0.221 * t**0.763
                + 0.046 * sin(pi * t)
                + 0.029 * sin(26 * v + t * 3)
                + 0.059 * j * t
            )
            length = (
                1.249
                - 0.247 * j
                + 0.072 * cos(v * 17 + 3.51 * j)
                + 0.037 * t**13 * sin(103 * v)
            )
            return V((s * r * sin(a), 0.037 - (r - 0.037) * cos(a), 1.711 - length * t))

        grid(
            38,
            89,
            lambda t, v: (mantle_cut(t, v), bind(t, v), (v, t)),
            mantle if j else serge,
            s < 0,
        )
        tube(
            lambda t: mantle_cut(t, 0.002), 0.004, lambda t: bind(t, 0.002), hide, 31, 6
        )
        floss_fringe(lambda v: mantle_cut(1, v), lambda v: bind(1, v), 38)
    for j in range(2):

        def skirt(t, v):
            a = s * (0.061 + 0.063 * t + 0.387 * j + v * 1.833)
            r = 0.207 + 0.061 * j + 0.109 * t + 0.026 * cos(v * 23 + 2 * t)
            h = (
                0.711
                + 0.072 * s
                - 0.063 * j
                + 0.073 * cos(12 * v + 0.816 * j)
                + 0.029 * t**8 * sin(72 * v)
            )
            return V((sin(a) * r, -0.034 - (r - 0.025) * cos(a), 1.186 - h * t))

        def split(t):
            return mix("Root", f"Tail.{s}", ease((t - 0.063) / 0.471))

        grid(
            31,
            62,
            lambda t, v: (skirt(t, v), split(t), (v, t)),
            mantle if j else papyrus,
            s > 0,
        )
        tube(lambda t: skirt(t, 0.016), 0.0038, split, thread, 36, 6)
        floss_fringe(lambda v: skirt(1, v), lambda v: split(1), 31)
    w = group(f"Ruffle.{s}")
    a, k, h = arms[s]

    def sleeve_fold(t, v):
        r = 0.103 + 0.086 * t + 0.012 * cos(19 * v)
        return a.lerp(k, 0.766 * t) + V(
            (
                r * sin(v * tau),
                -r * cos(v * tau),
                0.073 - 0.056 * t + 0.037 * sin(tau * v) * s,
            )
        )

    grid(34, 56, lambda t, v: (sleeve_fold(t, v), w, (v, t)), mantle)
    for t in [0.942, 0.985]:
        tube(lambda v: sleeve_fold(t, v), 0.005, w, thread, 49, 6)

    def yoke(t, v):
        angle = v * pi
        r = 0.134 + 0.218 * t + 0.016 * sin(11 * v + 3 * t)
        return V(
            (
                s * r * sin(angle),
                0.009 - (0.151 + 0.098 * t) * cos(angle),
                1.789 - 0.224 * t + 0.046 * sin(pi * v) + 0.021 * cos(17 * v - t),
            )
        )

    grid(29, 53, lambda t, v: (yoke(t, v), torso, (v, t)), serge, s < 0)
    for i in range(2):
        tube(lambda v: yoke(0.973 - i * 0.054, v), 0.004, torso, thread, 41, 6)
    w = group(f"Epaulet.{s}")

    def epaulet(v):
        return a + V(
            (
                s * (0.119 + 0.049 * sin(pi * v)),
                0.287 * (v - 0.5),
                0.053 - 0.033 * (v - 0.5) ** 2,
            )
        )

    tube(epaulet, 0.014, w, thread, 31, 9)
    for i in range(16 if s < 0 else 7):
        v = (i + 0.5) / (16 if s < 0 else 7)
        p = epaulet(v)
        q = p + V(
            (
                s * (0.059 + 0.031 * sin(v * 13)),
                0.021 * cos(v * 19),
                -0.097 - 0.065 * rand(0, 1),
            )
        )
        arc([p, p.lerp(q, 0.56) + X * 0.014 * s, q], 0.006, w, thread, 11, 6)
        bead(q, 0.007, w, brass)


# The reed motif repeats on the key tags.
def panelpoint(t, v):
    return V(
        (
            0.007 + 0.296 * (v - 0.5),
            -0.256 - 0.142 * t + 0.008 * sin(v * 14),
            1.183 - 0.642 * t + 0.019 * v,
        )
    )


w = group("Hem")
grid(39, 34, lambda t, v: (panelpoint(t, v), w, (v, t)), mantle)
for v in [0.044, 0.956, 0.31, 0.689]:
    tube(lambda t: panelpoint(t, v) + F * 0.005, 0.0032, w, thread, 26)
for v in [0.185, 0.498, 0.804]:
    for j in range(7):
        for s in sides:
            t = 0.941 - j * 0.084
            arc(
                [
                    panelpoint(t, v) + F * 0.006,
                    panelpoint(t - 0.024, v + s * 0.073) + F * 0.008,
                    panelpoint(t - 0.061, v + s * 0.11) + F * 0.008,
                ],
                lambda t: 0.006 * sin(pi * t) ** 0.44,
                w,
                thread,
                9,
                5,
            )
for t in [0.971, 0.933]:
    tube(lambda v: panelpoint(t, v) + F * 0.005, 0.005, w, thread, 22)
for i in range(5):

    def cowl(v):
        a = v * tau
        return V(
            (
                (0.168 - 0.007 * i) * sin(a),
                -0.032 - (0.209 - 0.018 * i) * cos(a),
                1.623 + 0.031 * i - 0.071 * cos(a) + 0.022 * sin(a * 3 + i),
            )
        )

    tube(cowl, 0.027, torso, mantle if i % 2 else hide, 48, 11)
for i in range(4):
    arc(
        [
            V((0.198, -0.134, 1.699)),
            V((0.042, -0.221, 1.457)),
            V((-0.116, -0.21, 1.291)),
            purse,
        ],
        0.034 - 0.003 * i,
        torso,
        hide if i < 3 else welt,
        31,
    )
ring(
    V((0.087, -0.246, 1.515)),
    0.046 * X + 0.031 * Z,
    Z * 0.043 - X * 0.027,
    0.007,
    torso,
    brass,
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
            143 + 9 * sin(tau * v),
            295 + 148 * u,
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
        t = 0.804 + j * 0.044
        tube(
            lambda v: sleeve(t + 0.011 * sin(21 * v + j), v), 0.014, sw(t), hide, 33, 7
        )
    for j in range(6):
        t = 0.624 + 0.058 * j
        a, b = leg(t, 0.382), leg(t + 0.054, 0.607)
        arc([a, a.lerp(b, 0.5) + F * 0.051, b], 0.003, lw(t), welt)
        a, b = leg(t, 0.607), leg(t + 0.054, 0.382)
        arc([a, a.lerp(b, 0.5) + F * 0.051, b], 0.003, lw(t), welt)
    oval(h, 0.038 * X, 0.039 * Y, 0.044 * Z, skin, w, 18, 11)
    if s in sides:
        oval(h - 0.058 * Z, 0.033 * X, 0.049 * Y, 0.073 * Z, skin, w, 21, 13)
        for j in range(4):
            q = h + Y * (j - 1.5) * 0.021
            a = q - 0.097 * Z + X * 0.013 * s
            b = q - (0.161 - 0.011 * j) * Z - X * s * (0.003 + 0.011 * j)
            c = b - (0.039 - 0.006 * j) * Z - X * s * (0.014 + 0.006 * j)
            arc([q - 0.044 * Z, a, b, c], lambda t: 0.0129 - 0.004 * t, w, skin, 17, 8)
            bead(a, 0.0121, w, skin)
            oval(
                c + 0.007 * s * X + 0.009 * Z,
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
                h + 0.009 * s * X - 0.062 * Y - 0.062 * Z,
                h - 0.021 * s * X - 0.059 * Y - 0.126 * Z,
            ],
            lambda t: 0.022 - 0.01 * t,
            w,
            skin,
            17,
            9,
        )

# Hollow hood. Join outer folds and lining at the rim only. The
# shadow cavity extends 196 mm behind its bronze-bound lower edge.
w = group("Hood")
shadow = finish("Doorless cell", (0.069, 0.044, 0.026))


def shape(t, v, inside=False):
    a = v * tau
    u = sin(pi * 0.5 * t) ** 0.78
    r = (0.127 + 0.008 * sin(9 * a + 4 * t) - 0.009 * inside) * u
    return hood + V(
        (
            r * sin(a),
            -0.027
            - (0.229 - 0.112 * cos(a)) * t
            + 0.011 * cos(7 * a) * t
            + 0.012 * inside,
            -0.336 - (0.183 - 0.009 * inside) * u * cos(a) + 0.029 * sin(5 * a) * t**3,
        )
    )


for j, m in enumerate([serge, shadow]):
    grid(36, 57, lambda t, v: (shape(t, v, j), w, (v, t)), m, j == 1)
grid(3, 57, lambda t, v: (shape(1, v, 0).lerp(shape(1, v, 1), t), w, (v, t)), papyrus)
for t in [1, 0.95, 0.883]:
    tube(lambda v: shape(t, v), 0.008, w, pale if t == 1 else thread, 61, 7)
for j in range(7):
    p = hood + V((0, -0.021 * j, -0.026 * j))
    ring(p, 0.019 * Z, (X if j % 2 else Y) * 0.013, 0.004, w, brass)
for s in sides:
    arc(
        [hood, hood + V((s * 0.031, -0.119, -0.147)), shape(0.648, 0.5 + 0.104 * s)],
        0.012,
        w,
        thread,
    )
    p = hood + V((s * 0.066, -0.146, -0.539))
    arc([shape(1, 0.089 * s), p], 0.008, w, thread)
    for j in range(13):
        d = X * cos(tau * j / 13) + Y * sin(tau * j / 13)
        arc(
            [p, p + 0.009 * d - 0.033 * Z, p + 0.023 * d - Z * rand(0.121, 0.176)],
            0.0032,
            group(f"Tassel.{s}"),
            thread,
            13,
            5,
        )
# Four independent tablets. Leave light between the links.
for i in range(4):
    p = V((-0.217 + 0.093 * i, -0.172 - 0.024 * i, 1.181 + 0.019 * i))
    w = group(f"Cell.{i}")
    for j in range(9):
        q = p - 0.015 * Z * j - F * (-0.019 - 0.002 * i) * j
        ring(
            q,
            Z * 0.022 - 0.019 * Y,
            (X if j % 2 else Z + Y) * 0.013,
            0.0038,
            w,
            brass,
            11,
            5,
        )
    for side in sides:

        def card(t, v):
            return q + V(
                (
                    (v - 0.5) * 0.062 - 0.023 * t,
                    side * 0.013 - 0.027 * t,
                    -(0.261 - 0.042 * (i % 2)) * t,
                )
            )

        grid(3, 7, lambda t, v: (card(t, v), w, (v, t)), papyrus, side > 0)
        for t in [0, 1]:
            arc([card(t, 0), card(t, 1)], 0.006, w, brass)
            arc([card(0, t), card(1, t)], 0.006, w, brass)
            grid(
                3,
                9,
                lambda u, v: (
                    (card(t, v) if side < 0 else card(v, t)) - Y * side * 0.026 * u,
                    w,
                    (u, v),
                ),
                hide,
            )
        for j in range(7):
            for s in sides:
                t = 0.904 - 0.109 * j
                arc(
                    [
                        card(t, 0.5) + side * Y * 0.004,
                        card(t - 0.059, 0.5 + 0.269 * s) + side * Y * 0.004,
                        card(t - 0.114, 0.5 + 0.267 * s) + side * Y * 0.004,
                    ],
                    0.003,
                    w,
                    thread,
                    7,
                    4,
                )
w = group("Purse")
oval(purse - 0.139 * Z, X * 0.076, Y * 0.097, Z * 0.136, hide, w, 21, 13)
oval(purse - 0.101 * Z + F * 0.046, X * 0.089, Y * 0.078, Z * 0.081, leather, w, 21, 13)
ring(purse - 0.124 * Z + F * 0.124, X * 0.023, Z * 0.026, 0.005, w, brass)

mesh.finish("The empty hood")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(4, 19, 22, 40)
    focus = cue(16, 33, 36, 49)
    cast = cue(36, 50, 50.01, 71)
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
            - 0.079 * cast
            - 0.071 * hit
            - 0.108 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        dest = h + step * 0.201 * cos(phase) * F + 0.084 * swing**2 * Z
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
        + -0.484 * gather
        + 0.621 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.207 * cast
        + 0.051 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.054
            + 0.092 * breath
            - 0.237 * gather
            - 0.413 * cast
            - 0.323 * hit
            + 0.654 * examine
            - 0.811 * exchange,
        )
        @ Q(
            X,
            -0.093
            + 0.027 * sin(2 * p)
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
        # Hear the cell tags ring. Sweep the left shoulder back while
        # the hood opens forward and the right hand reaches for a visitor.
        if s < 0:
            target = h + V(
                (
                    -0.014 * sin(p)
                    + 0.076 * gather
                    + 0.214 * focus
                    - 0.117 * hit
                    + 0.341 * examine
                    - 0.274 * exchange
                    + 0.163 * bow,
                    0.127 * step * cos(p)
                    - 0.114 * gather
                    - 0.121 * focus
                    - 0.219 * settle
                    - 0.234 * hit
                    - 0.196 * examine
                    - 0.134 * exchange
                    - 0.219 * bow,
                    0.026 * cos(p)
                    + 0.054 * step
                    + 0.341 * gather
                    + 0.366 * focus
                    + 0.317 * settle
                    + 0.311 * hit
                    + 0.577 * examine
                    + 0.171 * exchange
                    + 0.154 * bow,
                )
            )
            target = target.lerp(V((-0.099, -0.861, 1.407)), cast)
            rotation = (
                Q(
                    Z,
                    0.066 * breath
                    + 0.411 * gather
                    - 0.118 * cast
                    - 0.241 * hit
                    + 0.312 * examine,
                )
                @ Q(
                    X,
                    0.034 * sin(phase)
                    - 1.601 * gather
                    - 1.158 * focus
                    - 1.637 * cast
                    - 1.247 * settle
                    - 1.141 * hit
                    - 1.631 * examine
                    - 0.351 * exchange
                    + 0.211 * bow,
                )
                @ Q(
                    Y,
                    0.029 * cos(p)
                    - 0.361 * gather
                    - 0.813 * focus
                    + 0.284 * hit
                    - 0.983 * examine
                    - 0.077 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.019 * breath
                    - 0.301 * gather
                    + 0.181 * focus
                    + 0.111 * cast
                    + 0.131 * hit
                    - 0.137 * examine
                    - 0.083 * exchange
                    + 0.024 * bow,
                    -0.139 * step * cos(p)
                    - 0.296 * gather
                    - 0.139 * focus
                    + 0.371 * cast
                    - 0.109 * settle
                    - 0.184 * hit
                    - 0.213 * examine
                    - 0.116 * exchange
                    - 0.117 * bow,
                    0.026 * sin(p)
                    + 0.037 * step
                    + 0.559 * gather
                    + 0.127 * focus
                    + 0.273 * cast
                    + 0.161 * settle
                    + 0.179 * hit
                    + 0.174 * examine
                    + 0.181 * exchange
                    + 0.073 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.041 * sin(p)
                    - 0.246 * gather
                    + 0.147 * focus
                    + 0.231 * cast
                    + 0.397 * hit
                    - 0.534 * examine
                    + 0.164 * exchange,
                )
                @ Q(
                    X,
                    0.047 * sin(p)
                    - 1.913 * gather
                    - 0.218 * focus
                    + 0.581 * cast
                    - 0.612 * settle
                    - 0.108 * hit
                    - 0.691 * examine
                    - 0.773 * exchange
                    + 0.269 * bow,
                )
                @ Q(
                    Y,
                    0.019
                    + 0.046 * cos(p)
                    + 0.719 * gather
                    + 0.197 * focus
                    - 0.117 * cast
                    + 0.196 * hit
                    - 0.112 * exchange,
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
    key(
        "Hood",
        Q(
            Y,
            -0.087
            - 0.042 * breath
            - 0.039 * step
            - 0.168 * focus
            - 0.109 * cast
            - 0.093 * hit,
        )
        @ Q(
            X,
            -0.063
            + 0.032 * breath
            - 0.047 * step * cos(p)
            - 0.101 * gather
            - 0.286 * cast
            - 0.23 * hit
            - 0.113 * kneel,
        ),
    )
    for s in sides:
        phase = p + 0.723 * s
        key(
            f"Tassel.{s}",
            Q(
                X,
                0.186 * sin(phase)
                + 0.116 * step
                + 0.229 * gather
                - 0.346 * cast
                + 0.289 * hit
                + 0.243 * exchange
                - 0.113 * bow,
            ),
        )
        key(
            f"Epaulet.{s}",
            Q(
                X,
                0.051 * sin(phase)
                + 0.103 * step
                + 0.121 * gather
                - 0.133 * cast
                + 0.121 * settle
                + 0.157 * hit
                - 0.091 * exchange
                - 0.231 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.067
                    + 0.052 * cos(phase)
                    + 0.106 * focus
                    + 0.143 * cast
                    + 0.071 * hit
                    + 0.067 * examine
                ),
            ),
        )
    for i in range(4):
        key(
            f"Cell.{i}",
            Q(
                X,
                -0.079
                + 0.046 * sin(p + i * 0.524)
                - 0.068 * step * cos(p)
                - 0.114 * gather
                - 0.177 * cast
                - 0.189 * hit
                - 0.197 * kneel,
            )
            @ Q(
                Y,
                -0.029 * i - 0.033 * sin(p) - 0.078 * step - 0.096 * cast - 0.071 * hit,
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


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
