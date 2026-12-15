"""Ansel Pry • Battlefield gleaner. Blender 4.3 -- model.glb."""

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
    "Ansel Pry", bpy.data.armatures.new("Company of Unclaimed Dead")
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
rng = random.Random(91267)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.029))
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
    elbow = V((s * 0.471, 0.007, 1.313))
    wrist = V((s * 0.529, -0.357, 1.491)) if s < 0 else V((0.509, -0.176, 1.105))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.099 * Y
tie = arms[1][2] - 0.087 * Y - 0.051 * Z
boxp = chest + 0.364 * Y + 0.131 * Z
joint("Pole", grip, grip + 0.467 * Z, "Hand.-1")
joint("Tie", tie, tie - 0.053 * Z, "Hand.1")
for s in sides:
    joint("Slipper" if s < 0 else "Clog", tie, tie + 0.107 * s * X - 0.331 * Z, "Tie")
joint("Chestbox", boxp, boxp + 0.619 * Z, "Chest")
joint("Letter", boxp + 0.497 * Z, boxp + 0.633 * Z, "Chestbox")
joint("Satchel", root - 0.243 * X, root - 0.331 * X - 0.276 * Z, "Root")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/grave_tithe/ansel_pry.png"
panel = mesh.front = paint(
    "Battlefield gleaner cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.414, 0.203, 0.116))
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
mm = 0.000519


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
    (-211, 149, -47, 163),
    (-151, 167, -31, 174),
    (-111, 169, -24, 193),
    (-77, 187, -11, 211),
    (-45, 179, 1, 219),
    (0, 173, 7, 218),
    (61, 181, 17, 227),
    (121, 177, 22, 221),
    (171, 181, 29, 197),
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
        67 * g(x, z - 12, 29, 71)
        + 74 * g(x - 4 * side, z + 49, 33, 57)
        + 57 * g(x, z + 86, 29, 19)
        + 46 * g(x - 42, z + 91, 29, 21)
    )
    brow = (
        51 * g(x - 78, z - 51 - 0.11 * (x - 65) + 7 * side, 66, 28)
        - 23 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        47 * g(x - 101, z + 48, 49, 39)
        - 24 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        31 * g(x, z + 143, 64, 37)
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
    p = np.full(x.shape + (3,), (0.577, 0.337, 0.227))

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
    return pigment("Windchill", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (13 if k > 0 else 9.7) * sin(pi * u), 3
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
    center = cornea(0.485 - 0.017 * s, 0.588)[0] + F * 0.00045
    oval(
        center,
        X * 0.0081,
        Y * 0.00196,
        Z * 0.0081,
        finish("Ink", (0.048, 0.141, 0.179), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0046, Y * 0.00114, Z * 0.0047, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 37 + 9 * s + 0.013 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(96 * u - 48, -143 - 0.0033 * (96 * u - 48) ** 2, 1.52),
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

red = finish("November wind", (0.331, 0.079, 0.039))


def throat(t, v):
    a = v * tau
    r = 0.062 + 0.031 * (1 - t) ** 5 + 0.011 * t * t + 0.005 * cos(4 * a + 5 * t)
    return head + V(
        (r * sin(a), 0.006 - r * cos(a) - 0.009 * sin(t * 5), 0.329 * t - 0.371)
    )


grid(37, 53, lambda t, v: (throat(t, v), torso, (t, v)), red)
for i in range(3):
    tube(
        lambda v: throat(0.451 + 0.034 * i + 0.011 * cos(v * tau), v),
        0.0016,
        torso,
        blush,
        39,
        5,
    )
for s in sides:
    arc(
        [throat(0.883, 0.244 * s), throat(0.513, 0.117 * s), throat(0.186, 0.063 * s)],
        lambda t: 0.007 + 0.003 * sin(pi * t),
        torso,
        red,
        19,
        8,
    )
iron = finish("Kettle", (0.044, 0.037, 0.033), 0.641, 0.417)
frost = finish("White satin", (0.619, 0.481, 0.326), 0.319, 0.281)
wax = finish("Sealing wax", (0.303, 0.019, 0.011))
paper = finish("Field letter", (0.5, 0.388, 0.257))
for s in sides:
    for j in range(4):
        tube(
            lambda t: facepos(s * (109 + 51 * t), -7 - 5 * j - 6 * j * t, 1.69),
            lambda t: 0.00089 * sin(pi * t),
            H,
            fold,
            14,
            4,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (52 + 19 * j + 29 * t + 7 * sin(4 * t)), -93 - 95 * t + 17 * j, 2
            ),
            lambda t: 0.0014 * sin(pi * t),
            H,
            blush if j else fold,
            17,
            4,
        )
    for i in range(97):
        a = facepos(s * rand(7, 121), rand(-213, -183), 2)
        arc([a, a + F * 0.004 - Z * rand(0.003, 0.013)], 0.00081, H, whisker, 3, 4)
    for i in range(34):
        p = head + V((s * 0.083, rand(-0.071, 0.099), 0.093))
        tube(
            lambda t: p
            + V(
                (
                    s * 0.026 * sin(7 * t + i) + s * 0.023 * t,
                    0.016 * sin(9 * t + i),
                    -0.147 * t,
                )
            ),
            lambda t: 0.0061 * (1 - t),
            H,
            whisker if i % 2 else floss,
            19,
            5,
        )
    arc(
        [
            head + s * 0.103 * X,
            head + s * 0.073 * X - 0.091 * Z - 0.049 * Y,
            head - 0.139 * Z - 0.093 * Y,
        ],
        0.007,
        H,
        leather,
    )
c = head + 0.131 * Z
oval(c, X * 0.137, Y * 0.139, Z * 0.094, iron, H, 37, 19)


def helm(t, v):
    a = v * tau
    r = 0.101 + 0.109 * t
    return c + V((r * sin(a), -r * cos(a), 0.021 - 0.053 * t + 0.029 * sin(a + 0.69)))


grid(12, 61, lambda t, v: (helm(t, v), H, (t, v)), iron)
for j in [0, 1]:
    tube(lambda t: helm(j, t), 0.007, H, copper, 61)
for i in range(21):
    bead(helm(0.236, i / 21), 0.006, H, brass)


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
        uv(497 + 31 * sin(v * tau), 589 - 182 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.349 * t - 0.382)),
        torso,
        (t, v),
    ),
    skin,
)


for s in sides:
    for i in range(12):
        tube(
            lambda t: jerkin(0.143 + 0.817 * t, i * tau / 12 + s * t * 1.739, 0.009),
            0.0024,
            torso,
            wood,
            26,
        )
    arc(
        [
            boxp + s * 0.221 * X + 0.337 * Z,
            head + s * 0.173 * X - 0.337 * Z,
            jerkin(0.713, s * 0.947, 0.049),
            jerkin(0.247, s * 1.197, 0.027),
        ],
        0.029,
        torso,
        leather,
    )
for i in range(3):
    p = jerkin(0.437 + 0.136 * i, 0, 0.021)
    arc([p - 0.036 * X, p + 0.036 * X], 0.006, torso, leather)
    bead(p + 0.029 * X, 0.011, torso, copper)
for j in range(2):
    tube(lambda t: jerkin(0.147 + 0.036 * j, tau * t, 0.013), 0.019, waist, wood, 61)
for i in range(7):
    p = root + V((0.046 * (i - 3), -0.239, 0.029 + 0.004 * (i - 3) ** 2))
    box(p, 0.02 * X, 0.02 * Y, 0.02 * Z, waist, paper)
    for j in range(i % 6 + 1):
        bead(
            p
            - 0.021 * Y
            + X * (0.014 * (j % 2) - 0.007)
            + Z * (0.011 * (j // 2) - 0.011),
            0.0036,
            waist,
            sable,
        )


def tunic(t, v):
    a = tau * v
    return root + V(
        (
            (0.241 + 0.116 * t) * sin(a),
            -(0.196 + 0.086 * t) * cos(a),
            0.111 - 0.336 * t + 0.029 * t * sin(a * 11),
        )
    )


grid(
    18,
    61,
    lambda t, v: (
        tunic(t, v),
        mix("Root", "Hem" if cos(v * tau) > 0 else "Wrap", ease(t)),
        uv(534 + 41 * sin(v * tau), 734 + 87 * t),
    ),
    panel,
)
w = group("Chestbox")
for i in range(6):
    p = boxp + 0.077 * i * Z
    box(p, 0.359 * X, 0.159 * Y, 0.037 * Z, w, wood if i % 2 else leather)
for s in sides:
    q = boxp + s * 0.227 * X + 0.173 * Y + 0.181 * Z
    box(q, 0.027 * X, 0.017 * Y, 0.241 * Z, w, iron)
    for i in range(9):
        bead(q + Y * 0.016 + (0.051 * i - 0.191) * Z, 0.007, w, brass)
for i in range(16):
    q = boxp + V((rand(-0.277, 0.277), rand(-0.119, 0.119), 0.413))
    arc([q, q + rand(0.091, 0.191) * Z + 0.041 * X], 0.031, w, paper)
w = group("Letter")
for i in range(3):
    q = boxp + V((0.17 * (i - 1), 0.167, 0.417 + 0.061 * sin(i * 9)))
    box(q, 0.079 * X, 0.011 * Y, 0.054 * Z, w, paper)
    for s in sides:
        arc(
            [q + 0.011 * Y + s * 0.076 * X + 0.044 * Z, q + 0.014 * Y],
            0.002,
            w,
            whisker,
        )
    bead(q + 0.017 * Y, 0.013, w, wax)
w = group("Satchel")
p = root - 0.261 * X - 0.189 * Y - 0.113 * Z
textile(p, X * 0.15, Y * 0.101, Z * 0.176, w, (344, 768))
for j in range(5):
    q = p + (0.039 * j - 0.091) * X + 0.123 * Z
    box(q, 0.016 * X, 0.061 * Y, 0.109 * Z, w, wood if j % 2 else paper)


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
        lambda u, v: uv(381 + 19 * sin(v * tau), 947 + 129 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(327 + 19 * sin(v * tau), 1281 + 163 * u)),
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
            354 + 21 * sin(tau * v),
            489 + 86 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (369, 414))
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
        arc([h, grip + 0.019 * Y, grip + 0.017 * X], 0.046, w, skin)
        for j in range(4):
            p = grip + Z * (0.026 * j - 0.039)
            arc(
                [
                    p - 0.031 * X,
                    p - 0.046 * Y,
                    p + 0.029 * X - 0.033 * Y,
                    p + 0.031 * X,
                ],
                0.014,
                w,
                skin,
            )
        arc(
            [
                h + 0.029 * X,
                grip + 0.039 * X + 0.046 * Z,
                grip + 0.013 * X + 0.026 * Z - 0.039 * Y,
            ],
            0.017,
            w,
            skin,
        )
    else:
        arc([h, tie], 0.043, w, skin)
        for i in range(4):
            p = tie + (0.023 * i - 0.034) * X
            arc([p + 0.043 * Z, p - 0.039 * Y, p - 0.041 * Z], 0.014, w, skin)
        arc(
            [h - 0.031 * X, tie - 0.056 * X, tie - 0.017 * X - 0.049 * Y],
            0.017,
            w,
            skin,
        )
    for i in range(4):
        tube(lambda t: sleeve(0.716 + 0.047 * i, t), 0.015, group(lower), wood, 24)


def slipper(c, w, pale):
    m = frost if pale else tar
    oval(c, 0.147 * X, 0.068 * Y, 0.047 * Z, m, w, 23, 12)
    oval(c - 0.039 * Z, 0.149 * X, 0.069 * Y, 0.014 * Z, leather, w, 23, 9)
    oval(c + 0.062 * X + 0.023 * Z, 0.067 * X, 0.063 * Y, 0.054 * Z, m, w)
    oval(c + 0.061 * X + 0.062 * Z, 0.051 * X, 0.047 * Y, 0.027 * Z, wood, w)
    for i in range(3):
        p = c + 0.063 * X + 0.046 * Z + 0.026 * (i - 1) * Y
        q = p + 0.116 * Z + (0.019 * i - 0.011) * X
        arc([p, q], 0.016, w, paper)
        ring(q, 0.013 * X, 0.013 * Y, 0.002, w, whisker)
    if pale:
        p = c - 0.043 * Y + 0.041 * Z
        for s in sides:
            ring(p + s * 0.021 * X, 0.023 * X + 0.01 * s * Z, 0.013 * Z, 0.005, w, wax)
            arc(
                [
                    p,
                    p - 0.039 * Y + s * 0.017 * X,
                    p - 0.047 * Y - 0.127 * Z + 0.013 * s * X,
                ],
                0.007,
                w,
                wax,
            )
        bead(p, 0.011, w, wax)
        for i in range(14):
            a = i * 0.39
            bead(
                c - 0.079 * X + V((0.037 * sin(a), 0.036 * cos(a), 0.042)),
                0.004,
                w,
                brass,
            )


w = group("Pole")
arc([grip - 1.207 * Z, grip + 0.331 * Z], 0.023, w, wood)
p = grip + 0.317 * Z
arc([p - 0.081 * Z, p], 0.037, w, iron)
for i in range(4):
    d = V((cos(i * tau / 4), sin(i * tau / 4), 0))
    q = p + 0.039 * d
    arc(
        [
            p,
            q + 0.094 * Z,
            q + 0.091 * d + 0.173 * Z,
            q + 0.159 * d + 0.143 * Z,
            q + 0.183 * d + 0.054 * Z,
        ],
        lambda t: 0.017 * (1 - t * t),
        w,
        iron,
        22,
        8,
    )
    bead(p + 0.034 * d, 0.009, w, brass)
bead(tie, 0.019, group("Tie"), leather)
for s in sides:
    w = group("Slipper" if s < 0 else "Clog")
    c = tie + 0.143 * s * X - 0.371 * Z
    slipper(c, w, s < 0)
    for j in sides:
        arc([tie, c + 0.036 * Z + j * 0.071 * X], 0.005, w, wood)
mesh.finish("Seven officers")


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
        + -0.261 * gather
        + 0.386 * cast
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
            0.193
            + 0.081 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.811 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.231
            + 0.061 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.377 * examine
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
    key("Pole", Q())
    key("Tie", Q())
    key(
        "Chestbox",
        Q(
            Y,
            0.037 * breath
            + 0.051 * step
            - 0.061 * gather
            + 0.089 * cast
            + 0.113 * hit
            - 0.141 * examine,
        ),
    )
    key(
        "Letter",
        Q(
            X,
            0.137 * breath
            + 0.201 * step
            + 0.317 * gather
            + 0.197 * cast
            + 0.113 * hit
            - 0.217 * examine,
        ),
        Z * (0.037 * cast + 0.031 * exchange),
    )
    key(
        "Satchel",
        Q(
            Y,
            0.041 * breath
            + 0.116 * step
            + 0.131 * gather
            - 0.121 * cast
            + 0.113 * hit
            - 0.119 * examine,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            "Slipper" if s < 0 else "Clog",
            Q(
                Y,
                -s
                * (
                    0.093
                    + 0.037 * sin(phase)
                    + 0.071 * step
                    + 0.057 * gather
                    + 0.411 * cast
                    + 0.136 * hit
                    + 0.367 * exchange
                ),
            )
            @ Q(
                X,
                0.131 * sin(phase)
                + 0.211 * step * cos(p)
                - 0.237 * gather
                + 0.196 * cast
                + 0.171 * hit
                - 0.236 * exchange,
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
                    -0.506
                    + 0.039 * sin(phase)
                    - 0.111 * gather
                    + 0.171 * cast
                    - 0.109 * hit
                    + 0.031 * examine,
                    -0.363
                    + 0.139 * step * cos(p)
                    + 0.227 * gather
                    - 0.793 * cast
                    - 0.117 * hit
                    - 0.179 * examine,
                    1.517
                    + 0.027 * sin(phase)
                    + 0.071 * step
                    + 0.229 * gather
                    - 0.111 * cast
                    - 0.056 * hit
                    + 0.121 * examine
                    - 0.029 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.087
                + 0.061 * sin(phase)
                - 0.213 * gather
                + 0.121 * cast
                + 0.14 * hit
                + 0.041 * examine,
            ) @ Q(
                X,
                0.067
                + 0.071 * breath
                + 0.131 * step
                - 0.531 * gather
                + 1.533 * cast
                + 0.239 * hit
                + 0.099 * examine
                + 0.149 * bow,
            )
        else:
            target = V(
                (
                    0.603
                    + 0.041 * sin(phase)
                    - 0.093 * gather
                    + 0.087 * cast
                    - 0.103 * hit
                    - 0.391 * examine
                    - 0.121 * bow,
                    -0.219
                    + 0.131 * step * cos(p)
                    - 0.279 * gather
                    + 0.113 * cast
                    - 0.179 * hit
                    - 0.519 * examine
                    - 0.227 * bow,
                    1.196
                    + 0.061 * sin(p)
                    + 0.079 * step
                    + 0.197 * gather
                    - 0.087 * cast
                    + 0.137 * settle
                    + 0.193 * hit
                    + 0.421 * examine
                    + 0.216 * exchange
                    - 0.066 * bow,
                )
            )
            rotation = Q(
                Z,
                0.076 * sin(phase)
                - 0.121 * gather
                + 0.171 * cast
                + 0.131 * hit
                - 0.193 * examine,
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
