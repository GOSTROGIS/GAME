"""Garth Mora • Captain of the noon train. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Garth Mora", bpy.data.armatures.new("The Blind Caravan")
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
rng = random.Random(75413)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.949))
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
    ankle = V((s * 0.173, 0.038 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.241, 0, 1.663))
    elbow = V((s * 0.363, -0.084, 1.307))
    wrist = V((-0.424, -0.383, 1.384)) if s < 0 else V((0.423, -0.26, 1.066))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[-1][2] + F * 0.093
shaft = (Z - 0.073 * X + 0.026 * Y).normalized()
joint("Crook", grip, grip + shaft * 0.601, "Hand.-1")
hook = grip + shaft * 0.711 + X * 0.129
joint("Lead", hook, hook - Z * 0.216, "Crook")
joint("Beard", head + V((0, -0.116, -0.094)), head + V((0, -0.179, -0.417)), "Head")
joint("Veil", head + V((0.086, 0.086, 0.06)), head + V((0.152, 0.214, -0.291)), "Head")
joint("Compass", arms[1][2] + F * 0.09, arms[1][2] + F * 0.09 - Z * 0.124, "Hand.1")
joint("Cloth", V((0, -0.169, 1.24)), V((0, -0.322, 0.505)), "Root")
anchors = []
for i in range(6):
    a = 0.473 + i * 0.948
    p = V((0.307 * sin(a), -0.022 - 0.283 * cos(a), 1.188 + 0.041 * sin(a * 2)))
    joint(f"Gourd{i}", p, p - 0.13 * Z, "Root")
    anchors.append((p, a))
for s in sides:
    p = V((s * 0.153, 0.094, 1.694))
    joint(f"Duster.{s}", p, p + Y * 0.171 - 0.621 * Z, "Chest")


mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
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
y, x = np.mgrid[0:512, 0:512]


def weave(name, tint):
    twill = 0.036 * np.sin(2.31 * x) * np.cos(1.77 * y) + 0.032 * np.cos(1.86 * y)
    wash = 0.025 * np.sin(0.048 * x + 0.012 * y) + 0.023 * np.cos(0.041 * y - 0.038 * x)
    dust = noise.normal(size=x.shape) * 0.041
    return pigment(name, (twill + wash + dust)[:, :, None] + np.array(tint))


panel = mesh.front = weave("Night indigo", (0.157, 0.192, 0.274))
pad = weave("Saffron", (0.571, 0.295, 0.084))
buff = weave("Sun-bleached linen", (0.691, 0.612, 0.456))


def uv(x, y):
    return (x / 512, y / 512)


skin = finish("Copper", (0.314, 0.157, 0.082))
blush = finish("Ochre", (0.164, 0.048, 0.027))
fold = finish("Kohl brown", (0.029, 0.009, 0.006))
hair = finish("Salt beard", (0.226, 0.192, 0.151), rough=0.626)
tar = finish("Oilskin", (0.039, 0.026, 0.017))
welt = finish("Moss thread", (0.191, 0.147, 0.084))
golden = finish("Reckoning gold", (0.494, 0.326, 0.118), 0.542, 0.417)
ash = finish("Pale ash", (0.463, 0.387, 0.312))
clay = finish("Raw sienna", (0.174, 0.023, 0.011))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000516
boot_hide = weave("Oil-blackened leather", (0.194, 0.122, 0.078))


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


profiles = [
    (-281, 2, -116, 1),
    (-271, 72, -95, 106),
    (-243, 122, -74, 137),
    (-201, 139, -54, 156),
    (-163, 147, -36, 164),
    (-119, 149, -22, 167),
    (-72, 159, -4, 188),
    (-41, 171, 6, 194),
    (0, 164, 14, 201),
    (58, 161, 15, 207),
    (127, 162, 18, 201),
    (166, 154, 21, 196),
    (213, 132, 29, 168),
    (253, 98, 27, 121),
    (283, 1, 32, 1),
]


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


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
    side = x / 182
    x = abs(x)
    brow = (
        22 * g(x - 84, z - 39 - 13 * side, 65, 22)
        - 24 * g(x - 87, z, 52, 32)
        + 11 * g(x - 92, z + 4, 34, 19)
    )
    nose = (
        47 * g(x, z - 4, 19, 77) + 54 * g(x, z + 51, 23, 41) + 66 * g(x, z + 90, 22, 25)
    )
    nose += 27 * g(x - 29, z + 93, 19, 17) + 19 * g(x, z + 93, 16, 12)
    cheek = 37 * g(x - 107, z + 52, 42, 34) - 19 * g(x - 117, z + 116, 36, 42)
    lips = (
        19 * g(x, z + 155, 69, 43)
        + 14 * g(x - 23, z + 142, 34, 15)
        + 12 * g(x, z + 175, 42, 11)
    )
    lips -= 6 * g(x - 71 + 0.504 * (z + 141), z + 139, 6, 41)
    chin = 18 * g(x, z + 231, 69, 41) + 8 * g(x - 125, z + 187, 39, 36)
    return -(nose + brow + cheek + lips + chin) + 1.6 * side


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


# Hand-placed complexion fields, temple marks, nasolabial lines and
# the diagonal salt trace under the eye shade.
def complexion():
    z, x = np.mgrid[-281:283:626j, -197:197:492j]
    p = np.full(x.shape + (3,), (0.633, 0.425, 0.279))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.745, 0.355, 0.203), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.24, 0.137, 0.108), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.19, 0.099, 0.074), 0.77)
    glaze(
        u - 84,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.052, 0.026, 0.018),
        0.94,
    )
    glaze(u - 82, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 29, z + 94, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 53, (0.727, 0.434, 0.297), 0.486)
    glaze(u - 76 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.225, 0.11, 0.094), 0.642)
    glaze(x, z + 155, 69, 25, (0.442, 0.166, 0.089), 1)
    glaze(x, z + 171, 42, 12, (0.759, 0.387, 0.317), 0.84)
    glaze(x, z + 156 + 4 * np.cos(0.076 * x), 61, 4, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.239, 0.092, 0.047), 0.59)
    glaze(x, z + 232, 56, 29, (0.642, 0.397, 0.257), 0.63)
    for j in range(3):
        glaze(x, z - 74 - 19 * j + 0.0014 * x * x, 99, 2, (0.281, 0.133, 0.092), 0.51)
    glaze(x - 108 - 0.2 * z, z - 58, 4, 51, (0.802, 0.571, 0.41), 0.67)
    for j in range(153):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.45, 2.91)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.027, x.shape)[:, :, None]
    return pigment("Wind-scoured cheeks", p, 0.613)


face = complexion()


def portrait(u, v):
    p = skull(u, (v + 0.5) % 1)
    x, y, z = (p - head) / mm
    return p, H, (0.5 + x / 394, (z + 281) / 564)


grid(139, 151, portrait, face)
for s in sides:
    ear = pt(s * 167, 6, -71)
    oval(ear, 0.021 * X, 0.017 * Y, 0.043 * Z, skin, H, 16, 12)
    ring(ear + s * 0.017 * X, Y * 0.011, Z * 0.031, 0.0051, H, skin)
    oval(ear + s * 0.021 * X - Y * 0.007, 0.004 * X, 0.006 * Y, 0.013 * Z, fold, H)
    arc(
        [facepos(s * x, z, 1.5) for x, z in [(17, -98), (27, -93), (37, -96)]],
        lambda t: 0.00197 * sin(pi * t),
        H,
        fold,
        15,
        7,
    )
    for i in range(67):
        x = s * rand(59, 127)
        z = rand(-132, -42)
        size = rand(0.0011, 0.0047)
        q = facepos(x, z, 1.44)
        oval(
            q,
            (X + s * Y * 0.69) * size,
            0.00081 * Y,
            size * Z * 1.54,
            ash if i % 5 else skin,
            H,
            5,
            3,
        )
    for i in range(7):
        z = -83 - i * 8
        arc(
            [
                facepos(s * (94 + q * 36), z - q * 13 + 6 * sin(q * 5), 0.41)
                for q in [0, 0.25, 0.5, 0.75, 1]
            ],
            lambda u: 0.00065 * sin(pi * u),
            H,
            blush,
            12,
            4,
        )
tube(
    lambda u: facepos(119 * u - 59.5, -154 + 3 * sin(3 * pi * u), 1.52),
    lambda u: 0.00153 * sin(pi * u),
    H,
    fold,
    37,
    6,
)

# A deeply curved sun shield with an individually planished surface.
bronzeplate = finish("Hammered bronze", (0.384, 0.194, 0.077), 0.713, 0.408)
oxide = finish("Salt patina", (0.069, 0.127, 0.11), 0.338, 0.507)
scrim = finish("Unbleached flax", (0.391, 0.321, 0.228))


def shade(t, v):
    a = (v - 0.5) * 3.228
    mask = 0.095 + 0.033 * cos(a) + 0.029 * exp(-(((v - 0.5) / 0.091) ** 2))
    dents = 0.0016 * sin(v * 119 + t * 4) * cos(27 * t) + 0.0017 * sin(26 * t - v * 19)
    return head + V(
        (
            (0.099 + dents) * sin(a),
            -(mask + dents + 0.017 * t * t) * cos(a),
            -0.029
            + 0.082 * t
            + 0.014 * exp(-(((v - 0.5) / 0.104) ** 2))
            - 0.013 * sin(2 * a) ** 2,
        )
    )


grid(28, 103, lambda t, v: (shade(t, v), H, (t, v)), bronzeplate)
for i in [0, 0.071, 0.911, 1]:
    tube(
        lambda v: shade(i, v),
        0.0033 if i in [0, 1] else 0.0019,
        H,
        golden if i else tar,
        73,
        6,
    )
for i in range(28):
    v = (i + 0.51) / 28
    q = shade(0.136, v)
    bead(q, 0.0029, H, oxide if i % 3 == 0 else brass)
for s in sides:
    for i in range(7):
        v = 0.5 + s * (0.087 + i * 0.046)
        tube(lambda t: shade(0.291 + 0.367 * t, v + 0.027 * t), 0.00155, H, tar, 11, 5)
    q = shade(0.5, 0.5 + s * 0.5)
    ring(q, 0.022 * Y, 0.022 * Z, 0.005, H, oxide)
    oval(q, 0.007 * X, 0.018 * Y, 0.018 * Z, brass, H)
    arc([q, q + Y * 0.073, head + Y * 0.123], 0.017, H, tar, 19)


def headwrap(t, v):
    phi = (1 - t) * 1.547
    a = tau * v
    r = 0.137 + 0.014 * sin(a * 2 - t * 19)
    return head + V(
        (
            r * sin(phi) * sin(a),
            0.029 - r * sin(phi) * cos(a),
            0.043 + 0.129 * cos(phi) - 0.012 * cos(a),
        )
    )


grid(24, 61, lambda t, v: (headwrap(t, v), H, (t, v)), buff)
for i in range(6):

    def winding(v):
        return headwrap(i * 0.112 + 0.096 + 0.061 * sin(tau * v + i * 0.811), v)

    tube(winding, 0.016, H, buff if i != 2 else pad, 49, 8, lambda u, v: (v, u))
    tube(lambda v: winding(v) - Z * 0.011, 0.0033, H, scrim, 57)
for s in sides:
    p = pt(154 * s, -21, -53)
    for j in range(18):
        a = rand(-0.016, 0.016)
        b = rand(-0.012, 0.024)
        arc(
            [
                p + V((a, b, 0)),
                p + V((a, b - 0.01, -0.052)),
                pt(134 * s, -152, -166) + X * a,
                pt(96 * s, -241, -247) + Y * b,
            ],
            lambda u: 0.0063 * (1 - u * 0.71),
            H,
            hair if j % 3 else ash,
            19,
            5,
        )
    for j in range(22):
        x = j * 2.23
        arc(
            [
                facepos(s * (x + 6), -118 + rand(-5, 5), 2),
                facepos(s * (x + 36), -131, 11),
                facepos(s * (x + 52), -153, 18),
                facepos(s * (x + 47), rand(-238, -187), rand(27, 51)),
            ],
            lambda u: 0.0038 * (1 - u * 0.93),
            H,
            hair if j % 3 else ash,
            15,
            5,
        )


def beardweight(t):
    return mix("Head", "Beard", ease(t * 3.1))


for j in range(83):
    x = rand(-0.067, 0.067)
    a = facepos(x / mm, -191 + rand(-18, 14), 4)
    y = rand(-0.024, 0.018)
    p = head + V((x * 0.591, -0.251 + y, -0.226 + rand(-0.032, 0.019)))
    q = head + V((x * 0.318 + 0.026, -0.322 + y, -0.361 + rand(-0.044, 0.049)))
    arc(
        [
            a,
            a + V((0.004, -0.063, -0.047)),
            p,
            p.lerp(q, 0.528) + V((rand(-0.015, 0.01), -0.012, 0.011)),
            q,
        ],
        lambda u: 0.0064 * (1 - u * 0.849),
        beardweight,
        hair if j % 3 else ash,
        23,
        5,
    )
for i in range(3):
    ring(
        head + V((0.013, -0.296, -0.281 - 0.012 * i)),
        X * 0.038,
        Y * 0.026,
        0.0042,
        group("Beard"),
        golden if i == 1 else oxide,
        23,
    )


# Back flap, separated from the captain's thin cheek whiskers.
def veil(t, v):
    return head + V(
        (
            0.224 * (v - 0.5) + 0.113 * t * t,
            0.144 + 0.083 * t + 0.023 * sin(v * 17 + 3 * t),
            0.093 - 0.57 * t + 0.023 * t * sin(14 * v),
        )
    )


grid(21, 33, lambda t, v: (veil(t, v), mix("Head", "Veil", ease(t * 4)), (t, v)), pad)
for i in [0, 1]:
    tube(
        lambda t: veil(t, i),
        0.004,
        lambda t: mix("Head", "Veil", ease(t * 4)),
        scrim,
        26,
    )
for s in sides:
    for i in range(34):
        a = facepos(s * rand(11, 59), rand(-136, -111), 6)
        q = facepos(s * rand(63, 89), rand(-176, -137), rand(18, 46))
        arc(
            [
                a,
                a + X * s * 0.016 + F * 0.008,
                q,
                q + Z * rand(-0.033, 0.006) + s * X * rand(-0.008, 0.021) + F * 0.009,
            ],
            lambda t: 0.00168 * (1 - t**3),
            H,
            ash if i % 3 else hair,
            17,
            5,
        )
    for i in range(42):
        p = shade(rand(0.113, 0.841), 0.5 + s * rand(0.257, 0.478))
        bead(p, rand(0.00082, 0.00263), H, oxide if i % 4 == 0 else brass)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.183, 0.146, 1.279),
            (0.208, 0.161, 1.411),
            (0.228, 0.178, 1.519),
            (0.244, 0.143, 1.608),
            (0.259, 0.153, 1.683),
            (0.119, 0.121, 1.726),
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
        uv(500 * v, 500 * u),
    ),
    panel,
)
grid(
    17,
    41,
    lambda t, v: (
        head
        + V((0.072 * sin(tau * v), 0.008 - 0.073 * cos(tau * v), 0.219 * t - 0.317)),
        torso,
        (t, v),
    ),
    skin,
)
# Layers of sun-bleached cloth gathered on a copper collar pin.
for i in range(4):

    def scarf(v):
        a = tau * v
        r = 0.223 - i * 0.024
        return V(
            (
                r * sin(a),
                -0.029 - r * 0.934 * cos(a),
                1.638 + 0.036 * i - 0.049 * cos(a + i * 0.61),
            )
        )

    tube(scarf, 0.049, torso, buff if i != 1 else pad, 54, 9, lambda u, v: (v, u))
    tube(lambda v: scarf(v) - Z * 0.036, 0.009, torso, scrim, 55)
for s in sides:
    for a in [0.136, 0.262, 0.99, 2.412]:
        tube(lambda t: jerkin(t, s * a, 0.009), 0.0039, jw, welt, 39)
    for j in range(8):
        t = 0.291 + 0.042 * j
        a = jerkin(t, 0.21 * s, 0.024)
        bead(a, 0.0076, jw(t), golden)
        arc([a, jerkin(t + 0.037, -0.21 * s, 0.024)], 0.004, jw(t), scrim)
    # Sun coat: overlapping side skirts and long ink-blue dust flaps.
    for j in range(2):

        def flank(t, v):
            a = s * (
                0.159 + 0.336 * t + 0.14 * j + (pi - 0.147 - 0.336 * t - 0.14 * j) * v
            )
            r = 0.235 + 0.129 * t + 0.028 * j + 0.013 * sin(12 * a + t * 4)
            h = 0.683 - 0.246 * j + 0.028 * sin(a * 5 + t) + 0.037 * v
            return V((r * sin(a), -r * cos(a) + 0.051 * t * t, 1.238 - h * t))

        def weight(t, v):
            return mix("Root", f"Tail.{s}", ease(t * 2.51) * ease((1 - v) * 2.43))

        grid(
            23,
            48,
            lambda t, v: (flank(t, v), weight(t, v), (t, v)),
            panel if not j else pad,
            s > 0,
        )
        for v in [0, 0.023, 0.37]:
            tube(lambda t: flank(t, v), 0.0037, lambda t: weight(t, v), scrim, 32)
        for t in [0.917, 0.98]:
            tube(lambda v: flank(t, v), 0.005, lambda v: weight(t, v), welt, 61)
        for i in range(18):
            v = i / 18
            q = flank(1, v)
            arc(
                [q, q - Z * 0.022, q - Z * rand(0.039, 0.079) + X * s * 0.011],
                lambda u: 0.008 * (1 - u * 0.89),
                weight(1, v),
                scrim,
                7,
                4,
            )

    def cloak(t, v):
        return V(
            (
                s * (0.235 + 0.213 * t) * sin(1.347 + v * 1.794),
                0.055
                - (0.244 + 0.222 * t) * cos(1.347 + v * 1.794)
                + 0.131 * t
                + 0.019 * sin(21 * v + 3 * t),
                1.749 - 0.039 * v - t * (1.147 + 0.139 * v + 0.052 * sin(9 * v)),
            )
        )

    def cw(t):
        return mix("Chest", f"Duster.{s}", ease(t * 3.9))

    grid(32, 37, lambda t, v: (cloak(t, v), cw(t), (t, v)), panel, s > 0)
    for v in [0.016, 0.052, 0.481, 0.93, 0.997]:
        tube(lambda t: cloak(t, v), 0.0053, cw, scrim if v < 0.52 else welt, 47)
    for t in [0.965, 1]:
        tube(lambda v: cloak(t, v), 0.0051, cw(t), welt, 59)
    for i in range(9):
        t = 0.27 + 0.074 * i
        arc(
            [cloak(t, 0.48), cloak(t + 0.038, 0.531), cloak(t + 0.058, 0.48)],
            0.0037,
            cw(t),
            golden,
            8,
            5,
        )
        bead(cloak(t, 0.478), 0.0061, cw(t), brass)


# A log of the train embroidered on the indigo front panel.
def tabard(t, v):
    return V(
        (
            (v - 0.5) * (0.192 + 0.086 * t),
            -0.292 - 0.048 * t - 0.014 * cos(17 * v + 3 * t),
            1.211 - t * (0.577 + 0.077 * sin(pi * v) + 0.022 * sin(9 * v)),
        )
    )


w = group("Cloth")
grid(28, 31, lambda t, v: (tabard(t, v), w, (t, v)), panel)
for v in [0, 0.045, 0.933, 1]:
    tube(lambda t: tabard(t, v), 0.005, w, scrim, 28)
for i in range(7):
    t = 0.18 + i * 0.094
    tube(
        lambda u: tabard(t + 0.033 * sin(pi * u), 0.14 + 0.72 * u) - Y * 0.005,
        0.0034,
        w,
        welt,
        19,
        5,
    )
    bead(tabard(t + 0.033, 0.5) + F * 0.005, 0.009, w, golden)
for t in [0.229, 0.274, 0.313]:
    tube(lambda v: jerkin(t, v * tau, 0.047), 0.023, jw(t), tar, 58, 7)
    for i in range(22):
        bead(jerkin(t, tau * i / 22, 0.072), 0.0051, jw(t), golden)
p = V((0, -0.321, 1.219))
ring(p, 0.046 * X, 0.044 * Z, 0.009, waist, bronzeplate, 19)
oval(p, 0.037 * X, 0.015 * Y, 0.037 * Z, oxide, waist)
bead(p + F * 0.014, 0.012, waist, golden)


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

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        panel if upper.startswith("Arm") else boot_hide,
    )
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
        [0.127, 0.123, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(173 + 32 * sin(tau * v), 586 + 78 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(242 + 33 * sin(tau * v), 598 + 46 * u)),
        boot_hide,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (193, 615))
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
        [0.096, 0.087, 0.089, 0.094, 0.094, 0.078, 0.069, 0.067, 0.049],
        lambda u, v: uv(
            473 * v,
            440 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (62, 451))
    for i in [0.311, 0.59, 0.612]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(57, 438 if i < 0.55 else 492, 14, 17),
        )
    tube(lambda t: sleeve(0.926, t), 0.009, sw(0.926), tar, 34)

    for i in range(8):
        t = 0.578 + i * 0.048
        tube(
            lambda v: sleeve(t + 0.013 * sin(tau * v + i), v),
            0.016,
            sw(t),
            buff if i % 3 else pad,
            27,
            6,
            lambda u, v: (u, v),
        )
    for i in [0.264, 0.316, 0.377, 0.904, 0.974]:
        tube(lambda v: sleeve(i, v), 0.009, sw(i), tar, 27, 6)

    # Scalloped shoulder drape above the arm bands.
    def shoulder(t, v):
        phi = tau * v
        q = 0.139 + 1.973 * t
        return a + V(
            (
                s * 0.139 * sin(q) * sin(phi) + s * 0.067 * t,
                -0.136 * sin(q) * cos(phi),
                0.131 * cos(q) - 0.037 * t - 0.015 * t * sin(phi * 3),
            )
        )

    grid(17, 34, lambda t, v: (shoulder(t, v), group(upper), (t, v)), pad, s > 0)
    for t in [0.84, 1]:
        tube(lambda v: shoulder(t, v), 0.0065, group(upper), welt, 39)
    w = group(f"Hand.{s}")
    c = grip if s < 0 else h + F * 0.093
    oval(
        h + F * 0.062 + X * s * 0.022, 0.046 * X, 0.071 * Y, 0.061 * Z, skin, w, 19, 13
    )
    oval(h + F * 0.047 + X * s * 0.037, 0.039 * X, 0.063 * Y, 0.061 * Z, tar, w, 19, 12)
    for i in range(4):
        p = c + (i - 1.5) * Z * 0.028
        points = [
            p + X * s * 0.04 + Y * 0.031,
            p + X * s * 0.052 - Y * 0.012,
            p + X * s * 0.021 + F * 0.041,
            p - X * s * 0.015 + F * 0.039,
            p - X * s * 0.031 + F * 0.013,
        ]
        arc(points, lambda t: 0.017 - 0.004 * t, w, skin, 19, 8)
        for q in points[1:4]:
            bead(q, 0.014, w, skin)
            arc(
                [q + Z * 0.011 + F * 0.011, q + F * 0.015, q - Z * 0.009 + F * 0.011],
                0.0009,
                w,
                blush,
                5,
                4,
            )
    arc(
        [
            h,
            c + Y * 0.038 - X * s * 0.018 + Z * 0.02,
            c + Y * 0.007 - X * s * 0.046 + Z * 0.053,
            c - X * s * 0.029 + Z * 0.067 + F * 0.018,
        ],
        lambda t: 0.024 - 0.008 * t,
        w,
        skin,
        22,
        9,
    )

reed = finish("Hollow cane", (0.296, 0.157, 0.039), rough=0.746)
gourd = finish("Salt gourd", (0.443, 0.197, 0.052), rough=0.596)


def vessel(c, height, r, w):
    def shell(t, v):
        a = tau * v
        radius = r * mesh.smooth(
            [0.18, 0.18, 0.261, 0.171, 0.488, 0.98, 1, 0.711, 0.049], t * 8
        )
        radius *= 1 + 0.041 * sin(8 * a)
        return c + V((radius * sin(a), radius * cos(a), -height * t))

    grid(21, 28, lambda t, v: (shell(t, v), w, (t, v)), gourd)
    for i in [0.041, 0.21, 0.544, 0.761]:
        tube(lambda v: shell(i, v), 0.0048, w, tar if i < 0.24 else brass, 28)
    for i in range(5):
        tube(
            lambda t: shell(0.334 + 0.647 * t, i / 5 + 0.041 * sin(5 * t)),
            0.003,
            w,
            welt,
            19,
            5,
        )
        oval(
            shell(0.67, i / 5 + 0.106), 0.0068 * X, 0.0068 * Y, 0.011 * Z, fold, w, 9, 5
        )
    bead(c - Z * height, 0.009, w, brass)


for i, (p, a) in enumerate(anchors):
    w = group(f"Gourd{i}")
    q = p + V((0.087 * sin(a), -0.092 * cos(a), -0.083 - 0.026 * (i % 3)))
    arc([jerkin(0.241, a, 0.046), p, q], 0.0071, w, welt, 12, 6)
    ring(p, X * 0.018, Z * 0.022, 0.004, w, golden)
    vessel(q, 0.18 + 0.047 * (i % 3), 0.069 + 0.009 * (i % 2), w)
# The loose axle at the heart of a pocket sun dial.
q = arms[1][2] + F * 0.093
w = group("Compass")
arc([q + Z * 0.078, q - Z * 0.118], 0.022, w, tar)
p = q - Z * 0.193
ring(p, X * 0.083, Z * 0.083, 0.008, w, bronzeplate)
ring(p, X * 0.068, Z * 0.068, 0.005, w, oxide)
for i in range(7):
    angle = tau * i / 7
    v = cos(angle) * Z + sin(angle) * X
    arc([p, p + v * 0.083], 0.0054, w, golden)
    bead(p + v * 0.083, 0.008, w, brass)
oval(p, 0.019 * X, 0.036 * Y, 0.019 * Z, brass, w, 17, 8)
bead(p + F * 0.039, 0.012, w, oxide)
# A bent ash staff carries the sounding gourd in an open hook.
w = group("Crook")


def rod(t):
    return grip + shaft * (1.622 * t - 0.926) + X * 0.009 * sin(11 * t)


tube(rod, lambda u: 0.024 + 0.004 * cos(13 * u), w, wood, 67, 13)
for i in [0.017, 0.063, 0.429, 0.482, 0.536, 0.612, 0.639, 0.701, 0.915, 0.957]:
    ring(rod(i), X * 0.029, Y * 0.028, 0.006, w, golden if i < 0.48 else oxide, 24)
for i in range(7):
    tube(
        lambda t: rod(0.712 + 0.226 * t)
        + V(
            (0.026 * sin(t * tau + i * tau / 7), 0.026 * cos(t * tau + i * tau / 7), 0)
        ),
        0.0035,
        w,
        welt,
        28,
    )
p = rod(1)
arc(
    [p - Z * 0.063, p, p + Z * 0.066 + X * 0.053, hook + Z * 0.052, hook],
    lambda u: 0.024 - 0.011 * u,
    w,
    reed,
    36,
    9,
)
ring(hook, 0.021 * X, 0.026 * Z, 0.0064, w, golden)
bead(rod(0.003), 0.034, w, brass)
w = group("Lead")
arc([hook, hook - Z * 0.074], 0.0069, w, welt)
vessel(hook - Z * 0.074, 0.204, 0.068, w)

mesh.finish("Seven seasons east")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    gather = cue(4, 18, 28, 46)
    focus = cue(8, 27, 32, 46)
    cast = cue(29, 46, 46, 72)
    settle = cue(46, 59, 67, 89)
    gleam = cue(39, 46, 46, 57)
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
            -0.01 * breath + 0.061 * gather - 0.144 * cast + 0.063 * hit,
            -0.019
            - 0.011 * breath
            - 0.054 * step
            - 0.023 * step * cos(p * 2)
            - 0.046 * gather
            - 0.082 * cast
            - 0.093 * hit
            - 0.173 * kneel,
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
        - 0.323 * gather
        + 0.387 * cast
        + 0.239 * hit
        + 0.267 * exchange,
    ) @ Q(
        X,
        0.026 * sin(p)
        - 0.118 * focus
        + 0.178 * cast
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
            -0.062
            - 0.078 * breath
            + 0.497 * gather
            - 0.416 * cast
            - 0.258 * hit
            + -0.285 * examine
            + 0.544 * exchange,
        )
        @ Q(
            X,
            -0.027
            + 0.027 * sin(2 * p)
            + 0.037 * gather
            - 0.085 * cast
            + 0.17 * settle
            - 0.163 * hit
            + 0.172 * return_to_stance
            + 0.073 * examine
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
            f"Duster.{s}",
            Q(
                X,
                0.058
                + 0.023 * cos(phase)
                + 0.204 * step
                + 0.106 * gather
                + 0.142 * cast
                + 0.331 * hit
                - 0.099 * bow,
            )
            @ Q(
                Y, s * (0.037 * sin(phase) - 0.061 * step - 0.038 * cast - 0.141 * hit)
            ),
        )
        if s < 0:
            shift = V(
                (
                    -0.016 * sin(p)
                    - 0.067 * gather
                    - 0.041 * focus
                    + 0.087 * cast
                    + 0.12 * hit
                    - 0.089 * examine
                    + 0.224 * exchange
                    - 0.096 * bow,
                    0.068 * step * cos(p)
                    - 0.086 * gather
                    - 0.101 * focus
                    - 0.326 * cast
                    - 0.114 * settle
                    + 0.109 * hit
                    - 0.094 * examine
                    - 0.156 * exchange
                    - 0.163 * bow,
                    0.021 * cos(p)
                    + 0.079 * step
                    + 0.133 * gather
                    + 0.225 * focus
                    + 0.149 * cast
                    + 0.026 * hit
                    + 0.294 * examine
                    - 0.124 * exchange
                    - 0.134 * bow,
                )
            )
            target = h + shift
            rotation = (
                Q(
                    Z,
                    0.071 * sin(p)
                    + 0.637 * focus
                    + 0.246 * cast
                    + 0.117 * settle
                    - 0.338 * hit
                    + 0.291 * examine,
                )
                @ Q(
                    X,
                    0.019 * sin(phase)
                    + 0.069 * step
                    + 0.187 * gather
                    - 0.598 * focus
                    + 1.393 * cast
                    + 0.524 * settle
                    + 0.354 * hit
                    + 0.104 * examine
                    + 0.311 * exchange
                    + 0.636 * bow,
                )
                @ Q(
                    Y,
                    0.021 * cos(p)
                    - 0.207 * gather
                    + 0.078 * cast
                    - 0.217 * hit
                    - 0.313 * examine
                    + 0.139 * exchange,
                )
            )
        else:
            shift = V(
                (
                    0.018 * breath
                    - 0.268 * gather
                    + 0.156 * cast
                    + 0.071 * hit
                    - 0.182 * examine
                    + 0.083 * exchange
                    + 0.021 * bow,
                    -0.121 * step * cos(p)
                    - 0.223 * gather
                    - 0.093 * focus
                    + 0.156 * cast
                    - 0.136 * hit
                    - 0.278 * examine
                    + 0.117 * exchange
                    - 0.053 * bow,
                    0.027 * sin(p)
                    + 0.063 * step
                    + 0.374 * gather
                    + 0.134 * focus
                    + 0.327 * cast
                    + 0.176 * hit
                    + 0.498 * examine
                    + 0.196 * exchange
                    - 0.096 * bow,
                )
            )
            target = h + shift
            rotation = (
                turn
                @ Q(
                    Y,
                    0.057 * sin(p)
                    - 0.273 * gather
                    - 0.397 * cast
                    - 0.317 * hit
                    + 0.321 * examine,
                )
                @ Q(
                    X,
                    0.057 * sin(phase)
                    - 0.34 * gather
                    + 0.158 * cast
                    - 0.119 * hit
                    - 0.503 * examine
                    + 0.266 * exchange
                    + 0.159 * bow,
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
        "Cloth",
        Q(Y, 0.038 * breath + 0.097 * focus - 0.136 * cast + 0.193 * hit)
        @ Q(
            X, -0.051 - 0.034 * sin(p) - max(0, clearance - 0.096) * 1.387 - 0.102 * hit
        ),
    )
    key(
        "Crook",
        Q(
            shaft,
            0.057 * breath
            + 0.264 * focus
            - 0.247 * cast
            + 0.182 * settle
            - 0.136 * hit
            + 0.414 * exchange,
        ),
    )
    key(
        "Lead",
        Q(
            X,
            0.146 * sin(p)
            + 0.247 * step * cos(p)
            - 0.353 * gather
            + 0.527 * focus
            - 0.638 * cast
            - 0.149 * settle
            + 0.371 * hit
            - 0.177 * exchange
            - 0.344 * bow,
        )
        @ Q(
            Y,
            0.069 * cos(p)
            + 0.406 * focus
            - 0.163 * cast
            + 0.248 * settle
            - 0.361 * hit
            + 0.237 * exchange,
        ),
    )
    key(
        "Compass",
        Q(
            Y,
            0.187 * sin(p)
            + 0.452 * gather
            - 0.634 * cast
            + 0.339 * hit
            + 0.721 * examine
            - 0.869 * exchange,
        ),
    )
    key(
        "Beard",
        Q(
            X,
            -0.097
            + 0.042 * sin(p)
            - 0.13 * step
            - 0.047 * gather
            - 0.104 * cast
            + 0.149 * hit
            - 0.514 * bow,
        )
        @ Q(Y, 0.073 * sin(phase) + 0.169 * focus - 0.218 * cast - 0.124 * hit),
    )
    key(
        "Veil",
        Q(
            X,
            0.081
            + 0.055 * sin(p)
            + 0.183 * step
            + 0.124 * gather
            + 0.136 * cast
            + 0.284 * hit
            - 0.213 * bow,
        )
        @ Q(Y, 0.097 * cos(p) - 0.151 * focus + 0.08 * cast),
    )
    for i, (_, a) in enumerate(anchors):
        key(
            f"Gourd{i}",
            Q(Z, 0.084 * sin(phase + i) + 0.104 * step + 0.112 * cast + 0.068 * hit)
            @ Q(
                X,
                0.063 * sin(p + i)
                + 0.137 * step * cos(p)
                - 0.084 * focus
                + 0.123 * cast
                + 0.145 * hit
                + 0.141 * bow,
            )
            @ Q(
                Y,
                -sin(a)
                * (0.106 * step + 0.037 * sin(p * 2) + 0.091 * cast + 0.087 * hit),
            ),
        )


counts = dict(Idle=112, Move=44, Attack=92, Hit=24, Victory=98, Yield=82)
bake(rig, tuple(counts.values()), pose)
