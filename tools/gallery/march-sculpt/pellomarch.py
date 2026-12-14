"""Pello March • Basket liner. Blender 4.3 -- model.glb."""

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
    "Pello March", bpy.data.armatures.new("Ash Porters")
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
rng = random.Random(105833)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.901))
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
    elbow = V((s * 0.371, 0.017, 1.324))
    wrist = V((s * 0.331, -0.313, 1.227)) if s < 0 else V((0.464, -0.239, 1.354))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
pad = V((0, 0.239, 1.279))
staff = arms[1][2] - 0.067 * Y - 0.061 * Z
note = arms[-1][2] - 0.093 * Y + 0.017 * Z
joint("Basket", pad, pad + 0.661 * Z, "Chest")
joint("Handle", staff, staff - 0.791 * Z, "Hand.1")
joint("Postcard", note, note - 0.049 * Z, "Hand.-1")
joint("Bag", root - 0.214 * X, root - 0.214 * X - 0.211 * Z, "Root")
joint("Smoke", pad + 0.719 * Z, pad + 0.976 * Z, "Basket")
for s in sides:
    q = pad + V((s * 0.219, -0.047, 0.753))
    joint(f"Mail.{s}", q, q + 0.131 * Z, "Basket")
    q = head + V((s * 0.097, 0.029, -0.003))
    joint(f"Flap.{s}", q, q - 0.171 * Z, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/ash_porters/pello_march.png"
panel = mesh.front = paint(
    "Basket lining", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.311, 0.166, 0.107))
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
    (-281, 1, -136, 0.5),
    (-266, 79, -113, 74),
    (-242, 114, -67, 126),
    (-211, 143, -41, 157),
    (-164, 152, -19, 181),
    (-129, 163, -8, 188),
    (-81, 171, -4, 193),
    (-46, 177, 3, 198),
    (0, 178, 13, 203),
    (63, 181, 18, 207),
    (118, 173, 21, 211),
    (166, 156, 21, 188),
    (211, 131, 29, 159),
    (244, 96, 29, 117),
    (283, 1, 28, 1),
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
    side = x / 178
    x = abs(x)
    nose = (
        39 * g(x, z - 21, 25, 71)
        + 69 * g(x, z + 57, 26, 61)
        + 49 * g(x, z + 86, 26, 19)
        + 37 * g(x - 29, z + 94, 21, 16)
    )
    brow = (
        36 * g(x - 67, z - 36 + 16 * side, 64, 24)
        - 24 * g(x - 77, z, 49, 32)
        + 17 * g(x - 81, z + 5, 31, 16)
    )
    cheek = (
        33 * g(x - 109, z + 44, 54, 41)
        - 26 * g(x - 114, z + 133, 41, 52)
        + 13 * g(x - 99, z + 29, 47, 9)
    )
    lips = (
        22 * g(x, z + 144, 74, 57)
        + 11 * g(x - 17, z + 133, 17, 12)
        + 24 * g(x, z + 166, 51, 14)
    )
    chin = (
        37 * g(x, z + 237, 64, 41)
        - 16 * g(x, z + 191, 63, 17)
        - 3 * g(x, z + 231, 11, 21)
    )
    return -(nose + brow + cheek + lips + chin) + 9 * side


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
    p = np.full(x.shape + (3,), (0.557, 0.392, 0.276))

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


grid(112, 133, portrait, face)
for s in sides:
    ear = pt(s * 163, 5, -69)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (37 + 82 * u), -1 - 6 * u + k * (8 if k > 0 else 8) * sin(pi * u), 3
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
    center = cornea(0.513 + 0.043 * s, 0.359)[0] + F * 0.00045
    oval(
        center,
        X * 0.0057,
        Y * 0.0025,
        Z * 0.0057,
        finish("Ink", (0.074, 0.052, 0.019), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00082, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 39 - 7 * s + 11 * sin(pi * i / 39) - 0.36 * i + rand(-6, 4)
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

salt = finish("Ash dapple", (0.107, 0.084, 0.061))
steel = finish("Silver at the temple", (0.171, 0.134, 0.099))
brown = finish("Chestnut", (0.077, 0.056, 0.037))
for s in sides:
    for i in range(361):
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
leather = finish("Burnt leather", (0.086, 0.031, 0.019), 0.141, 0.491)
welt = finish("Basket reed", (0.214, 0.101, 0.044), 0.161, 0.607)
warm = finish("Torn flax", (0.441, 0.282, 0.114))
ash = finish("Ash layer", (0.117, 0.106, 0.094))


def cap(t, v):
    a = tau * v
    r = mesh.smooth([0.107, 0.113, 0.109, 0.089, 0.054, 0.002], t * 5)
    h = 0.027 + 0.079 * cos(a) + 0.016 * cos(3 * a)
    return head + V(
        (
            r * sin(a),
            0.004 - r * 1.149 * cos(a),
            0.147 * t + 0.017 * sin(pi * t) + h * (1 - t),
        )
    )


grid(
    27,
    41,
    lambda t, v: (cap(t, v), H, uv(517 + 36 * sin(tau * v), 219 - 37 * t)),
    panel,
)
for i in range(3):
    tube(lambda v: cap(0.039 * i, v), 0.0041, H, leather if i != 1 else welt, 47)
for j in range(8):
    tube(lambda t: cap(t, j / 8), 0.0026, H, leather, 23)
for s in sides:
    w = group(f"Flap.{s}")

    def ear(t, v):
        a = (v - 0.5) * 2.131
        return head + V(
            (
                s * (0.114 + 0.019 * t) * cos(a),
                0.021 + 0.111 * sin(a),
                0.077 - 0.237 * t + 0.043 * t * a * a,
            )
        )

    grid(13, 12, lambda t, v: (ear(t, v), w, (t, v)), leather)
    tube(lambda v: ear(0.989, v), 0.004, w, welt, 13)
    for v in [0.027, 0.947]:
        tube(lambda t: ear(t, v), 0.004, w, welt, 17)
    for j in range(19):
        t = 0.039 + j * 0.049
        arc([ear(t, 0.009), ear(t + 0.026, 0.009)], 0.0016, w, warm, 4, 4)
    bead(ear(0.837, 0.311), 0.008, w, brass)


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
        uv(541 + 21 * sin(v * tau), 787 - 226 * u),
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


# Basket shoulder loops rest on the back of the unbleached sack coat.
for s in sides:

    def sling(t, v):
        a = tau * t
        return V(
            (
                s * (0.163 + 0.056 * (v - 0.5) + 0.031 * cos(a)),
                0.031 - 0.236 * sin(a),
                1.491 + 0.249 * cos(a) + 0.019 * sin(7 * a),
            )
        )

    grid(
        48, 9, lambda t, v: (sling(t, v), torso, uv(433 + 19 * v, 429 + t * 281)), panel
    )
    for v in [0, 1]:
        tube(lambda t: sling(t, v), 0.004, torso, leather, 49, 6)
    for j in range(24):
        p = sling(j / 24, 0.183)
        q = sling((j + 0.519) / 24, 0.183)
        arc([p, q], 0.0021, torso, warm, 4, 4)
    for i in range(3):
        c = V((s * 0.129, 0.043, 1.719 + 0.013 * i))
        arc(
            [c - 0.156 * Y, c + 0.049 * Z + 0.019 * s * X, c + 0.061 * Y + 0.164 * Z],
            0.006,
            torso,
            welt,
        )
for i in range(3):

    def belt(v):
        return V(
            (
                0.207 * sin(tau * v),
                -0.032 - 0.154 * cos(tau * v),
                1.219 + 0.013 * i + 0.011 * sin(3 * tau * v),
            )
        )

    tube(belt, 0.013, waist, leather, 52, 6)
p = V((0.039, -0.204, 1.236))
for s in sides:
    arc(
        [p + s * 0.047 * X - 0.031 * Z, p + s * 0.047 * X + 0.031 * Z],
        0.005,
        waist,
        brass,
    )
    arc(
        [p - 0.047 * X + s * 0.031 * Z, p + 0.047 * X + s * 0.031 * Z],
        0.005,
        waist,
        brass,
    )


def torn(t, v):
    return root + V(
        (
            (2 * v - 1) * (0.147 + 0.093 * t),
            -0.144 - 0.021 * t + 0.018 * cos(29 * v + 7 * t),
            0.114 - 0.283 * t + 0.056 * t * cos(19 * v),
        )
    )


grid(
    15,
    37,
    lambda t, v: (torn(t, v), group("Hem"), uv(581 + 39 * v, 749 + 131 * t)),
    panel,
)
w = group("Bag")
q = root - 0.237 * X - 0.084 * Z
oval(q, 0.081 * X, 0.114 * Y, 0.133 * Z, leather, w)
for j in range(6):
    ring(q + (0.03 * j - 0.067) * Z, 0.079 * X, 0.111 * Y, 0.005, w, welt)
arc([q + 0.089 * Z, q + 0.156 * Z, q + 0.233 * Z + 0.059 * X], 0.016, w, leather)
bead(q - 0.111 * Y, 0.017, w, brass)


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
        lambda u, v: uv(386 + 43 * sin(v * tau), 917 + 112 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(327 + 24 * sin(v * tau), 1141 + 109 * u)),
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
            341 + 36 * sin(tau * v),
            467 + 161 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (341, 498))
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
            welt if j % 2 else leather,
            29,
            5,
        )
        t = 0.579 + 0.046 * j
        tube(
            lambda v: leg(t + 0.027 * sin(8 * v + j), v),
            0.009,
            lw(t),
            welt if j % 2 else ash,
            26,
            5,
        )
    oval(h, 0.037 * X, 0.039 * Y, 0.043 * Z, skin, w, 16, 11)
    c = note if s < 0 else staff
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

# Reed pannier has a continuous return, crossed vertical canes, soot and
# paper layers. The oldest cards stand just above the frayed lining.
w = group("Basket")


def weave(t, v):
    a = v * tau
    return pad + V(
        (
            (0.241 + 0.141 * t) * sin(a),
            0.101 + 0.104 * t - (0.181 + 0.054 * t) * cos(a),
            -0.173 + 1.021 * t + 0.016 * cos(7 * a),
        )
    )


grid(
    22,
    48,
    lambda t, v: (weave(t, v), w, uv(193 + 36 * sin(v * tau), 691 - 331 * t)),
    panel,
)
for j in range(29):
    t = j / 29
    tube(
        lambda v: weave(t, v) + 0.007 * Z * sin(17 * tau * v + j),
        0.011,
        w,
        welt if j % 4 else leather,
        69,
        6,
    )
for j in range(19):
    v = j / 19
    d = V((sin(v * tau), -cos(v * tau), 0))
    tube(
        lambda t: weave(t, v) + (0.014 + 0.011 * sin(91 * t)) * d,
        0.013,
        w,
        leather if j % 3 else welt,
        47,
        6,
    )
for j in range(4):
    tube(
        lambda v: weave(1, v) + Z * 0.013 * j, 0.014, w, warm if j == 2 else leather, 63
    )
p = pad + 0.206 * Y + 0.853 * Z
oval(p, 0.363 * X, 0.229 * Y, 0.057 * Z, ash, w, 38, 12)
for j in range(39):
    q = weave(0.993, j / 39)
    arc(
        [
            q,
            q + 0.031 * Z,
            q + V((rand(-0.041, 0.041), rand(-0.033, 0.033), rand(-0.119, -0.013))),
        ],
        lambda t: 0.013 * (1 - t),
        w,
        warm,
        8,
        5,
    )


def card(c, d, h, w, i):
    n = d.cross(h).normalized()
    corners = [c - d - h, c + d - h, c + d + h, c - d + h, c - d - h]
    for s in sides:
        grid(
            4,
            5,
            lambda t, v: (
                c + (2 * v - 1) * d + (2 * t - 1) * h + s * 0.0016 * n,
                w,
                uv((199 if i % 2 else 301) + 63 * v, 191 - 71 * t),
            ),
            panel,
            s < 0,
        )
    for j in range(4):
        arc(corners[j : j + 2], 0.0026, w, warm, 3, 4)
    p = c + 0.006 * n
    for s in sides:
        ring(p + s * 0.011 * n, 0.291 * d, 0.246 * h, 0.0021, w, leather)
        bead(p + s * 0.013 * n, 0.009, w, brass if i % 2 else welt)


for j in range(17):
    a = tau * j / 17
    c = p + V((0.281 * sin(a), -0.141 * cos(a), rand(0.031, 0.119)))
    h = V((0.041 * sin(a), -0.037 * cos(a), 0.096))
    d = V((0.066 * cos(a), 0.066 * sin(a), rand(-0.021, 0.021)))
    card(c, d, h, group(f"Mail.{1 if c.x>0 else -1}"), j)
card(note + 0.059 * Z, 0.061 * X, 0.093 * Z, group("Postcard"), 0)
w = group("Smoke")
for i in range(27):
    q = p + V((rand(-0.227, 0.227), rand(-0.119, 0.119), rand(0.127, 0.294)))
    bead(q, rand(0.003, 0.006), w, ash if i % 3 else warm)
w = group("Handle")


def stave(t):
    return staff + V((0.027 * sin(t * 6), -0.041 * sin(t * pi), 0.364 - 1.352 * t))


tube(stave, lambda t: 0.018 + 0.0016 * cos(57 * t), w, welt, 36, 11)
for i in [0.011, 0.049, 0.127, 0.214, 0.291, 0.729, 0.861, 0.926]:
    ring(stave(i), 0.021 * X, 0.021 * Y, 0.004, w, brass if i < 0.276 else ash)
end = stave(1)
arc([end - 0.211 * X, end + 0.211 * X], 0.017, w, leather)
for i in range(11):
    q = end + X * (i - 5) * 0.039
    arc(
        [q, q - 0.066 * Z, q - 0.089 * Z - 0.061 * Y],
        lambda t: 0.011 - 0.007 * t,
        w,
        ash,
        9,
        5,
    )
for s in sides:
    arc([end + 0.117 * Z, end + 0.139 * s * X], 0.009, w, ash)

mesh.finish("Cards under ash")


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
            - 0.046 * cast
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
            -0.164
            + 0.117 * breath
            - 0.391 * gather
            + 0.241 * cast
            - 0.297 * hit
            + 0.191 * examine
            + 0.211 * bow,
        )
        @ Q(
            X,
            0.193
            + 0.031 * cos(p)
            + 0.164 * gather
            - 0.173 * cast
            - 0.219 * hit
            + 0.173 * examine
            + 0.419 * bow,
        ),
    )
    key(
        "Basket",
        Q(
            X,
            0.019 * cos(p)
            + 0.041 * step * cos(p * 2)
            + 0.051 * gather
            - 0.109 * cast
            + 0.084 * hit
            - 0.141 * examine
            + 0.049 * bow,
        ),
    )
    key(
        "Bag",
        Q(
            X,
            0.117 * sin(p)
            + 0.212 * step * cos(p)
            - 0.191 * gather
            + 0.261 * cast
            - 0.317 * hit
            + 0.213 * exchange
            - 0.191 * bow,
        ),
    )
    key(
        "Smoke",
        Q(
            Z,
            0.346 * sin(p)
            + 0.391 * step
            + 0.611 * gather
            - 0.731 * cast
            + 0.571 * hit
            + 0.931 * exchange
            + 0.291 * bow,
        ),
        Z
        * (
            0.046 * sin(p)
            + 0.079 * step
            + 0.119 * gleam
            + 0.111 * hit
            + 0.159 * examine
            - 0.094 * kneel
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.751 * s
        wave = (
            0.081 * sin(phase)
            + 0.157 * step
            + 0.211 * gather
            - 0.316 * cast
            + 0.211 * settle
            + 0.329 * hit
            - 0.276 * examine
            + 0.311 * bow
        )
        key(f"Mail.{s}", Q(Y, s * wave))
        key(f"Flap.{s}", Q(X, wave * 0.637))
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.033
                    + 0.037 * sin(phase)
                    + 0.146 * step
                    + 0.121 * cast
                    + 0.127 * hit
                    + 0.066 * bow
                ),
            )
            @ Q(X, 0.059 * cos(phase) - max(0, clearance - 0.107) * 1.95),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.136
                    + 0.014 * breath
                    + 0.037 * step
                    + 0.029 * gather
                    - 0.119 * cast
                    + 0.061 * hit
                    + 0.107 * examine,
                    -0.181
                    + 0.043 * step * cos(p)
                    - 0.133 * gather
                    - 0.049 * cast
                    + 0.061 * hit
                    - 0.127 * examine,
                    1.431
                    + 0.019 * breath
                    - 0.047 * step
                    + 0.141 * gather
                    - 0.167 * cast
                    - 0.139 * hit
                    + 0.171 * examine
                    - 0.229 * bow,
                )
            )
            rotation = Q(
                Z,
                0.041 * cos(p)
                + 0.043 * step
                + 0.261 * gather
                - 0.311 * cast
                + 0.147 * hit
                + 0.179 * exchange
                + 0.141 * bow,
            ) @ Q(
                X,
                0.177
                + 0.037 * sin(phase)
                - 0.173 * focus
                + 0.187 * cast
                - 0.291 * hit
                + 0.211 * examine
                - 0.176 * bow,
            )
        else:
            target = V(
                (
                    0.496
                    + 0.014 * breath
                    + 0.071 * step
                    + 0.117 * gather
                    - 0.244 * cast
                    + 0.117 * settle
                    + 0.123 * hit
                    + 0.076 * examine,
                    -0.167
                    - 0.069 * step * cos(p)
                    - 0.274 * gather
                    - 0.761 * cast
                    - 0.174 * hit
                    - 0.177 * examine,
                    1.629
                    + 0.031 * sin(p)
                    + 0.056 * step
                    + 0.147 * gather
                    + 0.177 * focus
                    - 0.171 * cast
                    - 0.071 * hit
                    + 0.059 * examine
                    - 0.237 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.094 * sin(p)
                    + 0.191 * gather
                    - 0.211 * cast
                    + 0.347 * hit
                    + 0.193 * examine,
                )
                @ Q(
                    X,
                    -0.116
                    + 0.053 * breath
                    + 0.141 * step * cos(p)
                    - 0.279 * gather
                    - 0.591 * focus
                    - 1.281 * cast
                    + 0.077 * hit
                    - 0.253 * examine
                    - 0.371 * bow,
                )
                @ Q(
                    Y,
                    -0.141
                    + 0.039 * sin(p)
                    + 0.267 * gather
                    - 0.144 * cast
                    + 0.281 * hit
                    - 0.251 * exchange
                    + 0.166 * bow,
                )
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.007
        )
        top, low, slide = solve(
            a, k, h, start, target, s * 0.941 * X + 0.043 * Y - 0.714 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ low)
        key(f"Hand.{s}", low.inverted() @ rotation)
    key(
        "Handle",
        Q(
            Y,
            0.041 * sin(p)
            + 0.068 * step
            - 0.111 * gather
            + 0.079 * cast
            - 0.113 * hit
            + 0.091 * exchange
            + 0.127 * bow,
        ),
    )
    key(
        "Postcard",
        Q(
            Y,
            0.081 * sin(p)
            - 0.089 * step
            + 0.147 * gather
            - 0.127 * cast
            + 0.171 * hit
            + 0.217 * examine
            - 0.096 * bow,
        ),
    )


bake(rig, (116, 48, 94, 26, 112, 76), pose)
