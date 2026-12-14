"""Vexen Orris • Choir of one. Blender 4.3 -- model.glb."""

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
    "Vexen Orris", bpy.data.armatures.new("All seven voices")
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
rng = random.Random(71843)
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
    shoulder = V((s * 0.261, 0, 1.656))
    elbow = V((s * 0.379, -0.021, 1.314))
    wrist = V((s * 0.447, -0.218, 1.082))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.247 * s * X, chest + 0.376 * s * X - 0.818 * Z, "Root")
    base = chest + 0.242 * s * X + 0.37 * Z + 0.113 * Y
    joint(f"Wire.{s}", base, base + 0.24 * s * X - 0.674 * Z, "Chest")
bail = arms[1][2] + 0.087 * F
joint("Resonator", bail, bail + 0.244 * Z, "Hand.1")
for j in range(4):
    origin = arms[-1][2] + 0.074 * F + (j - 1.5) * 0.027 * Z
    joint(f"Finger.{j}", origin, origin + 0.099 * F, "Hand.-1")
for j in range(7):
    a = (j - 3) * 0.371
    centre = V((0.338 * sin(a), -0.258 + 0.023 * sin(a) ** 2, 1.755 - 0.232 * cos(a)))
    joint(f"Lip.{j}", centre, centre - 0.071 * Z, "Chest")
    joint(f"Jaw.{j}", centre, centre - 0.054 * Z, f"Lip.{j}")
for j in range(7):
    x = bail + (j - 3) * 0.041 * X + 0.214 * Z
    joint(f"Tine.{j}", x, x + 0.331 * Z, "Resonator")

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


skin = finish("Spent breath", (0.237, 0.183, 0.216), rough=0.568)
blush = finish("Bruise", (0.132, 0.048, 0.072), rough=0.901)
fold = finish("Seam", (0.011, 0.003, 0.008), rough=0.716)
hair = finish("Drowned ink", (0.013, 0.009, 0.017), 0.172, 0.338)
silver = finish("Knife silver", (0.408, 0.478, 0.589), 0.83, 0.241)
ash = finish("Salt wrinkle", (0.081, 0.072, 0.089), rough=0.581)
pearl = finish("Tooth", (0.78, 0.697, 0.657), 0.063, 0.275)
brass = finish("Mirror salt", (0.425, 0.329, 0.473), 0.784, 0.213)
tar = finish("Oil", (0.009, 0.007, 0.014), 0.197, 0.369)
gilt = finish("Nacre", (0.502, 0.287, 0.369), 0.729, 0.287)
red = finish("Strangled voice", (0.237, 0.012, 0.058), 0.227, 0.287)
green = finish("Vigil silk", (0.017, 0.009, 0.041), rough=0.77)
charcoal = finish("Jet", (0.027, 0.023, 0.046), 0.784, 0.281)
cyan = finish("Dead air", (0.007, 0.509, 0.726), 0.259, 0.204, 1.81)
pink = finish("Last note", (0.866, 0.011, 0.192), 0.116, 0.271, 1.223)
enamel = finish("Fuchsia lacquer", (0.36, 0.017, 0.134), 0.388, 0.241)
glass = finish("Glass jaw", (0.186, 0.547, 0.629), 0.434, 0.116)
glass.use_nodes = True
glass.surface_render_method = "BLENDED"
bs = glass.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = (0.127, 0.476, 0.579, 1)
bs.inputs["Metallic"].default_value = 0.287
bs.inputs["Roughness"].default_value = 0.123
bs.inputs["Alpha"].default_value = 0.59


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
mm = 0.000581


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-270, 48, -111, 64),
    (-251, 118, -87, 108),
    (-209, 166, -48, 153),
    (-161, 184, -27, 176),
    (-119, 179, -8, 188),
    (-78, 196, -1, 203),
    (-31, 192, 3, 211),
    (0, 183, 8, 219),
    (61, 191, 19, 225),
    (114, 189, 24, 221),
    (166, 168, 29, 203),
    (221, 135, 31, 168),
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
    f = -29 * g(x - 113, z + 65, 62, 51) + 28 * g(x - 117, z + 144, 46, 39)
    f += 29 * g(x - 86, z + 1, 53, 24) - 31 * g(x - 74, z - 41, 59, 24)
    f -= (
        29 * g(x, z - 12, 32, 63)
        + 24 * g(x, z + 42, 31, 57)
        + 52 * g(x, z + 81, 34, 33)
    )
    f -= 21 * g(x - 35, z + 91, 21, 22) + 14 * g(x, z + 103, 16, 19)
    f += 12 * g(x - (42 - (z + 89) * 0.494), z + 132, 8, 49)
    f -= 23 * g(x, z + 154, 71, 46) + 4 * g(x - 13, z + 127, 6, 18)
    f += 8 * g(x, z + 194, 41, 16) - 23 * g(x, z + 231, 58, 32)
    f += 4 * g(x - 83, z + 41 + 0.003 * (x - 84) ** 2, 45, 5) + 4 * g(
        x - 152, z - 16, 21, 4
    )
    f += 3 * g(x - 104, z + 143, 12, 36) + 3 * g(x - 168, z + 33, 19, 4)
    f += 6 * g(x - 14, z - 52, 4, 34) + 5 * g(x - 91, z + 101, 9, 27)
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


tone = np.random.default_rng(3771).normal(0.908, 0.049, (D, W))
tone += 0.157 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.517 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.479, 0.438, 0.506]
pix[:, :, 0] += 0.027 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.061 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(128, 191)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Thief of voices", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Vexen • Bruised vellum", width=W, height=D)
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
oval(head - 0.207 * Z, 0.101 * X, 0.099 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -9 + 15 * u + f * (-13 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Silent neon " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Vexen iris " + str(s), width=192, height=64)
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
                (0.009, 0.005, 0.008)
                if r < 8.02
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.187 + tint, 0.938 + tint, 0.979 + tint)
                        if r <= 16
                        else (0.171, 0.099, 0.137)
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
    layer.links.new(
        node.outputs[0], layer.nodes["Principled BSDF"].inputs["Emission Color"]
    )
    layer.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.711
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
        z = 23 + 36 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
rgba[:, :, :3] = np.array([0.282, 0.187, 0.244]) + grad * np.array(
    [-0.172, -0.129, -0.137]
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
# Embroidered wave crests on black chasuble.
panel = mesh.front = finish("Seven dirges", (0.036, 0.021, 0.071), rough=0.783)
panel.use_nodes = True
layer = panel.node_tree
layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.771
layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.171
u, v = np.meshgrid(np.arange(672) / 672, np.arange(864) / 864)
x = abs((u * 14) % 1 - 0.5)
y = (v * 9) % 1
arch = np.sqrt((x + 0.104) ** 2 + np.maximum(0, y - 0.382) ** 2)
base = np.array([0.077, 0.049, 0.13]) * (0.951 + 0.092 * np.cos(82 * u))[:, :, None]
base = np.where((abs(arch - 0.496) < 0.017)[:, :, None], [0.198, 0.116, 0.344], base)
base = np.where((abs(arch - 0.433) < 0.013)[:, :, None], [0.365, 0.089, 0.223], base)
base = np.where((x + abs(y - 0.526) < 0.118)[:, :, None], [0.247, 0.105, 0.312], base)
base = np.where(
    (abs(y - 0.144 - 0.054 * np.cos(u * 24 * pi)) < 0.021)[:, :, None],
    [0.119, 0.328, 0.378],
    base,
)
base = np.where((u < 0.174)[:, :, None], [0.058, 0.041, 0.079], base)
grain = (
    np.random.default_rng(6122).normal(1, 0.069, u.shape)
    + 0.031 * np.cos(1149 * v)
    + 0.038 * np.sin(1447 * u)
)
pixels = np.ones((*u.shape, 4), np.float32)
pixels[:, :, :3] = base * grain[:, :, None]
image = bpy.data.images.new("Echo chamber", width=672, height=864)
image.pixels.foreach_set(pixels.ravel())
image.pack()
mapnode = layer.nodes.new("ShaderNodeTexImage")
mapnode.image = image
layer.links.new(mapnode.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"])


# The first voice is stopped by a glass gag. A cut-glass chin piece follows
# the jawline and cups the lower lip. Pins hold a seven-way throat bridge.
def crystal(t, v):
    a = pi * (v - 0.5) * 1.137
    h = t**0.91
    z = -279 + 123 * h + 108 * abs(sin(a)) ** 3
    w, y, d = section(z)
    pos = facepos((w - 2) * sin(a), z, 7 + 9 * h)
    return pos + V((0.013 * sin(a), -0.021 * cos(a) * (1 - t**3), -0.011 * (1 - t)))


grid(9, 18, lambda t, v: (crystal(t, v), H, (v, t)), glass, True)
for t in [0, 0.89, 1]:
    tube(
        lambda v: crystal(t, v),
        0.0032 if t != 0.89 else 0.0012,
        H,
        brass if t != 0.89 else cyan,
        37,
    )
for i in range(7):
    v = 0.161 + i * 0.113
    tube(lambda t: crystal(t, v), 0.0017, H, silver, 12, 4)
    bead(crystal(0.994, v), 0.004, H, cyan)
for s in sides:
    ear = pt(181 * s, -13, -52)
    ring(ear + 0.026 * s * X - 0.02 * Z, 0.017 * Y, 0.032 * Z, 0.004, H, silver)
    bead(ear + 0.026 * s * X - 0.051 * Z, 0.009, H, pink)
    for j in range(4):
        tube(
            lambda t: facepos(s * (54 + 94 * t), 54 + j * 12 + 14 * sin(pi * t), 2),
            0.0009,
            H,
            fold,
            32,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (77 + 12 * j + 18 * sin(pi * t * 0.87)), -29 - 97 * t + 13 * j, 2.1
            ),
            lambda t: 0.0016 * (1 - t) ** 0.51,
            H,
            enamel if j == 0 else hair,
            23,
            5,
        )
    plug = ear + 0.018 * s * X + 0.054 * Y + 0.069 * Z
    oval(plug, 0.027 * X, 0.077 * Y, 0.087 * Z, charcoal, H, 22, 16)
    ring(plug + 0.021 * s * X, 0.057 * Y, 0.063 * Z, 0.006, H, gilt)
    for j in range(4):
        ring(
            plug + (0.021 + j * 0.003) * s * X,
            (0.047 - 0.01 * j) * Y,
            (0.047 - 0.01 * j) * Z,
            0.0027,
            H,
            cyan if j == 2 else tar,
        )
    # Flexible contacts over his shaven pate.
    for i in range(6):
        a = 0.131 + 0.223 * i

        def wire(t):
            d = 0.121 + 0.01 * i / 6
            return plug.lerp(head, t) + V(
                (
                    s * (0.101 - 0.014 * i) * sin(pi * t),
                    0.038 * sin(2 * t) - 0.093 * t + 0.044 * t * i,
                    0.179 * t + 0.042 * sin(pi * t) - 0.011 * abs(i - 2) * t,
                )
            )

        tube(wire, 0.0063, H, charcoal, 25)
        tube(
            lambda t: wire(t) + 0.0051 * X * s,
            0.002,
            H,
            pink if i in [1, 4] else silver,
            25,
            5,
        )
        bead(wire(1), 0.011, H, tar)
    # One split ceramic horn, shaped like a curling sound baffle.
    for i in range(3):
        origin = plug + 0.014 * i * Y - 0.023 * i * Z

        def crest(t):
            return origin + V(
                (
                    s * (0.166 * sin(t * pi * 0.84) - 0.054 * t + 0.028 * i * t),
                    0.117 * t + 0.052 * t * i,
                    0.33 * t - 0.054 * i * t - 0.063 * sin(t * pi * 1.46),
                )
            )

        tube(crest, lambda t: 0.031 * (1 - t) ** 0.691, H, charcoal, 39, 11)
        tube(
            lambda t: crest(t) + 0.031 * (1 - t) ** 0.691 * F,
            lambda t: 0.0038 * (1 - t) ** 0.493,
            H,
            cyan if i == 1 else enamel,
            37,
            6,
        )
        for j in range(8):
            t = 0.181 + 0.093 * j
            tube(
                lambda u: crest(t + 0.024 * u),
                0.032 * (1 - t) ** 0.691,
                H,
                silver,
                4,
                11,
            )
# Seven bereaved mouths. Independent upper and lower tissues overlap
# at the corners and the hinge recess darkens when the lips part.
for j in range(7):
    a = (j - 3) * 0.371
    c = V((0.338 * sin(a), -0.258 + 0.023 * sin(a) ** 2, 1.755 - 0.232 * cos(a)))
    along = cos(a * 0.64) * X + sin(a * 0.64) * Z
    up = cos(a * 0.64) * Z - sin(a * 0.64) * X
    voice = f"Lip.{j}"
    upper = group(voice)
    lower = group(f"Jaw.{j}")
    start = V((0.087 * sin(a), -0.079, 1.733 - 0.047 * cos(a)))

    def throat(t):
        return start.lerp(c, t) + 0.041 * sin(t * pi) * (sin(a) * X + cos(a) * Z)

    def tissue(t):
        return mix("Chest", voice, ease(t))

    tube(throat, lambda t: 0.016 + 0.019 * t, tissue, tar, 19, 9)
    tube(lambda t: throat(t) + (0.014 + 0.017 * t) * F, 0.004, tissue, cyan, 19, 6)
    oval(c, 0.052 * along, 0.021 * Y, 0.033 * up, charcoal, upper, 24, 13)
    oval(c + 0.015 * F, 0.046 * along, 0.016 * Y, 0.026 * up, fold, upper, 24, 13)
    oval(c + 0.023 * F - 0.008 * up, 0.033 * along, 0.008 * Y, 0.014 * up, red, lower)
    ring(c, 0.052 * along, 0.032 * up, 0.004, upper, brass)
    for s, w in [(1, upper), (-1, lower)]:

        def lipline(t):
            b = 2 * t - 1
            height = (
                0.018
                * sin(pi * t) ** 0.78
                * (1 - 0.226 * cos(b * pi * 2) if s == 1 else 0.83)
            )
            return (
                c
                + 0.042 * b * along
                + (0.024 + 0.011 * sin(pi * t)) * F
                + (s * height + 0.003 * b * b) * up
            )

        tube(lipline, lambda t: 0.002 + 0.0057 * sin(pi * t) ** 0.618, w, pink, 23, 9)
        tube(
            lambda t: lipline(t) + 0.0047 * up * s,
            lambda t: 0.001 + 0.004 * sin(t * pi),
            w,
            enamel,
            23,
            7,
        )
        for k in range(5):
            t = (k + 1) / 6
            p = lipline(t) - 0.0016 * F - 0.0077 * s * up
            oval(
                p,
                0.0054 * along,
                0.0041 * Y,
                (0.0085 if k in [0, 4] else 0.0061) * up,
                pearl,
                w,
                10,
                7,
            )


# Cathedral-cut robe with enamel pipes and a rigid return around the ribs.
def tunic(t, v):
    a = v * tau
    x, y, z = profile(
        [
            (0.267, 0.184, 1.038),
            (0.229, 0.177, 1.222),
            (0.216, 0.172, 1.314),
            (0.277, 0.201, 1.448),
            (0.306, 0.183, 1.579),
            (0.282, 0.138, 1.667),
            (0.111, 0.108, 1.743),
        ],
        t,
    )
    d = 0.004 * sin(29 * a + 7 * t) + 0.004 * cos(11 * a + 3 * t)
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def weight(t):
    return mix("Root", "Chest", ease((t - 0.13) / 0.187))


grid(
    33, 91, lambda t, v: (tunic(t, v), weight(t), (0.204 + 0.762 * v, 0.583 * t)), panel
)
for j in range(5):
    t = 0.907 + j * 0.022
    tube(lambda v: tunic(t, v), 0.023, torso, tar if j % 2 == 0 else silver, 62)
for j in range(7):
    a = (j - 3) * 0.097
    tube(
        lambda t: tunic(t * 0.227 + 0.366, a * (0.323 + 0.677 * t)) + 0.01 * F,
        0.013,
        torso,
        charcoal,
        27,
    )
    tube(
        lambda t: tunic(t * 0.227 + 0.366, a * (0.323 + 0.677 * t)) + 0.022 * F,
        0.004,
        torso,
        pink if j % 3 == 0 else cyan,
        27,
    )
for s in sides:
    for j in range(5):

        def rib(t):
            return tunic(
                0.411 - 0.051 * j + 0.071 * t, s * (0.006 + 0.486 * t)
            ) + 0.018 * V((s * sin(pi * t), -cos(pi * t), 0))

        tube(
            rib, 0.016, lambda u: weight(0.411 - 0.051 * j + 0.071 * u), charcoal, 41, 7
        )
        for i in range(13):
            t = i / 13
            bead(
                rib(t) + 0.013 * V((s * sin(pi * t), -cos(pi * t), 0)),
                0.007,
                weight(0.411 - 0.051 * j + 0.071 * t),
                gilt if i else pink,
            )
    # A pair of tapering sound horns rise behind the face.
    for j in range(4):
        a = j * 0.114 + 0.214
        p = V((s * (0.163 + 0.047 * j), 0.11 + 0.037 * j, 1.412 - 0.056 * j))
        end = V((s * (0.383 + 0.101 * j), 0.223 - 0.013 * j, 2.204 - 0.137 * j))

        def pipe(t):
            return p.lerp(end, t) + V(
                (-0.063 * s * sin(t * pi), 0.108 * sin(t * pi), 0.052 * sin(t * tau))
            )

        tube(pipe, lambda t: 0.031 + 0.019 * t * t, torso, charcoal, 31, 12)
        tube(
            lambda t: pipe(t) + (0.03 + 0.019 * t * t) * F,
            0.0042,
            torso,
            cyan if j % 2 else pink,
            31,
        )
        for ii in range(4):
            k = 0.718 + 0.071 * ii
            tube(
                lambda t: pipe(k + 0.018 * t),
                0.034 + 0.019 * k * k,
                torso,
                silver,
                5,
                11,
            )
        ring(end, 0.058 * X, 0.046 * Z, 0.007, torso, brass)
        oval(end + 0.023 * F, 0.056 * X, 0.029 * Y, 0.044 * Z, tar, torso)
        ring(
            end + 0.041 * F,
            0.046 * X,
            0.037 * Z,
            0.0045,
            torso,
            pink if j % 2 else cyan,
        )
        for k in [-1, 0, 1]:
            arc(
                [
                    end + 0.054 * F + 0.013 * k * Z - 0.042 * X,
                    end + 0.054 * F + 0.013 * k * Z + 0.042 * X,
                ],
                0.005,
                torso,
                silver,
            )
    # The two sleeved harness loops move independently over the back.
    w = group(f"Wire.{s}")
    for j in range(5):

        def lead(t):
            a = V((s * (0.206 + 0.042 * j), 0.162 + 0.017 * j, 1.599 - 0.019 * j))
            b = V((s * 0.156, 0.171, 1.081 - 0.028 * j))
            return a.lerp(b, t) + sin(t * pi) * V(
                (s * (0.063 + 0.031 * j), 0.261, -0.264 - 0.074 * j)
            )

        def flex(t):
            return mix("Chest" if t < 0.5 else "Root", f"Wire.{s}", sin(t * pi) ** 1.34)

        tube(lead, 0.016, flex, tar, 43, 9)
        tube(
            lambda t: lead(t) + 0.014 * Y, 0.0037, flex, pink if j == 4 else cyan, 43, 6
        )
        for i in range(6):
            t = 0.127 + 0.14 * i
            tube(lambda v: lead(t + 0.019 * v), 0.018, flex(t), brass, 5, 7)
# Fluted conductor tails. The back is cut longer than the two front panels.
for s in sides:
    for j in range(6):

        def hem(t, v):
            a = s * (0.026 + (j + 0.975 * v) * 0.517 + 0.061 * t * cos(j))
            length = 0.392 + 0.083 * j + 0.064 * (j % 2) + 0.063 * sin(pi * v)
            r = 0.234 + 0.164 * t + 0.018 * sin(t * 7 + v * tau)
            return V(
                (
                    (r + 0.033) * sin(a),
                    -(r + 0.043 * t) * cos(a) + 0.041 * t,
                    1.132 - length * t,
                )
            )

        def train(t):
            return mix("Root", f"Flap.{s}", ease(t * 1.516))

        grid(
            32,
            13,
            lambda t, v: (hem(t, v), train(t), (0.264 + 0.288 * v, 0.996 * t)),
            panel if j % 2 == 0 else green,
            True,
        )
        for v in [0, 1]:
            tube(lambda t: hem(t, v), 0.006, train, brass, 36)
        for t in [0.886, 0.962, 1]:
            tube(
                lambda v: hem(t, v),
                0.004,
                train(t),
                cyan if t == 0.962 and j % 2 else gilt,
                23,
            )
        for i in range(4):
            bead(
                hem(0.917, 0.143 + 0.227 * i),
                0.007,
                train(0.917),
                pink if i % 2 else tar,
            )
for j in range(4):
    ring(
        V((0, 0, 1.138 + 0.019 * j)),
        0.266 * X,
        0.213 * Y,
        0.017,
        waist,
        charcoal if j in [0, 3] else enamel,
        67,
    )
c = V((0, -0.241, 1.171))
oval(c, 0.082 * X, 0.027 * Y, 0.071 * Z, tar, waist)
ring(c + 0.021 * F, 0.073 * X, 0.059 * Z, 0.008, waist, brass)
for i in range(7):
    d = (0.019 + 0.016 * sin(i * 2.39)) * Z
    p = c + 0.029 * F + (i - 3) * 0.016 * X
    arc([p - d, p + d], 0.0038, waist, cyan)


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
        [0.109, 0.113, 0.101, 0.099, 0.086, 0.079, 0.067, 0.061, 0.051],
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
        [0.097, 0.103, 0.106, 0.081, 0.077, 0.079, 0.072, 0.054, 0.048],
        lambda u, v: uv(
            227 + 96 * v,
            356 + 288 * u,
        ),
    )
    textile(a, 0.113 * X, 0.121 * Y, 0.114 * Z, group(upper), (239, 319))
    for j in range(3):
        c = a + V((s * (0.041 + 0.029 * j), 0, 0.044 - 0.056 * j))
        oval(c, 0.121 * X, 0.131 * Y, 0.068 * Z, charcoal, group(upper), 24, 15)
        ring(c, 0.126 * X, 0.134 * Y, 0.009, group(upper), silver, 31)
        tube(
            lambda t: c + 0.118 * cos(pi * t) * X + 0.139 * sin(pi * t) * F + 0.018 * Z,
            0.005,
            group(upper),
            pink if j == 1 else cyan,
            22,
        )
    for i in [0.287, 0.301, 0.523, 0.661, 0.864, 0.919]:
        tube(lambda t: sleeve(i, t), 0.009, sw(i), gilt if i < 0.8 else silver, 42)
    for j in range(6):
        tube(
            lambda t: sleeve(0.637 + 0.212 * t, j / 6 + t * 0.172),
            0.008,
            lambda t: sw(0.637 + 0.212 * t),
            charcoal,
            19,
        )
        bead(sleeve(0.839, j / 6 + 0.172), 0.009, sw(0.839), cyan)
    w = group(f"Hand.{s}")
    oval(h, 0.046 * X, 0.042 * Y, 0.046 * Z, skin, w)
    if s < 0:
        oval(h + 0.046 * F, 0.024 * X, 0.059 * Y, 0.059 * Z, skin, w)
        for j in range(4):
            q = h + 0.081 * F + (j - 1.5) * 0.027 * Z
            digit = group(f"Finger.{j}")
            l = [0.076, 0.094, 0.108, 0.096][j]
            pts = [
                q - 0.012 * F,
                q + 0.014 * F + 0.002 * s * X,
                q + 0.53 * l * F - 0.005 * s * X,
                q + 0.83 * l * F - 0.012 * s * X,
                q + l * F - 0.021 * s * X + (j - 1.5) * 0.004 * Z,
            ]
            arc(pts, lambda t: 0.012 - 0.004 * t, digit, skin, 19, 8)
            for k in [1, 2, 3]:
                bead(pts[k], 0.012 - 0.0008 * k, digit, skin)
            oval(
                pts[-1] + s * 0.006 * X - 0.005 * F,
                0.005 * X,
                0.011 * F,
                0.006 * Z,
                pink,
                digit,
            )
            bead(pts[-1], 0.008, digit, skin)
            arc(
                [h + s * 0.02 * X, q - 0.027 * F + s * 0.019 * X, q + s * 0.008 * X],
                0.002,
                w,
                enamel,
            )
        arc(
            [
                h + 0.018 * F + 0.021 * Z,
                h + 0.033 * F + 0.049 * Z - s * 0.014 * X,
                h + 0.061 * F + 0.059 * Z - s * 0.042 * X,
                h + 0.083 * F + 0.042 * Z - s * 0.049 * X,
            ],
            lambda t: 0.018 - 0.009 * t,
            w,
            skin,
            19,
            9,
        )
    else:
        c = bail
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

# A tuning comb. The longest tine carries the solo, flanked by six echoes.
w = group("Resonator")
arc([bail - 0.169 * Z, bail + 0.241 * Z], 0.017, w, tar, 15, 10)
for j in range(16):
    ring(
        bail + (-0.158 + 0.022 * j) * Z,
        0.021 * X,
        0.021 * Y,
        0.003,
        w,
        brass if j % 3 else cyan,
        16,
    )
ring(bail - 0.171 * Z, 0.039 * X, 0.047 * Z, 0.007, w, silver)
bead(bail - 0.171 * Z, 0.019, w, pink)
c = bail + 0.211 * Z
arc([c - 0.144 * X, c + 0.144 * X], 0.021, w, brass, 11, 11)
oval(c, 0.055 * X, 0.046 * Y, 0.054 * Z, charcoal, w)
ring(c + 0.029 * F, 0.045 * X, 0.043 * Z, 0.005, w, cyan)
bead(c + 0.046 * F, 0.021, w, pink)
for j in range(7):
    p = bail + (j - 3) * 0.041 * X + 0.214 * Z
    d = 0.493 - 0.072 * abs(3 - j)

    def tine(t):
        return (
            p + d * t * Z + (j - 3) * 0.027 * X * sin(pi * t * 0.92) + 0.041 * t * t * F
        )

    arm = group(f"Tine.{j}")
    tube(tine, lambda t: 0.017 * (1 - t**3), arm, charcoal, 24, 8)
    tube(
        lambda t: tine(t) + 0.016 * (1 - t**3) * F,
        lambda t: 0.0049 * (1 - t * t),
        arm,
        cyan if j % 2 else pink,
        23,
        6,
    )
    for i in [0.132, 0.253, 0.627, 0.854]:
        tube(lambda u: tine(i + 0.024 * u), 0.019 * (1 - i**3), arm, silver, 4, 9)
mesh.finish("All seven voices")
counts = dict(Idle=126, Move=44, Attack=92, Hit=30, Victory=122, Yield=94)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    wind = cue(2, 17, 28, 42)
    lift = cue(8, 31, 39, 63)
    strike = cue(26, 44, 46, 61)
    ripple = cue(39, 56, 61, 84)
    hit = beat("Hit", 0, 0.184, 0.242, 0.631)
    gasp = beat("Hit", 0.204, 0.448, 0.51, 0.857)
    celebrate = beat("Victory", 0.036, 0.373, 0.803, 0.978)
    raiseup = beat("Victory", 0.211, 0.394, 0.541, 0.689)
    nod = beat("Victory", 0.649, 0.774, 0.811, 0.925)
    kneel = beat("Yield", 0.103, 0.721)
    bow = beat("Yield", 0.194, 0.904)
    breath = sin(p)
    glance = beat("Idle", 0.169, 0.39, 0.474, 0.657)
    offset = V(
        (
            0.013 * breath
            + 0.041 * step * sin(p)
            + 0.048 * wind
            - 0.072 * strike
            + 0.09 * hit,
            -0.008 * breath
            + 0.119 * wind
            - 0.221 * strike
            + 0.086 * hit
            - 0.044 * gasp
            - 0.051 * bow,
            -0.027
            - 0.009 * breath
            - 0.039 * step
            - 0.016 * step * cos(2 * p)
            - 0.062 * wind
            - 0.091 * strike
            - 0.071 * hit
            - 0.039 * gasp
            - 0.119 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.164 * cos(phase) * F + 0.093 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.185 * s * X)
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
                    + 0.025 * sin(2 * p + s)
                    + step * (0.084 + 0.033 * cos(phase))
                    + 0.099 * wind
                    + 0.119 * strike
                    + 0.167 * kneel
                ),
            )
            @ Q(
                X,
                0.019
                + 0.017 * cos(p + s)
                + 0.061 * step
                + 0.134 * strike
                - 0.029 * wind,
            ),
            0.063 * kneel * Z,
        )
    key(
        "Hem",
        Q(X, -0.027 - 0.121 * step - 0.111 * wind - 0.102 * hit - 0.232 * kneel),
        0.071 * kneel * Z,
    )
    turn = Q(
        Z,
        0.036 * breath
        + 0.121 * step * sin(p)
        + 0.418 * wind
        - 0.369 * strike
        - 0.418 * hit
        + 0.161 * gasp
        + 0.107 * glance,
    ) @ Q(
        X,
        0.021 * breath
        + 0.08 * step
        - 0.104 * wind
        + 0.269 * strike
        - 0.227 * hit
        + 0.139 * gasp
        + 0.221 * kneel
        - 0.106 * celebrate,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.014
            - 0.119 * breath
            - 0.447 * wind
            + 0.399 * strike
            + 0.266 * glance
            - 0.179 * hit
            - 0.16 * nod,
        )
        @ Q(
            X,
            -0.059
            + 0.037 * cos(p * 2)
            - 0.178 * wind
            - 0.093 * strike
            + 0.14 * ripple
            + 0.189 * gasp
            - 0.214 * celebrate
            + 0.217 * nod
            + 0.317 * bow,
        )
        @ Q(Y, 0.051 * sin(p) - 0.131 * glance + 0.213 * wind - 0.197 * gasp),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Wire.{s}",
            Q(
                X,
                0.063 * cos(p + s)
                - 0.114 * step
                - 0.207 * strike
                - 0.234 * hit
                + 0.165 * bow,
            )
            @ Q(Y, -s * (0.099 + 0.041 * breath + 0.166 * wind + 0.189 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.037
                    - 0.011 * breath
                    + 0.222 * wind
                    - 0.139 * lift
                    - 0.229 * strike
                    + 0.134 * ripple
                    - 0.134 * hit
                    - 0.126 * celebrate,
                    -0.202
                    - 0.084 * step * cos(p)
                    + 0.084 * wind
                    + 0.136 * strike
                    - 0.183 * celebrate
                    - 0.113 * bow,
                    0.231
                    + 0.042 * breath
                    + 0.061 * step
                    + 0.172 * glance
                    + 0.224 * wind
                    + 0.141 * lift
                    - 0.177 * strike
                    + 0.196 * hit
                    + 0.353 * celebrate
                    + 0.089 * raiseup
                    - 0.271 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    -0.597
                    + 0.047 * breath
                    + 0.327 * wind
                    - 0.561 * strike
                    + 0.396 * celebrate,
                )
                @ Q(
                    Z,
                    0.194 + 0.15 * glance - 0.324 * lift + 0.273 * strike + 0.228 * hit,
                )
                @ Q(
                    X,
                    -0.296
                    + 0.058 * breath
                    - 0.717 * wind
                    + 0.489 * strike
                    - 0.47 * celebrate
                    + 0.855 * bow,
                )
            )
        else:
            move = V(
                (
                    0.107
                    + 0.017 * breath
                    + 0.161 * wind
                    + 0.109 * lift
                    - 0.593 * strike
                    - 0.209 * ripple
                    + 0.109 * hit
                    + 0.128 * celebrate,
                    -0.034
                    + 0.092 * step * cos(p)
                    + 0.089 * wind
                    - 0.623 * strike
                    - 0.203 * ripple
                    - 0.159 * celebrate
                    - 0.121 * bow,
                    0.197
                    + 0.027 * breath
                    + 0.032 * step
                    + 0.157 * wind
                    + 0.352 * lift
                    - 0.129 * strike
                    - 0.063 * ripple
                    + 0.161 * hit
                    + 0.394 * celebrate
                    + 0.227 * raiseup
                    - 0.112 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    0.191
                    + 0.061 * breath
                    + 0.297 * wind
                    - 0.213 * strike
                    - 0.113 * celebrate,
                )
                @ Q(
                    X,
                    0.084
                    + 0.031 * breath
                    - 0.287 * wind
                    + 1.463 * strike
                    + 0.294 * ripple
                    + 0.384 * hit
                    + 0.481 * bow,
                )
                @ Q(Z, 0.155 * step - 0.361 * wind + 0.497 * strike)
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.663 + Y * 0.139 - Z * 0.693
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Resonator")
    # The funeral repeats in canon. Each onset tips a tine, then the
    # corresponding upper plate lifts and the small jaw drops open.
    for j in range(7):
        onset = cue(3 + 3 * j, 16 + 3 * j, 25 + 3 * j, 43 + 3 * j)
        hymn = beat(
            "Victory",
            0.061 + 0.068 * j,
            0.213 + 0.068 * j,
            0.343 + 0.068 * j,
            0.496 + 0.068 * j,
        )
        note = (
            0.122
            + 0.109 * sin(3 * p - j * 0.719)
            + 0.113 * glance
            + 0.127 * step
            + 0.65 * onset
            + 0.137 * strike
            + 0.677 * hymn
            + 0.36 * hit
            - 0.116 * bow
        )
        key(
            f"Lip.{j}",
            Q(Y, 0.047 * sin(3 * p - j) + 0.184 * onset - 0.106 * hymn),
            note * (0.042 * F + 0.008 * Z),
        )
        key(f"Jaw.{j}", Q(X, -0.32 * note), -0.016 * note * Z)
        key(
            f"Tine.{j}",
            Q(
                X,
                0.036 * sin(p * 4 + j)
                + 0.137 * onset
                + 0.084 * hymn
                + 0.121 * strike * cos(p * 11 + j)
                + 0.116 * hit,
            ),
        )
    for j in range(4):
        bend = (
            0.13
            + 0.052 * sin(p * 2 - j)
            + 0.13 * step
            + 0.649 * cue(j * 5, 14 + j * 4, 19 + j * 4, 37 + j * 5)
            + 0.273 * hit
            + 0.381 * bow
        )
        key(
            f"Finger.{j}",
            Q(Z, bend)
            @ Q(X, -(j - 1.5) * (0.194 + 0.214 * strike + 0.072 * celebrate)),
        )


bake(rig, tuple(counts.values()), pose)
