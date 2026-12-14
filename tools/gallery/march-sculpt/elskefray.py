"""Elske Fray • Former towel girl. Blender 4.3 -- model.glb."""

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
    "Elske Fray", bpy.data.armatures.new("Washhouse Kin")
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
rng = random.Random(15379)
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
    elbow = V((s * 0.439, -0.093, 1.326))
    wrist = V((s * 0.519, -0.341, 1.567)) if s < 0 else V((0.521, -0.309, 1.654))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.086 * Y
joint("Paddle", grip, grip + 0.467 * Z, "Hand.-1")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
joint(
    "Keys",
    root + 0.147 * X - 0.191 * Y + 0.043 * Z,
    root + 0.157 * X - 0.257 * Y - 0.131 * Z,
    "Root",
)
joint(
    "Braid",
    head - 0.127 * X - 0.163 * Y - 0.247 * Z,
    head - 0.127 * X - 0.239 * Y - 0.741 * Z,
    "Chest",
)
for s in sides:
    p = V((0.243 * s, 0, 1.621))
    q = V((0.671 * s, 0.139, 1.561))
    joint(f"Mantle.{s}", p, q, "Chest")
    joint(f"Pleat.{s}", q, q + 0.331 * s * X, f"Mantle.{s}")
knock = V((0.782, 0.159, 1.557))
joint("Knock", knock, knock + 0.128 * X, "Pleat.1")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/the_afterward/elske_fray.png"
panel = mesh.front = paint(
    "Former towel girl cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.389, 0.199, 0.117))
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
mm = 0.000507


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
    (-211, 149, -45, 163),
    (-151, 171, -35, 174),
    (-111, 176, -29, 193),
    (-77, 187, -11, 211),
    (-45, 189, 1, 219),
    (0, 172, 7, 218),
    (61, 181, 17, 227),
    (121, 184, 23, 221),
    (171, 169, 29, 197),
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
        43 * g(x, z - 12, 23, 76)
        + 44 * g(x - 7 * side, z + 49, 31, 54)
        + 43 * g(x, z + 74, 34, 26)
        + 36 * g(x - 37, z + 91, 31, 19)
    )
    brow = (
        56 * g(x - 73, z - 49 + 0.18 * (x - 65) + 9 * side, 62, 24)
        - 26 * g(x - 77, z, 49, 33)
        + 16 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        43 * g(x - 101, z + 48, 49, 39)
        + 19 * g(x - 111, z + 133, 31, 47)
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
    p = np.full(x.shape + (3,), (0.627, 0.413, 0.311))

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
    for j in range(393):
        a, b = rand(-157, 157), rand(-113, -26)
        r = rand(0.87, 3.37)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Washhouse freckles", p, 0.613)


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
    center = cornea(0.485 + 0.007 * s, 0.603)[0] + F * 0.00045
    oval(
        center,
        X * 0.008,
        Y * 0.00196,
        Z * 0.008,
        finish("Ink", (0.074, 0.021, 0.009), 0.09, 0.211),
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

copperlock = finish("Wet auburn", (0.093, 0.019, 0.003), 0.116, 0.331)
strand = finish("Chestnut", (0.164, 0.032, 0.009), 0.073, 0.271)
linen = finish("Line dried", (0.441, 0.302, 0.199))
knuckle = finish("Inside the fold", (0.349, 0.111, 0.089), 0.033, 0.467)
iron = finish("Wash iron", (0.071, 0.033, 0.014), 0.539, 0.329)
p = facepos(0, -151, 4)
oval(p, 0.021 * X, 0.004 * Y, 0.0046 * Z, fold, H, 23)
for j in range(6):
    oval(
        p + V((0.005 * j - 0.013, -0.002, 0.002)),
        0.0024 * X,
        0.0026 * Y,
        0.0016 * Z,
        linen,
        H,
        11,
    )
for j in range(3):
    tube(
        lambda t: facepos(-77 + 154 * t, 96 + j * 16 + 4 * cos(9 * t), 1.16),
        lambda t: 0.00053 * sin(pi * t),
        H,
        blush,
        17,
        4,
    )
oval(head + 0.059 * Z + 0.036 * Y, 0.101 * X, 0.096 * Y, 0.097 * Z, copperlock, H)
for s in sides:
    for i in range(46):
        p = head + V((s * rand(0.001, 0.016), rand(-0.091, 0.016), rand(0.107, 0.139)))
        q = head + V((s * rand(0.091, 0.114), -0.037, 0.063))
        v = head + V((s * rand(0.069, 0.114), rand(0.059, 0.114), -0.069))
        arc(
            [p, p.lerp(q, 0.39) + 0.036 * Z - 0.011 * Y, q, v],
            lambda t: 0.0051 - 0.003 * t,
            H,
            copperlock if i % 3 else strand,
            29,
            5,
        )
    for i in range(11):
        p = head + V((s * 0.091, rand(-0.076, -0.011), 0.066))
        tube(
            lambda t: p
            + V((s * 0.011 * sin(17 * t + i) + 0.021 * s * t, 0.029 * t, -0.217 * t)),
            lambda t: 0.003 * (1 - t),
            H,
            copperlock,
            31,
            4,
        )
for j in range(6):

    def braid(t):
        a = 41 * t + j * tau / 3 + 0.267 * (j > 2)
        return path(
            [
                head + 0.093 * Y,
                head - 0.113 * X - 0.113 * Z,
                head - 0.116 * X - 0.204 * Y - 0.291 * Z,
                root - 0.104 * X - 0.231 * Y + 0.241 * Z,
                root - 0.149 * X - 0.329 * Y - 0.373 * Z,
            ],
            t,
        ) + V((0.031 * cos(a), 0.022 * sin(2 * a), 0.024 * sin(a)))

    tube(
        braid,
        lambda t: (0.024 if j < 3 else 0.017) * (1 - t**3),
        lambda t: mix("Chest", "Braid", ease((t - 0.429) / 0.21)),
        copperlock if j % 2 else strand,
        126,
        8,
    )
oval(
    head + 0.087 * Y - 0.014 * Z, 0.086 * X, 0.061 * Y, 0.117 * Z, copperlock, H, 26, 13
)
for j in range(51):
    a = rand(-1.626, 1.626)
    q = head + V((0.091 * sin(a), 0.039 + 0.061 * cos(a), 0.077))
    v = head + V((-0.079 + 0.017 * sin(2 * a), 0.087, -0.131))
    tube(
        lambda t: q.lerp(v, t)
        + V((0.021 * sin(a) + 0.011 * sin(17 * t + j), 0.073, 0.016 * sin(t * 11 + j)))
        * sin(pi * t),
        lambda t: 0.007 * (1 - t * t),
        H,
        copperlock if j % 3 else strand,
        18,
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
        uv(577 + 19 * sin(v * tau), 503 - 149 * u),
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


for i in range(5):
    tube(
        lambda t: jerkin(0.184 + 0.029 * i, 0.39 * i + t * tau, 0.01),
        0.019,
        waist,
        linen if i % 3 else leather,
        49,
    )
tube(lambda t: jerkin(0.849, t * tau, 0.009), 0.011, torso, linen, 51)
for s in sides:
    for j in range(5):
        p = jerkin(0.731 - 0.061 * j, 0.111 * s, 0.011)
        q = jerkin(0.718 - 0.061 * j, -0.111 * s, 0.011)
        arc([p, p.lerp(q, 0.5) + F * 0.013, q], 0.003, torso, linen)
for j in range(4):

    def cloth(t, v):
        a = tau * v if j == 0 else (v - 0.5) * (2.414 + 0.131 * j)
        r = (
            0.261
            + (0.161 + 0.039 * j) * t
            + 0.021 * sin(21 * a - t * 3)
            + 0.011 * cos(32 * a + 7 * t)
        )
        return root + V(
            (
                r * sin(a),
                -0.872 * r * cos(a),
                0.161
                - (0.983 - 0.121 * j) * t
                + 0.044 * t * cos(7 * a)
                + 0.014 * sin(3 * a)
                + 0.117 * t * sin(2 * a + 0.51 * j) * (j > 0),
            )
        )

    def cw(t, v):
        a = tau * v if j == 0 else (v - 0.5) * (2.414 + 0.131 * j)
        return mix("Root", "Hem" if j or cos(a) > 0.531 else "Wrap", ease(t / 0.467))

    grid(
        33,
        139 if not j else 89,
        lambda t, v: (
            cloth(t, v),
            cw(t, v),
            uv(
                (334 + 13 * sin(4 * tau * v)) if not j else 537 + 59 * sin(4 * v * tau),
                861 + 353 * t - 61 * j,
            ),
        ),
        panel,
    )
    for i in range(67):
        arc(
            [cloth(1, i / 67), cloth(1, (i + 1) / 67)],
            0.005,
            cw(1, i / 67),
            linen if j else tar,
            4,
            4,
        )
w = group("Keys")
p = root + V((0.174, -0.247, 0.043))
arc([p + Z * 0.093, p], 0.017, w, leather)
ring(p, X * 0.061, Z * 0.059, 0.008, w, iron)
for i in range(6):
    q = p + V((0.017 * i - 0.042, 0.013 * cos(i), -0.061 + 0.01 * sin(i)))
    d = V((0.026 * i - 0.071, -0.091, rand(-0.209, -0.101)))
    ring(q, 0.013 * Y, 0.016 * Z, 0.004, w, brass)
    arc([q, q + d], 0.007, w, iron)
    arc([q + 0.901 * d, q + 0.901 * d + 0.022 * X], 0.007, w, brass)
# A hidden hand presses the front pleat at the second knock. Broad radial folds swing from each shoulder.
for s in sides:

    def pleat(t, v):
        a = (v - 0.5) * 3.071
        r = t * (0.816 + 0.136 * sin(2 * a) + 0.041 * sin(51 * v)) + 0.047
        return V(
            (
                s * (0.196 + r * cos(a) + 0.157 * t),
                (0.197 + 0.109 * sin(75 * v) + 0.017 * cos(151 * v)) * t + 0.031,
                1.622 + 0.871 * r * sin(a) - 0.166 * t,
            )
        )

    def weight(t, v):
        w = mix(f"Mantle.{s}", f"Pleat.{s}", ease((t - 0.411) / 0.29))
        if s > 0:
            q = pleat(t, v) - knock
            lift = 0.53 * exp(-((q.x / 0.107) ** 2 + (q.z / 0.103) ** 2))
            return [(name, v * (1 - lift)) for name, v in w] + [("Knock", lift)]
        return w

    grid(
        34,
        177,
        lambda t, v: (
            pleat(t, v),
            weight(t, v),
            uv(221 + 64 * sin(7 * v), 211 + 391 * t),
        ),
        panel,
    )
    for j in range(12):
        v = 0.064 + j / 12
        tube(lambda t: pleat(t, v), 0.0037, lambda t: weight(t, v), knuckle, 29, 5)
w = group("Knock")
oval(knock, 0.069 * X, 0.036 * Y, 0.054 * Z, knuckle, w)
for j in range(5):
    p = knock + (0.023 * j - 0.046) * Z
    q = p + V((-0.041, -0.036, 0.013))
    arc([p, q, q - 0.051 * X + 0.021 * Z + 0.016 * Y], 0.013, w, knuckle)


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
        lambda u, v: uv(355 + 11 * sin(v * tau), 941 + 183 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(383 + 19 * sin(v * tau), 1327 + 53 * u)),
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
            614 + 11 * sin(tau * v),
            417 + 39 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (586, 424))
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
        q = h + 0.071 * Z
        oval(q, 0.027 * X, 0.047 * Y, 0.074 * Z, skin, w)
        arc(
            [h - 0.011 * Y, q - 0.061 * Y, q - 0.031 * X - 0.073 * Y + 0.054 * Z],
            0.014,
            w,
            skin,
        )
        for j in range(4):
            p = q + (0.023 * j - 0.031) * Y + 0.037 * Z
            b = p - 0.019 * X + (0.077 - 0.006 * j) * Z
            arc(
                [
                    p,
                    p - 0.019 * Y + 0.047 * Z,
                    b - 0.011 * Y,
                    b - 0.027 * X - 0.007 * Z + 0.004 * j * Y,
                ],
                lambda t: 0.0117 - 0.0031 * t,
                w,
                skin,
            )
    for j in range(4):
        tube(lambda t: sleeve(0.687 + 0.043 * j, t), 0.018, group(lower), linen, 27, 6)

w = group("Paddle")
arc([grip - 1.216 * Z, grip + 0.159 * Z], 0.022, w, wood)
for p in [grip - 0.217 * Z, grip + 0.107 * Z, grip - 1.196 * Z]:
    ring(p, 0.024 * X, 0.024 * Y, 0.004, w, iron)


def blade(t, v):
    a = v * tau
    r = mesh.smooth([0.017, 0.061, 0.076, 0.081, 0.084, 0.086, 0.079, 0.003], t * 7)
    return grip + V((r * sin(a), 0.022 * cos(a), 0.131 + 0.371 * t))


grid(
    33,
    29,
    lambda t, v: (blade(t, v), w, uv(197 + 37 * sin(v * tau), 274 - 239 * t)),
    panel,
)
for j in range(119):
    p = blade(rand(0.041, 0.903), rand(0, 1))
    bead(p, rand(0.001, 0.004), w, linen if j % 2 else leather)
mesh.finish("The second knock")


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
        + -0.379 * gather
        + 0.361 * cast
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
    glance = Q(
        Z,
        -0.094
        + 0.074 * breath
        - 0.217 * gather
        + 0.269 * cast
        + 0.233 * hit
        - 0.635 * examine
        + 0.136 * bow,
    ) @ Q(
        X,
        -0.109
        + 0.057 * sin(p)
        + 0.131 * focus
        - 0.231 * cast
        - 0.117 * hit
        + 0.329 * examine
        - 0.147 * exchange
        + 0.319 * bow,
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
    key("Head", glance)
    key("Paddle", Q())
    key(
        "Keys",
        Q(
            Y,
            0.161 * sin(p)
            + 0.316 * step * cos(p)
            + 0.317 * gather
            - 0.321 * cast
            + 0.419 * hit
            - 0.237 * exchange,
        ),
    )
    key(
        "Braid",
        Q(
            Y,
            0.063 * breath
            + 0.121 * step
            + 0.113 * gather
            - 0.143 * cast
            + 0.171 * hit
            - 0.116 * exchange
            - 0.147 * bow,
        ),
    )
    rap = cue(4, 11, 12, 17) + cue(19, 26, 27, 36)
    key(
        "Knock",
        Q(
            X,
            0.146 * breath
            + 0.261 * step
            + 0.116 * gather
            - 0.291 * cast
            + 0.333 * hit
            + 0.311 * examine
            + 0.163 * bow,
        ),
        F * (0.154 * rap + 0.011 * breath + 0.076 * exchange),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.873 * s
        key(
            f"Mantle.{s}",
            Q(
                Y,
                s
                * (
                    0.074 * cos(phase)
                    + 0.086 * step
                    - 0.137 * gather
                    + 0.196 * cast
                    + 0.227 * hit
                    - 0.121 * exchange
                    + 0.177 * bow
                ),
            ),
        )
        key(
            f"Pleat.{s}",
            Q(
                Z,
                s
                * (
                    0.096 * cos(phase)
                    + 0.211 * step
                    + 0.294 * gather
                    - 0.439 * cast
                    + 0.117 * hit
                    - 0.269 * exchange
                    + 0.119 * bow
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
                    -0.509
                    + 0.024 * sin(phase)
                    - 0.169 * gather
                    + 0.217 * cast
                    - 0.107 * hit
                    + 0.119 * examine,
                    -0.339
                    + 0.079 * step * cos(p)
                    + 0.137 * gather
                    - 0.679 * cast
                    - 0.131 * hit
                    - 0.189 * examine,
                    1.556
                    + 0.027 * sin(phase)
                    + 0.071 * step
                    + 0.249 * gather
                    - 0.083 * cast
                    - 0.099 * hit
                    + 0.199 * examine
                    - 0.044 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.031
                + 0.061 * sin(phase)
                - 0.313 * gather
                + 0.079 * cast
                + 0.093 * hit
                + 0.139 * examine,
            ) @ Q(
                X,
                0.021
                + 0.084 * breath
                + 0.119 * step
                - 0.611 * gather
                + 1.419 * cast
                + 0.173 * hit
                + 0.051 * examine
                + 0.181 * bow,
            )
        else:
            target = (
                chest
                + turn @ (head - chest + glance @ V((0.161, -0.011, -0.139)))
                + V(
                    (
                        0.012 * breath
                        + 0.071 * step
                        + 0.313 * cast
                        + 0.176 * hit
                        + 0.206 * exchange,
                        -0.047
                        - 0.139 * step
                        - 0.317 * cast
                        - 0.191 * hit
                        - 0.266 * exchange,
                        -0.169 * step - 0.471 * cast - 0.136 * hit - 0.139 * exchange,
                    )
                )
            )
            rotation = (
                turn
                @ glance
                @ Q(
                    X,
                    -0.011
                    + 0.114 * step
                    + 0.737 * cast
                    + 0.311 * hit
                    + 0.183 * exchange,
                )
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
