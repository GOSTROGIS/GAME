"""Elo Veer • Unwritten Roads. Blender 4.3 -- model.glb."""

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
    "Elo Veer", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(48790)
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
    elbow = V((s * 0.327, 0.011, 1.345))
    wrist = V((s * 0.334, -0.318, 1.428)) if s < 0 else V((0.323, -0.337, 1.457))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
marks = {}
for s in sides:
    q = arms[s][2] + V((s * 0.018, -0.102, 0.057))
    marks[s] = q
    joint(f"Pinch.{s}", q, q - 0.045 * Y, f"Hand.{s}")
plumb = marks[-1] - 0.061 * X
joint("Plumb", plumb, plumb - Z * 0.261, "Pinch.-1")
joint("Drop", plumb - Z * 0.261, plumb - Z * 0.401, "Plumb")
bag = V((0.261, -0.081, 1.182))
joint("Lantern", bag, bag - Z * 0.346, "Root")
keys = V((0.114, -0.219, 1.187))
joint("Keys", keys, keys - Z * 0.211, "Root")
back = V((0, 0.253, 1.577))
joint("Case", back, back - Z * 0.441, "Chest")
joint("Train", V((0, 0.157, 1.671)), V((0, 0.436, 0.891)), "Chest")
for s in sides:
    shoulder = arms[s][0]
    joint(f"Ruffle.{s}", shoulder, shoulder + 0.219 * s * X - Z * 0.226, f"Arm.{s}")
    p = V((s * 0.231, 0.161, 1.396))
    joint(f"Robe.{s}", p, p + V((s * 0.226, 0.186, -0.741)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Survey coat",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/unwritten-roads/elo-veer-v1.png",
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
    return (x / 1024, 1 - y / 1000)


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
mm = 0.000476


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
    (-267, 67, -107, 82),
    (-245, 96, -67, 122),
    (-209, 117, -35, 166),
    (-154, 134, -11, 184),
    (-117, 141, -5, 197),
    (-75, 159, -2, 199),
    (-41, 168, -1, 206),
    (0, 168, 7, 203),
    (65, 175, 11, 207),
    (114, 172, 17, 207),
    (164, 157, 23, 188),
    (211, 134, 26, 171),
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
    side = x / 168
    x = abs(x)
    nose = (
        48 * g(x, z - 21, 21, 69)
        + 61 * g(x, z + 55, 25, 56)
        + 45 * g(x, z + 82, 28, 23)
        + 33 * g(x - 31, z + 92, 21, 16)
    )
    brow = (
        36 * g(x - 73, z - 46 + 11 * side, 62, 23)
        - 19 * g(x - 77, z, 49, 32)
        + 16 * g(x - 81, z + 5, 28, 16)
    )
    cheek = (
        30 * g(x - 109, z + 39, 55, 38)
        - 17 * g(x - 117, z + 127, 37, 44)
        + 9 * g(x - 98, z + 27, 51, 9)
    )
    lips = (
        28 * g(x, z + 141, 74, 57)
        + 9 * g(x - 17, z + 131, 23, 11)
        + 19 * g(x, z + 161, 51, 12)
    )
    chin = (
        21 * g(x, z + 238, 61, 41)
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
    p = np.full(x.shape + (3,), (0.653, 0.489, 0.391))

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
        51,
        13,
        (0.061, 0.046, 0.032),
        0.94,
    )
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.274)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.472, 0.223, 0.174), 1)
    glaze(x, z + 164, 42, 12, (0.657, 0.371, 0.313), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.574, 0.425, 0.352), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(3):
        glaze(
            x,
            z - 78 - 18 * j - 4 * np.sin(x * 0.087 + j * 0.441),
            109,
            2,
            (0.193, 0.126, 0.084),
            0.274,
        )
        glaze(
            u - 132,
            z + 12 + 11 * j - (u - 116) * (0.663 - 0.345 * j),
            32,
            2,
            (0.169, 0.067, 0.044),
            0.392,
        )
    glaze(u - 68 + 0.443 * (z + 144), z + 141, 5, 51, (0.193, 0.107, 0.084), 0.387)
    glaze(x, z + 239, 124, 77, (0.196, 0.163, 0.137), 0.61)
    glaze(u - 124, z + 171, 37, 127, (0.149, 0.108, 0.087), 0.577)
    glaze(u - 76, z + 23, 41, 21, (0.271, 0.136, 0.108), 0.532)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Road dust", p, 0.613)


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
        z = 44 - 9 * s + 15 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(101 * u - 51, -143 - 0.0015 * (101 * u - 51) ** 2, 1.52),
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

grey = finish("Pewter hair", (0.146, 0.125, 0.106))
ash = finish("Road stubble", (0.081, 0.067, 0.058))
for s in sides:
    for i in range(227):
        x, z = rand(0, 138), rand(-251, -69)
        if z > -186 + 0.0029 * x * x or z < -239 and x > 79:
            continue
        p = facepos(x * s, z, rand(0.1, 2.1))
        arc(
            [
                p,
                p + F * 0.002 - Z * 0.002,
                p + F * 0.003 - Z * rand(0.004, 0.007) - X * 0.001 * s,
            ],
            lambda t: 0.0011 * (1 - t),
            H,
            ash if i % 3 else hair,
            5,
            4,
        )
oval(head + 0.036 * Y + 0.029 * Z, 0.089 * X, 0.082 * Y, 0.111 * Z, hair, H, 37, 21)
for s in sides:
    for j in range(46):
        a = j / 45
        p = head + V((-0.046, -0.076 + 0.156 * a, 0.127 - 0.049 * a))
        q = head + V((s * 0.063, -0.089 + 0.194 * a, 0.146 - 0.069 * a))
        r = head + V((s * 0.112, -0.047 + 0.161 * a, 0.047 - 0.094 * a))
        b = head + V((s * 0.081, -0.009 + 0.112 * a, -0.067 - 0.038 * a))

        def lock(t):
            return path([p, q, r, b], t) + V(
                (
                    s * 0.011 * cos(t * 11 + 7 * a),
                    0.014 * sin(t * 9 + 9 * a),
                    0.008 * cos(t * 14 + 6 * a),
                )
            )

        tube(lock, lambda t: 0.014 * (1 - t**4), H, hair, 28, 6)
        for i in range(2):
            tube(
                lambda t: lock(t)
                + V(
                    (
                        s * 0.013 * sin(t * pi),
                        0.004 * sin(19 * t + i * 1.917),
                        0.012 * cos(pi * t),
                    )
                ),
                lambda t: 0.0021 * (1 - t**4),
                H,
                grey if (i + j) % 5 == 0 else sable,
                24,
                4,
            )
for j in range(8):

    def curl(t):
        return path(
            [
                pt(-86, -89, 227),
                pt(-15, -214, 182),
                pt(-22, -216, 122),
                pt(1, -219, 43),
            ],
            t,
        ) + V(
            (0.003 * sin(t * 11 + j), 0.002 * sin(t * 9 + j), 0.003 * cos(t * 11 + j))
        )

    tube(curl, lambda t: 0.0036 * (1 - t), H, hair, 31, 5)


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
        uv(538 + 14 * sin(v * tau), 472 - 171 * u),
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
    "Tarred linen", np.array((0.153, 0.139, 0.141)) + (weave + nap)[:, :, None]
)
mantle = pigment(
    "Prisoners' cloth", np.array((0.181, 0.176, 0.191)) + (weave + nap)[:, :, None]
)
papyrus = pigment(
    "Mortar",
    np.array((0.372, 0.317, 0.272))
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
# Split riding coat, cinched at the waist. Seam past the case is
# uninterrupted, with two slit tails to either side of the knee.
for s in sides:

    def panelcut(t, v):
        a = (0.149 + 0.493 * t**4) * (1 - v) + pi * v
        r = 0.219 + 0.026 * sin(21 * v + t * 3) + 0.207 * t**1.461
        h = 0.927 - 0.129 * v - 0.066 * cos(7 * v + 0.831 * s)
        return V((s * r * sin(a), 0.027 - (r - 0.012) * cos(a), 1.237 - h * t))

    def hem(t, v):
        x = ease((t - 0.083) / 0.417)
        y = ease((v - 0.201) / 0.251)
        z = ease((v - 0.661) / 0.311)
        return [
            ("Root", 1 - x),
            (f"Tail.{s}", x * (1 - y)),
            (f"Robe.{s}", x * y * (1 - z)),
            ("Train", x * y * z),
        ]

    grid(47, 91, lambda t, v: (panelcut(t, v), hem(t, v), (v, t * 1.974)), serge, s < 0)
    for v in [0.011, 0.042]:
        tube(
            lambda t: panelcut(t, v),
            0.0072,
            lambda t: hem(t, v),
            welt if v < 0.021 else hide,
            47,
            7,
        )
    for t in [0.941, 0.987]:
        tube(
            lambda v: panelcut(t, v),
            0.006,
            lambda v: hem(t, v),
            thread if t > 0.97 else hide,
            76,
            6,
        )

    def lapel(t, v):
        p = path(
            [
                V((s * 0.172, -0.214, 1.721)),
                V((s * 0.219, -0.036, 1.893)),
                V((s * 0.182, 0.127, 1.931)),
                V((0, 0.153, 1.941)),
            ],
            v,
        )
        q = path(
            [
                V((s * 0.036, -0.191, 1.391)),
                V((s * 0.186, -0.147, 1.641)),
                V((s * 0.152, 0.003, 1.673)),
                V((0, 0.113, 1.721)),
            ],
            v,
        )
        return p.lerp(q, t) + s * X * 0.022 * sin(t * pi)

    grid(21, 41, lambda t, v: (lapel(t, v), torso, (v, t)), mantle, s > 0)
    tube(lambda v: lapel(0.012, v), 0.006, torso, welt, 43, 6)
    for i in range(4):
        arc(
            [
                V((s * 0.23, -0.137, 1.654)),
                V((s * 0.219, -0.119, 1.73)),
                V((s * 0.224, 0.109, 1.721)),
                back + X * s * 0.218,
            ],
            0.031 - 0.005 * i,
            torso,
            hide if i < 3 else thread,
            31,
        )
    arc(
        [
            V((s * 0.211, -0.133, 1.647)),
            V((s * 0.057, -0.212, 1.419)),
            V((s * -0.147, -0.169, 1.193)),
        ],
        0.031,
        torso,
        hide,
        27,
    )
for i in range(5):

    def scarf(v):
        a = v * tau
        return V(
            (
                (0.121 - 0.007 * i) * sin(a),
                -0.044 - (0.131 - 0.007 * i) * cos(a),
                1.642 + 0.028 * i - 0.093 * cos(a) + 0.023 * sin(a * 3 + i),
            )
        )

    tube(scarf, 0.023, torso, papyrus if i % 2 else mantle, 51, 8)


def tabard(t, v):
    return V(
        (
            -0.029 + 0.161 * (v - 0.5),
            -0.236 - 0.086 * t + 0.014 * sin(v * 12 + t * 3),
            1.183 - 0.269 * t + 0.034 * sin(v * 8) * t,
        )
    )


grid(23, 33, lambda t, v: (tabard(t, v), group("Hem"), (v, t)), papyrus)
for i in range(7):
    oval(
        tabard(0.126 + 0.101 * i, 0.231) - 0.019 * Y,
        X * 0.026,
        Y * 0.004,
        Z * 0.024,
        brass,
        group("Hem"),
        15,
        8,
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
        lambda u, v: uv(431 + 11 * sin(v * tau), 793 + 74 * u),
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
            321 + 14 * sin(tau * v),
            363 + 116 * u,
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
    w2 = group(f"Ruffle.{s}")
    for t in [0.556, 0.593, 0.625]:
        tube(lambda v: sleeve(t + 0.011 * cos(21 * v), v), 0.018, w2, mantle, 37, 7)
    q = marks[s]
    oval(
        h + V((s * 0.019, -0.044, 0.013)),
        0.044 * X,
        0.059 * Y,
        0.064 * Z,
        hide,
        w,
        26,
        13,
    )
    for j in range(4):
        p = q - Z * (0.011 + 0.027 * j)
        a = h + V((s * 0.043, -0.041, 0.041 - 0.031 * j))
        b = p + X * s * 0.021 - 0.011 * Y
        c = p - X * s * (0.029 + 0.008 * j) + F * (0.004 + 0.012 * j) + Z * 0.009
        arc([a, b, c], lambda t: 0.014 - 0.004 * t, w, hide if j > 0 else skin, 15, 9)
        oval(c, 0.011 * X, 0.011 * Y, 0.012 * Z, skin, w, 12, 9)
        bead(b, 0.014, w, leather)
        ring(a + F * 0.014, X * 0.013, Z * 0.013, 0.002, w, thread, 11, 5)
    arc(
        [
            h + 0.034 * Z,
            h + 0.063 * Z - 0.042 * Y - 0.02 * s * X,
            q + 0.014 * Z - 0.008 * s * X,
        ],
        lambda t: 0.018 - 0.006 * t,
        w,
        skin,
        19,
        9,
    )
    oval(
        q + 0.019 * Z - 0.009 * s * X + 0.008 * F,
        X * 0.007,
        Y * 0.004,
        Z * 0.01,
        blush,
        w,
    )


# Suspension at every vertex. Each hand holds its own end of the
# shallow catenary, including during the four additional Yard styles.
def wire(t):
    return marks[-1].lerp(marks[1], t) - Z * (0.091 * 4 * t * (1 - t))


def bind(t):
    return mix("Pinch.-1", "Pinch.1", t)


tube(wire, 0.0046, bind, pale, 83, 7)
for j in range(23):
    t = 0.041 + 0.041 * j
    bead(wire(t), 0.0051, bind(t), brass)
arc(
    [marks[-1], marks[-1] - 0.033 * X + 0.003 * Z, plumb],
    0.0046,
    group("Pinch.-1"),
    pale,
    15,
    6,
)
w = group("Plumb")
arc([plumb, plumb - 0.012 * X - Z * 0.057, plumb - Z * 0.261], 0.0046, w, pale, 31, 7)
ring(plumb - Z * 0.245, 0.009 * X, 0.014 * Z, 0.004, w, brass)
w = group("Drop")
p = plumb - Z * 0.261
arc(
    [p, p - 0.041 * Z, p - 0.151 * Z],
    lambda t: 0.003 + 0.027 * (1 - t) ** 0.863,
    w,
    brass,
    23,
    14,
)
for z in [0.011, 0.026, 0.043]:
    ring(
        p - Z * z, X * (0.031 - 0.057 * z), Y * (0.031 - 0.057 * z), 0.0041, w, welt, 19
    )
# Sealed black map case sits behind the entire turned-up collar.
w = group("Case")


def box(c, axes, m, w):
    for i, x in enumerate(axes):
        y, z = axes[(i + 1) % 3], axes[(i + 2) % 3]
        for s in sides:
            grid(
                3,
                5,
                lambda t, v: (c + x * s + y * (2 * t - 1) + z * (2 * v - 1), w, (v, t)),
                m,
                s > 0,
            )


p = back + Y * 0.116 - 0.108 * Z
box(p, [X * 0.278, Y * 0.081, Z * 0.339], hide, w)
for s in sides:
    for k in sides:
        c = p + X * 0.273 * s + Z * 0.333 * k
        box(c, [X * 0.044, Y * 0.091, Z * 0.047], brass, w)
        for j in sides:
            bead(c + Y * j * 0.091, 0.012, w, welt)
    for i in range(8):
        c = p + X * 0.278 * s + Z * (i - 3.5) * 0.071
        bead(c + Y * 0.027, 0.009, w, thread)
    box(p + X * 0.182 * s, [X * 0.021, Y * 0.094, Z * 0.341], mantle, w)
    for z in [0.119, -0.119]:
        box(p + Z * z + Y * 0.094, [X * 0.281, Y * 0.011, Z * 0.022], wood, w)
    arc(
        [
            p + X * s * 0.219 + Z * 0.24,
            back + X * s * 0.218,
            p + X * s * 0.249 - 0.192 * Z,
        ],
        0.031,
        w,
        hide,
        29,
    )
w = group("Keys")
for j in range(5):
    c = keys + X * 0.021 * j + F * (0.026 + 0.019 * j)
    ring(c, Z * 0.042, X * 0.036, 0.004, w, brass)
    q = c - Z * (0.171 + 0.026 * cos(j * 12.713))
    arc([c - Z * 0.044, q], 0.005, w, thread)
    for i in range(2):
        arc([q + Z * i * 0.02, q + Z * i * 0.02 - 0.019 * X], 0.005, w, brass)
w = group("Lantern")
for j in range(10):
    c = bag + V((0.001 * j, -0.014 * j, -0.021 * j))
    ring(c, (X if j % 2 else Y) * 0.014, Z * 0.019, 0.004, w, thread, 11)
p = c - 0.131 * Z
for s in sides:
    box(p + s * Z * 0.104, [0.059 * X, 0.059 * Y, 0.009 * Z], thread, w)
    for k in sides:
        q = p + s * X * 0.053 + k * Y * 0.053
        arc([q - 0.101 * Z, q + 0.103 * Z, c], 0.005, w, hide)
flame = finish("Wick", (0.479, 0.302, 0.143), 0.071, 0.274, 0.469)
oval(p, 0.041 * X, 0.041 * Y, 0.091 * Z, flame, w, 21, 14)

mesh.finish("The line between")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 22, 27, 43)
    focus = cue(17, 32, 39, 49)
    cast = cue(33, 50, 50.01, 76)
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
        dest = h + step * 0.182 * cos(phase) * F + 0.089 * swing**2 * Z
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
        + -0.313 * gather
        + 0.371 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.132 * cast
        + 0.036 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.219
            + 0.081 * breath
            + 0.411 * gather
            - 0.318 * cast
            - 0.323 * hit
            + 0.812 * examine
            - 0.913 * exchange,
        )
        @ Q(
            X,
            0.136
            + 0.033 * sin(2 * p)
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
        # Sight down the cord. Spread the marks to check for slope,
        # then flick the bob through the low point of its pendulum arc.
        if s < 0:
            target = h + V(
                (
                    0.017 * sin(p)
                    - 0.139 * gather
                    + 0.081 * focus
                    - 0.187 * hit
                    + 0.112 * examine
                    - 0.116 * exchange
                    - 0.027 * bow,
                    0.056 * step * cos(p)
                    - 0.083 * gather
                    - 0.113 * focus
                    - 0.127 * settle
                    - 0.063 * hit
                    - 0.143 * examine
                    - 0.036 * exchange
                    - 0.123 * bow,
                    0.023 * cos(p)
                    + 0.061 * step
                    + 0.169 * gather
                    + 0.118 * focus
                    + 0.108 * settle
                    + 0.146 * hit
                    + 0.264 * examine
                    - 0.217 * exchange
                    - 0.169 * bow,
                )
            )
            target = target.lerp(V((-0.201, -0.736, 1.384)), cast)
            rotation = (
                Q(
                    Z,
                    0.046 * breath
                    + 0.184 * gather
                    - 0.112 * cast
                    - 0.123 * hit
                    + 0.119 * examine,
                )
                @ Q(
                    X,
                    0.029 * sin(phase)
                    - 0.151 * gather
                    - 0.114 * focus
                    + 0.217 * cast
                    - 0.137 * settle
                    - 0.221 * hit
                    - 0.171 * examine
                    + 0.117 * exchange
                    + 0.169 * bow,
                )
                @ Q(
                    Y,
                    0.029 * cos(p)
                    - 0.241 * gather
                    - 0.117 * focus
                    + 0.119 * hit
                    - 0.114 * examine
                    - 0.131 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.013 * breath
                    + 0.122 * gather
                    - 0.064 * focus
                    + 0.034 * cast
                    + 0.114 * hit
                    - 0.163 * examine
                    + 0.214 * exchange
                    + 0.013 * bow,
                    -0.056 * step * cos(p)
                    - 0.164 * gather
                    - 0.081 * focus
                    + 0.064 * cast
                    - 0.163 * settle
                    - 0.063 * hit
                    - 0.143 * examine
                    + 0.024 * exchange
                    - 0.168 * bow,
                    0.039 * sin(p)
                    + 0.042 * step
                    - 0.117 * gather
                    + 0.186 * focus
                    + 0.118 * cast
                    + 0.134 * settle
                    + 0.112 * hit
                    - 0.115 * examine
                    + 0.317 * exchange
                    - 0.141 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.042 * sin(p)
                    - 0.178 * gather
                    + 0.154 * focus
                    + 0.261 * cast
                    + 0.147 * hit
                    - 0.274 * examine
                    + 0.163 * exchange,
                )
                @ Q(
                    X,
                    0.043 * sin(p)
                    + 0.176 * gather
                    + 0.123 * focus
                    - 0.209 * cast
                    - 0.173 * settle
                    - 0.212 * hit
                    - 0.112 * examine
                    - 0.161 * exchange
                    + 0.091 * bow,
                )
                @ Q(
                    Y,
                    0.053
                    + 0.032 * cos(p)
                    + 0.122 * gather
                    + 0.109 * focus
                    - 0.166 * cast
                    + 0.091 * hit
                    - 0.071 * exchange,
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
        key(f"Pinch.{s}", rotation.inverted())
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
        "Plumb",
        Q(
            X,
            0.083 * cos(p)
            + 0.141 * step
            - 0.417 * gather
            + 0.861 * focus
            - 1.313 * cast
            + 0.419 * settle
            + 0.387 * hit
            - 0.413 * exchange
            + 0.136 * bow,
        )
        @ Q(
            Y,
            0.114 * breath
            + 0.171 * gather
            - 0.136 * cast
            - 0.215 * hit
            + 0.177 * examine,
        ),
    )
    key(
        "Drop",
        Q(
            X,
            0.069 * sin(p)
            + 0.084 * step
            - 0.163 * gather
            + 0.241 * focus
            - 0.131 * cast
            + 0.249 * settle
            + 0.163 * hit
            - 0.111 * bow,
        ),
    )
    key(
        "Case",
        Q(
            X,
            0.013 * sin(p)
            + 0.026 * step
            - 0.016 * gather
            + 0.031 * cast
            + 0.029 * hit
            - 0.031 * exchange
            + 0.043 * bow,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            -0.114
            + 0.056 * breath
            + 0.123 * step * cos(p)
            - 0.126 * gather
            - 0.237 * cast
            - 0.116 * hit
            - 0.157 * bow,
        )
        @ Q(Y, -0.091 - 0.028 * sin(p) - 0.078 * step - 0.094 * cast - 0.127 * hit),
    )
    key(
        "Keys",
        Q(
            X,
            -0.137
            + 0.063 * sin(p)
            + 0.148 * step
            - 0.131 * gather
            - 0.209 * cast
            - 0.178 * hit
            - 0.221 * kneel,
        ),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
