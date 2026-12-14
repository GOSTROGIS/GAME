"""Gill Yander • Boatwright’s son. Blender 4.3 -- model.glb."""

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
    "Gill Yander", bpy.data.armatures.new("Chain Divers")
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
rng = random.Random(71629)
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
    elbow = V((s * 0.409, 0.018, 1.317))
    wrist = V((s * 0.482, -0.291, 1.184)) if s < 0 else V((0.466, -0.258, 1.127))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.093 * Y - 0.032 * Z
swivel = grip - 0.273 * Z
cabin = arms[1][2] - 0.114 * Y + 0.043 * Z
joint("Hawse", grip, swivel, "Hand.-1")
joint("Anchor", swivel, swivel - 0.331 * Z, "Hawse")
joint("Fallow", cabin, cabin + 0.112 * Z, "Hand.1")
joint("Sail", cabin + 0.088 * Z, cabin + 0.271 * Z, "Fallow")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = head + V((0.079, -0.029, -0.071 + 0.019 * s))
    joint("Pennant" if s == 1 else "Stream", p, p + 0.372 * X - 0.043 * Z, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/chain_divers/gill_yander.png"
panel = mesh.front = paint(
    "Boatwright’s son cloth", source if source.exists() else base / source.name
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
    (-281, 1, -111, 0.5),
    (-269, 84, -82, 113),
    (-246, 124, -51, 149),
    (-211, 156, -45, 166),
    (-151, 168, -24, 186),
    (-111, 162, -9, 197),
    (-77, 177, -1, 203),
    (-45, 176, 1, 208),
    (0, 179, 7, 211),
    (61, 189, 16, 216),
    (121, 181, 17, 223),
    (171, 174, 24, 191),
    (218, 146, 32, 163),
    (255, 99, 33, 108),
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
        + 55 * g(x - 7 * side, z + 49, 31, 54)
        + 49 * g(x, z + 81, 26, 19)
        + 36 * g(x - 37, z + 91, 31, 19)
    )
    brow = (
        53 * g(x - 73, z - 42 - 0.33 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        29 * g(x - 101, z + 48, 49, 39)
        + 16 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        31 * g(x, z + 143, 64, 37)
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
    p = np.full(x.shape + (3,), (0.552, 0.379, 0.29))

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
    return pigment("Sea spray", p, 0.613)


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
    center = cornea(0.485 + 0.007 * s, 0.554)[0] + F * 0.00045
    oval(
        center,
        X * 0.0065,
        Y * 0.00196,
        Z * 0.0065,
        finish("Ink", (0.037, 0.078, 0.089), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0034, Y * 0.00114, Z * 0.0037, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 29 - 6 * s + 0.163 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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

hemp = finish("Hemp", (0.184, 0.111, 0.062))
iron = finish("Drowned iron", (0.071, 0.042, 0.029), 0.57, 0.376)
cloth = finish("Sailcloth", (0.496, 0.416, 0.331))
linen = finish("Stain", (0.228, 0.179, 0.127))
rust = finish("Barge paint", (0.209, 0.043, 0.019))
rime = finish("Fallow window", (0.024, 0.512, 0.91), 0.04, 0.19, 2.7)
wave = finish("Soaked ringlets", (0.012, 0.009, 0.011), 0.219, 0.232)
# Water-black curls hang clear of the bridge.
oval(head + 0.061 * Z + 0.026 * Y, 0.097 * X, 0.089 * Y, 0.088 * Z, wave, H, 27, 16)
for i in range(81):
    a = i * tau / 81
    p = head + V((0.071 * sin(a), 0.021 - 0.066 * cos(a), 0.102 + rand(-0.009, 0.016)))
    length = rand(0.156, 0.211) * (0.21 + 0.79 * min(1, (1 - cos(a)) ** 1.47))

    def curl(t):
        b = a + 0.296 * sin(7 * t + a * 2)
        return p + V(
            (
                0.032 * sin(b) * sin(pi * t) + 0.022 * sin(13 * t + a * 7) * t,
                -0.059 * cos(b) * sin(2.31 * t) + 0.012 * cos(19 * t + a * 9),
                0.026 * sin(6 * t) - length * t,
            )
        )

    tube(curl, lambda t: 0.0137 * (1 - t**1.34), H, wave if i % 3 else hair, 23, 6)
    tube(lambda t: curl(t) + 0.01 * (1 - t) * F, 0.00093, H, fold, 21, 4)
for j in range(361):
    x = rand(-139, 139)
    z = rand(-232 + abs(x) * 0.27, -121 + abs(x) * 0.33)
    p = facepos(x, z, 2)
    arc([p, p + F * 0.001 - rand(0.002, 0.008) * Z], 0.00067, H, hair, 2, 4)
arc([facepos(x, z, 3) for x, z in [(-66, 98), (-89, 45), (-94, 19)]], 0.0017, H, blush)
ring(head + V((0.086, 0.001, -0.071)), X * 0.011, Z * 0.016, 0.0027, H, brass)


def gag(t, v):
    a = t * tau
    return head + V(
        (
            0.091 * sin(a),
            -0.007 - 0.116 * cos(a),
            -0.074
            + 0.042 * (v - 0.5)
            + 0.006 * cos(4 * a)
            + 0.0018 * sin(24 * v + 4 * a),
        )
    )


grid(59, 17, lambda t, v: (gag(t, v), H, uv(494 + 44 * v, 131 + 5 * t)), panel)
for j in [0, 0.33, 0.71, 1]:
    tube(lambda t: gag(t, j), 0.0012, H, cloth if j else linen, 58, 5)
for s in sides:
    p = head + V((0.079, -0.029, -0.071 + 0.019 * s))
    w = group("Pennant" if s == 1 else "Stream")

    def rag(t, v):
        return p + V(
            (
                (0.331 + 0.092 * s) * t + 0.019 * sin(11 * v) * t,
                0.076 * t + 0.019 * sin(14 * t + s),
                -0.083 * t + 0.019 * sin(12 * t + 2 * s) + 0.026 * (v - 0.5),
            )
        )

    grid(36, 13, lambda t, v: (rag(t, v), w, (t, v)), cloth)
    for j in range(3):
        tube(lambda t: rag(t, 0.5 * j), 0.0011, w, linen, 39, 4)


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
        uv(405 + 27 * sin(v * tau), 511 - 211 * u),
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


# Thick folded collar, diagonal chain and massive bundles of spliced hemp.
for s in sides:
    tube(
        lambda t: jerkin(0.352 + 0.598 * t, s * (0.416 + 0.387 * t), 0.019),
        lambda t: 0.018 + 0.014 * t,
        torso,
        iron,
        23,
    )
    stitch(
        lambda t: jerkin(0.379 + 0.551 * t, s * (0.654 + 0.379 * t), 0.021),
        torso,
        linen,
        17,
        0.003,
    )
for j in range(7):
    p = jerkin(0.369 + j * 0.067, 0.441, 0.039)
    ring(p, X * 0.011, Z * 0.011, 0.0027, torso, brass, 14)
for j in range(6):

    def rope(t):
        a = t * tau
        return V(
            (
                -0.31 + 0.063 * cos(a) + 0.041 * sin(2 * a) - 0.015 * j,
                0.263 * cos(a),
                1.517 + 0.221 * sin(a) - 0.017 * j,
            )
        )

    for k in range(3):
        tube(
            lambda t: rope(t)
            + V(
                (
                    0.009 * cos(t * 141 + tau * k / 3),
                    0,
                    0.009 * sin(t * 141 + tau * k / 3),
                )
            ),
            0.0081,
            torso,
            hemp if k != 1 else wood,
            131,
            5,
        )


def link(p, d, a, w, r=0.027):
    a = (a - a.dot(d) * d).normalized()
    ring(p, a * r, d * r * 1.62, r * 0.377, w, iron, 21, 8)


for s in sides:
    line = [
        V(q)
        for q in [
            (-0.243, 0, 1.714),
            (-0.171, 0.181 * s, 1.614),
            (-0.018, 0.241 * s, 1.44),
            (0.121, 0.191 * s, 1.298),
            (0.273, 0, 1.197),
        ]
    ]
    for j in range(15):
        t = j / 15
        d = (path(line, t + 0.01) - path(line, t)).normalized()
        link(
            path(line, t),
            d,
            X if j % 2 else Y,
            mix("Chest", "Root", ease((t - 0.47) / 0.45)),
            0.033,
        )
for i in range(6):
    tube(
        lambda t: jerkin(0.149 + 0.023 * i, t * tau, 0.009),
        0.018,
        waist,
        rust if i % 4 else leather,
        46,
    )
arc(
    [
        V(v)
        for v in [
            (0.071, -0.232, 1.14),
            (0.151, -0.221, 1.12),
            (0.139, -0.231, 1.054),
            (0.066, -0.241, 1.071),
            (0.071, -0.232, 1.14),
        ]
    ],
    0.009,
    waist,
    brass,
)


def skirt(t, v):
    a = (v - 0.5) * 5.08
    r = 0.259 + 0.113 * t + 0.018 * sin(a * 21 + 5 * t)
    return V(
        (
            r * sin(a),
            0.035 + 0.817 * r * cos(a),
            1.163 - 0.447 * t + 0.084 * t * sin(11 * a) + 0.051 * t * sin(a),
        )
    )


def cw(t):
    return mix("Root", "Wrap", ease(t / 0.739))


grid(
    28,
    106,
    lambda t, v: (skirt(t, v), cw(t), uv(361 + 47 * sin(4 * v), 633 + 257 * t)),
    panel,
)
for j in [0, 1]:
    tube(lambda t: skirt(t, j), 0.007, cw, leather, 21)
for j in range(3):

    def sash(t, v):
        return V(
            (
                -0.164 - 0.056 * t + 0.064 * (v - 0.5) + 0.039 * sin(6 * t + j),
                -0.217 - 0.092 * t + 0.016 * cos(7 * t + j + 5 * v),
                1.166 - 0.501 * t + 0.103 * j + 0.027 * sin(17 * v) * t,
            )
        )

    grid(
        27,
        14,
        lambda t, v: (sash(t, v), group("Hem"), uv(409 + 14 * v, 570 + 232 * t)),
        panel,
    )
    tube(lambda t: sash(t, 0.067), 0.004, group("Hem"), rust, 21)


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
        lambda u, v: uv(333 + 17 * sin(v * tau), 957 + 183 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(338 + 23 * sin(v * tau), 1228 + 137 * u)),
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
            646 + 11 * sin(tau * v),
            352 + 217 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (441, 359))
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
    shin = group(f"Shin.{s}")
    for i in range(3):
        tube(lambda t: leg(0.795 + i * 0.049, t), 0.018, shin, brass, 39, 11)
        for u in [-1, 1]:
            tube(
                lambda t: leg(0.795 + i * 0.049 + 0.017 * u, t), 0.007, shin, copper, 39
            )
    for j in range(7):
        u = 0.697 + j * 0.046
        tube(
            lambda t: sleeve(u, t),
            0.018,
            group(lower),
            iron if j % 3 else leather,
            26,
            9,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        arc([h, grip + 0.027 * Y, grip + 0.041 * X], 0.046, w, leather)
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
                iron,
            )
        arc(
            [
                h + 0.031 * X,
                grip + 0.047 * X + 0.046 * Z,
                grip + 0.014 * X + 0.026 * Z - 0.038 * Y,
            ],
            0.017,
            w,
            leather,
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

for i in range(6):
    link(grip - 0.053 * i * Z, Z, X if i % 2 else Y, group("Hawse"), 0.024)
w = group("Anchor")
o = swivel - 0.312 * Z
arc([swivel, o], lambda t: 0.023 - 0.009 * sin(t * pi), w, iron, 23, 10)
ring(swivel - 0.032 * Z, 0.033 * X, 0.033 * Z, 0.012, w, copper)
for s in sides:
    q = o + 0.147 * s * X + 0.112 * Z
    arc(
        [o, o + 0.094 * s * X + 0.014 * Z, q],
        lambda t: 0.022 + 0.011 * t,
        w,
        iron,
        18,
        9,
    )
    arc([q, q - 0.031 * s * X + 0.079 * Z], lambda t: 0.034 * (1 - t), w, iron, 11, 9)
    arc([q, q + 0.045 * s * X - 0.079 * Z], lambda t: 0.026 * (1 - t), w, iron)
arc([o + 0.071 * Z, o - 0.097 * Z], lambda t: 0.037 * (1 - t), w, iron)
# A tiny ship at night with plank strakes, six luminous ports, stays and a filled sail.
w = group("Fallow")


def hull(t, v):
    a = tau * v
    return cabin + V(
        (
            (0.104 + 0.065 * t) * sin(a),
            (0.038 + 0.033 * t) * cos(a),
            0.091 * t + 0.024 * t * sin(a) ** 4,
        )
    )


grid(8, 47, lambda t, v: (hull(t, v), w, (t, v)), wood)
oval(cabin + 0.097 * Z, 0.161 * X, 0.068 * Y, 0.017 * Z, wood, w)
for j in range(5):
    tube(lambda t: hull(j / 4, t), 0.003, w, copper if j == 4 else iron, 44)
for s in sides:
    for j in range(3):
        c = cabin + V((-0.073 + 0.023 * j, s * 0.05, 0.134))
        oval(c, 0.009 * X, 0.006 * Y, 0.014 * Z, rime, w)
        arc([c - 0.011 * X - 0.034 * Z, c - 0.011 * X + 0.034 * Z], 0.0034, w, wood)
p = cabin - 0.055 * X + 0.132 * Z
oval(p, 0.059 * X, 0.052 * Y, 0.037 * Z, wood, w)
oval(p + 0.031 * Z, 0.069 * X, 0.061 * Y, 0.011 * Z, iron, w)
w = group("Sail")
p = cabin + 0.034 * X + 0.089 * Z
arc([p, p + 0.222 * Z], 0.008, w, leather)
for s in sides:
    q = p + 0.212 * Z
    arc([q, cabin + s * 0.156 * X + 0.108 * Z], 0.0021, w, hemp)
    arc([q - 0.096 * X - 0.012 * Z, q + 0.096 * X - 0.012 * Z], 0.0047, w, wood)


def sail(t, v):
    return p + V(
        (
            (v - 0.5) * (0.185 - 0.031 * t),
            -0.071 * sin(pi * t) - 0.008 * sin(26 * v),
            0.071 + 0.129 * t + 0.014 * sin(v * pi) * (1 - t),
        )
    )


grid(21, 29, lambda t, v: (sail(t, v), w, uv(866 + 42 * v, 421 + 39 * t)), panel)
for j in range(4):
    tube(lambda t: sail(t, j / 3), 0.002, w, linen, 14)
mesh.finish("The sleepers of the Fallow")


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
        + -0.439 * gather
        + 0.433 * cast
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
            -0.065
            + 0.071 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.635 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.329 * examine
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
    key(
        "Fallow",
        Q(
            Y,
            0.063 * breath
            - 0.207 * step
            - 0.139 * gather
            + 0.167 * cast
            - 0.274 * hit
            + 0.163 * examine,
        ),
    )
    key(
        "Sail",
        Q(
            Z,
            0.211 * sin(2 * p)
            + 0.331 * step
            + 0.271 * gather
            - 0.434 * cast
            + 0.261 * hit
            - 0.227 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            "Pennant" if s == 1 else "Stream",
            Q(
                Y,
                0.131 * cos(phase)
                + 0.271 * step
                - 0.254 * gather
                - 0.269 * cast
                + 0.141 * hit
                - 0.239 * exchange
                + 0.117 * bow,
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
                    -0.512
                    + 0.031 * sin(phase)
                    - 0.116 * gather
                    + 0.117 * cast
                    - 0.118 * hit
                    - 0.113 * examine,
                    -0.261
                    + 0.171 * step * cos(p)
                    + 0.336 * gather
                    - 0.779 * cast
                    - 0.119 * hit
                    - 0.211 * examine,
                    1.057
                    + 0.021 * breath
                    + 0.043 * step
                    + 0.193 * gather
                    + 0.261 * cast
                    + 0.141 * hit
                    + 0.107 * examine
                    + 0.109 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.094
                + 0.137 * sin(p)
                - 0.347 * gather
                + 0.173 * cast
                + 0.19 * hit
                - 0.166 * examine,
            )
            key(
                "Hawse",
                rotation.inverted()
                @ Q(Y, 0.067 * sin(phase) + 0.121 * gather - 0.071 * cast)
                @ Q(
                    X,
                    0.123 * sin(phase)
                    + 0.204 * step * cos(p)
                    + 0.716 * gather
                    - 0.164 * focus
                    - 1.769 * cast
                    + 0.281 * settle
                    + 0.169 * hit
                    - 0.143 * exchange
                    - 0.113 * bow,
                ),
            )
            key(
                "Anchor",
                Q(
                    X,
                    0.083 * cos(phase)
                    + 0.237 * step * sin(p)
                    - 0.413 * gather
                    + 0.463 * focus
                    + 0.117 * cast
                    - 0.512 * settle
                    + 0.316 * hit
                    - 0.221 * exchange
                    + 0.176 * bow,
                )
                @ Q(
                    Z,
                    0.143 * breath
                    - 0.421 * gather
                    + 0.219 * cast
                    + 0.243 * hit
                    - 0.127 * exchange,
                ),
            )
        else:
            target = V(
                (
                    0.553
                    + 0.039 * sin(phase)
                    + 0.117 * gather
                    + 0.129 * cast
                    - 0.133 * hit
                    - 0.381 * examine
                    - 0.154 * bow,
                    -0.361
                    + 0.091 * step * cos(p)
                    - 0.116 * gather
                    + 0.329 * cast
                    - 0.174 * hit
                    - 0.167 * examine
                    - 0.211 * bow,
                    1.221
                    + 0.041 * sin(p)
                    + 0.079 * step
                    + 0.177 * gather
                    - 0.136 * cast
                    + 0.089 * settle
                    + 0.241 * hit
                    + 0.266 * examine
                    + 0.143 * exchange
                    + 0.081 * bow,
                )
            )
            rotation = Q(
                Z,
                0.081 * sin(phase)
                - 0.113 * gather
                + 0.249 * cast
                + 0.191 * hit
                - 0.133 * examine,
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
