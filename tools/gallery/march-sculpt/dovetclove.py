"""Dovet Clove • Seller of smoked lenses. Blender 4.3 -- model.glb."""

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
    "Dovet Clove", bpy.data.armatures.new("Blind Caravan")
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
rng = random.Random(91648)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.938))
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
    elbow = V((s * 0.454, -0.091, 1.319))
    wrist = V((s * 0.593, -0.314, 1.631)) if s < 0 else V((0.566, -0.311, 1.524))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[1][2] - 0.114 * Y
pivot = arms[-1][2] - 0.117 * Y
joint("Staff", grip, grip + 0.347 * Z, "Hand.1")
joint("Fan", pivot, pivot + 0.101 * Z, "Hand.-1")
for i in range(7):
    joint(f"Lens.{i}", pivot, pivot + 0.249 * Z, "Fan")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
joint(
    "Mantle",
    chest + 0.167 * Y + 0.451 * Z,
    chest - 0.357 * X + 0.637 * Y - 0.421 * Z,
    "Chest",
)
joint("Lock", head + 0.119 * Z, head + 0.129 * Z - 0.269 * X, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/brine_caravan/dovet_clove.png"
panel = mesh.front = paint(
    "Seller of smoked lenses cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.201, 0.073, 0.032))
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
mm = 0.000446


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
    (-269, 61, -87, 129),
    (-246, 87, -61, 156),
    (-211, 119, -51, 161),
    (-151, 141, -39, 176),
    (-111, 149, -27, 183),
    (-77, 176, -11, 211),
    (-45, 184, 1, 212),
    (0, 166, 7, 211),
    (61, 174, 13, 217),
    (121, 169, 22, 211),
    (171, 161, 26, 197),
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
        61 * g(x, z - 12, 21, 79)
        + 79 * g(x - 7 * side, z + 49, 27, 59)
        + 51 * g(x, z + 96, 23, 19)
        + 46 * g(x - 42, z + 91, 29, 21)
    )
    brow = (
        59 * g(x - 78, z - 51 - 0.311 * (x - 65) + 23 * side, 67, 23)
        - 23 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        47 * g(x - 101, z + 48, 49, 39)
        - 36 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        23 * g(x, z + 143, 64, 37)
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
    p = np.full(x.shape + (3,), (0.491, 0.286, 0.157))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.361, 0.149, 0.081), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.129, 0.051, 0.023), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.071, 0.031, 0.013), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.497, 0.231, 0.089), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.261, 0.089, 0.061), 1)
    glaze(x, z + 164, 42, 12, (0.431, 0.221, 0.123), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.487, 0.269, 0.111), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(116):
        a, b = rand(-157, 157), rand(-113, -26)
        r = rand(0.87, 3.37)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    glaze(u - 86, z + 64 - 0.011 * (u - 86) ** 2, 49, 24, (0.183, 0.071, 0.036), 0.977)
    glaze(u - 86, z + 67 - 0.011 * (u - 86) ** 2, 41, 9, (0.321, 0.145, 0.091), 0.811)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Glare", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (17 if k > 0 else 11) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.173, 0.142, 0.129)), s > 0)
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
    center = cornea(0.493 + 0.011 * s, 0.508)[0] + F * 0.00045
    oval(
        center,
        X * 0.008,
        Y * 0.00196,
        Z * 0.008,
        finish("Ink", (0.036, 0.095, 0.116), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0043, Y * 0.00114, Z * 0.0047, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 47 - 5 * s - 0.201 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            floss,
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
    lambda u: facepos(96 * u - 48, -143 - 0.0041 * (96 * u - 48) ** 2, 1.52),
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
for s in sides:
    for i in range(21):
        x = 43 + i * 4
        z = -67 + 0.011 * (x - 86) ** 2 + rand(-9, 9)
        bead(
            facepos(s * x, z, 1.234), rand(0.0006, 0.0017), H, fold if i % 3 else blush
        )

indigo = finish("Lapis", (0.014, 0.009, 0.049))
salt = finish("Scale", (0.607, 0.516, 0.446), 0.071, 0.341)
smoke = finish("Smoked glass", (0.044, 0.026, 0.019), 0.681, 0.109)
gold = finish("Burnished", (0.683, 0.351, 0.091), 0.79, 0.196)
ray = finish("Glare of salt", (0.956, 0.716, 0.329), 0.071, 0.139, 2.973)
glass = finish("Crystal", (0.421, 0.351, 0.264), 0.271, 0.139)
glass.use_nodes = True
bs = glass.node_tree.nodes["Principled BSDF"]
bs.inputs["Alpha"].default_value = 0.411
bs.inputs["Base Color"].default_value = (0.421, 0.351, 0.264, 1)
bs.inputs["Metallic"].default_value = 0.271
bs.inputs["Roughness"].default_value = 0.139
glass.surface_render_method = "DITHERED"
for i in range(53):
    p = facepos(rand(-39, 39), rand(-239, -211), 2)
    q = head - 0.11 * Y - 0.196 * Z
    arc(
        [p, p - 0.011 * Y - 0.023 * Z, q + rand(-0.007, 0.007) * X],
        lambda t: 0.003 * (1 - t),
        H,
        floss if i % 3 else linen,
    )
for s in sides:
    for i in range(17):
        p = facepos(s * rand(11, 31), rand(-134, -119), 3)
        arc(
            [
                p,
                p + s * 0.029 * X - 0.002 * Y - 0.003 * Z,
                p + s * 0.054 * X + 0.006 * Y + 0.011 * Z,
            ],
            lambda t: 0.00174 * (1 - t),
            H,
            floss,
        )
oval(head + 0.076 * Z + 0.046 * Y, 0.084 * X, 0.082 * Y, 0.069 * Z, welt, H, 26, 16)
w = group("Lock")
for i in range(106):
    p = head + V((rand(-0.066, 0.091), rand(-0.061, 0.064), rand(0.067, 0.126)))
    d = rand(0.097, 0.313)
    tube(
        lambda t: p
        + V(
            (
                -t * d,
                0.023 * sin(t * 7 + i) + 0.057 * t,
                0.054 * sin(4 * t) - 0.059 * t + 0.014 * sin(i + 11 * t),
            )
        ),
        lambda t: 0.0041 * (1 - t * t) * min(1, t * 8),
        w,
        linen if i % 4 == 0 else welt if i % 2 else floss,
        17,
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
        uv(562 + 34 * sin(v * tau), 527 - 219 * u),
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


for j in range(9):
    p = jerkin(0.153 + 0.073 * j, 0, 0.016)
    bead(p, 0.009, torso, gold)
    for s in sides:
        tube(
            lambda v: jerkin(
                0.153 + 0.073 * j + 0.029 * sin(pi * 2 * v), s * 0.673 * v, 0.017
            ),
            0.0026,
            torso,
            gold,
            26,
        )
for s in sides:
    for j in range(3):

        def collar(t, v):
            a = s * (0.541 + 2.61 * v)
            r = 0.157 + 0.193 * t + 0.013 * j + 0.019 * sin(17 * a)
            return V(
                (
                    r * sin(a),
                    r * -0.797 * cos(a) - 0.017,
                    1.81 - 0.197 * t * t - 0.041 * j + 0.071 * v,
                )
            )

        grid(
            11,
            59,
            lambda t, v: (collar(t, v), torso, uv(401 + 36 * v, 241 + 39 * t)),
            panel,
            s < 0,
        )
        tube(lambda v: collar(1, v), 0.006, torso, gold, 61)
        for i in range(71):
            bead(collar(rand(0.81, 1), rand(0, 1)), rand(0.003, 0.013), torso, salt)

    def tunic(t, v):
        a = s * pi * v
        return root + V(
            (
                (0.256 + 0.117 * t) * sin(a),
                -(0.229 + 0.097 * t) * cos(a),
                0.143 - 0.324 * t + 0.021 * sin(a * 11),
            )
        )

    grid(
        21,
        59,
        lambda t, v: (
            tunic(t, v),
            mix("Root", f"Tail.{s}" if v < 0.671 else "Wrap", ease(t)),
            uv(541 + 51 * sin(pi * v), 526 + 79 * t),
        ),
        panel,
        s < 0,
    )
for j in range(2):
    tube(
        lambda v: jerkin(0.173 + 0.106 * sin(tau * v + j * 2.11), v * tau, 0.057),
        0.023,
        waist,
        tar,
        67,
    )
for i in range(12):
    a = i * tau / 12
    p = jerkin(0.113, a, 0.069)
    q = p - (0.091 + 0.091 * sin(i * 1.137) ** 2) * Z
    arc([p, q], 0.004, waist, gold)
    ring(q, 0.044 * X, 0.044 * Z, 0.004, waist, gold, 21)
    oval(q, 0.041 * X, 0.009 * Y, 0.041 * Z, smoke, waist, 18)
w = group("Mantle")


def mantle(t, v):
    a = (v - 0.5) * 3.636
    return chest + V(
        (
            (0.289 + 0.571 * t) * sin(a) - 0.531 * t,
            0.097
            + (0.139 + 0.431 * t) * cos(a)
            + 0.033 * sin(23 * a + 11 * t)
            + 0.367 * t,
            0.519 - 1.099 * t + 0.137 * t * sin(9 * v) + 0.041 * sin(33 * a),
        )
    )


grid(39, 114, lambda t, v: (mantle(t, v), w, uv(103 + 123 * v, 489 + 476 * t)), panel)
for i in range(11):
    tube(lambda t: mantle(t, i / 10), 0.005, w, linen, 47)
for i in range(166):
    bead(mantle(rand(0.179, 0.99), rand(0, 1)), rand(0.003, 0.013), w, salt)


# Stiff lapis gorget, pleated to nest between the salt mantle and jaw.
def ruff(t, a):
    r = 0.078 + 0.094 * (1 - t) ** 2 + 0.006 * sin(29 * a + t * 0.84)
    return head + V(
        (
            r * sin(a),
            -0.018 - r * cos(a),
            -0.261 + 0.128 * t - 0.012 * cos(a) + 0.011 * sin(2 * a),
        )
    )


grid(17, 164, lambda t, v: (ruff(t, v * tau), torso, (t, v)), indigo)
for row in [0.23, 0.76, 0.97]:
    tube(lambda v: ruff(row, v * tau), 0.003, torso, gold, 173)
for j in range(2):
    tube(
        lambda v: ruff(0.497 + 0.214 * cos(14 * tau * v + pi * j), v * tau),
        0.0019,
        torso,
        gold,
        219,
    )
for i in range(-3, 4):
    a = i * pi / 7
    bead(ruff(0.497, a), 0.009, torso, salt)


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
        lambda u, v: uv(345 + 21 * sin(v * tau), 941 + 183 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(323 + 33 * sin(v * tau), 1228 + 137 * u)),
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
            298 + 21 * sin(tau * v),
            391 + 92 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (334, 439))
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
    for i in range(16):

        def breeches(t, v):
            a = (i + v) * tau / 16
            r = 0.086 + 0.063 * sin(pi * t) ** 0.4
            m, n, o = legs[s]
            return m.lerp(n, 0.011 + 0.946 * t) + V((r * sin(a), r * cos(a), 0))

        grid(
            17,
            5,
            lambda t, v: (breeches(t, v), group(f"Thigh.{s}"), (t, v)),
            tar if i % 2 else brass,
        )
    if s > 0:
        arc([h, grip + 0.019 * Y, grip - 0.019 * X], 0.043, w, skin)
        for j in range(4):
            p = grip + Z * (0.026 * j - 0.039)
            arc(
                [
                    p + 0.036 * X,
                    p - 0.041 * Y,
                    p - 0.029 * X - 0.033 * Y,
                    p - 0.031 * X,
                ],
                0.014,
                w,
                skin,
            )
        arc(
            [
                h - 0.029 * X,
                grip - 0.039 * X + 0.046 * Z,
                grip - 0.013 * X + 0.026 * Z - 0.039 * Y,
            ],
            0.017,
            w,
            skin,
        )
    else:
        arc([h, pivot], 0.037, w, skin)
        for j in range(4):
            p = pivot + Z * (0.026 * j - 0.037)
            arc(
                [
                    p - 0.036 * X,
                    p - 0.041 * Y,
                    p + 0.026 * X - 0.033 * Y,
                    p + 0.044 * X + 0.041 * Z,
                ],
                0.011,
                w,
                skin,
            )
        arc(
            [
                h + 0.029 * X,
                pivot + 0.039 * X + 0.046 * Z,
                pivot + 0.013 * X + 0.026 * Z - 0.039 * Y,
            ],
            0.017,
            w,
            skin,
        )
    ring((grip if s > 0 else pivot) - 0.029 * Y, 0.011 * X, 0.011 * Z, 0.006, w, gold)
    for j in range(4):
        tube(
            lambda t: sleeve(0.791 + j * 0.036, t),
            0.009,
            group(lower),
            gold if j == 0 else linen,
            33,
        )

w = group("Staff")
c = grip + 0.376 * Z
arc([grip - 1.251 * Z, grip + 0.211 * Z], 0.023, w, brass, 17, 11)
for j in range(13):
    p = grip + (0.218 - 0.119 * j) * Z
    ring(p, 0.029 * X, 0.029 * Y, 0.009, w, gold)
    oval(p - 0.024 * Z, 0.026 * X, 0.026 * Y, 0.034 * Z, brass, w)
for j in [-1, 1]:
    ring(c + 0.019 * j * Y, 0.173 * X, 0.173 * Z, 0.019, w, brass, 59)
oval(c, 0.171 * X, 0.019 * Y, 0.171 * Z, glass, w, 34, 19)
arc(
    [c - 0.137 * X - 0.091 * Z - 0.021 * Y, c + 0.129 * X + 0.09 * Z - 0.021 * Y],
    0.004,
    w,
    ray,
)
for i in range(21):
    a = tau * i / 21
    d = sin(a) * X + cos(a) * Z
    q = c + 0.197 * d
    ring(q, 0.013 * X, 0.013 * Z, 0.004, w, gold)
    arc(
        [q, q + 0.037 * d, q + 0.049 * d + 0.019 * d.cross(Y)],
        lambda t: 0.007 * (1 - t),
        w,
        gold,
    )
bead(pivot, 0.031, group("Fan"), brass)
for i in range(7):
    w = group(f"Lens.{i}")
    p = pivot + 0.019 * (i - 3) * Y
    c = p + 0.273 * Z
    arc([pivot, p + 0.081 * Z, c - 0.049 * Z], 0.009, w, gold)
    ring(c, 0.061 * X, 0.061 * Z, 0.004, w, brass, 31)
    oval(c, 0.058 * X, 0.007 * Y, 0.058 * Z, smoke, w, 23, 12)
    arc(
        [c - 0.036 * X + 0.029 * Z - 0.006 * Y, c - 0.013 * X + 0.049 * Z - 0.006 * Y],
        0.002,
        w,
        pearl,
    )
mesh.finish("Safe for the crossing")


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
        + 0.437 * gather
        - 0.341 * cast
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
            -0.017
            + 0.069 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.616 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.173
            + 0.054 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.329 * examine
            - 0.147 * exchange
            + 0.319 * bow,
        )
        @ Q(
            Y, -0.143 - 0.071 * breath - 0.261 * gather - 0.137 * cast + 0.119 * examine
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
    key("Staff", Q())
    key("Fan", Q())
    key(
        "Lock",
        Q(
            Y,
            0.147 * sin(p)
            + 0.163 * step
            - 0.196 * gather
            + 0.24 * cast
            + 0.341 * hit
            + 0.293 * examine,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.079 * breath
            + 0.189 * step
            + 0.217 * gather
            + 0.346 * cast
            + 0.133 * hit
            + 0.197 * examine,
        )
        @ Q(
            Z,
            0.137 * sin(2 * p)
            + 0.083 * step
            + 0.167 * gather
            - 0.261 * cast
            + 0.154 * hit
            + 0.17 * examine,
        ),
    )
    for i in range(7):
        spread = (
            0.32
            + 0.017 * sin(p + i * 0.117)
            - 0.299 * gather
            + 0.091 * cast
            + 0.039 * hit
            - 0.247 * exchange
        )
        key(
            f"Lens.{i}",
            Q(
                Y,
                -0.493
                + (i - 3) * spread
                + 0.157 * cast
                + 0.147 * hit
                + 0.311 * examine,
            ),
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
                    + 0.061 * sin(phase)
                    + 0.133 * step
                    + 0.216 * cast
                    + 0.123 * hit
                    + 0.121 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s > 0:
            target = V(
                (
                    0.537
                    + 0.026 * sin(phase)
                    + 0.124 * gather
                    - 0.211 * cast
                    + 0.091 * hit
                    - 0.079 * examine,
                    -0.339
                    + 0.124 * step * cos(p)
                    + 0.314 * gather
                    - 0.784 * cast
                    - 0.121 * hit
                    - 0.091 * examine,
                    1.539
                    + 0.037 * sin(phase)
                    + 0.069 * step
                    + 0.179 * gather
                    - 0.181 * cast
                    - 0.057 * hit
                    + 0.127 * examine
                    - 0.062 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.027
                + 0.057 * sin(phase)
                + 0.287 * gather
                - 0.137 * cast
                - 0.227 * hit
                + 0.094 * examine,
            ) @ Q(
                X,
                0.067
                + 0.071 * breath
                + 0.09 * step
                - 0.731 * gather
                + 1.629 * cast
                + 0.211 * hit
                + 0.129 * examine
                + 0.071 * bow,
            )
        else:
            target = V(
                (
                    -0.587
                    + 0.038 * sin(phase)
                    + 0.176 * gather
                    - 0.107 * cast
                    + 0.091 * hit
                    + 0.219 * examine,
                    -0.431
                    + 0.147 * step * cos(p)
                    - 0.214 * gather
                    + 0.232 * cast
                    - 0.147 * hit
                    - 0.167 * examine
                    - 0.131 * bow,
                    1.591
                    + 0.067 * sin(p)
                    + 0.047 * step
                    + 0.117 * gather
                    - 0.183 * cast
                    + 0.119 * settle
                    + 0.147 * hit
                    + 0.203 * examine
                    + 0.187 * exchange
                    - 0.119 * bow,
                )
            )
            rotation = Q(
                Z,
                0.136 * sin(phase)
                - 0.119 * gather
                + 0.173 * cast
                + 0.118 * hit
                - 0.251 * examine,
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
