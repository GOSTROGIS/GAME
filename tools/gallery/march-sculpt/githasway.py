"""Githa Sway • Cane lender. Blender 4.3 -- model.glb."""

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
    "Githa Sway", bpy.data.armatures.new("Porters of the Ember Gate")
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
rng = random.Random(76119)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.841))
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
    elbow = V((s * 0.487, 0.003, 1.317))
    wrist = V((s * 0.557, -0.317, 1.421)) if s < 0 else V((0.567, -0.341, 1.317))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.103 * Y - 0.014 * Z
pot = arms[1][2] - 0.109 * Y + 0.051 * Z
bud = pot + 0.131 * Z
rack = chest + 0.326 * Y + 0.437 * Z
joint("Crook", grip, grip - 0.898 * Z, "Hand.-1")
joint("Pot", pot, bud, "Hand.1")
joint("Cutting", bud, bud + 0.173 * Z, "Pot")
joint("Rack", rack, rack + 0.476 * Z, "Chest")
joint("Cloak", chest + 0.173 * Y + 0.376 * Z, root + 0.261 * Y - 0.079 * Z, "Chest")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    joint(f"Leaf.{s}", bud + 0.117 * Z, bud + 0.071 * s * X + 0.191 * Z, "Cutting")
for j in range(7):
    p = rack + 0.097 * (j - 3) * X
    joint(f"Stick.{j}", p, p + Z * 0.386, "Rack")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/ash_porters/githa_sway.png"
panel = mesh.front = paint(
    "Cane lender cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.483, 0.233, 0.146))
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
mm = 0.000607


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
    (-211, 176, -43, 163),
    (-151, 191, -39, 174),
    (-111, 196, -27, 193),
    (-77, 187, -11, 211),
    (-45, 196, 1, 219),
    (0, 191, 11, 218),
    (61, 181, 17, 227),
    (121, 193, 21, 221),
    (171, 172, 29, 197),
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
        42 * g(x, z - 12, 23, 76)
        + 61 * g(x - 7 * side, z + 49, 31, 54)
        + 61 * g(x, z + 72, 39, 34)
        + 46 * g(x - 40, z + 89, 33, 24)
    )
    brow = (
        39 * g(x - 73, z - 47 + 0.11 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        43 * g(x - 103, z + 48, 57, 48)
        + 21 * g(x - 111, z + 133, 31, 47)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        34 * g(x, z + 143, 64, 37)
        + 14 * g(x - 16, z + 131, 17, 11)
        + 19 * g(x, z + 164, 43, 12)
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
    p = np.full(x.shape + (3,), (0.624, 0.393, 0.269))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.754, 0.231, 0.141), 0.71)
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
    glaze(x, z + 64, 54, 56, (0.779, 0.279, 0.196), 0.777)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.492, 0.227, 0.183), 1)
    glaze(x, z + 164, 42, 12, (0.737, 0.426, 0.319), 0.84)
    glaze(x, z + 144 - 0.0061 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.743, 0.491, 0.349), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(233):
        a, b = rand(-157, 157), rand(-139, 126)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Porter blush", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (15 if k > 0 else 11) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.166, 0.113, 0.091)), s > 0)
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
    center = cornea(0.485 + 0.007 * s, 0.498)[0] + F * 0.00045
    oval(
        center,
        X * 0.0084,
        Y * 0.00196,
        Z * 0.0084,
        finish("Ink", (0.079, 0.026, 0.009), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.0041, Y * 0.00114, Z * 0.0041, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00117, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 41 + 3 * s - 0.111 * (x - 31) + 13 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(96 * u - 48, -144 + 0.0061 * (96 * u - 48) ** 2, 1.52),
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

white = finish("Snowfall", (0.666, 0.497, 0.317))
moss = finish("Kiln moss", (0.076, 0.063, 0.023))
nickel = finish("Ash silver", (0.461, 0.371, 0.266), 0.77, 0.263)
clay = finish("Clay pot", (0.291, 0.093, 0.037))
green = finish("First spring", (0.267, 0.363, 0.029), 0.031, 0.369)
budgreen = finish("First light", (0.451, 0.517, 0.043), 0.019, 0.287, 0.179)
for j in range(3):
    tube(
        lambda t: facepos(-89 + 178 * t, 96 + j * 13 + 4 * cos(10 * t), 1.61),
        lambda t: 0.00091 * sin(pi * t),
        H,
        blush,
        21,
        4,
    )
for s in sides:
    for j in range(6):
        tube(
            lambda t: facepos(s * (109 + 51 * t), -7 - 5 * j - 6 * j * t, 1.77),
            lambda t: 0.00063 * sin(pi * t),
            H,
            fold,
            14,
            4,
        )
    for j in range(2):
        tube(
            lambda t: facepos(
                s * (52 + 17 * j + 27 * t + 7 * sin(4 * t)), -97 - 73 * t + 11 * j, 2
            ),
            lambda t: 0.00081 * sin(pi * t),
            H,
            blush if j else fold,
            17,
            4,
        )
    p = facepos(s * 39, -94, 6)
    oval(p, 0.006 * X, 0.003 * Y, 0.003 * Z, fold, H)
    for j in range(28):
        p = head + V((s * rand(0.011, 0.094), rand(-0.094, -0.031), 0.129))
        q = head + V((s * rand(0.139, 0.181), rand(-0.111, 0.031), -0.113))
        tube(
            lambda t: p.lerp(q, t)
            + V(
                (
                    0.011 * sin(t * 13 + j),
                    0.012 * cos(t * 13 + j),
                    0.019 * sin(7 * t + j),
                )
            ),
            lambda t: 0.006 * (1 - t**2),
            H,
            white if j % 3 else whisker,
            39,
            5,
        )


def cap(t, v):
    a = v * tau
    b = t * (1.799 - 0.831 * cos(a))
    r = 0.157 + 0.0031 * sin(t * 19 + 3 * a)
    return head + V(
        (r * sin(b) * sin(a), 0.017 - r * sin(b) * cos(a), 0.031 + r * cos(b))
    )


grid(
    23,
    61,
    lambda t, v: (cap(t, v), H, uv(451 + 23 * sin(v * tau), 177 + 32 * t)),
    panel,
    True,
)
tube(lambda t: cap(0.989, t), 0.011, H, whisker, 54)
q = head + V((-0.117, 0.054, -0.011))
for j in [-1, 1]:
    oval(
        q - 0.056 * X + j * 0.016 * Z,
        0.051 * X,
        0.024 * Y,
        0.016 * Z + j * 0.029 * X,
        moss,
        H,
    )
oval(q, 0.041 * X, 0.027 * Y, 0.033 * Z, whisker, H)
for k in [-1, 1]:
    tube(
        lambda t: facepos(
            129 * t - 64, -145 + 0.0049 * (129 * t - 64) ** 2 + k * 9 * sin(pi * t), 4
        ),
        lambda t: 0.0028 * sin(pi * t),
        H,
        finish("Ember smile" + str(k), (0.287, 0.083, 0.051)),
        25,
        7,
    )
tube(
    lambda t: facepos(129 * t - 64, -145 + 0.0049 * (129 * t - 64) ** 2, 5),
    lambda t: 0.00117 * sin(pi * t),
    H,
    fold,
    26,
    5,
)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.271, 0.213, 1.279),
            (0.293, 0.229, 1.411),
            (0.307, 0.233, 1.519),
            (0.261, 0.204, 1.608),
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
        uv(463 + 17 * sin(v * tau), 531 - 79 * u),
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


for i in range(21):
    tube(
        lambda t: jerkin(0.276 + 0.614 * t, i * tau / 21, 0.004),
        0.0024,
        torso,
        leather,
        31,
    )
for i in range(7):
    tube(lambda t: jerkin(0.312 + 0.073 * i, t * tau, 0.004), 0.0031, torso, wood, 61)
for i in range(3):
    tube(lambda t: jerkin(0.184 + 0.061 * i, t * tau, 0.013), 0.023, waist, leather, 48)
    p = jerkin(0.184 + 0.061 * i, 0.19 + i * 0.091, 0.043)
    ring(p, 0.037 * X, 0.024 * Z, 0.007, waist, nickel)
for j in range(3):

    def skirt(t, v):
        a = tau * v
        r = 0.27 + 0.219 * t + 0.017 * sin(21 * a + 3 * t) + 0.031 * j
        return root + V(
            (
                r * sin(a),
                -0.903 * r * cos(a),
                0.137
                - (0.913 - 0.136 * j) * t
                + 0.071 * sin(a) * t
                + 0.022 * sin(7 * a) * t,
            )
        )

    def cw(t, v):
        return mix("Root", "Hem" if cos(v * tau) > 0.527 else "Wrap", ease(t / 0.414))

    grid(
        26,
        149,
        lambda t, v: (
            skirt(t, v),
            cw(t, v),
            uv(529 + 23 * sin(6 * tau * v), [1143, 985, 774][j] + [86, 52, 131][j] * t),
        ),
        panel,
    )
    if j == 2:
        for i in range(37):
            tube(lambda t: skirt(t, i / 37), 0.003, lambda t: cw(t, i / 37), wood, 27)
        for i in range(6):
            for k in range(37):
                arc(
                    [skirt((i + 1) / 6, v / 37) for v in [k, k + 0.5, k + 1]],
                    0.0026,
                    cw((i + 1) / 6, k / 37),
                    leather,
                    6,
                )
w = group("Cloak")


def cloak(t, v):
    a = (v - 0.5) * 4.916
    r = 0.216 + 0.317 * t**0.611 + 0.024 * sin(17 * a + t * 6)
    return V(
        (
            r * sin(a),
            0.081 + 0.913 * r * cos(a),
            1.723 - t * (0.916 + 0.187 * cos(a)) + 0.081 * t * cos(5 * a),
        )
    )


grid(
    37,
    123,
    lambda t, v: (cloak(t, v), w, uv(595 + 32 * sin(3 * tau * v), 378 + 69 * t)),
    panel,
)
for j in range(5):
    tube(lambda t: jerkin(0.694 + 0.027 * j, t * tau, 0.051), 0.033, torso, moss, 58)
p = jerkin(0.741, -0.251, 0.111)
for i in range(7):
    oval(
        p - 0.019 * i * Z,
        0.017 * X,
        0.009 * Y,
        0.033 * (X * sin(i) - Z * cos(i)),
        copper,
        torso,
    )
textile(
    V((-0.269, -0.229, 0.929)),
    0.101 * X,
    0.061 * Y,
    0.119 * Z,
    group("Hem"),
    (362, 753),
)
for s in sides:
    arc(
        [
            rack + s * 0.241 * X,
            head + 0.211 * s * X - 0.111 * Z,
            jerkin(0.661, 0.961 * s, 0.069),
            jerkin(0.313, 0.908 * s, 0.039),
        ],
        0.019,
        torso,
        leather,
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
        lambda u, v: uv(491 + 23 * sin(v * tau), 1149 + 71 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(364 + 23 * sin(v * tau), 1324 + 89 * u)),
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
            313 + 21 * sin(tau * v),
            447 + 79 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (389, 466))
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
        arc(
            [h + 0.029 * X, grip + 0.056 * X + 0.046 * Z, grip + 0.049 * X - 0.014 * Z],
            0.017,
            w,
            skin,
        )
    else:
        arc([h, pot - 0.052 * Z], 0.047, w, skin)
        for j in range(4):
            p = pot + X * (0.031 * j - 0.046)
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
                pot - 0.061 * X + 0.049 * Y,
                pot - 0.047 * X + 0.073 * Y + 0.041 * Z,
            ],
            0.017,
            w,
            skin,
        )
    for j in range(7):
        tube(
            lambda t: sleeve(0.126 + 0.119 * j, t),
            0.013,
            sw(0.126 + 0.119 * j),
            wood if j % 3 else copper,
            27,
        )


def box(c, x, y, z, w, m):
    for u, v, r in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                2,
                2,
                lambda a, b: (c + u * (2 * a - 1) + v * (2 * b - 1) + s * r, w, (a, b)),
                m,
                s < 0,
            )


w = group("Crook")
c = grip + 0.081 * X - 0.127 * Z
arc([c, c - 0.969 * Z], 0.021, w, wood)
tube(
    lambda t: c
    + V((-0.026 * t - 0.009 * sin(39 * t), 0.022 * cos(39 * t), -0.964 * t)),
    0.003,
    w,
    copper,
    89,
    5,
)
ring(c - 0.957 * Z, 0.027 * X, 0.027 * Y, 0.013, w, nickel)


def crook(t):
    return grip + V((0.083 * cos(pi * t), 0, -0.076 + 0.076 * sin(pi * t)))


arc([c, c + 0.051 * Z], 0.033, w, nickel)
tube(crook, 0.029, w, nickel, 37, 9)
for i in range(17):
    bead(crook(i / 16) - 0.029 * Y, 0.004, w, brass)
w = group("Pot")


def vessel(t, v):
    r = 0.061 + 0.031 * t
    return pot + V((r * sin(tau * v), r * cos(tau * v), 0.129 * t))


grid(11, 33, lambda t, v: (vessel(t, v), w, (t, v)), clay)
for j in [0, 0.931]:
    tube(lambda t: vessel(j, t), 0.008, w, leather, 36)
oval(bud, 0.079 * X, 0.079 * Y, 0.011 * Z, wood, w)
tube(lambda t: vessel(t, 0.521 + 0.017 * sin(21 * t)), 0.003, w, sable, 36)
w = group("Cutting")
arc(
    [
        bud - 0.081 * Z,
        bud + 0.046 * Z,
        bud - 0.013 * X + 0.091 * Z,
        bud + 0.041 * X + 0.223 * Z,
    ],
    0.004,
    w,
    green,
)
for s in sides:
    w = group(f"Leaf.{s}")
    for i in range(4):
        a = bud + V((0.009 * i, 0, 0.081 + 0.039 * i))
        b = a + V((s * (0.109 - 0.014 * i), -0.039 * sin(i * 6), 0.067))
        arc([a, b], 0.002, w, green)
        grid(
            26,
            7,
            lambda t, v: (
                a.lerp(b, t)
                + Z * (0.037 + 0.004 * cos(t * 47)) * (v - 0.5) * sin(pi * t),
                w,
                (t, v),
            ),
            budgreen,
        )
w = group("Rack")
for j in [0, -0.537]:
    box(rack + Z * j, 0.391 * X, 0.043 * Y, 0.034 * Z, w, wood)
    for i in range(7):
        ring(
            rack + Z * j + X * (i - 3) * 0.097, 0.042 * X, 0.064 * Y, 0.008, w, leather
        )
for s in sides:
    box(rack + s * 0.369 * X - 0.239 * Z, 0.027 * X, 0.041 * Y, 0.391 * Z, w, leather)
for i in range(7):
    s = 1 if i >= 4 else -1
    w = group(f"Stick.{i}")
    p = rack + X * (i - 3) * 0.097
    q = p + V(((i - 3) * 0.081, 0.013, 0.359 + 0.257 * (1 - abs(i - 3) / 3)))
    arc([p - 0.726 * Z, p, q], 0.023, w, wood if i % 3 else leather, 27, 9)
    ring(q - 0.036 * Z, 0.027 * X, 0.027 * Y, 0.006, w, brass)
    if i in [0, 4]:
        for j in range(9):
            c = q + V((rand(-0.041, 0.041), rand(-0.036, 0.039), rand(-0.029, 0.099)))
            arc([q, c], 0.014, w, leather)
            bead(c, 0.022, w, leather)
    elif i == 1:
        oval(q + 0.017 * Z, 0.047 * X, 0.031 * Y, 0.051 * Z, wood, w)
        arc(
            [q + 0.019 * Z, q - 0.071 * X + 0.046 * Z, q - 0.093 * X],
            lambda t: 0.023 * (1 - t),
            w,
            copper,
        )
        bead(q - 0.027 * Y + 0.037 * Z, 0.008, w, brass)
        for j in range(5):
            arc(
                [q - 0.031 * Y, q + 0.041 * X - 0.019 * Y - (0.11 - 0.013 * j) * Z],
                0.005,
                w,
                copper,
            )
    else:

        def curve(t):
            a = t * (5.87 if i == 6 else 3.361)
            r = 0.073 * (1 - 0.717 * t) if i == 6 else 0.066
            return q + V((s * (0.066 - r * cos(a)), 0, r * sin(a)))

        tube(curve, 0.016 if i == 6 else 0.024, w, leather, 39)
        if i in [2, 5]:
            for k in sides:
                tube(
                    lambda t: curve(t)
                    + 0.024 * Y * sin(t * 24)
                    + 0.021 * k * Z * cos(t * 24),
                    0.004,
                    w,
                    brass,
                    51,
                )
mesh.finish("The cutting")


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
        + -0.317 * gather
        + 0.359 * cast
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
            -0.176
            + 0.061 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            - 0.444 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.109
            + 0.057 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.257 * examine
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
    key("Crook", Q())
    key(
        "Pot",
        Q(
            Y,
            0.043 * breath
            + 0.051 * step
            + 0.081 * gather
            - 0.093 * cast
            + 0.117 * hit
            - 0.051 * exchange,
        ),
    )
    key(
        "Cutting",
        Q(
            Y,
            0.151 * sin(p)
            + 0.217 * step
            - 0.291 * gather
            + 0.341 * cast
            + 0.231 * hit
            - 0.227 * exchange,
        ),
        Z * (0.006 * breath - 0.027 * hit + 0.071 * exchange),
    )
    key(
        "Rack",
        Q(
            Y,
            0.021 * breath
            + 0.061 * step
            - 0.027 * gather
            + 0.096 * cast
            + 0.081 * hit
            - 0.077 * exchange,
        ),
    )
    key(
        "Cloak",
        Q(
            X,
            0.067 * sin(p)
            + 0.173 * step
            + 0.101 * gather
            + 0.237 * cast
            + 0.129 * hit
            - 0.077 * examine,
        ),
    )
    for i in range(7):
        key(
            f"Stick.{i}",
            Q(
                Y,
                0.019 * sin(p + i)
                + 0.027 * step
                + 0.039 * gather
                - 0.041 * cast
                + 0.026 * hit
                - 0.023 * exchange,
            ),
        )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Leaf.{s}",
            Q(
                Y,
                s
                * (
                    0.031 * cos(phase)
                    + 0.117 * step
                    - 0.211 * gather
                    + 0.273 * cast
                    + 0.143 * hit
                    - 0.611 * exchange
                    + 0.127 * bow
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
                    -0.591
                    + 0.029 * sin(phase)
                    - 0.173 * gather
                    + 0.297 * cast
                    - 0.119 * hit
                    - 0.059 * examine,
                    -0.353
                    + 0.13 * step * cos(p)
                    + 0.191 * gather
                    - 0.818 * cast
                    - 0.114 * hit
                    - 0.231 * examine,
                    1.297
                    + 0.029 * breath
                    + 0.056 * step
                    + 0.419 * gather
                    + 0.137 * focus
                    + 0.204 * cast
                    + 0.163 * hit
                    + 0.071 * examine
                    + 0.091 * bow,
                )
            )
            rotation = Q(
                Z,
                -0.076
                + 0.071 * sin(p)
                - 0.111 * gather
                + 0.114 * cast
                + 0.121 * hit
                - 0.074 * examine,
            ) @ Q(
                X,
                -0.123
                + 0.061 * sin(phase)
                + 0.129 * step * cos(p)
                - 0.547 * gather
                - 0.416 * focus
                - 1.253 * cast
                - 0.137 * settle
                - 0.229 * hit
                - 0.233 * exchange
                + 0.097 * bow,
            )
        else:
            target = V(
                (
                    0.511
                    + 0.019 * sin(phase)
                    + 0.087 * gather
                    + 0.131 * cast
                    - 0.094 * hit
                    - 0.297 * examine
                    - 0.117 * bow,
                    -0.431
                    + 0.073 * step * cos(p)
                    - 0.121 * gather
                    + 0.223 * cast
                    - 0.151 * hit
                    - 0.237 * examine
                    - 0.179 * bow,
                    1.331
                    + 0.026 * sin(p)
                    + 0.037 * step
                    + 0.097 * gather
                    - 0.046 * cast
                    + 0.079 * settle
                    + 0.163 * hit
                    + 0.179 * examine
                    + 0.117 * exchange
                    - 0.063 * bow,
                )
            )
            rotation = Q(
                Z,
                0.036 * sin(phase)
                - 0.053 * gather
                + 0.227 * cast
                + 0.139 * hit
                - 0.187 * examine,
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
