"""Elian Toll • Choir of two throats. Blender 4.3 -- model.glb."""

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
    "Elian Toll", bpy.data.armatures.new("Lucent Synod")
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
rng = random.Random(82139)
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
    shoulder = V((s * 0.219, 0, 1.656))
    elbow = V((s * 0.332, -0.039, 1.304))
    wrist = V((-0.113, -0.301, 1.482)) if s < 0 else V((0.369, -0.201, 1.093))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
bell = V((0, -0.213, 1.523))
joint("Bell", bell + Z * 0.103, bell - Z * 0.09, "Chest")
joint("Tongue", bell + Z * 0.033, bell - Z * 0.129, "Bell")
grip = arms[1][2] + F * 0.087
hoop = grip + Z * 0.171 + X * 0.071
joint("Staff", grip, hoop, "Hand.1")
joint("Chime", hoop + Z * 0.086, hoop - Z * 0.052, "Staff")
joint("Pennant", hoop + X * 0.079, hoop + X * 0.091 - Z * 0.272, "Staff")
joint("Lace", hoop + X * 0.091 - Z * 0.272, hoop + X * 0.133 - Z * 0.613, "Pennant")
joint("Apron", V((0, -0.201, 1.29)), V((-0.139, -0.31, 0.693)), "Root")
joint("Sleeve", arms[-1][1], arms[-1][1] - Z * 0.498, "Forearm.-1")
joint("Flasks", V((-0.176, -0.152, 1.246)), V((-0.269, -0.199, 0.981)), "Root")
wings = {}
for s in sides:
    a = V((s * 0.166, 0.126, 1.643))
    e = V((s * 0.493, 0.201, 1.894))
    tip = V((s * (0.891 if s < 0 else 0.662), 0.259, 1.318))
    wings[s] = a, e, tip
    joint(f"Wing.{s}", a, e, "Chest")
    joint(f"Fan.{s}", e, tip, f"Wing.{s}")
    joint(f"Tine.{s}", tip, tip + Z * (-0.693 if s < 0 else -0.249), f"Fan.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "The hollow bell",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/elian_toll.webp",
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


skin = finish("Soot shadow", (0.367, 0.203, 0.114))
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
mm = 0.000424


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
    (-281, 1, -123, 0.1),
    (-271, 54, -101, 101),
    (-238, 95, -63, 162),
    (-204, 125, -32, 171),
    (-159, 142, -16, 184),
    (-119, 151, -7, 197),
    (-79, 166, 4, 208),
    (-48, 170, 6, 209),
    (0, 164, 10, 201),
    (68, 161, 13, 207),
    (125, 159, 15, 203),
    (174, 151, 16, 189),
    (216, 144, 19, 159),
    (254, 89, 26, 118),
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
    side = x / 166
    x = abs(x)
    nose = (
        26 * g(x, z - 4, 21, 87)
        + 43 * g(x, z + 48, 18, 48)
        + 39 * g(x, z + 86, 23, 17)
        + 16 * g(x - 23, z + 88, 14, 16)
    )
    brow = (
        18 * g(x - 77, z - 54, 57, 21)
        - 19 * g(x - 79, z, 49, 34)
        + 10 * g(x - 86, z + 3, 25, 17)
    )
    cheek = 24 * g(x - 109, z + 58, 52, 47) - 13 * g(x - 119, z + 124, 33, 51)
    lips = (
        19 * g(x, z + 146, 59, 47)
        + 15 * g(x - 14, z + 139, 22, 9)
        + 19 * g(x, z + 168, 38, 13)
    )
    chin = 19 * g(x, z + 228, 51, 37) - 7 * g(x, z + 193, 47, 15)
    return -(nose + brow + cheek + lips + chin) + side * 2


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
    p = np.full(x.shape + (3,), (0.723, 0.553, 0.424))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.737, 0.397, 0.288), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.382, 0.214, 0.181), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.77)
    glaze(
        u - 84,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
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
            s * (39 + 82 * u), -3 + 10 * u + k * (15 if k > 0 else 9) * sin(pi * u), 3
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
    center = cornea(0.467, 0.581)[0] + F * 0.00045
    oval(
        center,
        X * 0.0069,
        Y * 0.0025,
        Z * 0.0069,
        finish("Dark honey", (0.147, 0.062, 0.021), 0.09, 0.211),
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
    lambda u: 0.00082 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (39 + 82 * u), -3 + 10 * u + 13 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )


# A curling forelock, one ivory horn, and a broken fan of shell.
def cap(t, v):
    a = tau * v
    phi = (0.874 + 0.784 * (1 - cos(a)) + 0.027 * cos(6 * a)) * (1 - t)
    return head + V(
        (0.094 * sin(phi) * sin(a), 0.015 - 0.112 * sin(phi) * cos(a), 0.146 * cos(phi))
    )


grid(27, 51, lambda t, v: (cap(t, v), H, (t, v)), hair)
for s in sides:
    for j in range(78):
        v = (j + 0.1) / 156
        a = cap(rand(0.4, 0.97), s * 0.052)
        b = cap(rand(0.073, 0.312), s * v) + Z * 0.021
        c = cap(0.007, s * v)
        d = c + V((s * rand(0.012, 0.034), -0.008, -0.053 * min(1, v * 9) - 0.02))
        if s == 1 and v < 0.167:
            d += Z * 0.026
        m = rng.choice([hair, hair, sable, wood])

        def curl(t):
            p = path([a, b, c, d, d + V((s * 0.027, -0.014, -0.006))], t)
            r = 0.004 + 0.011 * t**2
            return p + V(
                (
                    r * sin(15 * t + j * 0.314),
                    r * cos(15 * t + j * 0.314),
                    r * cos(13 * t + j * 0.128),
                )
            )

        tube(curl, lambda t: 0.0081 * (1 - t**3), H, m, 22, 5)
    p = head + V((0.069 * s, 0.006, -0.039))
    q = p + V((0.084 * s, 0.027, 0.041))
    for j in range(3):
        arc(
            [p, p + V((s * 0.041, -0.009, 0.024 - 0.011 * j)), q],
            lambda t: 0.014 * (1 - t**2),
            H,
            skin if j != 1 else blush,
            17,
        )
a = head + V((0.067, -0.047, 0.049))


def growth(t):
    return a + V((0.137 * t, -0.027 * sin(pi * t), 0.041 * t + 0.063 * t**3))


tube(growth, lambda t: 0.032 * (1 - t**1.13), H, horn, 34, 14)
for i in range(22):
    t = i / 23
    r = 0.032 * (1 - t**1.13)
    ring(
        growth(t),
        Y * r,
        (Z - X * (0.24 + t * t)).normalized() * r,
        0.002 * (1 - t * 0.69),
        H,
        cream if i % 4 == 0 else linen,
        15,
        5,
    )
for j in range(36):
    x = rand(121, 154)
    z = rand(-144, 43)
    p = facepos(x, z, 3)
    oval(p, X * 0.006, Y * 0.004, Z * 0.009, ivory if j % 4 == 0 else pale, H, 9, 6)
p = head + Y * 0.179
ring(p, X * 0.227, Z * 0.227, 0.0031, H, golden, 71)
for j in range(28):
    a = tau * j / 28
    n = Z * cos(a) + X * sin(a)
    arc(
        [p + n * 0.208, p + n * (0.27 + 0.038 * (j % 2))],
        lambda t: 0.0029 * (1 - t * 0.837),
        H,
        golden,
        7,
        5,
    )
    bead(p + n * 0.227, 0.005, H, ivory)
for j in range(39):
    a = pi + j * 0.068 - 1.32

    def nape(t):
        q = cap(0.612 * (1 - t), a)
        return q + V(
            (0.016 * sin(14 * t + j), 0.011 + 0.014 * sin(15 * t + j), -0.092 * t**3)
        )

    tube(nape, lambda t: 0.0074 * (1 - t**4), H, hair if j % 3 else wood, 22, 5)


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
        uv(410 + 8 * sin(tau * v), 329 - 122 * u),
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


# The upper bell sits in a shell-lined opening between the ribs.
def casting(c, r, w):
    def form(t, v):
        h = mesh.smooth(
            [1, 0.916, 0.757, 0.646, 0.609, 0.573, 0.54, 0.448, 0.248, 0.021], t * 9
        )
        a = tau * v
        return c + r * V((h * sin(a), -h * cos(a), 1.54 * t - 0.78))

    grid(29, 34, lambda t, v: (form(t, v), w, (t, v)), golden)
    for t in [0.021, 0.139, 0.243, 0.738, 0.864]:
        tube(lambda v: form(t, v), r * 0.037, w, welt if t == 0.139 else brass, 34, 6)
    for i in range(13):
        p = form(0.346, i / 13)
        bead(p, r * 0.036, w, cream)
    w0 = w
    grid(4, 28, lambda t, v: (form(0.012, v).lerp(c - Z * 0.039, t), w0, (t, v)), tar)


for s in sides:

    def border(t):
        a = t * pi
        return bell + V(
            (
                s * (0.019 + 0.112 * sin(a)),
                -0.021 - 0.031 * t + 0.008 * sin(17 * t),
                0.138 * cos(a),
            )
        )

    arc([border(i / 20) for i in range(21)], 0.026, torso, scar, 36, 7)
    for j in range(9):
        t = 0.032 + j * 0.113
        p = border(t)
        end = V((s * 0.187, -0.104, 1.709 - t * 0.33))
        arc(
            [p, p + V((s * 0.023, -0.026, 0.019)), end],
            lambda u: 0.021 * (1 - u**2),
            torso,
            linen,
            12,
            7,
        )
        bead(p + F * 0.023, 0.01, torso, pale)
        bead(p + F * 0.028, 0.0057, torso, ivory)
    for j in range(4):
        p = jerkin(0.551 - 0.044 * j, s * 0.592, 0.014)
        arc(
            [
                p,
                p + V((s * 0.033, -0.02, 0.023)),
                jerkin(0.612 - 0.043 * j, s * 1.224, 0.007),
            ],
            0.009,
            torso,
            cream,
        )
casting(bell, 0.117, group("Bell"))
arc([bell + Z * 0.017, bell - Z * 0.106], 0.006, group("Tongue"), brass)
bead(bell - Z * 0.107, 0.017, group("Tongue"), golden)
for j in range(13):
    x = rand(0.024, 0.058)
    z = rand(-0.289, -0.156)
    p = head + V((x, -0.041, z))
    oval(p, 0.008 * X, 0.011 * Y, 0.018 * Z, pale if j % 3 == 0 else ivory, torso, 9, 6)
# The outer train floats behind the heel. A linen panel sweeps aside
# over the other leg to leave the lead slipper uncovered.
for s in sides:
    for j in range(2):

        def skirt(t, v):
            a = s * (
                0.084 + 0.231 * t + 0.081 * j + (pi - 0.084 - 0.231 * t - 0.081 * j) * v
            )
            r = (
                0.176
                + 0.216 * t**1.23
                + 0.029 * j
                + 0.036 * sin(pi * t)
                + 0.021 * sin(15 * a + t * 3)
            )
            h = (
                0.908
                + 0.041 * v
                + 0.033 * sin(a * 5 + t)
                - j * (0.107 + 0.101 * cos(a))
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
                uv(403 + 23 * sin(v * tau * 5 + 1.4 * t), 584 + 161 * t)
                if j == 0
                else uv(454 + 18 * sin(28 * v), 411 + 153 * t)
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
            + (0.122 - j * 0.21) * sin(t * 2.214)
            - 0.091 * t * j
        )
        return V(
            (
                x,
                -0.249 - 0.131 * t - 0.017 * sin(17 * v + t * 3) - j * 0.024,
                1.242
                - t * (0.936 - 0.221 * j + 0.039 * sin(pi * v) + 0.029 * sin(v * 8)),
            )
        )

    w = group("Apron")
    grid(27, 28, lambda t, v: (apron(t, v), w, uv(447 + 34 * v, 391 + 183 * t)), panel)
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
        sampled(429, 333, 24, 16),
    )
bead(V((0, -0.251, 1.253)), 0.041, waist, linen)
# The reverse of the breast opening is cinched with alternating stitches.
for j in range(12):
    t = j / 11
    p = V((0, 0.151, 1.288 + t * 0.387))
    oval(p, X * 0.024, Y * 0.021, Z * 0.022, cream, torso, 9, 6)
    for s in sides:
        end = p + V((s * (0.071 + 0.061 * t), -0.011, 0.047 - 0.021 * t))
        arc([p, p + Y * 0.019 + X * s * 0.023, end], 0.004, torso, welt)
        bead(end, 0.008, torso, ivory)
for j in range(3):
    p = V((0, 0.221, 1.208))

    def train(t, v):
        return p + V(
            (
                (v - 0.5) * (0.161 + 0.133 * t) + (0.09 + 0.081 * t) * (j - 1),
                0.049 + 0.303 * t + 0.027 * sin(19 * v + 3 * t),
                -t * (0.921 - 0.139 * abs(j - 1) + 0.051 * sin(9 * v + t)),
            )
        )

    grid(
        26,
        31,
        lambda t, v: (train(t, v), waist, uv(395 + 42 * v, 565 + 173 * t)),
        panel,
    )
    for v in [0.012, 0.953, 1]:
        tube(lambda t: train(t, v), 0.004, waist, cream, 31)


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
        lambda u, v: uv(431 + 9 * sin(tau * v), 696 + 99 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(428 + 8 * sin(tau * v), 808 + 45 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (428, 829))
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
            535 + 7 * sin(tau * v),
            287 + 81 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (352, 221))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(323, 307 if i < 0.55 else 314, 14, 17),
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
        tube(
            lambda v: sleeve(t + 0.024 * sin(tau * v + i * 0.7), v),
            0.003,
            sw(t),
            welt,
            27,
            5,
        )
    if s < 0:
        # Fully open the bell hand. Fingertips curve around the bronze lip.
        oval(
            h + V((0.06, -0.022, 0.021)),
            X * 0.076,
            Y * 0.027,
            Z * 0.054,
            cream,
            w,
            19,
            12,
        )
        for i in range(4):
            p = h + X * 0.096 + Z * ((i - 1.5) * 0.027 + 0.017) + F * 0.024
            l = [0.081, 0.101, 0.119, 0.109][i]
            tip = p + X * l + Z * (0.009 + 0.005 * i) + Y * 0.019
            pts = [
                p - X * 0.013,
                p + X * l * 0.336 + F * 0.004 + Z * 0.009,
                p + X * l * 0.691 + Z * 0.014,
                tip,
            ]
            arc(pts, lambda t: 0.014 * (1 - 0.311 * t), w, cream, 19, 8)
            for c in pts[1:]:
                bead(c, 0.01, w, cream)
                arc(
                    [
                        c + F * 0.008 - Z * 0.006,
                        c + F * 0.011,
                        c + F * 0.009 + Z * 0.006,
                    ],
                    0.00078,
                    w,
                    linen,
                    6,
                    4,
                )
            oval(
                tip - F * 0.008 - X * 0.006,
                0.009 * X,
                0.003 * Y,
                0.006 * Z,
                ivory,
                w,
                9,
                5,
            )
        arc(
            [
                h + Z * 0.019,
                h + X * 0.019 + Z * 0.067,
                h + X * 0.058 + Z * 0.087,
                h + X * 0.086 + Z * 0.121,
            ],
            lambda t: 0.023 - 0.013 * t,
            w,
            cream,
            17,
            8,
        )
        for j in range(4):
            ring(
                h + F * 0.048 + X * (0.028 + j * 0.011),
                X * 0.019,
                Z * 0.016,
                0.0019,
                w,
                ivory,
                17,
                4,
            )
        w = group("Sleeve")

        def drape(t, v):
            return k + V(
                (
                    -0.207 * t**0.7 + 0.137 * v + 0.027 * sin(v * 21),
                    -0.158 * v - 0.036 * t + 0.031 * sin(t * 3 + 27 * v),
                    0.104 - 0.056 * v - t * (0.673 - 0.272 * v + 0.031 * sin(11 * v)),
                )
            )

        grid(
            27,
            39,
            lambda t, v: (drape(t, v), w, uv(275 + 57 * v, 307 + 147 * t)),
            panel,
        )
        for t in [0.927, 0.963, 1]:
            tube(lambda v: drape(t, v), 0.003, w, cream, 51)
        for v in [0, 0.077, 0.573, 1]:
            tube(lambda t: drape(t, v), 0.0028, w, linen, 29)
        for j in range(9):
            q = drape(1, j / 9)
            arc(
                [q, q + X * 0.009 - Z * 0.021, drape(1, (j + 1) / 9)],
                0.0025,
                w,
                cream,
                9,
                4,
            )
    else:
        c = grip
        oval(
            h + F * 0.049 + X * 0.019, 0.039 * X, 0.067 * Y, 0.058 * Z, skin, w, 19, 13
        )
        for i in range(4):
            p = c + (i - 1.5) * Z * 0.026
            pts = [
                p + X * 0.037 + Y * 0.033,
                p + X * 0.049 - Y * 0.011,
                p + X * 0.021 + F * 0.036,
                p - X * 0.013 + F * 0.036,
                p - X * 0.031 + F * 0.012,
            ]
            arc(pts, lambda t: 0.015 - 0.004 * t, w, skin, 19, 9)
            for q in pts[1:4]:
                bead(q, 0.012, w, skin)
                arc(
                    [
                        q + Z * 0.01 + F * 0.009,
                        q + F * 0.013,
                        q - Z * 0.008 + F * 0.009,
                    ],
                    0.0008,
                    w,
                    blush,
                    6,
                    4,
                )
        arc(
            [
                h,
                c + Y * 0.038 - X * 0.02 + Z * 0.021,
                c + Y * 0.011 - X * 0.044 + Z * 0.049,
                c - X * 0.03 + Z * 0.059 + F * 0.017,
            ],
            lambda t: 0.023 - 0.008 * t,
            w,
            skin,
            23,
            9,
        )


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
            uv(x + 16 * v, y + 57 * t - 5 * abs(2 * v - 1)),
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
    if s < 0:
        w = group("Fan.-1")
        arc(
            [e, e + V((-0.197, 0.016, -0.131)), q],
            lambda t: 0.049 * (1 - 0.861 * t),
            w,
            linen,
            29,
            9,
        )
        for j in reversed(range(19)):
            u = j / 18
            p = a.lerp(e, u) + V((-0.258 * u, 0.054, -0.29 * u * u))
            end = V(
                (
                    -0.231 - 0.527 * u,
                    0.376 + 0.087 * sin(4 * u),
                    1.046 - 0.691 * u + 0.119 * sin(6 * u),
                )
            )
            feather(
                p,
                end,
                0.081,
                mix("Fan.-1", "Tine.-1", ease((u - 0.387) * 2.09)),
                119 + rand(0, 21),
                259 + rand(0, 61),
            )
        for i in range(4):
            for j in range(15):
                u = j / 14
                p = a.lerp(e, u) + V(
                    (
                        -0.041 * i * u,
                        -0.037 - i * 0.021,
                        -0.304 + 0.088 * i - 0.092 * u * u,
                    )
                )
                end = p + V(
                    (
                        -0.129 - 0.148 * u,
                        0.007,
                        -0.353 + 0.051 * i + rand(-0.042, 0.029),
                    )
                )
                feather(
                    p,
                    end,
                    0.057,
                    wing_weight(s, u),
                    157 + rand(0, 22),
                    171 + rand(0, 54),
                )
        for i in range(16):
            u = i / 15
            p = a.lerp(e, u) - Y * 0.059 + Z * 0.034
            feather(
                p, p + V((-0.169, -0.058, -0.169)), 0.051, wing_weight(s, u), 223, 191
            )
    else:
        w = group("Fan.1")
        # Digits fan out from a bare wrist. Dark membrane scallops and tears
        # run up each web, leaving the last phalanges exposed.
        arc(
            [
                e,
                e + V((0.093, -0.022, 0.067)),
                e + V((0.236, -0.053, 0.093)),
                e + V((0.304, -0.029, 0.038)),
            ],
            lambda t: 0.026 * (1 - 0.968 * t),
            w,
            horn,
            23,
            8,
        )

        def digit(i, t):
            start = e if i > 0 else a
            end = [
                V((0.199, 0.219, 1.21)),
                V((0.411, 0.233, 1.441)),
                V((0.591, 0.236, 1.243)),
                V((0.749, 0.249, 1.081)),
            ][i]
            return start.lerp(end, t) + V(
                (
                    0.043 * i * sin(pi * t) * 0.53,
                    -0.056 * sin(t * pi),
                    0.018 * sin(t * 6),
                )
            )

        def fingerweight(i, t):
            if not i:
                return group("Wing.1")
            return mix("Fan.1", "Tine.1", ease((t - 0.591) * 3.071))

        for i in range(4):
            tube(
                lambda t: digit(i, t),
                lambda t: 0.024 * (1 - t**1.39),
                lambda t: fingerweight(i, t),
                skin,
                25,
                7,
            )
            for t in [0.22, 0.436, 0.617, 0.84]:
                bead(digit(i, t), 0.024 * (1 - 0.786 * t), fingerweight(i, t), linen)
            if i == 3:
                continue

            def web(t, v):
                k = t * (
                    0.896
                    - 0.224 * sin(pi * v)
                    + 0.042 * sin(22 * v)
                    + 0.013 * sin(51 * v)
                )
                pos = digit(i, k).lerp(digit(i + 1, k), v) + V(
                    (0, 0.057 * sin(pi * v) * sin(t * pi), 0)
                )
                return (
                    pos,
                    fingerweight(i + int(v > 0.48), k),
                    uv(546 + v * 36, 166 + 76 * t),
                )

            grid(18, 37, web, panel)
            for u in [0.22, 0.434, 0.671, 0.858]:
                tube(
                    lambda t: web(t, u)[0],
                    lambda t: 0.003 * (1 - t * 0.831),
                    lambda t: web(t, u)[1],
                    linen,
                    19,
                    4,
                )
            tube(lambda v: web(1, v)[0], 0.0026, lambda v: web(1, v)[1], welt, 43, 5)
for s, (a, e, q) in wings.items():
    for j in range(13):
        t = j / 13
        p = a.lerp(e, t) + Y * 0.077 + Z * 0.043
        feather(
            p, p + V((s * 0.097, 0.038, -0.198)), 0.042, wing_weight(s, t), 212, 178
        )
        if s > 0:
            p = a.lerp(e, t) - Y * 0.067 + Z * 0.047
            feather(
                p, p + V((s * 0.051, -0.011, -0.134)), 0.03, wing_weight(s, t), 223, 174
            )
        p = e + V((rand(-0.039, 0.039), rand(-0.031, 0.051), rand(0.027, 0.069)))
        bead(p, rand(0.008, 0.023), group(f"Fan.{s}"), ivory if j % 3 else pale)

w = group("Staff")
shaft = V((-0.068, 0, -0.998))
arc([grip + shaft * 0.839, grip, grip + Z * 0.173], 0.013, w, golden, 18, 10)
for t in [-0.123, -0.078, 0.071, 0.102, 0.123, 0.786, 0.822]:
    ring(grip + t * shaft, 0.016 * X, 0.016 * Y, 0.004, w, welt)
bead(grip + shaft * 0.839, 0.018, w, golden)
ring(hoop, X * 0.098, Z * 0.109, 0.005, w, golden, 42)
for i in range(8):
    p = hoop + 0.098 * X * sin(i * tau / 8) + 0.109 * Z * cos(i * tau / 8)
    bead(p, 0.009, w, brass)
arc([hoop + Z * 0.112, hoop + Z * 0.076], 0.006, w, brass)
w = group("Chime")
for j in range(3):
    p = hoop + X * (j - 1) * 0.044 - Z * (0.023 if j != 1 else 0)
    arc([hoop + Z * 0.086, p], 0.0027, w, golden)
    casting(p, 0.046 if j == 1 else 0.031, w)
    bead(p - Z * 0.038, 0.007, w, brass)


def ribbon(t, v):
    return hoop + V(
        (
            0.089 + 0.049 * t + 0.083 * (v - 0.5) * t**0.57 + 0.029 * sin(t * 7),
            0.011 + 0.009 * sin(17 * v + t * 4),
            -0.017 - t * (0.601 + 0.119 * sin(v * 6) + 0.011 * sin(v * 23)),
        )
    )


def rw(t):
    return mix("Pennant", "Lace", ease((t - 0.22) * 2.21))


grid(43, 23, lambda t, v: (ribbon(t, v), rw(t), uv(626 + 21 * v, 468 + 85 * t)), panel)
for v in [0, 0.083, 0.9, 1]:
    tube(lambda t: ribbon(t, v), 0.0027, rw, cream, 36)
for j in range(11):
    p = ribbon(0.473 + 0.043 * cos(j * tau / 11), 0.5 + 0.313 * sin(j * tau / 11))
    arc([ribbon(0.473, 0.5) - Y * 0.006, p - Y * 0.006], 0.0028, rw(0.473), golden)
w = group("Flasks")
for i in range(4):
    p = V(
        (-0.258 + 0.068 * (i % 2), -0.239 - 0.044 * (i % 2), 1.067 - 0.093 * (i // 2))
    )
    q = p + Z * 0.058
    arc([p, q + Z * (0.105 + 0.093 * (i // 2))], 0.009, w, golden)
    oval(p, 0.036 * X, 0.035 * Y, 0.051 * Z, pale, w, 17, 11)
    oval(p - Z * 0.017 + F * 0.019, 0.017 * X, 0.018 * Y, 0.016 * Z, amber, w, 13, 8)
    for z, r in [(-0.026, 0.034), (0.046, 0.023), (0.071, 0.014)]:
        ring(p + Z * z, r * X, r * Y, 0.004, w, brass)
    ring(q + Z * 0.022, X * 0.011, Z * 0.017, 0.003, w, golden, 13)

mesh.finish("Two throats")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 102, b / 102, c / 102, d / 102)

    step = float(name == "Move")
    gather = cue(5, 19, 26, 47)
    focus = cue(16, 31, 36, 50)
    cast = cue(35, 50, 50, 77)
    settle = cue(50, 62, 73, 99)
    gleam = cue(41, 50, 50, 65)
    hit = beat("Hit", 0.034, 0.223, 0.27, 0.848)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.038, 0.421, 0.712, 0.989)
    exchange = beat("Victory", 0.369, 0.514, 0.639, 0.817)
    kneel = beat("Yield", 0.018, 0.89)
    bow = beat("Yield", 0.31, 0.959)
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
            - 0.154 * kneel,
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
        + 0.379 * gather
        - 0.529 * cast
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
            -0.163
            - 0.082 * breath
            - 0.359 * gather
            + 0.693 * cast
            - 0.258 * hit
            + 0.455 * examine
            - 0.364 * exchange,
        )
        @ Q(
            X,
            -0.118
            + 0.027 * sin(2 * p)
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
                    + 0.096 * step
                    + 0.033 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        # One heavy wing opens late. The torn wing answers on the offbeat.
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
                    + 0.337 * focus
                    + 0.212 * cast
                    - 0.181 * settle
                    - 0.129 * hit
                    + 0.368 * examine
                    - 0.117 * exchange
                    - 0.052 * kneel
                ),
            )
            @ Q(
                X,
                0.042 * cos(phase)
                + 0.126 * step
                + 0.167 * gather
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
                    + 0.163 * focus
                    + 0.232 * cast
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
            target = (
                chest
                + turn @ (h - chest)
                + V(
                    (
                        -0.091 * gather
                        - 0.198 * focus
                        - 0.443 * cast
                        - 0.071 * hit
                        - 0.211 * examine
                        - 0.116 * exchange
                        - 0.131 * kneel,
                        -0.082 * gather
                        - 0.126 * focus
                        + 0.264 * cast
                        - 0.066 * hit
                        - 0.139 * examine
                        - 0.057 * exchange
                        - 0.006 * kneel,
                        0.158 * gather
                        + 0.104 * focus
                        - 0.133 * cast
                        + 0.076 * hit
                        + 0.278 * examine
                        + 0.193 * exchange
                        - 0.329 * bow,
                    )
                )
            )
            rotation = (
                turn
                @ Q(
                    Z,
                    -0.481 * gather
                    - 0.562 * focus
                    - 1.787 * cast
                    - 0.311 * hit
                    - 0.635 * examine
                    - 0.171 * exchange
                    - 0.926 * bow,
                )
                @ Q(
                    Y,
                    -0.333 * gather
                    - 0.49 * focus
                    + 0.391 * cast
                    - 0.173 * hit
                    - 0.618 * examine
                    - 0.427 * exchange
                    + 0.686 * bow,
                )
                @ Q(
                    X,
                    0.296 * focus
                    + 0.484 * cast
                    - 0.082 * hit
                    - 0.215 * examine
                    + 0.581 * bow,
                )
            )
        else:
            target = h + V(
                (
                    0.013 * breath
                    + 0.167 * gather
                    - 0.027 * focus
                    - 0.463 * cast
                    + 0.114 * hit
                    + 0.081 * examine
                    - 0.131 * exchange
                    + 0.077 * bow,
                    -0.097 * step * cos(p)
                    + 0.254 * gather
                    - 0.109 * focus
                    - 0.511 * cast
                    - 0.141 * settle
                    - 0.147 * hit
                    - 0.106 * examine
                    - 0.122 * exchange
                    - 0.123 * bow,
                    0.017 * sin(p)
                    + 0.092 * step
                    + 0.174 * gather
                    + 0.249 * focus
                    + 0.401 * cast
                    + 0.231 * hit
                    + 0.383 * examine
                    + 0.196 * exchange
                    + 0.071 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.042 * sin(p)
                    + 0.544 * gather
                    - 0.089 * cast
                    - 0.235 * hit
                    - 0.134 * examine,
                )
                @ Q(
                    X,
                    0.042 * sin(phase)
                    - 0.439 * gather
                    - 0.318 * focus
                    + 1.312 * cast
                    + 0.388 * settle
                    + 0.41 * hit
                    - 0.133 * examine
                    + 0.178 * exchange
                    + 0.631 * bow,
                )
                @ Q(
                    Y,
                    0.034 * cos(p)
                    + 0.074 * gather
                    + 0.026 * cast
                    + 0.313 * hit
                    - 0.129 * examine,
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
        "Apron",
        Q(Y, 0.038 * breath + 0.134 * focus - 0.166 * cast + 0.119 * hit)
        @ Q(
            X, -0.023 - 0.037 * sin(p) - max(0, clearance - 0.109) * 1.297 - 0.134 * hit
        ),
    )
    key(
        "Flasks",
        Q(Y, 0.086 * sin(p) + 0.149 * gather - 0.082 * cast + 0.185 * hit + 0.166 * bow)
        @ Q(X, 0.11 * step * cos(p) + 0.026 * breath - 0.043 * cast + 0.08 * settle),
    )
    key(
        "Bell",
        Q(
            X,
            0.029 * cos(p)
            + 0.126 * gather
            - 0.113 * cast
            + 0.327 * hit
            + 0.222 * exchange
            - 0.141 * bow,
        ),
    )
    key(
        "Tongue",
        Q(
            X,
            0.083 * sin(p)
            + 0.081 * step
            - 0.279 * gather
            + 0.632 * focus
            - 0.806 * cast
            + 0.617 * gleam
            + 0.267 * settle
            + 0.711 * hit
            - 0.352 * examine
            + 0.198 * exchange,
        )
        @ Q(Y, 0.052 * sin(2 * p) + 0.164 * cast + 0.293 * hit),
    )
    key(
        "Sleeve",
        Q(
            X,
            0.033 * sin(p)
            + 0.119 * step
            - 0.106 * focus
            + 0.248 * cast
            - 0.216 * hit
            - 0.179 * exchange
            + 0.263 * bow,
        )
        @ Q(Y, 0.074 * sin(p) - 0.143 * cast + 0.179 * settle),
    )
    key(
        "Staff",
        Q(
            shaft,
            0.117 * breath
            + 0.334 * gather
            - 0.266 * cast
            + 0.139 * settle
            - 0.284 * hit
            + 0.297 * exchange,
        ),
    )
    key(
        "Chime",
        Q(
            X,
            0.176 * sin(p)
            - 0.147 * step * cos(p)
            + 0.419 * gather
            - 0.223 * focus
            - 0.129 * cast
            - 0.702 * gleam
            + 0.467 * settle
            - 0.331 * hit
            - 0.238 * exchange
            - 0.449 * bow,
        )
        @ Q(
            Y,
            0.068 * cos(p)
            + 0.261 * focus
            - 0.291 * cast
            - 0.311 * hit
            - 0.268 * exchange,
        ),
    )
    key(
        "Pennant",
        Q(
            X,
            0.109 * sin(p)
            + 0.163 * step
            + 0.226 * gather
            - 0.032 * focus
            - 0.721 * cast
            + 0.311 * settle
            - 0.286 * hit
            + 0.171 * exchange
            - 0.363 * bow,
        )
        @ Q(
            Y,
            0.052 * sin(p)
            + 0.106 * gather
            - 0.214 * cast
            + 0.167 * settle
            - 0.153 * hit,
        ),
    )
    key(
        "Lace",
        Q(
            X,
            0.087 * cos(p)
            + 0.149 * step
            - 0.079 * gather
            + 0.112 * focus
            - 0.682 * cast
            + 0.126 * settle
            - 0.193 * hit
            + 0.218 * exchange
            - 0.191 * bow,
        )
        @ Q(
            Y,
            0.096 * sin(p)
            + 0.163 * focus
            - 0.181 * cast
            + 0.269 * settle
            + 0.224 * hit,
        ),
    )


counts = dict(Idle=126, Move=48, Attack=102, Hit=28, Victory=116, Yield=84)
bake(rig, tuple(counts.values()), pose)
