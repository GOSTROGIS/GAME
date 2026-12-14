"""Theron Clout • Keeper of the dead commissions. Blender 4.3 -- model.glb."""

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
    "Theron Clout", bpy.data.armatures.new("Black Kiln Compact")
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
rng = random.Random(33671)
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
    elbow = V((s * 0.416, -0.056, 1.334))
    wrist = V((s * 0.529, -0.331, 1.586)) if s < 0 else V((0.513, -0.312, 1.559))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.097 * Y
cup = grip + 0.176 * Z
edge = cup + 0.139 * X - 0.096 * Y
inkpot = arms[1][2] - 0.104 * Y + 0.016 * Z
nib = inkpot + 0.049 * X - 0.053 * Y - 0.071 * Z
joint("Cupboard", grip, cup, "Hand.-1")
joint("Latch", edge, edge + 0.21 * Z, "Cupboard")
joint("Receipt", cup, cup - 0.289 * Z, "Cupboard")
joint("Quill", inkpot, nib, "Hand.1")
joint("Order", nib, nib + 0.281 * Z, "Quill")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = head + 0.091 * s * X
    joint(f"Curl.{s}", p, p + 0.111 * s * X, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/cinder_compact/theron_clout.png"
panel = mesh.front = paint(
    "Keeper of the dead commissions cloth",
    source if source.exists() else base / source.name,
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


skin = finish("Soot shadow", (0.201, 0.067, 0.026))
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
mm = 0.000531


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
    (-211, 141, -45, 163),
    (-151, 161, -35, 174),
    (-111, 166, -29, 193),
    (-77, 187, -11, 211),
    (-45, 192, 1, 219),
    (0, 169, 7, 218),
    (61, 181, 17, 227),
    (121, 178, 23, 221),
    (171, 172, 29, 197),
    (218, 131, 36, 166),
    (255, 89, 39, 113),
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
        66 * g(x, z - 12, 29, 71)
        + 79 * g(x - 4 * side, z + 49, 33, 57)
        + 71 * g(x, z + 95, 29, 31)
        + 46 * g(x - 42, z + 91, 29, 21)
    )
    brow = (
        55 * g(x - 78, z - 51 + 0.27 * (x - 65) + 7 * side, 66, 28)
        - 23 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        41 * g(x - 101, z + 48, 49, 39)
        - 29 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        24 * g(x, z + 143, 64, 37)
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
    p = np.full(x.shape + (3,), (0.447, 0.236, 0.137))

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
    for i in range(14):
        a = rand(11, 174)
        glaze(
            x - a,
            z + 236 - 0.0057 * a * a + rand(-17, 19),
            rand(4, 17),
            rand(3, 17),
            (0.064, 0.046, 0.041),
            rand(0.16, 0.34),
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
    return pigment("Order of the dead", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (16 if k > 0 else 15) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.153, 0.101, 0.071)), s > 0)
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
    center = cornea(0.485 - 0.017 * s, 0.518)[0] + F * 0.001
    oval(
        center,
        X * 0.008,
        Y * 0.00196,
        Z * 0.008,
        finish("Ink", (0.131, 0.049, 0.014), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0044, Y * 0.00114, Z * 0.0047, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00127, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 45 - 3 * s - 0.213 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(96 * u - 48, -143 - 0.0039 * (96 * u - 48) ** 2, 1.52),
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

snow = finish("Ash white", (0.611, 0.476, 0.39))
vellum = finish("Pale scrap", (0.529, 0.341, 0.211))
seal = finish("Old wax", (0.161, 0.019, 0.006), 0.141, 0.217)
red = finish("Crimson quill", (0.327, 0.007, 0.009))
iron = finish("Crown", (0.057, 0.031, 0.023), 0.513, 0.331)
ember = finish("Job for Orik", (0.911, 0.093, 0.006), 0.03, 0.169, 2.41)
for j in range(3):
    for k in [0, 1]:
        tube(
            lambda t: facepos(
                (126 - 11 * j) * (2 * t - 1),
                83 + 23 * j + 8 * sin(11 * t + 2 * j) + 21 * (t - 0.5) ** 2 + 5 * k,
                1.91,
            ),
            lambda t: 0.00117 * sin(pi * t),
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


for s in sides:
    w = group(f"Curl.{s}")
    p = head + 0.079 * s * X
    for i in range(41):
        a = p + V((0.017 * s, rand(-0.053, 0.08), rand(-0.047, 0.063)))
        q = p + V((s * rand(0.116, 0.241), rand(-0.071, 0.061), rand(-0.107, 0.104)))
        tube(
            lambda t: a.lerp(q, t)
            + V(
                (
                    0.016 * sin(12 * t + i),
                    0.021 * cos(9 * t + i),
                    0.029 * sin(11 * t + i),
                )
            ),
            lambda t: 0.009 * (1 - t),
            w,
            snow if i % 3 else whisker,
            26,
            5,
        )
    for i in range(39):
        a = facepos(s * (8 + rand(0, 33)), -119 - rand(0, 8), 4)
        q = facepos(s * rand(87, 126), rand(-199, -147), 7)
        arc(
            [a, a + V((s * 0.017, -0.011, -0.002)), q, q - 0.014 * Y - 0.009 * Z],
            lambda t: 0.0031 * (1 - t),
            H,
            snow if i % 4 else whisker,
            14,
            5,
        )
    for i in range(42):
        p = facepos(s * rand(131, 161), rand(-146, -7), 7)
        arc(
            [p, p - 0.019 * Y - 0.039 * Z, p - 0.009 * Y - 0.046 * Z - 0.021 * s * X],
            lambda t: 0.0038 * sin(pi * t) ** 0.51,
            H,
            snow if i % 3 else whisker,
            12,
            4,
        )
for j in range(9):
    a = (j + 0.5) * tau / 9
    d = X * sin(a) - Y * cos(a)
    n = X * cos(a) + Y * sin(a)
    c = head + d * 0.093 + 0.117 * Z
    box(c, 0.037 * n, 0.021 * d, 0.072 * Z, H, iron)
    bead(c + 0.071 * Z, 0.009, H, brass)
    for i in range(3):
        v = c + d * 0.023 + (0.044 * i - 0.039) * Z
        box(v, 0.031 * n, 0.006 * d, 0.019 * Z, H, wood)
        box(v + d * 0.007, 0.017 * n, 0.003 * d, 0.004 * Z, H, brass)
        bead(v - 0.009 * Z + d * 0.01, 0.003, H, brass)
for j in range(2):
    ring(head + (0.054 + 0.121 * j) * Z, 0.116 * X, 0.116 * Y, 0.006, H, copper, 41)
oval(head + 0.076 * Y - 0.019 * Z, 0.101 * X, 0.069 * Y, 0.103 * Z, whisker, H, 19, 11)
for i in range(86):
    a = rand(-1.6, 1.6)
    p = head + V((0.097 * sin(a), 0.031 + 0.076 * cos(a), 0.061))
    q = p + 0.051 * Y + 0.031 * sin(a) * X - 0.161 * Z
    tube(
        lambda t: p.lerp(q, t)
        + V(
            (
                0.013 * sin(12 * t + a),
                0.039 * sin(3 * t) + 0.013 * sin(14 * t + i),
                0.016 * cos(10 * t + i),
            )
        ),
        lambda t: 0.009 * (1 - t),
        H,
        snow if i % 3 else whisker,
        16,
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
        uv(534 + 13 * sin(v * tau), 653 - 271 * u),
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


def slip(p, d, n, w, width=0.089, l=0.197):
    skew = rand(-0.024, 0.024)
    x, y = rand(328, 393), rand(791, 1217)

    def paper(t, v):
        return (
            p
            + d * (0.012 + 0.034 * t * t + 0.009 * cos(pi * v))
            - 0.997 * Z * (t * l + 0.011 * sin(v * 4) + 0.013 * sin(6 * t))
            + n * ((v - 0.5) * width + skew * t)
        )

    grid(9, 4, lambda t, v: (paper(t, v), w, uv(x + 37 * v, y + 87 * t)), panel)
    if rand(0, 1) < 0.281:
        oval(
            paper(0.741, 0.5) + d * 0.004,
            n * 0.017,
            Z * 0.016,
            d * 0.005,
            seal,
            w,
            8,
            5,
        )


for s in sides:
    p = V((0.009 * s, -0.221, 1.498))
    arc(
        [
            head - 0.11 * Z + 0.139 * s * X,
            head - 0.183 * Z - 0.166 * Y + 0.099 * s * X,
            p,
        ],
        0.0031,
        torso,
        brass,
        22,
    )
    ring(p - 0.016 * Z, 0.017 * X, 0.017 * Z, 0.003, torso, brass)


def jacket(t, v):
    a = 0.271 + v * (tau - 0.542)
    r = 0.213 + 0.076 * t + 0.019 * sin(14 * a) + 0.286 * t**2
    return root + V(
        (r * sin(a), -0.839 * r * cos(a), 0.661 - 1.449 * t + 0.019 * sin(a * 5))
    )


def cw(t, v):
    a = 0.271 + v * (tau - 0.542)
    return mix("Chest", "Hem" if cos(a) > 0.53 else "Wrap", ease((t - 0.341) / 0.317))


grid(
    34,
    126,
    lambda t, v: (jacket(t, v), cw(t, v), uv(488 + 13 * v, 387 + 562 * t)),
    panel,
)
for i in range(13):
    t = 0.876 - 0.071 * i
    m = 17 + int(t * t * 21)
    for j in range(m):
        v = (j + rand(0.133, 0.867)) / m
        a = 0.271 + v * (tau - 0.542)
        d = X * sin(a) - Y * cos(a)
        n = X * cos(a) + Y * sin(a)
        slip(
            jacket(t, v) + 0.012 * d,
            d,
            n,
            cw(t, v),
            rand(0.091, 0.141),
            rand(0.159, 0.233),
        )
for s in sides:
    arc(
        [
            head - 0.193 * Z + 0.123 * s * X,
            head - 0.167 * Z + 0.169 * s * X,
            head - 0.083 * Z + 0.131 * s * X,
        ],
        0.036,
        torso,
        wood,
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
        lambda u, v: (boot(u, v), shoe, uv(391 + 21 * sin(v * tau), 1333 + 117 * u)),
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
            418 + 14 * sin(tau * v),
            563 + 136 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (419, 412))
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
    for i in range(6):
        t = 0.127 * i + 0.103
        for j in range(7):
            v = (j + rand(-0.21, 0.21)) / 7
            d = V((sin(v * tau), cos(v * tau), 0))
            slip(sleeve(t, v), d, d.cross(Z), sw(t), 0.093, rand(0.149, 0.21))
    w = group(f"Hand.{s}")
    p = grip if s < 0 else inkpot
    arc([h, p + 0.019 * Y, p - 0.018 * Z], 0.043, w, tar)
    for j in range(4):
        q = p + (0.024 * j - 0.036) * Z
        arc(
            [
                q + 0.021 * Y + s * 0.029 * X,
                q + s * 0.033 * X - 0.024 * Y,
                q - 0.037 * Y,
                q - s * 0.017 * X - 0.027 * Y,
            ],
            0.012,
            w,
            tar,
        )
        bead(q - 0.048 * Y, 0.004, w, brass)
    arc(
        [
            h - 0.034 * s * X,
            p - 0.042 * s * X + 0.026 * Z,
            p - 0.027 * s * X - 0.024 * Y + 0.027 * Z,
        ],
        0.016,
        w,
        tar,
    )

w = group("Cupboard")
arc([grip - 1.216 * Z, cup], 0.017, w, iron)
for j in range(6):
    ring(grip + (0.113 - 0.263 * j) * Z, 0.026 * X, 0.026 * Y, 0.007, w, copper)
for s in sides:
    box(cup + 0.127 * s * X + 0.11 * Z, 0.01 * X, 0.093 * Y, 0.119 * Z, w, wood)
    box(
        cup + (0.11 + 0.117 * s) * Z,
        0.14 * X,
        0.096 * Y,
        0.009 * Z,
        w,
        iron if s == 1 else wood,
    )
    q = cup + 0.227 * Z - 0.089 * Y
    arc([q + 0.131 * s * X, q + 0.084 * Z], 0.008, w, copper)
    bead(q + 0.091 * Z, 0.011, w, brass)
box(cup + 0.089 * Y + 0.11 * Z, 0.127 * X, 0.011 * Y, 0.101 * Z, w, iron)
for i in range(4):
    c = cup - 0.063 * X - (0.027 if i == 1 else 0.011) * Y + Z * (0.031 + 0.051 * i)
    box(c, 0.054 * X, 0.073 * Y, 0.024 * Z, w, wood)
    box(c - 0.076 * Y, 0.026 * X, 0.002 * Y, 0.006 * Z, w, brass)
    bead(c - 0.078 * Y - 0.013 * Z, 0.004, w, copper)
for i in range(9):
    p = cup + 0.069 * X + 0.013 * Z + V((rand(-0.027, 0.029), rand(-0.061, 0.031), 0))
    arc(
        [p, p + Z * rand(0.049, 0.176) + 0.017 * X], lambda t: 0.021 * (1 - t), w, ember
    )
w = group("Latch")
box(edge - 0.127 * X + 0.112 * Z, 0.127 * X, 0.008 * Y, 0.109 * Z, w, wood)
bead(edge - 0.229 * X - 0.013 * Y + 0.113 * Z, 0.013, w, brass)
for i in range(3):
    c = cup - 0.061 * X - 0.097 * Y + 0.084 * Z

    def receipt(t, v):
        return c + V(
            (
                0.211 * t + 0.056 * v,
                0.039 * sin(14 * t + i) - 0.029 - 0.074 * t,
                -0.27 * t - 0.066 * t * i,
            )
        )

    grid(
        29,
        5,
        lambda t, v: (receipt(t, v), group("Receipt"), uv(373 + 34 * v, 873 + 217 * t)),
        panel,
    )
w = group("Quill")
q = nib + V((-0.197, 0.047, 0.317))
arc([nib, inkpot, q], 0.004, w, brass, 21)
for i in range(32):
    t = i / 32
    p = inkpot.lerp(q, t) - 0.029 * X * sin(pi * t)
    for s in sides:
        arc(
            [
                p,
                p + 0.017 * X * s + 0.014 * Z,
                p + 0.041 * sin(pi * t) * X * s + 0.037 * Z - 0.011 * X,
            ],
            lambda t: 0.008 * (1 - t),
            w,
            red if i % 3 else seal,
            7,
        )
w = group("Order")
for s in sides:

    def order(t, v):
        return nib + V(
            (
                s * 0.119 * sin(11 * t) * t + 0.151 * t + 0.127 * (v - 0.5),
                0.114 * t * cos(11 * t),
                s * 0.561 * t + 0.026 * sin(13 * t),
            )
        )

    grid(51, 9, lambda t, v: (order(t, v), w, uv(371 + 41 * v, 813 + 322 * t)), panel)
    oval(order(0.747, 0.5), 0.027 * X, 0.013 * Y, 0.026 * Z, seal, w)
mesh.finish("Every week another")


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
        + -0.317 * gather
        + 0.331 * cast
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
            0.051
            - 0.077 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.499 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.263 * examine
            - 0.147 * exchange
            + 0.319 * bow,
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
    key("Cupboard", Q())
    key(
        "Latch",
        Q(
            Z,
            0.749
            + 0.169 * breath
            + 0.337 * step
            + 0.419 * gather
            + 1.871 * cast
            + 0.717 * hit
            + 1.478 * examine
            + 0.813 * bow,
        ),
    )
    key(
        "Receipt",
        Q(
            X,
            -0.163 * sin(p)
            - 0.323 * step
            - 0.511 * gather
            + 0.421 * cast
            + 0.161 * hit
            - 0.441 * exchange,
        ),
    )
    key(
        "Order",
        Q(
            Z,
            0.176 * sin(2 * p)
            - 0.227 * step
            - 0.526 * gather
            + 0.219 * cast
            + 0.411 * hit
            - 0.677 * examine,
        ),
    )
    key(
        "Quill",
        Q(
            Y,
            0.106 * sin(p)
            + 0.161 * step
            - 0.137 * gather
            - 0.211 * cast
            + 0.267 * hit
            + 0.319 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Curl.{s}",
            Q(
                Y,
                s
                * (
                    0.097 * cos(phase)
                    + 0.181 * step
                    - 0.217 * gather
                    + 0.279 * cast
                    + 0.311 * hit
                    - 0.171 * exchange
                    + 0.287 * bow
                ),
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
                    -0.563
                    + 0.026 * sin(phase)
                    - 0.193 * gather
                    + 0.233 * cast
                    - 0.139 * hit
                    + 0.184 * examine,
                    -0.367
                    + 0.039 * step * cos(p)
                    + 0.166 * gather
                    - 0.693 * cast
                    - 0.136 * hit
                    - 0.189 * examine,
                    1.539
                    + 0.033 * sin(phase)
                    + 0.079 * step
                    + 0.231 * gather
                    - 0.037 * cast
                    - 0.079 * hit
                    + 0.161 * examine
                    - 0.039 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.089
                + 0.029 * sin(phase)
                - 0.233 * gather
                + 0.157 * cast
                + 0.141 * hit
                + 0.141 * examine,
            ) @ Q(
                X,
                0.037
                + 0.083 * breath
                + 0.062 * step
                - 0.437 * gather
                + 1.411 * cast
                + 0.241 * hit
                + 0.079 * examine
                + 0.271 * bow,
            )
        else:
            target = V(
                (
                    0.557
                    + 0.061 * sin(phase)
                    - 0.173 * gather
                    + 0.117 * cast
                    - 0.179 * hit
                    - 0.394 * examine
                    - 0.187 * bow,
                    -0.316
                    + 0.139 * step * cos(p)
                    - 0.237 * gather
                    + 0.234 * cast
                    - 0.191 * hit
                    - 0.303 * examine
                    - 0.261 * bow,
                    1.533
                    + 0.037 * sin(p)
                    + 0.071 * step
                    + 0.111 * gather
                    - 0.204 * cast
                    + 0.073 * settle
                    + 0.163 * hit
                    + 0.117 * examine
                    + 0.069 * exchange
                    - 0.011 * bow,
                )
            )
            rotation = Q(
                Z,
                0.151 * sin(phase)
                - 0.179 * gather
                + 0.271 * cast
                + 0.191 * hit
                - 0.116 * examine,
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
