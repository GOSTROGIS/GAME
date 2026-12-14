"""Davren Holt • Widower of the Unrecorded Wife. Blender 4.3 -- model.glb."""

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
    "Davren Holt", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(32126)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.894))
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
    elbow = V((s * 0.329, -0.013, 1.344))
    wrist = V((s * 0.388, -0.104, 1.029)) if s < 0 else V((0.383, -0.062, 1.027))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
pivot = V((0.169, -0.071, 1.709))
joint("Sash", pivot, pivot - V((0.366, 0, 0.537)), "Chest")
joint("Strap", V((0.076, -0.207, 1.211)), V((0.107, -0.221, 0.939)), "Root")
knuckles = {}
for s in sides:
    h = arms[s][2]
    for i in range(4):
        c = h + V((s * 0.003, (i - 1.5) * 0.024, -0.099))
        knuckles[s, i] = c
        joint(f"Finger.{s}.{i}", c, c - 0.097 * Z, f"Hand.{s}")
joint("Ring", knuckles[1, 2] - 0.021 * Z, knuckles[1, 2] - 0.031 * Z, "Finger.1.2")
joint("Vow", knuckles[1, 2] - 0.021 * Z, knuckles[1, 2] - 0.041 * Y, "Ring")

mesh.sculpt()
panel = mesh.front = paint(
    "Empty sleeve",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-davren_holt_widower_of_unrecorded_wife.webp",
)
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
    return (x / 656, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.311, 0.176, 0.109))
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
mm = 0.000467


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
    (-281, 1, -138, 0.5),
    (-266, 81, -104, 86),
    (-241, 119, -62, 133),
    (-207, 161, -28, 169),
    (-159, 168, -11, 183),
    (-115, 164, -6, 189),
    (-81, 169, -4, 196),
    (-46, 170, -7, 207),
    (0, 176, 8, 201),
    (63, 181, 11, 203),
    (114, 172, 17, 211),
    (169, 161, 23, 187),
    (214, 138, 28, 161),
    (248, 97, 31, 121),
    (283, 1, 32, 1),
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
    side = x / 176
    x = abs(x)
    nose = (
        36 * g(x, z - 17, 25, 69)
        + 61 * g(x, z + 54, 27, 56)
        + 45 * g(x, z + 82, 28, 23)
        + 33 * g(x - 31, z + 92, 21, 16)
    )
    brow = (
        34 * g(x - 69, z - 37 + 13 * side, 62, 23)
        - 19 * g(x - 77, z, 49, 32)
        + 16 * g(x - 81, z + 5, 28, 16)
    )
    cheek = (
        24 * g(x - 106, z + 41, 57, 42)
        - 17 * g(x - 117, z + 127, 37, 44)
        + 9 * g(x - 98, z + 27, 51, 9)
    )
    lips = (
        24 * g(x, z + 141, 74, 57)
        + 9 * g(x - 17, z + 131, 23, 11)
        + 19 * g(x, z + 161, 51, 12)
    )
    chin = (
        31 * g(x, z + 233, 67, 39)
        - 11 * g(x, z + 195, 61, 13)
        - 5 * g(x, z + 228, 9, 27)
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
    p = np.full(x.shape + (3,), (0.623, 0.477, 0.371))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.674, 0.396, 0.301), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.442, 0.272, 0.231), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.52)
    glaze(
        u - 69,
        z - 42 + 0.00142 * (u - 76) ** 2 + 0.141 * (u - 69),
        53,
        12,
        (0.079, 0.061, 0.051),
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
    glaze(x, z + 252, 161, 87, (0.172, 0.149, 0.127), 0.84)
    glaze(u - 137, z + 175, 37, 124, (0.196, 0.152, 0.121), 0.69)
    glaze(x, z + 127 + 0.0039 * x * x, 79, 14, (0.175, 0.133, 0.111), 0.81)
    for j in range(73):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("The erased vow", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (37 + 82 * u), -1 - 6 * u + k * (12 if k > 0 else 9.5) * sin(pi * u), 3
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
    center = cornea(0.506 + 0.041 * s, 0.607)[0] + F * 0.00045
    oval(
        center,
        X * 0.0064,
        Y * 0.0025,
        Z * 0.0064,
        finish("Ink", (0.087, 0.059, 0.037), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 42 - 3 * s + 9 * sin(pi * i / 39) - 0.36 * i + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00112 * (1 - u),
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
    lambda u: facepos(111 * u - 55, -143 - 0.0027 * (111 * u - 55) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (37 + 82 * u), -1 - 6 * u + 12 * sin(pi * u), 2)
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

salt = finish("Grey stubble", (0.146, 0.119, 0.094))
steel = finish("Silver at the temple", (0.237, 0.213, 0.177))
brown = finish("Chestnut", (0.077, 0.056, 0.037))
for s in sides:
    for i in range(619):
        x = rand(0, 161)
        z = rand(-266, -76)
        if z > -184 + 0.0034 * x * x and abs(z + 121 + 0.0042 * x * x) > 11:
            continue
        if (
            x > 72
            and z > -157
            and x < 119
            or z < -247
            and x > 86
            or x > 127
            and z < -228
        ):
            continue
        p = facepos(s * x, z, rand(0.3, 1.7))
        q = p + V((s * 0.001, -0.002, -rand(0.002, 0.008)))
        tube(
            lambda t: p.lerp(q, t),
            lambda t: 0.0011 * (1 - t),
            H,
            rng.choice([salt, steel, brown]),
            3,
            4,
        )
    for i in range(53):
        x = 3 + 1.236 * i
        p = facepos(x * s, -111 - 0.0037 * x * x, 3)
        arc(
            [
                p,
                p + X * s * 0.006 + F * 0.003 - Z * 0.007,
                p + X * s * 0.013 - Z * rand(0.008, 0.018),
            ],
            lambda t: 0.0016 * (1 - t),
            H,
            brown if i % 3 else salt,
            6,
            4,
        )
    for j in range(4):
        arc(
            [
                facepos(s * x, z, 1.4)
                for x, z in [(106, -16 - 5 * j), (119, -21 - 6 * j), (139, -17 - 7 * j)]
            ],
            lambda t: 0.00053 * sin(pi * t),
            H,
            fold,
            8,
        )
for j in range(3):
    tube(
        lambda t: facepos(183 * t - 91, 76 + 19 * j + 4 * cos(tau * t), 1.1),
        lambda t: 0.00056 * sin(pi * t),
        H,
        fold,
        21,
        4,
    )
oval(head + Y * 0.039 + Z * 0.066, 0.087 * X, 0.089 * Y, 0.074 * Z, hair, H, 26, 14)
for i in range(127):
    a = tau * i / 127
    d = V((sin(a), -cos(a), 0))
    u = V((cos(a), sin(a), 0))
    length = 0.049 + 0.027 * cos(4 * a) + 0.179 * (1 - cos(a)) * 0.5
    if cos(a) > 0.727:
        length = 0.07 + 0.019 * sin(4 * a)
    q = head + Z * 0.131 + Y * 0.019 + d * 0.034
    r = head + Z * 0.093 + Y * 0.014 + d * 0.091
    b = head + Y * 0.021 + Z * (0.137 - length) + d * 0.094

    def wave(t):
        return (
            path([q, r, b], t)
            + u * (0.007 * sin(t * 12 + i * 0.147) - 0.022 * cos(a) * sin(pi * t))
            + 0.007 * d * sin(t * 15 + i * 0.311)
            + 0.007 * Z * sin(i * 0.613 + 11 * t)
        )

    tube(
        wave, lambda t: 0.014 * sin(pi * t) ** 0.57, H, hair if i % 3 else brown, 17, 6
    )
    for j in range(2):
        tube(
            lambda t: wave(t)
            + 0.012 * d
            + 0.007 * u * cos(t * 17 + j)
            + 0.006 * Z * sin(t * 15 + j),
            lambda t: 0.0019 * sin(pi * t) ** 0.43,
            H,
            [salt if i % 3 else steel, brown][j],
            19,
            4,
        )
for i in range(19):

    def fringe(t):
        return (
            path(
                [
                    pt(83, -91, 236),
                    pt(23, -179, 207),
                    pt(-43, -201, 171),
                    pt(-117, -181, 114),
                ],
                t,
            )
            + X * 0.007 * sin(9 * t + i * 0.341)
            + Z * 0.013 * cos(14 * t + i * 0.241)
            + F * 0.008 * sin(8 * t + i * 0.377)
        )

    tube(
        fringe,
        lambda t: 0.0041 * sin(pi * t) ** 0.483,
        H,
        brown if i % 3 else salt,
        19,
        5,
    )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.188, 0.141, 1.279),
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
        uv(252 + 11 * sin(v * tau), 491 - 217 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V(
            (
                (0.063 + 0.031 * (1 - t) ** 3) * sin(tau * v),
                0.009 - 0.069 * cos(tau * v),
                0.246 * t - 0.306,
            )
        ),
        torso,
        (t, v),
    ),
    skin,
)


y, x = np.mgrid[0:384, 0:384]
weave = (
    0.023 * np.sin(x * 1.761 + y * 0.266)
    + 0.029 * np.sin(y * 2.349 - x * 0.018)
    + noise.normal(0, 0.029, x.shape)
)
cloth = pigment(
    "Coarse linen",
    np.array((0.461, 0.377, 0.291))
    + (weave + 0.023 * np.sin(13 * x + 6 * np.sin(0.081 * y)))[:, :, None],
)
sash = pigment(
    "Spare sleeve",
    np.array((0.512, 0.403, 0.341))
    + (weave + 0.021 * np.cos(0.161 * x + 0.27 * y))[:, :, None],
)
blood = finish("Red stitch", (0.204, 0.033, 0.019))
hide = finish("Nut hide", (0.071, 0.041, 0.019))
thread = finish("Twine", (0.307, 0.209, 0.114))


# The long seam runs continuously over the shoulder and round the back.
def wrap(t, v):
    a = t * tau
    y = -cos(a)
    x = sin(a)
    h = 1.419 + 0.249 * x + 0.034 * cos(a) + 0.141 * (v - 0.5)
    r = 0.237 - 0.016 * sin(a * 2) + 0.013 * sin(v * tau) + 0.006 * sin(a * 5 + v * 3)
    return V(
        (
            r * x - 0.014,
            y * 0.191 - 0.024 - 0.039 * (v - 0.5) ** 2,
            h + 0.027 * sin(3 * a),
        )
    )


def bind(t):
    return mix("Chest", "Sash", 0.714 + 0.279 * cos(t * tau))


grid(119, 21, lambda t, v: (wrap(t, v), bind(t), (v, t * 4)), sash)
for k in [0.019, 0.979]:
    tube(lambda t: wrap(t, k), 0.006, bind, blood, 137)
    for i in range(51):
        t = (i + 0.34) / 51
        q = wrap(t, k)
        arc(
            [
                q - 0.013 * Z,
                q + V((0.006 * sin(t * tau), -0.011 * cos(t * tau), 0)),
                q + 0.014 * Z + 0.006 * X,
            ],
            0.0021,
            bind(t),
            blood,
            6,
            4,
        )
for j in range(2):

    def belt(v):
        a = tau * v
        return V(
            (
                0.208 * sin(a),
                -0.162 * cos(a) - 0.019,
                1.187 + 0.043 * j + 0.016 * sin(a * 3),
            )
        )

    tube(belt, 0.027, waist, hide, 69, 8)
    tube(lambda t: belt(t) + (0.024 if j else -0.024) * Z, 0.004, waist, thread, 56)
c = V((0.049, -0.213, 1.217))
for s in sides:
    tube(lambda t: c + 0.053 * s * X + 0.036 * Z * (2 * t - 1), 0.006, waist, brass)
    tube(lambda t: c + 0.036 * s * Z + 0.053 * X * (2 * t - 1), 0.006, waist, brass)
tube(lambda t: c + 0.053 * t * X, 0.003, waist, brass)
w = group("Strap")
arc(
    [c + 0.059 * X, c + 0.077 * X + 0.024 * F, c + 0.101 * X + 0.013 * Y - 0.256 * Z],
    0.026,
    w,
    hide,
    21,
    8,
)
for s in sides:
    arc(
        [
            V((0, -0.183, 1.573)),
            V((s * 0.054, -0.147, 1.671)),
            V((s * 0.104, -0.099, 1.716)),
            V((s * 0.067, 0.041, 1.727)),
        ],
        0.011,
        torso,
        cloth,
        18,
    )
    for i in range(4):
        v = i * 0.214
        p = V((s * (0.016 + 0.091 * v), -0.173 + 0.067 * v, 1.594 + 0.133 * v))
        bead(p, 0.0061, torso, hide)
for i in range(72):
    a = tau * i / 72
    p = jerkin(0.001, a)
    tube(lambda t: p - t * Z * 0.019, 0.0018, jw(0.001), thread, 4, 4)
for s in sides:

    def collar(t, v):
        return path(
            [
                V((0.003 * s, -0.186, 1.594)),
                V((0.099 * s, -0.133, 1.687)),
                V((0.106 * s, -0.024, 1.728)),
                V((0.071 * s, 0.061, 1.717)),
                V((0, 0.081, 1.713)),
            ],
            t,
        ) + V((0.003 * s * v, -0.024 * v, 0.056 * v * sin(t * pi)))

    grid(19, 5, lambda t, v: (collar(t, v), torso, (v, t)), cloth)
    tube(lambda t: collar(t, 0.937), 0.004, torso, thread, 21)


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

    limit = 0.694 if upper.startswith("Arm") else 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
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
        lambda u, v: uv(413 + 11 * sin(v * tau), 801 + 76 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(444 + 17 * sin(v * tau), 914 + 42 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (428, 925))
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
            239 + 12 * sin(tau * v),
            221 + 133 * u,
        ),
    )
    textile(a, 0.093 * X, 0.098 * Y, 0.094 * Z, group(upper), (217, 227))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(177, 291 if i < 0.55 else 336, 14, 17),
        )
    for j in range(4):
        t = 0.583 + j * 0.034
        tube(
            lambda v: sleeve(t + 0.011 * sin(21 * v + j), v), 0.013, sw(t), cloth, 33, 7
        )
    w = group(lower)
    tube(
        lambda t: k.lerp(h, 0.311 + 0.689 * t),
        lambda t: 0.041 + 0.024 * cos(pi * 0.5 * t),
        w,
        skin,
        23,
        14,
    )
    w = group(f"Hand.{s}")
    oval(h, 0.041 * X, 0.041 * Y, 0.044 * Z, skin, w, 19, 11)
    oval(h - 0.059 * Z, 0.031 * X, 0.053 * Y, 0.071 * Z, skin, w, 21, 14)
    for i in range(4):
        p = knuckles[s, i]
        arc(
            [h + V((0.023 * s, 0, -0.021)), h.lerp(p, 0.716) + X * 0.019 * s, p],
            0.006,
            w,
            skin,
            12,
        )
        bead(p, 0.012, w, skin)
        g = group(f"Finger.{s}.{i}")
        q = p + V((-0.011 * s, (i - 1.5) * 0.004, -0.051))
        end = q + V((-0.019 * s, (i - 1.5) * 0.005, -0.052 + 0.017 * abs(i - 1)))
        arc([p, q, end], lambda t: 0.0124 - 0.004 * t, g, skin, 17, 8)
        bead(q, 0.011, g, skin)
        bead(end, 0.008, g, skin)
        oval(
            end + 0.006 * X * s + 0.006 * Z,
            0.004 * X,
            0.006 * Y,
            0.009 * Z,
            blush,
            g,
            9,
            7,
        )
    arc(
        [
            h - 0.031 * Z,
            h - 0.054 * Y - 0.059 * Z,
            h - 0.079 * Y - 0.102 * Z - X * s * 0.019,
            h - 0.064 * Y - 0.127 * Z - X * s * 0.031,
        ],
        lambda t: 0.021 - 0.012 * t,
        w,
        skin,
        19,
        9,
    )
    for i in range(8):
        v = 0.169 + i * 0.011
        arc(
            [leg(0.241, v), leg(0.269, v + 0.036), leg(0.313, v + 0.042)],
            0.0024,
            lw(0.286),
            thread,
        )

c = knuckles[1, 2] - 0.021 * Z
ring(c, 0.016 * X, 0.016 * Y, 0.004, group("Ring"), brass, 24)
bead(c + 0.016 * X, 0.006, group("Ring"), pearl)
w = group("Vow")
for i in range(3):
    ring(
        c + 0.009 * i * Y,
        (0.017 + 0.004 * i) * X,
        (0.017 + 0.004 * i) * Z,
        0.0019,
        w,
        brass if i else pearl,
        26,
    )

mesh.finish("Two cups")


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
            - 0.139 * kneel,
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
            0.173
            + 0.091 * breath
            - 0.313 * gather
            + 0.411 * cast
            - 0.323 * hit
            + 0.391 * examine
            - 0.478 * exchange,
        )
        @ Q(
            X,
            -0.093
            + 0.027 * sin(2 * p)
            - 0.099 * gather
            + 0.122 * cast
            + 0.096 * settle
            - 0.241 * hit
            + 0.091 * return_to_stance
            + 0.196 * examine
            + 0.413 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.516 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.021
                    + 0.019 * sin(phase)
                    + 0.159 * step
                    + 0.095 * kneel
                    + 0.094 * cast
                    + 0.063 * hit
                ),
            )
            @ Q(X, 0.055 * cos(phase) - max(0, clearance - 0.107) * 1.95),
        )
        start = chest + turn @ (a - chest)
        # The wedding hand curls towards the sewn sleeve. His other hand
        # reaches for a companion and comes up empty after the recoil.
        target = h + V(
            (
                s
                * (
                    0.023 * sin(phase)
                    - 0.262 * gather
                    - 0.041 * focus
                    - 0.194 * cast
                    + 0.174 * settle
                    - 0.137 * hit
                    - 0.199 * examine
                    - 0.169 * bow
                ),
                s * 0.133 * step * cos(p)
                - 0.104 * gather
                - 0.073 * focus
                - (0.713 if s > 0 else 0.127) * cast
                - 0.251 * settle
                - 0.219 * hit
                - 0.163 * examine
                - 0.114 * exchange
                - 0.137 * bow,
                0.017 * cos(p)
                + 0.059 * step
                + 0.399 * gather
                + 0.073 * focus
                + 0.361 * cast
                + 0.227 * settle
                + 0.209 * hit
                + 0.341 * examine
                + 0.133 * exchange
                + 0.061 * bow,
            )
        )
        rotation = (
            Q(
                Z,
                s
                * (
                    0.139 * breath
                    + 0.539 * gather
                    - 0.131 * cast
                    + 0.263 * hit
                    + 0.347 * examine
                    - 0.311 * exchange
                ),
            )
            @ Q(
                X,
                0.053 * sin(phase)
                - 0.917 * gather
                - 0.216 * focus
                - 1.626 * cast
                - 0.913 * settle
                - 0.479 * hit
                - 1.317 * examine
                + 0.116 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.036 * cos(p)
                    + 0.671 * gather
                    + 0.176 * focus
                    - 0.263 * hit
                    + 0.861 * examine
                    + 0.066 * exchange
                ),
            )
        )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.691 + Y * 0.333 - Z * 0.651
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        for i in range(4):
            curl = cue(3 + 3 * i, 14 + 3 * i, 31 + 2 * i, 45)
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.043 * sin(phase + i * 0.619)
                        + 0.936 * curl
                        - 0.167 * cast
                        + 0.247 * hit
                        + 0.231 * examine
                        + 0.151 * bow
                    ),
                )
                @ Q(
                    X,
                    (i - 1.5)
                    * (
                        0.039 * cos(p)
                        + 0.071 * cast
                        + 0.066 * settle
                        + 0.031 * hit
                        - 0.021 * bow
                    ),
                ),
            )
    key(
        "Ring",
        Q(
            Z,
            0.103 * breath
            - 0.241 * step
            + 0.346 * gather
            - 0.241 * hit
            + 0.517 * exchange
            - 0.224 * bow,
        ),
    )
    key(
        "Strap",
        Q(
            X,
            -0.076
            + 0.071 * breath
            - 0.194 * step
            - 0.167 * focus
            - 0.221 * cast
            - 0.163 * hit
            - 0.199 * kneel,
        ),
    )
    key(
        "Sash",
        Q(
            Y,
            0.036 * breath
            + 0.071 * step
            + 0.037 * gather
            - 0.117 * cast
            - 0.093 * hit
            + 0.066 * exchange
            - 0.071 * bow,
        ),
    )
    key(
        "Vow",
        Q(
            Y,
            0.118 * breath
            + 0.611 * focus
            - 0.731 * cast
            - 0.471 * hit
            + 0.81 * exchange,
        ),
        -Z * 0.314 * cast,
    )
    b = rig.pose.bones["Vow"]
    r = 0.001 + gleam * 1.737 + 0.139 * cast + 0.718 * examine
    b.scale = (r,) * 3
    b.keyframe_insert(
        "scale",
        frame=(
            round(t * 94)
            if name == "Attack"
            else round(t * dict(Idle=116, Move=48, Hit=26, Victory=112, Yield=76)[name])
        ),
    )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
