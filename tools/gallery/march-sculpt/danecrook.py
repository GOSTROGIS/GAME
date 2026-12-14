"""Dane Crook • Procession of the bare heart. Blender 4.3 -- model.glb."""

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
    "Dane Crook", bpy.data.armatures.new("Lucent Synod")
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
rng = random.Random(93771)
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
    ankle = V((s * 0.125, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.227, 0, 1.658))
    elbow = V((s * 0.389, -0.061, 1.359))
    wrist = V((-0.484, -0.369, 1.503)) if s < 0 else V((0.583, -0.218, 1.183))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] + F * 0.092
axis = V((-0.138, -0.022, 0.99)).normalized()
top = grip + axis * 0.306
crookend = top - X * 0.211 + Z * 0.027
joint("Crook", grip, top, "Hand.-1")
joint("Chime", crookend, crookend - Z * 0.138, "Crook")
joint("Tongue", crookend - Z * 0.131, crookend - Z * 0.204, "Chime")
joint("Stream", crookend - Z * 0.173, crookend - Z * 0.467, "Chime")
joint("Heart", V((-0.116, -0.138, 1.524)), V((-0.116, -0.211, 1.431)), "Chest")
joint("Apron", V((0.096, -0.201, 1.29)), V((-0.216, -0.31, 0.593)), "Root")
joint("Bag", V((-0.167, -0.152, 1.246)), V((-0.204, -0.199, 0.934)), "Root")
wings = {}
for s in sides:
    a = V((s * 0.159, 0.122, 1.626))
    e = V((s * 0.489, 0.219, 1.846 if s < 0 else 1.991))
    tip = V((s * (0.638 if s < 0 else 0.761), 0.269, 1.426))
    wings[s] = a, e, tip
    joint(f"Wing.{s}", a, e, "Chest")
    joint(f"Fan.{s}", e, tip, f"Wing.{s}")
    joint(f"Tine.{s}", tip, tip + Z * (-0.417 if s < 0 else -0.223), f"Fan.{s}")
    joint(f"Sleeve.{s}", arms[s][1], arms[s][1] - Z * 0.533, f"Forearm.{s}")
    joint(f"Lock.{s}", head + X * s * 0.081, head + X * s * 0.101 - Z * 0.348, "Head")
wrist = arms[1][2]
out = V((0.831, -0.347, -0.267)).normalized()
across = V((0.389, 0.961, -0.027)).normalized()
up = out.cross(across).normalized()
for i in range(5):
    p = (
        wrist
        + out * (0.061 if i == 4 else 0.104)
        + across * (0.044 if i == 4 else (i - 1.5) * 0.024)
    )
    joint(f"Finger{i}", p, p + out * 0.084, "Hand.1")

mesh.sculpt()
panel = mesh.front = paint(
    "The ninth vigil",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/dane_crook.webp",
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


skin = finish("Soot shadow", (0.347, 0.206, 0.137))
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
mm = 0.000435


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
    (-281, 1, -134, 0.1),
    (-267, 57, -103, 97),
    (-238, 101, -61, 164),
    (-201, 138, -32, 173),
    (-156, 154, -16, 187),
    (-117, 159, -8, 193),
    (-79, 173, 1, 205),
    (-47, 179, 6, 211),
    (0, 173, 9, 202),
    (68, 171, 12, 211),
    (124, 168, 14, 201),
    (171, 151, 13, 189),
    (216, 134, 21, 154),
    (254, 86, 26, 114),
    (283, 1, 27, 1),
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
    side = x / 173
    x = abs(x)
    nose = (
        31 * g(x, z - 4, 19, 76)
        + 47 * g(x, z + 46, 21, 47)
        + 46 * g(x, z + 79, 24, 16)
        + 17 * g(x - 26, z + 87, 15, 14)
    )
    brow = (
        21 * g(x - 81, z - 41, 61, 29)
        - 28 * g(x - 85, z, 48, 33)
        + 13 * g(x - 91, z + 4, 24, 15)
    )
    cheek = 32 * g(x - 103, z + 56, 48, 44) - 18 * g(x - 119, z + 123, 37, 55)
    lips = (
        17 * g(x, z + 146, 61, 54)
        + 16 * g(x - 14, z + 133, 25, 13)
        + 21 * g(x, z + 168, 33, 14)
    )
    chin = 16 * g(x, z + 219, 49, 33) - 11 * g(x, z + 192, 44, 12)
    return -(nose + brow + cheek + lips + chin) - side * 1.41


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
    p = np.full(x.shape + (3,), (0.703, 0.557, 0.461))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.649, 0.401, 0.281), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.268, 0.174, 0.163), 0.63)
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
            s * (39 + 88 * u), -3 + 7 * u + k * (15 if k > 0 else 9) * sin(pi * u), 3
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
    center = cornea(0.466, 0.771)[0] + F * 0.00045
    oval(
        center,
        X * 0.0069,
        Y * 0.0025,
        Z * 0.0069,
        finish("Dark honey", (0.114, 0.052, 0.031), 0.09, 0.211),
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
    lambda u: 0.00169 * sin(pi * u),
    H,
    fold,
    37,
    6,
)
for s in sides:
    for j in range(13):
        u = 0.467 + 0.039 * j
        v = facepos(s * (39 + 88 * u), -3 + 7 * u + 13 * sin(pi * u), 2)
        arc(
            [v, v + F * 0.003, v + F * 0.006 + Z * 0.002 + X * s * 0.001],
            lambda u: 0.00057 * (1 - u),
            H,
            sable,
            6,
            4,
        )


# Long loose curls held aside by the horn and by the chain over his shoulder.
def cap(t, v):
    a = tau * v
    q = (0.783 + 0.887 * (1 - cos(a)) + 0.071 * cos(4 * a)) * (1 - t)
    return head + V(
        (0.101 * sin(q) * sin(a), 0.009 - 0.121 * sin(q) * cos(a), 0.142 * cos(q))
    )


grid(23, 58, lambda u, v: (cap(u, v), H, (u, v)), hair)
for s in sides:
    for i in range(88):
        v = (i + 0.41) / 176
        a = cap(rand(0.337, 0.893), -0.077)
        b = cap(rand(0.106, 0.288), s * v)
        c = cap(0.029, s * v) + X * s * 0.017
        d = c + V((s * rand(0.052, 0.077), rand(-0.01, 0.051), -0.049))
        if s > 0 and v < 0.177:
            d += Z * 0.023
        f = (
            V(
                (
                    s * rand(0.087, 0.148),
                    -0.076 + 0.209 * min(1, v * 2.94) ** 2,
                    rand(-0.417, -0.271),
                )
            )
            + head
        )
        m = rng.choice([wood, hair, hair, sable, sable])

        def curl(t):
            p = path([a, b, c, d, f], t)
            r = 0.007 + 0.014 * t
            return p + V(
                (
                    r * sin(26 * t + i * 0.179),
                    r * cos(21 * t + i * 0.317),
                    r * cos(19 * t + i * 0.27),
                )
            )

        def hw(t):
            return mix("Head", f"Lock.{s}", ease((t - 0.694) * 4.16))

        tube(curl, lambda t: 0.0062 * (1 - t**4), hw, m, 28, 5)
    for j in range(13):
        a = cap(0.19, s * rand(0.026, 0.14))
        b = head + V((s * rand(0.094, 0.129), -0.041, rand(0.013, 0.101)))
        d = b + V((s * 0.031, -0.017, -0.089))
        arc(
            [a, a + X * 0.047 * s - Z * 0.018, b, d, d + Y * 0.026],
            lambda t: 0.00121 * (1 - t),
            H,
            hair,
            21,
            4,
        )


def growth(t):
    return head + path(
        [
            V((0.067, -0.063, 0.043)),
            V((0.119, -0.041, 0.071)),
            V((0.163, -0.028, 0.118)),
            V((0.161, -0.023, 0.194)),
            V((0.193, -0.041, 0.229)),
            V((0.269, -0.071, 0.218)),
        ],
        t,
    )


tube(growth, lambda t: 0.041 * (1 - t**1.17), H, horn, 42, 14)
for j in range(26):
    t = j / 27
    d = (growth(t + 0.014) - growth(t)).normalized()
    x = d.cross(Y).normalized()
    r = 0.042 * (1 - t**1.17)
    ring(
        growth(t),
        x * r,
        d.cross(x) * r,
        0.0029 * (1 - t * 0.629),
        H,
        welt if j % 4 else brass,
        17,
        5,
    )
p = head + V((0.074, -0.027, -0.032))
for j in range(5):
    end = head + V(
        (0.171 + 0.046 * j, 0.004, 0.009 + 0.061 * sin(pi * j / 4) - 0.013 * j)
    )
    arc(
        [p, p + V((0.067, 0.023, 0.036)), end],
        lambda t: 0.014 * (1 - t),
        H,
        scar,
        14,
        6,
    )
    if j > 0:
        grid(
            11,
            11,
            lambda t, v: (
                p.lerp(prev.lerp(end, v), t * (1 - 0.17 * sin(pi * v)))
                + Z * 0.033 * sin(t * pi)
                - Y * 0.021 * sin(t * pi),
                H,
                uv(486 + 21 * v, 65 + 16 * t),
            ),
            panel,
        )
    prev = end
for i in range(19):
    p = facepos(rand(112, 147), rand(-136, 49), 2)
    bead(p, rand(0.004, 0.011), H, scar if i % 4 else amber)
# The flat nimbus is worn away in spots. Small double rays are engraved
# on the reverse where the congregation can see them.
p = head + 0.217 * Y + 0.027 * Z
oval(p, 0.253 * X, 0.011 * Y, 0.259 * Z, golden, H, 59, 14)
for r in [0.201, 0.224, 0.254]:
    ring(p, X * r, Z * r, 0.004, H, brass, 57, 5)
for i in range(32):
    a = tau * i / 32
    q = X * sin(a) + Z * cos(a)
    arc(
        [p + q * 0.122 + Y * 0.012, p + q * (0.241 - 0.073 * (i % 2)) + Y * 0.012],
        0.0023,
        H,
        welt,
        7,
        4,
    )
    bead(p + q * 0.239, 0.0043, H, cream)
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
            (0.168, 0.139, 1.279),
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
        uv(456 + 15 * sin(tau * v), 311 - 101 * u),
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
# Bone cages only the right half of the chest. A beating ember is
# suspended between the lower ribs, separate from the overlying sash.
p = V((-0.097, -0.161, 1.526))
oval(p, 0.127 * X, 0.051 * Y, 0.167 * Z, tar, torso, 23, 15)
oval(p + F * 0.036, 0.073 * X, 0.038 * Y, 0.117 * Z, scar, group("Heart"), 19, 14)
oval(p + F * 0.064, 0.038 * X, 0.022 * Y, 0.064 * Z, amber, group("Heart"), 17, 12)
for j in range(5):
    p = V((-0.019, -0.221, 1.653 - 0.053 * j))
    q = V((-0.224, -0.088, 1.618 - 0.041 * j))
    pts = [
        p,
        p + V((-0.044, -0.01, 0.019)),
        p + V((-0.113, -0.012, 0.009)),
        q + V((0.003, -0.066, -0.009)),
        q,
    ]
    arc(pts, lambda t: 0.018 - 0.012 * t, torso, cream, 25, 8)
    arc([u + F * 0.011 for u in pts], 0.0036, torso, ivory, 27)
for j in range(3):

    def stole(t, v):
        a = -1.621 + 3.301 * t
        r = 0.212 + j * 0.014
        return V(
            (
                r * sin(a),
                -0.052 - (0.171 + 0.022 * j) * cos(a),
                1.711
                - 0.228 * t * t
                - 0.046 * v
                - 0.016 * j
                + 0.013 * sin(12 * v + 2 * t),
            )
        )

    grid(
        31, 26, lambda t, v: (stole(t, v), torso, uv(443 + 52 * t, 189 + 32 * v)), panel
    )
    for v in [0, 1]:
        tube(lambda t: stole(t, v), 0.004, torso, welt, 39)
for s in sides:
    p = V((s * 0.044, -0.039, 1.833))
    arc(
        [p, p + V((s * 0.009, -0.009, -0.064)), p + V((-0.044 * s, -0.046, -0.139))],
        lambda t: 0.011 - 0.006 * t,
        torso,
        skin,
        17,
        7,
    )
for i in range(6):
    p = V((-0.057, -0.251, 1.681 - 0.012 * i))
    bead(p, 0.009, torso, golden)
# The outer train floats behind the heel. A linen panel sweeps aside
# over the other leg to leave the lead slipper uncovered.
for s in sides:
    for j in range(2):

        def skirt(t, v):
            a = s * (
                0.074 + 0.181 * t + 0.081 * j + (pi - 0.074 - 0.181 * t - 0.081 * j) * v
            )
            r = (
                0.161
                + 0.257 * t**1.23
                + 0.029 * j
                + 0.036 * sin(pi * t)
                + 0.021 * sin(15 * a + t * 3)
            )
            h = (
                0.911
                + 0.034 * v
                + 0.033 * sin(a * 5 + t)
                - j * (0.217 + 0.103 * cos(a))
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
                uv(437 + 19 * sin(v * tau * 5 + 1.4 * t), 551 + 114 * t)
                if j == 0
                else uv(488 + 14 * sin(28 * v), 413 + 124 * t)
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
            + (0.079 - j * 0.303) * sin(t * 2.214)
            + 0.019 * t * j
            + 0.048 * cos(2 * t)
        )
        return V(
            (
                x,
                -0.276 - 0.179 * t - 0.017 * sin(17 * v + t * 3) - j * 0.024,
                1.242
                - t * (0.934 - 0.178 * j + 0.039 * sin(pi * v) + 0.029 * sin(v * 8)),
            )
        )

    w = group("Apron")
    grid(27, 28, lambda t, v: (apron(t, v), w, uv(438 + 28 * v, 389 + 175 * t)), panel)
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
        sampled(471, 317, 24, 16),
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
        lambda u, v: uv(389 + 11 * sin(tau * v), 691 + 41 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    # The leading foot is bare. Give it a heel, a low arch and five toes.
    oval(
        h + V((0, 0.011, -0.051)), 0.063 * X, 0.073 * Y, 0.0597 * Z, skin, shoe, 18, 14
    )
    oval(
        h + V((0.003, -0.069, -0.048)),
        0.071 * X,
        0.114 * Y,
        0.058 * Z,
        skin,
        shoe,
        19,
        14,
    )
    oval(
        h + V((0, -0.123, -0.079)), 0.078 * X, 0.056 * Y, 0.0318 * Z, skin, shoe, 21, 12
    )
    for i in range(5):
        p = h + V((s * (-0.054 + 0.028 * i), -0.168 + i * 0.006, -0.088))
        r = 0.018 - i * 0.0021
        oval(p, X * r, Y * (0.043 - i * 0.0021), Z * r, skin, shoe, 13, 8)
        oval(
            p + F * 0.021 + Z * r * 0.838,
            0.009 * X,
            0.012 * Y,
            0.003 * Z,
            cream,
            shoe,
            11,
            6,
        )
    oval(h, 0.056 * X, 0.068 * Y, 0.071 * Z, skin, shoe, 17, 9)
    for i in range(3):
        arc(
            [
                h
                + V(
                    (
                        0.063 * k,
                        -0.071 + 0.023 * i,
                        0.016 - 0.008 * i + 0.019 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.004,
            shoe,
            welt,
            11,
        )

    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.107, 0.109, 0.089, 0.094, 0.094, 0.078, 0.067, 0.055, 0.043],
        lambda u, v: uv(
            553 + 14 * sin(tau * v),
            277 + 47 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (361, 222))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(337, 279 if i < 0.55 else 285, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    w = group(f"Hand.{s}")
    if s < 0:
        c = grip
        oval(
            h + F * 0.051 - X * 0.021, 0.044 * X, 0.071 * Y, 0.062 * Z, skin, w, 19, 13
        )
        for i in range(4):
            p = c + (i - 1.5) * Z * 0.028
            pts = [
                p - X * 0.037 + Y * 0.033,
                p - X * 0.053 - Y * 0.012,
                p - X * 0.023 + F * 0.042,
                p + X * 0.017 + F * 0.041,
                p + X * 0.033 + F * 0.012,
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
                c + Y * 0.038 + X * 0.022 + Z * 0.021,
                c + Y * 0.011 + X * 0.048 + Z * 0.049,
                c + X * 0.034 + Z * 0.061 + F * 0.018,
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
                    p + across * 0.049 + out * 0.048 + up * 0.066,
                ]
            else:
                l = [0.079, 0.094, 0.102, 0.092][i]
                pts = [
                    p - out * 0.016,
                    p + out * l * 0.366,
                    p + out * l * 0.711 + across * (i - 1.5) * 0.011 + up * 0.009,
                    p + out * l + across * (i - 1.5) * 0.014 + up * (0.031 - 0.003 * i),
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
    # Petticoat sleeves open below the crook and the offering hand.
    for j in range(4):
        t = 0.613 + j * 0.054
        tube(
            lambda v: sleeve(t + 0.011 * sin(tau * v * 3 + j), v),
            0.017,
            sw(t),
            panel,
            28,
            7,
            sampled(302, 269, 23, 49),
        )
        tube(lambda v: sleeve(t, v), 0.005, sw(t), welt, 29)
    w = group(f"Sleeve.{s}")

    def drape(t, v):
        return k + V(
            (
                s * (0.197 * v - 0.082) + 0.024 * sin(19 * v + t),
                -0.151 * v + 0.019 * t + 0.041 * sin(t * 3 + 27 * v),
                0.148 - 0.096 * v - t * (0.789 - 0.217 * v + 0.039 * sin(12 * v)),
            )
        )

    grid(31, 42, lambda t, v: (drape(t, v), w, uv(282 + 41 * v, 289 + 137 * t)), panel)
    for t in [0.949, 0.985, 1]:
        tube(lambda v: drape(t, v), 0.0032, w, cream, 47)
    for v in [0, 0.067, 0.556, 0.901, 1]:
        tube(lambda t: drape(t, v), 0.0027, w, linen, 32)
    for j in range(13):
        q = drape(1, j / 13)
        arc(
            [q, q + X * 0.014 - Z * 0.023, drape(1, (j + 1) / 13)],
            0.0028,
            w,
            cream,
            9,
            4,
        )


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
            uv(x + 11 * v, y + 43 * t - 5 * abs(2 * v - 1)),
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
        lambda t: path([a, a + X * s * 0.164 + Z * 0.073, e], t),
        lambda t: 0.093 - 0.053 * t,
        group(f"Wing.{s}"),
        skin,
        22,
        12,
    )
    oval(e, X * 0.073, Y * 0.061, Z * 0.064, skin, group(f"Fan.{s}"), 13, 8)
    w = group(f"Fan.{s}")
    arc(
        [e, e + V((s * 0.141, 0.021, -0.068)), q],
        lambda t: 0.058 * (1 - 0.82 * t),
        w,
        linen,
        27,
        8,
    )
    for j in reversed(range(13)):
        u = j / 12
        p = a.lerp(e, u) + V((s * 0.098 * u, 0.025, -0.137 * u * u))
        terminus = V(
            (
                s * (0.286 + 0.394 * u),
                0.289 + 0.103 * sin(4 * u),
                1.148 + 0.337 * u if s > 0 else 1.239 - 0.542 * u,
            )
        )
        feather(
            p,
            terminus,
            0.077,
            mix(f"Fan.{s}", f"Tine.{s}", ease((u - 0.336) * 1.9)),
            279 + rand(0, 22),
            196 + rand(0, 41),
        )
    for i in range(4):
        for j in range(12):
            u = j / 11
            p = a.lerp(e, u) + V(
                (
                    s * 0.036 * i * u,
                    -0.027 - i * 0.019,
                    -0.261 + 0.099 * i - 0.112 * u * u,
                )
            )
            terminus = p + V(
                (
                    s * (0.136 + 0.059 * u),
                    0.005,
                    -0.247 + 0.029 * i + rand(-0.057, 0.033),
                )
            )
            feather(
                p,
                terminus,
                0.063,
                wing_weight(s, u),
                281 + rand(0, 25),
                163 + rand(0, 43),
            )
    for j in range(17):
        u = j / 16
        p = a.lerp(e, u) + Y * 0.079 + Z * 0.031
        feather(
            p, p + V((s * 0.151, 0.024, -0.161)), 0.043, wing_weight(s, u), 297, 192
        )
        p = e + V((rand(-0.061, 0.059), rand(-0.057, 0.063), rand(0.019, 0.064)))
        bead(p, rand(0.009, 0.021), group(f"Fan.{s}"), pale if j % 3 else ivory)
    if s > 0:
        for i in range(4):
            p = e + V((0.448 - 0.012 * i, -0.091, 0.063 - 0.184 * i))

            def rib(t):
                return (
                    e.lerp(p, t)
                    + Z * (0.091 + 0.019 * i) * sin(t * pi)
                    + Y * 0.029 * sin(t * pi)
                )

            tube(rib, lambda t: 0.023 * (1 - t), w, skin, 24, 7)
            for t in [0.217, 0.411, 0.688]:
                bead(rib(t), 0.019 * (1 - 0.784 * t), w, linen)
            if i:

                def web(t, v):
                    k = t * (0.968 - 0.217 * sin(pi * v) + 0.014 * sin(17 * v))
                    return rib(k).lerp(
                        e.lerp(prev, k) + Z * (0.072 + 0.019 * i) * sin(k * pi), v
                    ) + Y * 0.032 * sin(v * pi)

                grid(
                    19,
                    21,
                    lambda t, v: (web(t, v), w, uv(711 + 37 * t, 52 + 28 * v)),
                    panel,
                )
                tube(lambda v: web(1, v), 0.0024, w, scar, 27)
            prev = p
        for j in range(3):

            def chain(t):
                return path(
                    [
                        a + Z * 0.104,
                        e - Z * 0.149 * (j + 1) - Y * 0.153,
                        e + X * 0.221 - Y * 0.143 - Z * 0.024 * j,
                    ],
                    t,
                )

            tube(chain, 0.0036, w, golden, 31, 5)
            p = chain(0.619) + X * j * 0.021
            arc([chain(0.619), p - Z * 0.113], 0.0024, w, brass)
            oval(p - Z * 0.139, X * 0.019, Y * 0.021, Z * 0.047, pale, w, 10, 7)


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


w = group("Crook")
arc([grip - axis * 1.244, grip, top], 0.019, w, golden, 25, 11)


def curl(t):
    return path(
        [
            top,
            top + V((-0.014, 0.002, 0.117)),
            top + V((-0.123, 0.004, 0.184)),
            top + V((-0.256, 0.013, 0.171)),
            top + V((-0.296, 0.011, 0.061)),
            top + V((-0.262, 0.004, -0.003)),
            crookend,
            crookend + V((0.026, -0.007, 0.042)),
        ],
        t,
    )


tube(curl, lambda t: 0.026 * (1 - 0.994 * t**3.4), w, golden, 45, 11)
for j in range(17):
    t = j / 18
    n = (curl(t + 0.011) - curl(t)).normalized()
    r = 0.027 * (1 - 0.927 * t**3.4)
    ring(curl(t), Y * r, n.cross(Y) * r, 0.0037, w, welt, 11, 5)
for j in range(19):
    p = grip + axis * (0.256 - 0.081 * j)
    ring(p, Y * 0.02, axis.cross(Y) * 0.02, 0.004, w, brass, 14, 5)
    if j in [6, 9, 12, 15]:
        oval(p + F * 0.021, X * 0.023, Y * 0.021, axis * 0.069, pale, w, 11, 7)
bead(grip - axis * 1.243, 0.027, w, brass)
w = group("Chime")
for i in range(5):
    ring(
        crookend - Z * i * 0.018,
        X * 0.011 if i % 2 else Y * 0.011,
        Z * 0.014,
        0.0029,
        w,
        brass,
        13,
        4,
    )
casting(crookend - Z * 0.136, 0.062, w)
arc([crookend - Z * 0.131, crookend - Z * 0.203], 0.005, group("Tongue"), brass)
bead(crookend - Z * 0.203, 0.014, group("Tongue"), golden)
w = group("Stream")
for s in sides:

    def tape(t, v):
        return crookend + V(
            (
                s * (0.023 + 0.093 * t + 0.031 * sin(7 * t)) + 0.053 * (v - 0.5),
                0.014 * sin(17 * v + 4 * t),
                -0.178 - t * (0.369 + 0.084 * s + 0.056 * sin(v * 5)),
            )
        )

    grid(31, 19, lambda t, v: (tape(t, v), w, uv(449 + 27 * v, 513 + 84 * t)), panel)
    for v in [0, 1]:
        tube(lambda t: tape(t, v), 0.003, w, cream, 29)
w = group("Bag")
p = V((-0.213, -0.273, 0.994))


def body(t, v):
    a = tau * v

    def flat(x):
        return (1 if x >= 0 else -1) * abs(x) ** 0.273

    return p + V((0.094 * flat(sin(a)), -0.054 * flat(cos(a)), 0.219 * (t - 0.5)))


grid(
    14,
    41,
    lambda t, v: (body(t, v), w, uv(402 + 27 * sin(tau * v), 461 - 51 * t)),
    panel,
)
for t in [0.011, 0.754, 0.994]:
    tube(lambda v: body(t, v), 0.006, w, welt, 53)
for s in sides:
    arc(
        [
            p + X * s * 0.069 + Z * 0.061,
            p + X * s * 0.067 + Z * 0.134,
            p + X * 0.074 + Y * 0.031 + Z * 0.263,
        ],
        0.011,
        w,
        tar,
    )
for j in range(8):
    a = j * tau / 8
    arc(
        [
            p + F * 0.061,
            p + F * 0.061 + (X * sin(a) + Z * cos(a)) * (0.051 - 0.016 * (j % 2)),
        ],
        0.0032,
        w,
        golden,
    )
bead(p + F * 0.059, 0.012, w, golden)
for i in range(3):
    p = V((0.153 + 0.023 * i, -0.291 - 0.017 * i, 1.269))
    q = p - Z * (0.251 + 0.121 * i) + X * 0.102
    arc([p, p.lerp(q, 0.5) + F * 0.056, q], 0.004, waist, brass)
    oval(q, 0.024 * X, 0.021 * Y, 0.057 * Z, pale, waist, 13, 8)
    bead(q + Z * 0.049, 0.011, waist, golden)

mesh.finish("The ninth vigil")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 104, b / 104, c / 104, d / 104)

    step = float(name == "Move")
    gather = cue(4, 16, 26, 46)
    focus = cue(13, 28, 39, 52)
    cast = cue(33, 52, 52, 78)
    settle = cue(52, 65, 72, 101)
    gleam = cue(43, 52, 52, 63)
    hit = beat("Hit", 0.032, 0.237, 0.326, 0.946)
    return_to_stance = beat("Hit", 0.223, 0.441, 0.57, 1)
    examine = beat("Victory", 0.021, 0.349, 0.744, 0.981)
    exchange = beat("Victory", 0.319, 0.491, 0.642, 0.837)
    kneel = beat("Yield", 0.027, 0.87)
    bow = beat("Yield", 0.371, 0.946)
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
        + -0.451 * gather
        + 0.507 * cast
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
            +0.023
            - 0.089 * breath
            + 0.712 * gather
            - 0.543 * cast
            - 0.258 * hit
            + 0.455 * examine
            - 0.364 * exchange,
        )
        @ Q(
            X,
            -0.127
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
                    + 0.077 * step
                    + 0.031 * kneel
                    + 0.083 * hit
                ),
            )
            @ Q(X, -0.017 + 0.013 * cos(phase) - max(0, clearance - 0.121) * 1.33),
        )
        start = chest + turn @ (a - chest)
        # The upper fan responds before its hanging chains sweep forward.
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
                    + 0.263 * focus
                    + 0.212 * cast
                    - 0.181 * settle
                    - 0.129 * hit
                    + 0.297 * examine
                    - 0.117 * exchange
                    - 0.052 * kneel
                ),
            )
            @ Q(
                X,
                0.042 * cos(phase)
                + 0.126 * step
                + 0.125 * gather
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
                    + 0.118 * focus
                    + 0.196 * cast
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
        key(
            f"Lock.{s}",
            Q(
                X,
                -0.076
                + 0.072 * sin(phase)
                + 0.11 * step
                - 0.109 * cast
                + 0.157 * hit
                - 0.202 * bow,
            )
            @ Q(
                Y,
                0.055 * cos(phase)
                + 0.093 * focus
                - 0.147 * cast
                + 0.127 * settle
                - 0.083 * exchange,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    -0.018 * sin(p)
                    - 0.106 * gather
                    + 0.028 * focus
                    + 0.594 * cast
                    + 0.096 * hit
                    + 0.091 * examine
                    - 0.074 * exchange
                    - 0.061 * bow,
                    0.081 * step * cos(p)
                    + 0.244 * gather
                    - 0.056 * focus
                    - 0.494 * cast
                    - 0.071 * settle
                    - 0.138 * hit
                    - 0.087 * examine
                    - 0.084 * exchange
                    - 0.023 * bow,
                    0.024 * cos(p)
                    + 0.083 * step
                    + 0.133 * gather
                    + 0.062 * focus
                    + 0.059 * cast
                    + 0.146 * hit
                    + 0.176 * examine
                    - 0.186 * exchange
                    - 0.133 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.047 * sin(p)
                    - 0.209 * gather
                    + 0.183 * cast
                    + 0.162 * hit
                    - 0.143 * examine,
                )
                @ Q(
                    X,
                    0.031 * sin(phase)
                    - 0.363 * gather
                    - 0.202 * focus
                    + 1.357 * cast
                    + 0.379 * settle
                    + 0.214 * hit
                    - 0.117 * examine
                    + 0.179 * exchange
                    + 0.692 * bow,
                )
                @ Q(
                    Y,
                    0.038 * cos(p)
                    - 0.061 * gather
                    + 0.353 * cast
                    - 0.237 * hit
                    + 0.124 * examine,
                )
            )
        else:
            target = h + V(
                (
                    0.019 * breath
                    - 0.364 * gather
                    + 0.029 * focus
                    + 0.061 * cast
                    + 0.107 * hit
                    - 0.162 * examine
                    - 0.074 * exchange
                    - 0.213 * bow,
                    -0.118 * step * cos(p)
                    - 0.298 * gather
                    - 0.134 * focus
                    + 0.371 * cast
                    - 0.127 * hit
                    - 0.216 * examine
                    - 0.107 * exchange
                    - 0.089 * bow,
                    0.017 * sin(p)
                    + 0.057 * step
                    + 0.374 * gather
                    + 0.049 * focus
                    + 0.091 * cast
                    + 0.196 * hit
                    + 0.548 * examine
                    + 0.283 * exchange
                    - 0.212 * bow,
                )
            )
            rotation = (
                turn
                @ Q(
                    Z,
                    0.081 * sin(p)
                    - 0.337 * gather
                    - 0.316 * focus
                    + 0.487 * cast
                    - 0.198 * hit
                    - 0.441 * examine,
                )
                @ Q(
                    X,
                    0.083 * sin(p)
                    + 0.184 * gather
                    + 0.619 * cast
                    - 0.438 * settle
                    + 0.183 * hit
                    + 0.349 * examine
                    - 0.348 * exchange
                    + 0.147 * bow,
                )
                @ Q(
                    Y,
                    0.043 * cos(p)
                    - 0.569 * gather
                    - 0.39 * focus
                    + 0.321 * cast
                    - 0.41 * hit
                    - 0.552 * examine
                    - 0.448 * exchange
                    + 0.713 * bow,
                )
            )
        reach = target - start
        target -= reach.normalized() * max(
            0, reach.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.399 + Y * 0.176 - Z * 0.791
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
        "Bag",
        Q(Y, 0.086 * sin(p) + 0.149 * gather - 0.082 * cast + 0.185 * hit + 0.166 * bow)
        @ Q(X, 0.11 * step * cos(p) + 0.026 * breath - 0.043 * cast + 0.08 * settle),
    )
    for s in sides:
        key(
            f"Sleeve.{s}",
            Q(
                X,
                0.027 * sin(p)
                + 0.162 * step
                - 0.174 * focus
                + (0.388 if s > 0 else -0.726) * cast
                - 0.241 * hit
                - 0.146 * exchange
                + 0.171 * bow,
            )
            @ Q(Y, 0.084 * sin(p) - 0.149 * cast + 0.177 * settle),
        )
    for j in range(5):
        key(
            f"Finger{j}",
            Q(
                Y,
                0.096 * sin(p + 0.47 * j)
                - 0.538 * gather
                - 0.214 * focus
                + 0.153 * cast
                - 0.82 * hit
                - 0.216 * examine
                - 0.451 * exchange
                - 0.167 * bow,
            )
            @ Q(
                Z,
                0.043 * cos(p + j)
                + (j - 2) * (0.047 * gather - 0.05 * hit + 0.041 * exchange),
            ),
        )
    key(
        "Crook",
        Q(
            axis,
            0.029 * breath
            - 0.226 * gather
            + 0.109 * cast
            + 0.327 * hit
            + 0.217 * exchange
            - 0.168 * bow,
        ),
    )
    key(
        "Chime",
        Q(
            X,
            0.139 * sin(p)
            - 0.183 * step * cos(p)
            + 0.389 * gather
            - 0.133 * focus
            - 0.672 * cast
            - 0.453 * gleam
            + 0.039 * settle
            - 0.327 * hit
            - 0.237 * exchange
            - 0.421 * bow,
        )
        @ Q(
            Y,
            0.064 * cos(p)
            + 0.274 * focus
            - 0.271 * cast
            - 0.288 * hit
            - 0.224 * exchange,
        ),
    )
    key(
        "Tongue",
        Q(
            X,
            0.112 * sin(p)
            + 0.177 * step
            + 0.226 * gather
            - 0.319 * focus
            - 0.733 * cast
            + 0.768 * gleam
            + 0.274 * settle
            + 0.914 * hit
            - 0.352 * examine
            + 0.223 * exchange,
        )
        @ Q(Y, 0.052 * sin(2 * p) + 0.168 * cast + 0.261 * hit),
    )
    key(
        "Stream",
        Q(
            X,
            0.154 * sin(p)
            + 0.232 * step
            + 0.198 * gather
            - 0.079 * focus
            - 0.643 * cast
            + 0.179 * settle
            - 0.166 * hit
            + 0.244 * exchange
            - 0.193 * bow,
        )
        @ Q(
            Y,
            0.143 * sin(p)
            + 0.154 * focus
            - 0.218 * cast
            + 0.273 * settle
            + 0.133 * hit,
        ),
    )
    key(
        "Heart",
        Q(
            X,
            0.166 * cos(3 * p)
            - 0.031 * gather
            + 0.14 * cast
            + 0.27 * hit
            - 0.184 * bow,
        ),
    )
    heart = rig.pose.bones["Heart"]
    heart.scale = (
        1 + 0.113 * sin(p * 3) + 0.18 * gather + 0.243 * gleam + 0.121 * exchange,
    ) * 3
    heart.keyframe_insert("scale", frame=round(t * counts[name]))


counts = dict(Idle=134, Move=48, Attack=104, Hit=26, Victory=118, Yield=78)
bake(rig, tuple(counts.values()), pose)
