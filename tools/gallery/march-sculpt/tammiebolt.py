"""Tammie Bolt • Keeper of dry sheets. Blender 4.3 -- model.glb."""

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
    "Tammie Bolt", bpy.data.armatures.new("Mothers of the Ebb")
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
rng = random.Random(15719)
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
    elbow = V((s * 0.411, 0.013, 1.303))
    wrist = V((s * 0.529, -0.207, 1.023)) if s < 0 else V((0.569, -0.327, 1.414))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.097 * Y - 0.031 * Z
sheet = arms[1][2] - 0.123 * Y + 0.061 * Z
prow = head + 0.246 * Z
joint("Iron", grip, grip - 0.247 * Z, "Hand.-1")
joint("Linen", sheet, sheet + 0.191 * Z, "Hand.1")
joint("Stack", sheet + 0.19 * Z, sheet + 0.667 * Z, "Linen")
joint("Vessel", prow, prow + 0.091 * Z, "Head")
joint("Veil", sheet - 0.199 * X, sheet - 0.199 * X - 0.433 * Z, "Linen")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for i in range(6):
    p = sheet + V((-0.169 + 0.117 * (i % 2), -0.191, 0.541 - 0.119 * i))
    joint(f"Drowned.{i}", p, p - 0.113 * Z, "Stack" if i < 3 else "Veil")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/tide_mothers/tammie_bolt.png"
panel = mesh.front = paint(
    "Keeper of dry sheets cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.149, 0.051, 0.019))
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
mm = 0.000513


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
    (-269, 72, -85, 103),
    (-246, 106, -56, 139),
    (-211, 139, -39, 159),
    (-151, 164, -29, 179),
    (-111, 174, -19, 193),
    (-77, 181, -11, 208),
    (-45, 181, -4, 214),
    (0, 177, 3, 218),
    (61, 181, 17, 227),
    (121, 181, 22, 221),
    (171, 173, 29, 197),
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
        32 * g(x, z - 12, 23, 76)
        + 61 * g(x - 4 * side, z + 49, 31, 54)
        + 57 * g(x, z + 77, 39, 24)
        + 49 * g(x - 45, z + 89, 33, 24)
    )
    brow = (
        34 * g(x - 73, z - 51 + 0.21 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        19 * g(x - 103, z + 48, 61, 53)
        + 9 * g(x - 111, z + 113, 49, 67)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        41 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 27 * g(x, z + 161, 43, 16)
    )
    chin = (
        29 * g(x, z + 219, 69, 39)
        + 13 * g(x, z + 241, 91, 28)
        - 6 * g(x, z + 190, 53, 11)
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


redrim = finish("Six sleepless nights", (0.374, 0.029, 0.013))


def complexion():
    z, x = np.mgrid[-281:283:626j, -197:197:492j]
    p = np.full(x.shape + (3,), (0.379, 0.207, 0.131))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.429, 0.189, 0.121), 0.71)
    glaze(u - 82, z + 19, 49, 23, (0.344, 0.044, 0.026), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.547, 0.257, 0.161), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.528, 0.257, 0.173), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.449, 0.232, 0.183), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(119):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Veil Coast vigil", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (16 if k > 0 else 9) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.147, 0.113, 0.097)), s > 0)
    for k in [-1, 1]:
        tube(
            lambda u: lid(u, k),
            lambda u: (0.0016 if k > 0 else 0.00091) * sin(pi * u) ** 0.55,
            H,
            redrim,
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
    center = cornea(0.485 + 0.007 * s, 0.581)[0] + F * 0.00045
    oval(
        center,
        X * 0.0086,
        Y * 0.00196,
        Z * 0.0086,
        finish("Ink", (0.041, 0.016, 0.006), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0042, Y * 0.00114, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.0011, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 42 + 3 * s - 0.163 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(96 * u - 48, -143 - 0.0025 * (96 * u - 48) ** 2, 1.52),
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

tow = finish("Sea tow", (0.454, 0.311, 0.184), 0.016, 0.811)
storm = finish("Cloud", (0.021, 0.016, 0.014), 0.031, 0.463)
grey = finish("White streak", (0.313, 0.239, 0.211), 0.031, 0.491)
iron = finish("Iron of the Ebb", (0.093, 0.051, 0.019), 0.66, 0.274)
ember = finish("Dry charcoal", (0.93, 0.139, 0.017), 0.01, 0.157, 1.63)
shade = finish("Wet outline", (0.079, 0.069, 0.059), 0.016, 0.32)
sea = finish("Veil Coast", (0.011, 0.047, 0.041))
for j in range(3):
    tube(
        lambda t: facepos(-96 + 192 * t, 87 + j * 19 + 6 * cos(11 * t), 1.19),
        lambda t: 0.00079 * sin(pi * t),
        H,
        fold,
        23,
        5,
    )
for s in sides:
    ear = pt(s * 174, 0, -102)
    ring(ear - 0.033 * Z, 0.014 * X, 0.024 * Z, 0.0029, H, brass)
    p = facepos(s * 47, -91, 6)
    oval(p, 0.006 * X, 0.002 * Y, 0.003 * Z, fold, H)
    for i in range(3):
        tube(
            lambda t: facepos(s * (126 + 34 * t), -4 - 9 * i - 11 * i * t, 1.77),
            lambda t: 0.0011 * sin(pi * t),
            H,
            fold,
            14,
            4,
        )
    tube(
        lambda t: facepos(s * (11 + 8 * t + 4 * sin(t * 7)), 44 + 61 * t, 2.14),
        0.00099,
        H,
        fold,
        16,
        4,
    )
oval(head + 0.058 * Z + 0.033 * Y, 0.106 * X, 0.089 * Y, 0.098 * Z, storm, H)
oval(head + 0.151 * Z + 0.021 * Y, 0.076 * X, 0.073 * Y, 0.094 * Z, storm, H)
for j in range(11):
    h = j / 11
    for k in range(3):

        def plait(t):
            a = t * tau
            r = 0.111 - 0.063 * h + 0.006 * cos(24 * a + k * tau / 3)
            return head + V(
                (
                    r * sin(a),
                    0.011 - r * cos(a),
                    0.019
                    + 0.206 * h
                    + 0.077 * cos(a) * (1 - h)
                    + 0.007 * sin(24 * a + k * tau / 3),
                )
            )

        tube(plait, 0.011, H, grey if j + k == 1 else storm, 139, 5)
w = group("Vessel")
p = prow + 0.017 * Y
arc(
    [
        p - 0.046 * X + 0.019 * Z,
        p - 0.021 * X,
        p + 0.017 * X,
        p + 0.049 * X + 0.024 * Z,
    ],
    lambda t: 0.009 * sin(pi * t),
    w,
    brass,
)
for s in sides:
    q = p + 0.014 * s * X
    arc([q, q + Z * (0.057 + 0.011 * s)], 0.002, w, brass)
    grid(
        9,
        9,
        lambda t, v: (
            q
            + V(
                (
                    (v - 0.5) * 0.027 * t,
                    -0.006 * sin(pi * t),
                    (0.057 + 0.011 * s) * (1 - 0.811 * t),
                )
            ),
            w,
            (t, v),
        ),
        brass,
    )
oval(head + 0.082 * Y - 0.021 * Z, 0.081 * X, 0.053 * Y, 0.093 * Z, storm, H)
for j in range(13):
    p = head + V((0.081 * sin(pi * (j / 12 - 0.5)), 0.089, 0.013))
    q = head + V((0.089 * sin(pi * (j / 12 - 0.5)), 0.061, -0.091))
    arc([p, p + 0.027 * Y - 0.019 * Z, q], 0.012, H, storm if j % 4 else grey)
for k in [-1, 1]:
    tube(
        lambda t: facepos(
            117 * t - 58, -146 - 0.0023 * (117 * t - 58) ** 2 + 9 * k * sin(pi * t), 4
        ),
        lambda t: 0.0029 * sin(pi * t),
        H,
        finish("Salt lip" + str(k), (0.171, 0.046, 0.033)),
        26,
        7,
    )
tube(
    lambda t: facepos(117 * t - 58, -146 - 0.0023 * (117 * t - 58) ** 2, 5),
    lambda t: 0.00126 * sin(pi * t),
    H,
    fold,
    31,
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
        uv(489 + 16 * sin(v * tau), 452 - 111 * u),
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


def twist(fn, w, r):
    for j in range(3):
        tube(
            lambda t: fn(t)
            + r
            * 0.497
            * V(
                (
                    sin(116 * t + j * tau / 3),
                    cos(116 * t + j * tau / 3),
                    sin(116 * t + j * tau / 3),
                )
            ),
            0.59 * r,
            w,
            tow,
            151,
            5,
        )


for j in range(9):
    tube(
        lambda t: jerkin(0.27 + 0.623 * t, (j - 4) * 0.321, 0.011),
        0.0016,
        torso,
        brass,
        31,
        5,
    )
for s in sides:
    tube(lambda t: jerkin(0.291 + 0.666 * t, s * 0.043, 0.014), 0.004, torso, brass, 31)
    for j in range(21):
        bead(jerkin(0.301 + j * 0.031, s * 0.093, 0.018), 0.004, torso, brass)
grid(
    9,
    45,
    lambda t, v: (
        head + V((0.083 * sin(v * tau), -0.091 * cos(v * tau), -0.211 + 0.087 * t)),
        torso,
        (t, v),
    ),
    sea,
)
ring(head - 0.124 * Z, X * 0.083, Y * 0.091, 0.004, torso, brass, 39)
for j in range(4):
    twist(lambda t: jerkin(0.148 + 0.044 * j, t * tau, 0.021), waist, 0.026)
for j in range(4):
    ring(
        root - 0.232 * Y + 0.111 * Z - 0.041 * X,
        0.067 * X + 0.016 * j * Z,
        0.046 * Z,
        0.009,
        waist,
        tow,
    )


def skirt(t, v):
    a = tau * v
    r = 0.23 + 0.171 * t + 0.023 * sin(24 * a + 4 * t)
    return root + V(
        (r * sin(a), -0.931 * r * cos(a), 0.127 - 0.934 * t + 0.029 * t * cos(11 * a))
    )


def swt(t, v):
    return mix("Root", "Hem" if cos(tau * v) > 0.47 else "Wrap", ease(t / 0.59))


grid(
    41,
    176,
    lambda t, v: (
        skirt(t, v),
        swt(t, v),
        uv(494 + 21 * sin(11 * v * tau), 743 + 513 * t),
    ),
    panel,
)
for j in range(6):

    def train(t, v):
        a = (j + v + 0.561) * tau / 7
        r = 0.267 + 0.191 * t + 0.218 * t**6 + 0.023 * sin(22 * v + t)
        return root + V(
            (
                r * sin(a),
                -0.924 * r * cos(a),
                0.084 - 0.853 * t + 0.041 * cos(14 * v) * t,
            )
        )

    def tw(t, v):
        return swt(t, (j + v + 0.561) / 7)

    grid(
        28,
        28,
        lambda t, v: (train(t, v), tw(t, v), uv(378 + 46 * v, 805 + 198 * t)),
        panel,
    )
    for v in [0, 1]:
        tube(lambda t: train(t, v), 0.004, lambda t: tw(t, v), tow, 27)
twist(
    lambda t: root
    + V((-0.037 - 0.093 * sin(4 * t), -0.247 - 0.172 * t, 0.156 - 0.483 * t)),
    group("Hem"),
    0.024,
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
        lambda u, v: uv(511 + 21 * sin(v * tau), 902 + 227 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(421 + 13 * sin(v * tau), 1339 + 51 * u)),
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
            331 + 19 * sin(tau * v),
            371 + 186 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (384, 388))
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
        arc([h, grip + 0.029 * Y, grip], 0.046, w, skin)
        for j in range(4):
            p = grip + X * (0.027 * j - 0.041)
            arc(
                [
                    p + 0.013 * Y + 0.039 * Z,
                    p - 0.033 * Y + 0.027 * Z,
                    p - 0.037 * Y - 0.017 * Z,
                    p - 0.011 * Y - 0.027 * Z,
                ],
                0.014,
                w,
                skin,
            )
            for k in range(2):
                ring(
                    p - 0.036 * Y + Z * (0.013 * k - 0.001),
                    X * 0.014,
                    Y * 0.014,
                    0.0026,
                    w,
                    brass,
                    16,
                )
        arc(
            [h + 0.029 * X, grip + 0.056 * X + 0.046 * Z, grip + 0.049 * X - 0.014 * Z],
            0.017,
            w,
            skin,
        )
    else:
        arc([h, sheet - 0.044 * Z, sheet - 0.111 * Y - 0.039 * Z], 0.049, w, skin)
        for j in range(4):
            p = sheet + (0.031 * j - 0.046) * X
            arc(
                [
                    p - 0.069 * Y - 0.021 * Z,
                    p - 0.131 * Y - 0.041 * Z,
                    p - 0.173 * Y + 0.021 * Z,
                    p - 0.179 * Y + 0.061 * Z,
                ],
                0.015,
                w,
                skin,
            )
            for k in range(2):
                ring(
                    p - (0.154 + 0.007 * k) * Y + Z * (0.013 * k - 0.009),
                    X * 0.016,
                    Y * 0.016 + 0.008 * Z,
                    0.003,
                    w,
                    brass,
                    16,
                )
        arc(
            [h - 0.039 * X, sheet - 0.081 * X, sheet - 0.104 * X + 0.046 * Z],
            0.017,
            w,
            skin,
        )
    for i in range(8):
        tube(lambda t: sleeve(t, i / 8), 0.009, sw, sea, 29)
    for i in range(4):
        tube(
            lambda t: sleeve(0.877 + 0.023 * i, t),
            0.013,
            group(lower),
            sea if i % 3 else brass,
            27,
        )

w = group("Iron")
c = grip - 0.237 * Z
ring(grip - 0.074 * Z, X * 0.079, Z * 0.076, 0.011, w, iron)
ring(grip - 0.071 * Z, X * 0.072, Z * 0.071, 0.005, w, brass)


def foot(t, v):
    a = v * tau
    return c + V(
        (0.151 * sin(a), -0.091 * cos(a) * (1 - 0.351 * sin(a)), 0.136 * (t - 0.5))
    )


grid(
    7,
    49,
    lambda t, v: (foot(t, v), w, uv(221 + 61 * sin(v * tau), 945 - 64 * t)),
    panel,
)
for j in [0, 0.91, 1]:
    tube(lambda t: foot(j, t), 0.006, w, brass, 48)
    oval(c + Z * (0.137 * j - 0.069), 0.149 * X, 0.091 * Y, 0.009 * Z, iron, w)
for j in range(13):
    d = foot(0.503, j / 13)
    n = (d - c).normalized()
    for i in range(5):
        a = i * tau / 5
        oval(
            d + 0.014 * (Z * sin(a) + n.cross(Z) * cos(a)),
            0.005 * X,
            0.005 * Y,
            0.009 * Z,
            ember,
            w,
            7,
            4,
        )
    bead(d, 0.007, w, iron)
for i in range(16):
    p = sheet + V((rand(-0.013, 0.013), 0, 0.019 + 0.041 * i))
    w = mix("Linen", "Stack", ease((i - 2) / 4))

    def sheetfold(t, v):
        a = v * tau

        def squircle(x):
            return (abs(x) ** 0.271) * (1 if x > 0 else -1)

        return p + V(
            (
                0.229 * squircle(sin(a)) * sin(pi * t) ** 0.179,
                -0.164 * squircle(cos(a)) * sin(pi * t) ** 0.179,
                0.026 * cos(pi * t) + 0.009 * sin(a * 4 + i),
            )
        )

    grid(
        9,
        46,
        lambda t, v: (sheetfold(t, v), w, uv(734 + 53 * sin(tau * v), 121 + 29 * t)),
        panel,
        True,
    )
    tube(lambda t: sheetfold(0.511, t), 0.003, w, tow, 47)
w = group("Veil")
grid(
    23,
    21,
    lambda t, v: (
        sheet
        + V(
            (
                -0.241 + 0.236 * v,
                -0.179 + 0.009 * sin(15 * v),
                0.221 - 0.531 * t + 0.039 * t * sin(12 * v),
            )
        ),
        w,
        uv(642 + 19 * v, 554 + 132 * t),
    ),
    panel,
)
for i in range(6):
    w = group(f"Drowned.{i}")
    p = sheet + V((-0.169 + 0.117 * (i % 2), -0.191, 0.541 - 0.119 * i))
    oval(p, 0.012 * X, 0.007 * Y, 0.017 * Z, shade, w)
    oval(p - 0.047 * Z, 0.021 * X, 0.007 * Y, 0.039 * Z, shade, w)
    for s in sides:
        arc(
            [
                p - 0.019 * Z,
                p + 0.031 * s * X - 0.027 * Z,
                p + 0.037 * s * X - 0.061 * Z,
            ],
            0.006,
            w,
            shade,
        )
        arc(
            [p + 0.009 * s * X - 0.069 * Z, p + 0.016 * s * X - 0.109 * Z],
            lambda t: 0.009 - 0.006 * t,
            w,
            shade,
        )
mesh.finish("Six outlines at first light")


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
        + -0.516 * gather
        + 0.416 * cast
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
            -0.083
            + 0.073 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.544 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.133 * examine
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
    key("Iron", Q())
    key(
        "Vessel",
        Q(
            Y,
            0.061 * sin(p)
            + 0.213 * step
            + 0.316 * gather
            - 0.344 * cast
            + 0.279 * hit
            - 0.271 * exchange,
        ),
    )
    key(
        "Linen",
        Q(
            Y,
            0.041 * sin(p)
            + 0.071 * step
            + 0.061 * gather
            - 0.037 * cast
            + 0.061 * hit
            - 0.077 * exchange,
        ),
    )
    key(
        "Stack",
        Q(
            Y,
            0.041 * sin(p)
            + 0.116 * step
            - 0.141 * gather
            + 0.116 * cast
            + 0.137 * hit
            - 0.091 * exchange,
        ),
    )
    key(
        "Veil",
        Q(
            X,
            -0.021 * sin(p)
            - 0.119 * step
            - 0.056 * gather
            - 0.133 * cast
            - 0.173 * hit
            - 0.041 * exchange,
        ),
    )
    for i in range(6):
        rise = cue(4 + 3 * i, 19 + 3 * i, 29 + 3 * i, 61 + 3 * i)
        key(
            f"Drowned.{i}",
            Q(
                Z,
                0.096 * sin(p + i)
                + 0.111 * step
                + 0.096 * rise
                - 0.113 * hit
                + 0.117 * exchange,
            ),
            Z
            * (0.006 * sin(2 * p + i) - 0.061 * rise - 0.024 * hit + 0.031 * exchange),
        )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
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
                    -0.556
                    + 0.041 * sin(phase)
                    - 0.217 * gather
                    + 0.396 * cast
                    - 0.137 * hit
                    - 0.113 * examine,
                    -0.197
                    + 0.174 * step * cos(p)
                    + 0.137 * gather
                    - 0.919 * cast
                    - 0.119 * hit
                    - 0.191 * examine,
                    1.019
                    + 0.033 * breath
                    + 0.043 * step
                    + 0.213 * gather
                    + 0.349 * focus
                    + 0.299 * cast
                    + 0.181 * hit
                    + 0.217 * examine
                    + 0.173 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.065
                + 0.083 * sin(p)
                - 0.377 * gather
                + 0.133 * cast
                + 0.147 * hit
                - 0.157 * examine,
            ) @ Q(
                X,
                0.163 * sin(phase)
                + 0.167 * step * cos(p)
                + 0.467 * gather
                - 0.237 * focus
                - 1.656 * cast
                + 0.239 * settle
                + 0.119 * hit
                - 0.611 * exchange
                + 0.083 * bow,
            )
        else:
            target = V(
                (
                    0.546
                    + 0.027 * sin(phase)
                    + 0.077 * gather
                    + 0.149 * cast
                    - 0.074 * hit
                    - 0.137 * examine
                    - 0.071 * bow,
                    -0.347
                    + 0.091 * step * cos(p)
                    - 0.091 * gather
                    + 0.193 * cast
                    - 0.139 * hit
                    - 0.137 * examine
                    - 0.103 * bow,
                    1.346
                    + 0.021 * sin(p)
                    + 0.036 * step
                    + 0.061 * gather
                    - 0.117 * cast
                    + 0.113 * settle
                    + 0.106 * hit
                    + 0.117 * examine
                    + 0.07 * exchange
                    - 0.107 * bow,
                )
            )
            rotation = Q(
                Z,
                0.036 * sin(phase)
                - 0.071 * gather
                + 0.227 * cast
                + 0.191 * hit
                - 0.207 * examine,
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
