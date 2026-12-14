"""Kiva Meade • Choir usher. Blender 4.3 -- model.glb."""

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
    "Kiva Meade", bpy.data.armatures.new("Lock Brethren")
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
rng = random.Random(72164)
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
    elbow = V((s * 0.348, 0.01, 1.312))
    wrist = V((s * 0.431, -0.366, 1.375)) if s < 0 else V((0.441, -0.26, 1.058))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
pipe = arms[-1][2] - 0.083 * Y
palm = arms[1][2] - 0.059 * Y
top = head + 0.083 * Z
joint("Pipe", pipe, pipe + 0.517 * Z, "Hand.-1")
keys = pipe + 0.329 * Z + 0.081 * X
joint("Keys", keys, keys - 0.179 * Z, "Pipe")
joint("Gate", top, top + 0.117 * Z, "Head")
joint("Veil", top + 0.041 * Y, top + 0.419 * Y + 0.391 * X, "Gate")
joint("Plums", V((0.129, -0.181, 1.265)), V((0.193, -0.199, 0.971)), "Root")
fingers = []
for j in range(5):
    p = palm + (0.029 * j - 0.057) * X - (0.066 if j else 0.006) * Y
    d = V(((j - 2) * 0.129, -1, 0.219)) if j else V((-0.719, -0.641, 0.187))
    m = p + (0.083 if j == 2 else 0.071) * d
    fingers.append((p, d, m))
    joint(f"Finger.{j}", p, m, "Hand.1")
    joint(f"Curl.{j}", m, m + 0.057 * d, f"Finger.{j}")
for s in sides:
    p = head + s * 0.153 * X + 0.044 * Z - 0.059 * Y
    joint(f"Pearls.{s}", p, p - 0.127 * Z, "Gate")
    p = arms[s][2]
    joint(f"Drape.{s}", p, p - 0.512 * Z, f"Forearm.{s}")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/lock_brethren/kiva_meade.png"
panel = mesh.front = paint(
    "Mulberry brocade", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.298, 0.183, 0.128))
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
    (-281, 1, -119, 0.5),
    (-269, 44, -117, 77),
    (-246, 84, -73, 119),
    (-211, 111, -46, 149),
    (-151, 135, -23, 179),
    (-111, 145, -13, 187),
    (-77, 156, -7, 193),
    (-45, 165, 1, 204),
    (0, 162, 9, 212),
    (61, 166, 17, 217),
    (121, 173, 21, 219),
    (171, 164, 22, 194),
    (218, 132, 33, 169),
    (255, 91, 34, 113),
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
        41 * g(x, z - 12, 20, 84)
        + 52 * g(x - 6 * side, z + 49, 24, 59)
        + 49 * g(x, z + 81, 26, 19)
        + 24 * g(x - 27, z + 91, 24, 17)
    )
    brow = (
        33 * g(x - 71, z - 49 + 0.33 * (x - 65) + 8 * side, 62, 24)
        - 22 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        39 * g(x - 101, z + 48, 49, 39)
        - 14 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        36 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 23 * g(x, z + 163, 36, 11)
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
    p = np.full(x.shape + (3,), (0.578, 0.423, 0.349))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.57, 0.322, 0.26), 0.71)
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
    glaze(x, z + 56, 27, 54, (0.781, 0.496, 0.379), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.669, 0.371, 0.312), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.693, 0.438, 0.339), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(117):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Choir blush", p, 0.613)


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
            s * (31 + 87 * u), -4 + 4 * u + k * (15 if k > 0 else 9.5) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.251, 0.199, 0.184)), s > 0)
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
    center = cornea(0.504 - 0.023 * s, 0.479)[0] + F * 0.00045
    oval(
        center,
        X * 0.0072,
        Y * 0.00196,
        Z * 0.0065,
        finish("Ink", (0.079, 0.141, 0.096), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0034, Y * 0.00114, Z * 0.0037, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 52 - 7 * s - 0.184 * (x - 17) + 19 * sin(pi * i / 39) + rand(-6, 4)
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
        v = facepos(s * (31 + 87 * u), -4 + 4 * u + 12 * sin(pi * u), 2)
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

mulberry = finish("Wine velvet", (0.091, 0.016, 0.038))
plum = finish("Stained fingertips", (0.169, 0.013, 0.059), 0.079, 0.309)
skinfruit = finish("Bruise", (0.056, 0.009, 0.029), 0.06, 0.281)
nail = finish("Pip", (0.341, 0.079, 0.109), 0.154, 0.217)
ivory = finish("Score", (0.519, 0.449, 0.359))
iron = finish("Iron pipe", (0.031, 0.017, 0.019), 0.519, 0.371)
patina = finish("Flood line", (0.049, 0.079, 0.063), 0.379, 0.419)
lace = finish("Tambour", (0.196, 0.147, 0.117), 0.293, 0.433)
silver = finish("Clasp", (0.374, 0.341, 0.317), 0.713, 0.366)
for s in sides:
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (83 + t * 42), -16 - 9 * j + (0.67 * j - 1) * 19 * t + 7 * t * t, 1
            ),
            lambda t: 0.00047 * sin(pi * t),
            H,
            blush,
            13,
            4,
        )
    arc(
        [
            facepos(s * x, z, 1.21)
            for x, z in [(39, -88), (55, -119), (68, -148), (72, -171)]
        ],
        0.00053,
        H,
        blush,
        13,
        4,
    )
oval(head + 0.031 * Y + 0.062 * Z, 0.099 * X, 0.103 * Y, 0.088 * Z, hair, H, 19, 12)
for s in sides:
    for i in range(44):
        a = rand(-0.486, 2.93)
        b = rand(0.096, 0.167)
        p = head + V((0.016 * s, 0.017 - 0.079 * cos(a), 0.118))
        q = head + V((s * (0.096 - 0.023 * abs(sin(a))), -0.113 * cos(a), 0.063))
        r = head + V((s * rand(0.089, 0.139), -0.101 * cos(a) + 0.023, -b))

        def curl(t):
            return path([p, q, r], t) + V(
                (
                    s * 0.011 * sin(19 * t + a),
                    0.011 * cos(18 * t + a),
                    0.012 * cos(11 * t + a),
                )
            ) * sin(t * pi)

        tube(
            curl,
            lambda t: 0.011 * (1 - t * 0.79),
            H,
            ivory if s > 0 and -0.03 < a < 0.183 else hair,
            23,
            5,
        )
    for j in range(7):
        arc(
            [
                head + V((0, -0.046, 0.127)),
                head + V((0.041 * s, -0.091, 0.091 + 0.003 * j)),
                head + V((0.061 * s, -0.087, 0.037)),
                head + V((0.098 * s, -0.093, 0.004 * j)),
            ],
            0.0031,
            H,
            ivory if s > 0 else hair,
            19,
            5,
        )
w = group("Gate")


def ridge(a, r):
    return head + V((r * sin(a), -0.072 + 0.029 * sin(a) ** 2, 0.021 + r * cos(a)))


for j in range(17):
    a = (j - 8) * 0.169
    p = ridge(a, 0.161)
    d = V((sin(a), 0, cos(a)))
    u = V((cos(a), 0, -sin(a)))
    oval(p, 0.016 * u, 0.016 * Y, 0.049 * d, patina, w)
    ring(p - 0.009 * Y, 0.016 * u, 0.05 * d, 0.0026, w, brass)
for j in range(2):
    tube(
        lambda t: ridge(-1.41 + t * 2.82, 0.114 + 0.009 * j),
        0.005,
        w,
        brass if j else copper,
        41,
    )
tube(lambda t: ridge(0, 0.103 + 0.151 * t) - 0.021 * Y, 0.009, w, brass, 12)
for s in sides:
    w = group(f"Pearls.{s}")
    for j in range(3):
        p = head + s * (0.133 + 0.017 * j) * X + 0.059 * Z - 0.047 * Y
        q = p - (0.151 + 0.043 * j) * Z
        arc([p, q], 0.002, w, copper)
        for k in range(8):
            bead(p.lerp(q, k / 7), 0.006, w, ivory if k % 2 else brass)


def veil(t, v):
    a = 0.13 + v * 2.79
    return top + V(
        (
            0.116 * cos(a) + 0.717 * t,
            0.119 * sin(a) + 0.467 * t + 0.036 * sin(17 * v + 5 * t),
            0.034 - 0.077 * v - 0.496 * t + 0.369 * t * v + 0.083 * t * sin(9 * v + t),
        )
    )


def vw(t):
    return mix("Gate", "Veil", ease(t / 0.617))


grid(
    27,
    49,
    lambda t, v: (veil(t, v), vw(t), uv(651 + 34 * sin(v * 27), 235 + t * 37)),
    panel,
)
for j in range(18):
    tube(lambda t: veil(t, j / 17), 0.004, vw, iron if j % 6 else lace, 24, 4)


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
        uv(344 + 27 * sin(v * tau), 534 - 111 * u),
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


def choir(t, v):
    a = 0.281 + (tau - 0.562) * v
    r = 0.089 + 0.125 * t + 0.011 * sin(82 * a)
    return V(
        (r * sin(a), -r * cos(a) + 0.013, 1.577 + 0.211 * t + 0.081 * t * sin(a * 0.5))
    )


grid(
    21,
    167,
    lambda t, v: (choir(t, v), torso, uv(284 + 13 * sin(v * 291), 271 + 17 * t)),
    panel,
)
for i in range(39):
    tube(lambda t: choir(t, i / 38), 0.005, torso, ivory if i % 2 else lace, 13, 4)
for j in range(5):
    for i in range(7):
        t = 0.276 + 0.107 * j
        a = (i - 3) * 0.389 + 0.133 * (j % 2)
        p = jerkin(t, a, 0.013)
        u = V((cos(a), sin(a), 0))
        d = u.cross(Z)
        oval(p, 0.011 * u, 0.011 * d, 0.021 * Z, brass, jw(t), 4, 4)
for j in range(19):
    a = j * 0.151 - 1.374
    ring(
        jerkin(0.244 + 0.089 * cos(a * 2.336 + 2.57), a, 0.02) - 0.042 * Z,
        (X * cos(a) + Y * sin(a)) * 0.023,
        Z * 0.014,
        0.0034,
        waist,
        silver,
        12,
        4,
    )
for s in sides:
    a = arms[s][0]
    w = group(f"Arm.{s}")

    def cap(t, v):
        theta = 0.221 + 2.717 * v
        return a + V(
            (
                s * (-0.063 + 0.219 * t),
                -0.133 * cos(theta),
                0.146 * sin(theta) - 0.099 * t * t,
            )
        )

    grid(
        14,
        28,
        lambda t, v: (cap(t, v), w, uv(491 + 51 * t, 336 + 19 * sin(v * 11))),
        panel,
    )
    for j in range(8):
        tube(lambda t: cap(t, j / 7), 0.004, w, brass, 15, 5)
        tube(lambda t: cap(j / 7, t), 0.004, w, brass, 21, 5)

    def tail(t, v):
        a = -0.061 + v * 3.281
        r = 0.214 + 0.241 * t + 0.043 * sin(17 * a + 2 * t) + 0.041 * t * cos(a)
        return V(
            (
                s * r * sin(a),
                -r * cos(a),
                1.173 - 0.946 * t - 0.023 * t * cos(a * 4) + 0.019 * t * sin(8 * a),
            )
        )

    w = group(f"Tail.{s}")

    def cloth(t, v):
        return tail(t, v), w, uv(324 + 65 * (v * 5 % 1), 773 + t * 563)

    grid(38, 89, cloth, panel, s < 0)
    for j in range(9):
        v = 0.121 * j
        tube(lambda t: tail(t, v), 0.004, w, copper if j % 3 else mulberry, 21, 5)
    for j in range(3):
        tube(
            lambda v: tail(0.979 + 0.008 * j, v),
            0.005,
            w,
            copper if j % 2 else iron,
            97,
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
            518 + 33 * sin(tau * v),
            406 + 51 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (536, 382))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(526, 405 if i < 0.55 else 431, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    w = group(f"Hand.{s}")
    oval(h - 0.032 * Y, 0.039 * X, 0.073 * Y, 0.031 * Z, skin, w)
    w = group(f"Drape.{s}")

    def flap(t, v):
        return h + V(
            (
                s * (0.102 * t + 0.031 * sin(19 * v + 4 * t)),
                v * 0.194 + 0.161 * t - 0.034,
                -0.711 * t + 0.223 * v * t + 0.053 * t * sin(24 * v),
            )
        )

    grid(
        27,
        38,
        lambda t, v: (flap(t, v), w, uv(591 + 43 * sin(v * 19), 559 + 236 * t)),
        panel,
    )
    for i in range(7):
        tube(lambda t: flap(t, i / 6), 0.006, w, mulberry if i % 3 else copper, 21, 5)
w = group("Hand.-1")
for j in range(4):
    p = pipe + (0.038 - 0.024 * j) * Z
    arc(
        [
            p - 0.039 * X + 0.026 * Y,
            p - 0.041 * X,
            p - 0.028 * Y,
            p + 0.031 * X - 0.014 * Y,
        ],
        lambda t: 0.014 - 0.003 * t,
        w,
        plum,
        17,
        6,
    )
    bead(p + 0.029 * X - 0.021 * Y, 0.009, w, nail)
arc(
    [pipe + 0.058 * Y, pipe + 0.038 * X + 0.024 * Y, pipe + 0.034 * X + 0.043 * Z],
    0.016,
    w,
    plum,
)
w = group("Hand.1")
oval(palm, 0.063 * X, 0.079 * Y, 0.023 * Z, skin, w)
for j, (p, d, m) in enumerate(fingers):
    w = group(f"Finger.{j}")
    arc([p + 0.016 * Y, p, m], lambda t: 0.015 - 0.003 * t, w, plum, 11, 7)
    bead(p, 0.016, w, plum)
    w = group(f"Curl.{j}")
    q = m + 0.059 * d + 0.016 * Z
    arc([m, m + 0.026 * d, q], lambda t: 0.013 - 0.004 * t, w, plum, 12, 7)
    oval(q, 0.009 * X, 0.014 * Y, 0.008 * Z, nail, w)
    bead(m, 0.013, w, plum)

w = group("Pipe")
arc([pipe - 1.251 * Z, pipe + 0.359 * Z], 0.016, w, iron)
for t in [-1.248, -1.073, -0.795, -0.417, 0.113, 0.186, 0.261]:
    for j in range(3):
        ring(
            pipe + (t + 0.009 * j) * Z,
            0.021 * X,
            0.021 * Y,
            0.004,
            w,
            brass if j == 1 else copper,
            17,
            5,
        )
for j in [-1, 0, 1]:
    p = pipe + 0.066 * j * X + 0.325 * Z
    q = p + (0.214 + 0.067 * j) * Z
    arc([pipe + 0.133 * Z, p - 0.106 * Z, p], 0.014, w, brass)
    grid(
        9,
        24,
        lambda t, v: (
            p.lerp(q, t)
            + V(
                (0.027 * sin(v * tau), -0.027 * cos(v * tau), 0.015 * t * sin(v * tau))
            ),
            w,
            (v, t),
        ),
        copper,
    )
    ring(p, 0.029 * X, 0.029 * Y, 0.004, w, brass)
    tube(
        lambda v: q
        + V((0.027 * sin(v * tau), -0.027 * cos(v * tau), 0.015 * sin(v * tau))),
        0.003,
        w,
        brass,
        21,
        5,
    )
    oval(q - 0.011 * Z, 0.025 * X, 0.026 * Y, 0.005 * Z, sable, w)
    oval(p + 0.039 * Z - 0.023 * Y, 0.019 * X, 0.008 * Y, 0.031 * Z, sable, w)
w = group("Keys")
ring(keys - 0.051 * Z, 0.041 * X, 0.049 * Z, 0.005, w, brass)
for i in [-1, 0, 1]:
    p = keys + 0.026 * i * X - 0.099 * Z
    q = p - (0.079 + 0.019 * i) * Z + 0.017 * i * X
    ring(p, 0.017 * X, 0.017 * Z, 0.004, w, copper)
    arc([p, q], 0.005, w, brass)
    for j in range(2):
        arc([q + 0.012 * j * Z, q + 0.012 * j * Z + 0.017 * X], 0.004, w, copper)
w = group("Plums")
q = V((0.219, -0.219, 0.924))
for i in range(9):
    p = q + V((0.059 * cos(13 * i), 0.054 * sin(13 * i), 0.031 * (i % 3)))
    oval(p, 0.041 * X, 0.041 * Y, 0.044 * Z, skinfruit if i % 3 else plum, w, 12, 7)
for i in range(12):
    a = i * tau / 12
    for j in [-1, 1]:
        tube(
            lambda t: q
            + V(
                (
                    0.111 * sin(pi * t) ** 0.531 * cos(a + j * 2.284 * t),
                    0.111 * sin(pi * t) ** 0.531 * sin(a + j * 2.284 * t),
                    0.146 - 0.266 * t,
                )
            ),
            0.0023,
            w,
            silver,
            18,
            4,
        )
arc([q + 0.144 * Z, V((0.132, -0.181, 1.238))], 0.006, w, silver)

mesh.finish("The lowest pipe")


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
            - 0.062 * cast
            - 0.065 * hit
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
        - 0.239 * cast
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
            -0.157
            + 0.119 * sin(p)
            + 0.217 * gather
            - 0.143 * cast
            + 0.289 * hit
            - 0.417 * examine
            + 0.293 * bow,
        )
        @ Q(
            X,
            -0.114
            + 0.036 * cos(p)
            + 0.106 * focus
            + 0.211 * cast
            - 0.167 * hit
            - 0.116 * exchange
            + 0.336 * bow,
        )
        @ Q(
            Y,
            0.133
            + 0.051 * sin(p)
            + 0.153 * gather
            - 0.261 * cast
            + 0.219 * hit
            - 0.227 * exchange,
        ),
    )
    key(
        "Gate",
        Q(
            Y,
            0.021 * cos(p)
            + 0.073 * step
            + 0.065 * gather
            - 0.084 * cast
            + 0.137 * hit
            - 0.073 * exchange
            + 0.111 * bow,
        ),
    )
    key(
        "Veil",
        Q(
            Z,
            0.093 * sin(p)
            + 0.169 * step
            - 0.273 * gather
            + 0.317 * cast
            - 0.196 * hit
            + 0.349 * exchange
            - 0.132 * bow,
        )
        @ Q(
            Y,
            0.121 * cos(p)
            - 0.091 * step
            + 0.269 * gather
            - 0.316 * cast
            + 0.214 * hit
            - 0.311 * exchange
            + 0.211 * bow,
        ),
    )
    key(
        "Plums",
        Q(
            X,
            0.084 * cos(p)
            + 0.113 * step * cos(p)
            - 0.196 * gather
            + 0.257 * cast
            - 0.173 * hit
            + 0.229 * examine
            - 0.127 * bow,
        ),
    )
    key(
        "Keys",
        Q(
            X,
            0.124 * sin(p)
            - 0.076 * step
            + 0.257 * gather
            - 0.761 * cast
            + 0.329 * hit
            - 0.279 * examine
            + 0.317 * bow,
        ),
    )
    key("Pipe", Q())
    for j in range(5):
        phase = p - 0.641 * j
        call = (
            0.136
            + 0.146 * (1 + sin(phase))
            + 0.129 * step
            + 0.714 * cue(5 + j, 20 + j, 25 + j, 41 + j)
            + 0.817 * cast
            + 0.484 * hit
            + 0.771 * examine * (0.5 + 0.5 * sin(4 * phase))
            + 0.411 * bow
        )
        key(f"Finger.{j}", Q(X, -0.667 * call) @ Q(Z, 0.023 * (j - 2) * cos(phase)))
        key(f"Curl.{j}", Q(X, -0.827 * call))
    for s, (a, k, h) in arms.items():
        phase = p + 0.819 * s
        key(
            f"Pearls.{s}",
            Q(
                X,
                0.089 * sin(phase)
                + 0.139 * step
                + 0.213 * gather
                - 0.287 * cast
                + 0.247 * hit
                - 0.359 * exchange
                + 0.311 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.391 + 0.036 * sin(phase) + 0.093 * cast - 0.167 * hit,
                    -0.367
                    + 0.063 * step * cos(p)
                    + 0.136 * gather
                    - 0.519 * cast
                    - 0.127 * examine,
                    1.563
                    + 0.023 * sin(p)
                    + 0.041 * step
                    + 0.241 * gather
                    - 0.041 * cast
                    + 0.113 * hit
                    + 0.327 * examine
                    - 0.049 * bow,
                )
            )
            rotation = Q(Z, 0.031 * sin(p) - 0.141 * cast + 0.093 * gather) @ Q(
                X,
                0.069 * sin(p)
                + 0.094 * step
                - 0.631 * gather
                + 1.367 * cast
                - 0.211 * hit
                + 0.281 * examine
                - 0.211 * bow,
            )
        else:
            target = V(
                (
                    0.539
                    + 0.031 * sin(phase)
                    - 0.119 * gather
                    + 0.183 * cast
                    - 0.173 * hit
                    - 0.079 * examine
                    - 0.206 * bow,
                    -0.467
                    + 0.131 * step * cos(p)
                    - 0.151 * gather
                    + 0.266 * cast
                    + 0.036 * hit
                    - 0.121 * examine
                    + 0.149 * bow,
                    1.561
                    + 0.057 * cos(p)
                    - 0.114 * step
                    + 0.139 * gather
                    - 0.229 * cast
                    - 0.219 * hit
                    + 0.317 * examine
                    - 0.361 * bow,
                )
            )
            rotation = Q(
                Z,
                0.657
                + 0.111 * breath
                - 0.483 * gather
                + 0.396 * cast
                - 0.391 * hit
                - 0.311 * examine
                - 0.117 * bow,
            ) @ Q(
                X,
                -0.261
                - 0.096 * cos(p)
                - 0.417 * gather
                + 0.761 * cast
                + 0.176 * hit
                - 0.281 * examine
                + 0.789 * bow,
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.473 * X + 0.221 * Y - 0.971 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
        key(
            f"Drape.{s}",
            low.inverted()
            @ Q(
                X,
                0.076 * cos(phase)
                + 0.264 * step
                + 0.171 * gather
                + 0.448 * cast
                - 0.248 * hit
                + 0.261 * examine
                - 0.114 * bow,
            ),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.047
                    + 0.026 * sin(phase)
                    + 0.081 * step
                    + 0.117 * cast
                    + 0.094 * hit
                    + 0.083 * bow
                ),
            )
            @ Q(X, 0.044 * cos(phase) - max(0, clearance - 0.099) * 1.07),
        )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
