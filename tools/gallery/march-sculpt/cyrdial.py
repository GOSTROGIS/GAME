"""Cyr Dial • Keeper of the lost hour. Blender 4.3 -- model.glb."""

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
    "Cyr Dial", bpy.data.armatures.new("Lucent Synod")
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
rng = random.Random(36341)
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
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.114, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.222, 0, 1.661))
    elbow = V((s * 0.374, -0.089, 1.356))
    wrist = V((-0.564, -0.409, 1.337)) if s < 0 else V((0.481, -0.311, 1.478))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[1][2] + F * 0.091
axis = V((0.159, -0.037, 0.986)).normalized()
dial = grip + axis * 0.413
joint("Dial", grip, dial, "Hand.1")
joint("Hour", dial, dial + X * 0.137, "Dial")
joint("Minute", dial, dial + Z * 0.286, "Dial")
joint("Pendulum", dial - X * 0.084 - Z * 0.219, dial - X * 0.118 - Z * 0.524, "Dial")
joint("Fly", dial + X * 0.149 - Z * 0.197, dial + X * 0.157 - Z * 0.463, "Dial")
joint("Train", grip + Z * 0.068, grip - Z * 0.496, "Dial")
joint("Apron", V((0.103, -0.21, 1.241)), V((-0.184, -0.266, 0.692)), "Root")
wings = {}
for s in sides:
    a = V((s * 0.169, 0.123, 1.638))
    e = V((s * 0.439, 0.214, 2.037 if s < 0 else 1.974))
    tip = V((s * (0.793 if s < 0 else 0.591), 0.271, 1.417))
    wings[s] = a, e, tip
    joint(f"Wing.{s}", a, e, "Chest")
    joint(f"Fan.{s}", e, tip, f"Wing.{s}")
    joint(f"Tine.{s}", tip, tip + Z * (-0.693 if s < 0 else -0.249), f"Fan.{s}")
    joint(f"Sleeve.{s}", arms[s][1], arms[s][1] - Z * 0.536, f"Forearm.{s}")
    p = V((0.179 * s, -0.164, 1.222))
    joint(f"Glass.{s}", p, p - Z * (0.481 if s < 0 else 0.281), "Root")
wrist = arms[-1][2]
out = V((-0.779, -0.611, 0.086)).normalized()
across = V((0.607, -0.788, -0.069)).normalized()
up = out.cross(across).normalized()
for i in range(5):
    p = (
        wrist
        + out * (0.067 if i == 4 else 0.104)
        + across * (0.041 if i == 4 else (i - 1.5) * 0.024)
    )
    joint(f"Finger{i}", p, p + out * 0.086, "Hand.-1")
joint(
    "Tear",
    wrist + out * 0.169 - across * 0.044,
    wrist + out * 0.169 - across * 0.044 - Z * 0.309,
    "Hand.-1",
)

mesh.sculpt()
panel = mesh.front = paint(
    "A quarter missing",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/cyr_dial.webp",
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
    return (x / 887, 1 - y / 887)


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


skin = finish("Soot shadow", (0.403, 0.257, 0.167))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Hay", (0.324, 0.223, 0.137))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000432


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
welt = finish("Tarnished gold", (0.237, 0.109, 0.036), 0.444, 0.517)
cream = finish("Relic satin", (0.587, 0.392, 0.247))
ivory = finish("Shell", (0.769, 0.607, 0.422), 0.143, 0.322)
linen = finish("Burnt lace", (0.327, 0.198, 0.109))
tar = finish("Silence", (0.038, 0.011, 0.004))
pale = finish("Abalone", (0.417, 0.314, 0.223), 0.087, 0.269, 0.111)
amber = finish("Lit flame", (0.79, 0.396, 0.113), 0.039, 0.297, 0.492)
golden = finish("Bell metal", (0.413, 0.216, 0.082), 0.67, 0.396)
scar = finish("Riven", (0.251, 0.082, 0.039))
horn = finish("Growth", (0.176, 0.097, 0.046))

profiles = [
    (-281, 1, -139, 0.1),
    (-271, 58, -111, 98),
    (-242, 97, -61, 162),
    (-202, 128, -37, 178),
    (-166, 141, -18, 191),
    (-122, 157, -8, 201),
    (-71, 171, 4, 213),
    (-39, 173, 6, 212),
    (0, 167, 11, 208),
    (68, 168, 12, 213),
    (131, 167, 17, 209),
    (174, 146, 19, 192),
    (216, 135, 21, 173),
    (254, 89, 27, 121),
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
    side = x / 167
    x = abs(x)
    nose = (
        23 * g(x, z - 4, 17, 76)
        + 36 * g(x, z + 51, 18, 41)
        + 43 * g(x, z + 83, 26, 19)
        + 17 * g(x - 27, z + 91, 14, 14)
    )
    brow = (
        15 * g(x - 81, z - 47, 54, 23)
        - 24 * g(x - 83, z, 49, 32)
        + 13 * g(x - 84, z + 4, 28, 14)
    )
    cheek = 31 * g(x - 114, z + 62, 49, 51) - 13 * g(x - 117, z + 147, 36, 53)
    lips = (
        16 * g(x, z + 151, 58, 53)
        + 15 * g(x - 16, z + 138, 25, 12)
        + 18 * g(x, z + 173, 37, 12)
    )
    chin = 12 * g(x, z + 227, 47, 29) - 9 * g(x, z + 199, 41, 19)
    return -(nose + brow + cheek + lips + chin) - side * 1.83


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
    p = np.full(x.shape + (3,), (0.771, 0.607, 0.481))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.737, 0.397, 0.288), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.382, 0.214, 0.181), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.77)
    glaze(
        u - 84,
        z - 52 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.087, 0.053, 0.031),
        0.94,
    )
    glaze(u - 82, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 26, z + 93, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 53, (0.882, 0.551, 0.432), 0.486)

    glaze(x, z + 147, 69, 25, (0.411, 0.163, 0.129), 1)
    glaze(x, z + 164, 42, 12, (0.713, 0.341, 0.274), 0.84)
    glaze(x, z + 151 - 0.0018 * x * x, 52, 3, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    for j in range(34):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Candle smoke", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 166, 6, -72)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (34 + 91 * u), -4 + 13 * u + k * (17 if k > 0 else 11) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.32, 0.249, 0.194)), s > 0)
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
    center = cornea(0.282 if s < 0 else 0.688, 0.612)[0] + F * 0.00045
    oval(
        center,
        X * 0.0069,
        Y * 0.0025,
        Z * 0.0069,
        finish("Dark honey", (0.082, 0.061, 0.051), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00092, H, pearl)
    for i in range(41):
        x = 21 + 2.61 * i
        z = 42 + 5 * s + 18 * sin(pi * i / 22) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00104 * (1 - u),
            H,
            hair,
            6,
            4,
        )
    arc(
        [facepos(s * x, z, 1) for x, z in [(12, -95), (22, -91), (36, -94)]],
        lambda t: 0.00107 * sin(pi * t),
        H,
        fold,
        13,
        6,
    )
tube(
    lambda u: facepos(114 * u - 57, -151 - 0.0018 * (114 * u - 57) ** 2, 1.52),
    lambda u: 0.00117 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (34 + 91 * u), -4 + 13 * u + 13 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )


# Wind pulls the front curls to one side, away from the cracked eye.
def cap(t, v):
    a = tau * v
    q = (0.794 + 0.861 * (1 - cos(a)) + 0.044 * cos(5 * a)) * (1 - t)
    return head + V(
        (0.096 * sin(q) * sin(a), 0.012 - 0.113 * sin(q) * cos(a), 0.141 * cos(q))
    )


grid(23, 53, lambda t, v: (cap(t, v), H, (t, v)), hair)
for s in sides:
    for i in range(78):
        v = (i + 0.347) / 156
        a = cap(rand(0.154, 0.819), 0.034)
        b = cap(rand(0.023, 0.193), s * v) + Z * 0.026
        c = cap(0.012, s * v)
        end = c + V(
            (
                s * rand(0.017, 0.073),
                rand(-0.013, 0.036),
                -0.034 - 0.076 * min(1, v * 6),
            )
        )
        if s > 0 and v < 0.137:
            end += Z * 0.064
        m = rng.choice([hair, hair, cream, linen, horn])

        def curl(t):
            q = path([a, b + Z * 0.014, c, end, end + V((s * 0.041, 0.033, -0.053))], t)
            r = 0.006 + 0.014 * t
            return q + V(
                (
                    r * sin(20 * t + i * 0.23),
                    r * cos(16 * t + i * 0.31),
                    r * cos(18 * t + i * 0.19),
                )
            )

        tube(curl, lambda t: 0.0059 * (1 - t**2.091), H, m, 24, 5)
    for i in range(27):
        u = rand(0.031, 0.241)
        a = cap(0.271, s * u)
        b = head + V((s * rand(0.083, 0.131), -0.047, rand(0.019, 0.153)))
        arc(
            [
                a,
                a + X * s * 0.038 + Z * 0.009,
                b,
                b - X * 0.029 + Y * 0.02 - Z * 0.071,
                b + X * 0.041 - Z * 0.147,
            ],
            lambda t: 0.0013 * (1 - t**1.45),
            H,
            ivory if i % 4 == 0 else hair,
            24,
            4,
        )
# Star fractures cross the cheek and split into small pieces of mirror.
for j in range(5):
    x = rand(76, 139)
    z = rand(-43, 69)
    arc(
        [
            facepos(-x, z, 2),
            facepos(-x + 9, z - 31, 2),
            facepos(-x - 14, z - 68, 2),
            facepos(-x + 3, z - 107, 2),
        ],
        lambda t: 0.00141 * (1 - t),
        H,
        scar,
        19,
        4,
    )
for j in range(33):
    x = rand(69, 143)
    z = rand(-81, 103)
    p = facepos(x, z, 3)
    r = rand(0.002, 0.008)
    oval(p, X * r, Y * r, Z * r * 1.439, pale if j % 4 else ivory, H, 6, 4)
for j in range(3):
    p = facepos(116 + 12 * j, -46, 3)
    q = p - Z * (0.091 + 0.043 * j) + X * (0.021 + 0.002 * j)
    arc([p, p.lerp(q, 0.56) + F * 0.017, q], 0.00184, H, golden, 14, 5)
    oval(q, X * 0.008, Y * 0.009, Z * 0.019, pale, H, 11, 6)
p = head + Y * 0.154
for r in [0.208, 0.222, 0.233]:
    ring(p, X * r, Z * r, 0.004, H, golden, 64, 6)
for j in range(28):
    a = tau * j / 28
    n = X * sin(a) + Z * cos(a)
    arc(
        [p + n * 0.187, p + n * (0.271 + 0.051 * (j % 2))],
        lambda t: 0.0041 * (1 - t * 0.859),
        H,
        golden,
        7,
        5,
    )
    bead(p + n * 0.209, 0.005, H, ivory)
    if j % 2:
        arc([p + n * 0.069, p + n * 0.206], 0.002, H, welt, 7)
for j in range(39):
    a = pi + j * 0.068 - 1.32

    def nape(t):
        q = cap(0.612 * (1 - t), a)
        return q + V(
            (0.016 * sin(14 * t + j), 0.011 + 0.014 * sin(15 * t + j), -0.092 * t**3)
        )

    tube(nape, lambda t: 0.0074 * (1 - t**4), H, hair if j % 3 else cream, 22, 5)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.251, 0.192, 0.999),
            (0.249, 0.197, 1.087),
            (0.179, 0.144, 1.279),
            (0.223, 0.159, 1.411),
            (0.211, 0.157, 1.519),
            (0.242, 0.154, 1.608),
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
        uv(452 + 13 * sin(tau * v), 304 - 88 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.058 * sin(tau * v), 0.007 - 0.058 * cos(tau * v), 0.224 * t - 0.302)),
        torso,
        (t, v),
    ),
    skin,
)
# Elongated parallel tendons support a tilted head. The remaining
# breastplate breaks away from one shoulder into a spray of fragments.
for s in sides:
    p = head + V((s * 0.034, -0.029, -0.106))
    arc(
        [p, p + V((s * 0.009, -0.007, -0.067)), p + V((-0.019 * s, -0.048, -0.152))],
        lambda t: 0.009 - 0.005 * t,
        torso,
        skin,
        17,
        7,
    )
    a = V((s * 0.186, -0.134, 1.66))
    for i in range(3):

        def mantle(t, v):
            b = s * (0.526 + v * 2.641)
            r = 0.139 + 0.179 * t + 0.041 * i + 0.019 * sin(17 * v)
            return V(
                (
                    r * sin(b),
                    -0.014 - r * 0.812 * cos(b),
                    1.719 - 0.202 * t + 0.021 * i + 0.031 * sin(v * 7),
                )
            )

        grid(
            18,
            38,
            lambda t, v: (mantle(t, v), torso, uv(364 + 22 * v, 214 + 42 * t)),
            panel,
        )
        tube(lambda v: mantle(1, v), 0.004, torso, cream, 44)
    ring(a, 0.068 * X, 0.068 * Z, 0.008, torso, golden)
    oval(a, 0.056 * X, 0.021 * Y, 0.056 * Z, pale, torso, 16, 8)
    for j in range(8):
        b = tau * j / 8
        bead(
            a + X * 0.062 * sin(b) + Z * 0.062 * cos(b) + F * 0.012, 0.006, torso, ivory
        )
for j in range(4):

    def stole(t, v):
        a = -1.526 + 3.165 * t
        r = 0.188 + 0.013 * j
        return V(
            (
                r * sin(a),
                -0.036 - (0.157 + 0.012 * j) * cos(a),
                1.724 - 0.174 * t - 0.074 * v - 0.034 * j + 0.019 * sin(16 * v + t),
            )
        )

    grid(
        27, 26, lambda t, v: (stole(t, v), torso, uv(458 + 26 * t, 218 + 32 * v)), panel
    )
    for v in [0, 1]:
        tube(lambda t: stole(t, v), 0.004, torso, welt, 29)
for j in range(13):
    t = j / 13
    p = V((0.161 + 0.023 * sin(t * 7), -0.154, 1.412 + 0.261 * t))
    arc(
        [
            p,
            p - X * 0.061 - Y * 0.018,
            p - X * rand(0.083, 0.129) + Z * rand(-0.072, 0.026) - Y * 0.041,
        ],
        lambda t: 0.018 * (1 - t),
        torso,
        scar if j % 3 else pale,
        13,
    )
# The outer train floats behind the heel. A linen panel sweeps aside
# over the other leg to leave the lead slipper uncovered.
for s in sides:
    for j in range(2):

        def skirt(t, v):
            a = s * (
                0.061 + 0.176 * t + 0.081 * j + (pi - 0.061 - 0.176 * t - 0.081 * j) * v
            )
            r = (
                0.176
                + 0.263 * t**1.23
                + 0.029 * j
                + 0.036 * sin(pi * t)
                + 0.021 * sin(15 * a + t * 3)
            )
            h = (
                0.911
                + 0.037 * v
                + 0.033 * sin(a * 5 + t)
                - j * (0.192 + 0.097 * cos(a))
            )
            return V(
                (
                    r * sin(a),
                    -r * cos(a) + 0.129 * t * t,
                    1.251 - h * t + 0.019 * t * t * sin(27 * a),
                )
            )

        def wf(t, v):
            return mix("Root", f"Tail.{s}", ease(t * 2.21) * ease((1 - v) * 2.7))

        def skirt_uv(t, v):
            return (
                uv(461 + 21 * sin(v * tau * 5 + 1.4 * t), 534 + 181 * t)
                if j == 0
                else uv(471 + 19 * sin(28 * v), 411 + 139 * t)
            )

        grid(24, 62, lambda t, v: (skirt(t, v), wf(t, v), skirt_uv(t, v)), panel, s > 0)
        for v in [0, 0.027, 0.483]:
            tube(lambda t: skirt(t, v), 0.003, lambda t: wf(t, v), cream, 27)
        for t in [0.931, 0.984]:
            tube(
                lambda v: skirt(t, v),
                0.003,
                lambda v: wf(t, v),
                welt if t < 0.97 else linen,
                81,
            )
        for i in range(19):
            v = i / 19
            p = skirt(1, v)
            arc(
                [
                    p,
                    p + X * 0.006 - Z * 0.017,
                    p + X * 0.021 - Z * 0.011,
                    skirt(1, v + 0.014),
                ],
                0.003,
                wf(1, v),
                cream,
                9,
                4,
            )
for j in range(2):

    def apron(t, v):
        x = (
            (v - 0.5) * (0.209 + 0.047 * t)
            + (0.079 - j * 0.263) * sin(t * 2.214)
            - 0.021 * t * j
            + 0.059 * cos(2 * t)
        )
        return V(
            (
                x,
                -0.269 - 0.161 * t - 0.017 * sin(17 * v + t * 3) - j * 0.024,
                1.242
                - t * (0.967 - 0.173 * j + 0.039 * sin(pi * v) + 0.029 * sin(v * 8)),
            )
        )

    w = group("Apron")
    grid(27, 28, lambda t, v: (apron(t, v), w, uv(438 + 36 * v, 411 + 172 * t)), panel)
    for v in [0.012, 0.053, 0.94, 1]:
        tube(lambda t: apron(t, v), 0.003, w, cream, 27)
for j in range(4):
    tube(
        lambda v: jerkin(
            0.241 + j * 0.019 + 0.033 * sin(v * tau * 2 + j), v * tau, 0.039
        ),
        0.021,
        waist,
        panel,
        49,
        7,
        sampled(452, 321, 24, 16),
    )
bead(V((0, -0.251, 1.253)), 0.041, waist, linen)
for i in range(3):

    def stoleback(t, v):
        return V(
            (
                (v - 0.5) * (0.187 + 0.052 * t) + (i - 1) * (0.136 + 0.079 * t),
                0.137 + 0.422 * t + 0.036 * sin(17 * v + t * 4),
                1.723 - t * (1.384 - 0.271 * abs(1 - i) + 0.058 * sin(11 * v + t)),
            )
        )

    def backweight(t):
        return mix("Chest", "Root", ease((t - 0.093) * 2.71))

    grid(
        27,
        35,
        lambda t, v: (stoleback(t, v), backweight(t), uv(443 + 26 * v, 446 + 189 * t)),
        panel,
    )
    for v in [0, 0.047, 0.919, 1]:
        tube(lambda t: stoleback(t, v), 0.0036, backweight, cream, 34)
    for j in range(7):
        p = stoleback(0.331 + 0.073 * j, 0.5)
        ring(p, X * 0.012, Z * 0.019, 0.0032, backweight(0.331 + 0.073 * j), golden, 15)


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
        lambda u, v: uv(466 + 11 * sin(tau * v), 686 + 46 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(418 + 8 * sin(tau * v), 809 + 33 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (419, 831))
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
        [0.096, 0.112, 0.091, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            549 + 9 * sin(tau * v),
            279 + 45 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (366, 214))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(324, 272 if i < 0.55 else 289, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for i in range(4):
        t = 0.751 + 0.051 * i
        tube(
            lambda v: sleeve(t + 0.026 * sin(tau * v + i * 0.7), v),
            0.013,
            sw(t),
            panel,
            27,
            6,
            sampled(533, 379, 19, 13),
        )
    if s > 0:
        c = grip
        oval(
            h + F * 0.056 + X * 0.019, 0.046 * X, 0.069 * Y, 0.061 * Z, skin, w, 21, 11
        )
        for i in range(4):
            p = c + (i - 1.5) * Z * 0.027
            pts = [
                p + X * 0.037 + Y * 0.033,
                p + X * 0.053 - Y * 0.012,
                p + X * 0.023 + F * 0.042,
                p - X * 0.017 + F * 0.041,
                p - X * 0.033 + F * 0.012,
            ]
            arc(pts, lambda t: 0.016 - 0.004 * t, w, skin, 21, 8)
            for q in pts[1:4]:
                bead(q, 0.013, w, skin)
                arc(
                    [q + Z * 0.01 + F * 0.01, q + F * 0.014, q - Z * 0.008 + F * 0.01],
                    0.00081,
                    w,
                    blush,
                    7,
                    4,
                )
        arc(
            [
                h,
                c + Y * 0.038 - X * 0.022 + Z * 0.021,
                c + Y * 0.011 - X * 0.048 + Z * 0.049,
                c - X * 0.034 + Z * 0.061 + F * 0.018,
            ],
            lambda t: 0.024 - 0.008 * t,
            w,
            skin,
            23,
            9,
        )
    else:
        # The open palm is not a mirrored fist. Spread five phalanges
        # from the thenar pad, with one separately animated thumb.
        oval(h + out * 0.047, out * 0.082, across * 0.061, up * 0.028, skin, w, 21, 13)
        oval(
            h + out * 0.043 + across * 0.031,
            out * 0.047,
            across * 0.028,
            up * 0.032,
            skin,
            w,
            17,
            11,
        )
        for j in range(3):
            a = h + out * (0.041 + j * 0.019)
            arc(
                [
                    a + across * 0.042 + up * 0.021,
                    a + up * 0.028 + out * 0.013,
                    a - across * 0.043 + up * 0.019,
                ],
                0.00093,
                w,
                blush,
                11,
            )
        for i in range(5):
            g = group(f"Finger{i}")
            p = rig.data.bones[f"Finger{i}"].head_local.copy()
            if i == 4:
                pts = [
                    p - out * 0.011,
                    p + across * 0.023 + out * 0.014 + up * 0.024,
                    p + across * 0.04 + out * 0.031 + up * 0.046,
                    p + across * 0.049 + out * 0.048 + up * 0.067,
                ]
            else:
                l = [0.079, 0.094, 0.109, 0.092][i]
                pts = [
                    p - out * 0.016,
                    p + out * l * 0.366,
                    p + out * l * 0.711 + across * (i - 1.5) * 0.011 + up * 0.009,
                    p + out * l + across * (i - 1.5) * 0.014 + up * (0.017 - 0.001 * i),
                ]
            arc(
                pts,
                lambda t: (0.015 if i == 4 else 0.0127) * (1 - 0.29 * t),
                g,
                skin,
                23,
                8,
            )
            bead(pts[-1], 0.0097, g, skin)
            for q in pts[1:3]:
                arc(
                    [
                        q + up * 0.008 + across * 0.007,
                        q + up * 0.011,
                        q + up * 0.009 - across * 0.007,
                    ],
                    0.0008,
                    g,
                    blush,
                    7,
                    4,
                )
            oval(
                pts[-1] - up * 0.008 - out * 0.006,
                out * 0.008,
                across * 0.006,
                up * 0.003,
                cream,
                g,
                9,
                5,
            )

    def sleevefall(t, v):
        r = 0.137 + 0.031 * t + 0.021 * sin(9 * v * tau)
        q = k.lerp(h, 0.186)
        return q + V(
            (
                r * sin(tau * v),
                -0.069 * t - r * cos(tau * v),
                0.148 - t * (0.666 - 0.117 * cos(tau * v) + 0.071 * sin(8 * v * tau)),
            )
        )

    w = group(f"Sleeve.{s}")
    grid(
        21,
        51,
        lambda t, v: (sleevefall(t, v), w, uv(307 + 13 * sin(tau * v), 346 + 99 * t)),
        panel,
    )
    for v in [0.021, 0.213, 0.436, 0.51, 0.711, 0.922]:
        tube(lambda t: sleevefall(t, v), 0.0036, w, cream, 31)
    for t in [0.935, 0.98, 1]:
        tube(lambda v: sleevefall(t, v), 0.0036, w, welt if t == 0.98 else cream, 73)


# The two scapulae support completely different flights. The unbroken
# wing carries coverts, secondaries and elongated twisting primaries.
def feather(p, q, r, w, x, y):
    d = q - p
    across = d.cross(Y).normalized()
    bend = rand(-0.058, 0.043)
    curl = rand(-0.059, 0.044)
    nick = rand(0.454, 0.819)

    def surface(t, v):
        spread = r * (1 - abs(2 * t - 1) ** 2) ** 0.648
        spread *= 1 - 0.272 * exp(-(((t - nick) / 0.023) ** 2)) if v < 0.5 else 1
        return (
            p
            + t * d
            + across * ((v * 2 - 1) * spread + bend * sin(pi * t))
            + Y * (curl * t * t - 0.013 * (1 - abs(2 * v - 1)))
        )

    grid(
        18,
        6,
        lambda t, v: (
            surface(t, v),
            w,
            uv(x + 12 * v, y + 43 * t - 5 * abs(2 * v - 1)),
        ),
        panel,
    )
    tube(
        lambda t: surface(t, 0.5) - Y * 0.002,
        lambda t: 0.0044 * (1 - t * 0.894),
        w,
        cream,
        18,
        4,
    )
    if d.length > 0.491:
        for j in range(5):
            t = 0.371 + j * 0.078
            arc(
                [surface(t, 0.5), surface(t + 0.061, 0.27), surface(t + 0.094, 0.06)],
                0.00142,
                w,
                ivory,
                6,
                4,
            )


def wing_weight(s, t):
    return mix(f"Wing.{s}", f"Fan.{s}", ease((t - 0.311) / 0.47))


for s, (a, e, q) in wings.items():
    tube(
        lambda t: path([a, a + X * s * 0.148 + Z * 0.087, e], t),
        lambda t: 0.091 - 0.047 * t,
        group(f"Wing.{s}"),
        skin,
        21,
        11,
    )
    oval(e, X * 0.071, Y * 0.067, Z * 0.071, skin, group(f"Fan.{s}"), 13, 8)
    w = group(f"Fan.{s}")
    arc(
        [e, e + V((s * 0.149, 0.026, -0.124)), q],
        lambda t: 0.048 * (1 - 0.8 * t),
        w,
        linen,
        24,
        9,
    )
    for j in reversed(range(11)):
        u = j / 10
        p = a.lerp(e, u) + V((s * 0.113 * u, 0.031, -0.109 * u * u))
        terminus = V(
            (
                s * (0.237 + 0.424 * u),
                0.329 + 0.087 * sin(5 * u),
                1.129 + 0.247 * u if s > 0 else 1.253 - 0.361 * u,
            )
        )
        feather(
            p,
            terminus,
            0.069,
            mix(f"Fan.{s}", f"Tine.{s}", ease((u - 0.353) * 2)),
            202 + rand(0, 28),
            173 + rand(0, 37),
        )
    for i in range(3):
        for j in range(12):
            u = j / 11
            p = a.lerp(e, u) + V(
                (
                    s * 0.036 * i * u,
                    -0.04 - i * 0.016,
                    -0.191 + 0.103 * i - 0.086 * u * u,
                )
            )
            terminus = p + V(
                (
                    s * (0.123 + 0.062 * u),
                    0.008,
                    -0.252 + 0.029 * i + rand(-0.046, 0.031),
                )
            )
            feather(
                p,
                terminus,
                0.057,
                wing_weight(s, u),
                196 + rand(0, 23),
                157 + rand(0, 27),
            )
    for j in range(15):
        u = j / 14
        p = a.lerp(e, u) + Y * 0.081 + Z * 0.048
        feather(
            p, p + V((s * 0.137, 0.024, -0.139)), 0.042, wing_weight(s, u), 211, 197
        )
    if s < 0:
        for i in range(6):
            p = e + V((-0.587 + 0.013 * i, -0.067, 0.033 - 0.281 * i))

            def rib(t):
                return (
                    e.lerp(p, t)
                    + Z * (0.044 + 0.026 * i) * sin(t * pi)
                    - Y * 0.051 * sin(t * pi)
                    - X * 0.072 * sin(t * pi)
                )

            def boneweight(t):
                return mix("Fan.-1", "Tine.-1", ease((t - 0.473) * 2.59) * ease(i / 4))

            tube(rib, lambda t: 0.024 * (1 - t**1.36), boneweight, golden, 31, 8)
            for t in [0.191, 0.374, 0.553, 0.731]:
                bead(rib(t), 0.019 * (1 - 0.731 * t), boneweight(t), pale)
            if i:

                def web(t, v):
                    k = t * (0.919 - 0.131 * sin(pi * v) + 0.063 * sin(17 * v))
                    return rib(k).lerp(
                        e.lerp(prev, k)
                        + Z * (0.018 + 0.026 * i) * sin(k * pi)
                        - Y * 0.051 * sin(k * pi)
                        - X * 0.072 * sin(k * pi),
                        v,
                    ) + Y * 0.041 * sin(v * pi)

                grid(
                    25,
                    26,
                    lambda t, v: (
                        web(t, v),
                        boneweight(t),
                        uv(139 + 41 * v, 202 + 143 * t),
                    ),
                    panel,
                )
                tube(lambda v: web(1, v), 0.0028, boneweight(1), scar, 31)
            prev = p
    for i in range(16):
        t = i / 16
        p = a.lerp(e, t) + Z * 0.033 - Y * 0.061
        feather(
            p, p + V((s * 0.086, -0.047, -0.164)), 0.043, wing_weight(s, t), 191, 186
        )
        p = e + V((rand(-0.047, 0.044), rand(-0.052, 0.031), rand(0.016, 0.071)))
        bead(p, rand(0.009, 0.024), group(f"Fan.{s}"), pale if i % 4 else ivory)

# The missing quarter breaks the stave's dial at eleven and two.
# A loose counterweight remains on each side of the damaged plate.
w = group("Dial")
arc([grip - axis * 1.219, grip, grip + axis * 0.204], 0.017, w, welt, 27, 10)
for t in [
    -1.212,
    -1.188,
    -0.726,
    -0.607,
    -0.147,
    -0.122,
    -0.076,
    0.073,
    0.118,
    0.159,
    0.187,
]:
    ring(grip + axis * t, X * 0.022, Y * 0.022, 0.006, w, golden, 16)
bead(grip - axis * 1.227, 0.021, w, brass)


def radial(a):
    return X * sin(a) + Z * cos(a)


def sector(t, v):
    a = 0.694 + 4.913 * v
    r = 0.053 + t * (0.166 + 0.011 * sin(22 * v))
    return dial + radial(a) * r + Y * 0.005


grid(
    9,
    94,
    lambda t, v: (
        sector(t, v),
        w,
        uv(
            696 + 51 * sin(0.694 + 4.913 * v) * t, 111 - 45 * cos(0.694 + 4.913 * v) * t
        ),
    ),
    panel,
    True,
)
for r in [0.181, 0.216, 0.229, 0.239]:
    tube(
        lambda t: dial + radial(0.221 + (tau - 0.764) * t) * r,
        0.0056 if r > 0.2 else 0.0024,
        w,
        golden,
        87,
        6,
    )
for j in range(57):
    a = 0.342 + j * 0.096
    n = radial(a)
    arc(
        [
            dial + n * (0.176 if j % 5 else 0.141) - Y * 0.003,
            dial + n * (0.212 if j % 5 else 0.244) - Y * 0.003,
        ],
        0.0024 if j % 5 else 0.004,
        w,
        tar if j % 5 else golden,
        6,
        5,
    )
    if j % 5 == 0:
        bead(dial + n * 0.218 - Y * 0.007, 0.009, w, golden)
        bead(dial + n * 0.173 - Y * 0.006, 0.006, w, pale)
for a in [0.693, 5.572]:
    for j in range(6):
        q = dial + radial(a) * (0.054 + j * 0.031)
        arc(
            [q, q + radial(a) * 0.021, q + radial(a - 0.441) * 0.062],
            lambda t: 0.008 * (1 - t),
            w,
            ivory,
            8,
            5,
        )
for a, r, b, label in [(0.986, 0.297, 0.015, "Minute"), (4.391, 0.179, 0.029, "Hour")]:
    m = group(label)
    n = radial(a)
    p = dial - Y * b
    arc([p - n * 0.114, p, p + n * r], lambda t: 0.008 - 0.006 * t, m, brass, 11)
    for s in [-1, 1]:
        arc(
            [p + n * 0.084, p + n * r * 0.649 + s * n.cross(Y) * 0.016, p + n * r],
            0.0037,
            m,
            golden,
        )
oval(dial - Y * 0.029, 0.032 * X, 0.019 * Y, 0.034 * Z, pale, w, 17, 12)
ring(dial - Y * 0.029, X * 0.037, Z * 0.039, 0.006, w, golden, 24)


def glass(c, w, r):
    for s in sides:
        q = c + Z * s * r * 1.497
        ring(q, X * r, Y * r, 0.004, w, golden, 16)
        ring(q + Z * s * 0.009, X * r, Y * r, 0.003, w, welt, 16)
        oval(q, X * r, Y * r, Z * 0.007, brass, w, 12, 6)

        def bulb(t, v):
            a = tau * v
            h = (0.067 + 0.73 * sin(t * pi * 0.552)) * r
            return c + V((h * sin(a), h * cos(a), s * r * 1.419 * t))

        grid(9, 16, lambda t, v: (bulb(t, v), w, (t, v)), pale, s < 0)
        tube(lambda t: bulb(t, 0.561), 0.002, w, ivory, 9)
    for j in range(4):
        a = tau * j / 4
        p = c + r * (X * sin(a) + Y * cos(a))
        arc([p - Z * r * 1.529, p + Z * r * 1.529], 0.0026, w, golden)


for label, p, h in [
    ("Pendulum", dial - X * 0.084 - Z * 0.219, 0.133),
    ("Fly", dial + X * 0.149 - Z * 0.197, 0.218),
]:
    w = group(label)
    q = p - Z * h
    arc([p, p.lerp(q, 0.33), q], 0.003, w, golden)
    if label == "Pendulum":
        glass(q, w, 0.042)
    else:
        oval(q, X * 0.021, Y * 0.021, Z * 0.043, pale, w, 11, 6)
        bead(q + Z * 0.033, 0.012, w, golden)
for s in sides:
    p = V((s * 0.179, -0.164, 1.222))
    w = group(f"Glass.{s}")
    for i in range(2):
        q = (
            p
            + X * s * (0.037 + 0.05 * i)
            - Y * (0.126 - 0.022 * i)
            - Z * (0.159 + 0.116 * i + 0.229 * (s < 0))
        )
        arc([p, p.lerp(q, 0.551) - Y * 0.047, q], 0.0031, w, golden)
        glass(q, w, 0.036)
w = group("Train")


def scarf(t, v):
    return grip + V(
        (
            0.029 + 0.083 * t + 0.076 * (v - 0.5) + 0.036 * sin(t * 9),
            0.019 * sin(17 * v + t * 3),
            0.074 - t * (0.976 - 0.099 * v + 0.012 * sin(17 * v)),
        )
    )


grid(38, 19, lambda t, v: (scarf(t, v), w, uv(673 + 13 * v, 319 + 121 * t)), panel)
for v in [0, 1]:
    tube(lambda t: scarf(t, v), 0.0028, w, cream, 39)
w = group("Tear")
p = wrist + out * 0.169 - across * 0.044
arc([p, p - Z * 0.317], 0.0019, w, golden)
for i in range(9):
    bead(p - Z * i * 0.033, 0.0046, w, golden)
oval(p - Z * 0.318, X * 0.014, Y * 0.016, Z * 0.031, pale, w)

mesh.finish("A quarter missing")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 108, b / 108, c / 108, d / 108)

    step = float(name == "Move")
    gather = cue(6, 17, 29, 49)
    focus = cue(15, 31, 42, 54)
    cast = cue(37, 54, 54, 79)
    settle = cue(54, 67, 79, 104)
    gleam = cue(45, 54, 54, 65)
    hit = beat("Hit", 0.012, 0.228, 0.317, 0.894)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.071, 0.413, 0.761, 0.983)
    exchange = beat("Victory", 0.283, 0.532, 0.697, 0.862)
    kneel = beat("Yield", 0.037, 0.884)
    bow = beat("Yield", 0.384, 0.934)
    breath = sin(p)
    offset = V(
        (
            0.014 * breath
            + 0.031 * step * cos(p)
            - 0.056 * gather
            - 0.019 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.093 * gather - 0.178 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.054 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.082 * cast
            - 0.093 * hit
            - 0.146 * kneel,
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
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 1.947)))
    turn = Q(
        Z,
        0.054 * breath
        + 0.081 * step * sin(p)
        + 0.428 * gather
        - 0.536 * cast
        + 0.239 * hit
        + 0.267 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.188 * cast
        + 0.082 * step
        - 0.277 * hit
        + 0.061 * return_to_stance
        + 0.231 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            +0.316
            + 0.087 * breath
            - 0.633 * gather
            + 0.236 * cast
            - 0.258 * hit
            + 0.455 * examine
            - 0.364 * exchange,
        )
        @ Q(
            X,
            -0.077
            + 0.042 * sin(2 * p)
            - 0.166 * gather
            + 0.049 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            - 0.193 * examine
            + 0.527 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + 0.512 * s
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.014 * sin(phase)
                    + 0.081 * step
                    + 0.037 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        # The damaged pinions catch up after the minute hand strikes.
        wingbeat = sin(phase) + 0.414 * step * cos(p)
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.027 * wingbeat
                    + 0.134 * gather
                    + 0.216 * focus
                    + 0.051 * cast
                    + 0.186 * hit
                    + 0.204 * examine
                    - 0.149 * kneel
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.054 * cos(phase)
                    + 0.218 * step
                    + 0.284 * focus
                    - 0.176 * cast
                    + 0.041 * settle
                    + 0.223 * hit
                    - 0.129 * examine
                    + 0.299 * kneel
                ),
            ),
        )
        key(
            f"Fan.{s}",
            Q(
                Y,
                -s
                * (
                    0.053 * sin(phase - 0.827)
                    + 0.112 * gather
                    + 0.261 * focus
                    + 0.212 * cast
                    - 0.181 * settle
                    - 0.129 * hit
                    + 0.313 * examine
                    - 0.117 * exchange
                    - 0.052 * kneel
                ),
            )
            @ Q(
                X,
                0.042 * cos(phase)
                + 0.126 * step
                + 0.133 * gather
                - 0.083 * cast
                - 0.071 * settle
                + 0.244 * hit
                - 0.084 * examine
                + 0.312 * bow,
            ),
        )
        key(
            f"Tine.{s}",
            Q(
                Y,
                -s
                * (
                    0.045 * sin(phase - 1.41)
                    + 0.072 * gather
                    + 0.091 * focus
                    + 0.187 * cast
                    - 0.127 * settle
                    - 0.193 * hit
                    + 0.099 * examine
                    - 0.186 * exchange
                ),
            )
            @ Q(
                X,
                0.026 * sin(phase)
                + 0.172 * step
                + 0.043 * focus
                - 0.153 * cast
                + 0.128 * settle
                + 0.068 * hit,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    -0.011 * sin(p)
                    + 0.337 * gather
                    + 0.081 * focus
                    - 0.191 * cast
                    + 0.106 * hit
                    + 0.273 * examine
                    + 0.103 * exchange
                    + 0.126 * bow,
                    0.137 * step * cos(p)
                    - 0.146 * gather
                    - 0.076 * focus
                    + 0.372 * cast
                    + 0.038 * hit
                    - 0.128 * examine
                    - 0.077 * exchange
                    - 0.01 * bow,
                    0.021 * cos(p)
                    + 0.073 * step
                    + 0.312 * gather
                    + 0.21 * focus
                    + 0.084 * cast
                    + 0.103 * hit
                    + 0.392 * examine
                    + 0.121 * exchange
                    - 0.19 * bow,
                )
            )
            rotation = (
                turn
                @ Q(
                    Z,
                    0.091 * sin(p)
                    + 0.371 * gather
                    - 0.397 * focus
                    - 0.521 * cast
                    - 0.218 * hit
                    + 0.231 * examine,
                )
                @ Q(
                    X,
                    0.066 * sin(phase)
                    - 0.387 * gather
                    + 0.348 * cast
                    + 0.141 * settle
                    + 0.41 * hit
                    - 0.172 * examine
                    - 0.184 * exchange
                    + 0.266 * bow,
                )
                @ Q(
                    Y,
                    0.041 * cos(p)
                    + 0.33 * gather
                    - 0.217 * cast
                    - 0.196 * hit
                    + 0.268 * examine
                    - 0.141 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.027 * breath
                    + 0.113 * gather
                    - 0.068 * focus
                    - 0.523 * cast
                    + 0.04 * hit
                    + 0.039 * examine
                    - 0.247 * exchange
                    + 0.096 * bow,
                    -0.094 * step * cos(p)
                    + 0.363 * gather
                    - 0.069 * focus
                    - 0.489 * cast
                    - 0.178 * settle
                    - 0.122 * hit
                    - 0.064 * examine
                    - 0.139 * exchange
                    + 0.031 * bow,
                    0.021 * sin(p)
                    + 0.094 * step
                    + 0.091 * gather
                    + 0.206 * focus
                    - 0.036 * cast
                    + 0.121 * hit
                    + 0.321 * examine
                    - 0.081 * exchange
                    - 0.059 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.049 * sin(p)
                    + 0.384 * gather
                    - 0.112 * cast
                    - 0.313 * hit
                    - 0.092 * examine,
                )
                @ Q(
                    X,
                    0.03 * sin(phase)
                    - 0.366 * gather
                    - 0.259 * focus
                    + 1.312 * cast
                    + 0.443 * settle
                    + 0.312 * hit
                    - 0.166 * examine
                    + 0.191 * exchange
                    + 0.693 * bow,
                )
                @ Q(
                    Y,
                    0.032 * cos(p)
                    + 0.096 * gather
                    - 0.167 * cast
                    + 0.128 * hit
                    - 0.281 * examine,
                )
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.489 + Y * 0.184 - Z * 0.791
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key(
        "Apron",
        Q(Y, 0.038 * breath + 0.134 * focus - 0.166 * cast + 0.119 * hit)
        @ Q(
            X, -0.023 - 0.037 * sin(p) - max(0, clearance - 0.109) * 1.297 - 0.134 * hit
        ),
    )
    for s in sides:
        key(
            f"Sleeve.{s}",
            Q(
                X,
                0.034 * sin(p)
                + 0.13 * step
                - 0.119 * focus
                + (0.33 if s < 0 else -0.446) * cast
                - 0.182 * hit
                - 0.106 * exchange
                + 0.229 * bow,
            )
            @ Q(Y, 0.078 * sin(p) - 0.127 * cast + 0.183 * settle),
        )
        key(
            f"Glass.{s}",
            Q(
                X,
                0.073 * sin(p + 0.49 * s)
                + 0.16 * step * cos(p)
                - 0.169 * gather
                + 0.247 * focus
                - 0.214 * cast
                + 0.168 * hit
                - 0.291 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.081 * cos(p)
                    + 0.167 * focus
                    - 0.099 * cast
                    + 0.137 * settle
                    + 0.251 * hit
                ),
            ),
        )
    for j in range(5):
        key(
            f"Finger{j}",
            Q(
                X,
                0.083 * sin(p + 0.49 * j)
                - 0.377 * gather
                - 0.214 * focus
                + 0.391 * cast
                - 0.61 * hit
                - 0.26 * examine
                - 0.349 * exchange
                - 0.181 * bow,
            )
            @ Q(
                Z,
                0.047 * cos(p + j)
                + (j - 2) * (0.032 * gather - 0.048 * hit + 0.061 * exchange),
            ),
        )
    key(
        "Dial",
        Q(
            axis,
            0.033 * breath
            - 0.199 * gather
            - 0.298 * cast
            + 0.26 * hit
            + 0.246 * exchange
            - 0.147 * bow,
        ),
    )
    key(
        "Hour",
        Q(
            Y,
            0.19 * sin(p)
            + 0.623 * gather
            + 0.779 * focus
            - 1.391 * cast
            + 0.247 * settle
            + 0.42 * hit
            + 0.89 * examine
            - 0.269 * exchange
            - 1.624 * bow,
        ),
    )
    key(
        "Minute",
        Q(
            Y,
            0.416 * sin(3 * p)
            + 0.978 * gather
            + 1.648 * focus
            - 3.743 * cast
            - 1.371 * gleam
            + 0.832 * settle
            + 0.949 * hit
            + 2.717 * examine
            - 1.031 * exchange
            - 2.616 * bow,
        ),
    )
    for j, name in enumerate(["Pendulum", "Fly", "Train"]):
        key(
            name,
            Q(
                X,
                0.133 * sin(p + j)
                - 0.197 * step * cos(p)
                + 0.362 * gather
                - 0.107 * focus
                - 0.561 * cast
                - 0.529 * gleam
                + 0.092 * settle
                - 0.306 * hit
                - 0.236 * exchange
                - 0.403 * bow,
            )
            @ Q(
                Y,
                0.093 * cos(p + j)
                + 0.179 * focus
                - 0.171 * cast
                - 0.228 * hit
                - 0.148 * exchange,
            ),
        )
    key(
        "Tear",
        Q(
            X,
            0.161 * sin(p)
            + 0.21 * step
            - 0.063 * gather
            + 0.174 * focus
            - 0.413 * cast
            + 0.196 * settle
            - 0.061 * hit
            + 0.147 * exchange
            - 0.194 * bow,
        )
        @ Q(
            Y,
            0.094 * sin(p) + 0.21 * focus - 0.209 * cast + 0.264 * settle + 0.197 * hit,
        ),
    )


counts = dict(Idle=124, Move=48, Attack=108, Hit=28, Victory=122, Yield=82)
bake(rig, tuple(counts.values()), pose)
