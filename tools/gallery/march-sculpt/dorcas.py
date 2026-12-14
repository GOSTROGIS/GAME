"""Dorcas Wrenlow • Mistress of the last delivery. Blender 4.3 -- model.glb."""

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
    "Dorcas Wrenlow", bpy.data.armatures.new("Rushlight Post")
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
rng = random.Random(5771)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.953))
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
    ankle = V((s * 0.173, 0.018 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.204, 0, 1.657))
    elbow = V((s * 0.321, -0.037, 1.302))
    wrist = V((-0.337, -0.291, 1.246)) if s < 0 else V((0.362, -0.322, 1.361))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.18 * s * X, chest + 0.26 * s * X - 0.60 * Z, "Root")
grip = arms[1][2] + F * 0.093
wick = grip + Z * 0.409
joint("Rushlight", grip, wick, "Hand.1")
joint("Flame", wick, wick + Z * 0.124, "Rushlight")
joint("Ember", wick + Z * 0.061, wick + Z * 0.132, "Flame")
letter = arms[-1][2] + V((0.026, -0.111, 0.031))
joint("Writ", letter, letter + Z * 0.139, "Hand.-1")
joint("Seal", letter - Z * 0.049, letter - Z * 0.151, "Writ")
joint("Tippet", V((0, -0.153, 1.264)), V((0, -0.251, 0.598)), "Root")
joint("Bag", V((-0.206, -0.098, 1.207)), V((-0.291, -0.134, 0.959)), "Root")
for s in sides:
    a = head + V((s * 0.073, -0.033, 0.044))
    joint(f"Lock.{s}", a, a + V((s * 0.031, -0.061, -0.24)), "Head")
    joint(
        f"Ends.{s}",
        a + V((s * 0.031, -0.061, -0.24)),
        a + V((s * 0.07, -0.107, -0.508)),
        f"Lock.{s}",
    )
    p = V((s * 0.194, 0.07, 1.69))
    joint(f"Flounce.{s}", p, p + V((s * 0.08, 0.171, -0.753)), "Chest")
for j in range(4):
    p = letter + V((-0.026, -0.011, (j - 1.5) * 0.022))
    joint(f"Fingers{j}", p, p + X * 0.071, "Hand.-1")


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


panel = mesh.front = weave("Blackberry velvet", (0.216, 0.124, 0.193))
pad = weave("Dried heather", (0.397, 0.229, 0.306))
buff = weave("Parchment", (0.826, 0.722, 0.552))


def uv(x, y):
    return (x / 512, y / 512)


skin = finish("Copper", (0.508, 0.286, 0.187))
blush = finish("Ochre", (0.164, 0.048, 0.027))
fold = finish("Kohl brown", (0.029, 0.009, 0.006))
hair = finish("Penny red", (0.186, 0.044, 0.017), rough=0.626)
tar = finish("Oilskin", (0.039, 0.026, 0.017))
welt = finish("Moss thread", (0.191, 0.147, 0.084))
golden = finish("Lamplighter brass", (0.494, 0.326, 0.118), 0.542, 0.417)
ash = finish("Pale ash", (0.463, 0.387, 0.312))
clay = finish("Sealing wax", (0.174, 0.023, 0.011))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000463
boot_hide = weave("Oil-blackened leather", (0.194, 0.122, 0.078))
inkblue = finish("Oil ink", (0.021, 0.054, 0.177), 0.043, 0.347)
blue = finish("Ink stain", (0.017, 0.036, 0.112), 0.046, 0.524)
nail = finish("Blue nail", (0.052, 0.138, 0.266), 0.15, 0.291)
glint = finish("Rush flame", (0.979, 0.428, 0.054), 0.067, 0.349, 1.92)
glow = finish("Wick", (0.941, 0.618, 0.23), 0.081, 0.369, 3.31)
rose = finish("Burnished copper", (0.397, 0.115, 0.023), 0.562, 0.35)
silver = finish("Moonlight", (0.578, 0.482, 0.388), rough=0.556)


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
    (-281, 2, -131, 0.4),
    (-272, 57, -94, 115),
    (-241, 89, -62, 164),
    (-205, 112, -39, 175),
    (-163, 131, -21, 182),
    (-123, 148, -8, 195),
    (-73, 167, 3, 210),
    (-45, 172, 6, 213),
    (0, 169, 11, 207),
    (65, 171, 14, 211),
    (125, 166, 17, 207),
    (174, 155, 18, 196),
    (216, 146, 19, 169),
    (254, 104, 26, 114),
    (283, 1, 29, 1),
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
    side = x / 169
    x = abs(x)
    nose = (
        28 * g(x, z - 8, 19, 76)
        + 42 * g(x, z + 55, 19, 47)
        + 45 * g(x, z + 85, 26, 21)
        + 17 * g(x - 26, z + 93, 14, 13)
    )
    brow = (
        17 * g(x - 85, z - 49, 59, 24)
        - 23 * g(x - 84, z, 49, 34)
        + 13 * g(x - 94, z + 4, 26, 14)
    )
    cheek = 32 * g(x - 108, z + 51, 51, 41) - 11 * g(x - 107, z + 136, 29, 52)
    lips = (
        19 * g(x, z + 149, 59, 47)
        + 11 * g(x - 14, z + 135, 22, 9)
        + 14 * g(x, z + 164, 42, 11)
    )
    lips -= 4 * g(x - 61 + 0.341 * (z + 131), z + 142, 5, 36)
    chin = 16 * g(x, z + 227, 52, 31) - 5 * g(x, z + 191, 47, 17)
    return -(nose + brow + cheek + lips + chin) + side * sin(z * 0.038)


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


# Reed-smoke eye sockets, pinched brow and a permanent ink trail.
def complexion():
    z, x = np.mgrid[-281:283:626j, -197:197:492j]
    p = np.full(x.shape + (3,), (0.736, 0.556, 0.456))

    def glaze(a, b, w, h, tint, opacity):
        alpha = opacity * np.exp(-((a / w) ** 2 + (b / h) ** 2))
        p[:] += (np.asarray(tint) - p) * alpha[:, :, None]

    u = np.abs(x)
    glaze(u - 116, z + 67, 53, 51, (0.823, 0.401, 0.327), 0.71)
    glaze(u - 98, z + 19, 49, 28, (0.382, 0.214, 0.181), 0.63)
    glaze(u - 85, z - 25, 57, 21, (0.286, 0.188, 0.189), 0.77)
    glaze(
        u - 84,
        z - 42 + 0.00142 * (u - 76) ** 2 - 0.063 * x,
        47,
        9,
        (0.193, 0.057, 0.019),
        0.94,
    )
    glaze(u - 82, z + 29 + 0.0021 * (u - 92) ** 2, 39, 3, (0.167, 0.079, 0.049), 0.52)
    glaze(u - 26, z + 93, 16, 11, (0.154, 0.062, 0.032), 0.85)
    glaze(x, z + 56, 27, 53, (0.882, 0.551, 0.432), 0.486)
    glaze(u - 76 + 0.512 * (z + 151), z + 141, 5.6, 36, (0.421, 0.271, 0.206), 0.642)
    glaze(x, z + 147, 69, 25, (0.538, 0.158, 0.156), 1)
    glaze(x, z + 164, 42, 12, (0.759, 0.387, 0.317), 0.84)
    glaze(x, z + 145 + 4 * np.cos(0.076 * x), 61, 4, (0.092, 0.035, 0.026), 1)
    glaze(x, z + 203, 54, 16, (0.441, 0.241, 0.187), 0.59)
    glaze(x, z + 232, 56, 29, (0.856, 0.601, 0.479), 0.63)
    for j in range(3):
        glaze(x, z - 74 - 19 * j + 0.0014 * x * x, 99, 2, (0.441, 0.288, 0.232), 0.51)
    glaze(x - 99 + 0.123 * z, z + 47, 3.1, 34, (0.066, 0.081, 0.22), 0.84)
    for j in range(89):
        a, b = rand(-157, 157), rand(-85, -37)
        r = rand(0.31, 1.96)
        glaze(x - a, z - b, r, r * 0.893, (0.192, 0.079, 0.041), rand(0.12, 0.62))
    p += noise.normal(0, 0.017, x.shape)[:, :, None]
    return pigment("Reed smoke", p, 0.613)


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
    center = cornea(0.468, 0.581)[0] + F * 0.00045
    oval(
        center,
        X * 0.0069,
        Y * 0.0025,
        Z * 0.0069,
        finish("Marsh iris", (0.051, 0.104, 0.082), 0.09, 0.211),
        H,
        21,
        9,
    )
    oval(center + F * 0.0019, X * 0.00401, Y * 0.0014, Z * 0.0042, sable, H)
    bead(center + F * 0.0037 - X * 0.0019 + Z * 0.0016, 0.00092, H, pearl)
    for i in range(22):
        x = 31 + 4.24 * i
        z = 42 + 5 * s + 18 * sin(pi * i / 22) + rand(-6, 4)
        tube(
            lambda u: facepos(s * (x + 17 * u), z + 6 * sin(pi * u), 2),
            lambda u: 0.00061 * (1 - u),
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
    lambda u: facepos(114 * u - 57, -145 + 3 * sin(3 * pi * u), 1.52),
    lambda u: 0.00111 * sin(pi * u),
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


def cap(t, v):
    a = tau * v
    phi = (0.863 + 0.776 * (1 - cos(a)) + 0.044 * cos(6 * a)) * (1 - t)
    return head + V(
        (0.091 * sin(phi) * sin(a), 0.015 - 0.113 * sin(phi) * cos(a), 0.14 * cos(phi))
    )


grid(26, 67, lambda t, v: (cap(t, v), H, (t, v)), hair)
for s in sides:

    def hw(t):
        if t < 0.438:
            return mix("Head", f"Lock.{s}", ease((t - 0.181) / 0.221))
        return mix(f"Lock.{s}", f"Ends.{s}", ease((t - 0.529) / 0.173))

    for i in range(86):
        v = (i + 0.02) / 173
        m = rng.choice([hair, hair, hair, wood, copper, rose])
        if s < 0 and 0.047 < v < 0.127:
            m = silver
        a = cap(0.14, s * v)
        q = cap(0.017, s * v) + X * s * (0.049 if v < 0.126 else 0.018) - Z * 0.012
        side = 0.091 + rand(0.001, 0.033)
        depth = rand(-0.121, -0.066) + 0.267 * min(1, v * 2.84) ** 2
        mid = head + V((s * side, depth, -0.123))
        end = head + V((s * (side + 0.044), 1.366 * depth, rand(-0.557, -0.35)))

        # Each curl winds around a slightly different axis and length.
        def fall(t):
            p = path([a, q, mid, mid.lerp(end, 0.35) + s * X * 0.034, end], t)
            r = 0.019 * t**0.72
            return p + V((r * sin(t * 29 + i * 0.31), r * cos(t * 29 + i * 0.31), 0))

        tube(fall, lambda u: 0.0067 * (1 - u**2.12), hw, m, 27, 5)
    for i in range(19):
        start = cap(0.094, s * rand(0.002, 0.144))
        mid = head + V(
            (s * rand(0.084, 0.104), rand(-0.111, -0.091), rand(-0.036, 0.046))
        )
        end = mid + V((s * 0.004, 0.026, rand(-0.141, -0.061)))
        arc(
            [
                start,
                start + X * s * 0.066 + F * 0.011,
                mid,
                mid.lerp(end, 0.58) + X * s * 0.017,
                end,
            ],
            lambda u: 0.00133 * (1 - u**1.3),
            H,
            hair if s > 0 else silver,
            21,
            5,
        )


# The crown is made of repurposed lamp caps. Each has an oil-dark
# perforated drum, brass roof, vent, and the scorched stub of a wick.
def lid(c, r, w):
    for j in range(2):
        ring(c + Z * j * r * 0.772, X * r, Y * r, 0.0036, w, golden, 21)
    for j in range(7):
        a = tau * j / 7
        p = c + r * (X * sin(a) + Y * cos(a))
        arc([p, p + Z * r * 0.794], 0.0022, w, brass, 4, 5)
    oval(c + Z * r * 0.313, X * r * 0.61, Y * r * 0.61, Z * r * 0.56, glint, w, 10, 7)
    grid(
        8,
        18,
        lambda u, v: (
            c
            + V(
                (
                    r * cos(tau * v) * (1.141 - u**0.648),
                    r * sin(tau * v) * (1.141 - u**0.648),
                    r * (0.782 + 0.998 * u),
                )
            ),
            w,
            (u, v),
        ),
        golden,
    )
    bead(c + Z * r * 1.791, 0.0077, w, brass)
    arc([c + Z * r * 1.799, c + Z * r * 2.171], 0.003, w, tar)


for j in range(3):
    ring(
        head + Z * (0.099 + 0.012 * j),
        X * 0.112,
        Y * 0.117,
        0.0081,
        H,
        tar if j == 1 else golden,
        43,
    )
for j in range(9):
    a = tau * j / 9
    c = head + V((0.108 * sin(a), -0.112 * cos(a), 0.115))
    lid(c, 0.027 + 0.013 * (0.5 + 0.5 * cos(a)) ** 3, H)
    p = c - Z * 0.019
    arc(
        [p, p - Z * 0.014 - X * 0.007, p - Z * 0.031, p - Z * 0.014 + X * 0.007, p],
        0.0026,
        H,
        golden,
    )
    bead(p - Z * 0.027, 0.0048, H, nail)
for j in range(52):
    a = pi + (j - 25.5) * 0.047
    m = hair if j % 4 else copper

    def nape(t):
        q = cap(0.512 * (1 - t), a)
        return q + V(
            (0.009 * sin(22 * t + j), 0.013 + 0.011 * sin(19 * t + j), -0.101 * t**3)
        )

    tube(nape, lambda t: 0.0091 * (1 - t**4), H, m, 24, 5)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.161, 0.129, 1.279),
            (0.201, 0.149, 1.411),
            (0.204, 0.166, 1.519),
            (0.218, 0.138, 1.608),
            (0.198, 0.119, 1.683),
            (0.093, 0.094, 1.726),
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
    43,
    lambda t, v: (
        head
        + V((0.063 * sin(tau * v), 0.007 - 0.063 * cos(tau * v), 0.211 * t - 0.306)),
        torso,
        (t, v),
    ),
    skin,
)
# An upright, pleated collar hides a chain of used wax seals.
for i in range(23):
    a = (0.16 + 0.68 * i / 22) * tau
    p = V((0.132 * sin(a), -0.159 * cos(a), 1.709))
    arc(
        [
            p - Z * 0.043,
            p,
            p + V((0.037 * sin(a), -0.049 * cos(a), 0.113 - 0.074 * cos(a))),
        ],
        lambda t: 0.018 + 0.011 * t,
        torso,
        buff,
        9,
        6,
    )
for i in range(3):

    def coil(v):
        a = tau * v
        return V(
            (
                (0.214 - i * 0.032) * sin(a),
                -0.04 - (0.169 - i * 0.026) * cos(a),
                1.639 + 0.041 * i - 0.077 * cos(a),
            )
        )

    tube(coil, 0.036, torso, pad if i != 2 else panel, 48, 9, lambda u, v: (v, u))
    tube(lambda v: coil(v) + Z * 0.032, 0.006, torso, golden, 49)
for j in range(12):
    p = coil((j - 5.5) * 0.022) + F * 0.062 - Z * 0.082
    arc([p, p + Z * 0.054], 0.003, torso, golden)
    oval(p, X * 0.019, Y * 0.009, Z * 0.021, clay, torso, 11, 7)
    bead(p + F * 0.008, 0.006, torso, golden)
for s in sides:
    for a in [0.131, 0.47, 1.221, 2.609]:
        tube(lambda t: jerkin(t, s * a, 0.011), 0.004, jw, welt, 33)
    for j in range(2):

        def skirt(t, v):
            a = s * (
                0.098 + 0.231 * t + 0.119 * j + (pi - 0.098 - 0.231 * t - 0.119 * j) * v
            )
            r = 0.208 + 0.207 * t**0.61 + 0.028 * j + 0.021 * sin(15 * a + t * 3)
            h = 0.877 + 0.079 * v - 0.043 * cos(a * 4) - j * (0.21 + 0.19 * cos(a))
            return V((r * sin(a), -r * cos(a) + 0.048 * t, 1.247 - h * t))

        def wf(t, v):
            return mix("Root", f"Tail.{s}", ease(t * 2.38) * ease((1 - v) * 2.7))

        grid(
            24,
            66,
            lambda t, v: (skirt(t, v), wf(t, v), (t, v)),
            panel if j == 0 else pad,
            s > 0,
        )
        for v in [0, 0.026, 0.274, 0.7]:
            tube(lambda t: skirt(t, v), 0.004, lambda t: wf(t, v), welt, 27)
        for t in [0.93, 0.972, 1]:
            tube(
                lambda v: skirt(t, v),
                0.005,
                lambda v: wf(t, v),
                golden if t == 0.972 else tar,
                89,
            )
        for i in range(25):
            v = i / 25
            bead(skirt(0.952, v), 0.007, wf(0.952, v), golden)

    def cape(t, v):
        a = 1.654 + v * 1.522
        r = 0.223 + 0.284 * t + 0.032 * t * sin(26 * v + 2 * t)
        return V(
            (
                s * r * sin(a),
                0.055 - r * cos(a) + 0.147 * t,
                1.701 - 0.018 * v - t * (0.921 + 0.417 * v + 0.084 * sin(24 * v)),
            )
        )

    def cw(t):
        return mix("Chest", f"Flounce.{s}", ease(t * 3))

    grid(28, 56, lambda t, v: (cape(t, v), cw(t), (t, v)), panel, s > 0)
    for v in [0.012, 0.056, 0.248, 0.497, 0.753, 0.979]:
        tube(lambda t: cape(t, v), 0.0037, cw, golden if v < 0.1 else welt, 36)
    for t in [0.945, 0.977, 1]:
        tube(lambda v: cape(t, v), 0.0045, cw(t), golden if t == 0.977 else pad, 75)
    for j in range(4):
        a = 0.119 + j * 0.25
        for i in range(3):
            u = 0.348 + 0.142 * i
            arc(
                [
                    cape(u, a),
                    cape(u + 0.059, a - 0.056),
                    cape(u + 0.112, a),
                    cape(u + 0.059, a + 0.056),
                    cape(u, a),
                ],
                0.003,
                cw(u),
                golden,
                16,
                4,
            )
            bead(cape(u + 0.059, a), 0.012, cw(u), rose)


def tippet(t, v):
    return V(
        (
            (v - 0.5) * (0.169 + 0.147 * t),
            -0.243 - 0.198 * t**0.74 - 0.014 * cos(13 * v),
            1.236 - t * (0.603 + 0.126 * sin(pi * v)),
        )
    )


w = group("Tippet")
grid(25, 28, lambda t, v: (tippet(t, v), w, (t, v)), buff)
for v in [0, 0.056, 0.944, 1]:
    tube(lambda t: tippet(t, v), 0.0044, w, rose, 33)
for i in range(21):
    t = 0.1 + i * 0.034
    tube(
        lambda v: tippet(
            t + 0.004 * sin(37 * v + i), 0.151 + (0.542 + 0.126 * sin(i)) * v
        )
        + F * 0.003,
        0.002,
        w,
        blue,
        27,
        4,
    )
p = tippet(0.829, 0.5) + F * 0.017
oval(p, 0.041 * X, 0.012 * Y, 0.042 * Z, clay, w)
ring(p + F * 0.009, X * 0.029, Z * 0.029, 0.004, w, golden, 19)
for i in range(4):
    t = 0.196 + 0.033 * i
    tube(lambda v: jerkin(t, tau * v, 0.043), 0.023, jw(t), tar, 55)
    for j in range(19):
        bead(jerkin(t, tau * j / 19, 0.065), 0.006, jw(t), rose)
p = V((0, -0.267, 1.215))
ring(p, 0.047 * X, 0.048 * Z, 0.009, waist, golden, 19)
bead(p, 0.026, waist, clay)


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
        [0.092, 0.081, 0.078, 0.094, 0.094, 0.078, 0.067, 0.062, 0.043],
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

    for i in [0.183, 0.248, 0.626, 0.683, 0.84, 0.911]:
        tube(lambda v: sleeve(i, v), 0.009, sw(i), golden if i > 0.68 else welt, 31, 6)
    for j in range(12):
        tube(
            lambda t: sleeve(0.061 + 0.817 * t, j / 12 + 0.04 * sin(pi * t)),
            lambda t: 0.005 + 0.014 * sin(pi * t) ** 2,
            lambda t: sw(0.061 + 0.817 * t),
            pad,
            25,
            6,
            lambda t, v: (v, t),
        )
        p = sleeve(0.882, j / 12)
        arc(
            [p, p + (p - h).normalized() * 0.023, p + F * 0.059],
            0.011,
            sw(0.882),
            buff,
            9,
            5,
        )
    w = group(f"Hand.{s}")
    c = grip if s > 0 else letter
    oval(
        h + F * 0.062 + X * s * 0.019, 0.048 * X, 0.077 * Y, 0.064 * Z, blue, w, 19, 13
    )
    oval(
        c + X * s * 0.024 + Y * 0.061,
        0.043 * X,
        0.059 * Y,
        0.057 * Z,
        inkblue,
        w,
        17,
        12,
    )
    for i in range(4):
        p = c + (i - 1.5) * Z * 0.026
        points = [
            p + X * s * 0.036 + Y * 0.031,
            p + X * s * 0.049 - Y * 0.012,
            p + X * s * 0.021 + F * 0.038,
            p - X * s * 0.014 + F * 0.036,
            p - X * s * 0.031 + F * 0.013,
        ]
        fw = w if s > 0 else group(f"Fingers{i}")
        arc(points, lambda t: 0.015 - 0.004 * t, fw, inkblue, 19, 8)
        for q in points[1:4]:
            bead(q, 0.013, fw, inkblue)
            arc(
                [q + Z * 0.01 + F * 0.011, q + F * 0.014, q - Z * 0.009 + F * 0.011],
                0.001,
                fw,
                blue,
                6,
                4,
            )
        if i == 2:
            ring(points[2], Y * 0.016, Z * 0.015, 0.0034, fw, golden)
    tip = c - X * s * 0.029 + Z * 0.063 + F * 0.021
    arc(
        [
            h,
            c + Y * 0.038 - X * s * 0.018 + Z * 0.02,
            c + Y * 0.007 - X * s * 0.046 + Z * 0.053,
            tip,
        ],
        lambda t: 0.024 - 0.008 * t,
        w,
        inkblue,
        22,
        9,
    )
    oval(tip + F * 0.008, 0.01 * X, 0.005 * Y, 0.013 * Z, nail, w)


def scroll(c, d, w):
    arc([c - d, c, c + d], 0.024, w, buff, 13, 12)
    for s in sides:
        for r in [0.022, 0.016, 0.01]:
            ring(c + s * d, X * r, r * Y, 0.0029, w, welt, 14, 4)
        for u in [0.51, 0.563]:
            ring(c + s * d * u, X * 0.025, Y * 0.025, 0.004, w, rose, 15, 5)


scroll(letter, Z * 0.181, group("Writ"))
w = group("Seal")
p = letter - Z * 0.049
for s in sides:
    arc(
        [p, p + X * s * 0.021 + F * 0.034 - Z * 0.051, p + F * 0.031 - Z * 0.105],
        0.004,
        w,
        clay,
    )
p += F * 0.031 - Z * 0.105
oval(p, 0.034 * X, 0.011 * Y, 0.031 * Z, clay, w)
ring(p + F * 0.011, X * 0.021, Z * 0.021, 0.003, w, golden)
w = group("Bag")
p = V((-0.319, -0.121, 1.02))
oval(p, X * 0.117, Y * 0.139, Z * 0.139, tar, w, 21, 14)
for i in range(5):
    a = tau * i / 5
    scroll(p + V((0.069 * sin(a), 0.079 * cos(a), 0.109)), Z * rand(0.087, 0.133), w)
for z in [0.078, -0.047]:
    ring(p + z * Z, X * 0.109, Y * 0.138, 0.012, w, rose, 23)
bead(p + F * 0.139, 0.022, w, golden)
w = group("Rushlight")
arc([grip - Z * 0.146, grip, wick - Z * 0.029], 0.022, w, tar, 12, 11)
for i in range(5):
    tube(
        lambda t: grip
        + V(
            (
                0.021 * sin(i * 1.256 + 8 * t),
                0.021 * cos(i * 1.256 + 8 * t),
                t * 0.391 - 0.131,
            )
        ),
        0.003,
        w,
        golden,
        21,
    )
for z in [-0.131, -0.079, 0.083, 0.111, 0.232, 0.264]:
    ring(grip + Z * z, 0.027 * X, 0.027 * Y, 0.007, w, rose)
bead(grip - Z * 0.149, 0.032, w, golden)
lid(wick - Z * 0.122, 0.063, w)
for s in sides:
    arc(
        [
            wick - Z * 0.197,
            wick + X * s * 0.058 - Z * 0.144,
            wick + X * s * 0.083 - Z * 0.078,
            wick + X * s * 0.066 - Z * 0.061,
        ],
        0.008,
        w,
        golden,
        25,
    )
for i in range(7):
    a = tau * i / 7
    p = V((sin(a), cos(a), 0))
    tube(
        lambda t: wick
        + Z * (t * 0.142 - 0.003)
        + p * (0.013 + 0.016 * sin(t * pi) - 0.014 * t)
        + X * 0.034 * t**2,
        0.016 if i == 0 else lambda t: 0.019 * (1 - t**1.41),
        group("Flame"),
        glint,
        19,
        6,
    )
tube(
    lambda t: wick + Z * (0.061 + 0.226 * t) + X * (0.023 * sin(t * 6) + 0.035 * t),
    lambda t: 0.038 * (1 - t**0.681),
    group("Ember"),
    glow,
    27,
    9,
)

mesh.finish("Every word")


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    step = float(name == "Move")
    gather = cue(3, 21, 28, 46)
    focus = cue(11, 27, 35, 49)
    cast = cue(33, 50, 50, 74)
    settle = cue(50, 63, 71, 90)
    gleam = cue(42, 50, 50, 63)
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
        + 0.414 * gather
        - 0.352 * cast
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
            - 0.468 * gather
            + 0.379 * cast
            - 0.258 * hit
            + -0.234 * examine
            + 0.53 * exchange,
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
            f"Flounce.{s}",
            Q(
                X,
                0.058
                + 0.023 * cos(phase)
                + 0.204 * step
                + 0.106 * gather
                + 0.142 * cast
                + 0.331 * hit
                - 0.249 * bow,
            )
            @ Q(
                Y, s * (0.037 * sin(phase) - 0.061 * step - 0.038 * cast - 0.141 * hit)
            ),
        )
        key(
            f"Lock.{s}",
            Q(
                X,
                0.021 * sin(phase)
                - 0.04 * step
                - 0.091 * cast
                + 0.168 * hit
                - 0.366 * bow,
            )
            @ Q(
                Y,
                0.043 * cos(phase)
                + 0.104 * focus
                - 0.144 * cast
                + 0.128 * settle
                - 0.072 * exchange,
            ),
        )
        key(
            f"Ends.{s}",
            Q(
                X,
                0.064
                + 0.036 * cos(phase)
                - 0.068 * step
                - 0.22 * cast
                + 0.156 * settle
                + 0.16 * hit
                - 0.347 * bow,
            )
            @ Q(
                Y,
                0.054 * sin(phase)
                - 0.163 * gather
                + 0.274 * focus
                - 0.224 * cast
                - 0.169 * exchange,
            ),
        )
        if s < 0:
            target = h + V(
                (
                    -0.016 * sin(p)
                    + 0.272 * gather
                    - 0.083 * focus
                    - 0.192 * cast
                    + 0.09 * hit
                    + 0.247 * examine
                    - 0.176 * exchange
                    - 0.067 * bow,
                    0.099 * step * cos(p)
                    - 0.167 * gather
                    + 0.041 * focus
                    + 0.36 * cast
                    + 0.101 * hit
                    - 0.179 * examine
                    + 0.057 * exchange
                    - 0.118 * bow,
                    0.021 * cos(p)
                    + 0.041 * step
                    + 0.267 * gather
                    + 0.136 * focus
                    + 0.03 * cast
                    + 0.149 * hit
                    + 0.484 * examine
                    + 0.278 * exchange
                    - 0.092 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.071 * sin(p)
                    + 0.334 * gather
                    - 0.429 * cast
                    - 0.28 * hit
                    + 0.259 * examine,
                )
                @ Q(
                    X,
                    0.026 * sin(phase)
                    - 0.179 * gather
                    + 0.458 * cast
                    + 0.18 * settle
                    + 0.384 * hit
                    - 0.517 * examine
                    + 0.443 * exchange
                    + 0.931 * bow,
                )
                @ Q(
                    Y,
                    0.021 * cos(p)
                    + 0.701 * gather
                    + 0.131 * cast
                    - 0.217 * hit
                    + 0.672 * examine
                    - 0.873 * exchange,
                )
            )
        else:
            target = h + V(
                (
                    0.019 * breath
                    + 0.186 * gather
                    - 0.071 * focus
                    - 0.358 * cast
                    + 0.091 * hit
                    + 0.049 * examine
                    - 0.258 * exchange
                    + 0.033 * bow,
                    -0.099 * step * cos(p)
                    + 0.144 * gather
                    - 0.033 * focus
                    - 0.522 * cast
                    - 0.076 * settle
                    - 0.154 * hit
                    - 0.101 * examine
                    - 0.113 * exchange
                    - 0.063 * bow,
                    0.027 * sin(p)
                    + 0.058 * step
                    + 0.318 * gather
                    + 0.091 * focus
                    + 0.149 * cast
                    + 0.219 * hit
                    + 0.116 * examine
                    - 0.111 * exchange
                    - 0.118 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    0.049 * sin(p)
                    + 0.419 * gather
                    - 0.068 * cast
                    - 0.292 * hit
                    - 0.233 * examine,
                )
                @ Q(
                    X,
                    0.045 * sin(phase)
                    - 0.421 * gather
                    + 0.183 * focus
                    + 1.394 * cast
                    + 0.436 * settle
                    - 0.276 * hit
                    + 0.086 * examine
                    + 0.17 * exchange
                    + 0.711 * bow,
                )
                @ Q(
                    Y,
                    0.049 * cos(p)
                    + 0.037 * gather
                    - 0.026 * cast
                    + 0.328 * hit
                    - 0.211 * examine,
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
        "Tippet",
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
    key(
        "Rushlight",
        Q(
            Z,
            0.077 * sin(p)
            + 0.328 * gather
            - 0.42 * cast
            + 0.187 * settle
            - 0.266 * hit,
        ),
    )
    key(
        "Flame",
        Q(Y, 0.09 * cos(p * 3) - 0.291 * focus + 0.156 * cast + 0.219 * hit)
        @ Q(
            X,
            0.077 * sin(4 * p)
            - 0.26 * step
            + 0.175 * focus
            - 0.29 * cast
            - 0.155 * settle
            + 0.266 * hit
            - 0.478 * bow,
        ),
    )
    key(
        "Ember",
        Q(
            X,
            0.154 * sin(p * 5)
            + 0.273 * focus
            + 0.193 * cast
            - 0.487 * settle
            + 0.284 * hit,
        )
        @ Q(Y, 0.19 * sin(3 * p) - 0.291 * cast + 0.172 * settle),
    )
    flare = rig.pose.bones["Ember"]
    flare.scale = (1 + 0.147 * sin(p * 5) + 2.1 * gleam + 0.427 * exchange,) * 3
    flare.keyframe_insert("scale", frame=round(t * counts[name]))
    key(
        "Writ",
        Q(
            Z,
            0.079 * breath
            + 0.313 * gather
            - 0.124 * cast
            + 0.127 * hit
            - 0.259 * exchange,
        ),
    )
    key(
        "Seal",
        Q(
            X,
            0.166 * sin(p)
            + 0.19 * step
            + 0.139 * gather
            - 0.158 * cast
            + 0.26 * hit
            - 0.196 * exchange,
        )
        @ Q(Y, 0.091 * sin(p) + 0.184 * focus - 0.326 * cast - 0.127 * hit),
    )
    for i in range(4):
        key(
            f"Fingers{i}",
            Q(
                Z,
                0.041 * sin(p + i)
                + 0.089 * gather
                - 0.07 * cast
                + 0.098 * hit
                - 0.066 * examine
                + 0.053 * exchange,
            ),
        )


counts = dict(Idle=116, Move=48, Attack=94, Hit=26, Victory=112, Yield=76)
bake(rig, tuple(counts.values()), pose)
