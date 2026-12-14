"""Anka Mire • Voice of the lowest gate. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake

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
    "Anka Mire", bpy.data.armatures.new("The forbidden hymn")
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
rng = random.Random(95681)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 1.928))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.122, 0, 1.05))
    knee = V((s * 0.152, -0.051, 0.578))
    ankle = V((s * 0.207, 0.012 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.246, 0, 1.642))
    elbow = V((s * 0.361, -0.027, 1.311))
    wrist = V((-0.299, -0.389, 1.338)) if s < 0 else V((0.411, -0.344, 1.27))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.236 * s * X, chest + 0.413 * s * X - 0.813 * Z, "Root")
    joint(
        f"Stole.{s}",
        V((s * 0.167, -0.173, 1.654)),
        V((s * 0.206, -0.327, 0.661)),
        "Chest",
    )
    joint(
        f"Pipe.{s}", V((s * 0.236, 0.142, 1.433)), V((s * 0.294, 0.139, 2.081)), "Chest"
    )
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.087 * F
joint("Spine", rail, rail + 0.151 * Z, "Hand.-1")
joint("Cantor", bail, bail + 0.181 * Z, "Hand.1")
hinge = rail + 0.083 * Z + 0.008 * F
for s in sides:
    joint(f"Cover.{s}", hinge, hinge + 0.212 * s * X, "Spine")
for i in range(7):
    joint(f"Leaf.{i}", hinge, hinge + 0.17 * X, "Spine")
for s in sides:
    a = bail + 0.221 * Z + 0.048 * s * X
    joint(f"Fork.{s}", a, a + 0.293 * Z, "Cantor")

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


skin = finish("Chapel skin", (0.195, 0.107, 0.071), rough=0.823)
blush = finish("Winter cheek", (0.126, 0.047, 0.036), rough=0.852)
fold = finish("Kohl", (0.021, 0.009, 0.012), rough=0.81)
hair = finish("Eel black", (0.008, 0.008, 0.012), rough=0.417)
silver = finish("Pewter", (0.31, 0.329, 0.354), 0.713, 0.327)
ash = finish("Iron grey", (0.048, 0.045, 0.054), rough=0.571)
pearl = finish("Reflected water", (0.643, 0.701, 0.777), 0.17, 0.213)
brass = finish("Old gilt", (0.288, 0.177, 0.061), 0.734, 0.352)
tar = finish("Soaked binding", (0.017, 0.012, 0.016), 0.041, 0.469)
flax = finish("Vellum", (0.386, 0.329, 0.261), rough=0.818)
red = finish("Damson", (0.081, 0.014, 0.043), rough=0.892)
gilt = finish("Embroidery", (0.456, 0.318, 0.162), 0.332, 0.502)
charcoal = finish("Sluice iron", (0.027, 0.031, 0.048), 0.731, 0.304)
green = finish("Storm blue", (0.017, 0.029, 0.054), rough=0.82)
stone = finish("Amethyst", (0.109, 0.041, 0.137), 0.318, 0.248)
glow = finish("Hinge note", (0.186, 0.428, 0.591), 0.16, 0.469, 1.339)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.136,
    0.331,
    0.46,
    1,
)


def uv(x, y):
    return (x / 537, 1 - y / 812)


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


H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000553


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-270, 48, -111, 64),
    (-251, 104, -87, 108),
    (-209, 143, -48, 153),
    (-161, 164, -27, 176),
    (-119, 177, -8, 188),
    (-78, 196, -1, 203),
    (-31, 192, 3, 211),
    (0, 188, 8, 219),
    (61, 176, 19, 225),
    (114, 174, 24, 221),
    (166, 154, 29, 203),
    (221, 127, 31, 168),
    (264, 74, 36, 101),
    (283, 1, 38, 1),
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
    x = abs(x)
    f = -29 * g(x - 113, z + 65, 62, 51) + 9 * g(x - 117, z + 144, 46, 39)
    f += 18 * g(x - 86, z + 1, 53, 24) - 16 * g(x - 74, z - 41, 59, 24)
    f -= (
        14 * g(x, z - 12, 32, 63)
        + 24 * g(x, z + 42, 31, 57)
        + 34 * g(x, z + 76, 37, 32)
    )
    f -= 21 * g(x - 35, z + 91, 21, 22) + 14 * g(x, z + 103, 16, 19)
    f += 6 * g(x - (42 - (z + 89) * 0.494), z + 132, 8, 49)
    f -= 23 * g(x, z + 154, 71, 46) + 4 * g(x - 13, z + 127, 6, 18)
    f += 8 * g(x, z + 194, 41, 16) - 13 * g(x, z + 231, 58, 32)
    f += 4 * g(x - 83, z + 41 + 0.003 * (x - 84) ** 2, 45, 5) + 4 * g(
        x - 152, z - 16, 21, 4
    )
    f += 3 * g(x - 104, z + 143, 12, 36) + 3 * g(x - 168, z + 33, 19, 4)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(1872).normal(0.908, 0.049, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.509, 0.381, 0.313]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(128, 191)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Precentor", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Anka • Tarnish and freckle", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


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


grid(138, 146, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.084 * X, 0.087 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -7 + 14 * u + f * (-11 + 23 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Cloud grey " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Anka iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.49) * 82
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 8.02
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.375 + tint, 0.406 + tint, 0.437 + tint)
                        if r <= 16
                        else (0.483, 0.426, 0.377)
                    )
                )
            )
            pixel[row, col, :3] = (
                np.array(value) * (0.67 + 0.33 * sin(pi * u)) * (1 - 0.44 * v**4)
            )
    eye_image.pixels.foreach_set(pixel.ravel())
    eye_image.pack()
    node = layer.nodes.new("ShaderNodeTexImage")
    node.image = eye_image
    layer.links.new(
        node.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"]
    )
    grid(15, 44, lambda u, v: (aperture(u, v), H, (u, v)), colour)
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00131, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0013 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00095 if k else 0.00043,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 30 + 24 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00158 * (1.11 - t),
            H,
            rng.choice([hair, hair, fold]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.0012 * sin(pi * t),
        H,
        fold,
        25,
        5,
    )
    for i in [0, 1]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.00037 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 34, -96, 4.8), 0.0058 * X, 0.0021 * F, 0.0023 * Z, fold, H)
    ear = pt(s * 178, -22, -61)
    oval(ear, 0.017 * X, 0.019 * Y, 0.032 * Z, skin, H)
    ring(ear + s * 0.012 * X, Y * 0.014 + 0.006 * Z, Z * 0.029, 0.0037, H, skin)
    oval(ear + 0.014 * s * X + 0.004 * F, 0.005 * X, 0.011 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 152 * (u - 0.5)
    z = (
        -158
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((16 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (5.8 + 3.9 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Wild rose", (0.13, 0.067, 0.043), rough=0.749)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.466, 0.338, 0.279]) + grad * np.array(
    [-0.042, -0.111, -0.053]
)
gradient.pixels.foreach_set(rgba.ravel())
gradient.pack()
liptex.image = gradient
t.links.new(liptex.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
for k in [0, 1]:
    grid(42, 12, lambda u, v: (mouth(u, v, k), H, (u, v)), lip)
grid(
    36,
    4,
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0008 * F, H, (u, v)),
    fold,
)
# Repeated Gothic arches with silver threads for the receding waters.
panel = mesh.front = finish("Midnight brocade", (0.036, 0.021, 0.071), rough=0.783)
panel.use_nodes = True
layer = panel.node_tree
layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.771
layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.171
u, v = np.meshgrid(np.arange(672) / 672, np.arange(864) / 864)
x = abs((u * 12) % 1 - 0.5)
y = (v * 6) % 1
arch = np.sqrt((x + 0.104) ** 2 + np.maximum(0, y - 0.382) ** 2)
base = np.array([0.221, 0.089, 0.153]) * (0.951 + 0.092 * np.cos(82 * u))[:, :, None]
base = np.where((abs(arch - 0.496) < 0.017)[:, :, None], [0.426, 0.321, 0.286], base)
base = np.where((abs(arch - 0.433) < 0.013)[:, :, None], [0.332, 0.239, 0.227], base)
base = np.where((x + abs(y - 0.526) < 0.118)[:, :, None], [0.391, 0.212, 0.271], base)
base = np.where(
    (abs(y - 0.144 - 0.054 * np.cos(u * 24 * pi)) < 0.021)[:, :, None],
    [0.461, 0.372, 0.293],
    base,
)
base = np.where((u < 0.174)[:, :, None], [0.133, 0.111, 0.124], base)
grain = (
    np.random.default_rng(407).normal(1, 0.069, u.shape)
    + 0.031 * np.cos(1149 * v)
    + 0.038 * np.sin(1447 * u)
)
pixels = np.ones((*u.shape, 4), np.float32)
pixels[:, :, :3] = base * grain[:, :, None]
image = bpy.data.images.new("The lowest gate", width=672, height=864)
image.pixels.foreach_set(pixels.ravel())
image.pack()
mapnode = layer.nodes.new("ShaderNodeTexImage")
mapnode.image = image
layer.links.new(mapnode.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"])


# A tight centre part, with two coils drawn into a high roll.
def crown(t, a):
    b = 0.52 * cos(a) + 0.133 - 0.061 * cos(6 * a)
    b += t * (pi / 2 - b)
    return head + V(
        (
            0.116 * sin(a) * cos(b),
            0.012 - 0.151 * cos(a) * cos(b),
            0.004 + 0.172 * sin(b),
        )
    )


grid(33, 74, lambda t, v: (crown(t, tau * v), H, (v, t)), hair)
for s in sides:
    for i in range(51):
        a = s * pi * i / 51

        def lock(t):
            return crown(t, a + s * 0.711 * t + 0.011 * sin(16 * t))

        tube(lock, lambda t: 0.0056 - 0.003 * t, H, hair, 17, 5)
        tube(
            lambda t: lock(t) + 0.004 * (lock(t) - head).normalized(),
            0.00107,
            H,
            ash,
            21,
            4,
        )
    for i in range(3):

        def twist(t):
            a = t * pi * 11 + i * tau / 3
            c = s * (0.47 + 2.53 * t)
            return crown(0.046 + 0.182 * t, c) + 0.012 * V(
                (s * sin(a), cos(a), sin(a + 0.9))
            )

        tube(twist, 0.009, H, hair if i else ash, 82, 6)
oval(head + V((0, 0.109, 0.118)), 0.108 * X, 0.089 * Y, 0.101 * Z, hair, H, 31, 24)
for j in range(13):
    ring(
        head + V((0, 0.123, 0.074 + 0.009 * j)),
        (0.102 - 0.00062 * (j - 6) ** 2) * X,
        0.074 * Y,
        0.009,
        H,
        ash if j % 5 == 0 else hair,
        32,
    )


# The embroidered chin strap sits in front of each ear and passes
# beneath the jaw. Each lozenge is worked in four crossed stitches.
def strap(t, v):
    a = (t - 0.5) * pi
    return head + V(
        (
            0.119 * sin(a),
            -0.047 - 0.073 * cos(a) ** 2 + 0.032 * (v - 0.5),
            0.006 - 0.178 * cos(a) + 0.021 * (v - 0.5),
        )
    )


grid(68, 8, lambda t, v: (strap(t, v), H, (v, t)), red)
for v in [0, 1]:
    tube(lambda t: strap(t, v), 0.0027, H, gilt, 76)
for j in range(26):
    for k in [-1, 1]:
        tube(
            lambda t: strap((j + 0.077 + 0.846 * t) / 26, 0.5 + k * 0.411 * cos(pi * t))
            - 0.001 * Z
            + 0.001 * F,
            0.0019,
            H,
            flax if j % 2 else gilt,
            7,
            4,
        )
for s in sides:
    c = head + V((s * 0.119, -0.04, 0.013))
    oval(c, 0.012 * X, 0.033 * Y, 0.034 * Z, charcoal, H, 16, 12)
    ring(c + s * 0.009 * X, 0.027 * Y, 0.029 * Z, 0.004, H, silver)
    oval(c + s * 0.013 * X, 0.009 * X, 0.016 * Y, 0.019 * Z, stone, H)
    arc(
        [
            c + 0.018 * Z,
            head + V((s * 0.121, -0.009, 0.092)),
            head + V((s * 0.081, 0.014, 0.177)),
            head + V((s * 0.03, 0.066, 0.203)),
        ],
        0.007,
        H,
        silver,
        26,
        7,
    )
    for i in range(5):
        a = (i - 2) * 0.011

        def strand(t):
            return head + V(
                (
                    s * (0.104 + 0.005 * sin(14 * t + i)),
                    a - 0.068 - 0.018 * cos(7 * t),
                    0.069 - (0.147 + 0.011 * i) * t,
                )
            )

        tube(strand, lambda t: 0.0031 - 0.0026 * t, H, hair, 21)
    tube(
        lambda t: facepos(s * (36 + 101 * t), -4 + 16 * t + 12 * sin(t * pi), 5),
        lambda t: 0.0014 * sin(pi * t) + 0.00051,
        H,
        hair,
        25,
    )

for j in range(2):

    def arch(t):
        a = (t - 0.5) * pi
        return head + V(
            (0.119 * sin(a), 0.016 + 0.046 * j, (0.189 + 0.011 * j) * cos(a) + 0.017)
        )

    tube(arch, 0.005, H, silver, 39)
    stitch(arch, H, gilt, 53, 0.0055)
p = head + 0.202 * Z + 0.036 * Y
oval(p, 0.016 * X, 0.049 * Y, 0.014 * Z, silver, H)
oval(p + 0.016 * Z, 0.011 * X, 0.02 * Y, 0.011 * Z, stone, H)


def habit(t, a):
    x, y, z = profile(
        [
            (0.251, 0.207, 1.064),
            (0.209, 0.172, 1.206),
            (0.189, 0.157, 1.301),
            (0.199, 0.161, 1.397),
            (0.241, 0.189, 1.522),
            (0.252, 0.151, 1.615),
            (0.214, 0.139, 1.669),
            (0.094, 0.093, 1.748),
        ],
        t,
    )
    d = 0.0043 * cos(26 * a + 9 * t) + 0.004 * sin(19 * a - 6 * t)
    return V(((x + d) * sin(a), -(y + d) * cos(a) - 0.013, z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.074) / 0.234))


grid(
    41,
    96,
    lambda t, v: (habit(t, v * tau), jt(t), (0.196 + 0.802 * v, 0.663 * t)),
    panel,
)
for i in range(5):
    tube(
        lambda t: habit(0.928 + i * 0.017, tau * t),
        0.019,
        torso,
        green if i % 2 else charcoal,
        73,
    )
for j in range(11):
    t = 0.206 + j * 0.056
    bead(habit(t, 0), 0.01, jt(t), silver)
# Organ pipes from the chapel hang on an articulated cradle of dark iron.
for s in sides:
    w = group(f"Pipe.{s}")
    for j in range(5):
        p = V((s * (0.136 + 0.054 * j), 0.168 + 0.028 * cos(j), 1.328 + 0.059 * j))
        q = p + V((s * (0.049 + 0.023 * j), 0.038, 0.832 - 0.125 * j))
        d = (q - p).normalized()
        e = d.cross(Y).normalized()
        f = d.cross(e).normalized()

        def flute(t, v):
            a = tau * v
            h, r = profile(
                [
                    (0, 0.025),
                    (0.086, 0.029),
                    (0.772, 0.024),
                    (0.911, 0.028),
                    (0.973, 0.041),
                    (1, 0.039),
                    (0.993, 0.029),
                    (0.831, 0.017),
                ],
                t,
            )
            return p.lerp(q, h) + r * (cos(a) * e + sin(a) * f)

        grid(28, 22, lambda t, v: (flute(t, v), w, (t, v)), charcoal)
        for t in [0.136, 0.396, 0.564, 0.713]:
            tube(
                lambda v: flute(t, v), 0.004, w, brass if t != 0.713 else silver, 24, 6
            )
        oval(q - 0.043 * d, 0.022 * e, 0.022 * f, 0.004 * d, tar, w)
        ring(q, 0.034 * e, 0.034 * f, 0.0037, w, silver, 27)
        ring(q - 0.017 * d, 0.037 * e, 0.037 * f, 0.0032, w, brass, 28)
        oval(q - 0.087 * d + 0.025 * F, 0.011 * X, 0.004 * Y, 0.024 * Z, tar, w)
        for i in range(3):
            bead(q + 0.026 * Y - 0.031 * d * (i + 5), 0.006, w, brass)
    for i in range(2):
        arc(
            [
                V(
                    (
                        s * (0.139 + 0.061 * j),
                        0.171 + 0.032 * cos(j),
                        1.399 + 0.158 * i + 0.051 * j,
                    )
                )
                for j in range(5)
            ],
            0.016,
            w,
            brass,
            19,
        )
    arc(
        [
            V((0, 0.183, 1.43)),
            V((0.119 * s, 0.212, 1.421)),
            V((0.343 * s, 0.229, 1.653)),
        ],
        0.027,
        torso,
        charcoal,
    )


def cape(t, v):
    a = v * tau
    r = 0.384 - 0.266 * t + 0.008 * sin(16 * a + 4 * t)
    return V(
        (
            r * sin(a),
            -(r - 0.126 * (1 - t)) * cos(a) - 0.013,
            1.473
            + 0.233 * t
            + 0.066 * cos(a)
            - 0.061 * cos(2 * a)
            + 0.042 * t * cos(2 * a),
        )
    )


grid(23, 86, lambda t, v: (cape(t, v), torso, (t, v)), green)
for t in [0, 0.087, 0.111, 0.913]:
    tube(lambda v: cape(t, v), 0.006, torso, brass if t else charcoal, 97)
stitch(lambda v: cape(0.039, v), torso, gilt, 128)
for j in range(19):
    v = 0.211 * (j - 9) / 9
    a = cape(0.09, v)
    b = cape(0.711, v)
    tube(lambda t: cape(0.09 + 0.621 * t, v), 0.0039, torso, brass, 13)
    bead(a, 0.009, torso, silver)
pin = V((0, -0.265, 1.493))
oval(pin, 0.046 * X, 0.019 * Y, 0.052 * Z, brass, torso)
ring(pin + 0.014 * F, 0.038 * X, 0.041 * Z, 0.004, torso, charcoal)
for i in range(-2, 3):
    x = i * 0.011
    arc(
        [
            pin + 0.023 * F + x * X - 0.014 * Z,
            pin + 0.023 * F + x * X + (0.029 - 0.008 * abs(i)) * Z,
        ],
        0.002,
        torso,
        tar,
    )
arc(
    [
        pin + 0.023 * F + x * X + (0.01 * sin(107 * x) - 0.014) * Z
        for x in [-0.028, -0.014, 0, 0.014, 0.028]
    ],
    0.0027,
    torso,
    flax,
)


# Broad, weighted choir skirt. The damson outer layer parts over the
# embroidered inner dress. Both stoles can lag behind the chest.
def swt(t, v):
    q = ease(t * 1.349)
    f = ease((0.531 - abs(v)) / 0.306)
    e = ease((1 - abs(v)) / 0.19)
    return (
        ("Root", 1 - q * e),
        ("Hem", q * f * e),
        (f"Flap.{1 if v>=0 else -1}", q * (1 - f) * e),
    )


for layer in [0, 1, 2]:

    def robe(t, v):
        a = v * pi if layer != 2 else v * 2.56 + pi
        r = (
            0.222
            + 0.205 * t**0.812
            + 0.036 * sin(pi * t)
            + 0.017 * layer
            + 0.016 * t * cos(26 * a - 4 * t)
        )
        return V(
            (
                sin(a) * r,
                -cos(a) * (r - 0.029) + 0.031 * t,
                1.207 - 1.002 * t + 0.044 * t * layer + 0.019 * sin(9 * a) * t**4,
            )
        )

    def rw(t, v):
        return swt(t, v if layer != 2 else v * 0.815 - (1 if v > 0 else -1))

    grid(
        48,
        112,
        lambda t, v: (robe(t, 2 * v - 1), rw(t, 2 * v - 1), (0.206 + 0.788 * v, t)),
        [tar, panel, green][layer],
        True,
    )
    for t in [0.919, 0.953, 1]:
        tube(
            lambda v: robe(t, v * 2 - 1),
            0.005,
            lambda v: rw(t, v * 2 - 1),
            gilt if t != 1 else silver,
            147,
        )
    stitch(
        lambda v: robe(0.977, v * 2 - 1),
        lambda v: rw(0.977, v * 2 - 1),
        flax,
        146,
        0.0019,
    )
    if layer == 2:
        for s in sides:
            tube(lambda t: robe(t, s), 0.012, lambda t: rw(t, s), brass, 51)
        for j in range(33):
            v = j / 16 - 1
            tube(
                lambda t: robe(0.858 + 0.061 * t, v + 0.014 * sin(pi * t)),
                0.003,
                lambda t: rw(0.897, v),
                gilt,
                14,
            )


def girdle(a):
    return V((0.257 * sin(a), -0.243 * cos(a), 1.192 + 0.027 * cos(a * 2 + 0.021)))


for i in range(4):
    tube(
        lambda v: girdle(v * tau) - 0.016 * i * Z,
        0.018,
        waist,
        tar if i % 3 else brass,
        76,
    )
for s in sides:
    w = group(f"Stole.{s}")
    clasp = cape(0.192, s * 0.064) + 0.019 * F

    def stole(t, v):
        p = path(
            [
                clasp,
                clasp - 0.083 * Z + 0.026 * F,
                V((s * 0.114, -0.286, 1.188)),
                V((s * 0.161, -0.369, 0.842)),
                V((s * 0.171, -0.446, 0.544)),
            ],
            t,
        )
        return p + 0.081 * (v - 0.5) * X + 0.006 * cos(7 * v + 6 * t) * F

    def ow(t):
        return mix("Chest", f"Stole.{s}", ease(t * 2))

    grid(47, 17, lambda t, v: (stole(t, v), ow(t), (0.402 + 0.193 * v, t)), panel, True)
    oval(clasp, 0.052 * X, 0.011 * Y, 0.029 * Z, brass, torso, 23, 12)
    oval(clasp + 0.012 * F, 0.031 * X, 0.005 * Y, 0.016 * Z, stone, torso)
    for v in [0, 1]:
        tube(lambda t: stole(t, v), 0.004, ow, gilt, 48)
        stitch(lambda t: stole(t, 0.05 + 0.9 * v), ow, flax, 76)
    for i in range(9):
        p = stole(1, i / 8)
        arc([p, p - 0.058 * Z], 0.0036, w, gilt)
        bead(p - 0.058 * Z, 0.006, w, silver)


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
            + 0.0038 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0025 * sin(15 * pi * v + 3 * u)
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
        [0.096, 0.093, 0.084, 0.077, 0.061, 0.067, 0.057, 0.051, 0.046],
        lambda u, v: uv(64 + 21 * sin(tau * v), 621 + 186 * u),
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
                0.084 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(64 + 18 * sin(tau * v), 784 - u * 67)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (64, 754))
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
        [0.092, 0.098, 0.112, 0.114, 0.113, 0.105, 0.102, 0.116, 0.091],
        lambda u, v: uv(
            227 + 96 * v,
            356 + 288 * u,
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (239, 319))
    for i in [0.224, 0.251, 0.676, 0.739, 0.871, 0.94, 0.964]:
        tube(
            lambda t: sleeve(i + 0.004 * sin(13 * t), t),
            0.009 if i < 0.96 else 0.014,
            sw(i),
            brass if i in [0.224, 0.739, 0.94] else charcoal,
            39,
            6,
        )
    for i in range(14):
        v = i / 14
        tube(
            lambda t: sleeve(0.76 + 0.085 * t, v + 0.04 * sin(pi * t)),
            0.003,
            sw(0.813),
            gilt,
            14,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.055 * X, 0.049 * Y, 0.048 * Z, skin, w, 18, 12)
    ring(h - 0.017 * F, 0.058 * X, 0.058 * Z, 0.008, group(lower), red)
    c = rail if s < 0 else bail
    lateral = Z
    back = X * s
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.036 * back,
            q + 0.038 * F + 0.017 * back,
            q + 0.032 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
        arc(pts, lambda t: 0.0145 - 0.004 * t, w, skin, 15, 9)
        oval(pts[2] + 0.009 * F, 0.007 * lateral, 0.003 * F, 0.008 * back, blush, w)
        arc(
            [
                pts[2] - 0.009 * lateral + 0.012 * F,
                pts[2] + 0.009 * lateral + 0.012 * F,
            ],
            0.0009,
            w,
            blush,
        )
    arc(
        [
            c - 0.061 * F + 0.031 * lateral,
            c - 0.039 * F + 0.057 * lateral,
            c + 0.014 * F + 0.053 * lateral + 0.022 * back,
        ],
        0.016,
        w,
        skin,
    )

# The hymn book opens along a gilded iron hinge. The leaves are
# independently turned and the missing stave has been inked over.
w = group("Spine")
arc([rail - 0.077 * Z, rail + 0.079 * Z], 0.022, w, tar, 12, 9)
arc([hinge - 0.139 * F, hinge + 0.139 * F], 0.017, w, brass, 13, 10)
for s in sides:
    ring(hinge + s * 0.119 * F, 0.021 * X, 0.021 * Z, 0.004, w, silver)
# A single note survives on the front of the hinge.
p = hinge + 0.142 * F
oval(p, 0.011 * X, 0.004 * F, 0.009 * Z, glow, w)
arc(
    [p + 0.009 * X, p + 0.009 * X + 0.031 * Z, p + 0.021 * X + 0.025 * Z],
    0.002,
    w,
    glow,
)
for s in sides:
    w = group(f"Cover.{s}")

    def cover(t, v):
        return hinge + t * 0.199 * s * X + (v - 0.5) * 0.276 * F - 0.005 * t * Z

    grid(8, 8, lambda t, v: (cover(t, v), w, (t, v)), tar, s < 0)
    for v in [0, 0.057, 0.941, 1]:
        tube(lambda t: cover(t, v), 0.003, w, brass, 17)
    tube(lambda v: cover(1, v), 0.005, w, brass, 21)
for i in range(7):
    w = group(f"Leaf.{i}")

    def leaf(t, v):
        return (
            hinge
            + t * 0.185 * X
            + 0.246 * (v - 0.5) * F
            + Z * (0.011 * t + 0.013 * sin(t * pi) + 0.004 * sin(7 * v) * t)
        )

    grid(17, 14, lambda t, v: (leaf(t, v), w, (t, v)), flax)
    if i in [0, 6]:
        for j in range(11):
            v = 0.136 + j * 0.071
            tube(lambda t: leaf(t * 0.72 + 0.166, v) + 0.001 * Z, 0.001, w, tar, 13, 4)
            for k in range(3):
                bead(leaf(rand(0.173, 0.839), v) + 0.002 * Z, 0.003, w, tar)
        tube(
            lambda t: leaf(0.127 + 0.751 * t, 0.414 + 0.013 * sin(16 * t)) + 0.003 * Z,
            0.004,
            w,
            red,
            15,
        )
# The choir director's two prongs resonate in opposition.
w = group("Cantor")
arc([bail - 0.217 * Z, bail + 0.24 * Z], 0.021, w, charcoal, 21, 11)
for i in [-0.192, -0.162, -0.111, -0.076, 0.077, 0.126, 0.171, 0.213]:
    ring(bail + i * Z, 0.024 * X, 0.024 * Y, 0.005, w, silver if i < 0 else brass)
oval(bail - 0.223 * Z, 0.032 * X, 0.032 * Y, 0.039 * Z, stone, w)
arc(
    [bail - 0.056 * X + 0.224 * Z, bail + 0.201 * Z, bail + 0.056 * X + 0.224 * Z],
    0.021,
    w,
    brass,
    17,
    8,
)
for s in sides:
    w = group(f"Fork.{s}")
    a = bail + 0.221 * Z + 0.048 * s * X
    arc(
        [a, a + 0.053 * Z + 0.013 * s * X, a + 0.281 * Z + 0.013 * s * X],
        0.012,
        w,
        silver,
        23,
        9,
    )
    for j in [0, 0.189, 0.251, 0.277]:
        ring(a + 0.013 * s * X + j * Z, 0.017 * X, 0.017 * Y, 0.005, w, brass)
    oval(
        a + 0.237 * Z + 0.013 * s * X,
        0.016 * X,
        0.016 * Y,
        0.068 * Z,
        charcoal,
        w,
        13,
        8,
    )
    bead(a + 0.311 * Z + 0.013 * s * X, 0.012, w, glow)
mesh.finish("Voice of the lowest gate")
counts = dict(Idle=118, Move=48, Attack=102, Hit=26, Victory=122, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 102, b / 102, c / 102, d / 102)

    step = float(name == "Move")
    draw = cue(1, 22, 27, 43)
    sing = cue(11, 29, 54, 82)
    strike = cue(31, 49, 50, 68)
    returnbeat = cue(47, 63, 67, 93)
    hit = beat("Hit", 0, 0.262, 0.292, 0.734)
    gasp = beat("Hit", 0.264, 0.541, 0.617, 0.947)
    hymn = beat("Victory", 0.027, 0.358, 0.71, 0.932)
    call = beat("Victory", 0.218, 0.456, 0.549, 0.79)
    nod = beat("Victory", 0.691, 0.806, 0.839, 0.966)
    kneel = beat("Yield", 0.051, 0.846)
    bow = beat("Yield", 0.296, 0.929)
    breath = sin(p)
    glance = beat("Idle", 0.149, 0.379, 0.557, 0.837)
    offset = V(
        (
            0.013 * breath
            + 0.038 * step * sin(p)
            - 0.061 * draw
            + 0.067 * strike
            - 0.057 * hit,
            -0.008 * breath
            + 0.081 * draw
            - 0.197 * strike
            + 0.058 * hit
            - 0.033 * gasp
            - 0.044 * bow,
            -0.028
            - 0.011 * breath
            - 0.036 * step
            - 0.017 * step * cos(2 * p)
            - 0.089 * draw
            - 0.096 * strike
            - 0.067 * hit
            - 0.039 * gasp
            - 0.146 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.171 * cos(phase) * F + 0.088 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.183 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.031
                    + 0.023 * sin(2 * p + s)
                    + step * (0.089 + 0.037 * cos(phase))
                    + 0.182 * draw
                    + 0.116 * strike
                    + 0.172 * kneel
                    + 0.097 * hit
                ),
            )
            @ Q(
                X,
                0.027
                + 0.023 * cos(p + s)
                + 0.044 * step
                + 0.157 * strike
                - 0.031 * draw,
            ),
            0.052 * kneel * Z + s * X * (0.064 * draw + 0.074 * hit + 0.042 * step),
        )
    key(
        "Hem",
        Q(X, -0.052 - 0.181 * step - 0.177 * draw - 0.158 * hit - 0.289 * kneel),
        0.078 * kneel * Z + 0.043 * (draw + hit + step) * F,
    )
    turn = Q(
        Z,
        0.035 * breath
        + 0.121 * step * sin(p)
        + 0.319 * draw
        - 0.329 * strike
        + 0.224 * hit
        - 0.162 * gasp
        - 0.101 * glance,
    ) @ Q(
        X,
        0.029 * breath
        + 0.083 * step
        - 0.133 * draw
        + 0.283 * strike
        - 0.191 * hit
        + 0.197 * gasp
        + 0.323 * kneel
        - 0.077 * hymn,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.07
            - 0.079 * breath
            - 0.276 * draw
            + 0.214 * strike
            - 0.336 * glance
            + 0.156 * hit
            - 0.288 * nod,
        )
        @ Q(
            X,
            -0.017
            + 0.039 * cos(p * 2)
            + 0.29 * glance
            - 0.163 * draw
            - 0.196 * strike
            + 0.208 * returnbeat
            + 0.169 * gasp
            + 0.156 * hymn
            - 0.342 * call
            + 0.332 * nod
            + 0.481 * bow,
        )
        @ Q(Y, 0.031 * sin(p) + 0.141 * glance - 0.104 * draw + 0.183 * gasp),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Stole.{s}",
            Q(
                X,
                -0.053
                + 0.016 * cos(p + s)
                - 0.117 * step
                - 0.24 * draw
                - 0.198 * hit
                - 0.102 * bow,
            )
            @ Q(Y, -s * (0.037 + 0.024 * breath + 0.024 * draw + 0.057 * hit)),
        )
        key(
            f"Pipe.{s}",
            Q(
                Y,
                s
                * (
                    0.039
                    + 0.021 * sin(p + s)
                    + 0.156 * sing
                    + 0.042 * hit
                    + 0.159 * call
                ),
            )
            @ Q(X, 0.012 * cos(p) + 0.106 * strike + 0.128 * hymn),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.013 * breath
                    + 0.129 * draw
                    - 0.211 * strike
                    - 0.154 * returnbeat
                    - 0.076 * hit
                    + 0.117 * hymn
                    - 0.029 * bow,
                    -0.047 * step * cos(p)
                    - 0.073 * draw
                    + 0.092 * strike
                    - 0.067 * hymn
                    - 0.124 * bow,
                    0.013 * breath
                    + 0.059 * step
                    + 0.147 * draw
                    + 0.067 * sing
                    - 0.194 * strike
                    + 0.081 * hit
                    + 0.132 * hymn
                    + 0.069 * call
                    - 0.261 * bow,
                )
            )
            rotation = (
                Q(
                    Z,
                    -0.159
                    + 0.13 * glance
                    - 0.229 * draw
                    + 0.441 * strike
                    - 0.216 * hit,
                )
                @ Q(
                    X,
                    -0.221
                    + 0.062 * cos(p)
                    - 0.169 * draw
                    + 0.381 * strike
                    + 0.293 * bow,
                )
                @ Q(Y, 0.049 * breath - 0.098 * draw + 0.147 * strike + 0.109 * hymn)
            )
        else:
            move = V(
                (
                    0.022 * breath
                    + 0.127 * draw
                    + 0.123 * sing
                    - 0.557 * strike
                    - 0.138 * returnbeat
                    + 0.073 * hit
                    + 0.133 * call,
                    0.094 * step * cos(p)
                    + 0.128 * draw
                    - 0.487 * strike
                    - 0.187 * returnbeat
                    - 0.103 * hymn
                    - 0.129 * bow,
                    0.019 * breath
                    + 0.052 * step
                    + 0.248 * draw
                    + 0.25 * sing
                    - 0.161 * strike
                    - 0.227 * returnbeat
                    + 0.134 * hit
                    + 0.289 * hymn
                    + 0.324 * call
                    - 0.284 * bow,
                )
            )
            rotation = (
                Q(Z, 0.129 - 0.363 * strike - 0.219 * returnbeat)
                @ Q(
                    Y,
                    0.057 * breath
                    + 0.274 * draw
                    + 0.212 * sing
                    - 0.314 * strike
                    + 0.156 * call
                    + 0.223 * hit,
                )
                @ Q(
                    X,
                    0.146
                    + 0.059 * breath
                    - 0.621 * draw
                    + 1.258 * strike
                    + 0.239 * returnbeat
                    - 0.237 * call
                    + 0.539 * bow,
                )
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.607 + Y * 0.186 - Z * 0.768
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Spine")
    key("Cantor")
    openangle = (
        0.336
        + 0.051 * breath
        + 0.129 * step
        - 0.137 * glance
        - 0.191 * sing
        + 0.477 * returnbeat
        + 0.567 * hit
        - 0.218 * hymn
        + 0.978 * bow
    )
    for s in sides:
        key(f"Cover.{s}", Q(Y, -s * openangle))
        vibrate = (
            0.038 * sin(7 * p + s)
            + 0.136 * sing
            + 0.129 * call
            + 0.086 * hit
            + 0.254 * cos(12 * p) * strike
        )
        key(f"Fork.{s}", Q(Y, s * vibrate))
    for j in range(7):
        flip = cue(7 + j * 3, 26 + j * 3, 44 + j * 0.5, 62 + j * 3)
        spread = 0.092 * j + 0.326 * (j > 2) + 0.058
        fraction = (
            spread
            + 0.095 * flip * sin(pi * spread)
            + 0.041 * sin(p * 3 + j) * min(1, spread * 4)
            + 0.113 * hymn * sin(pi * spread)
        )
        angle = -openangle - (pi - 2 * openangle) * fraction
        key(f"Leaf.{j}", Q(Y, angle))


bake(rig, tuple(counts.values()), pose)
