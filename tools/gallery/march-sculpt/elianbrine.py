"""Elian Brine • Mirror-Husband. Blender 4.3 -- model.glb."""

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
    "Elian Brine", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(51677)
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
    elbow = V((s * 0.367, 0.018, 1.319))
    wrist = V((s * 0.409, -0.197, 1.034)) if s < 0 else V((0.471, -0.331, 1.336))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[1][2] + V((0.049, -0.069, -0.021))
joint("Staff", grip, grip + 0.256 * Z, "Hand.1")
neck = grip + Z * 0.311
joint("Wreath", neck, neck + Z * 0.461, "Staff")
for s in sides:
    eyelet = neck + s * 0.129 * X + 0.377 * Z
    joint(f"Tie.{s}", eyelet, eyelet - Z * 0.284, "Wreath")
    knot = neck + X * s * 0.027
    joint(f"Bow.{s}", knot, knot - Z * 0.66, "Staff")
purse = V((-0.211, -0.168, 1.217))
joint("Purse", purse, purse - Z * 0.179, "Root")
seal = V((-0.063, -0.243, 1.184))
joint("Thurible", seal, seal - 0.285 * Z, "Root")
stock = V((-0.086, -0.123, 1.861))
joint("Plait", stock, stock - 0.229 * Z, "Head")
joint("Train", V((0, 0.157, 1.671)), V((0, 0.436, 0.891)), "Chest")
for s in sides:
    shoulder = arms[s][0]
    joint(f"Ruffle.{s}", shoulder, shoulder + 0.219 * s * X - Z * 0.226, f"Arm.{s}")
    p = V((s * 0.231, 0.161, 1.396))
    joint(f"Robe.{s}", p, p + V((s * 0.226, 0.186, -0.741)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Winding shrouds",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-elian_brine_mirror_husband.webp",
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
    return (x / 665, 1 - y / 1000)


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
mm = 0.000491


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
    (-268, 75, -102, 87),
    (-243, 113, -60, 134),
    (-205, 143, -35, 166),
    (-159, 154, -11, 185),
    (-115, 159, -6, 198),
    (-78, 168, -2, 199),
    (-41, 173, -1, 207),
    (0, 176, 7, 203),
    (65, 183, 11, 211),
    (114, 178, 17, 207),
    (164, 165, 23, 187),
    (211, 139, 26, 161),
    (251, 105, 26, 123),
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
    side = x / 176
    x = abs(x)
    nose = (
        42 * g(x, z - 17, 25, 69)
        + 56 * g(x, z + 54, 27, 56)
        + 45 * g(x, z + 82, 28, 23)
        + 33 * g(x - 31, z + 92, 21, 16)
    )
    brow = (
        29 * g(x - 69, z - 42 + 4 * side, 62, 23)
        - 19 * g(x - 77, z, 49, 32)
        + 16 * g(x - 81, z + 5, 28, 16)
    )
    cheek = (
        26 * g(x - 106, z + 41, 57, 42)
        - 11 * g(x - 117, z + 127, 37, 44)
        + 9 * g(x - 98, z + 27, 51, 9)
    )
    lips = (
        28 * g(x, z + 141, 74, 57)
        + 9 * g(x - 17, z + 131, 23, 11)
        + 19 * g(x, z + 161, 51, 12)
    )
    chin = (
        26 * g(x, z + 233, 67, 39)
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
    p = np.full(x.shape + (3,), (0.671, 0.508, 0.402))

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
        (0.079, 0.061, 0.051),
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
    glaze(x, z + 252, 161, 87, (0.172, 0.149, 0.127), 0.84)
    glaze(u - 137, z + 175, 37, 124, (0.196, 0.152, 0.121), 0.69)
    glaze(x, z + 127 + 0.0039 * x * x, 79, 14, (0.175, 0.133, 0.111), 0.81)
    dawn = 0.81 / (
        1
        + np.exp(
            (x + 22 + 0.049 * z + 6 * np.sin(z * 0.071) + 3 * np.cos(z * 0.129)) / 8
        )
    )
    p *= 1 - dawn[:, :, None] * np.asarray((0.764, 0.807, 0.712))
    glaze(x + 109, z + 47, 41, 39, (0.223, 0.119, 0.114), 0.64)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Salt dawn", p, 0.613)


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
        z = 36 + 5 * s + 15 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(111 * u - 55, -143 - 0.0017 * (111 * u - 55) ** 2, 1.52),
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

# Fragmented dawn stipple on one cheek. Keep both irises uncovered.
salt = finish("Salt grey", (0.104, 0.085, 0.073))
for s in sides:
    for i in range(327):
        x = rand(0, 152)
        z = rand(-257, -49)
        if (z > -193 + 0.0023 * x * x and abs(z + 121 + 0.0027 * x * x) > 14) or (
            x > 74 and abs(z + 121 + 0.0027 * x * x) <= 14 and z > -168
        ):
            continue
        if z < -249 and x > 73 or x > 121 and z < -229:
            continue
        p = facepos(x * s, z, rand(0.1, 1.9))
        arc(
            [
                p,
                p + X * 0.002 * s - Z * 0.004,
                p + X * s * 0.001 - Z * rand(0.006, 0.015) + F * 0.003,
            ],
            lambda t: rand(0.0009, 0.0018) * (1 - t),
            H,
            hair if i % 6 else salt,
            5,
            4,
        )
    for i in range(38):
        x = i * 1.69
        p = facepos(x * s, -111 - 0.0034 * x * x, 2)
        arc(
            [
                p,
                p + X * s * 0.003 + F * 0.002 - Z * 0.006,
                p + X * s * 0.009 + F * 0.002 - Z * rand(0.009, 0.015),
            ],
            lambda t: 0.0019 * (1 - t),
            H,
            sable if i % 3 else hair,
            7,
            5,
        )
for i in range(87):
    a = tau * i / 87
    d = V((sin(a), -cos(a), 0))
    u = V((cos(a), sin(a), 0))
    length = 0.132 + 0.042 * sin(a * 3) + 0.139 * (1 - cos(a)) * 0.5
    length = max(0.081, length) if cos(a) < 0.789 else 0.091
    q = head + Z * 0.132 + Y * 0.018 + d * 0.039
    r = head + Z * 0.091 + Y * 0.013 + d * 0.114
    b = head + Y * 0.028 + Z * (0.151 - length) + d * 0.133

    def wave(t):
        return (
            path([q, r, b], t)
            + u * (0.018 * sin(t * 13 + i * 0.312) - 0.042 * cos(a) * sin(pi * t))
            + 0.013 * d * sin(t * 16 + i * 0.291)
            + 0.012 * Z * sin(i * 0.613 + 11 * t)
        )

    tube(wave, lambda t: 0.024 * sin(pi * t) ** 0.52, H, hair, 25, 7)
    for j in range(3):
        tube(
            lambda t: wave(t)
            + 0.018 * d
            + 0.009 * u * cos(t * 17 + j)
            + 0.009 * Z * sin(t * 15 + j),
            lambda t: 0.0031 * sin(pi * t) ** 0.41,
            H,
            [sable, hair, salt if i % 7 == 0 else hair][j],
            24,
            5,
        )
# The dark curl follows his cheek instead of crossing his iris.
for i in range(16):

    def curl(t):
        return (
            path(
                [
                    pt(59, -41, 241),
                    pt(-11, -214, 191),
                    pt(-89, -226, 127),
                    pt(-161, -129, 66),
                    pt(-167, -91, -67),
                ],
                t,
            )
            + X * 0.017 * sin(t * 17 + i * 0.31)
            + Z * 0.011 * cos(t * 17 + i * 0.29)
            + F * 0.014 * sin(t * 21 + i * 0.477)
        )

    tube(
        curl, lambda t: 0.009 * sin(pi * t) ** 0.59, H, hair if i % 3 else sable, 37, 7
    )
oval(head + Y * 0.027 + Z * 0.062, 0.089 * X, 0.093 * Y, 0.081 * Z, hair, H, 23, 14)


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
    "Salt-scoured shawl", np.array((0.687, 0.644, 0.57)) + (weave + nap)[:, :, None]
)
mantle = pigment(
    "Leeward veil", np.array((0.412, 0.381, 0.371)) + (weave + nap)[:, :, None]
)
papyrus = pigment(
    "Ash wraps",
    np.array((0.751, 0.627, 0.481))
    + (weave + 0.031 * np.sin(x * 0.031 + np.sin(y * 0.047) * 0.573))[:, :, None],
)
pale = finish("White linen", (0.532, 0.419, 0.291))
hide = finish("Satchel skin", (0.052, 0.031, 0.024))
thread = finish("Old braid", (0.282, 0.197, 0.123), 0.282, 0.519)
sealwax = finish("Bloodstone", (0.174, 0.036, 0.034), 0.089, 0.471)
# The old pilgrimage road appears on a gold embroidered apron.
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

    # Narrow the wrap below the elbow on his staff side.
    def veil(t, v):
        a = (1.27 + 0.372 * s + 0.241 * t) * (1 - v) + pi * v
        r = (
            0.167
            + 0.307 * t**0.728
            + 0.041 * sin(pi * t)
            + 0.019 * sin(21 * v + 2.54 * t)
        )
        length = (
            1.183
            + 0.079 * cos(v * 8)
            - 0.197 * s * (1 - v)
            + (0.052 * sin(37 * v) + 0.027 * cos(v * 91)) * t**13
        )
        return V((s * r * sin(a), 0.036 - (r - 0.031) * cos(a), 1.729 - length * t))

    grid(48, 99, lambda t, v: (veil(t, v), bind(t, v), (v, t * 1.981)), mantle, s < 0)
    floss_fringe(lambda v: veil(1, v), lambda v: bind(1, v), 56)
    for i in range(3):

        def pelisse(t, v):
            a = s * (0.133 + 0.091 * t + 0.227 * i + v * (1.691 + 0.387 * t))
            r = 0.233 + 0.039 * i + 0.116 * t + 0.022 * cos(v * 23 + 3 * t)
            h = (
                0.539
                + 0.132 * i
                + 0.057 * s
                + 0.133 * cos(4 * v + 2.56 * i)
                + t**9 * (0.017 * sin(94 * v) + 0.011 * cos(121 * v))
            )
            return V((sin(a) * r, -0.018 - (r - 0.025) * cos(a), 1.198 - h * t))

        def split(t):
            return mix("Root", f"Tail.{s}", ease((t - 0.043) / 0.516))

        grid(
            32,
            71,
            lambda t, v: (pelisse(t, v), split(t), (v, t)),
            serge if i == 1 else mantle,
            s > 0,
        )
        tube(lambda t: pelisse(t, 0.016), 0.004, split, thread, 27, 5)
        floss_fringe(lambda v: pelisse(1, v), lambda v: split(1), 44)
    for i in range(3 if s < 0 else 1):

        def mantle_fold(t, v):
            p = path(
                [
                    V((0.081 * s, -0.111, 1.776)),
                    V((0.299 * s, -0.121, 1.676)),
                    V((0.346 * s, 0.061, 1.673)),
                    V((0.129 * s, 0.217, 1.672)),
                    V((0, 0.211, 1.693)),
                ],
                v,
            )
            q = path(
                [
                    V((s * (0.211 + 0.104 * i), -0.224, 1.614 - 0.164 * i)),
                    V((s * (0.409 + 0.039 * i), -0.132, 1.488 - 0.172 * i)),
                    V((s * (0.461 + 0.039 * i), 0.186, 1.477 - 0.196 * i)),
                    V((s * 0.217, 0.321, 1.436 - 0.216 * i)),
                    V((0, 0.307, 1.528 - 0.167 * i)),
                ],
                v,
            )
            return p.lerp(q, t) + V(
                (
                    0.028 * s * sin(t * pi),
                    -0.021 * cos(v * 19) * sin(t * pi),
                    0.029 * sin(9 * v + 2 * t + i) + 0.022 * t**11 * sin(83 * v),
                )
            )

        def lay(t, v):
            return mix(
                "Chest", f"Ruffle.{s}", ease((0.733 - v) / 0.431) * ease(t / 0.653)
            )

        grid(
            22,
            77,
            lambda t, v: (mantle_fold(t, v), lay(t, v), (v, t)),
            mantle if i else serge,
            s < 0,
        )
        floss_fringe(lambda v: mantle_fold(1, v), lambda v: lay(1, v), 43)
# Wound collar catches the braid just behind his ear.
for j in range(7):

    def scarf(t, v):
        a = tau * v
        r = 0.227 - 0.015 * j + 0.016 * t + 0.011 * cos(a * 5 + j)
        return V(
            (
                (r + 0.065 - 0.007 * j) * sin(a),
                -0.032 - r * cos(a),
                1.549
                + 0.033 * j
                + 0.049 * t
                - 0.073 * cos(a)
                + 0.027 * sin(a + 0.78 * j),
            )
        )

    grid(11, 71, lambda t, v: (scarf(t, v), torso, (v, t)), serge if j % 3 else papyrus)
    tube(lambda v: scarf(0.936, v), 0.0081, torso, pale, 61, 6)
for i in range(4):

    def braid(t):
        return path(
            [
                stock + 0.061 * Z,
                stock,
                stock + F * 0.089 - Z * 0.174,
                stock + F * 0.147 + 0.043 * X - Z * 0.416,
            ],
            t,
        ) + 0.013 * (cos(t * 46 + i * 1.57) * X + sin(t * 46 + i * 1.57) * Y)

    tube(
        braid,
        lambda t: 0.011 * (1 - t**9),
        group("Plait"),
        hair if i != 1 else salt,
        57,
        6,
    )
for t in [0.403, 0.777, 0.91]:
    ring(braid(t), X * 0.027, Y * 0.026, 0.005, group("Plait"), brass)


def apron(t, v):
    return V(
        (
            (v - 0.5) * 0.137 + 0.031,
            -0.231 - 0.132 * t + 0.006 * sin(v * 16),
            1.177 - 0.642 * t + 0.057 * abs(v - 0.5) * t,
        )
    )


for s in sides:
    w = group("Hem")
    grid(53, 24, lambda t, v: (apron(t, v), w, (v, t)), serge) if s > 0 else None
    tube(lambda t: apron(t, 0.5 + 0.457 * s) + F * 0.004, 0.004, w, thread, 44)
    for i in range(5):

        def filigree(t):
            return (
                apron(
                    0.061 + i * 0.178 + 0.147 * t,
                    0.5 + s * (0.289 * sin(pi * t) + 0.044 * sin(11 * t)),
                )
                + F * 0.007
            )

        tube(filigree, 0.0041, w, brass, 25)
        bead(filigree(0.558), 0.008, w, thread)
floss_fringe(lambda t: apron(1, t), lambda t: group("Hem"), 31)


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
        t = 0.804 + j * 0.044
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
        oval(
            h + V((0.016, -0.029, -0.021)),
            0.044 * X,
            0.049 * Y,
            0.061 * Z,
            skin,
            w,
            19,
            11,
        )
        for j in range(4):
            p = grip + Z * (1.5 - j) * 0.025
            q = p + V((0.049, 0.017, 0.001))
            r = p + V((0.027, -0.031, 0.003))
            t = p + V((-0.021, -0.031, 0.003))
            arc(
                [h + 0.025 * (1.5 - j) * Z, p + 0.036 * Y, q, r, t],
                lambda t: 0.0137 - 0.0034 * t,
                w,
                skin,
                16,
                8,
            )
            bead(q, 0.013, w, skin)
            oval(
                t + F * 0.009 + 0.006 * X,
                0.008 * X,
                0.002 * Y,
                0.007 * Z,
                blush,
                w,
                9,
                6,
            )
        arc(
            [
                h + 0.022 * Z,
                grip + V((-0.044, -0.017, 0.062)),
                grip + V((-0.022, -0.049, 0.044)),
                grip + V((0.011, -0.046, 0.027)),
            ],
            lambda t: 0.021 - 0.009 * t,
            w,
            skin,
            21,
            9,
        )
        oval(
            grip + V((0.006, -0.059, 0.032)),
            0.011 * X,
            0.003 * Y,
            0.007 * Z,
            blush,
            w,
            11,
            7,
        )

# The shutter key hangs on the pilgrim's satchel. The mirror is open
# all the way through, with paired reliefs on both sides of the rim.
keymetal = finish("Pitted brass", (0.331, 0.224, 0.117), 0.66, 0.349)
blue = finish("Open sea", (0.023, 0.038, 0.058), 0.487, 0.37)
for j in range(3):
    arc(
        [
            V((0.159, -0.234 + j * 0.009, 1.621)),
            V((0.041, -0.236, 1.443)),
            V((-0.135, -0.218, 1.244)),
            purse,
        ],
        0.028 - 0.003 * j,
        torso,
        hide if j < 2 else welt,
        26,
    )
w = group("Purse")
oval(purse - 0.148 * Z, X * 0.102, Y * 0.061, Z * 0.144, hide, w, 21, 13)
oval(purse - 0.102 * Z + F * 0.036, X * 0.109, Y * 0.041, Z * 0.083, leather, w, 21, 13)
ring(purse - 0.136 * Z + F * 0.074, X * 0.029, Z * 0.037, 0.005, w, keymetal)
p = purse - 0.169 * Z + F * 0.078
arc([p, p - Z * 0.122], 0.007, w, keymetal)
for i in range(3):
    arc(
        [p - Z * (0.091 + i * 0.014), p - Z * (0.091 + i * 0.014) - X * 0.023],
        0.005,
        w,
        keymetal,
    )
w = group("Thurible")
for j in range(12):
    p = seal + F * (0.033 + 0.006 * j) - Z * j * 0.017
    ring(p, (X if j % 2 else Y) * 0.011, Z * 0.017, 0.003, w, keymetal, 11, 5)
c = seal + F * 0.109 - Z * 0.244
oval(c, X * 0.062, Y * 0.062, Z * 0.071, keymetal, w, 27, 13)
for i in range(3):
    ring(
        c + Z * (i - 1) * 0.046,
        X * (0.051 + 0.017 * (i == 1)),
        Y * (0.051 + 0.017 * (i == 1)),
        0.005,
        w,
        brass,
    )
for i in range(22):
    a = tau * i / 11
    p = c + 0.058 * (X * cos(a) + Y * sin(a)) + Z * (0.021 if i < 11 else -0.021)
    bead(p, 0.009, w, blue)
arc(
    [c - 0.071 * Z, c - 0.101 * Z, c - 0.151 * Z],
    lambda t: 0.009 + 0.013 * t,
    w,
    thread,
)
w = group("Staff")
low = grip - Z * 1.057
arc([low, grip, neck], lambda t: 0.017 + 0.006 * t, w, wood, 59, 11)
for i in [0.041, 0.097, 0.629, 0.911, 1.159, 1.312, 1.337]:
    ring(low + Z * i, 0.025 * X, 0.025 * Y, 0.006, w, keymetal)
for i in range(7):

    def twine(t):
        a = tau * 3 * t
        return (
            low
            + Z * (0.431 + 0.413 * (i > 3) + 0.029 * (i % 4) + 0.091 * t)
            + 0.019 * (X * sin(a) + Y * cos(a))
        )

    tube(twine, 0.009, w, pale, 35, 6)
arc(
    [low - 0.061 * Z, low, low + 0.043 * Z],
    lambda t: 0.004 + 0.019 * sin(t * 2.193),
    w,
    keymetal,
    17,
    11,
)
w = group("Wreath")
c = neck + 0.213 * Z


def loop(t, r=0):
    a = tau * t
    return c + (0.167 + r) * X * sin(a) - (0.207 + r) * Z * cos(a)


for r, m, k in [
    (0, blue, 0.021),
    (-0.021, keymetal, 0.006),
    (0.023, keymetal, 0.004),
    (-0.037, brass, 0.003),
]:
    tube(lambda t: loop(t, r), k, w, m, 74, 9)
for s in sides:
    for i in range(33):
        t = i / 33
        p = loop(t) + Y * s * 0.019
        d = (loop(t + 0.011) - loop(t - 0.011)).normalized()
        r = (p - c).normalized()
        arc(
            [
                p - 0.016 * d,
                p - 0.011 * d - 0.017 * r,
                p + 0.012 * d - 0.011 * r,
                p + 0.016 * d,
            ],
            0.0029,
            w,
            thread,
            10,
            5,
        )
        bead(p, 0.0048, w, keymetal)
    for i in range(8):
        t = i / 8
        p = loop(t, 0.013) + Y * s * 0.007
        d = (loop(t + 0.011) - loop(t - 0.011)).normalized()
        r = (p - c).normalized()
        for j in range(-2, 3):
            q = p + r * (0.044 - 0.009 * abs(j)) + d * j * 0.018
            arc(
                [p, p + r * 0.024 + d * j * 0.004, q],
                lambda t: 0.009 * (1 - 0.846 * t),
                w,
                keymetal,
                13,
                6,
            )
        bead(p + s * 0.019 * Y, 0.012, w, pearl)
for s in sides:
    p = neck + X * s * 0.027
    w = group("Bow." + str(s))
    ring(
        p + X * s * 0.041 + F * 0.031, X * 0.048 - Z * 0.027, Z * 0.026, 0.016, w, serge
    )

    def bow(t, v):
        return path(
            [
                p,
                p + V((s * 0.078, -0.014, -0.122)),
                p + V((s * 0.113, -0.018, -0.421)),
                p + V((s * 0.176, -0.032, -0.671 - 0.092 * s)),
            ],
            t,
        ) + V(
            (
                (v - 0.5) * (0.084 - 0.049 * t) + s * 0.031 * sin(t * 17),
                0.053 * sin(7 * t - 0.041 * v) + 0.009 * cos(v * 6 + t),
                -0.073 * v * t**3,
            )
        )

    grid(53, 19, lambda t, v: (bow(t, v), w, (v, t)), serge, s > 0)
    for k in [0.066, 0.934]:
        tube(lambda t: bow(t, k), 0.0027, w, thread, 41, 5)
    floss_fringe(lambda v: bow(1, v), lambda t: w, 9)
    w = group("Tie." + str(s))
    q = neck + s * 0.129 * X + 0.377 * Z
    for j in range(3):

        def ribbon(t, v):
            a = pi * t
            return q + V(
                (
                    s
                    * (0.084 * sin(a * 0.691) + 0.019 * sin(a * 6 + j) + 0.033 * j * t)
                    + (v - 0.5) * (0.049 - 0.036 * t),
                    0.019 * sin(a * 7 + j) + 0.013 * cos(v * 5),
                    -(0.326 + 0.093 * j + 0.047 * s + 0.043 * v) * t,
                )
            )

        grid(
            48, 11, lambda t, v: (ribbon(t, v), w, (v, t)), serge if j != 1 else mantle
        )
        tube(lambda t: ribbon(t, 0.065), 0.00193, w, thread, 41, 5)
        floss_fringe(lambda v: ribbon(1, v), lambda t: w, 6)
bead(neck + 0.049 * F, 0.029, group("Staff"), keymetal)

mesh.finish("The shutter key")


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
            - 0.098 * cast
            - 0.093 * hit
            - 0.139 * kneel,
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
        + 0.471 * gather
        - 0.571 * cast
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
            0.104
            + 0.067 * breath
            - 0.313 * gather
            + 0.411 * cast
            - 0.323 * hit
            + 0.667 * examine
            - 0.478 * exchange,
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
        # Lower the mirror to catch the light. He draws a horizon with
        # his wedding band, twists the wreath outward and raises it again.
        if s < 0:
            target = h + V(
                (
                    -0.019 * sin(p)
                    + 0.228 * gather
                    + 0.161 * focus
                    - 0.229 * cast
                    - 0.082 * hit
                    + 0.354 * examine
                    - 0.093 * exchange
                    + 0.169 * bow,
                    0.147 * step * cos(p)
                    - 0.231 * gather
                    - 0.254 * focus
                    - 0.108 * cast
                    - 0.333 * settle
                    - 0.242 * hit
                    - 0.225 * examine
                    - 0.096 * exchange
                    - 0.217 * bow,
                    0.019 * cos(p)
                    + 0.083 * step
                    + 0.527 * gather
                    + 0.211 * focus
                    + 0.549 * cast
                    + 0.421 * settle
                    + 0.358 * hit
                    + 0.578 * examine
                    + 0.087 * exchange
                    + 0.214 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    -0.036 * breath
                    + 0.369 * gather
                    - 0.198 * cast
                    - 0.242 * hit
                    + 0.774 * examine,
                )
                @ Q(
                    X,
                    0.039 * sin(phase)
                    - 1.731 * gather
                    - 0.364 * focus
                    - 1.704 * cast
                    - 1.293 * settle
                    - 0.876 * hit
                    - 1.164 * examine
                    + 0.216 * bow,
                )
                @ Q(
                    Y,
                    0.027 * cos(p)
                    - 0.891 * gather
                    - 0.414 * focus
                    + 0.512 * hit
                    - 1.041 * examine
                    - 0.096 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.023 * breath
                    - 0.064 * gather
                    + 0.16 * focus
                    + 0.114 * hit
                    - 0.256 * examine
                    + 0.122 * exchange
                    + 0.027 * bow,
                    -0.049 * step * cos(p)
                    - 0.166 * gather
                    - 0.077 * focus
                    - 0.192 * settle
                    - 0.103 * hit
                    - 0.184 * examine
                    + 0.013 * exchange
                    - 0.112 * bow,
                    0.017 * sin(p)
                    + 0.121 * step
                    + 0.129 * gather
                    + 0.139 * focus
                    + 0.183 * settle
                    + 0.041 * hit
                    + 0.156 * examine
                    - 0.112 * exchange
                    + 0.087 * bow,
                )
            )
            target = target.lerp(V((0.182, -0.861, 1.472)), cast)
            rotation = (
                Q(
                    Z,
                    0.041 * sin(p)
                    - 0.436 * gather
                    + 0.151 * focus
                    - 0.241 * cast
                    - 0.38 * hit
                    - 0.947 * examine
                    + 0.207 * exchange,
                )
                @ Q(
                    X,
                    0.041 * sin(p)
                    + 0.171 * gather
                    - 0.523 * focus
                    + 1.196 * cast
                    + 0.529 * settle
                    - 0.208 * hit
                    - 0.219 * examine
                    + 0.332 * bow,
                )
                @ Q(
                    Y,
                    0.083
                    + 0.039 * cos(p)
                    - 0.531 * gather
                    + 0.593 * focus
                    - 0.201 * cast
                    + 0.204 * hit
                    - 0.197 * exchange,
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
        "Staff",
        Q(
            Z,
            0.063 * breath
            + 0.351 * gather
            - 0.294 * focus
            + 0.126 * cast
            + 0.207 * hit,
        ),
    )
    key(
        "Wreath",
        Q(
            Z,
            0.087 * breath
            - 0.361 * gather
            + 0.114 * focus
            + 0.293 * cast
            - 0.239 * hit
            - 0.182 * examine
            + 0.394 * bow,
        ),
    )
    for s in sides:
        phase = p + 0.719 * s
        key(
            f"Tie.{s}",
            Q(
                X,
                0.093 * sin(phase)
                + 0.214 * step
                + 0.167 * gather
                - 0.112 * focus
                - 0.393 * cast
                + 0.421 * settle
                + 0.378 * hit
                - 0.291 * exchange
                - 0.141 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.041 * cos(phase)
                    + 0.264 * focus
                    + 0.437 * cast
                    + 0.311 * hit
                    + 0.209 * examine
                ),
            ),
        )
        key(
            f"Bow.{s}",
            Q(
                X,
                0.064 * cos(phase)
                + 0.146 * step
                + 0.242 * gather
                - 0.346 * cast
                + 0.536 * settle
                + 0.443 * hit
                - 0.207 * exchange,
            )
            @ Q(
                Y,
                -s
                * (
                    0.089 * sin(phase)
                    + 0.154 * gather
                    + 0.318 * cast
                    + 0.163 * hit
                    - 0.086 * examine
                ),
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
        "Thurible",
        Q(
            X,
            -0.216
            + 0.193 * sin(p)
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
    key(
        "Plait",
        Q(
            X,
            0.024
            + 0.076 * breath
            - 0.077 * step
            - 0.116 * gather
            - 0.173 * cast
            + 0.163 * hit
            - 0.237 * bow,
        )
        @ Q(
            Y,
            0.141 * sin(p)
            + 0.136 * focus
            - 0.199 * cast
            + 0.187 * hit
            + 0.116 * examine,
        ),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
