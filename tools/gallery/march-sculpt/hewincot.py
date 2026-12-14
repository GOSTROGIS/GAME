"""Hewin Cot • Carpenter. Blender 4.3 -- model.glb."""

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
    "Hewin Cot", bpy.data.armatures.new("Saints of the Last Bed")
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
rng = random.Random(59171)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.867))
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
    elbow = V((s * 0.439, 0.011, 1.331))
    wrist = V((s * 0.557, -0.237, 1.113)) if s < 0 else V((0.514, -0.337, 1.318))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.094 * Y - 0.044 * Z
cabin = arms[1][2] - 0.117 * Y + 0.043 * Z
chin = head + V((0, -0.141, -0.104))
joint("Mallet", grip, grip - 0.653 * Z, "Hand.-1")
joint("Bed", cabin, cabin + 0.322 * Z, "Hand.1")
joint("Trundle", cabin, cabin - 0.107 * Y, "Bed")
joint("Halo", head + 0.144 * Y, head + 0.144 * Y + 0.239 * Z, "Chest")
joint("Beard", chin, chin - 0.331 * Z, "Head")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = chin + s * 0.077 * X
    joint(f"Sprig.{s}", p, p - 0.215 * Z, "Beard")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/order_of_the_last_bed/hewin_cot.png"
panel = mesh.front = paint(
    "Carpenter cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.344, 0.224, 0.167))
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
mm = 0.000586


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
    (-211, 166, -48, 163),
    (-151, 179, -33, 174),
    (-111, 184, -16, 193),
    (-77, 187, -11, 211),
    (-45, 181, 1, 219),
    (0, 188, 9, 218),
    (61, 197, 17, 227),
    (121, 198, 16, 221),
    (171, 186, 23, 197),
    (218, 151, 26, 166),
    (255, 103, 27, 113),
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
        53 * g(x, z - 12, 29, 71)
        + 59 * g(x - 4 * side, z + 49, 33, 57)
        + 61 * g(x, z + 80, 37, 28)
        + 46 * g(x - 42, z + 91, 29, 21)
    )
    brow = (
        47 * g(x - 78, z - 46 - 0.25 * (x - 65) + 7 * side, 66, 28)
        - 23 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        46 * g(x - 101, z + 48, 49, 39)
        + 19 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        37 * g(x, z + 143, 64, 37)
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
    p = np.full(x.shape + (3,), (0.501, 0.305, 0.19))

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
    return pigment("Bedside vigil", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (17 if k > 0 else 10) * sin(pi * u), 3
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
    center = cornea(0.485 - 0.017 * s, 0.554)[0] + F * 0.00045
    oval(
        center,
        X * 0.0081,
        Y * 0.00196,
        Z * 0.0081,
        finish("Ink", (0.084, 0.079, 0.067), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0046, Y * 0.00114, Z * 0.0047, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 32 - 6 * s + 0.163 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            whisker if i % 3 else hair,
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

green = finish("Physic glass", (0.061, 0.361, 0.126), 0.211, 0.086, 1.23)
pine = finish("Resin", (0.041, 0.051, 0.019))
pine2 = finish("Winter sun", (0.116, 0.114, 0.032))
linen = finish("Unbleached", (0.393, 0.289, 0.201))
old = finish("Deep rings", (0.089, 0.038, 0.017))
lit = finish("Night candle", (0.991, 0.381, 0.031), 0, 0.21, 2.1)
for j in range(3):
    for k in [0, 1]:
        tube(
            lambda t: facepos(
                (126 - 11 * j) * (2 * t - 1),
                83 + 23 * j + 4 * sin(9 * t + 2 * j) + 21 * (t - 0.5) ** 2 + 5 * k,
                1.91,
            ),
            lambda t: 0.00072 * sin(pi * t),
            H,
            fold if k == 0 else skin,
            39,
            5,
        )
for s in sides:
    for i in range(4):
        tube(
            lambda t: facepos(s * (114 + 53 * t), -8 + 7 * i - 13 * t * i, 1.21),
            lambda t: 0.00114 * sin(pi * t),
            H,
            fold,
            15,
            4,
        )
    for i in range(3):
        tube(
            lambda t: facepos(
                s * (11 + 9 * i + 14 * t), 32 + 53 * t + 9 * sin(11 * t), 1.81
            ),
            lambda t: 0.00094 * sin(pi * t),
            H,
            fold,
            13,
            4,
        )
c = facepos(-79, 1, 15)
oval(c, 0.031 * X, 0.023 * Y, 0.029 * Z, tear, H, 25, 15)
ring(c, 0.032 * X, 0.031 * Z, 0.004, H, brass, 31)
oval(c + 0.021 * F, 0.022 * X, 0.013 * Y, 0.023 * Z, eye, H, 29, 14)
ring(c + 0.033 * F, 0.014 * X, 0.014 * Z, 0.002, H, green)
for i in range(29):
    d = X * cos(i * tau / 29) + Z * sin(i * tau / 29)
    arc(
        [c + 0.032 * F + 0.014 * d, c + 0.034 * F + 0.006 * d],
        0.00087,
        H,
        green if i % 2 else pine2,
        3,
        4,
    )
bead(c + 0.036 * F + 0.009 * Z - 0.006 * X, 0.004, H, pearl)
arc(
    [c - 0.028 * X, facepos(-159, 19, 4), head + V((-0.119, -0.011, 0.028))],
    0.003,
    H,
    brass,
)
w = group("Beard")
for s in sides:
    for i in range(52):
        a = i / 52
        q = facepos(s * (5 + 81 * a), -111 - 21 * a, 11)
        arc(
            [
                q,
                q + F * 0.019 - Z * 0.021,
                chin + s * (0.046 + a * 0.061) * X - 0.064 * Z - 0.062 * Y,
            ],
            lambda t: 0.0053 * (1 - t**2),
            w,
            pine if i % 4 else whisker,
            12,
            5,
        )
    for i in range(49):
        a = i / 49
        q = facepos(s * (39 + 107 * a), -113 + 26 * a, 8)
        v = chin + s * (0.064 + a * 0.071) * X - 0.091 * Z - 0.117 * Y
        arc(
            [q, q - 0.061 * Y - 0.016 * Z, v + (0.024 * sin(i * 7)) * Z],
            lambda t: 0.004 * (1 - t**2),
            w,
            old if i % 3 else pine2,
            12,
            5,
        )
for j in range(19):
    s = -1 if j % 2 else 1
    v = j / 18
    a = chin + V((s * 0.073 * (1 - v), -0.073 * v, 0.029 * (1 - v)))
    w = group(f"Sprig.{s}" if j < 10 else "Beard")
    b = chin + V(
        (s * (0.181 - 0.159 * v), -0.161 - 0.037 * sin(j * 3), -0.094 - 0.581 * v**1.83)
    )

    def stem(t):
        return a.lerp(b, t) + V((s * 0.014 * sin(9 * t), -0.029 * sin(t * pi), 0))

    tube(stem, lambda t: 0.017 * (1 - t**1.13), w, pine, 23, 7)
    for i in range(27):
        t = (i + rand(-0.37, 0.38)) / 27
        d = stem(t)
        for k in [-1, 1]:
            q = stem(t + 0.11) + k * X * (0.033 - 0.014 * t) + rand(0.019, 0.053) * F
            arc(
                [d, d.lerp(q, 0.43) + 0.006 * k * X, q],
                lambda t: 0.0046 * (1 - t),
                w,
                pine2 if i % 5 else pine,
                4,
                4,
            )
    if j in [1, 3, 7, 10, 15]:
        p = stem(0.721) + F * 0.033
        oval(p, 0.022 * X, 0.024 * Y, 0.039 * Z, old, w)
        for i in range(20):
            d = X * cos(2.397 * i) + Y * sin(2.397 * i)
            oval(
                p + (0.016 + 0.003 * sin(i * pi / 20)) * d + Z * (0.029 - 0.003 * i),
                0.008 * X,
                0.009 * Y,
                0.011 * Z,
                copper if i % 6 else leather,
                w,
                7,
                4,
            )
w = group("Halo")


def rim(t):
    return (
        head + Y * 0.144 + Z * (0.027 + 0.221 * sin(t * pi)) - 0.221 * cos(pi * t) * X
    )


for t, u in [(0.061, 0.636), (0.659, 0.929)]:
    tube(lambda v: rim(t + (u - t) * v), 0.011, w, brass, 37)
for i in range(3, 32):
    t = i / 35
    if 0.616 < t < 0.654:
        continue
    q = rim(t)
    arc(
        [q, rim(t + 0.016) + 0.021 * (q - head - Y * 0.144).normalized()],
        lambda t: 0.009 * (1 - t),
        w,
        brass,
        5,
        6,
    )
for t in [0.061, 0.929]:
    arc([rim(t), rim(t) - Z * 0.41], 0.004, w, copper)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.261, 0.203, 1.279),
            (0.259, 0.221, 1.411),
            (0.271, 0.216, 1.519),
            (0.248, 0.199, 1.608),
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
        uv(419 + 31 * sin(v * tau), 574 - 117 * u),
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


# Thick layered mantle and pearls at the high points of the scalloped edge.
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


for j in range(2):

    def cape(t, v):
        a = tau * v
        r = (
            0.131
            + t**0.7 * (0.284 + j * 0.072)
            + (0.017 + t * 0.011) * sin(13 * a - 3 * t)
            + 0.008 * cos(26 * a)
        )
        return V(
            (
                r * sin(a),
                -0.702 * r * cos(a),
                1.732
                - (0.239 + 0.141 * j) * t
                + 0.034 * sin(13 * a + 5 * t) * t
                - 0.011 * j,
            )
        )

    def mantle(t, v):
        return mix(
            "Chest",
            "Arm." + str(1 if v < 0.5 else -1),
            ease(t) * abs(sin(tau * v)) ** 5 * 0.61,
        )

    grid(
        26,
        156,
        lambda t, v: (
            cape(t, v),
            mantle(t, v),
            uv(339 + 41 * sin(v * 13 * tau), 287 + 131 * t + 104 * j),
        ),
        panel,
    )
    for k in range(84):
        a, b = k / 84, (k + 1) / 84
        arc([cape(1, a), cape(1, b)], 0.005, mantle(1, a), linen, 3)
    if not j:
        for i in range(23):
            bead(cape(1, i / 23), 0.011, mantle(1, i / 23), pearl)
for j in range(3):
    ring(
        root + (0.143 - 0.034 * j) * Z,
        X * 0.279,
        Y * 0.243,
        0.025,
        waist,
        leather if j == 1 else old,
        59,
    )
for j in range(24):
    bead(
        root
        + 0.147 * Z
        + 0.297 * X * cos(tau * j / 24)
        + 0.267 * Y * sin(tau * j / 24),
        0.008,
        waist,
        brass,
    )
c = V((0.077, -0.26, 1.162))
for s in sides:
    box(c + 0.041 * s * Z, 0.062 * X, 0.009 * Y, 0.007 * Z, waist, brass)
    box(c + 0.057 * s * X, 0.007 * X, 0.009 * Y, 0.041 * Z, waist, brass)
c = V((-0.174, -0.237, 1.121))
ring(c, 0.017 * X, 0.024 * Z, 0.006, waist, brass)
w = group("Hem")
box(c - 0.154 * Z - 0.031 * Y, 0.021 * X, 0.009 * Y, 0.141 * Z, w, brass)
box(c - 0.031 * Z + 0.079 * X - 0.031 * Y, 0.081 * X, 0.009 * Y, 0.019 * Z, w, brass)
for j in range(19):
    box(
        c - (0.067 + j * 0.011) * Z - 0.041 * Y - 0.008 * X,
        0.009 * X,
        0.002 * Y,
        0.0014 * Z,
        w,
        old,
    )
for j in range(2):

    def skirt(t, v):
        a = tau * v if j == 0 else (v - 0.5) * 2.1
        r = (
            0.279
            + 0.211 * t
            + 0.023 * sin(24 * a + t * 4)
            + 0.009 * cos(48 * a)
            + 0.014 * j
        )
        return root + V(
            (
                r * sin(a),
                -0.871 * r * cos(a),
                0.066 - (0.849 - 0.11 * j) * t + 0.013 * t * sin(a * 9),
            )
        )

    def swt(t, v):
        a = tau * v if j == 0 else (v - 0.5) * 2.1
        return mix("Root", "Hem" if cos(a) > 0.571 else "Wrap", ease(t / 0.58))

    grid(
        37,
        171 if j == 0 else 87,
        lambda t, v: (
            skirt(t, v),
            swt(t, v),
            uv(307 + 33 * sin(tau * 9 * v) + 143 * j, 723 + 369 * t),
        ),
        panel,
    )
    for i in range(66):
        arc(
            [skirt(1, i / 66), skirt(1, (i + 1) / 66)],
            0.006,
            swt(1, i / 66),
            linen if not j else floss,
            4,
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
        lambda u, v: (boot(u, v), shoe, uv(338 + 31 * sin(v * tau), 1262 + 57 * u)),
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
            248 + 27 * sin(tau * v),
            414 + 147 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (318, 387))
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
    if s < 0:
        arc([h, grip + 0.027 * Y, grip + 0.041 * X], 0.046, w, skin)
        for j in range(4):
            p = grip + Z * (0.026 * j - 0.039)
            arc(
                [
                    p - 0.033 * X,
                    p - 0.049 * Y,
                    p + 0.039 * X - 0.031 * Y,
                    p + 0.037 * X,
                ],
                0.014,
                w,
                skin,
            )
        arc(
            [
                h + 0.031 * X,
                grip + 0.047 * X + 0.046 * Z,
                grip + 0.014 * X + 0.026 * Z - 0.038 * Y,
            ],
            0.017,
            w,
            skin,
        )
    else:
        arc([h, cabin - 0.052 * Z], 0.047, w, skin)
        for j in range(4):
            p = cabin + X * (0.031 * j - 0.046)
            arc(
                [
                    p - 0.051 * Z,
                    p - 0.063 * Y - 0.038 * Z,
                    p - 0.071 * Y + 0.013 * Z,
                    p - 0.059 * Y + 0.037 * Z,
                ],
                0.015,
                w,
                skin,
            )
            oval(p - 0.072 * Y + 0.021 * Z, 0.009 * X, 0.004 * Y, 0.012 * Z, linen, w)
        arc(
            [
                h - 0.044 * X,
                cabin - 0.061 * X + 0.049 * Y,
                cabin - 0.047 * X + 0.073 * Y + 0.041 * Z,
            ],
            0.017,
            w,
            skin,
        )

w = group("Mallet")
p = grip - 0.656 * Z
arc([grip + 0.137 * Z, p], lambda t: 0.028 + 0.011 * t, w, wood, 32, 12)
for i in range(6):
    ring(grip + (0.113 - 0.036 * i) * Z, 0.031 * X, 0.031 * Y, 0.006, w, leather)
for i in range(3):
    q = p + 0.088 * X * (i - 1)
    box(q, 0.044 * X, 0.097 * Y, 0.116 * Z, w, wood if i != 1 else old)
    for j in range(5):
        v = q - 0.098 * Y + 0.016 * X * sin(12 * j + i)
        arc([v - 0.097 * Z, v - 0.009 * X, v + 0.096 * Z], 0.002, w, leather)
for s in sides:
    box(p + 0.119 * s * X, 0.009 * X, 0.101 * Y, 0.117 * Z, w, brass)
    for k in sides:
        for i in range(4):
            bead(
                p + 0.119 * s * X + 0.099 * k * Y + (0.081 - 0.054 * i) * Z,
                0.006,
                w,
                old,
            )
w = group("Bed")
for x in sides:
    for y in sides:
        c = cabin + 0.136 * x * X + 0.076 * y * Y
        box(c + 0.133 * Z, 0.011 * X, 0.011 * Y, 0.143 * Z, w, wood)
        bead(c + 0.289 * Z, 0.016, w, brass)
for j in range(2):
    q = cabin + 0.162 * j * Z
    fw = group("Trundle") if j == 0 else w
    box(q, 0.146 * X, 0.084 * Y, 0.014 * Z, fw, wood)
    oval(q + 0.024 * Z, 0.141 * X, 0.076 * Y, 0.024 * Z, linen, fw)
    oval(q + 0.049 * Z + 0.093 * X, 0.036 * X, 0.061 * Y, 0.016 * Z, pearl, fw)
    for k in range(5):
        c = q + (0.057 * k - 0.114) * X + 0.071 * Y
        arc(
            [
                c - 0.027 * X,
                c - 0.024 * X + 0.108 * Z,
                c + 0.133 * Z,
                c + 0.024 * X + 0.108 * Z,
                c + 0.027 * X,
            ],
            0.0051,
            w,
            leather,
            18,
        )
        box(c + 0.059 * Z, 0.028 * X, 0.003 * Y, 0.057 * Z, w, old)
    for x in sides:
        for y in range(4):
            c = q + 0.134 * x * X + (0.038 * y - 0.057) * Y
            arc(
                [
                    c - 0.017 * Y,
                    c - 0.017 * Y + 0.066 * Z,
                    c + 0.097 * Z,
                    c + 0.017 * Y + 0.066 * Z,
                    c + 0.017 * Y,
                ],
                0.004,
                w,
                leather,
                18,
            )
for s in sides:
    box(
        cabin + (-0.078 + 0.028 * s) * X - 0.092 * Y + 0.106 * Z,
        0.004 * X,
        0.005 * Y,
        0.097 * Z,
        w,
        leather,
    )
for j in range(6):
    box(
        cabin - 0.078 * X - 0.092 * Y + (0.021 + 0.032 * j) * Z,
        0.028 * X,
        0.006 * Y,
        0.004 * Z,
        w,
        leather,
    )
p = cabin + 0.111 * Z + 0.021 * X
oval(p, 0.011 * X, 0.012 * Y, 0.026 * Z, lit, w)
ring(p, 0.013 * X, 0.014 * Y, 0.002, w, brass)
arc([p, p + 0.051 * Z], 0.003, w, old)
mesh.finish("Sanctuary for two")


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
            -0.01 * breath + 0.039 * gather - 0.157 * cast + 0.063 * hit,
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
        + -0.272 * gather
        + 0.349 * cast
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
            -0.113
            + 0.057 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.321 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.057
            + 0.031 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.177 * examine
            - 0.147 * exchange
            + 0.223 * bow,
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
    key(
        "Bed",
        Q(
            Z,
            -0.117 * breath
            + 0.147 * gather
            - 0.119 * cast
            - 0.201 * hit
            - 0.319 * examine,
        ),
    )
    key(
        "Trundle",
        Q(),
        F
        * (
            0.008 * (1 + sin(p))
            + 0.013 * step
            + 0.034 * focus
            + 0.087 * cast
            + 0.051 * hit
            + 0.172 * exchange
        ),
    )
    key(
        "Beard",
        Q(
            X,
            -0.202
            - 0.037 * breath
            - 0.116 * step
            - 0.112 * focus
            - 0.127 * cast
            - 0.171 * hit
            - 0.097 * examine
            - 0.189 * bow,
        )
        @ Q(
            Z,
            0.074 * breath
            + 0.069 * step
            + 0.122 * gather
            + 0.176 * cast
            + 0.071 * hit
            + 0.193 * examine,
        ),
    )
    key(
        "Halo",
        Q(
            Y,
            0.027 * sin(p)
            + 0.074 * step
            - 0.133 * focus
            + 0.083 * cast
            - 0.089 * hit
            - 0.076 * exchange
            + 0.141 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Sprig.{s}",
            Q(
                Y,
                0.063 * cos(phase)
                + 0.129 * step
                - 0.192 * gather
                - 0.251 * cast
                + 0.155 * hit
                - 0.191 * exchange
                + 0.101 * bow,
            ),
        )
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
                    -0.586
                    + 0.021 * sin(phase)
                    - 0.146 * gather
                    + 0.291 * cast
                    - 0.077 * hit
                    - 0.061 * examine,
                    -0.249
                    + 0.131 * step * cos(p)
                    - 0.086 * gather
                    - 0.784 * cast
                    - 0.133 * hit
                    - 0.129 * examine,
                    1.119
                    + 0.016 * breath
                    + 0.091 * step
                    + 0.306 * gather
                    + 0.331 * focus
                    + 0.237 * cast
                    + 0.281 * hit
                    + 0.163 * examine
                    + 0.287 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.057
                + 0.111 * sin(p)
                - 0.063 * gather
                + 0.069 * cast
                + 0.117 * hit
                - 0.073 * examine,
            ) @ Q(
                X,
                -0.071
                + 0.057 * sin(phase)
                + 0.167 * step * cos(p)
                - 1.44 * gather
                - 1.263 * focus
                - 1.316 * cast
                - 0.183 * settle
                - 0.512 * hit
                - 0.227 * exchange
                + 0.037 * bow,
            )
        else:
            target = V(
                (
                    0.413
                    + 0.027 * sin(phase)
                    + 0.117 * gather
                    + 0.169 * cast
                    - 0.107 * hit
                    - 0.139 * examine
                    - 0.085 * bow,
                    -0.393
                    + 0.061 * step * cos(p)
                    - 0.096 * gather
                    + 0.241 * cast
                    - 0.119 * hit
                    - 0.226 * examine
                    - 0.155 * bow,
                    1.257
                    + 0.039 * sin(p)
                    + 0.067 * step
                    + 0.097 * gather
                    - 0.182 * cast
                    + 0.071 * settle
                    + 0.217 * hit
                    + 0.198 * examine
                    + 0.089 * exchange
                    + 0.041 * bow,
                )
            )
            rotation = Q(
                Z,
                0.053 * sin(phase)
                - 0.196 * gather
                + 0.167 * cast
                + 0.136 * hit
                - 0.119 * examine,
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
