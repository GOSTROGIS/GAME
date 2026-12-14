"""Nima Sorn • Keeper of One Shadow. Blender 4.3 -- model.glb."""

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
    "Nima Sorn", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(39976)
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
    elbow = V((s * 0.318, 0.009, 1.304))
    wrist = V((s * 0.36, -0.304, 1.291)) if s < 0 else V((0.352, -0.124, 1.031))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, f"Forearm.{s}")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
handle = arms[-1][2] + V((-0.002, -0.077, -0.039))
dial = handle - 0.159 * Z
joint("Gauge", handle, dial, "Hand.-1")
joint("Handwheel", dial, dial - 0.057 * Y, "Gauge")
pack = V((0, 0.156, 1.491))
joint("Pack", pack, pack - 0.278 * Z, "Chest")
hinge = V((0.371, 0.212, 1.879))
joint("Screen", hinge, hinge + X * 0.399, "Pack")
joint("Shadow", hinge - 0.041 * Z, hinge - 0.517 * Z, "Screen")
beam = V((-0.323, 0.211, 2.201))
joint("Roof", beam, beam + 0.644 * X, "Pack")

mesh.sculpt()
panel = mesh.front = paint(
    "Black canvas",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/nima-sorn-keeper-of-one-shadow-v1.png",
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
    return (x / 573, 1 - y / 860)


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


skin = finish("Soot shadow", (0.317, 0.177, 0.119))
blush = finish("Warm ochre", (0.213, 0.093, 0.067))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Coal", (0.016, 0.011, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.136, 0.107, 0.081))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000482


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
    (-281, 1, -146, 0.5),
    (-274, 49, -121, 79),
    (-245, 87, -79, 134),
    (-203, 117, -39, 161),
    (-155, 136, -14, 173),
    (-113, 153, -5, 191),
    (-74, 162, -4, 196),
    (-41, 171, -1, 199),
    (0, 167, 3, 192),
    (61, 172, 6, 194),
    (128, 169, 13, 193),
    (174, 156, 22, 181),
    (217, 142, 22, 162),
    (254, 103, 21, 122),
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
    s = x / 163
    x = abs(x)
    nose = (
        38 * g(x, z - 11, 21, 71)
        + 51 * g(x, z + 48, 24, 54)
        + 57 * g(x, z + 81, 23, 19)
        + 26 * g(x - 27, z + 87, 19, 14)
    )
    brow = (
        27 * g(x - 77, z - 43 - 6 * s, 49, 21)
        - 25 * g(x - 74, z, 42, 29)
        + 14 * g(x - 72, z + 6, 26, 17)
    )
    cheeks = (
        23 * g(x - 96, z + 47, 49, 36)
        - 10 * g(x - 103, z + 144, 34, 59)
        + 4 * g(x - 86, z + 22, 43, 6)
    )
    lips = (
        26 * g(x, z + 151, 57, 49)
        + 12 * g(x - 16, z + 139, 26, 11)
        + 24 * g(x, z + 161, 37, 11)
    )
    lips -= 8 * g(x - 65 + 0.51 * (z + 139), z + 136, 7, 36)
    chin = 16 * g(x, z + 231, 47, 41) - 6 * g(x, z + 187, 44, 11)
    return -(nose + brow + cheeks + lips + chin) - 2.5 * s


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
    p = np.full(x.shape + (3,), (0.693, 0.512, 0.419))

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
    glaze(u - 69, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 27, z + 99, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 54, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 62 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.284)
    glaze(x, z + 151, 69, 25, (0.521, 0.191, 0.162), 1)
    glaze(x, z + 164, 42, 12, (0.793, 0.474, 0.409), 0.84)
    glaze(x, z + 149 + 0.0016 * x * x, 52, 2, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    for j in range(3):
        glaze(x, z - 74 - 19 * j + 0.0014 * x * x, 99, 2, (0.441, 0.288, 0.232), 0.31)
    glaze(-94, z + 60, 47, 33, (0.122, 0.076, 0.067), 0.31)
    glaze(x + 117 - 0.29 * z, z + 56, 17, 56, (0.081, 0.059, 0.042), 0.73)
    glaze(x - 76 + 0.33 * z, z + 67, 31, 14, (0.141, 0.127, 0.118), 0.37)
    glaze(x - 56 - 0.151 * z, z - 76, 18, 54, (0.078, 0.073, 0.067), 0.38)
    glaze(x - 115 + 0.147 * z, z + 85, 8, 32, (0.161, 0.148, 0.145), 0.52)
    glaze(x - 119 + 0.367 * z, z + 59, 11, 17, (0.221, 0.169, 0.156), 0.61)
    for j in range(237):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Lamp soot", p, 0.613)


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
            s * (36 + 76 * u), -5 + 10 * u + k * (14 if k > 0 else 10) * sin(pi * u), 3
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
    center = cornea(0.451, 0.527)[0] + F * 0.00045
    oval(
        center,
        X * 0.0064,
        Y * 0.0025,
        Z * 0.0064,
        finish("Cold hazel", (0.079, 0.066, 0.049), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00131, H, pearl)
    for i in range(42):
        x = 21 + 2.57 * i
        z = 35 + 4 * s + 15 * sin(pi * i / 39) + rand(-6, 4)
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
    lambda u: facepos(104 * u - 52, -149 - 0.0016 * (104 * u - 52) ** 2, 1.52),
    lambda u: 0.00093 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (36 + 76 * u), -5 + 10 * u + 12 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )
for s in sides:
    p = facepos(s * 23, -93, 2)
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


# Crooked part pulled back to a topknot. Strands run down the temple
# in the hollows left between the cheek and the ear.
def cap(t, v):
    a = tau * v
    phi = (0.877 + 0.848 * (1 - cos(a)) - 0.211 * sin(2 * a) + 0.047 * cos(a * 6)) * (
        1 - t
    )
    return head + V(
        (0.097 * sin(phi) * sin(a), 0.013 - 0.117 * sin(phi) * cos(a), 0.153 * cos(phi))
    )


grid(28, 67, lambda t, v: (cap(t, v), H, (t, v)), hair)
bun = head + V((0.029, 0.068, 0.135))
oval(bun, 0.068 * X, 0.078 * Y, 0.067 * Z, hair, H, 34, 19)
for s in sides:
    for i in range(64):
        k = i / 63
        p = cap(0.021 + 0.762 * k, 0.047)
        q = cap(0.068 + 0.543 * k, 0.049 + s * 0.114) + Z * 0.008
        r = cap(0.052 + 0.601 * k, s * 0.271) + s * 0.011 * X
        end = bun + s * X * rand(0.051, 0.073) + Z * rand(-0.046, 0.036)

        def strand(t):
            a = path([p, q, r, end, bun + Z * 0.071 + Y * 0.019], t)
            return a + V(
                (
                    0.004 * cos(17 * t + i),
                    0.007 * sin(11 * t + 0.137 * i),
                    0.006 * sin(16 * t + 0.239 * i),
                )
            )

        tube(
            strand,
            lambda t: 0.005 * sin(pi * t) ** 0.31 + 0.0006,
            H,
            [sable, hair, tar, hair][i % 4],
            33,
            5,
        )
    for i in range(27):
        d = V((rand(-0.01, 0.012), rand(-0.009, 0.011), rand(-0.022, 0.016)))

        def fringe(t):
            return path(
                [
                    cap(0.143, s * 0.089),
                    head + V((0.079 * s, -0.071, 0.043)) + d,
                    head + V((0.094 * s, -0.029, 0.009)) + d * 0.667,
                    head + V((s * 0.093, -0.051, -0.074)) + d,
                    head + V((0.099 * s, -0.008, -0.109)) + d,
                ],
                t,
            ) + 0.005 * X * sin(t * 11 + i * 0.314)

        tube(
            fringe,
            lambda t: 0.00241 * (1 - t) ** 0.527,
            H,
            [sable, hair, tar][i % 3],
            24,
            5,
        )
for i in range(76):
    q = tau * i / 76

    def tuck(t):
        a = tau * t
        r = 0.064 + 0.009 * cos(q * 9) + 0.005 * sin(a * 4 + i)
        return bun + V(
            (r * sin(q + 2 * t) * sin(a), r * cos(q + 2 * t) * sin(a), r * cos(a))
        )

    tube(tuck, 0.0021 if i % 4 else 0.0009, H, [sable, hair, tar, hair][i % 4], 26, 5)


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
        uv(231 + 9 * sin(v * tau), 449 - 113 * u),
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


# The noon gauges read an outer ring of sixty minutes and a
# shorter inlaid scale with quarters and a moving index.
brass = finish("Cooled brass", (0.257, 0.153, 0.079), 0.714, 0.411)
steel = finish("Oil blackened fittings", (0.051, 0.046, 0.041), 0.551, 0.427)
canvas = finish("Blackout canvas", (0.017, 0.016, 0.019), 0.076, 0.763)
gaugeface = finish("Yellowed vellum", (0.511, 0.398, 0.252), 0.062, 0.693)


def gauge(c, r, w, pointer=None):
    oval(c, X * r, Y * 0.021, Z * r, steel, w, 23, 11)
    o = c + F * 0.021
    oval(o, X * r * 0.896, Y * 0.006, Z * r * 0.896, gaugeface, w, 23, 11)
    for scale, t, m in [
        (1, 0.003, brass),
        (0.886, 0.006, golden),
        (0.769, 0.0017, tar),
    ]:
        ring(o + F * 0.007 * scale, X * r * scale, Z * r * scale, t, w, m, 36)
    for i in range(24):
        a = i * tau / 24
        axis = (X * sin(a) + Z * cos(a)) * r
        tube(
            lambda t: o + 0.006 * F + axis * (0.764 - t * (0.121 if i % 3 else 0.244)),
            0.0014,
            w,
            sable,
            2,
            4,
        )
    o += F * 0.009
    arc(
        [o - X * 0.113 * r, o, o + (0.187 * X + 0.591 * Z) * r],
        0.0027,
        pointer or w,
        fold,
        7,
    )
    bead(o, 0.005, w, brass)


for i in range(6):

    def foldline(t):
        a = t * tau
        return V(
            (
                sin(a) * (0.149 - 0.009 * i),
                -0.032 - (0.137 - 0.008 * i) * cos(a),
                1.635 + 0.029 * i - 0.051 * cos(a) + 0.023 * sin(a + 0.611 * i),
            )
        )

    tube(
        foldline,
        lambda t: 0.027 + 0.004 * sin(t * 17),
        torso,
        panel,
        41,
        11,
        sampled(223, 254, 14, 13),
    )
for s in sides:

    def skirt(t, v):
        a = s * (0.399 + 0.244 * (1 - t) + 2.536 * v)
        if t < 0.49:
            x, y, z = (
                0.297 - 0.039 * (t / 0.49),
                0.231 - 0.019 * (t / 0.49),
                0.786 + 0.296 * (t / 0.49),
            )
            return V(
                (
                    (x + 0.011 * sin(14 * a)) * sin(a),
                    -y * cos(a) - 0.016,
                    z + 0.038 * cos(a * 3) * (1 - t / 0.49),
                )
            )
        return jerkin(0.134 + 0.826 * (t - 0.49) / 0.51, a, 0.028)

    def swt(t):
        return mix(f"Tail.{s}", "Chest", ease((t - 0.431) / 0.28))

    grid(
        41,
        64,
        lambda t, v: (skirt(t, v), swt(t), uv(189 + 13 * sin(v * 17), 517 - 217 * t)),
        panel,
        s < 0,
    )
    for b in [0, 1]:
        tube(lambda t: skirt(t, b), 0.005, swt, tar, 36, 6)
        stitch(lambda t: skirt(t, b * 0.978 + 0.013), swt, welt, 48, 0.0019)
    tube(lambda v: skirt(0.014, v), 0.004, swt(0), welt, 32)
    for j in range(8):
        t = 0.157 + j * 0.097
        bead(skirt(t, 0.047) + 0.007 * F, 0.007, swt(t), brass)

    # Crossed braces, edge-stitched with a row of tiny brass rivets.
    def brace(t):
        return (
            path(
                [
                    V((0.223 * s, -0.141, 1.104)),
                    V((0.109 * s, -0.181, 1.254)),
                    V((0, -0.214, 1.399)),
                    V((-0.172 * s, -0.197, 1.628)),
                    V((-0.189 * s, -0.089, 1.757)),
                    V((-0.158 * s, 0.126, 1.692)),
                    pack,
                ],
                t,
            )
            + F * 0.011 * s
        )

    for i in range(-3, 4):
        tube(
            lambda t: brace(t) + X * i * 0.008,
            0.0089,
            torso,
            tar if abs(i) < 3 else welt,
            41,
            7,
        )
    stitch(lambda t: brace(t) + F * 0.008, torso, brass, 41, 0.0021)
    for i in [0.061, 0.236, 0.469]:
        c = brace(i)
        ring(c, 0.033 * X, 0.029 * Z, 0.004, torso, brass, 12)
for i in range(2):
    p = V((0, -0.033, 1.162 + 0.081 * i))
    for j in range(6):
        ring(
            p + 0.008 * j * Z,
            X * (0.253 - i * 0.031),
            Y * (0.189 - i * 0.024),
            0.008,
            waist,
            tar if 0 < j < 5 else welt,
            41,
        )
    c = p + 0.025 * Z + F * (0.198 - i * 0.026)
    ring(c, X * 0.044, Z * 0.031, 0.006, waist, brass, 12)
    arc([c - X * 0.044, c + 0.016 * X], 0.004, waist, brass)
for p, r, w in [
    (V((-0.194, -0.169, 1.568)), 0.044, torso),
    (V((0.204, -0.219, 1.133)), 0.053, waist),
]:
    gauge(p, r, w)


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
        lambda u, v: uv(172 + 14 * sin(v * tau), 556 + 137 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(162 + 13 * sin(v * tau), 785 - 51 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (162, 754))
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
            157 + 13 * sin(tau * v),
            265 + 65 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (157, 284))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(144, 311 if i < 0.55 else 332, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    for j in range(6):
        i = 0.611 + 0.014 * j
        tube(
            lambda t: sleeve(i + 0.014 * sin(tau * t * 4 + j * 0.172), t),
            0.013,
            sw(i),
            panel,
            32,
            7,
            sampled(127, 347, 14, 14),
        )
    for i in [0.781, 0.857, 0.923, 0.969]:
        tube(lambda t: sleeve(i, t), 0.009, sw(i), tar if i < 0.93 else welt, 31, 8)
        bead(
            max((sleeve(i, j / 19) for j in range(19)), key=lambda p: p.dot(F)),
            0.009,
            sw(i),
            brass,
        )
    for i in range(7):
        t = 0.818 + 0.026 * i
        v, k = 0.043, 0.134
        a = leg(t, v)
        b = leg(t + 0.026, k)
        arc([a, b], 0.0031, lw(t), welt, 5, 4)
        arc([leg(t, k), leg(t + 0.026, v)], 0.0031, lw(t), welt, 5, 4)
    if s < 0:
        oval(
            h + F * 0.042 - Z * 0.004, 0.054 * X, 0.059 * Y, 0.037 * Z, skin, w, 23, 13
        )
        for j in range(4):
            v = (j - 1.5) * 0.024
            q = handle + X * v
            knuckle = q + F * 0.011 + Z * (0.043 - 0.004 * abs(v / 0.02))
            end = q + Y * 0.006 - Z * 0.023
            pts = [
                h + X * (0.794 * v) + Z * 0.016,
                knuckle,
                knuckle + 0.023 * F - 0.029 * Z,
                q + F * 0.027 - Z * 0.011,
                end,
            ]
            arc(pts, lambda t: 0.0136 - 0.0034 * t, w, skin, 21, 8)
            for p in pts[1:4]:
                bead(p, 0.012, w, skin)
                arc(
                    [
                        p - 0.007 * X + 0.009 * F,
                        p + 0.0124 * F,
                        p + 0.007 * X + 0.009 * F,
                    ],
                    0.00071,
                    w,
                    blush,
                    6,
                )
            oval(pts[3] + F * 0.01, X * 0.007, Y * 0.003, Z * 0.009, blush, w)
        arc(
            [
                h + 0.036 * X,
                h + 0.056 * X + F * 0.044,
                handle + 0.066 * X + 0.004 * Z,
                handle + 0.045 * X - 0.019 * Z,
            ],
            lambda t: 0.023 - 0.011 * t,
            w,
            skin,
            18,
            9,
        )
    else:
        oval(h - 0.049 * Z, 0.033 * X, 0.047 * Y, 0.068 * Z, skin, w)
        for j in range(4):
            q = h + Y * (j - 1.5) * 0.022
            a = q - 0.093 * Z + X * 0.009
            b = q - (0.149 - 0.006 * abs(1 - j)) * Z - X * 0.014
            c = b - 0.029 * Z - 0.019 * X
            arc([q - 0.039 * Z, a, b, c], lambda t: 0.013 - 0.004 * t, w, skin, 17, 8)
            bead(a, 0.013, w, skin)
            oval(c + 0.007 * X + 0.006 * Z, X * 0.003, Y * 0.006, Z * 0.008, blush, w)
        arc(
            [
                h,
                h + 0.013 * X - 0.059 * Y - 0.066 * Z,
                h - 0.023 * X - 0.061 * Y - 0.107 * Z,
            ],
            lambda t: 0.022 - 0.009 * t,
            w,
            skin,
            17,
            9,
        )

# Bar, pendant frame, ratchet and needle move as an assembly.
w = group("Gauge")
arc([handle - X * 0.133, handle + X * 0.095], 0.017, w, tar, 14, 11)
for side in [-1, 1]:
    for u in [0.067, 0.083]:
        ring(handle + X * u * side, Y * 0.018, Z * 0.018, 0.004, w, brass)
    p = handle + 0.077 * side * X
    arc([p, p - Z * 0.098, dial + X * 0.067 * side, dial], 0.011, w, brass, 19, 9)
    ring(p, 0.018 * X, 0.018 * Z, 0.004, w, steel)
    bead(p + F * 0.013, 0.008, w, golden)
gauge(dial, 0.077, w, group("Handwheel"))
ring(dial - 0.092 * Z, 0.023 * X, 0.026 * Z, 0.006, w, golden)
w = group("Pack")
oval(pack, X * 0.213, Y * 0.072, Z * 0.283, tar, w, 27, 19)
# The drive drum is bolted to the underside of the articulated canopy.
# Twin leather traces and a spool of tarred line cross the cushion.
c = pack + 0.079 * Y
oval(c, 0.134 * X, 0.018 * Y, 0.134 * Z, steel, w, 31, 9)
for r in [0.032, 0.073, 0.113, 0.129]:
    ring(c + Y * 0.019, X * r, Z * r, 0.004, w, brass, 36)
for j in range(12):
    a = tau * j / 12
    d = X * sin(a) + Z * cos(a)
    q = c + 0.022 * Y
    arc([q + d * 0.031, q + d * 0.104], 0.003, w, brass, 5)
    bead(q + d * 0.122, 0.006, w, golden)
for side in [-1, 1]:
    a = pack + 0.157 * side * X
    for i in [-1, 0, 1]:
        arc(
            [
                a - 0.291 * Z + i * X * 0.008,
                a + i * X * 0.009 + Y * 0.079 - 0.128 * Z + 0.018 * side * X,
                a + i * X * 0.009 + Y * 0.079 + 0.128 * Z + 0.018 * side * X,
                a + i * X * 0.008 + 0.298 * Z,
            ],
            0.011,
            w,
            tar if i == 0 else welt,
            23,
            7,
        )
    for j in range(9):
        bead(a + Y * 0.089 + X * 0.018 * side + Z * (j - 4) * 0.029, 0.005, w, brass)


def rod(a, b, w, r=0.014):
    arc([a, b], r, w, steel, 7, 9)
    d = (b - a).normalized()
    n = (d.cross(Z) if abs(d.z) < 0.912 else d.cross(Y)).normalized()
    for i in [0, 0.081, 0.929, 1]:
        p = a.lerp(b, i)
        ring(p, n * (r + 0.002), d.cross(n) * (r + 0.002), 0.004, w, brass, 14, 5)


for s in sides:
    p = V((s * 0.323, 0.211, 1.126))
    v = V((s * 0.323, 0.211, 2.201))
    rod(p, v, w, 0.019)
    for z in [1.264, 1.578, 1.781]:
        a = V((0, 0.203, z))
        rod(a, a + s * 0.323 * X, w)
        bead(a + s * 0.323 * X, 0.028, w, brass)
    for z in [1.879, 2.201]:
        a = V((s * 0.323, 0.211, z))
        ring(a, 0.036 * X, 0.036 * Z, 0.007, w, brass)
        bead(a, 0.026, w, steel)
        bead(a + 0.023 * F, 0.013, w, golden)
for i in range(2):
    a = V((-0.323, 0.211, 1.614 - 0.119 * i))
    b = a - 0.113 * X
    rod(a, b, w, 0.011)
    gauge(b, 0.063 - 0.014 * i, w)
rod(V((0.323, 0.211, 1.879)), hinge, w)
w = group("Roof")


def canopy(t, v):
    x = -0.497 + 1.634 * v
    y = -0.476 + 0.904 * t
    return V(
        (
            x,
            y,
            2.457
            - 0.227 * abs(t * 2 - 1) ** 2
            - 0.049 * sin(v * pi * 4) ** 2 * sin(pi * t),
        )
    )


for i in range(4):

    def panel_at(t, v):
        return canopy(t, (v + i) / 4)

    grid(33, 19, lambda t, v: (panel_at(t, v), w, uv(162 + 74 * v, 76 + 23 * t)), panel)
    for j in [0, 1]:
        tube(lambda t: panel_at(t, j), 0.011, w, steel, 31)
        stitch(lambda t: panel_at(t, 0.017 if j == 0 else 0.982), w, welt, 19, 0.0019)
        tube(lambda v: panel_at(j, v), 0.012, w, tar, 16)
        bead(panel_at(j, 0), 0.018, w, brass)
for i in [0, 0.499, 1]:
    tube(lambda v: canopy(i, v), 0.012, w, steel, 53)
for s in sides:
    a = beam + (0.646 * X if s > 0 else V())
    v = 0.5 if s > 0 else 0
    for j in [0, 0.5, 1]:
        p = canopy(j, v)
        rod(a, p, w, 0.009)
        ring(p, X * 0.014, Z * 0.018, 0.004, w, brass)
# The silhouette is made directly in the curtain weave. The figure and
# the pins share the same cloth joint even when the free edge is thrown.
y, x = np.mgrid[0:1:512j, 0:1:304j]


def ellipse(a, b, r, h):
    return ((x - a) / r) ** 2 + ((y - b) / h) ** 2 <= 1


def stroke(a, b, c, d, r):
    t = np.clip(
        ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1
    )
    return (x - a - t * (c - a)) ** 2 + ((y - b - t * (d - b)) * 1.629) ** 2 < r * r


child = (
    ellipse(0.354, 0.724, 0.151, 0.104)
    | ellipse(0.419, 0.681, 0.086, 0.049)
    | ellipse(0.499, 0.704, 0.023, 0.01)
)
child |= stroke(0.355, 0.664, 0.351, 0.538, 0.078) | ellipse(0.346, 0.452, 0.144, 0.194)
child |= (
    stroke(0.407, 0.555, 0.632, 0.586, 0.046)
    | stroke(0.621, 0.585, 0.793, 0.646, 0.04)
    | stroke(0.746, 0.627, 0.91, 0.665, 0.016)
)
child |= stroke(0.276, 0.519, 0.206, 0.297, 0.049) | stroke(
    0.202, 0.316, 0.249, 0.223, 0.031
)
child |= stroke(0.281, 0.338, 0.317, 0.056, 0.066) | stroke(
    0.431, 0.328, 0.489, 0.089, 0.064
)
child |= stroke(0.315, 0.054, 0.362, 0.052, 0.052) | stroke(
    0.482, 0.081, 0.568, 0.051, 0.043
)
depth = (
    0.19
    + 0.013 * np.cos(x * 31)
    + 0.006 * np.sin(y * 441)
    + noise.normal(0, 0.013, x.shape)
)
depth[child] *= 0.247
cloth = pigment("One shadow", np.dstack([depth * 0.961, depth * 0.942, depth * 1.017]))
w = group("Screen")
rod(hinge, hinge + X * 0.674, w)
sw = group("Shadow")


def fabric(t, v):
    return hinge + V(
        (
            0.034 + 0.607 * v,
            0.013 * sin(19 * v + t) + 0.009 * sin(14 * t + v) + 0.021 * t * t,
            -0.054 - 0.891 * t + 0.009 * sin(7 * v + t),
        )
    )


grid(55, 41, lambda t, v: (fabric(t, v), sw, (v, 1 - t)), cloth)
rod(hinge - Z * 0.997, hinge + X * 0.674 - Z * 0.997, sw)
for t in [0, 1]:
    tube(lambda v: fabric(t, v), 0.008, sw, tar, 31)
    tube(lambda u: fabric(u, t), 0.006, sw, tar, 31)
    stitch(lambda v: fabric(t * 0.977 + 0.011, v), sw, welt, 33)
    for v in [0, 0.293, 0.684, 1]:
        p = fabric(t, v)
        q = hinge + X * (0.034 + 0.607 * v) - 0.997 * t * Z
        arc([p, q], 0.005, sw, brass, 6)
        ring(p + F * 0.006, 0.012 * X, 0.017 * Z, 0.004, sw, brass, 14)
for t, v in [
    (0.172, 0.351),
    (0.335, 0.905),
    (0.943, 0.364),
    (0.913, 0.543),
    (0.342, 0.241),
    (0.769, 0.252),
]:
    p = fabric(t, v)
    for d in [-1, 1]:
        bead(p + F * 0.006 * d, 0.01, sw, brass)
        bead(p + F * 0.014 * d, 0.005, sw, golden)

mesh.finish("The missing witness")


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
    key("Hem", Q(X, -max(0, (clearance - 0.079) * 1.9)))
    turn = Q(
        Z,
        0.028 * breath
        + 0.052 * step * sin(p)
        - 0.271 * gather
        + 0.431 * cast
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
            -0.274
            - 0.067 * breath
            + 0.441 * gather
            - 0.197 * cast
            + 0.38 * hit
            + 0.947 * examine
            - 0.127 * exchange,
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
        if s < 0:
            target = h + V(
                (
                    -0.021 * sin(p)
                    + 0.213 * gather
                    - 0.161 * focus
                    - 0.136 * hit
                    + 0.309 * examine
                    - 0.277 * exchange
                    - 0.038 * bow,
                    0.126 * step * cos(p)
                    - 0.089 * gather
                    + 0.026 * focus
                    - 0.114 * settle
                    - 0.164 * hit
                    - 0.069 * examine
                    - 0.142 * exchange
                    - 0.014 * bow,
                    0.024 * cos(p)
                    + 0.046 * step
                    + 0.302 * gather
                    + 0.199 * focus
                    + 0.121 * settle
                    + 0.168 * hit
                    + 0.498 * examine
                    - 0.316 * exchange
                    - 0.151 * bow,
                )
            )
            target = target.lerp(V((-0.007, -0.821, 1.486)), cast)
            rotation = (
                Q(
                    Z,
                    0.062 * breath
                    + 0.171 * gather
                    - 0.138 * focus
                    - 0.222 * hit
                    + 0.224 * examine,
                )
                @ Q(
                    X,
                    0.042 * sin(phase)
                    - 0.214 * gather
                    + 0.167 * focus
                    + 0.279 * settle
                    - 0.316 * hit
                    - 0.083 * examine
                    + 0.153 * exchange
                    + 0.069 * bow,
                )
                @ Q(
                    Y,
                    0.027 * cos(p)
                    + 0.252 * gather
                    - 0.199 * focus
                    - 0.119 * hit
                    - 0.168 * examine
                    - 0.127 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.039
                    + 0.021 * breath
                    + 0.044 * gather
                    + 0.053 * focus
                    + 0.134 * cast
                    + 0.071 * hit
                    + 0.093 * examine
                    + 0.229 * exchange
                    + 0.038 * bow,
                    -0.147 * step * cos(p)
                    - 0.328 * gather
                    - 0.164 * focus
                    + 0.126 * cast
                    - 0.103 * settle
                    - 0.198 * hit
                    - 0.078 * examine
                    - 0.107 * exchange
                    - 0.067 * bow,
                    0.008
                    + 0.024 * sin(p)
                    + 0.071 * step
                    + 0.249 * gather
                    + 0.103 * focus
                    + 0.304 * cast
                    + 0.127 * hit
                    + 0.131 * examine
                    + 0.524 * exchange
                    + 0.079 * bow,
                )
            )
            rotation = (
                Q(Z, 0.061 * sin(p) - 0.053 * gather + 0.146 * cast - 0.144 * hit)
                @ Q(
                    X,
                    0.029 * sin(p)
                    - 0.241 * gather
                    + 0.276 * cast
                    - 0.104 * settle
                    - 0.286 * hit
                    - 0.188 * examine
                    + 0.101 * bow,
                )
                @ Q(
                    Y,
                    0.031 * cos(p)
                    - 0.132 * gather
                    - 0.179 * cast
                    - 0.106 * hit
                    + 0.187 * exchange,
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
        key(f"Hand.{s}", bottom.inverted() @ rotation)
    key(
        "Gauge",
        Q(
            Y,
            0.081 * sin(p)
            + 0.143 * gather
            - 0.261 * focus
            + 0.141 * settle
            + 0.196 * hit
            + 0.231 * exchange,
        )
        @ Q(
            X,
            0.061 * breath
            + 0.141 * step * cos(p)
            - 0.174 * gather
            - 0.117 * focus
            - 1.331 * cast
            + 0.412 * settle
            - 0.281 * hit
            - 0.191 * exchange
            + 0.139 * bow,
        ),
    )
    key(
        "Handwheel",
        Q(
            Y,
            0.194 * sin(3 * p)
            - 1.314 * gather
            - 2.419 * focus
            + 2.779 * cast
            - 0.41 * settle
            - 0.512 * hit
            + 1.319 * examine
            - 2.411 * exchange
            + 0.634 * bow,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.013 * breath + 0.017 * step + 0.027 * gather - 0.016 * cast + 0.018 * hit,
        ),
    )
    key(
        "Roof",
        Q(
            X,
            0.013 * sin(p)
            + 0.027 * step * cos(p)
            + 0.079 * gather
            - 0.108 * cast
            + 0.039 * settle
            - 0.061 * hit
            + 0.074 * examine
            - 0.013 * bow,
        ),
    )
    key(
        "Screen",
        Q(
            Z,
            -0.094
            + 0.028 * cos(p)
            + 0.061 * step * sin(p)
            - 0.259 * gather
            + 0.116 * focus
            + 0.121 * cast
            - 0.136 * settle
            - 0.132 * hit
            - 0.274 * examine
            - 0.381 * exchange
            - 0.093 * bow,
        ),
    )
    key(
        "Shadow",
        Q(
            X,
            0.043 * sin(p)
            + 0.153 * step * cos(p)
            - 0.112 * gather
            + 0.241 * cast
            - 0.141 * settle
            + 0.102 * hit
            + 0.156 * examine
            - 0.157 * exchange
            + 0.178 * bow,
        ),
    )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
