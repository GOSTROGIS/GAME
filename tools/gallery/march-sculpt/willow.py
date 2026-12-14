"""Willow Quay • Kelp disentangler. Blender 4.3 -- model.glb."""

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
    "Willow Quay", bpy.data.armatures.new("Tide Mothers")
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
rng = random.Random(81679)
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
    elbow = V((s * 0.342, 0.009, 1.326))
    wrist = V((s * 0.453, -0.181, 1.019)) if s < 0 else V((0.429, -0.239, 1.061))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
top = head + 0.149 * Z
joint("Ladder", top, top + 0.176 * Z, "Head")
comb = arms[-1][2] - 0.071 * Y - 0.083 * Z
kelp = arms[1][2] - 0.081 * Y - 0.061 * Z
joint("Comb", comb, comb - 0.389 * Z, "Hand.-1")
joint("Eelgrass", kelp, kelp - 0.429 * Z, "Hand.1")
joint("Wake", comb - 0.319 * Z, comb - 0.319 * Z - 0.291 * Y, "Comb")
joint("Cape", chest + 0.147 * Y, chest + 0.337 * Y - 0.54 * Z, "Root")
for s in sides:
    p = top + 0.271 * s * X
    joint(f"Kelp.{s}", p, p + 0.339 * s * X, "Ladder")
    p = head + V((s * 0.081, 0.019, 0.037))
    joint(f"Lock.{s}", p, top + 0.291 * s * X, "Head")
    p = arms[s][0]
    joint(f"Frond.{s}", p, p + 0.291 * s * X + 0.216 * Y, "Chest")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/tide_mothers/willow_quay.png"
panel = mesh.front = paint(
    "Saltwater cloth", source if source.exists() else base / source.name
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
mm = 0.000468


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
    (-281, 1, -116, 0.5),
    (-269, 56, -99, 79),
    (-246, 91, -61, 126),
    (-211, 115, -33, 158),
    (-151, 137, -14, 184),
    (-111, 151, -7, 191),
    (-77, 167, -1, 198),
    (-45, 169, 1, 203),
    (0, 166, 7, 207),
    (61, 171, 16, 214),
    (121, 179, 17, 217),
    (171, 166, 26, 187),
    (218, 141, 32, 164),
    (255, 103, 33, 119),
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
        37 * g(x, z - 12, 21, 71)
        + 48 * g(x, z + 49, 22, 53)
        + 49 * g(x, z + 81, 26, 19)
        + 28 * g(x - 29, z + 91, 23, 15)
    )
    brow = (
        32 * g(x - 78, z - 49 + 11 * side, 59, 23)
        - 17 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        31 * g(x - 101, z + 48, 49, 39)
        - 14 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        31 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = 22 * g(x, z + 229, 49, 32) - 12 * g(x, z + 191, 57, 11)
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
    p = np.full(x.shape + (3,), (0.636, 0.529, 0.461))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.603, 0.361, 0.297), 0.71)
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
    return pigment("Salt blush", p, 0.613)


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
    center = cornea(0.496 - 0.051 * s, 0.607)[0] + F * 0.00045
    oval(
        center,
        X * 0.0065,
        Y * 0.00196,
        Z * 0.0065,
        finish("Ink", (0.019, 0.103, 0.109), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0034, Y * 0.00114, Z * 0.0037, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 46 - 5 * s + 16 * sin(pi * i / 39) + rand(-6, 4)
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

wet = finish("Eel green", (0.021, 0.034, 0.023), 0.131, 0.289)
algae = finish("Dulse", (0.117, 0.149, 0.063), 0.163, 0.417)
scale = finish("Barnacle", (0.363, 0.314, 0.217), 0.277, 0.483)
verd = finish("Cut kelp", (0.021, 0.106, 0.114), 0.263, 0.397)
salt = finish("Foam", (0.427, 0.534, 0.486), 0.326, 0.296)
welt = finish("Palm cord", (0.197, 0.134, 0.071))
oval(head + Y * 0.044 + 0.043 * Z, 0.094 * X, 0.079 * Y, 0.096 * Z, wet, H, 27, 15)


def ribbon(curve, width, w, m, n=15):
    def blade(t, v):
        d = (curve(min(1, t + 0.001)) - curve(max(0, t - 0.001))).normalized()
        u = d.cross(Y).normalized()
        curl = Y * sin(9 * t) * (0.413 + 0.737 * v)
        return curve(t) + width * (2 * v - 1) * sin(pi * t) ** 0.439 * (u + curl) * (
            1 + 0.113 * sin(31 * t)
        )

    grid(n, 3, lambda t, v: (blade(t, v), w(t) if callable(w) else w, (v, t)), m)
    tube(curve, 0.002, w, algae, n, 3)


for s in sides:
    for i in range(41):
        a = rand(0.061, 2.641)
        p = head + V(
            (
                s * 0.061 * sin(a),
                -0.093 * cos(a),
                rand(-0.011, 0.09) if a > 1.171 else rand(0.079, 0.108),
            )
        )
        q = top + V((s * rand(0.193, 0.341), rand(-0.041, 0.097), rand(-0.073, 0.011)))

        def stream(t):
            return p.lerp(q, t) + V(
                (
                    s * 0.019 * sin(13 * t + a),
                    -0.014 * cos(i + 19 * t),
                    0.031 * cos(8 * t + i),
                )
            ) * sin(pi * t)

        def weight(t):
            if t < 0.521:
                return mix("Head", f"Lock.{s}", ease(t / 0.521))
            return mix(f"Lock.{s}", "Ladder", ease((t - 0.521) / 0.479))

        tube(
            stream,
            lambda t: 0.0029 + 0.003 * sin(pi * t),
            weight,
            wet if i % 3 else hair,
            16,
            4,
        )
        if i % 6 == 0:
            ribbon(stream, 0.016, weight, algae if i % 2 else verd)
    for i in range(9):
        p = head + V((s * 0.019 * i * 0.5, -0.096, 0.091 + 0.003 * i))
        arc(
            [
                p,
                p + 0.066 * s * X + 0.027 * Z,
                head + s * 0.106 * X + 0.036 * Z,
                head + 0.049 * Y + 0.093 * s * X - 0.079 * Z,
            ],
            0.0031,
            H,
            wet,
            21,
            5,
        )


def ladder(x, j):
    return top + V(
        (
            x,
            0.033 * sin(9 * x) + 0.021 * j,
            0.031 * sin(11 * x) + 0.201 * j + 0.046 * x * x,
        )
    )


def tether(x):
    return mix("Ladder", f"Kelp.{-1 if x<0 else 1}", ease((abs(x) - 0.167) / 0.247))


for j in [0, 1]:
    for i in range(3):

        def braid(t):
            x = 1.314 * (t - 0.5)
            return ladder(x, j) + 0.008 * (
                cos(93 * t + i * 2.094) * Z + sin(93 * t + i * 2.094) * Y
            )

        tube(
            braid,
            0.007,
            lambda t: tether(1.314 * (t - 0.5)),
            wet if i else algae,
            91,
            5,
        )
for i in range(-4, 5):
    x = i * 0.159
    w = tether(x)
    for j in [-1, 1]:
        tube(
            lambda t: ladder(x, t) + 0.006 * j * X * sin(27 * t),
            0.006,
            w,
            welt if j > 0 else algae,
            21,
            4,
        )
    for j in [0, 1]:
        p = ladder(x, j)
        bead(p, 0.021, w, wet)
        ring(p, 0.021 * Y, 0.021 * Z, 0.004, w, algae, 14, 4)
        c = p + 0.093 * X
        arc(
            [p, c - 0.026 * Z, c - 0.041 * Y - 0.119 * Z],
            lambda t: 0.006 * (1 - t),
            w,
            wet,
            13,
            5,
        )
for s in sides:
    w = group(f"Kelp.{s}")
    for i in range(11):
        p = ladder(s * 0.616, i % 2)
        q = p + V((s * rand(0.081, 0.244), rand(-0.161, 0.106), rand(-0.313, 0.031)))

        def loose(t):
            return p.lerp(q, t) + V(
                (0.041 * s * sin(13 * t + i), 0.044 * cos(13 * t), 0.081 * sin(pi * t))
            ) * sin(t * pi)

        ribbon(loose, 0.021, w, wet if i % 3 else algae)
# Pull soaked locks from nape to ladder and hide cut ends at the crown.
for s in sides:
    for j in range(16):
        x = 0.0049 * j
        p = head + V((s * x, 0.061, -0.046))
        q = head + V((s * (x + 0.036), 0.144 - 0.031 * j / 16, 0.042))
        a = top + V((s * (0.164 + x), 0.061, 0.013))
        arc(
            [p, q - 0.019 * Z, q + 0.024 * Z, a],
            lambda t: 0.005 + 0.0019 * sin(pi * t),
            H,
            hair if j % 4 else wet,
            17,
            5,
        )
    for j in range(7):
        p = head + V((s * 0.021, 0.016, 0.057))
        q = head + V((s * (0.061 + 0.009 * j), -0.091, 0.121 + 0.002 * j))
        a = head + V((s * (0.187 + 0.017 * j), -0.081, 0.079 + 0.014 * j))
        arc(
            [p, q - 0.034 * s * X + 0.012 * Z, q, a],
            lambda t: 0.007 * (1 - t * 0.38),
            H,
            hair if j % 2 else wet,
            21,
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
        uv(511 + 27 * sin(v * tau), 784 - 316 * u),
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
    w = waist
    tube(
        lambda t: V(
            (
                0.187 * sin(t * tau),
                -0.163 * cos(t * tau) - 0.023,
                1.197 + 0.009 * i + 0.016 * sin(t * 17 + i * 0.741),
            )
        ),
        0.009,
        w,
        welt if i % 3 else wet,
        58,
        5,
    )
for i in range(4):
    arc(
        [
            V((-0.129, -0.127, 1.691)),
            V((-0.086, -0.183, 1.564 - 0.027 * i)),
            V((0, -0.197, 1.497 - 0.019 * i)),
            V((0.126, -0.146, 1.714)),
        ],
        0.006,
        torso,
        scale if i % 2 else verd,
        28,
        5,
    )
p = V((-0.013, -0.193, 1.421))
oval(p, 0.029 * X, 0.019 * Y, 0.061 * Z, salt, torso)
ring(p, 0.036 * X, 0.069 * Z, 0.005, torso, welt)
# Torn sea cloak splitting over the left arm and trailing from the back.
w = group("Cape")


def back(t, v):
    a = (v - 0.5) * 2.647
    return V(
        (
            (0.271 + 0.163 * t) * sin(a) - 0.266 * t,
            0.067 + (0.187 + 0.264 * t) * cos(a) + 0.063 * sin(a * 7 + 8 * t),
            1.701 - 1.317 * t + 0.117 * v + 0.093 * t * cos(11 * v),
        )
    )


grid(
    27,
    37,
    lambda t, v: (
        back(t, v),
        mix("Chest", "Cape", ease(t / 0.629)),
        uv(133 + 49 * v, 493 + t * 129),
    ),
    panel,
)
for j in range(17):
    tube(
        lambda t: back(t, j / 16),
        0.006,
        lambda t: mix("Chest", "Cape", ease(t / 0.629)),
        wet if j % 3 else verd,
        26,
    )
for s in sides:
    a, k, h = arms[s]
    w = group(f"Frond.{s}")
    for i in range(16 if s < 0 else 9):
        q = a + V((s * rand(0.199, 0.597), rand(0.061, 0.391), rand(-0.616, -0.097)))

        def fray(t):
            return a.lerp(q, t) + sin(pi * t) * V(
                (0.011 * s, 0.077 * sin(t * 11 + i), 0.066 * cos(i + 8 * t))
            )

        ribbon(
            fray,
            0.056,
            lambda t: mix("Chest", f"Frond.{s}", ease(t / 0.514)),
            verd if i % 3 else wet,
        )
    w = group(f"Arm.{s}")
    for j in range(4):
        for i in range(5):
            d = V((s * sin((i + 0.5) * pi / 5), cos((i + 0.5) * pi / 5), 0))
            p = a + 0.029 * j * s * X + 0.089 * d + (0.084 - 0.041 * j) * Z
            u = d.cross(Z)
            v = (Z - 0.411 * d).normalized()
            oval(
                p,
                0.061 * u,
                0.058 * v,
                0.029 * d,
                scale if (j + i) % 3 else welt,
                w,
                11,
                6,
            )
            for k in [-1, 0, 1]:
                arc(
                    [
                        p + 0.047 * v,
                        p + 0.029 * d + 0.013 * k * u,
                        p - 0.057 * v + 0.026 * k * u,
                    ],
                    0.003,
                    w,
                    wet,
                    7,
                    3,
                )
for j in range(31):
    a = 2.791 * (j / 30 - 0.5)
    p = V((0.191 * sin(a), -0.171 * cos(a) - 0.026, 1.223))
    q = p + V((0.147 * sin(a) - 0.089, -0.027 * cos(a), rand(-0.796, -0.283)))

    def strand(t):
        return p.lerp(q, t) + V(
            (0.033 * sin(13 * t + j), -0.063 * sin(t * pi), 0.031 * cos(11 * t + j))
        ) * sin(pi * t)

    ribbon(strand, 0.029, group("Hem"), [welt, algae, wet, verd][j % 4])
for j in range(3):
    p = V((-0.097 + 0.027 * j, -0.203, 1.206))
    q = p - 0.173 * Z - 0.054 * j * Z
    arc([p, q], 0.006, group("Hem"), welt)
    oval(q, 0.034 * X, 0.037 * Y, 0.047 * Z, scale if j else algae, group("Hem"))
for j in range(6):
    ring(
        head - (0.166 + 0.011 * j) * Z,
        (0.091 + 0.013 * j) * X,
        (0.081 + 0.017 * j) * Y,
        0.011,
        torso,
        wet if j % 3 else welt,
        26,
        5,
    )
for s in sides:
    for j in range(4):
        p = head + V((s * 0.081, 0.029, -0.021 + j * 0.021))
        q = p + V((s * (0.138 + 0.059 * j), 0.079, 0.197 + 0.021 * j))
        arc([p, p + 0.121 * s * X + 0.073 * Y, q], 0.009, H, wet, 19, 4)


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
        lambda u, v: (boot(u, v), shoe, uv(529 + 32 * sin(v * tau), 1228 + 137 * u)),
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
            371 + 11 * sin(tau * v),
            439 + 174 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (427, 457))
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
    for j in range(8):
        t = 0.717 + 0.036 * j
        tube(
            lambda v: sleeve(t + 0.011 * sin(21 * v + j), v),
            0.009,
            sw(t),
            welt if j % 2 else wet,
            29,
            5,
        )
        t = 0.579 + 0.046 * j
        tube(
            lambda v: leg(t + 0.027 * sin(8 * v + j), v),
            0.009,
            lw(t),
            welt if j % 2 else scale,
            26,
            5,
        )
    oval(h, 0.037 * X, 0.039 * Y, 0.043 * Z, skin, w, 16, 11)
    c = comb if s < 0 else kelp
    arc([h, c], 0.034, w, skin, 13)
    for j in range(4):
        p = c + (0.024 * j - 0.036) * X
        arc(
            [
                p + 0.051 * Y + 0.019 * Z,
                p + 0.039 * Z,
                p - 0.033 * Y,
                p - 0.029 * Y - 0.036 * Z,
                p - 0.009 * Y - 0.044 * Z,
            ],
            lambda t: 0.011 - 0.003 * t,
            w,
            skin,
            18,
            7,
        )
        bead(p + 0.03 * Z, 0.012, w, skin)
    arc(
        [h - 0.031 * s * X, c - 0.061 * s * X, c - 0.019 * s * X - 0.048 * Z],
        0.014,
        w,
        skin,
        11,
    )

w = group("Comb")


def comb_at(t):
    return comb + V((-0.164 * sin(t * pi), -0.019 * sin(t * pi), -0.477 * t))


tube(comb_at, lambda t: 0.026 - 0.014 * t, w, welt, 31, 8)
for i in range(19):
    t = 0.109 + 0.046 * i
    q = comb_at(t)
    d = V((0.141, 0, -0.043 + 0.083 * t))
    tube(
        lambda v: q + d * v - 0.013 * sin(v * pi) * Y,
        lambda v: 0.007 * (1 - 0.761 * v),
        w,
        scale,
        11,
        5,
    )
    bead(q - 0.016 * Y, 0.009, w, brass)
for j in [1, -1]:
    tube(lambda t: comb_at(t) + j * 0.014 * Y, 0.004, w, brass, 33)
w = group("Eelgrass")
for j in range(17):
    q = kelp + V((rand(-0.081, 0.116), rand(-0.133, 0.046), rand(-0.259, -0.441)))

    def tendril(t):
        return kelp.lerp(q, t) + sin(pi * t) * V(
            (0.023 * sin(11 * t + j), 0.031 * cos(14 * t + j), 0.024 * cos(11 * t))
        )

    ribbon(tendril, 0.016, w, algae if j % 2 else wet)
    bead(tendril(0.831), 0.011, w, welt)
w = group("Wake")
for j in range(7):
    q = comb_at(j * 0.119 + 0.159)
    arc(
        [q, q + 0.071 * X - 0.047 * Y, q + 0.116 * X - 0.089 * Y],
        lambda t: 0.004 * (1 - t),
        w,
        salt,
        9,
        4,
    )

mesh.finish("Return tide")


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
        + 0.263 * gather
        - 0.441 * cast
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
            -0.244
            + 0.094 * breath
            + 0.259 * gather
            + 0.226 * cast
            + 0.296 * hit
            - 0.479 * examine
            + 0.271 * bow,
        )
        @ Q(
            X,
            -0.241
            + 0.039 * cos(p)
            + 0.081 * focus
            + 0.169 * cast
            - 0.223 * hit
            - 0.167 * exchange
            + 0.421 * bow,
        ),
    )
    key(
        "Ladder",
        Q(
            Z,
            0.019 * sin(p)
            - 0.079 * step
            - 0.127 * gather
            + 0.163 * cast
            - 0.141 * hit
            + 0.261 * exchange
            - 0.171 * bow,
        )
        @ Q(
            Y,
            0.069 * cos(p)
            + 0.091 * step
            + 0.169 * gather
            - 0.176 * cast
            + 0.214 * hit
            - 0.211 * exchange
            + 0.311 * bow,
        ),
    )
    key(
        "Cape",
        Q(
            X,
            0.039 * cos(p)
            + 0.134 * step
            + 0.177 * gather
            + 0.153 * cast
            + 0.119 * hit
            + 0.283 * examine
            + 0.137 * bow,
        )
        @ Q(
            Z,
            0.083 * breath
            - 0.079 * gather
            - 0.244 * cast
            + 0.167 * hit
            - 0.361 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.819 * s
        wave = (
            0.113 * sin(phase)
            + 0.121 * step * cos(phase)
            + 0.227 * gather
            - 0.244 * cast
            + 0.274 * settle
            + 0.139 * hit
            - 0.317 * examine
            + 0.173 * bow
        )
        key(
            f"Kelp.{s}",
            Q(Y, -s * wave)
            @ Q(
                Z,
                0.119 * cos(phase)
                + 0.156 * step
                - 0.396 * gather
                + 0.461 * cast
                - 0.277 * hit
                + 0.421 * exchange
                - 0.347 * bow,
            ),
        )
        key(
            f"Lock.{s}",
            Q(
                X,
                0.061 * cos(phase)
                + 0.087 * step
                + 0.084 * gather
                - 0.181 * cast
                - 0.207 * hit
                + 0.246 * examine
                + 0.151 * bow,
            ),
        )
        key(
            f"Frond.{s}",
            Q(
                Y,
                -s
                * (
                    0.111 * sin(phase)
                    + 0.161 * step
                    + 0.274 * gather
                    + 0.519 * cast
                    + 0.319 * hit
                    + 0.587 * examine
                    - 0.117 * bow
                ),
            )
            @ Q(
                Z,
                0.073 * sin(p)
                + 0.131 * step
                - 0.391 * gather
                + 0.431 * cast
                - 0.343 * hit
                + 0.139 * exchange
                + 0.271 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        target = h + V(
            (
                s
                * (
                    0.023 * sin(phase)
                    - 0.183 * gather
                    + 0.114 * focus
                    - 0.149 * cast
                    + 0.181 * settle
                    + 0.169 * hit
                    - 0.167 * examine
                    - 0.121 * bow
                ),
                s * 0.144 * step * cos(p)
                - 0.176 * gather
                - 0.113 * focus
                - (0.691 if s < 0 else 0.046) * cast
                - 0.169 * settle
                - 0.177 * hit
                - 0.236 * examine
                - 0.157 * bow,
                0.021 * sin(p)
                + 0.057 * step
                + 0.361 * gather
                + 0.116 * focus
                + 0.337 * cast
                + 0.173 * settle
                + 0.236 * hit
                + 0.561 * examine
                + 0.141 * exchange
                + 0.071 * bow,
            )
        )
        rotation = Q(
            Z,
            s
            * (
                0.126 * breath
                + 0.396 * gather
                + 0.184 * cast
                - 0.279 * hit
                + 0.367 * examine
            ),
        ) @ Q(
            X,
            0.057 * sin(p)
            - 0.619 * gather
            - 0.641 * focus
            - (1.297 if s < 0 else 0.341) * cast
            - 0.496 * settle
            - 0.713 * hit
            - 1.094 * examine
            + 0.217 * bow,
        )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.719 * X + 0.221 * Y - 0.713 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.067
                    + 0.023 * sin(phase)
                    + 0.129 * step
                    + 0.261 * cast
                    + 0.193 * hit
                    + 0.107 * bow
                ),
            )
            @ Q(X, 0.071 * cos(phase) - max(0, clearance - 0.099) * 1.73),
        )
    key(
        "Comb",
        Q(
            Y,
            0.066 * sin(p)
            - 0.184 * step
            - 0.171 * focus
            + 0.291 * cast
            - 0.219 * hit
            + 0.236 * exchange
            - 0.176 * bow,
        ),
    )
    key(
        "Eelgrass",
        Q(
            X,
            0.111 * cos(p)
            + 0.319 * step
            - 0.319 * gather
            + 0.461 * cast
            + 0.477 * hit
            - 0.197 * examine
            + 0.141 * bow,
        ),
    )
    key(
        "Wake",
        Q(
            Z,
            0.117 * sin(p)
            + 0.089 * step
            + 0.281 * focus
            - 0.274 * cast
            + 0.327 * hit
            + 0.514 * exchange
            + 0.171 * bow,
        ),
        -Z * 0.217 * cast,
    )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
