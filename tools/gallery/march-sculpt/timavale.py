"""Tima Vale • Twice-Born. Blender 4.3 -- model.glb."""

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
    "Tima Vale", bpy.data.armatures.new("Charnel Night")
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
rng = random.Random(172136)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.952))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.136, -0.061, 0.578))
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.197, 0, 1.645))
    elbow = V((s * 0.357, 0.033, 1.339))
    wrist = V((s * 0.327, -0.147, 1.021)) if s < 0 else V((0.365, -0.159, 1.032))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
loop = V((0.149, -0.173, 1.214))
end = V((0.193, -0.277, 0.955))
joint("Loop", loop, end, "Root")
joint("Ribbon", end, end - 0.19 * Z, "Loop")
joint("Cape", V((0, 0.067, 1.699)), V((0, 0.297, 1.396)), "Chest")
for s in sides:
    p = arms[s][1].lerp(arms[s][-1], 0.931)
    joint(f"Lace.{s}", p, p - 0.074 * Z, f"Forearm.{s}")
    p = V((s * 0.206, 0.027, 1.658))
    joint(f"Wing.{s}", p, p + V((0.119 * s, 0.071, -0.381)), f"Arm.{s}")
    for area, z in [("Fold", 0.651), ("Edge", 0.284)]:
        p = V((0.169 * s, 0, z))
        joint(f"{area}.{s}", p, p - 0.154 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Pale flax",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/charnel-households/tima-vale-twice-born-v1.png",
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
    return (x / 571, 1 - y / 856)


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


skin = finish("Soot shadow", (0.411, 0.258, 0.199))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.022, 0.014, 0.011))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000481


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
    (-281, 1, -148, 0.5),
    (-271, 46, -115, 81),
    (-242, 83, -71, 128),
    (-198, 118, -36, 163),
    (-153, 142, -13, 179),
    (-112, 158, -4, 183),
    (-72, 169, 2, 197),
    (-33, 174, 4, 193),
    (0, 172, 9, 193),
    (68, 176, 11, 199),
    (121, 175, 17, 193),
    (173, 164, 21, 187),
    (217, 145, 21, 165),
    (254, 104, 23, 121),
    (283, 1, 29, 1),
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
    side = x / 172
    x = abs(x)
    bridge = (
        34 * g(x, z - 5, 19, 63)
        + 52 * g(x, z + 47, 24, 51)
        + 49 * g(x, z + 79, 19, 21)
        + 24 * g(x - 26, z + 86, 17, 13)
    )
    socket = (
        27 * g(x - 75, z - 37 - 4 * side, 49, 19)
        - 24 * g(x - 84, z, 44, 31)
        + 13 * g(x - 79, z + 4, 31, 21)
    )
    cheek = 29 * g(x - 112, z + 48, 54, 43) - 9 * g(x - 113, z + 136, 31, 57)
    lips = (
        28 * g(x, z + 152, 61, 54)
        + 13 * g(x - 14, z + 132, 19, 9)
        + 18 * g(x, z + 157, 34, 12)
    )
    chin = 16 * g(x, z + 217, 48, 39) - 7 * g(x, z + 187, 38, 13)
    return -(bridge + socket + cheek + lips + chin) + 2.1 * side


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
    p = np.full(x.shape + (3,), (0.771, 0.608, 0.522))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 101, z + 57, 53, 51, (0.674, 0.396, 0.301), 0.71)
    glaze(u - 82, z + 19, 49, 28, (0.382, 0.214, 0.181), 0.63)
    glaze(u - 71, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.77)
    glaze(
        u - 69,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.104, 0.081, 0.071),
        0.94,
    )
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.33)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.468, 0.208, 0.189), 1)
    glaze(x, z + 164, 42, 12, (0.793, 0.474, 0.409), 0.84)
    glaze(x, z + 143 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    glaze(x + 86 - 0.27 * z, z + 41, 6, 31, (0.401, 0.202, 0.149), 0.32)
    for j in range(243):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Cold dawn", p, 0.613)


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
            s * (39 + 83 * u), -4 + 8 * u + k * (13 if k > 0 else 10) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.163, 0.132, 0.119)), s > 0)
    for k in [-1, 1]:
        tube(
            lambda u: lid(u, k),
            lambda u: (0.00198 if k > 0 else 0.00091) * sin(pi * u) ** 0.55,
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
    center = cornea(0.494 + 0.048 * s, 0.513)[0] + F * 0.00045
    oval(
        center,
        X * 0.0078,
        Y * 0.0027,
        Z * 0.0073,
        finish("Blue ash", (0.121, 0.137, 0.139), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00111, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 34 + 4.1 * s + 11 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(104 * u - 52, -143 - 0.0016 * (104 * u - 52) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (39 + 83 * u), -4 + 8 * u + 12 * sin(pi * u), 2)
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


# The hair is twisted away from a shallow central part. Two plaits
# cross behind each ear, one winding beneath the bun at the nape.
def cap(t, v):
    a = tau * v
    phi = (0.784 + 0.833 * (1 - cos(a)) + 0.071 * cos(5 * a)) * (1 - t)
    return head + V(
        (0.105 * sin(phi) * sin(a), 0.012 - 0.126 * sin(phi) * cos(a), 0.157 * cos(phi))
    )


grid(27, 64, lambda t, v: (cap(t, v), H, (t, v)), hair)
bun = head + V((0, 0.129, -0.044))
oval(bun, 0.078 * X, 0.064 * Y, 0.071 * Z, hair, H, 27, 17)
glint = finish("Burnished chestnut", (0.112, 0.067, 0.041))
for s in sides:
    for j in range(77):
        v = j / 76
        a = cap(0.134 + 0.833 * v, s * 0.004)
        b = cap(0.11 + 0.601 * v, s * 0.129) + V((s * 0.014, -0.004, 0.018))
        c = cap(0.061 + 0.363 * v, s * 0.267) + V((s * 0.014, 0.021, 0.008))
        d = bun + V((s * rand(0.039, 0.083), rand(0.011, 0.036), rand(-0.027, 0.044)))

        def wave(t):
            return path([a, b, c, d, bun + Y * 0.054 - Z * 0.036], t) + V(
                (
                    sin(29 * t + 0.451 * j) * 0.003,
                    cos(18 * t + 0.137 * j) * 0.004,
                    sin(21 * t + 0.543 * j) * 0.006,
                )
            )

        tube(
            wave,
            lambda t: (0.0029 if j % 4 else 0.0061) * sin(t * pi) ** 0.466 + 0.0007,
            H,
            [hair, sable, tar, hair, hair, glint if j % 5 else tar][j % 6],
            31,
            5,
        )
    for j in range(3):

        def braid(t):
            u = path(
                [
                    head + V((s * 0.037, -0.057, 0.134)),
                    head + V((s * 0.099, -0.011, 0.092)),
                    head + V((s * 0.087, 0.076, 0.029)),
                    bun + Y * 0.043 + X * s * 0.043,
                    bun - X * s * 0.033 + Y * 0.057,
                ],
                t,
            )
            return u + V(
                (
                    cos(t * 47 + tau * j / 3) * 0.009,
                    sin(t * 47 + tau * j / 3) * 0.007,
                    0.007 * sin(t * 39 + j),
                )
            )

        tube(braid, 0.0084, H, [tar, hair, sable][j], 67, 6)
    for j in range(71):
        t = j / 70
        a = cap(t * 0.749, s * 0.077)
        b = cap(t * 0.513, s * 0.149) + X * s * 0.014
        c = cap(t * 0.404, s * 0.313) + X * s * 0.017
        d = cap(t * 0.184, s * 0.481) + Y * 0.012
        arc(
            [a, b, c, d, bun],
            0.0044 if j % 3 else 0.0028,
            H,
            [hair, tar, sable][j % 3],
            23,
            5,
        )
    for j in range(12):
        a = cap(0.116, s * 0.092) + s * 0.011 * X
        b = head + V(
            (s * rand(0.065, 0.095), rand(-0.071, -0.059), rand(-0.011, 0.049))
        )
        c = head + V(
            (s * rand(0.059, 0.098), rand(-0.077, -0.045), rand(-0.127, -0.049))
        )
        tube(
            lambda t: path([a, b, c], t) + 0.005 * X * sin(t * 13 + j),
            lambda t: 0.00164 * (1 - t),
            H,
            [hair, tar][j % 2],
            18,
            5,
        )
# A fan of parallel locks runs continuously across the back of the head.
for i in range(69):
    v = 0.288 + 0.426 * i / 68

    def brushed(t):
        u = v + 0.013 * sin(t * 8 + i * 0.074)
        p = cap(0.952 - 0.864 * t, u)
        return p + (p - head).normalized() * (0.004 + 0.003 * sin(i + 21 * t))

    tube(
        brushed,
        lambda t: 0.0047 * sin(pi * t) ** 0.327 + 0.00041,
        H,
        [sable, tar, hair, hair][i % 4],
        23,
        5,
    )
for j in range(29):
    a = tau * j / 29
    ring(
        bun,
        Y * 0.068,
        (X * cos(a) + Z * sin(a)) * 0.073,
        0.0026,
        H,
        [hair, sable, tar][j % 3],
        21,
        5,
    )
for s in sides:
    for j in range(27):
        a = cap(0.138 + 0.63 * j / 27, s * 0.004)
        b = cap(0.097 + 0.366 * j / 27, s * 0.116) + V((0.011 * s, -0.006, 0.007))
        c = head + V((0.095 * s, -0.028 + 0.019 * j / 27, 0.019 + 0.063 * j / 27))
        d = head + V((s * 0.076, 0.054, -0.042 + 0.049 * j / 27))
        tube(
            lambda t: path([a, b, c, d], t)
            + V(
                (
                    0.004 * sin(18 * t + j),
                    0.006 * cos(13 * t + j),
                    0.003 * sin(17 * t + j),
                )
            ),
            lambda t: 0.0023 * (1 - t) ** 0.43,
            H,
            [hair, sable, tar][j % 3],
            26,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.213, 0.144, 0.999),
            (0.211, 0.14, 1.087),
            (0.159, 0.124, 1.279),
            (0.185, 0.145, 1.411),
            (0.196, 0.133, 1.519),
            (0.191, 0.132, 1.608),
            (0.177, 0.121, 1.683),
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
        uv(256 + 16 * sin(v * tau), 209 - 13 * u),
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
                (0.079 - 0.021 * t) * sin(tau * v),
                0.007 - (0.077 - 0.019 * t) * cos(tau * v),
                0.211 * t - 0.306,
            )
        ),
        torso,
        (t, v),
    ),
    skin,
)


# Dyed checks in the oldest bodice, then plain woven blue for the
# inherited shawl and apron. The flax beneath uses a painting swatch.
y, x = np.mgrid[0:512, 0:512]
weave = (
    0.015 * np.sin(x * 2.181)
    + 0.013 * np.sin(y * 2.187)
    + noise.normal(0, 0.013, x.shape)
)
stripe = ((x % 47 < 17) | (y % 56 < 22)) * 0.043 + ((x % 47 < 5) | (y % 56 < 4)) * 0.037
slub = (np.sin(x * 0.062) + np.sin(y * 0.021)) * 0.008
indigo = pigment(
    "Hand dyed indigo", np.array((0.079, 0.119, 0.177)) + (weave + slub)[:, :, None]
)
calico = pigment(
    "Burnt umber check", np.array((0.304, 0.189, 0.141)) + (weave - stripe)[:, :, None]
)
flax = finish("Flax sewing thread", (0.411, 0.331, 0.244))
blue = finish("Worn selvedge", (0.054, 0.078, 0.114))
patch = finish("Visible repairs", (0.148, 0.113, 0.089))


def darn(fn, w):
    grid(
        11,
        11,
        lambda t, v: (fn(t, v), w(t, v), (0.44 + 0.213 * v, 0.39 + 0.166 * t)),
        patch,
    )
    for j in range(13):
        t = 0.024 + j * 0.078
        tube(
            lambda v: fn(t, v),
            0.0011,
            lambda v: w(t, v),
            flax if j % 2 else welt,
            12,
            4,
        )
        tube(
            lambda u: fn(u, t), 0.0013, lambda u: w(u, t), welt if j % 2 else tar, 12, 4
        )
    for j in range(4):
        stitch(
            lambda a: fn(a, j) if j < 2 else fn(j - 2, a),
            lambda a: w(a, j) if j < 2 else w(j - 2, a),
            flax,
            9,
            0.0019,
        )


def vest(u, v):
    a = tau * v
    t = 0.196 + u * (0.647 - 0.116 * cos(a))
    return jerkin(t, a, 0.018)


grid(36, 79, lambda t, v: (vest(t, v), torso, (v * 1.231, t)), calico)
for t in [0, 1]:
    tube(lambda v: vest(t, v), 0.007, torso, tar, 67)
    stitch(lambda v: vest(0.98 if t else 0.021, v), torso, welt, 59)
for j in range(7):
    t = 0.069 + j * 0.133
    p = vest(t, 0) + F * 0.011
    if j == 0:
        tube(lambda v: vest(v, 0.009), 0.003, torso, tar, 23)
    arc([p - 0.023 * X, p + 0.018 * X], 0.003, torso, tar)
    bead(p, 0.006, torso, brass)
darn(
    lambda t, v: vest(0.099 + t * 0.189, 0.044 + 0.028 * v) + F * 0.003,
    lambda t, v: torso,
)
for s in sides:
    arc(
        [
            V((s * 0.111, -0.068, 1.722)),
            V((s * 0.073, -0.161, 1.632)),
            V((s * 0.013, -0.193, 1.563)),
        ],
        0.012,
        torso,
        panel,
        19,
        8,
        sampled(249, 184, 14, 22),
    )


# The skirt and the two apron flaps share the same contact solution.
# Separate cloth handles carry each knee and each lower hem.
def linen(t, a, outer=0):
    x = 0.331 - 0.163 * t + 0.036 * sin(pi * t)
    y = 0.291 - 0.159 * t + 0.033 * sin(pi * t)
    wrinkle = (
        0.018 * sin(21 * a + t * 0.901)
        + 0.007 * sin(37 * a + 2.01 * t)
        + 0.005 * sin(51 * a - 1.113 * t)
    ) * (1 - 0.39 * t)
    return V(
        (
            (x + outer + wrinkle) * sin(a),
            -0.038 - (y + outer + wrinkle) * cos(a),
            0.216
            + 1.041 * t
            + 0.016 * cos(4 * a) * (1 - t)
            + 0.008 * sin(21 * a) * sin(tau * t),
        )
    )


def clothweight(t, a):
    # Distribution never exceeds four normalized influences.
    right = ease(0.5 + sin(a) * 1.531)

    def both(stem):
        return mix(stem + ".-1", stem + ".1", right)

    def blend(first, last, u):
        return [(b, w * (1 - u)) for b, w in first] + [(b, w * u) for b, w in last]

    if t < 0.449:
        return blend(both("Edge"), both("Fold"), ease(t / 0.449))
    return blend(both("Fold"), waist, ease((t - 0.449) / 0.499))


pale = pigment(
    "A linen shift", np.array((0.77, 0.704, 0.619)) + (weave + slub)[:, :, None]
)
grid(
    43,
    116,
    lambda t, v: (linen(t, v * tau), clothweight(t, v * tau), (v * 2, t * 1.3)),
    pale,
)
for t in [0.012, 0.031, 0.179]:
    tube(
        lambda v: linen(t, tau * v, 0.002),
        0.0038,
        lambda v: clothweight(t, tau * v),
        flax,
        111,
        5,
    )
for s in sides:

    def wrap(t, v, pad=0):
        a = s * ((0.301 if s < 0 else 0.194) * (1 - t) + v * (pi - 0.119 + 0.142 * t))
        return 0.977 - (1 - t) * (0.731 + 0.067 * s + 0.035 * cos(a)), a

    def surface(t, v, pad=0):
        return linen(*wrap(t, v), 0.039 + pad)

    def anchor(t, v):
        return clothweight(*wrap(t, v))

    grid(37, 87, lambda t, v: (surface(t, v), anchor(t, v), (v, t)), indigo, s < 0)
    for k in [0, 1]:
        tube(lambda v: surface(k, v), 0.005, lambda v: anchor(k, v), blue, 73)
        tube(lambda t: surface(t, k), 0.005, lambda t: anchor(t, k), blue, 43)
        stitch(
            lambda v: surface(0.014 + 0.973 * k, v, 0.002),
            lambda v: anchor(k, v),
            welt,
            72,
        )
        stitch(
            lambda t: surface(t, 0.012 + 0.977 * k, 0.002),
            lambda t: anchor(t, k),
            welt,
            46,
        )
    t0 = 0.576 if s < 0 else 0.169
    darn(
        lambda t, v: surface(t0 + 0.181 * t, 0.113 + 0.127 * v, 0.004),
        lambda t, v: anchor(t0 + 0.181 * t, 0.113 + 0.127 * v),
    )
    for j in range(3):
        t = 0.449 + 0.167 * j
        p = surface(t, 0.029, 0.003)
        bead(p, 0.011, anchor(t, 0.029), brass)
for j in range(4):
    tube(
        lambda v: linen(0.946 + 0.017 * j, tau * v, 0.057), 0.014, waist, indigo, 82, 8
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
        lambda u, v: uv(323 + 11 * sin(v * tau), 714 + 31 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(324 + 14 * sin(v * tau), 777 + 43 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (324, 793))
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
        [0.091, 0.096, 0.091, 0.079, 0.081, 0.089, 0.071, 0.051, 0.036],
        lambda u, v: uv(
            359 + 11 * sin(tau * v),
            333 + 69 * u,
        ),
    )
    textile(a, 0.096 * X, 0.091 * Y, 0.096 * Z, group(upper), (361, 368))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(359, 343 if i < 0.55 else 374, 14, 17),
        )

    w = group(f"Hand.{s}")
    # Channel-gathered sleeves finish above a separate, fluted linen cuff.
    for j in range(3):
        t = 0.451 + j * 0.042
        tube(
            lambda v: sleeve(t + 0.027 * sin(tau * v * 2 + j), v),
            0.008,
            sw(t),
            panel,
            31,
            7,
            sampled(353, 378, 19, 22),
        )

    def cuff(t, v):
        u = 0.847 + 0.153 * t
        r = 0.011 + 0.014 * t + 0.006 * cos(17 * v * tau)
        return (
            sleeve(u, v)
            + (sleeve(u, v) - k.lerp(h, 0.694 + 0.306 * t)).normalized() * r
        )

    grid(
        13,
        68,
        lambda t, v: (
            cuff(t, v),
            group(lower),
            uv(347 + 11 * sin(tau * v), 404 + 21 * t),
        ),
        panel,
    )
    tube(lambda v: cuff(0.119, v), 0.005, group(lower), welt, 42)
    wlace = group(f"Lace.{s}")
    q = k.lerp(h, 0.931) + F * 0.057
    for i in [-1, 1]:
        ring(q + 0.018 * i * X, X * 0.019, Z * 0.011, 0.003, wlace, flax, 15, 5)
        arc(
            [q, q + 0.023 * i * X - 0.042 * Z, q + 0.019 * i * X - 0.064 * Z],
            0.0029,
            wlace,
            flax,
            9,
        )
    oval(h - 0.047 * Z, 0.034 * X, 0.045 * Y, 0.066 * Z, skin, w, 19, 14)
    for j in range(4):
        q = h + Y * (j - 1.5) * 0.022
        a = q - 0.084 * Z + X * s * 0.009
        b = q - (0.128 - 0.008 * abs(1 - j)) * Z - X * s * 0.013
        c = b - 0.029 * Z - 0.026 * s * X
        arc([q - 0.033 * Z, a, b, c], lambda t: 0.0121 - 0.0037 * t, w, skin, 17, 8)
        for p in [a, b]:
            bead(p, 0.011, w, skin)
        oval(
            c + 0.006 * s * X + 0.006 * Z,
            X * 0.003,
            Y * 0.006,
            Z * 0.009,
            blush,
            w,
            9,
            6,
        )
    arc(
        [
            h,
            h + 0.016 * s * X - 0.059 * Y - 0.057 * Z,
            h - 0.026 * s * X - 0.059 * Y - 0.098 * Z,
        ],
        lambda t: 0.021 - 0.009 * t,
        w,
        skin,
        17,
        9,
    )

# The repaired wrap folds over the shoulder rather than sharing a seam
# with the apron. Its lining, selvedges and quilt patch carry its rig.
for s in sides:

    def cape(t, v, extra=0):
        pleat = 0.011 * sin(v * 47 + 3 * t) + extra
        outer = 0.17 + 0.313 * t**0.56 + 0.054 * sin(pi * t) + pleat
        front = 0.139 + 0.039 * sin(pi * t) + extra
        back = 0.133 + 0.109 * t + pleat
        z = 1.803 - 0.413 * t
        return path(
            [
                V((s * (0.089 + 0.149 * t), -front, z - 0.013)),
                V((s * (outer - 0.093), -front + 0.024, z - 0.024)),
                V((s * outer, 0.013, z - 0.041)),
                V((s * (outer - 0.05), back * 0.671, z - 0.093 * t)),
                V((s * 0.7 * outer, back * 0.912, z - 0.145 * t)),
                V((s * 0.36 * outer, back, z - 0.217 * t)),
                V((0, back + 0.009, z - 0.231 * t)),
            ],
            v,
        )

    def cape_w(t, v):
        amount = ease((t - 0.011) / 0.346)
        side = ease((0.713 - v) / 0.216)
        return [
            ("Chest", 1 - amount),
            ("Cape", amount * (1 - side)),
            (f"Wing.{s}", amount * side),
        ]

    grid(35, 68, lambda t, v: (cape(t, v), cape_w(t, v), (v, t)), indigo, s > 0)
    for j in [0, 1]:
        tube(lambda v: cape(j, v), 0.008, lambda v: cape_w(j, v), blue, 57, 7)
        tube(lambda t: cape(t, j), 0.006, lambda t: cape_w(t, j), blue, 41, 7)
        stitch(
            lambda v: cape(0.014 + 0.971 * j, v, 0.004),
            lambda v: cape_w(j, v),
            welt,
            58,
        )
        stitch(
            lambda t: cape(t, 0.014 + 0.971 * j, 0.004),
            lambda t: cape_w(t, j),
            welt,
            36,
        )
    darn(
        lambda t, v: cape(0.602 + 0.193 * t, 0.139 + 0.121 * v, 0.008),
        lambda t, v: cape_w(0.602 + 0.193 * t, 0.139 + 0.121 * v),
    )
    for j in range(3):
        t = 0.239 + 0.239 * j
        bead(cape(t, 0.028, 0.009), 0.009, cape_w(t, 0.028), brass)
w = group("Loop")
for s in sides:
    ring(loop + 0.036 * s * X, 0.043 * X, 0.018 * Z, 0.012, w, indigo)


def sash(t, v):
    return (
        path([loop, end, end - 0.069 * X - 0.029 * Y - 0.217 * Z], t)
        + 0.058 * X * (v - 0.5)
        + 0.011 * Y * sin(13 * v + 4 * t)
    )


def sash_w(t):
    return mix("Loop", "Ribbon", ease((t - 0.326) / 0.341))


grid(28, 14, lambda t, v: (sash(t, v), sash_w(t), (v, t)), indigo)
for i in [0, 1]:
    tube(lambda t: sash(t, i), 0.004, sash_w, blue, 26, 6)
bead(sash(0.667, 0.527) + F * 0.009, 0.011, sash_w(0.667), brass)

mesh.finish("The door I closed")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(4, 23, 32, 49)
    focus = cue(19, 35, 40, 49)
    cast = cue(38, 50, 50.01, 78)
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
        dest = h + step * 0.192 * cos(phase) * F + 0.079 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, dest, F + 0.211 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Fold.{s}",
            Q(),
            V(
                (
                    0.014 * s,
                    ((top @ (k - a)) + slide - (k - a)).y * 0.819,
                    -offset.z * 0.432 + 0.031 * swing,
                )
            ),
        )
        key(
            f"Edge.{s}",
            Q(),
            V(
                (
                    0.029 * s,
                    -0.205 * step * cos(phase)
                    - 0.029 * step * sin(phase)
                    + 0.074 * gather
                    + 0.092 * cast
                    + 0.031 * kneel,
                    -offset.z * 0.884 + 0.043 * swing + 0.011 * sin(phase),
                )
            ),
        )
    key("Hem", Q(X, -max(0, (clearance - 0.079) * 1.9)))
    turn = Q(
        Z,
        0.028 * breath
        + 0.052 * step * sin(p)
        + 0.307 * gather
        - 0.413 * cast
        - 0.081 * settle
        - 0.299 * hit
        - 0.214 * exchange,
    ) @ Q(
        X,
        0.011 * sin(p)
        - 0.063 * focus
        + 0.172 * cast
        + 0.038 * step
        - 0.198 * hit
        + 0.091 * return_to_stance
        + 0.309 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.056
            + 0.057 * breath
            - 0.413 * gather
            + 0.211 * cast
            + 0.198 * hit
            + 0.331 * examine
            - 0.661 * exchange,
        )
        @ Q(
            X,
            0.037
            + 0.027 * sin(2 * p)
            - 0.099 * gather
            + 0.122 * cast
            + 0.096 * settle
            - 0.241 * hit
            + 0.091 * return_to_stance
            + 0.196 * examine
            + 0.509 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.516 * s
        start = chest + turn @ (a - chest)
        # Re-enact the order that shut the door. Touch both cuffs together,
        # show a flat palm and turn away as the second hand draws the bolt.
        target = h + V(
            (
                s
                * (
                    0.037
                    + 0.019 * breath
                    - 0.301 * gather
                    + 0.289 * focus
                    + 0.077 * hit
                    - 0.184 * examine
                    + 0.261 * exchange
                    + 0.038 * bow
                ),
                s * 0.132 * step * cos(p)
                - 0.281 * gather
                - 0.067 * focus
                - 0.194 * settle
                - 0.163 * hit
                - 0.197 * examine
                - 0.156 * exchange
                - 0.114 * bow,
                0.041
                + 0.023 * sin(p)
                + 0.074 * step
                + 0.538 * gather
                + 0.113 * focus
                + 0.184 * settle
                + 0.141 * hit
                + 0.386 * examine
                + 0.212 * exchange
                + 0.073 * bow,
            )
        )
        target = target.lerp(V((0.057 * s, -0.381, 1.484)), cue(14, 24, 28, 36))
        if s > 0:
            target = target.lerp(V((0.036, -0.811, 1.453)), cast)
        else:
            target = target.lerp(V((-0.499, -0.169, 1.324)), cast)
        rotation = (
            Q(
                Z,
                0.047 * sin(phase)
                + s * (0.314 * gather - 0.31 * focus + 0.131 * cast - 0.352 * examine),
            )
            @ Q(
                X,
                0.031 * breath
                - 0.519 * gather
                - 0.81 * focus
                - 0.291 * hit
                - (2.086 if s > 0 else 0.541) * cast
                - 0.599 * examine
                + 0.136 * exchange
                + 0.155 * bow,
            )
            @ Q(
                Y,
                s
                * (
                    0.163 * step
                    + 0.314 * gather
                    - 0.296 * focus
                    - 0.261 * hit
                    + 0.262 * cast
                    + 0.398 * exchange
                ),
            )
        )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.681 + Y * 0.241 - Z * 0.734
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", bottom.inverted() @ rotation)
        key(
            f"Wing.{s}",
            Q(
                X,
                -0.019
                + 0.027 * sin(phase)
                + 0.043 * hit
                - 0.039 * cast
                + 0.017 * exchange,
            ),
        )
        key(
            f"Lace.{s}",
            Q(
                Y,
                0.19 * sin(phase)
                + 0.136 * gather
                - 0.137 * cast
                + 0.431 * hit
                + 0.179 * exchange,
            )
            @ Q(
                X,
                -0.191
                + 0.117 * cos(p)
                + 0.181 * step
                + 0.476 * gather
                - 0.276 * cast
                + 0.233 * examine,
            ),
        )
    key(
        "Cape",
        Q(
            X,
            0.071
            + 0.026 * breath
            + 0.056 * step
            + 0.038 * gather
            + 0.131 * cast
            + 0.119 * hit
            + 0.106 * exchange
            + 0.112 * bow,
        ),
    )
    key(
        "Loop",
        Q(
            X,
            -0.162
            + 0.048 * cos(p)
            - 0.187 * step
            - 0.143 * gather
            - 0.342 * cast
            - 0.309 * hit
            - 0.219 * kneel,
        )
        @ Q(
            Y,
            0.079 * sin(p)
            + 0.176 * step * sin(p)
            - 0.243 * focus
            + 0.302 * cast
            - 0.174 * hit,
        ),
    )
    key(
        "Ribbon",
        Q(
            X,
            0.114 * sin(p)
            - 0.142 * step * cos(p)
            + 0.087 * gather
            - 0.124 * cast
            + 0.313 * settle
            + 0.127 * hit
            - 0.218 * bow,
        ),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
