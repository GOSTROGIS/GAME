"""Cera Invi • Probate Advocate. Blender 4.3 -- model.glb."""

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
    "Cera Invi", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(31196)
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
    elbow = V((s * 0.361, 0.024, 1.322))
    wrist = V((s * 0.427, -0.168, 1.029)) if s < 0 else V((0.417, -0.336, 1.358))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
# Three independent folds of the probate screen. The outer two folios
# swing about the inner book's spines without ever changing the grip.
screen = arms[1][2] + V((0.044, -0.069, -0.047))
right = V((0.986, 0, -0.168)).normalized()
up = right.cross(Y)
joint("Screen", screen, screen + up * 0.313, "Hand.1")
for s, n in [(-1, "Office"), (1, "Continuance")]:
    p = screen + right * 0.067 * s
    joint(n, p, p + up * 0.311, "Screen")
purse = V((-0.211, -0.168, 1.251))
joint("Purse", purse, purse - Z * 0.179, "Root")
seal = purse + V((-0.042, -0.083, -0.173))
joint("Seal", seal, seal - 0.163 * Z, "Purse")
stock = V((0, -0.197, 1.687))
joint("Stock", stock, stock - 0.229 * Z, "Chest")
joint("Train", V((0, 0.157, 1.671)), V((0, 0.436, 0.891)), "Chest")
for s in sides:
    shoulder = arms[s][0]
    joint(f"Ruffle.{s}", shoulder, shoulder + 0.219 * s * X - Z * 0.226, f"Arm.{s}")
    p = V((s * 0.231, 0.161, 1.396))
    joint(f"Robe.{s}", p, p + V((s * 0.226, 0.186, -0.741)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Charcoal serge",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-cera_invi_probate_advocate.webp",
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
    return (x / 651, 1 - y / 1000)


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
    (-281, 1, -141, 0.5),
    (-267, 62, -101, 83),
    (-241, 94, -60, 129),
    (-203, 121, -32, 166),
    (-154, 134, -11, 184),
    (-119, 148, -6, 195),
    (-75, 166, -2, 199),
    (-41, 172, -1, 207),
    (0, 173, 7, 203),
    (65, 181, 11, 211),
    (114, 175, 17, 207),
    (164, 162, 23, 188),
    (211, 139, 26, 171),
    (251, 105, 26, 132),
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
    side = x / 173
    x = abs(x)
    nose = (
        32 * g(x, z - 17, 23, 66)
        + 53 * g(x, z + 54, 25, 56)
        + 39 * g(x, z + 81, 23, 21)
        + 28 * g(x - 29, z + 86, 19, 15)
    )
    brow = (
        22 * g(x - 72, z - 53 + 6 * side, 56, 21)
        - 16 * g(x - 77, z, 49, 33)
        + 14 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        27 * g(x - 103, z + 47, 54, 37)
        - 7 * g(x - 116, z + 138, 32, 51)
        + 6 * g(x - 98, z + 27, 51, 9)
    )
    lips = (
        24 * g(x, z + 144, 72, 57)
        + 11 * g(x - 17, z + 131, 23, 11)
        + 17 * g(x, z + 162, 43, 12)
    )
    chin = 16 * g(x, z + 232, 57, 39) - 8 * g(x, z + 192, 51, 13)
    return -(nose + brow + cheek + lips + chin) + 5 * side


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
    p = np.full(x.shape + (3,), (0.729, 0.554, 0.459))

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
    return pigment("Old testimony", p, 0.613)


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
        z = 42 - 3 * s + 13 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(96 * u - 48, -143 - 0.0009 * (96 * u - 48) ** 2, 1.52),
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

# The registry stitching takes separate bites into the exposed temple,
# passing below the hairline before returning above the ear.
inkgold = finish("Registry stitch", (0.394, 0.271, 0.137), 0.36, 0.381)
for s in sides:

    def scar(t):
        return facepos(s * (129 + 29 * sin(t * pi * 0.875)), 121 - 174 * t, 2)

    tube(scar, 0.00121, H, fold, 26, 6)
    for i in range(12):
        p = scar((i + 0.43) / 12)
        axis = (X * 0.819 + Y * s * 0.621).normalized()
        arc(
            [p - 0.005 * axis, p + F * 0.003, p + 0.005 * axis + Z * 0.004],
            0.00105,
            H,
            inkgold,
            6,
        )


def cap(t, v):
    a = tau * v
    phi = (0.754 + 0.901 * (1 - cos(a)) - 0.166 * sin(2 * a) + 0.073 * cos(3 * a)) * (
        1 - t
    )
    return head + V(
        (0.113 * sin(phi) * sin(a), 0.019 - 0.132 * sin(phi) * cos(a), 0.155 * cos(phi))
    )


grid(26, 61, lambda t, v: (cap(t, v), H, (t, v)), hair)
for i in range(73):
    a = tau * (0.181 + 0.638 * i / 72)
    d = V((sin(a), -cos(a), 0))
    u = V((cos(a), sin(a), 0))
    p = head + Z * 0.134 + Y * 0.017 + d * 0.039
    q = head + Z * 0.068 + Y * 0.033 + d * 0.113
    r = head - Z * 0.021 + Y * 0.052 + d * 0.124
    b = head + Y * 0.071 + d * 0.092 - Z * rand(0.111, 0.148)

    def wave(t):
        return (
            path([p, q, r, b], t)
            + u * 0.014 * sin(t * 16 + i * 0.162)
            + 0.017 * d * sin(t * 11 + i * 0.277)
        )

    tube(wave, lambda t: 0.017 * sin(pi * t) ** 0.41, H, hair, 28, 7)
    for j in range(3):
        tube(
            lambda t: wave(t)
            + d * 0.016
            + u * 0.008 * cos(21 * t + j)
            + Z * 0.004 * sin(14 * t + j),
            lambda t: 0.0031 * (1 - t) ** 0.32,
            H,
            [sable, tar, hair][j],
            26,
            5,
        )
for s in sides:
    for i in range(57):
        t = i / 56
        a = cap(0.238 + 0.631 * t, 0.047)
        b = cap(0.119 + 0.403 * t, s * 0.126) + Z * 0.017
        c = head + V((s * 0.116, -0.044 + 0.057 * t, 0.051 + 0.093 * t))
        d = head + V((s * 0.129, 0.018 + 0.071 * t, -0.007 + 0.087 * t))
        e = head + V((s * 0.083, 0.094 + 0.037 * t, -0.087 + 0.049 * t))
        tube(
            lambda t: path([a, b, c, d, e], t)
            + X * 0.009 * sin(t * 21 + i * 0.663)
            + Z * 0.009 * sin(t * 23 + i * 0.931),
            lambda t: 0.0047 * sin(pi * t) ** 0.316,
            H,
            [hair, sable, hair, tar][i % 4],
            31,
            5,
        )
# Whorl across the part and back of the crown.
for i in range(47):
    v = 0.243 + 0.514 * i / 46

    def curl(t):
        p = cap(0.873 - 0.672 * t, v + 0.013 * sin(13 * t + i * 0.371))
        return p + (p - head).normalized() * (0.006 + 0.004 * sin(t * 19 + i))

    tube(
        curl,
        lambda t: 0.0049 * sin(t * pi) ** 0.37,
        H,
        [tar, hair, hair, sable][i % 4],
        24,
        5,
    )
for s in sides:
    for i in range(24):
        p = cap(0.203 + i * 0.019, 0.029)
        q = cap(0.011 + i * 0.018, s * 0.116) + F * 0.013
        r = head + V((s * 0.096, -0.049 + 0.0023 * i, 0.011 + 0.003 * i))
        e = head + V((s * 0.103, 0.031 + 0.001 * i, -0.081 + 0.004 * i))
        tube(
            lambda t: path([p, q, r, e], t)
            + X * 0.007 * sin(t * 18 + i)
            + Z * 0.006 * cos(t * 13 + i),
            lambda t: 0.00221 * (1 - t) ** 0.44,
            H,
            [tar, hair, sable][i % 3],
            23,
            5,
        )
    for i in range(15):
        p = head + V((s * 0.094, -0.041, 0.054))
        q = head + V((s * 0.091, -0.033, 0.012))
        r = head + V((s * 0.085, -0.047 + 0.003 * i, rand(-0.136, -0.059)))
        tube(
            lambda t: path([p, q, r], t) + X * 0.006 * sin(17 * t + i),
            lambda t: 0.002 * (1 - t),
            H,
            hair,
            17,
            4,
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


# Cut the courtroom robe on the bias. The two long facings stop at
# different heights and leave the bent elbow free of the outer cloth.
y, x = np.mgrid[0:512, 0:512]
weave = (
    0.017 * np.sin(x * 2.151 + y * 0.29)
    + 0.021 * np.cos(y * 2.03)
    + noise.normal(0, 0.016, x.shape)
)
nap = (np.sin(x * 0.173 + y * 0.031) + np.cos(y * 0.021)) * 0.014
serge = pigment(
    "Court mourning", np.array((0.162, 0.148, 0.151)) + (weave + nap)[:, :, None]
)
mantle = pigment(
    "Coal dust", np.array((0.193, 0.179, 0.189)) + (weave + nap)[:, :, None]
)
papyrus = pigment(
    "Marbled ivory",
    np.array((0.751, 0.627, 0.481))
    + (weave + 0.031 * np.sin(x * 0.031 + np.sin(y * 0.047) * 0.573))[:, :, None],
)
pale = finish("White linen", (0.532, 0.419, 0.291))
hide = finish("Spine leather", (0.052, 0.031, 0.024))
thread = finish("Old braid", (0.282, 0.197, 0.123), 0.282, 0.519)
sealwax = finish("Wax impression", (0.174, 0.036, 0.034), 0.089, 0.471)
for i in range(3):

    def belt(v):
        t = tau * v
        return V(
            (
                (0.233 - 0.021 * i) * sin(t),
                -0.033 - (0.199 - 0.016 * i) * cos(t),
                1.173 + 0.067 * i + 0.042 * sin(t - 1.524 * i),
            )
        )

    for j in range(-3, 4):
        tube(
            lambda v: belt(v) + Z * j * 0.009,
            0.0068,
            waist,
            welt if abs(j) == 3 else hide,
            56,
        )
    p = belt(0.027)
    ring(p + F * 0.014, X * 0.031, Z * 0.028, 0.005, waist, brass, 13)
    arc([p + F * 0.023 - 0.023 * X, p + F * 0.027 + 0.013 * X], 0.004, waist, brass)
    for j in range(8):
        bead(belt(0.043 + j * 0.019) + F * 0.007, 0.005, waist, thread)


def leaf(fn, t, w, h):
    p = fn(t)
    axis = (fn(t + 0.011) - fn(t - 0.011)).normalized()
    d = axis.cross(Y).normalized()
    for s in sides:
        arc(
            [p, p + s * d * h * 0.71 + axis * 0.009, p + s * d * h + axis * 0.019],
            lambda t: 0.0046 * sin(pi * t) ** 0.33,
            w,
            thread,
            8,
            5,
        )


# Pleats radiate from the shoulder yoke. Stagger each edge around the
# two arms so the folios do not pass into the lawyer's left sleeve.
for s in sides:

    def sweep(t, v):
        angle = (0.834 + 0.366 * t) * (1 - v) + pi * v
        r = 0.184 + 0.217 * t**0.581 + 0.049 * sin(pi * t) + 0.017 * sin(21 * v - 4 * t)
        y = 0.124 + 0.211 * t + 0.033 * sin(13 * v - 1.36 * t)
        return V(
            (
                s * r * sin(angle),
                0.021 - y * cos(angle),
                1.725
                - (
                    1.422
                    + 0.064 * cos(4.3 * v + s)
                    + 0.039 * sin(12 * v + 1.46 * s)
                    - 0.052 * (1 - v) ** 7
                )
                * t,
            )
        )

    def bind(t, v):
        low = ease((t - 0.054) / 0.577)
        side = ease((0.797 - v) / 0.482)
        return [
            ("Chest", 1 - low),
            ("Train", low * (1 - side)),
            (f"Robe.{s}", low * side),
        ]

    grid(53, 63, lambda t, v: (sweep(t, v), bind(t, v), (v, t * 1.982)), serge, s < 0)
    tube(lambda v: sweep(1, v), 0.009, lambda v: bind(1, v), hide, 53, 6)
    stitch(lambda v: sweep(0.983, v), lambda v: bind(0.983, v), thread, 61)

    def lapel(t, v):
        a = s * (0.17 + 0.351 * t + (0.989 + 0.438 * t) * v)
        r = 0.204 + 0.136 * t + 0.012 * sin(v * 16 + 1.57 * t)
        return V(
            (
                r * sin(a),
                -0.036 - (r - 0.018) * cos(a),
                1.523 - t * (0.995 + 0.062 * s + 0.085 * sin(pi * v * 2)),
            )
        )

    def facing(t):
        return mix("Chest", f"Tail.{s}", ease((t - 0.17) / 0.339))

    grid(33, 44, lambda t, v: (lapel(t, v), facing(t), (v, t)), mantle, s > 0)
    for i in [0, 0.033, 0.956]:
        tube(
            lambda t: lapel(t, i), 0.004, facing, thread if i == 0.033 else hide, 39, 6
        )
    for i in [0.943, 0.991]:
        tube(lambda v: lapel(i, v), 0.003, facing(i), thread, 43, 5)
    for j in range(19):
        leaf(
            lambda t: lapel(t, 0.062) + F * 0.005,
            0.442 + 0.027 * j,
            facing(0.643),
            0.021,
        )

    def train(t, v):
        a = (0.988 + 0.281 * t) * (1 - v) + pi * v
        r = 0.229 + 0.269 * t**0.867 + 0.042 * sin(pi * t) + 0.013 * sin(16 * v + t)
        length = 0.846 + 0.397 * v + 0.129 * sin(v * 4.41 + s * 1.219) + 0.059 * s
        return V(
            (
                s * r * sin(a),
                0.043 - (0.193 + 0.244 * t + 0.032 * cos(v * 19 - 1.931 * t)) * cos(a),
                1.711 - length * t,
            )
        )

    grid(44, 63, lambda t, v: (train(t, v), bind(t, v), (v, t * 1.663)), mantle, s > 0)
    tube(lambda v: train(0.998, v), 0.007, lambda v: bind(1, v), welt, 67, 7)
    stitch(lambda v: train(0.984, v), lambda v: bind(0.984, v), thread, 59)
    for i in range(3 if s < 0 else 2):
        # The upper edges share a clasp. No waist-length horizontal seams.
        def flounce(t, v):
            p = path(
                [
                    V((0.081 * s, -0.111, 1.776)),
                    V((0.307 * s, -0.121, 1.676)),
                    V((0.346 * s, 0.061, 1.673)),
                    V((0.129 * s, 0.217, 1.672)),
                    V((0, 0.211, 1.693)),
                ],
                v,
            )
            q = path(
                [
                    V((s * (0.166 + 0.119 * i), -0.237, 1.641 - 0.119 * i)),
                    V((s * (0.394 + 0.048 * i), -0.121, 1.502 - 0.112 * i)),
                    V((s * (0.407 + 0.071 * i), 0.164, 1.534 - 0.224 * i)),
                    V((s * 0.211, 0.296, 1.498 - 0.214 * i)),
                    V((0, 0.277, 1.563 - 0.069 * i)),
                ],
                v,
            )
            return p.lerp(q, t) + V(
                (
                    0.023 * s * sin(t * pi),
                    -0.018 * cos(v * 13) * sin(t * pi),
                    0.031 * sin(13 * v + 2 * t + i),
                )
            )

        def lay(t, v):
            f = ease((0.722 - v) / 0.246) * ease((t + 0.011) / 0.554)
            return mix("Chest", f"Ruffle.{s}", f)

        grid(
            17,
            45,
            lambda t, v: (flounce(t, v), lay(t, v), (v, t)),
            mantle if i % 2 else serge,
            s < 0,
        )
        tube(lambda v: flounce(1, v), 0.006, lambda v: lay(1, v), thread, 47, 6)
        stitch(lambda v: flounce(0.966, v), lambda v: lay(0.966, v), pale, 42)
        for j in range(11):
            k = 0.041 + j * 0.043
            leaf(lambda v: flounce(0.934, v) + F * 0.004, k, lay(0.934, k), 0.016)
# Stock and collar, lining and gilt rosette.
for j in range(5):

    def cravat(t, v):
        return stock + V(
            (
                0.073 * (v - 0.5) + 0.041 * (j - 2) * t,
                -0.038 * t - 0.009 * j + 0.014 * sin(7 * v + 4 * t),
                -t * (0.164 + 0.027 * j) + 0.013 * cos(v * 4.3),
            )
        )

    grid(17, 14, lambda t, v: (cravat(t, v), group("Stock"), (v, t)), papyrus)
    stitch(lambda t: cravat(t, 0.861), group("Stock"), welt, 13)
for i in range(2):

    def collar(t, v):
        a = 0.196 + (tau - 0.392) * v
        return V(
            (
                (0.118 + 0.019 * t + 0.005 * i) * sin(a),
                -0.007 - (0.144 + 0.009 * i) * cos(a),
                1.672 + 0.132 * t - 0.041 * cos(a) + 0.017 * i,
            )
        )

    grid(11, 44, lambda t, v: (collar(t, v), torso, (v, t)), serge)
    tube(lambda v: collar(1, v), 0.005, torso, thread, 43)
c = stock + 0.058 * F
for r in [0.015, 0.037]:
    ring(c, X * r, Z * r, 0.006, torso, brass)
for j in range(8):
    bead(
        c + 0.028 * X * sin(tau * j / 8) + 0.028 * Z * cos(tau * j / 8),
        0.008,
        torso,
        thread,
    )
bead(c, 0.016, torso, brass)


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
        # The thumb holds the front cover. Four fingers go under the
        # lower edge so that the two hinges can open above the knuckles.
        oval(
            h + V((0.019, -0.028, -0.061)),
            0.047 * X,
            0.049 * Y,
            0.073 * Z,
            skin,
            w,
            23,
            13,
        )
        for j in range(4):
            q = screen + right * (j - 1.5) * 0.024
            a = q + Y * 0.051 - 0.049 * up
            b = q + Y * 0.013 - 0.106 * up
            c = q - 0.032 * Y - 0.107 * up
            d = q - 0.034 * Y - 0.072 * up
            arc(
                [h + X * (j - 1.5) * 0.021 - 0.031 * Z, a, b, c, d],
                lambda t: 0.0126 - 0.003 * t,
                w,
                skin,
                24,
                8,
            )
            for p in (b, c):
                bead(p, 0.011, w, skin)
                arc(
                    [
                        p - 0.007 * right - 0.009 * Y,
                        p - 0.012 * Y,
                        p + 0.007 * right - 0.009 * Y,
                    ],
                    0.00078,
                    w,
                    blush,
                    5,
                    4,
                )
            oval(d - 0.009 * Y, 0.006 * right, 0.003 * Y, 0.008 * up, blush, w)
        arc(
            [
                h,
                h + 0.071 * right - Y * 0.043,
                screen + 0.082 * right - 0.018 * Y,
                screen + 0.037 * right - 0.031 * Y + 0.013 * up,
            ],
            lambda t: 0.02 - 0.008 * t,
            w,
            skin,
            21,
            9,
        )

# Three spines, ivory leaves and a pair of alternating brass hinges.
# The gilded diagrams repeat the same inheritance on each panel.
for s, n in [(-1, "Office"), (0, "Screen"), (1, "Continuance")]:
    w = group(n)
    spine = screen + s * 0.067 * right if s else screen - 0.067 * right
    axis = Q(up, -0.67 if s < 0 else (0.58 if s > 0 else 0)) @ (
        right * (-1 if s < 0 else 1)
    )
    across = up.cross(axis) * (-1 if s < 0 else 1)

    def at(x, z, d=0):
        return spine + x * axis + z * up + d * across

    for y0 in [-0.018, 0.018]:
        grid(
            6,
            19,
            lambda t, v: (at(0.131 * t, -0.089 + 0.483 * v, y0), w, (t, v)),
            hide,
            y0 < 0,
        )
        grid(
            13,
            21,
            lambda t, v: (
                at(0.017 + 0.096 * t, -0.069 + 0.443 * v, y0 * 1.061),
                w,
                (t, v),
            ),
            papyrus,
            y0 > 0,
        )
        for j in range(3):
            z = 0.017 + 0.136 * j
            c = at(0.068, z, y0 * 1.156)
            ring(c, axis * 0.033, up * 0.046, 0.0018, w, thread, 22, 5)
            ring(c, axis * 0.014, up * 0.019, 0.0014, w, welt, 17, 4)
            for k in [-1, 1]:
                p = at(0.067 + k * 0.024, z + 0.047, y0 * 1.131)
                arc([c, c + axis * 0.027 * k + 0.017 * up, p], 0.0019, w, thread, 9, 4)
                bead(p, 0.0038, w, thread)
        for j in range(2):
            arc(
                [
                    at(0.019 + j * 0.096, -0.074, y0 * 1.124),
                    at(0.019 + j * 0.096, 0.378, y0 * 1.124),
                ],
                0.0021,
                w,
                brass,
            )
            for k in [-0.079, 0.383]:
                bead(at(0.013 + j * 0.103, k, y0 * 1.122), 0.005, w, golden)
    for t in [-0.089, 0.394]:
        grid(
            9, 5, lambda u, v: (at(0.132 * u, t, 0.036 * (v - 0.5)), w, (u, v)), papyrus
        )
        for i in range(3):
            arc(
                [at(0, t, 0.008 * (i - 1)), at(0.133, t, 0.008 * (i - 1))],
                0.001,
                w,
                welt,
            )
    for j in [0, 0.131]:
        grid(
            24,
            7,
            lambda u, v: (at(j, -0.089 + 0.483 * u, 0.037 * (v - 0.5)), w, (u, v)),
            hide if j == 0 else papyrus,
        )
        arc([at(j, -0.089, 0.016), at(j, 0.394, 0.016)], 0.005, w, hide)
        arc([at(j, -0.089, -0.016), at(j, 0.394, -0.016)], 0.005, w, hide)
    if s:
        for j in range(3):
            p = spine + up * (0.014 + 0.153 * j)
            arc([p - 0.024 * up, p + 0.024 * up], 0.012, w, brass, 11, 8)
            for i in [-1, 0, 1]:
                ring(
                    p + up * i * 0.018,
                    axis * 0.012,
                    across * 0.012,
                    0.003,
                    w,
                    golden,
                    12,
                    5,
                )
w = group("Purse")


# A soft satchel with two case keys, ink vial, ribbons and a wax seal.
def bag(t, v):
    a = tau * v
    r = 0.931 + 0.056 * sin(pi * t)
    return purse + V(
        (0.076 * r * mathsign(sin(a)), 0.072 * r * mathsign(cos(a)), 0.019 - 0.174 * t)
    )


def mathsign(a):
    return (1 if a >= 0 else -1) * abs(a) ** 0.264


grid(13, 32, lambda t, v: (bag(t, v), w, (v, t)), hide)
for j in [-1, 1]:
    a = purse + X * j * 0.033
    arc([a - Z * 0.061, a + 0.171 * Z], 0.009, w, brass)
    ring(a + Z * 0.194, 0.023 * X, 0.027 * Z, 0.004, w, golden)
    for i in range(3):
        ring(a + Z * (0.046 + 0.011 * i), 0.012 * X, 0.012 * Y, 0.003, w, thread)
for t in [0.011, 0.279, 0.989]:
    tube(lambda v: bag(t, v), 0.005, w, welt, 36)
arc(
    [bag(0.091, 0.372), bag(0.413, 0.504) + F * 0.018, bag(0.091, 0.629)],
    0.008,
    w,
    welt,
    21,
)
arc([bag(0.386, 0.498), seal], 0.006, w, brass, 11)
w = group("Seal")
for j in [-1, 1]:
    grid(
        12,
        6,
        lambda t, v: (
            seal
            + 0.021 * j * X
            + X * 0.024 * (v - 0.5)
            - t * (0.138 + 0.041 * j) * Z
            + F * (0.016 * sin(t * pi)),
            w,
            (t, v),
        ),
        papyrus,
    )
oval(seal, 0.034 * X, 0.013 * Y, 0.036 * Z, sealwax, w, 21, 11)
for j in [1, 2]:
    ring(seal - 0.011 * Y, 0.012 * j * X, 0.012 * j * Z, 0.002, w, thread)

mesh.finish("Terms of continuance")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(4, 23, 32, 49)
    focus = cue(19, 35, 40, 49)
    cast = cue(38, 50, 50.01, 78)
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
        dest = h + step * 0.192 * cos(phase) * F + 0.079 * swing**2 * Z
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
        + 0.271 * gather
        - 0.477 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.172 * cast
        + 0.038 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.226
            + 0.092 * breath
            - 0.118 * gather
            + 0.291 * cast
            - 0.323 * hit
            + 0.419 * examine
            - 0.613 * exchange,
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
        # Display the two cases in sequence. Close the court with one motion
        # while the free hand points to the exception entered on the left.
        if s < 0:
            target = h + V(
                (
                    -0.019 * sin(p)
                    + 0.526 * gather
                    - 0.146 * focus
                    - 0.153 * cast
                    - 0.134 * hit
                    + 0.344 * examine
                    - 0.177 * exchange
                    + 0.038 * bow,
                    0.136 * step * cos(p)
                    - 0.327 * gather
                    - 0.146 * focus
                    + 0.197 * cast
                    - 0.112 * settle
                    - 0.184 * hit
                    - 0.227 * examine
                    - 0.129 * exchange
                    - 0.071 * bow,
                    0.026 * cos(p)
                    + 0.061 * step
                    + 0.356 * gather
                    + 0.191 * focus
                    + 0.314 * cast
                    + 0.149 * settle
                    + 0.178 * hit
                    + 0.416 * examine
                    - 0.181 * exchange
                    + 0.058 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.063 * breath
                    + 0.314 * gather
                    - 0.179 * cast
                    - 0.341 * hit
                    + 0.641 * examine,
                )
                @ Q(
                    X,
                    0.037 * sin(phase)
                    - 0.991 * gather
                    - 0.113 * focus
                    - 0.221 * cast
                    - 0.476 * hit
                    - 0.512 * examine
                    + 0.216 * bow,
                )
                @ Q(
                    Y,
                    0.027 * cos(p)
                    - 1.114 * gather
                    - 0.181 * focus
                    + 0.324 * hit
                    - 0.743 * examine
                    - 0.123 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.021 * breath
                    - 0.109 * gather
                    + 0.219 * focus
                    + 0.129 * hit
                    - 0.191 * examine
                    + 0.293 * exchange
                    + 0.014 * bow,
                    -0.081 * step * cos(p)
                    - 0.121 * gather
                    - 0.137 * focus
                    - 0.147 * settle
                    - 0.041 * hit
                    - 0.203 * examine
                    + 0.027 * exchange
                    - 0.104 * bow,
                    0.023 * sin(p)
                    + 0.056 * step
                    + 0.217 * gather
                    + 0.114 * focus
                    + 0.034 * settle
                    + 0.099 * hit
                    + 0.178 * examine
                    + 0.197 * exchange
                    - 0.093 * bow,
                )
            )
            target = target.lerp(V((-0.034, -0.819, 1.375)), cast)
            rotation = (
                Q(
                    Z,
                    0.047 * sin(p)
                    - 0.093 * gather
                    + 0.278 * focus
                    + 0.203 * cast
                    - 0.316 * hit
                    - 0.123 * examine
                    + 0.33 * exchange,
                )
                @ Q(
                    X,
                    0.031 * sin(p)
                    + 0.079 * gather
                    - 0.181 * focus
                    + 0.79 * cast
                    - 0.106 * settle
                    - 0.151 * hit
                    - 0.179 * examine
                    + 0.146 * bow,
                )
                @ Q(
                    Y,
                    0.044 * cos(p)
                    - 0.283 * gather
                    + 0.146 * focus
                    - 0.128 * cast
                    - 0.143 * hit
                    - 0.136 * exchange,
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
        "Screen",
        Q(
            Z,
            0.037 * breath
            + 0.173 * gather
            - 0.127 * focus
            + 0.056 * cast
            + 0.061 * hit,
        ),
    )
    key(
        "Office",
        Q(
            up,
            0.081 * breath
            + 0.516 * gather
            - 0.214 * focus
            + 0.571 * cast
            + 0.09 * hit
            + 0.417 * examine
            - 0.303 * bow,
        ),
    )
    key(
        "Continuance",
        Q(
            up,
            -0.074 * breath
            + 0.147 * gather
            - 0.289 * focus
            - 0.483 * cast
            + 0.261 * settle
            - 0.173 * hit
            - 0.461 * exchange
            + 0.286 * bow,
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
        "Seal",
        Q(
            X,
            0.193 * sin(p)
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
        "Stock",
        Q(
            X,
            -0.121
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
