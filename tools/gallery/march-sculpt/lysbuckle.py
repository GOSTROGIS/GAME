"""Lys Buckle • Warden of returned clothes. Blender 4.3 -- model.glb."""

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
    "Lys Buckle", bpy.data.armatures.new("Saints of the Last Bed")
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
rng = random.Random(80344)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.981))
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
    elbow = V((s * 0.421, -0.047, 1.331))
    wrist = V((s * 0.528, -0.304, 1.573)) if s < 0 else V((0.567, -0.336, 1.559))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.099 * Y
loop = grip - 0.146 * X + 0.213 * Z
sole = arms[1][2] - 0.136 * Y + 0.089 * Z
joint("Hanger", grip, grip + 0.413 * Z, "Hand.-1")
joint("Gown", loop, loop - 0.937 * Z, "Hanger")
joint("Slipper", sole, sole + 0.117 * Z, "Hand.1")
joint("Mantle", chest + 0.091 * Y + 0.476 * Z, chest + 0.316 * Y + 0.116 * Z, "Chest")
joint("Pins", head + 0.103 * Y, head + 0.103 * Y + 0.197 * Z, "Head")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = loop + 0.131 * s * X
    joint(f"Sleeve.{s}", p, p + 0.091 * s * X - 0.353 * Z, "Gown")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/order_of_the_last_bed/lys_buckle.png"
panel = mesh.front = paint(
    "Warden of returned clothes cloth",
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


skin = finish("Soot shadow", (0.421, 0.287, 0.208))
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
mm = 0.000487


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
    (-269, 59, -88, 107),
    (-246, 93, -53, 147),
    (-211, 129, -39, 163),
    (-151, 149, -31, 174),
    (-111, 164, -21, 193),
    (-77, 174, -11, 211),
    (-45, 179, 1, 219),
    (0, 172, 9, 218),
    (61, 181, 17, 227),
    (121, 187, 23, 221),
    (171, 177, 26, 197),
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
        54 * g(x, z - 12, 23, 76)
        + 57 * g(x - 7 * side, z + 49, 31, 54)
        + 43 * g(x, z + 83, 24, 21)
        + 36 * g(x - 37, z + 91, 31, 19)
    )
    brow = (
        41 * g(x - 73, z - 47 - 0.21 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        33 * g(x - 103, z + 48, 59, 47)
        - 7 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        24 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 21 * g(x, z + 163, 36, 11)
    )
    chin = 29 * g(x, z + 226, 67, 34) - 11 * g(x, z + 191, 57, 13)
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
    p = np.full(x.shape + (3,), (0.637, 0.489, 0.389))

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
    glaze(x, z + 147 + 0.0017 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.743, 0.491, 0.349), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(41):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Unclaimed", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (14 if k > 0 else 9.7) * sin(pi * u), 3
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
    center = cornea(0.485 + 0.007 * s, 0.511)[0] + F * 0.00045
    oval(
        center,
        X * 0.0069,
        Y * 0.00196,
        Z * 0.0069,
        finish("Ink", (0.038, 0.029, 0.019), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0043, Y * 0.00114, Z * 0.0044, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 39 + 3 * s + 0.193 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00127 * (1 - u),
            H,
            whisker,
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
    lambda u: facepos(96 * u - 48, -147 - 0.0017 * (96 * u - 48) ** 2, 1.52),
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

frost = finish("White satin", (0.619, 0.481, 0.326), 0.319, 0.281)
wax = finish("Sealing wax", (0.303, 0.019, 0.011))
paper = finish("Field letter", (0.5, 0.388, 0.257))
ivory = finish("Mercy", (0.591, 0.477, 0.369))
snow = finish("Bun", (0.471, 0.401, 0.369))
oval(head + 0.057 * Z + 0.031 * Y, 0.096 * X, 0.101 * Y, 0.096 * Z, snow, H)
oval(head + 0.091 * Z + 0.136 * Y, 0.136 * X, 0.104 * Y, 0.131 * Z, snow, H)
for s in sides:
    for i in range(51):
        a = i / 51
        p = head + V(
            (0.009 * s, -0.089 + 0.079 * a, 0.089 + 0.049 * a + 0.009 * sin(18 * a))
        )
        q = head + V(
            ((0.094 + 0.006 * sin(9 * i)) * s, -0.023 + 0.019 * a, 0.023 + 0.081 * a)
        )
        arc(
            [
                p,
                p.lerp(q, 0.5) + (0.037 + 0.013 * a) * Z,
                q,
                head + 0.097 * s * X + 0.081 * Y,
                head + 0.141 * Y + 0.081 * Z,
            ],
            lambda t: 0.0039 * (1 - 0.53 * t),
            H,
            ivory if i % 4 == 1 else grey if i % 4 == 0 else snow,
            23,
            5,
        )
for i in range(21):
    p = head + V((0, 0.119, 0.087))
    ring(
        p + 0.011 * sin(3 * i) * Y,
        0.127 * X + 0.021 * cos(i) * Y,
        0.131 * Z - 0.016 * cos(i) * Y,
        0.005,
        H,
        ivory if i % 4 else snow,
    )
w = group("Pins")
for i in range(19):
    a = tau * i / 19
    p = head + 0.093 * Y + 0.081 * Z
    d = cos(a) * X + sin(a) * Z
    arc([p + 0.091 * d, p + 0.207 * d], 0.0027, w, copper)
    bead(p + 0.207 * d, 0.011, w, pearl)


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


for s in sides:
    for i in range(23):
        q = head + V((s * rand(0.003, 0.069), -0.074, rand(0.081, 0.113)))
        tube(
            lambda t: q
            + V(
                (
                    s * 0.049 * t + 0.009 * sin(i + t * 11),
                    -0.039 * sin(pi * t) + 0.093 * t,
                    0.061 * sin(4 * t),
                )
            ),
            lambda t: 0.00197 * (1 - t),
            H,
            ivory if i % 2 else snow,
            13,
            4,
        )
    for i in range(9):
        tube(
            lambda t: head
            + V(
                (
                    s * 0.089 + s * 0.013 * sin(13 * t + i),
                    -0.024 + 0.012 * cos(11 * t + i),
                    0.086 - 0.169 * t,
                )
            ),
            lambda t: 0.0016 * (1 - t),
            H,
            snow,
            21,
            4,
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
        uv(512 + 23 * sin(v * tau), 469 - 113 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.307 * t - 0.343)),
        torso,
        (t, v),
    ),
    skin,
)


def skirt(t, v):
    a = tau * v
    r = 0.241 + 0.309 * t * t + 0.013 * sin(a * 23 + t * 4)
    return root + V(
        (r * sin(a), -0.88 * r * cos(a), 0.134 - 0.949 * t + 0.033 * t * cos(13 * a))
    )


def swt(t, v):
    return mix("Root", "Hem" if cos(tau * v) > 0.53 else "Wrap", ease(t / 0.617))


grid(
    39,
    171,
    lambda t, v: (
        skirt(t, v),
        swt(t, v),
        uv(521 + 31 * sin(7 * v * tau), 875 + 366 * t),
    ),
    panel,
)
for i in range(15):
    p = (
        jerkin(0.27 + 0.081 * i, 0, 0.039)
        if i < 9
        else skirt(0.23 + 0.109 * (i - 9), 0) - 0.029 * Y
    )
    w = torso if i < 9 else group("Hem")
    ring(p, 0.029 * X, 0.021 * Z, 0.004, w, copper)
    arc([p - 0.029 * X, p], 0.003, w, brass)
for i in range(3):
    tube(lambda t: jerkin(0.163 + 0.024 * i, tau * t, 0.021), 0.016, waist, wood, 49)
w = group("Mantle")


def cape(t, v):
    a = tau * v
    r = 0.117 + 0.269 * t + 0.024 * sin(11 * a + t * 4) * t
    return head + V(
        (
            r * sin(a),
            0.013 - 0.84 * r * cos(a),
            -0.181 - 0.223 * t + 0.033 * t * sin(6 * a + t),
        )
    )


grid(
    26,
    119,
    lambda t, v: (cape(t, v), w, uv(461 + 31 * cos(v * tau), 314 + 54 * t)),
    panel,
)
tube(lambda t: cape(1, t), 0.006, w, ivory, 119)
for i in range(3):
    ring(head - (0.143 + 0.027 * i) * Z, 0.089 * X, 0.094 * Y, 0.019, torso, tar, 37)
for s in sides:
    w = group(f"Tail.{s}")
    for j in range(3):
        a = (0.611 + 0.387 * j) * s
        d = V((sin(a), -cos(a), 0))
        p = root + d * 0.274 + 0.073 * Z
        for i in range(3):
            q = p - 0.227 * (i + 1) * Z + d * (0.073 + 0.053 * i)
            arc([p, q], 0.004, w, copper)
            ring(q, 0.024 * X, 0.033 * Z, 0.004, w, brass)
            c = q - 0.063 * Z
            m = [leather, wood, tar, whisker][(i + j) % 4]
            oval(c, X * 0.037, Y * 0.051, Z * 0.079, m, w)
            oval(c - 0.051 * Z + d * 0.061, X * 0.046, Y * 0.041, Z * 0.057, m, w)
            ring(c + 0.057 * Z, X * 0.029, Y * 0.041, 0.006, w, copper)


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
        lambda u, v: uv(511 + 31 * sin(v * tau), 991 + 186 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(515 + 21 * sin(v * tau), 1344 + 89 * u)),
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
            372 + 18 * sin(tau * v),
            433 + 56 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (491, 457))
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
        arc([h, sole - 0.064 * Z], 0.037, w, skin)
        for i in range(4):
            p = sole + (0.024 * i - 0.041) * X
            arc(
                [
                    p - 0.049 * Z + 0.041 * Y,
                    p - 0.067 * Z - 0.061 * Y,
                    p - 0.037 * Z - 0.077 * Y,
                ],
                0.013,
                w,
                skin,
            )
        arc(
            [h - 0.03 * X, sole - 0.081 * X - 0.047 * Z, sole - 0.107 * X - 0.027 * Z],
            0.016,
            w,
            skin,
        )
    for i in range(3):
        tube(lambda t: sleeve(0.823 + 0.053 * i, t), 0.012, group(lower), tar, 28)

slipper(sole, group("Slipper"), True)
w = group("Hanger")
arc([grip - 1.241 * Z, grip + 0.199 * Z], 0.017, w, copper)
for z in [0.159, -0.517, -1.139, -1.217]:
    oval(grip + z * Z, 0.029 * X, 0.029 * Y, 0.041 * Z, copper, w)
ring(grip - 1.239 * Z, 0.04 * X, 0.04 * Y, 0.007, w, brass)
for i in range(2):
    ring(loop + (0.161 + 0.061 * i) * Z, 0.033 * X, 0.043 * Z, 0.006, w, copper)
arc(
    [
        loop + 0.173 * X,
        loop + 0.17 * X + 0.024 * Z,
        loop + 0.131 * Z,
        loop - 0.17 * X + 0.023 * Z,
        loop - 0.174 * X,
        loop + 0.173 * X,
    ],
    0.006,
    w,
    copper,
    43,
)
w = group("Gown")


def robe(t, v):
    a = v * tau
    r = 0.137 + 0.041 * t + 0.017 * sin(11 * a + t * 4)
    return loop + V(
        (
            r * sin(a),
            0.117 * t - 0.037 - 0.073 * cos(a) + 0.017 * cos(17 * a + t * 7),
            -0.059 - 0.901 * t + 0.051 * cos(a * 2) + 0.037 * sin(5 * a) * t,
        )
    )


grid(
    37,
    117,
    lambda t, v: (robe(t, v), w, uv(191 + 41 * sin(v * 7 * tau), 243 + 571 * t)),
    panel,
)
for i in range(5):
    tube(lambda t: robe(0.791 + 0.041 * i, t), 0.003, w, ivory, 97)
for s in sides:
    arc([loop + 0.127 * s * X, loop + 0.109 * s * X - 0.091 * Z], 0.014, w, ivory)
    w2 = group(f"Sleeve.{s}")

    def arm(t, v):
        a = v * tau
        r = 0.047 + 0.044 * t + 0.011 * sin(7 * a)
        return loop + V(
            (
                s * (0.121 + 0.071 * t) + r * sin(a),
                -0.041 + r * cos(a),
                -0.041 - 0.336 * t + 0.049 * t * cos(a),
            )
        )

    grid(
        14,
        51,
        lambda t, v: (arm(t, v), w2, uv(231 + 17 * sin(7 * v * tau), 263 + 219 * t)),
        panel,
    )
mesh.finish("Each missing its mate")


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
        + -0.327 * gather
        + 0.393 * cast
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
            0.301
            + 0.039 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.611 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.174
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.176 * examine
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
    key("Hanger", Q())
    key(
        "Slipper",
        Q(
            Y,
            -0.171
            + 0.049 * breath
            + 0.076 * step
            + 0.167 * gather
            - 0.137 * cast
            + 0.131 * hit
            - 0.111 * exchange,
        ),
    )
    key(
        "Gown",
        Q(
            X,
            0.117 * breath
            + 0.211 * step * cos(p)
            - 0.217 * gather
            - 0.417 * cast
            + 0.171 * hit
            - 0.177 * exchange,
        ),
    )
    key(
        "Mantle",
        Q(
            X,
            0.021 * breath
            + 0.051 * step
            + 0.027 * gather
            + 0.077 * cast
            + 0.039 * hit
            + 0.081 * exchange,
        ),
    )
    key(
        "Pins",
        Q(
            Y,
            0.021 * sin(p)
            + 0.041 * step
            + 0.037 * gather
            - 0.061 * cast
            + 0.086 * hit
            - 0.027 * exchange,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Sleeve.{s}",
            Q(
                Y,
                -s
                * (
                    0.129
                    + 0.069 * cos(phase)
                    + 0.141 * step
                    + 0.111 * gather
                    + 0.861 * cast
                    + 0.431 * hit
                    + 0.317 * exchange
                ),
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.023
                    + 0.036 * sin(phase)
                    + 0.113 * step
                    + 0.137 * cast
                    + 0.096 * hit
                    + 0.106 * bow
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.538
                    + 0.017 * sin(phase)
                    - 0.166 * gather
                    + 0.227 * cast
                    - 0.101 * hit
                    + 0.106 * examine,
                    -0.386
                    + 0.109 * step * cos(p)
                    + 0.156 * gather
                    - 0.737 * cast
                    - 0.136 * hit
                    - 0.173 * examine,
                    1.595
                    + 0.021 * sin(phase)
                    + 0.059 * step
                    + 0.191 * gather
                    - 0.101 * cast
                    - 0.079 * hit
                    + 0.096 * examine
                    - 0.016 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.056
                + 0.061 * sin(phase)
                - 0.221 * gather
                + 0.137 * cast
                + 0.131 * hit
                + 0.031 * examine,
            ) @ Q(
                X,
                0.061
                + 0.063 * breath
                + 0.091 * step
                - 0.417 * gather
                + 1.409 * cast
                + 0.241 * hit
                + 0.078 * examine
                + 0.141 * bow,
            )
        else:
            target = V(
                (
                    0.583
                    + 0.033 * sin(phase)
                    - 0.141 * gather
                    + 0.137 * cast
                    - 0.19 * hit
                    - 0.463 * examine
                    - 0.187 * bow,
                    -0.316
                    + 0.116 * step * cos(p)
                    - 0.217 * gather
                    + 0.256 * cast
                    - 0.139 * hit
                    - 0.337 * examine
                    - 0.216 * bow,
                    1.561
                    + 0.031 * sin(p)
                    + 0.071 * step
                    + 0.071 * gather
                    - 0.163 * cast
                    + 0.093 * settle
                    + 0.116 * hit
                    + 0.039 * examine
                    + 0.066 * exchange
                    - 0.157 * bow,
                )
            )
            rotation = Q(
                Z,
                0.097 * sin(phase)
                - 0.113 * gather
                + 0.161 * cast
                + 0.131 * hit
                - 0.179 * examine,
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
