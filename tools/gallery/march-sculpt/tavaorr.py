"""Tava Orr • Weight Clerk. Blender 4.3 -- model.glb."""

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
    "Tava Orr", bpy.data.armatures.new("Lucent Synod")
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
rng = random.Random(51809)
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
    ankle = V((s * 0.177, 0.025 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.208, 0, 1.656))
    elbow = V((s * 0.323, -0.044, 1.302))
    wrist = V((s * 0.491, -0.317, 1.058)) if s < 0 else V((0.461, -0.313, 1.113))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
frame = arms[-1][2] + V((-0.011, -0.053, -0.072))
axis = frame - Z * 0.229
dangle = axis - Z * 0.237
weight = arms[1][2] + V((0.011, -0.074, -0.043))
vial = weight - Z * 0.196
joint("Outer", frame, axis, "Hand.-1")
joint("Middle", axis, axis - Z * 0.139, "Outer")
joint("Heart", axis, axis - Z * 0.07, "Middle")
joint("Drop", dangle, dangle - Z * 0.09, "Outer")
joint("Weight", weight, vial, "Hand.1")
joint("Glass", vial, vial - Z * 0.112, "Weight")
joint("Tip", vial - Z * 0.129, vial - Z * 0.224, "Weight")
joint("Invoice", V((-0.087, -0.231, 1.169)), V((-0.126, -0.303, 0.839)), "Root")
joint("Bag", V((-0.206, -0.098, 1.207)), V((-0.291, -0.134, 0.959)), "Root")
for s in sides:
    p = V((s * 0.091, -0.089, -0.021)) + head
    joint(f"Chain.{s}", p, p - Z * 0.19, "Head")
    p = V((s * 0.201, 0.056, 1.682))
    joint(f"Cape.{s}", p, p + V((s * 0.126, 0.141, -0.296)), "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Counterpoise",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-tava_orr_weight_clerk.webp",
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
    return (x / 658, 1 - y / 1000)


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


skin = finish("Soot shadow", (0.458, 0.313, 0.232))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.047, 0.032, 0.031))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000458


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
    (-272, 67, -113, 99),
    (-248, 112, -63, 159),
    (-205, 138, -31, 173),
    (-158, 147, -13, 188),
    (-116, 158, -5, 201),
    (-77, 174, 4, 209),
    (-45, 181, 6, 213),
    (0, 177, 10, 207),
    (68, 179, 14, 213),
    (125, 176, 17, 207),
    (174, 166, 18, 199),
    (216, 149, 19, 171),
    (254, 101, 26, 119),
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
    side = x / 177
    x = abs(x)
    nose = (
        31 * g(x, z - 8, 21, 66)
        + 51 * g(x, z + 52, 20, 52)
        + 43 * g(x, z + 74, 25, 17)
        + 23 * g(x - 25, z + 79, 16, 13)
    )
    brow = (
        24 * g(x - 84, z - 51, 57, 22)
        - 27 * g(x - 85, z, 51, 36)
        + 14 * g(x - 91, z + 4, 28, 16)
    )
    cheek = (
        31 * g(x - 114, z + 53, 57, 49)
        - 14 * g(x - 119, z + 131, 34, 63)
        + 4 * g(x - 93, z + 24, 47, 8)
    )
    lips = (
        22 * g(x, z + 141, 59, 53)
        + 9 * g(x - 14, z + 131, 22, 11)
        + 17 * g(x, z + 157, 34, 13)
    )
    lips -= 6 * g(x - 61 + 0.432 * (z + 135), z + 136, 6, 39)
    chin = 18 * g(x, z + 225, 52, 33) - 8 * g(x, z + 184, 47, 15)
    return -(nose + brow + cheek + lips + chin) - 2 * side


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
    p = np.full(x.shape + (3,), (0.799, 0.636, 0.553))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.776, 0.493, 0.394), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.382, 0.214, 0.181), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.77)
    glaze(
        u - 84,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.104, 0.081, 0.071),
        0.94,
    )
    glaze(u - 82, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 26, z + 93, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 76 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.441)
    glaze(x, z + 147, 69, 25, (0.458, 0.201, 0.174), 1)
    glaze(x, z + 164, 42, 12, (0.793, 0.474, 0.409), 0.84)
    glaze(x, z + 143 - 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    for j in range(3):
        glaze(x, z - 74 - 19 * j + 0.0014 * x * x, 99, 2, (0.441, 0.288, 0.232), 0.51)
    for j in range(89):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Bone china", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 178, 6, -72)
    oval(ear, 0.014 * X, 0.013 * Y, 0.037 * Z, skin, H, 14, 10)
    ring(ear + s * 0.012 * X, Y * 0.013, Z * 0.029, 0.0041, H, skin)
    oval(ear + s * 0.016 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)

    # Recess opaque eyelids into the brow, sample highlight separately.
    def lid(u, k):
        return facepos(
            s * (44 + 84 * u), -3 + 10 * u + k * (16 if k > 0 else 11) * sin(pi * u), 3
        )

    def cornea(u, v):
        a, b = lid(u, -1), lid(u, 1)
        return a.lerp(b, v) + F * 0.003 * sin(pi * v) * sin(pi * u), H, (u, v)

    grid(28, 11, cornea, finish("Warm sclera" + str(s), (0.41, 0.344, 0.298)), s > 0)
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
    center = cornea(0.487, 0.502)[0] + F * 0.00045
    oval(
        center,
        X * 0.0069,
        Y * 0.0025,
        Z * 0.0069,
        finish("Hazel", (0.083, 0.054, 0.037), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00092, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 42 + 5 * s + 18 * sin(pi * i / 22) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00112 * (1 - u),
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
    lambda u: facepos(114 * u - 57, -143 - 0.0016 * (114 * u - 57) ** 2, 1.52),
    lambda u: 0.00057 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (44 + 84 * u), -3 + 10 * u + 14 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )


# The hair parts high over the right temple and sweeps into a low knot.
def cap(t, v):
    a = tau * v
    phi = (0.843 + 0.861 * (1 - cos(a)) - 0.117 * sin(2 * a) + 0.051 * cos(4 * a)) * (
        1 - t
    )
    return head + V(
        (0.101 * sin(phi) * sin(a), 0.017 - 0.126 * sin(phi) * cos(a), 0.152 * cos(phi))
    )


grid(32, 67, lambda t, v: (cap(t, v), H, (t, v)), hair)
bun = head + V((0, 0.134, -0.041))
oval(bun, 0.109 * X, 0.084 * Y, 0.117 * Z, hair, H, 31, 23)
for s in sides:
    for i in range(101):
        a = cap(rand(0.036, 0.757), 0.073)
        b = cap(i / 146, 0.046 + s * rand(0.063, 0.176))
        c = cap(0.251 + i * 0.0042, s * 0.27) + X * s * 0.014
        d = bun + X * s * 0.088 + Z * rand(-0.042, 0.071)

        def curl(t):
            p = path([a, b + Z * 0.006, c, d, bun + Y * 0.059 + Z * 0.089], t)
            return p + V(
                (
                    0.004 * sin(t * 16 + i),
                    0.004 * sin(t * 19 + i * 0.51),
                    0.005 * cos(t * 17 + i * 0.634),
                )
            )

        tube(
            curl,
            rand(0.0012, 0.0056),
            H,
            rng.choice([hair, hair, hair, sable, grey]),
            26,
            5,
        )
    for i in range(57):
        a = cap(rand(0.014, 0.264), s * rand(0.106, 0.214))
        b = head + V((s * rand(0.09, 0.102), -0.063, rand(-0.032, 0.016)))
        c = b + V((s * 0.007, 0.048, rand(-0.03, 0.021)))
        m = rng.choice([grey, hair, white])
        arc(
            [a, b, c, bun + X * s * 0.076 + Z * 0.052],
            lambda t: 0.0022 * sin(t * pi),
            H,
            m,
            23,
            4,
        )
    for i in range(16):
        a = tau * i / 16

        def ripple(t):
            q = a + 0.563 * cos(t * pi * 2) + t * 4
            return bun + V(
                (
                    0.106 * cos(q) * sin(pi * t),
                    0.089 * sin(q) * sin(pi * t),
                    0.117 * cos(t * pi),
                )
            )

        tube(ripple, 0.014, H, grey if i % 5 == 0 else hair, 24, 6)
    # Slender reading glasses and linked retainers.
    p = head + V((s * 0.042, -0.111, -0.014))
    ring(p, 0.032 * X + 0.005 * Y * s, 0.023 * Z, 0.0022, H, tar, 31)
    ring(p - F * 0.001, 0.033 * X + 0.006 * Y * s, 0.024 * Z, 0.0012, H, golden, 32)
    q = p + s * X * 0.032 + Y * 0.005
    arc(
        [
            q,
            q + s * X * 0.016,
            head + X * s * 0.094 + Z * 0.002,
            head + X * s * 0.096 + Y * 0.023 - Z * 0.026,
        ],
        0.00184,
        H,
        tar,
        24,
    )

    def chain(t):
        return path(
            [
                q,
                q + X * s * 0.011 - Z * 0.094,
                q + X * s * 0.029 - Z * 0.187,
                q + X * s * 0.063 + Y * 0.019 - Z * 0.239,
                q + X * s * 0.121 + Y * 0.107 - Z * 0.219,
            ],
            t,
        )

    for i in range(38):
        t = i / 37
        w = mix("Head", f"Chain.{s}", ease(t * 4))
        r = chain(t)
        u = (chain(min(1, t + 0.01)) - chain(max(0, t - 0.01))).normalized()
        ring(
            r,
            0.0059 * u,
            0.0034 * (X if i % 2 else Y),
            0.0013,
            w,
            tar if i % 5 == 0 else golden,
            9,
            4,
        )
arc(
    [
        head + V((i * 0.011, -0.113 - 0.004 * (1 - i * i), -0.009 - 0.004 * i * i))
        for i in [-1, 0, 1]
    ],
    0.0023,
    H,
    golden,
)
for i in range(3):
    p = head + V((-0.109, 0.008, 0.073 - 0.017 * i))
    arc([p, p + Y * 0.064 - Z * 0.044], 0.003, H, brass)
    bead(p, 0.009, H, golden)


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
        uv(411 + 9 * sin(tau * v), 589 - 87 * u),
    ),
    panel,
)
grid(
    17,
    43,
    lambda t, v: (
        head
        + V((0.059 * sin(tau * v), 0.007 - 0.059 * cos(tau * v), 0.211 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)


# Starched collar and fan-fold stock above the crossed satchel belt.
def collar(t, v):
    a = 0.246 + (tau - 0.492) * v
    r = 0.122 + 0.018 * t
    return V((r * sin(a), -0.013 - r * cos(a), 1.661 + t * (0.146 - 0.052 * cos(a))))


grid(
    16,
    36,
    lambda t, v: (collar(t, v), torso, uv(300 + 18 * sin(v * 18), 163 - 23 * t)),
    panel,
)
for t in [0.92, 1]:
    tube(lambda v: collar(t, v), 0.003, torso, welt, 38)
for i in range(4):

    def stock(v):
        a = tau * v
        return V(
            (
                (0.107 + 0.011 * i) * sin(a),
                -0.029 - (0.128 + 0.009 * i) * cos(a),
                1.719 + 0.017 * i - 0.035 * cos(a) + 0.009 * sin(i + 3 * a),
            )
        )

    tube(stock, 0.021, torso, panel, 42, 8, sampled(350, 161, 12, 17))
for j in range(3):

    def lace(t, v):
        return V(
            (
                (v - 0.5) * (0.077 + t * 0.099) + 0.032 * sin(t * 3 + j),
                -0.179 - 0.038 * t - 0.013 * sin(29 * v + t * 3) - 0.019 * j,
                1.721 - t * (0.231 - 0.047 * j + 0.022 * sin(4 * v + j)),
            )
        )

    grid(
        21, 36, lambda t, v: (lace(t, v), torso, uv(355 + 16 * v, 187 + 26 * t)), panel
    )
    tube(lambda v: lace(1, v), 0.0029, torso, cream, 44)
bead(V((0, -0.206, 1.716)), 0.029, torso, cream)


def strap(t, v):
    a = -1.23 + 2.111 * t + 0.263 * (v - 0.5)
    return jerkin(0.929 - 0.758 * t, a, 0.033)


grid(
    38,
    11,
    lambda t, v: (strap(t, v), jw(0.929 - 0.758 * t), uv(375 + 8 * v, 284 - 7 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: strap(t, v), 0.003, lambda t: jw(0.929 - 0.758 * t), welt, 38)
for i in range(6):
    t = 0.38 + 0.049 * i
    bead(jerkin(t, 0.473, 0.023), 0.012, jw(t), golden)
# Layered herald's mantle and tower badge. The rear is lined in madder.
for s in sides:

    def cw(t):
        return mix("Chest", f"Cape.{s}", ease(t * 3))

    for j in range(2):

        def mantle(t, v):
            a = s * (0.556 - 0.13 * t + v * (pi - 0.55 + 0.131 * t))
            r = (
                0.161
                + 0.213 * t
                - 0.032 * j
                + 0.047 * sin(pi * t)
                + 0.019 * t * sin(11 * a + t)
            )
            return V(
                (
                    r * sin(a),
                    -0.027 - r * (0.791 + 0.043 * j) * cos(a),
                    1.751
                    + 0.014 * j
                    + 0.063 * sin(t * pi) * sin(a) ** 2
                    - 0.019 * cos(a)
                    - t * (0.359 - 0.156 * j + 0.016 * cos(a * 7)),
                )
            )

        def velvet_uv(t, v):
            if j and v < 0.151:
                return uv(255 + 48 * v / 0.151, 178 + 104 * t)
            return uv(237 + 8 * sin(tau * v * 7), 232 + 39 * t)

        grid(24, 71, lambda t, v: (mantle(t, v), cw(t), velvet_uv(t, v)), panel, s > 0)
        for v in [0, 0.146]:
            tube(lambda t: mantle(t, v), 0.0047, cw, welt, 24)
        for t in [0.922, 0.977, 1]:
            tube(
                lambda v: mantle(t, v),
                0.0033,
                cw(t),
                welt if t != 0.977 else tar,
                81,
                5,
            )
        for i in range(12):
            v = (i + 0.5) / 12
            bead(mantle(0.95, v), 0.005, cw(0.95), golden)
    for j in range(2):

        def skirt(t, v):
            a = s * (
                0.102 + 0.191 * t + 0.073 * j + (pi - 0.102 - 0.191 * t - 0.073 * j) * v
            )
            r = (
                0.196
                + 0.218 * t**0.716
                + 0.019 * j
                + 0.028 * sin(pi * t)
                + 0.016 * sin(15 * a + t * 2)
            )
            h = 0.916 - 0.204 * j + 0.037 * cos(a * 4 + t) - 0.019 * sin(7 * a)
            return V((r * sin(a), -r * cos(a) + 0.079 * t * t, 1.248 - h * t))

        def wf(t, v):
            return mix("Root", f"Tail.{s}", ease(t * 2.02) * ease((1 - v) * 2.7))

        def skirtuv(t, v):
            if j:
                return uv(248 + 11 * sin(15 * v), 607 + 127 * t)
            if v < 0.064:
                return uv(276 + 21 * v / 0.064, 612 + 196 * t)
            return uv(217 + 11 * sin(22 * v), 693 + 89 * t)

        grid(24, 66, lambda t, v: (skirt(t, v), wf(t, v), skirtuv(t, v)), panel, s > 0)
        for v in [0, 0.027, 0.068, 0.674]:
            tube(lambda t: skirt(t, v), 0.003, lambda t: wf(t, v), welt, 34)
        for t in [0.963, 1]:
            tube(lambda v: skirt(t, v), 0.003, lambda v: wf(t, v), welt, 83)
        if j:
            for i in range(5):
                t = 0.19 + 0.162 * i
                oval(
                    skirt(t, 0.063) + F * 0.009,
                    X * 0.018,
                    Y * 0.008,
                    Z * 0.019,
                    golden,
                    wf(t, 0.063),
                    11,
                    7,
                )
                ring(
                    skirt(t, 0.063) + F * 0.017,
                    X * 0.013,
                    Z * 0.014,
                    0.002,
                    wf(t, 0.063),
                    welt,
                    13,
                )
for i in range(2):

    def petticoat(t, v):
        return V(
            (
                (v - 0.5) * (0.127 + 0.124 * t),
                -0.216 - 0.166 * t**0.683 - 0.013 * sin(28 * v) - i * 0.023,
                1.247 - t * (0.923 - 0.131 * i + 0.03 * sin(8 * v)),
            )
        )

    grid(
        21,
        41,
        lambda t, v: (petticoat(t, v), group("Hem"), uv(357 + 27 * v, 463 + t * 293)),
        panel,
    )
    tube(lambda v: petticoat(1, v), 0.003, group("Hem"), cream, 48)
for i in range(4):
    t = 0.233 + 0.026 * i
    tube(lambda v: jerkin(t, tau * v, 0.039), 0.021, jw(t), tar, 57)
    if i in [0, 3]:
        tube(lambda v: jerkin(t, tau * v, 0.058), 0.003, jw(t), welt, 63)
p = V((0, -0.267, 1.243))
for s in sides:
    arc(
        [p + Z * s * 0.033 + X * 0.056, p + Z * s * 0.033 - X * 0.056],
        0.006,
        waist,
        golden,
    )
    arc(
        [p + Z * 0.033 + X * s * 0.056, p - Z * 0.033 + X * s * 0.056],
        0.006,
        waist,
        golden,
    )
arc([p, p - X * 0.06], 0.005, waist, golden)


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
        lambda u, v: uv(207 + 12 * sin(tau * v), 858 + 63 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(211 + 13 * sin(tau * v), 902 + 54 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (219, 922))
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
            198 + 8 * sin(tau * v),
            323 + 39 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (230, 211))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(247, 278 if i < 0.55 else 296, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    # Crumpled linen cuff with ravelled folds and paired gilt catches.
    for i in range(4):
        t = 0.819 + i * 0.047
        tube(
            lambda v: sleeve(t + 0.017 * sin(tau * v * 4 + i), v),
            0.017,
            sw(t),
            panel,
            33,
            7,
            sampled(152, 427, 13, 21),
        )
    for i in [0.588, 0.669, 0.776]:
        tube(lambda v: sleeve(i, v), 0.009, sw(i), tar, 33, 6)
        q = max([sleeve(i, j / 33) for j in range(33)], key=lambda pt: pt.dot(F))
        bead(q, 0.013, sw(i), golden)
    c = weight if s > 0 else frame
    oval(
        (c + h) * 0.5 + X * s * 0.009, 0.043 * X, 0.047 * Y, 0.057 * Z, skin, w, 19, 12
    )
    ring(c, 0.029 * X, 0.036 * Z, 0.007, w, golden)
    for i in range(4):
        q = c + X * (i - 1.5) * 0.02
        start = h + X * (i - 1.5) * 0.019 + Z * 0.011
        points = [
            start,
            q + Y * 0.006 + Z * 0.051,
            q + F * 0.016 + Z * 0.041,
            q + F * 0.017 + Z * 0.017,
            q + F * 0.001 + Z * 0.011,
        ]
        arc(points, lambda t: 0.0129 - 0.003 * t, w, skin, 19, 9)
        for u in points[2:4]:
            bead(u, 0.011, w, skin)
            arc(
                [u + F * 0.009 + X * 0.007, u + F * 0.011, u + F * 0.009 - X * 0.007],
                0.00067,
                w,
                blush,
                6,
                4,
            )
        oval(
            points[-2] + F * 0.01 - Z * 0.003,
            0.0067 * X,
            0.002 * Y,
            0.008 * Z,
            cream,
            w,
            11,
            6,
        )
    arc(
        [
            h,
            c + Y * 0.034 - X * s * 0.028 + Z * 0.041,
            c + Y * 0.019 - X * s * 0.046 + Z * 0.012,
            c - X * s * 0.022 + Z * 0.007 + F * 0.013,
        ],
        lambda t: 0.023 - 0.011 * t,
        w,
        skin,
        21,
        9,
    )


# Three hollow graduated frames, each with an independent pivot.
# Flat-sided faces and bright narrow rims retain the square section.
def frame_strut(a, b, w, r):
    n = (b - a).normalized().cross(Y)
    corners = [
        a + Y * u * r * 0.71 + n * v * r
        for u, v in [(-1, -1), (-1, 1), (1, 1), (1, -1)]
    ]
    for i in range(4):
        u, v = corners[i], corners[(i + 1) % 4]
        grid(
            3,
            3,
            lambda t, s: (u.lerp(v, s) + (b - a) * t, w, (t, s)),
            golden if i % 2 == 0 else welt,
        )
        arc([u, u + (b - a)], 0.0019, w, brass, 4, 5)
    for i in range(1, 8):
        p = a.lerp(b, i / 8) - Y * r * 0.761
        arc([p, p + n * r * (0.832 if i == 4 else 0.46)], 0.00114, w, tar, 3, 4)


for j, (r, bone) in enumerate([(0.206, "Outer"), (0.126, "Middle"), (0.061, "Heart")]):
    w = group(bone)
    for k in range(4):
        p = axis + r * (Z * cos(pi * k / 2) + X * sin(pi * k / 2))
        q = axis + r * (Z * cos(pi * (k + 1) / 2) + X * sin(pi * (k + 1) / 2))
        frame_strut(p, q, w, 0.0123 - 0.0024 * j)
        bead(p, 0.014 - 0.002 * j, w, golden)
        bead(p + F * 0.01, 0.006, w, brass)
    for s in sides:
        h = [0.229, 0.198, 0.119][j]
        arc([axis + s * Z * r, axis + s * Z * h], 0.004, w, golden)
        ring(axis + s * Z * (r + 0.012), 0.008 * X, 0.009 * Z, 0.002, w, brass, 12)
arc([axis + Z * 0.056, axis - Z * 0.028], 0.003, w, golden)
oval(axis, 0.009 * X, 0.01 * Y, 0.028 * Z, golden, w, 9, 6)
w = group("Drop")
arc([dangle + Z * 0.012, dangle - Z * 0.079], 0.0041, w, brass)
oval(dangle - Z * 0.038, 0.019 * X, 0.016 * Y, 0.038 * Z, golden, w, 6, 4)
# A sealed glass polyhedron between two chased brass collars.
w = group("Weight")
arc([weight, vial + Z * 0.076], 0.016, w, golden)
for i in range(8):
    a = i * tau / 8
    n = X * sin(a) - Y * cos(a)
    arc(
        [
            vial + Z * 0.126 + n * 0.041,
            vial + Z * 0.068 + n * 0.05,
            vial + Z * 0.047 + n * 0.088,
            vial - Z * 0.057 + n * 0.088,
            vial - Z * 0.091 + n * 0.047,
        ],
        0.0046,
        w,
        golden,
        23,
        6,
    )
    bead(vial + Z * 0.047 + n * 0.088, 0.007, w, brass)
for z, r in [
    (0.156, 0.028),
    (0.128, 0.054),
    (0.071, 0.057),
    (0.046, 0.088),
    (-0.048, 0.088),
    (-0.091, 0.054),
    (-0.105, 0.036),
]:
    ring(vial + Z * z, r * X, r * Y, 0.006, w, golden, 16, 7)
for s in sides:
    oval(
        vial + Z * (0.142 if s > 0 else -0.095),
        X * 0.049,
        Y * 0.049,
        Z * 0.026,
        golden,
        w,
        16,
        7,
    )
arc([vial - Z * 0.096, vial - Z * 0.127], 0.012, w, golden)
ring(vial - Z * 0.124, X * 0.014, Z * 0.019, 0.004, w, brass)
w = group("Glass")
levels = [
    (-0.091, 0.016),
    (-0.063, 0.054),
    (-0.039, 0.076),
    (0.03, 0.076),
    (0.057, 0.056),
    (0.083, 0.017),
]
for i in range(10):
    for j, ((z, r), (zz, rr)) in enumerate(zip(levels, levels[1:])):

        def glass(t, v):
            a = tau * i / 10
            b = tau * (i + 1) / 10
            n = (X * sin(a) - Y * cos(a)).lerp(X * sin(b) - Y * cos(b), v)
            return vial + Z * (z + (zz - z) * t) + n * (r + (rr - r) * t)

        m = rose if j in [1, 2, 3] else ruby
        grid(
            3,
            3,
            lambda t, v: (glass(t, v), w, (t, v)),
            mirror if (i + j * 3) % 11 == 0 else m,
        )
        if j == 2:
            tube(lambda v: glass(0.56, v), 0.0017, w, mirror, 6, 4)
            bead(glass(0.67, 0.34), 0.003, w, mirror)
w = group("Tip")
p = vial - Z * 0.129
ring(p - Z * 0.015, Y * 0.01, Z * 0.017, 0.004, w, golden)
arc([p - Z * 0.027, p - Z * 0.058], 0.009, w, brass)
arc([p - Z * 0.047, p - Z * 0.102], 0.029, w, golden, 6, 15)
for z in [0.045, 0.098]:
    ring(p - Z * z, X * 0.029, Y * 0.029, 0.004, w, welt, 18)
# Double-gusset courier bag, measuring tubes, and sealed weight ticket.
w = group("Bag")
p = V((-0.257, -0.232, 1.039))


def body(t, v):
    a = tau * v

    def flat(x):
        return (1 if x >= 0 else -1) * abs(x) ** 0.361

    return p + V((0.113 * flat(sin(a)), -0.083 * flat(cos(a)), 0.249 * (t - 0.5)))


grid(
    15,
    44,
    lambda t, v: (body(t, v), w, uv(223 + 36 * sin(tau * v), 512 - 116 * t)),
    panel,
)
for t in [0.024, 0.513, 0.978]:
    tube(lambda v: body(t, v), 0.006, w, tar, 57)
for v in [0.082, -0.082, 0.331, 0.667]:
    tube(lambda t: body(t, v), 0.009, w, tar, 31)
    stitch(lambda t: body(t, v) + F * 0.008, w, welt, 17)
for j in [-1, 0, 1]:
    q = p + X * j * 0.061 + Z * 0.12
    arc(
        [q - Z * 0.076, q, q + Z * (0.061 + 0.033 * j)],
        0.022,
        w,
        cream if not j else brass,
        12,
        12,
    )
    for z in [0.011, 0.05 + 0.033 * j]:
        ring(q + Z * z, X * 0.022, Y * 0.022, 0.004, w, golden, 16)
for s in sides:
    q = p + F * 0.091 + X * s * 0.041
    arc([q + Z * 0.083, q, q - Z * 0.093], 0.013, w, tar)
    ring(q + F * 0.013, X * 0.018, Z * 0.018, 0.003, w, golden, 12)
    bead(q + F * 0.014 - Z * 0.049, 0.006, w, golden)
w = group("Invoice")


def paper(t, v):
    return V(
        (
            -0.103 + 0.067 * (v - 0.5),
            -0.317 - 0.151 * t - 0.009 * sin(8 * t),
            1.139 - t * (0.336 - 0.028 * sin(pi * v)),
        )
    )


grid(24, 13, lambda t, v: (paper(t, v), w, uv(299 + 18 * v, 458 + 108 * t)), panel)
ring(paper(0, 0.5) + Z * 0.02, 0.032 * X, 0.029 * Z, 0.004, w, golden, 18)
q = paper(0.634, 0.5)
oval(q + F * 0.006, 0.026 * X, 0.009 * Y, 0.027 * Z, ruby, w)
ring(q + F * 0.014, 0.019 * X, 0.019 * Z, 0.002, w, golden, 16)
for j in range(2):
    q = paper(0.046, 0.5) + X * (0.06 + 0.034 * j)
    arc([q + Z * 0.027, q - Z * (0.229 - 0.043 * j)], 0.013, w, brass)
    for z in [0, 0.207 - 0.043 * j]:
        ring(q - Z * z, X * 0.014, Y * 0.014, 0.004, w, golden, 16)

mesh.finish("Exact measure")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    step = float(name == "Move")
    gather = cue(3, 16, 25, 46)
    focus = cue(14, 32, 38, 50)
    cast = cue(34, 50, 50, 77)
    settle = cue(50, 64, 69, 95)
    gleam = cue(39, 50, 50, 61)
    hit = beat("Hit", 0.031, 0.219, 0.237, 0.877)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.044, 0.39, 0.737, 0.969)
    exchange = beat("Victory", 0.292, 0.52, 0.634, 0.872)
    kneel = beat("Yield", 0.038, 0.819)
    bow = beat("Yield", 0.482, 0.971)
    breath = sin(p)
    offset = V(
        (
            0.011 * breath
            + 0.042 * step * cos(p)
            - 0.064 * gather
            - 0.023 * cast
            + 0.072 * hit,
            -0.01 * breath + 0.053 * gather - 0.167 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.054 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.082 * cast
            - 0.093 * hit
            - 0.163 * kneel,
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
        + 0.537 * gather
        - 0.566 * cast
        + 0.239 * hit
        + 0.267 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.201 * cast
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
            +0.127
            - 0.065 * breath
            - 0.849 * gather
            + 0.434 * cast
            - 0.258 * hit
            + -0.431 * examine
            + 0.271 * exchange,
        )
        @ Q(
            X,
            -0.093
            + 0.023 * sin(2 * p)
            + 0.171 * gather
            - 0.092 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            + 0.219 * examine
            + 0.446 * bow,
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
                    + 0.096 * step
                    + 0.033 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        key(
            f"Cape.{s}",
            Q(
                X,
                0.058
                + 0.023 * cos(phase)
                + 0.204 * step
                + 0.106 * gather
                + 0.142 * cast
                + 0.219 * hit
                - 0.106 * bow,
            )
            @ Q(
                Y, s * (0.037 * sin(phase) - 0.061 * step - 0.038 * cast - 0.141 * hit)
            ),
        )
        key(
            f"Chain.{s}",
            Q(
                X,
                0.042 * sin(phase)
                - 0.148 * step
                - 0.108 * cast
                + 0.086 * hit
                - 0.391 * bow,
            )
            @ Q(
                Y,
                0.058 * cos(phase)
                + 0.161 * focus
                - 0.217 * cast
                + 0.138 * settle
                - 0.119 * exchange,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    -0.019 * sin(p)
                    + 0.229 * gather
                    + 0.073 * focus
                    - 0.115 * cast
                    - 0.064 * hit
                    + 0.11 * examine
                    + 0.196 * exchange
                    + 0.043 * bow,
                    0.115 * step * cos(p)
                    - 0.236 * gather
                    - 0.038 * focus
                    + 0.296 * cast
                    + 0.046 * hit
                    - 0.109 * examine
                    - 0.091 * exchange
                    - 0.081 * bow,
                    0.027 * cos(p)
                    + 0.068 * step
                    + 0.612 * gather
                    + 0.227 * focus
                    + 0.149 * cast
                    + 0.077 * hit
                    + 0.539 * examine
                    + 0.273 * exchange
                    + 0.094 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.072 * sin(p)
                    + 0.414 * gather
                    - 0.279 * cast
                    - 0.163 * hit
                    + 0.348 * examine,
                )
                @ Q(
                    X,
                    0.036 * sin(phase)
                    + 0.146 * gather
                    - 0.384 * cast
                    + 0.134 * settle
                    + 0.429 * hit
                    - 0.09 * examine
                    + 0.266 * exchange
                    - 0.196 * bow,
                )
                @ Q(
                    Y,
                    0.021 * cos(p)
                    - 0.217 * gather
                    + 0.232 * cast
                    - 0.273 * hit
                    + 0.121 * examine
                    - 0.241 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.022 * breath
                    + 0.109 * gather
                    + 0.038 * focus
                    - 0.464 * cast
                    + 0.046 * hit
                    + 0.083 * examine
                    - 0.218 * exchange
                    + 0.053 * bow,
                    -0.137 * step * cos(p)
                    + 0.176 * gather
                    + 0.136 * focus
                    - 0.484 * cast
                    - 0.137 * settle
                    - 0.069 * hit
                    - 0.129 * examine
                    - 0.137 * exchange
                    - 0.021 * bow,
                    0.019 * sin(p)
                    + 0.064 * step
                    + 0.149 * gather
                    + 0.239 * focus
                    + 0.397 * cast
                    + 0.038 * hit
                    + 0.561 * examine
                    - 0.232 * exchange
                    - 0.048 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.036 * sin(p)
                    + 0.128 * gather
                    - 0.036 * cast
                    - 0.348 * hit
                    - 0.209 * examine,
                )
                @ Q(
                    X,
                    0.058 * sin(phase)
                    + 0.249 * gather
                    + 0.372 * focus
                    - 0.742 * cast
                    - 0.468 * settle
                    - 0.21 * hit
                    - 0.146 * examine
                    + 0.123 * exchange
                    + 0.377 * bow,
                )
                @ Q(
                    Y,
                    0.058 * cos(p)
                    + 0.156 * gather
                    + 0.015 * cast
                    + 0.338 * hit
                    + 0.061 * examine,
                )
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.611 + Y * 0.296 - Z * 0.791
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key(
        "Invoice",
        Q(Y, 0.038 * breath + 0.134 * focus - 0.166 * cast + 0.119 * hit)
        @ Q(
            X, -0.023 - 0.037 * sin(p) - max(0, clearance - 0.109) * 1.297 - 0.134 * hit
        ),
    )
    key(
        "Bag",
        Q(Y, 0.086 * sin(p) + 0.149 * gather - 0.082 * cast + 0.185 * hit + 0.166 * bow)
        @ Q(X, 0.11 * step * cos(p) + 0.026 * breath - 0.043 * cast + 0.08 * settle),
    )
    # Lift the frames and sight along their common centre. The vial follows
    # the wrist late, travelling under it before the counterweight catches up.
    key(
        "Outer",
        Q(
            X,
            -0.128
            + 0.124 * sin(p)
            + 0.13 * step * cos(p)
            - 0.319 * gather
            + 0.224 * focus
            + 0.361 * cast
            - 0.277 * settle
            - 0.513 * hit
            - 0.241 * examine
            + 0.143 * exchange
            + 0.041 * bow,
        )
        @ Q(
            Y,
            0.079 * sin(p)
            - 0.066 * gather
            + 0.246 * cast
            + 0.057 * hit
            - 0.032 * exchange
            + 0.124 * bow,
        ),
    )
    key(
        "Middle",
        Q(
            Z,
            0.343 * sin(p)
            - 0.632 * gather
            + 0.327 * focus
            + 2.128 * cast
            - 0.782 * settle
            + 0.742 * hit
            + 0.961 * examine
            - 0.867 * exchange,
        ),
    )
    key(
        "Heart",
        Q(
            Z,
            -0.633 * sin(p)
            + 0.773 * gather
            - 0.257 * focus
            - 2.612 * cast
            + 0.724 * settle
            - 0.939 * hit
            - 1.102 * examine
            + 0.749 * exchange,
        ),
    )
    key(
        "Drop",
        Q(
            X,
            0.193 * sin(p)
            - 0.262 * step * cos(p)
            - 0.146 * focus
            - 0.219 * cast
            + 0.082 * hit
            - 0.269 * exchange,
        )
        @ Q(Y, 0.071 * cos(p) + 0.172 * focus - 0.276 * cast - 0.142 * hit),
    )
    key(
        "Weight",
        Q(
            X,
            -0.084
            + 0.164 * sin(p)
            - 0.211 * step * cos(p)
            + 0.297 * gather
            + 0.371 * focus
            - 0.653 * cast
            - 0.057 * gleam
            + 0.446 * settle
            + 0.443 * hit
            + 0.027 * examine
            + 0.194 * exchange
            - 0.481 * bow,
        )
        @ Q(
            Y,
            0.097 * cos(p)
            - 0.141 * gather
            - 0.047 * cast
            - 0.134 * hit
            + 0.129 * exchange,
        ),
    )
    key(
        "Glass",
        Q(
            Z,
            0.629 * sin(p)
            - 0.733 * gather
            + 0.453 * focus
            + 2.95 * cast
            - 1.012 * settle
            + 0.461 * hit
            - 0.969 * examine
            + 0.863 * exchange,
        ),
    )
    key(
        "Tip",
        Q(
            X,
            0.103 * cos(p)
            + 0.317 * step * cos(p)
            + 0.613 * gather
            - 0.417 * focus
            + 0.432 * cast
            - 0.597 * gleam
            + 0.698 * settle
            + 0.216 * hit
            - 0.329 * exchange,
        )
        @ Q(Y, 0.061 * sin(p) + 0.296 * focus - 0.034 * cast - 0.231 * hit),
    )


counts = dict(Idle=128, Move=48, Attack=98, Hit=28, Victory=114, Yield=78)
bake(rig, tuple(counts.values()), pose)
