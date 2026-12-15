"""Tris Cleary • Night ferryman. Blender 4.3 -- model.glb."""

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
    "Tris Cleary", bpy.data.armatures.new("Chain Divers")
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
rng = random.Random(78636)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.918))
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
    elbow = V((s * 0.451, -0.061, 1.383))
    wrist = V((s * 0.521, -0.316, 1.674)) if s < 0 else V((0.524, -0.342, 1.432))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] - 0.081 * Y
bail = arms[1][2] - 0.095 * Y
pot = bail - 0.214 * Z
bread = root + V((-0.13, -0.269, -0.133))
joint("Oar", grip, grip + 0.261 * Z, "Hand.-1")
joint("Bail", bail, bail - 0.143 * Z, "Hand.1")
joint("Kettle", bail - 0.143 * Z, pot - 0.039 * Z, "Bail")
joint("Apparition", pot + 0.211 * Z, pot + 0.464 * Z, "Kettle")
joint("Bread", bread + 0.171 * Z, bread, "Root")
joint("Wrap", root + 0.217 * Y, root + 0.437 * Y - 0.766 * Z, "Root")
for s in sides:
    p = head + V((s * 0.079, -0.041, -0.07))
    joint(f"Frost.{s}", p, p + s * 0.071 * X - 0.053 * Z, "Head")

mesh.sculpt()
base = Path(__file__).resolve().parents[3]
source = base / "site/factions/chain_divers/tris_cleary.png"
panel = mesh.front = paint(
    "Night ferryman cloth", source if source.exists() else base / source.name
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


skin = finish("Soot shadow", (0.103, 0.041, 0.017))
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
mm = 0.000497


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
    (-269, 79, -71, 104),
    (-246, 97, -42, 143),
    (-211, 136, -39, 161),
    (-151, 148, -21, 174),
    (-111, 152, -17, 192),
    (-77, 179, -11, 211),
    (-45, 181, 1, 216),
    (0, 176, 7, 213),
    (61, 171, 11, 227),
    (121, 169, 22, 221),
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
        27 * g(x, z - 12, 39, 57)
        + 37 * g(x - 7 * side, z + 49, 42, 41)
        + 58 * g(x, z + 74, 41, 27)
        + 48 * g(x - 49, z + 91, 32, 21)
    )
    brow = (
        61 * g(x - 79, z - 47 + 0.16 * (x - 65) - 13 * side, 59, 31)
        - 29 * g(x - 77, z, 49, 33)
        + 19 * g(x - 81, z + 5, 29, 16)
    )
    cheek = (
        53 * g(x - 111, z + 48, 47, 39)
        - 13 * g(x - 119, z + 123, 33, 41)
        + 5 * g(x - 98, z + 29, 57, 9)
    )
    lips = (
        43 * g(x, z + 143, 69, 39)
        + 23 * g(x - 16, z + 131, 26, 14)
        + 27 * g(x, z + 163, 42, 17)
    )
    chin = 36 * g(x, z + 221, 56, 35) - 17 * g(x, z + 191, 57, 13)
    return (
        -(nose + brow + cheek + lips + chin)
        - 5 * side
        + 6 * g(x - 89, z + 33 + 0.004 * (x - 89) ** 2, 37, 9)
        + 7 * g(x - 106, z + 47, 36, 4)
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
    p = np.full(x.shape + (3,), (0.117, 0.051, 0.023))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.156, 0.043, 0.018), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.039, 0.022, 0.014), 0.52)
    glaze(u - 71, z - 25, 57, 21, (0.061, 0.031, 0.013), 0.52)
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
    glaze(x, z + 56, 27, 54, (0.217, 0.074, 0.031), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.081, 0.027, 0.017), 1)
    glaze(x, z + 164, 42, 12, (0.174, 0.074, 0.046), 0.84)
    glaze(x, z + 143 + 0.0021 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.147, 0.061, 0.031), 0.63)
    glaze(u - 78 + 0.323 * (z + 127), z + 128, 7, 49, (0.282, 0.145, 0.131), 0.29)
    for j in range(137):
        a, b = rand(-157, 157), rand(-113, -26)
        r = rand(0.87, 3.37)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    glaze(x, z + 239 - 0.0017 * x**2, 119, 4, (0.271, 0.116, 0.084), 0.581)
    for j in range(4):
        glaze(
            x,
            z - 93 - 19 * j + 0.001 * x * x + 7 * np.sin(x * 0.031),
            91,
            3,
            (0.026, 0.014, 0.006),
            0.747,
        )
    p += noise.normal(0, 0.009, x.shape)[:, :, None]
    return pigment("Salt tears", p, 0.613)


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
            s * (31 + 92 * u), -4 + 4 * u + k * (19 if k > 0 else 11) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.166, 0.116, 0.079)), s > 0)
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
    center = cornea(0.493 + 0.019 * s, 0.531)[0] + F * 0.00045
    oval(
        center,
        X * 0.008,
        Y * 0.00196,
        Z * 0.008,
        finish("Ink", (0.171, 0.071, 0.017), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0024, X * 0.0054, Y * 0.00114, Z * 0.0057, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00113, H, pearl)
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
    lambda u: facepos(96 * u - 48, -143 - 0.0019 * (96 * u - 48) ** 2, 1.52),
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
ring(facepos(-46, -94, 1) - 0.006 * Z, 0.009 * X, 0.011 * Z, 0.00179, H, golden)
for s in sides:
    for j in range(4):
        tube(
            lambda t: facepos(
                s * (87 + 42 * t), -24 - 11 * j + 9 * t + 2 * sin(11 * t + j), 1.3
            ),
            lambda t: 0.0007 * sin(pi * t),
            H,
            tar,
            21,
            5,
        )

ice = finish("Rime", (0.449, 0.621, 0.673), 0.157, 0.133, 0.387)
rust = finish("Old red", (0.166, 0.026, 0.011))
scale = finish("Old kettle", (0.381, 0.09, 0.023), 0.614, 0.261)
ebony = finish("Jet", (0.009, 0.007, 0.006))
web = finish("Hawser", (0.189, 0.137, 0.081))
ghost = finish("Breakfast guest", (0.214, 0.336, 0.394), 0.017, 0.43, 0.327)
breadskin = finish("Crust", (0.311, 0.121, 0.037))
iron = finish("Bilge", (0.053, 0.036, 0.028), 0.659, 0.273)
for s in sides:
    p = head + V((s * 0.079, -0.041, -0.07))
    w = group(f"Frost.{s}")
    oval(p + 0.006 * Z, 0.023 * X, 0.034 * Y, 0.043 * Z, ebony, w)
    for i in range(113):
        q = p + V((s * rand(-0.027, 0.016), rand(-0.047, 0.037), rand(-0.019, 0.036)))
        d = V((s * rand(0.039, 0.093), -0.023, rand(-0.037, 0.017)))

        def curl(t):
            return (
                q
                + d * t
                + V(
                    (
                        0,
                        0.006 * sin(15 * t + i),
                        0.006 * cos(15 * t + i) - 0.037 * sin(2.921 * t),
                    )
                )
            )

        tube(
            curl, lambda t: 0.0049 - 0.0029 * t, w, grey if i % 9 == 0 else ebony, 13, 5
        )
        tube(lambda t: curl(0.911 + 0.136 * t), 0.0021, w, ice, 6, 4)
        if i % 11 == 0:
            a = curl(1)
            arc(
                [a, a - rand(0.019, 0.067) * Z], lambda t: 0.004 * (1 - t), w, ice, 9, 6
            )
o = head + 0.043 * Z + 0.037 * Y


def helmet(t, v):
    a = tau * v
    b = t * (1.821 - 0.571 * cos(a) - 0.246 * sin(a))
    return o + V((0.164 * sin(b) * sin(a), -0.184 * sin(b) * cos(a), 0.164 * cos(b)))


grid(19, 69, lambda t, v: (helmet(t, v), H, (t, v)), scale)
for j in range(2):
    tube(lambda v: helmet(0.924 + 0.076 * j, v), 0.009, H, brass, 69)
for i in range(18):
    bead(helmet(0.851, i / 18), 0.009, H, iron)
for j in range(7):
    tube(lambda t: helmet(0.021 + 0.967 * t, j / 7), 0.003, H, copper, 31)
ring(o + 0.163 * Z, 0.031 * X, 0.031 * Y, 0.008, H, brass)
for s in sides:
    p = o + 0.164 * s * X + 0.017 * Z
    oval(p, 0.021 * X, 0.033 * Y, 0.034 * Z, iron, H)
    ring(p, 0.037 * Y, 0.037 * Z, 0.007, H, copper)
p = o + V((-0.13, -0.116, 0.107))
u = V((0.697, -0.556, 0.464)).normalized()
d = u.cross(Z).normalized()
v = d.cross(u)
oval(p, u * 0.119, v * 0.119, d * 0.009, iron, H)
for j in range(3):
    ring(p + 0.011 * j * d, 0.104 * u, 0.104 * v, 0.011, H, brass, 47)
for i in range(8):
    bead(p + 0.116 * (u * sin(i * tau / 8) + v * cos(i * tau / 8)), 0.009, H, copper)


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
        uv(491 + 24 * sin(v * tau), 631 - 263 * u),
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
        lambda t: jerkin(
            0.907 + 0.023 * sin(9 * tau * t + i * 1.26),
            tau * t,
            0.029 + 0.013 * cos(9 * tau * t + i * 1.26),
        ),
        0.017,
        torso,
        linen,
        137,
        6,
    )
for s in sides:
    p = jerkin(0.916, -0.469, 0.058)
    grid(
        21,
        13,
        lambda t, v: (
            p
            + V(
                (
                    s * t * 0.121 + 0.083 * v,
                    -0.136 * t + 0.013 * sin(23 * v + 3 * t),
                    -0.219 * t + 0.021 * sin(v * 34),
                )
            ),
            torso,
            uv(381 + 28 * v, 271 + 41 * t),
        ),
        panel,
    )
for i in range(3):
    tube(lambda t: jerkin(0.109 + 0.039 * i, tau * t, 0.044), 0.019, waist, tar, 59)
for s in sides:

    def lapel(t, v):
        a = s * (0.589 + v * (pi - 0.589) - 0.147 * t)
        return jerkin(t * 0.833 + 0.103, a, 0.039 + 0.017 * sin(a * 21))

    grid(
        31,
        67,
        lambda t, v: (lapel(t, v), torso, uv(636 + 27 * sin(v * tau), 476 - 139 * t)),
        panel,
        s < 0,
    )
    tube(lambda t: lapel(t, 0), 0.011, torso, rust, 32)

    def coat(t, v):
        a = s * (0.463 + v * (pi - 0.463) + 0.141 * t * (1 - v))
        r = 0.274 + 0.131 * t + 0.019 * sin(23 * a)
        return root + V(
            (
                r * sin(a),
                -0.913 * r * cos(a),
                0.127 - 0.771 * t + 0.061 * sin(7 * a) * t + 0.147 * t * (1 - v),
            )
        )

    grid(
        28,
        83,
        lambda t, v: (
            coat(t, v),
            mix("Root", f"Tail.{s}" if v < 0.5 else "Wrap", ease(t)),
            uv(
                663 + 31 * sin(tau * v) + 9 * cos(t * 13),
                714 + 209 * t + 35 * sin(11 * v),
            ),
        ),
        panel,
        s < 0,
    )
    for i in range(31):
        v = rand(0.03, 0.97)
        p = coat(1, v)
        w = group(f"Tail.{s}" if v < 0.5 else "Wrap")
        arc([p, p - rand(0.009, 0.101) * Z], lambda t: 0.006 * (1 - t), w, rust)
        ring(p, 0.011 * X, 0.011 * Z, 0.004, w, web, 11)
for i in range(27):
    a = tau * i / 27
    c = chest + V((0.264 * cos(a), -0.241 * sin(a) - 0.017, 0.179 + 0.327 * cos(a)))
    u = V((-0.264 * sin(a), -0.241 * cos(a), -0.327 * sin(a))).normalized()
    ring(
        c,
        u * 0.063,
        ((Z if i % 2 else Y).cross(u)).normalized() * 0.029,
        0.013,
        torso,
        iron,
        21,
        8,
    )
w = group("Bread")
for i in range(5):
    q = bread + V((0.023 * i, -0.019, 0.026 * i))
    ring(q, 0.054 * X, 0.047 * Z - 0.016 * Y, 0.021, w, breadskin, 24)
    arc([q, bread + 0.214 * Z], 0.007, w, web)
for i in range(4):
    p = root + V((0.047 * i + 0.043, -0.261, 0.073 - 0.031 * i))
    arc([p, p - 0.151 * Z], 0.007, waist, leather)
    arc([p - 0.154 * Z, p - 0.231 * Z], lambda t: 0.021 + 0.019 * t, waist, brass)
    ring(p - 0.231 * Z, 0.041 * X, 0.041 * Y, 0.004, waist, copper)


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
        lambda u, v: uv(565 + 19 * sin(v * tau), 851 + 184 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(628 + 21 * sin(v * tau), 1223 + 127 * u)),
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
            653 + 18 * sin(tau * v),
            331 + 72 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (329, 367))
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
        arc([h, bail], 0.043, w, skin)
        for i in range(4):
            p = bail + (0.023 * i - 0.034) * X
            arc([p + 0.043 * Z, p - 0.039 * Y, p - 0.041 * Z], 0.014, w, skin)
        arc(
            [h - 0.031 * X, bail - 0.056 * X, bail - 0.017 * X - 0.049 * Y],
            0.017,
            w,
            skin,
        )
    for i in range(4):
        tube(lambda t: sleeve(0.716 + 0.047 * i, t), 0.015, group(lower), rust, 24)

w = group("Oar")
arc([grip - 1.319 * Z, grip + 0.323 * Z], 0.026, w, wood, 21, 11)
for s in sides:

    def blade(t, v):
        r = 0.031 + 0.065 * ease(t * 2.166)
        a = tau * v
        return grip + V(
            (
                r * sin(a),
                0.023 * cos(a),
                (0.069 + 0.28 * t) if s > 0 else (-0.811 - 0.52 * t),
            )
        )

    grid(
        21,
        31,
        lambda t, v: (blade(t, v), w, uv(159 + 47 * sin(v * tau), 1083 + 256 * t)),
        panel,
    )
    tube(lambda v: blade(1, v), 0.007, w, iron, 33)
    for j in range(7):
        tube(lambda v: blade(0.169, v) + s * 0.011 * Z * j, 0.007, w, web, 29)
w = group("Bail")
for s in sides:
    arc(
        [bail, bail + 0.141 * s * X, bail + 0.134 * s * X - 0.143 * Z],
        0.011,
        w,
        scale,
        21,
    )
w = group("Kettle")


def kettle(t, v):
    a = tau * v
    r = 0.109 + 0.027 * sin(pi * t) - 0.044 * t**5
    return pot + V((r * sin(a), r * cos(a), 0.167 * t - 0.071))


grid(21, 49, lambda t, v: (kettle(t, v), w, (t, v)), scale, True)
for z, r in [(-0.071, 0.112), (0.096, 0.073)]:
    oval(pot + z * Z, r * X, r * Y, 0.019 * Z, scale, w, 33, 13)
    ring(pot + z * Z, r * X, r * Y, 0.009, w, iron, 31)
bead(pot + 0.127 * Z, 0.017, w, brass)
arc(
    [
        pot - 0.079 * X,
        pot - 0.159 * X,
        pot - 0.197 * X + 0.076 * Z,
        pot - 0.231 * X + 0.096 * Z,
    ],
    lambda t: 0.036 - 0.014 * t,
    w,
    scale,
    23,
    11,
)
ring(pot - 0.231 * X + 0.096 * Z, 0.026 * Y, 0.026 * Z, 0.006, w, brass)
w = group("Apparition")
p = pot - 0.231 * X + 0.097 * Z
o = pot + 0.169 * X + 0.531 * Z
for i in range(17):
    q = o + V((rand(-0.049, 0.049), rand(-0.049, 0.049), -0.011))
    tube(
        lambda t: p.lerp(q, t)
        + V(
            (
                0.05 * sin(17 * t + i * 0.111),
                0.027 * cos(18 * t + i),
                0.023 * sin(9 * t),
            )
        ),
        lambda t: 0.003 + 0.003 * t,
        w,
        ghost,
        31,
        5,
    )
oval(o, 0.051 * X, 0.044 * Y, 0.071 * Z, ghost, w)
oval(o - 0.024 * Z - 0.041 * Y, 0.021 * X, 0.006 * Y, 0.024 * Z, iron, w)
for s in sides:
    q = o + 0.021 * Z + 0.023 * s * X - 0.039 * Y
    oval(q, 0.012 * X, 0.006 * Y, 0.009 * Z, iron, w)
    bead(q - 0.006 * Y, 0.004, w, ice)
    q = o + 0.149 * s * X - 0.016 * Z
    arc([o - 0.091 * Z, q - 0.071 * Z, q], lambda t: 0.017 - 0.003 * t, w, ghost)
    for i in range(5):
        arc(
            [q, q + 0.019 * (i - 2) * X + 0.061 * Z],
            lambda t: 0.006 - 0.005 * t,
            w,
            ghost,
        )
mesh.finish("The breakfast order")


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
        + -0.296 * gather
        + 0.459 * cast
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
            0.136
            + 0.076 * breath
            - 0.217 * gather
            + 0.269 * cast
            + 0.233 * hit
            + 0.449 * examine
            + 0.136 * bow,
        )
        @ Q(
            X,
            -0.063
            + 0.037 * sin(p)
            + 0.131 * focus
            - 0.231 * cast
            - 0.117 * hit
            + 0.143 * examine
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
    key("Oar", Q())
    key("Bail", Q())
    key(
        "Bread",
        Q(
            Y,
            0.063 * breath
            + 0.157 * step
            - 0.161 * gather
            + 0.233 * cast
            + 0.091 * hit
            + 0.213 * exchange,
        ),
    )
    key(
        "Kettle",
        Q(
            X,
            0.051 * breath
            + 0.124 * step * cos(p)
            - 0.113 * gather
            + 0.337 * cast
            + 0.216 * hit
            - 0.179 * exchange,
        ),
    )
    key(
        "Apparition",
        Q(
            Z,
            0.217 * breath
            + 0.071 * step
            - 0.731 * gather
            + 0.611 * cast
            + 0.516 * hit
            - 1.174 * examine,
        ),
        Z
        * (
            0.039 * sin(p)
            + 0.073 * gather
            + 0.161 * cast
            + 0.043 * step
            + 0.064 * hit
            + 0.184 * exchange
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
            f"Frost.{s}",
            Q(
                Y,
                s
                * (
                    0.116 * sin(phase)
                    + 0.176 * step
                    + 0.217 * gather
                    - 0.211 * cast
                    + 0.246 * hit
                    + 0.26 * examine
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            target = V(
                (
                    -0.571
                    + 0.036 * sin(phase)
                    - 0.139 * gather
                    + 0.269 * cast
                    - 0.181 * hit
                    + 0.131 * examine,
                    -0.387
                    + 0.129 * step * cos(p)
                    + 0.339 * gather
                    - 0.827 * cast
                    - 0.136 * hit
                    - 0.086 * examine,
                    1.679
                    + 0.046 * sin(phase)
                    + 0.093 * step
                    + 0.214 * gather
                    - 0.116 * cast
                    - 0.066 * hit
                    + 0.063 * examine
                    - 0.031 * bow,
                )
            )
            rotation = Q(
                Y,
                -0.087
                + 0.039 * sin(phase)
                - 0.287 * gather
                + 0.149 * cast
                + 0.131 * hit
                + 0.061 * examine,
            ) @ Q(
                X,
                0.039
                + 0.057 * breath
                + 0.093 * step
                - 0.591 * gather
                + 1.663 * cast
                + 0.313 * hit
                + 0.129 * examine
                + 0.119 * bow,
            )
        else:
            target = V(
                (
                    0.561
                    + 0.024 * sin(phase)
                    - 0.127 * gather
                    + 0.139 * cast
                    - 0.113 * hit
                    - 0.219 * examine,
                    -0.363
                    - 0.103 * step * cos(p)
                    - 0.179 * gather
                    + 0.377 * cast
                    - 0.119 * hit
                    - 0.316 * examine
                    - 0.163 * bow,
                    1.431
                    + 0.049 * sin(p)
                    + 0.039 * step
                    + 0.146 * gather
                    - 0.121 * cast
                    + 0.076 * settle
                    + 0.176 * hit
                    + 0.243 * examine
                    + 0.061 * exchange
                    - 0.13 * bow,
                )
            )
            rotation = Q(
                Z,
                0.051 * sin(phase)
                - 0.197 * gather
                + 0.166 * cast
                + 0.146 * hit
                - 0.157 * examine,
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
