"""Trema Vail • Pilot of the mud channel. Blender 4.3 -- model.glb."""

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
    "Trema Vail", bpy.data.armatures.new("Drowned Pilots")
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
rng = random.Random(92123)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.913))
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
    elbow = V((s * 0.448, -0.076, 1.379))
    wrist = V((s * 0.557, -0.361, 1.638)) if s < 0 else V((0.597, -0.273, 1.491))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.089 * Y
hoop = arms[1][2] - 0.089 * Y
cabin = hoop - 0.469 * Z
joint("Pole", grip, grip + 0.279 * Z, "Hand.-1")
joint("Grip", hoop, hoop - 0.137 * Z, "Hand.1")
joint("Lantern", hoop - 0.137 * Z, cabin, "Grip")
joint("Ship", cabin, cabin + 0.166 * Z, "Lantern")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = V((s * 0.149, -0.166, 1.736))
    joint(f"Veil.{s}", p, p - 0.416 * Z, "Chest")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/drowned_pilots/trema_vail.png"
panel = mesh.front = paint(
    "Pilot of the mud channel cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.159, 0.113, 0.099))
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
    (-269, 68, -78, 113),
    (-246, 104, -56, 151),
    (-211, 151, -31, 162),
    (-151, 153, -19, 170),
    (-111, 149, -17, 183),
    (-77, 166, -11, 214),
    (-45, 179, 1, 223),
    (0, 172, 7, 218),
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
        41 * g(x, z - 6, 21, 89)
        + 49 * g(x - 5 * side, z + 49, 23, 57)
        + 47 * g(x, z + 76, 26, 19)
        + 43 * g(x - 31, z + 91, 17, 13)
    )
    brow = (
        61 * g(x - 73, z - 49 + 0.29 * (x - 65) + 12 * side, 62, 26)
        - 47 * g(x - 77, z, 49, 31)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        51 * g(x - 111, z + 48, 46, 35)
        - 27 * g(x - 111, z + 131, 39, 47)
        + 4 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        37 * g(x, z + 143, 64, 37)
        + 9 * g(x - 16, z + 131, 17, 11)
        + 13 * g(x, z + 163, 31, 9)
    )
    chin = (
        37 * g(x, z + 218, 62, 26)
        + 16 * g(x, z + 249, 71, 21)
        - 23 * g(x, z + 191, 57, 13)
    )
    return -(nose + brow + cheek + lips + chin) - 6 * side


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
    p = np.full(x.shape + (3,), (0.373, 0.317, 0.286))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.289, 0.166, 0.139), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.079, 0.049, 0.044), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.084, 0.036, 0.022), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.341, 0.226, 0.183), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.099, 0.047, 0.032), 1)
    glaze(x, z + 164, 42, 12, (0.247, 0.141, 0.149), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.339, 0.241, 0.211), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(147):
        a, b = rand(-157, 157), rand(-113, -26)
        r = rand(0.87, 3.37)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Channel salt", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (24 if k > 0 else 14) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.031, 0.011, 0.008)), s > 0)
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
    center = cornea(0.485 + 0.007 * s, 0.603)[0] + F * 0.00045
    oval(
        center,
        X * 0.008,
        Y * 0.00196,
        Z * 0.008,
        finish("Red wake", (0.942, 0.041, 0.009), 0.09, 0.211, 3.731),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0029, Y * 0.00114, Z * 0.0036, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 47 - 5 * s - 0.201 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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
        v = facepos(s * (31 + 92 * u), -4 + 4 * u + 17 * sin(pi * u), 2)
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
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (46 + 9 * j + 38 * t),
                -19 - 9 * j - 56 * t + 3 * sin(18 * t + j),
                1.021,
            ),
            lambda t: 0.00061 * (1 - t),
            H,
            fold,
            21,
            5,
        )

iron = finish("Mooring iron", (0.057, 0.039, 0.027), 0.527, 0.436)
rime = finish("Fog beacon", (0.137, 0.616, 0.811), 0.071, 0.326, 1.719)
hemp = finish("Hemp cord", (0.249, 0.193, 0.131))
canvas = finish("Channel canvas", (0.091, 0.062, 0.046))
oval(head + 0.039 * Y, 0.091 * X, 0.094 * Y, 0.139 * Z, hair, H)


def hood(t, v):
    a = tau * v
    z = cos(a)
    f = 0.01 * sin(a * 13 + 3 * t)
    x = (0.143 + 0.047 * t - 0.041 * z + f) * sin(a)
    y = 0.2 - 0.414 * t + 0.087 * max(0, -z) * t
    return head + V(
        (
            x,
            y,
            z * (0.132 + 0.087 * t - 0.027 * z + f)
            - 0.057
            + 0.031 * t
            + 0.011 * cos(t * 19),
        )
    )


grid(
    29,
    107,
    lambda t, v: (hood(t, v), H, uv(343 + 22 * sin(v * tau), 121 + 71 * t)),
    panel,
)
tube(lambda v: hood(1, v), 0.009, H, hemp, 116)
for i in range(89):
    p = hood(1, i / 89)
    arc(
        [p, p + rand(-0.027, 0.027) * X - 0.01 * Y - rand(0.006, 0.041) * Z],
        0.0014,
        H,
        straw,
        5,
        4,
    )
for i in range(10):
    tube(lambda t: hood(t, i / 10), 0.003, H, canvas, 39)
for s in sides:
    for i in range(32):
        u = rand(-0.066, 0.073)
        r = rand(0.002, 0.006)
        n = rand(0.187, 0.381)
        tube(
            lambda t: head
            + V(
                (
                    s * (0.081 + 0.007 * sin(11 * t + i) + 0.014 * t),
                    u - 0.057 * t,
                    0.021 - n * t,
                )
            ),
            lambda t: r * (1 - t**3),
            H,
            hair if i % 5 else grey,
            16,
            5,
        )


# Close the rear of the hood with gathered canvas.
def crown(t, v):
    edge = hood(0, v)
    peak = head + V((0, 0.263, -0.051))
    return peak.lerp(edge, t) + Y * (
        0.026 * sin(pi * t) + 0.003 * cos(13 * tau * v) * t * (1 - t)
    )


grid(
    13,
    107,
    lambda t, v: (crown(t, v), H, uv(343 + t * 22 * sin(v * tau), 121 + 41 * (1 - t))),
    panel,
)
for j in range(10):
    tube(lambda t: crown(t, j / 10), 0.003, H, canvas, 17)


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
        uv(482 + 21 * sin(v * tau), 611 - 221 * u),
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


for i in range(4):

    def cape(t, v):
        a = tau * v
        r = 0.149 + 0.054 * i + 0.087 * t + 0.021 * sin(19 * a + 3 * t)
        return V(
            (
                r * sin(a),
                -0.746 * r * cos(a) - 0.031,
                1.801
                - 0.049 * i
                - 0.123 * t
                + 0.031 * t * sin(5 * a)
                + 0.019 * t * cos(37 * a),
            )
        )

    grid(
        13,
        127,
        lambda t, v: (
            cape(t, v),
            torso,
            uv(441 + 61 * sin(v * tau), 231 + 22 * i + 41 * t),
        ),
        panel,
    )
    if i == 0:
        tube(lambda t: cape(0, t), 0.006, torso, hemp, 157)
    tube(lambda t: cape(1, t), 0.004, torso, hemp, 157)
    for j in range(23):
        p = cape(1, rand(0, 1))
        arc([p, p - rand(0.017, 0.081) * Z], 0.0017, torso, hemp, 7, 4)
for s in sides:
    w = group(f"Veil.{s}")
    p = V((s * 0.149, -0.166, 1.736))
    for i in range(3):
        tube(
            lambda t: p
            + V(
                (
                    0.007 * cos(64 * t + i * tau / 3),
                    0.007 * sin(64 * t + i * tau / 3) - 0.139 * sin(1.627 * t),
                    -0.392 * t,
                )
            ),
            0.008,
            w,
            hemp,
            91,
            5,
        )
    q = p - 0.392 * Z - 0.139 * Y
    for j in range(3):
        ring(q - 0.011 * j * Z, 0.024 * X, 0.023 * Y, 0.008, w, wood, 21)
    for j in range(11):
        arc(
            [q, q + rand(-0.033, 0.033) * X - 0.127 * Z],
            lambda t: 0.006 - 0.004 * t,
            w,
            hemp,
            7,
            4,
        )
for j in range(3):
    tube(lambda v: jerkin(0.11 + 0.041 * j, v * tau, 0.043), 0.019, waist, tar, 61)
for i in range(8):
    p = root + V((0.049 * i - 0.121, -0.284 + 0.002 * i * i, 0.035 - 0.013 * i))
    ring(p, 0.024 * X, 0.029 * Z, 0.006, waist, copper, 16)
    arc([p - 0.021 * Z, p - 0.137 * Z, p - 0.137 * Z + 0.016 * X], 0.007, waist, iron)
    if i > 4:
        q = p - 0.19 * Z
        oval(q, 0.034 * X, 0.036 * Y, 0.059 * Z, iron, waist)
        for j in [-1, 1]:
            ring(q + j * 0.031 * Z, 0.031 * X, 0.033 * Y, 0.006, waist, brass, 14)
for s in sides:

    def tunic(t, v):
        a = s * (pi * v + 0.199 * t**2 * (1 - v))
        fold = 0.016 * sin(a * 17 + 2 * t)
        return root + V(
            (
                (0.217 + 0.239 * t + fold) * sin(a),
                -(0.219 + 0.18 * t + fold) * cos(a),
                0.111 - 0.918 * t + 0.047 * t * sin(a * 11) + 0.247 * t * (1 - v) ** 6,
            )
        )

    def wt(t, v):
        return mix(
            "Root",
            "Hem" if v < 0.327 else f"Tail.{s}" if v < 0.619 else "Wrap",
            ease(t * 1.511),
        )

    grid(
        28,
        91,
        lambda t, v: (tunic(t, v), wt(t, v), uv(454 + 36 * sin(pi * v), 706 + 447 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: tunic(t, 0), 0.007, lambda t: wt(t, 0), wood, 49)
    for i in range(41):
        v = i / 41
        q = tunic(1, v)
        arc([q, q - rand(0.021, 0.07) * Z], 0.004, wt(1, v), canvas, 7)
    for j in range(5):

        def kerchief(t, v):
            a = (0.919 + 1.617 * v + 0.093 * sin(12 * v)) * s
            r = 0.226 + 0.063 * t + 0.032 * j + 0.019 * sin(34 * v)
            return root + V(
                (
                    r * sin(a),
                    -0.859 * r * cos(a),
                    0.387
                    - 0.144 * j
                    - 0.226 * t
                    + 0.036 * sin(a * 17)
                    + 0.152 * (1 - v),
                )
            )

        w = group(f"Tail.{s}")
        grid(
            13,
            71,
            lambda t, v: (
                kerchief(t, v),
                w,
                uv(261 + 13 * sin(6 * v), 351 + 44 * j + 69 * t),
            ),
            panel,
            s < 0,
        )
        tube(lambda v: kerchief(1, v), 0.003, w, hemp, 61)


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
    if s < 0:
        arc([a, k], lambda t: 0.107 - 0.039 * t, group(f"Thigh.{s}"), tar, 16)
        w = group(f"Shin.{s}")
        arc(
            [k, h],
            lambda t: 0.041 + 0.024 * sin(pi * min(1, t * 1.13 + 0.213)),
            w,
            skin,
            23,
            15,
        )
        for i in range(6):
            ring(k.lerp(h, 0.218 + 0.039 * i), 0.064 * X, 0.071 * Y, 0.008, w, wood, 19)
        oval(h - 0.041 * Z, 0.044 * X, 0.052 * Y, 0.0697 * Z, skin, shoe, 18, 12)
        oval(h - 0.066 * Z - 0.067 * Y, 0.046 * X, 0.105 * Y, 0.041 * Z, skin, shoe)
        for i in range(5):
            p = h + (0.04 - 0.02 * i) * X - 0.136 * Y - 0.08 * Z
            q = p - (0.061 - 0.007 * i) * Y - 0.013 * Z
            arc([p, q], 0.013 - 0.001 * i, shoe, skin)
            oval(q + 0.009 * Z, 0.007 * X, 0.009 * Y, 0.003 * Z, sclera, shoe)

    else:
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
            lambda u, v: (
                boot(u, v),
                shoe,
                uv(529 + 32 * sin(v * tau), 1228 + 137 * u),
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
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.093, 0.091, 0.085, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            212 + 11 * sin(tau * v),
            411 + 66 * u,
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
        arc([h, hoop], 0.043, w, skin)
        for i in range(4):
            p = hoop + (0.023 * i - 0.034) * X
            arc([p + 0.043 * Z, p - 0.039 * Y, p - 0.041 * Z], 0.014, w, skin)
        arc(
            [h - 0.031 * X, hoop - 0.056 * X, hoop - 0.017 * X - 0.049 * Y],
            0.017,
            w,
            skin,
        )
    for i in range(4):
        tube(lambda t: sleeve(0.716 + 0.047 * i, t), 0.015, group(lower), canvas, 24)

w = group("Pole")
arc([grip - 1.271 * Z, grip + 0.469 * Z], 0.033, w, wood, 31, 12)
for j in range(11):
    p = grip + (0.439 - 0.167 * j) * Z
    arc([p, p - 0.071 * Z], 0.036, w, linen if j % 2 else leather)
    for s in [0, 1]:
        ring(p - 0.071 * s * Z, 0.037 * X, 0.037 * Y, 0.006, w, iron)
    for i in range(7):
        arc(
            [p - 0.037 * Y - 0.011 * i * Z, p + 0.016 * X - 0.037 * Y - 0.011 * i * Z],
            0.0021,
            w,
            tar,
        )
w = group("Grip")
ring(hoop - 0.068 * Z, 0.071 * X, 0.068 * Z, 0.009, w, iron)
w = group("Lantern")
for z in [-0.013, 0.231]:
    p = cabin + z * Z
    oval(p, 0.126 * X, 0.131 * Y, 0.029 * Z, iron, w, 27, 9)
    ring(p, 0.127 * X, 0.129 * Y, 0.006, w, brass, 33)
    for i in range(14):
        d = V((sin(i * tau / 14), cos(i * tau / 14), 0))
        bead(p + 0.126 * d, 0.008, w, copper)
for i in range(8):
    d = V((sin((i + 0.5) * tau / 8), cos((i + 0.5) * tau / 8), 0))
    p = cabin + 0.117 * d
    arc([p, p + 0.233 * Z], 0.006, w, iron)
arc(
    [cabin + 0.338 * Z, cabin + 0.241 * Z], lambda t: 0.019 + 0.094 * t, w, iron, 19, 22
)
ring(cabin + 0.291 * Z, 0.073 * X, 0.073 * Y, 0.007, w, copper, 31)
for j in range(5):
    ring(
        cabin + (0.027 + 0.006 * j) * Z,
        (0.11 - 0.009 * j) * X,
        (0.11 - 0.009 * j) * Y,
        0.003,
        w,
        rime,
        36,
    )
w = group("Ship")
o = cabin + 0.041 * Z
oval(o + 0.026 * Z, 0.101 * X, 0.043 * Y, 0.029 * Z, wood, w, 24)
for i in range(2):
    q = o + 0.033 * (2 * i - 1) * X + 0.056 * Z
    arc([q - 0.011 * Z, q + 0.109 * Z], 0.004, w, wood)
    grid(
        11,
        13,
        lambda t, v: (
            q + V(((v - 0.5) * 0.059, -0.023 * sin(t * pi), 0.009 + 0.079 * t)),
            w,
            (t, v),
        ),
        rime,
    )
    for s in sides:
        arc([q + 0.107 * Z, o + 0.089 * s * X + 0.027 * Z], 0.0017, w, hemp)
for j in range(7):
    p = o + (0.021 * j - 0.063) * X + 0.031 * Z
    for s in sides:
        bead(p + 0.041 * s * Y, 0.0039, w, rime)
mesh.finish("Cold keel")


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
        + -0.411 * gather
        + 0.363 * cast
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
            -0.013
            + 0.063 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            + 0.417 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.241 * examine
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
    key("Grip", Q())
    key(
        "Lantern",
        Q(
            Y,
            0.041 * breath
            + 0.139 * step
            - 0.137 * gather
            - 0.241 * cast
            + 0.133 * hit
            - 0.081 * examine,
        )
        @ Q(
            X,
            0.051 * breath
            + 0.134 * step * cos(p)
            - 0.167 * gather
            + 0.244 * cast
            + 0.071 * hit
            - 0.17 * exchange,
        ),
    )
    key(
        "Ship",
        Q(
            Z,
            0.481 * breath
            + 0.241 * step
            - 1.216 * gather
            + 1.523 * cast
            + 0.816 * hit
            - 2.127 * examine,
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
                    + 0.041 * sin(phase)
                    + 0.119 * step
                    + 0.149 * cast
                    + 0.093 * hit
                    + 0.123 * bow
                ),
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                Y,
                -s
                * (
                    0.041 * sin(phase)
                    + 0.149 * step
                    + 0.089 * gather
                    + 0.257 * cast
                    + 0.123 * hit
                    + 0.137 * exchange
                ),
            )
            @ Q(
                X,
                -0.057 * breath
                - 0.121 * step
                - 0.231 * cast
                - 0.261 * hit
                - 0.127 * examine,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.569
                    + 0.021 * sin(phase)
                    - 0.114 * gather
                    + 0.169 * cast
                    - 0.113 * hit
                    + 0.131 * examine,
                    -0.389
                    + 0.091 * step * cos(p)
                    + 0.304 * gather
                    - 0.823 * cast
                    - 0.121 * hit
                    - 0.094 * examine,
                    1.662
                    + 0.029 * sin(phase)
                    + 0.081 * step
                    + 0.176 * gather
                    - 0.181 * cast
                    - 0.084 * hit
                    + 0.071 * examine
                    - 0.047 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.029
                + 0.046 * sin(phase)
                - 0.237 * gather
                + 0.114 * cast
                + 0.178 * hit
                + 0.017 * examine,
            ) @ Q(
                X,
                0.029
                + 0.046 * breath
                + 0.063 * step
                - 0.671 * gather
                + 1.583 * cast
                + 0.266 * hit
                + 0.051 * examine
                + 0.127 * bow,
            )
        else:
            target = V(
                (
                    0.671
                    + 0.019 * sin(phase)
                    - 0.099 * gather
                    + 0.116 * cast
                    - 0.139 * hit
                    - 0.391 * examine,
                    -0.317
                    - 0.117 * step * cos(p)
                    - 0.147 * gather
                    + 0.321 * cast
                    - 0.119 * hit
                    - 0.347 * examine
                    - 0.116 * bow,
                    1.521
                    + 0.041 * sin(p)
                    + 0.051 * step
                    + 0.167 * gather
                    - 0.157 * cast
                    + 0.097 * settle
                    + 0.146 * hit
                    + 0.376 * examine
                    + 0.079 * exchange
                    - 0.143 * bow,
                )
            )
            rotation = Q(
                Z,
                0.053 * sin(phase)
                - 0.139 * gather
                + 0.139 * cast
                + 0.115 * hit
                - 0.217 * examine,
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
