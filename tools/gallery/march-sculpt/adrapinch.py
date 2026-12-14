"""Adra Pinch • Gauge painter. Blender 4.3 -- model.glb."""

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
    "Adra Pinch", bpy.data.armatures.new("Rivet Hospice")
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
rng = random.Random(71181)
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
    elbow = V((s * 0.391, 0.007, 1.153))
    wrist = V((s * 0.629, -0.306, 1.516)) if s < 0 else V((0.568, -0.318, 1.457))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.139 * Y
brush = grip + 0.191 * Z
dial = arms[1][2] - 0.129 * Y + 0.281 * Z
joint("Brush", grip, brush, "Hand.-1")
joint("Bristle", brush, brush + 0.239 * Z, "Brush")
joint("Paint", brush + 0.203 * Z, brush + 0.216 * Z - 0.099 * Y, "Bristle")
joint("Gauge", dial - 0.261 * Z, dial, "Hand.1")
joint("Needle", dial, dial + 0.207 * Z, "Gauge")
joint("Pipes", chest + 0.193 * Y, chest + 0.193 * Y + 0.67 * Z, "Chest")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = head + V((s * 0.096, -0.051, 0.013))
    joint(f"Lens.{s}", p, p - 0.037 * Y, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/brass_ward/adra_pinch.png"
panel = mesh.front = paint(
    "Gauge painter cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.317, 0.171, 0.117))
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
mm = 0.000522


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
    (-211, 141, -44, 163),
    (-151, 156, -36, 174),
    (-111, 161, -27, 193),
    (-77, 187, -11, 211),
    (-45, 181, -2, 219),
    (0, 181, 11, 218),
    (61, 181, 17, 227),
    (121, 182, 21, 221),
    (171, 174, 29, 197),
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
        57 * g(x, z - 12, 23, 76)
        + 49 * g(x - 7 * side, z + 49, 31, 54)
        + 41 * g(x, z + 71, 31, 23)
        + 36 * g(x - 37, z + 91, 31, 19)
    )
    brow = (
        57 * g(x - 73, z - 37 - 0.41 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        49 * g(x - 111, z + 48, 49, 39)
        - 27 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        39 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = (
        34 * g(x, z + 221, 67, 25)
        + 31 * g(x, z + 256, 111, 18)
        - 11 * g(x, z + 239, 83, 7)
        - 12 * g(x, z + 191, 57, 11)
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
    p = np.full(x.shape + (3,), (0.559, 0.381, 0.303))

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
    for j in range(119):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Pressure sickness", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (19 if k > 0 else 14) * sin(pi * u), 3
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
    center = cornea(0.485 + 0.007 * s, 0.533)[0] + F * 0.00045
    oval(
        center,
        X * 0.0071,
        Y * 0.00196,
        Z * 0.0071,
        finish("Ink", (0.317, 0.069, 0.006), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0041, Y * 0.00114, Z * 0.0041, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 27 - 1 * s + 0.266 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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

nickel = finish("Steel", (0.491, 0.386, 0.272), 0.731, 0.217)
scar = finish("Wine tube", (0.111, 0.007, 0.014), 0.317, 0.261)
iron = finish("Oxide", (0.069, 0.031, 0.019), 0.53, 0.237)
rust = finish("Baked seal", (0.191, 0.039, 0.017))
paintdrop = finish("Ultraviolet", (0.267, 0.001, 0.611), 0.163, 0.217, 0.697)
glass = finish("Gauge glass", (0.431, 0.149, 0.019), 0.531, 0.062)
pupil = finish("Through brass", (0.999, 0.223, 0.006), 0.231, 0.241, 0.971)
bone = finish("Crazed enamel", (0.591, 0.417, 0.279))
p = facepos(0, -147, 3)
oval(p, 0.043 * X, 0.012 * Y, 0.017 * Z, fold, H)
for i in range(10):
    t = i / 9 - 0.5
    for s in sides:
        oval(
            p + V((0.071 * t, -0.013 + 0.044 * t * t, s * 0.007 + 0.021 * t * t)),
            0.004 * X,
            0.004 * Y,
            0.007 * Z,
            nickel if (i + s) % 4 else bone,
            H,
        )
for j in range(4):
    tube(
        lambda t: facepos(203 * t - 101, 91 + 16 * j + 11 * sin(13 * t), 1.13),
        lambda t: 0.00096 * sin(pi * t),
        H,
        fold,
        19,
    )
for s in sides:
    for j in range(4):
        tube(
            lambda t: facepos(
                s * (48 + 19 * j + 17 * t + 12 * sin(3 * t)), -84 - 111 * t + 17 * j, 2
            ),
            lambda t: 0.0014 * sin(pi * t),
            H,
            blush if j else fold,
            17,
            4,
        )
    c = head + V((s * 0.096, -0.051, 0.013))
    f = V((s * 0.457, -0.889, 0))
    n = V((0.889, s * 0.457, 0))
    w = group(f"Lens.{s}")
    oval(c, n * 0.054, f * 0.049, Z * 0.057, iron, H)
    for j in range(3):
        ring(
            c + f * (0.016 * j + 0.007),
            n * 0.049,
            Z * 0.051,
            0.007,
            H,
            brass if j != 1 else rust,
        )
    for i in range(13):
        bead(
            c + 0.044 * f + 0.052 * (n * sin(tau * i / 13) + Z * cos(tau * i / 13)),
            0.004,
            H,
            nickel,
        )

    def lens(t, v):
        return (
            c
            + f * (0.044 + 0.016 * (1 - t**2))
            + n * min(0.028 if s > 0 else 0.044, 0.044 * t * cos(v * tau))
            + 0.044 * Z * t * sin(v * tau)
        )

    grid(16, 43, lambda t, v: (lens(t, v), w, (t, v)), glass)
    oval(c + f * 0.059, n * 0.016, f * 0.004, Z * 0.022, pupil, w)
    oval(c + f * 0.062, n * 0.004, f * 0.003, Z * 0.014, sable, w)
    bead(c + f * 0.061 + Z * 0.014 - 0.013 * n, 0.005, H, pearl)
oval(head + 0.057 * Z + 0.051 * Y, 0.103 * X, 0.091 * Y, 0.104 * Z, hair, H)
oval(head + 0.146 * Z + 0.039 * Y, 0.061 * X, 0.071 * Y, 0.057 * Z, hair, H)
for j in range(14):
    ring(
        head + 0.127 * Z + 0.0041 * j * Z + 0.037 * Y,
        0.061 * X,
        0.071 * Y,
        0.005,
        H,
        sable if j % 2 else hair,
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
        uv(503 + 26 * sin(v * tau), 533 - 163 * u),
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


for i in range(7):
    t = 0.281 + 0.079 * i
    tube(lambda v: jerkin(t, v * tau, 0.023), 0.024, torso, iron, 51, 8)
    tube(lambda v: jerkin(t, v * tau, 0.046), 0.006, torso, brass, 51)
    p = jerkin(t, 0, 0.061)
    ring(p, 0.019 * X, 0.023 * Z, 0.005, torso, copper)
    for j in range(21):
        bead(jerkin(t, j * tau / 21, 0.051), 0.006, torso, brass)


def bottle(p, w):
    arc([p - 0.059 * Z, p + 0.031 * Z], 0.031, w, paintdrop)
    for s in sides:
        ring(p + s * 0.049 * Z, 0.033 * X, 0.033 * Y, 0.008, w, brass)
    for j in range(4):
        q = p + 0.032 * (X * sin(j * pi / 2) + Y * cos(j * pi / 2))
        arc([q - 0.049 * Z, q + 0.049 * Z], 0.004, w, nickel)
    arc([p + 0.027 * Z, p + 0.076 * Z], 0.021, w, wood)


for i in range(6):
    p = jerkin(0.147, 0.349 * (i - 2.5), 0.057)
    arc([p, jerkin(0.21, 0.349 * (i - 2.5), 0.019)], 0.007, waist, iron)
    bottle(p, waist)
for j in range(2):

    def skirt(t, v):
        a = (v - 0.5) * (4.919 if j == 0 else 1.496)
        r = 0.247 + 0.209 * t + 0.019 * sin(a * 21 + t)
        return root + V(
            (
                r * sin(a),
                (0.051 + 0.887 * r * cos(a)) * (1 if j == 0 else -1),
                0.094
                - (0.827 - 0.191 * j) * t
                + 0.052 * t * sin(7 * a)
                + 0.049 * sin(11 * a) * t,
            )
        )

    def cw(t):
        return mix("Root", "Wrap" if j == 0 else "Hem", ease(t / 0.416))

    grid(
        37,
        119 if not j else 71,
        lambda t, v: (
            skirt(t, v),
            cw(t),
            uv(
                (677 + 33 * sin(v * tau * 4)) if not j else 519 + 87 * sin(v * tau),
                713 + 297 * t,
            ),
        ),
        panel,
    )
    for i in range(41):
        q = skirt(1, i / 41)
        arc(
            [q, q - 0.063 * Z + rand(-0.013, 0.013) * X],
            lambda t: 0.009 * (1 - t),
            cw(1),
            scar if not j else bone,
        )
w = group("Pipes")
for s in sides:
    p = head + V((s * 0.204, 0.223, 0.039))
    c = head + V((s * 0.213, 0.034, -0.16))
    arc(
        [
            p - 0.537 * Z,
            p + 0.019 * Z,
            p + 0.127 * Z - s * 0.05 * X,
            head + 0.211 * Z + 0.209 * Y,
        ],
        0.026,
        w,
        copper,
        31,
        9,
    )
    for i in range(6):
        ring(p - 0.079 * i * Z, 0.028 * X, 0.028 * Y, 0.006, w, iron)
    bottle(c, w)
    for i in range(2):
        arc(
            [c, c + 0.119 * Z + s * 0.061 * X, p, p + 0.023 * Z - 0.113 * s * X],
            0.011,
            w,
            scar,
        )
        arc(
            [
                c + 0.021 * i * X,
                c + 0.174 * Y + s * 0.11 * X - 0.216 * Z,
                p - 0.597 * Z,
            ],
            0.013,
            w,
            scar,
        )
for s in sides:
    for i in range(3):
        arc(
            [
                head + V((s * 0.213, 0.034, -0.16)),
                V((s * (0.336 + 0.014 * i), 0.149, 1.626)),
                V((s * (0.269 + 0.033 * i), 0.237, 1.263)),
                V((s * 0.318, 0.087, 1.139)),
                V((s * 0.191, -0.136, 1.293)),
            ],
            0.009,
            w,
            scar if i % 2 else copper,
            32,
            7,
        )
p = head + 0.211 * Z + 0.209 * Y
arc([p - 0.031 * X - 0.009 * Z, p, p + 0.031 * X - 0.009 * Z], 0.031, w, iron)
for s in sides:
    ring(p + s * 0.027 * X - 0.007 * Z, 0.031 * Y, 0.031 * Z, 0.005, w, brass)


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
    if s > 0:
        arc([a, k], 0.087, group(f"Thigh.{s}"), iron, 18)
        w = group(f"Shin.{s}")
        oval(k, 0.073 * X, 0.081 * Y, 0.077 * Z, iron, w)
        arc([k, h], 0.022, w, nickel, 14, 11)

        def spring(t):
            r = 0.073 - 0.041 * t
            return k.lerp(h, 0.894 * t) + r * V((cos(46 * t), sin(46 * t), 0))

        tube(spring, 0.016, w, copper, 166, 9)
        for p in [k, h]:
            ring(p, 0.049 * X, 0.049 * Y, 0.011, w, brass)
        oval(h - 0.043 * Z, 0.053 * X, 0.071 * Y, 0.047 * Z, iron, shoe)
        for i in range(4):
            n = V((sin((i - 1) * 1.01), -cos((i - 1) * 1.01), 0))
            if i == 3:
                n = Y
            arc(
                [h - 0.029 * Z, h + 0.083 * n - 0.051 * Z, h + 0.119 * n - 0.091 * Z],
                lambda t: 0.026 - 0.014 * t,
                shoe,
                brass,
                13,
            )
            oval(
                h + 0.119 * n - 0.099 * Z,
                0.017 * X,
                0.019 * Y,
                0.0117 * Z,
                iron,
                shoe,
                12,
                8,
            )

    else:
        leg, lw = limb(
            a,
            k,
            h,
            f"Thigh.{s}",
            f"Shin.{s}",
            [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
            lambda u, v: uv(417 + 19 * sin(v * tau), 1044 + 69 * u),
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
            lambda u, v: (
                boot(u, v),
                shoe,
                uv(369 + 19 * sin(v * tau), 1224 + 163 * u),
            ),
            panel,
        )
        for i in [0.064, 0.131]:
            tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
        oval(
            h - 0.056 * Y - 0.101 * Z,
            0.083 * X,
            0.154 * Y,
            0.0098 * Z,
            tar,
            shoe,
            28,
            8,
        )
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
    textile(a, 0.106 * X, 0.111 * Y, 0.106 * Z, group(upper), (405, 417))
    for m, n, w in [(a, k, group(upper)), (k, h, group(lower))]:
        d = (n - m).normalized()
        r = d.cross(Y).normalized()
        b = d.cross(r)
        arc([m, n], lambda t: 0.034 + 0.024 * sin(pi * t) ** 3, w, brass, 17, 12)
        arc([m + r * 0.041, n + r * 0.041], 0.013, w, nickel)
        arc([m, m.lerp(n, 0.519) + b * 0.089, n], 0.011, w, scar)
        for i in range(6):
            c = m.lerp(n, 0.191 + i * 0.129)
            ring(c, r * 0.051, b * 0.051, 0.007, w, iron if i % 3 else copper)
    oval(k, 0.069 * X, 0.067 * Y, 0.067 * Z, iron, group(lower))
    ring(k - 0.044 * Y, 0.039 * X, 0.039 * Z, 0.009, group(lower), brass)
    w = group(f"Hand.{s}")
    arc([h, h - 0.089 * Y], 0.029, w, iron)
    p = grip if s < 0 else dial - 0.277 * Z
    oval(p + 0.024 * Y, 0.059 * X, 0.041 * Y, 0.073 * Z, iron, w)
    for j in range(5):
        if s < 0:
            q = p + (0.031 * j - 0.061) * Z
            chain = [
                q - 0.051 * X,
                q - 0.031 * X - 0.051 * Y,
                q + 0.023 * X - 0.048 * Y,
                q + 0.059 * X - 0.027 * Y,
            ]
        else:
            q = p + (0.041 * j - 0.079) * X
            chain = [
                q,
                q - 0.071 * Y + 0.03 * Z,
                q - 0.093 * Y + 0.089 * Z,
                q - 0.107 * Y + 0.161 * Z - 0.024 * X,
            ]
        for b, c in zip(chain, chain[1:]):
            arc(
                [b, c], lambda v: 0.013 * (1 - v if c == chain[-1] else 0.91), w, nickel
            )
            bead(b, 0.017, w, brass)

w = group("Gauge")
oval(dial, 0.263 * X, 0.059 * Y, 0.263 * Z, iron, w, 51, 19)
oval(dial - 0.046 * Y, 0.231 * X, 0.019 * Y, 0.231 * Z, bone, w, 61, 17)
for i in range(3):
    ring(
        dial - 0.027 * i * Y,
        0.246 * X,
        0.246 * Z,
        0.017,
        w,
        brass if i != 1 else copper,
        66,
    )
for i in range(21):
    a = tau * i / 21
    bead(dial + V((0.251 * sin(a), -0.067, 0.251 * cos(a))), 0.009, w, nickel)
for i in range(34):
    a = -1.544 + i * 0.083
    d = X * sin(a) + Z * cos(a)
    arc(
        [
            dial + 0.221 * d - 0.069 * Y,
            dial + (0.179 if i % 4 == 0 else 0.198) * d - 0.069 * Y,
        ],
        0.003,
        w,
        iron,
    )
a = 1.352
d = X * sin(a) + Z * cos(a)
arc([dial + 0.223 * d - 0.073 * Y, dial + 0.161 * d - 0.073 * Y], 0.006, w, paintdrop)
w = group("Needle")
bead(dial - 0.079 * Y, 0.026, w, copper)
arc(
    [dial - 0.079 * Y, dial + 0.214 * Z - 0.079 * Y], lambda t: 0.016 * (1 - t), w, iron
)
w = group("Brush")
arc([grip - 1.339 * Z, brush], 0.024, w, wood)
for i in range(8):
    ring(brush - 0.156 * i * Z, 0.031 * X, 0.031 * Y, 0.007, w, brass)
arc([brush - 0.117 * Z, brush + 0.011 * Z], 0.043, w, copper)
w = group("Bristle")
arc(
    [brush, brush + 0.133 * Z, brush + 0.214 * Z + 0.071 * X],
    lambda t: 0.051 * (1 - t**3),
    w,
    hair,
    31,
    14,
)
for i in range(31):
    q = brush + 0.047 * V((sin(i * 2.39), cos(i * 2.39), 0))
    arc(
        [q, q + 0.131 * Z, brush + 0.227 * Z + 0.071 * X],
        lambda t: 0.008 * (1 - t * t),
        w,
        scar if i % 4 else paintdrop,
        17,
    )
w = group("Paint")
for i in range(4):
    q = brush + 0.184 * Z + V((rand(-0.016, 0.039), rand(-0.046, -0.024), 0.011 * i))
    arc([q, q + 0.027 * Z - 0.017 * Y, q - 0.033 * Y - 0.179 * Z], 0.003, w, paintdrop)
    oval(q - 0.033 * Y - 0.189 * Z, 0.006 * X, 0.007 * Y, 0.016 * Z, paintdrop, w)
mesh.finish("Beyond the last mark")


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
        + -0.314 * gather
        + 0.437 * cast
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
            -0.081
            + 0.069 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.613 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.217 * examine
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
    key("Brush", Q())
    key(
        "Gauge",
        Q(
            Z,
            -0.111
            + 0.039 * breath
            + 0.117 * step
            + 0.11 * gather
            - 0.137 * cast
            + 0.161 * hit
            - 0.131 * exchange,
        ),
    )
    key(
        "Needle",
        Q(
            Y,
            (-1.339 + 0.121 * breath + 0.396 * step * cos(p) + 0.387 * hit)
            * (1 - max(gleam, exchange))
            + 1.352 * max(gleam, exchange),
        ),
    )
    key(
        "Bristle",
        Q(
            Y,
            0.071 * breath
            + 0.211 * step
            - 0.321 * gather
            + 0.171 * cast
            + 0.29 * hit
            - 0.227 * exchange,
        ),
    )
    key(
        "Paint",
        Q(
            X,
            0.11 * sin(p)
            + 0.17 * step
            + 0.217 * gather
            + 0.397 * cast
            - 0.109 * hit
            + 0.146 * exchange,
        ),
        F * (0.096 * cast + 0.019 * exchange),
    )
    key(
        "Pipes",
        Q(
            Y,
            0.039 * breath
            + 0.069 * step
            - 0.086 * gather
            + 0.113 * cast
            + 0.097 * hit
            - 0.071 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Lens.{s}",
            Q(
                Z,
                s
                * (
                    0.043 * cos(phase)
                    + 0.063 * step
                    - 0.123 * gather
                    + 0.117 * cast
                    + 0.161 * hit
                    - 0.096 * exchange
                    + 0.087 * bow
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
                    -0.561
                    + 0.043 * sin(phase)
                    - 0.193 * gather
                    + 0.291 * cast
                    - 0.113 * hit
                    + 0.167 * examine,
                    -0.386
                    + 0.149 * step * cos(p)
                    + 0.246 * gather
                    - 0.857 * cast
                    - 0.117 * hit
                    - 0.167 * examine,
                    1.611
                    + 0.041 * sin(phase)
                    + 0.071 * step
                    + 0.179 * gather
                    - 0.211 * cast
                    - 0.071 * hit
                    + 0.097 * examine
                    - 0.047 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.109
                + 0.063 * sin(phase)
                - 0.314 * gather
                + 0.173 * cast
                + 0.241 * hit
                + 0.041 * examine,
            ) @ Q(
                X,
                0.061
                + 0.069 * breath
                + 0.077 * step
                - 0.513 * gather
                + 1.481 * cast
                + 0.329 * hit
                + 0.099 * examine
                + 0.184 * bow,
            )
        else:
            target = V(
                (
                    0.614
                    + 0.039 * sin(phase)
                    - 0.171 * gather
                    + 0.117 * cast
                    - 0.121 * hit
                    - 0.287 * examine
                    - 0.139 * bow,
                    -0.371
                    + 0.096 * step * cos(p)
                    - 0.137 * gather
                    + 0.187 * cast
                    - 0.139 * hit
                    - 0.301 * examine
                    - 0.236 * bow,
                    1.439
                    + 0.037 * sin(p)
                    + 0.091 * step
                    + 0.081 * gather
                    - 0.19 * cast
                    + 0.091 * settle
                    + 0.113 * hit
                    + 0.076 * examine
                    + 0.041 * exchange
                    - 0.137 * bow,
                )
            )
            rotation = Q(
                Z,
                0.073 * sin(phase)
                - 0.113 * gather
                + 0.139 * cast
                + 0.141 * hit
                - 0.126 * examine,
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
