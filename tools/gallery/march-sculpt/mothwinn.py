"""Moth Winn • Surname Ferryman. Blender 4.3 -- model.glb."""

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
    "Moth Winn", bpy.data.armatures.new("Upstream Passage")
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
rng = random.Random(663144)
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
    hip = V((s * 0.117, 0, 1.05))
    knee = V((s * 0.151, -0.049, 0.578))
    ankle = V((s * 0.189, 0.032 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.22, 0, 1.661))
    elbow = V((s * 0.318, 0.003, 1.365))
    wrist = V((-0.351, -0.131, 1.069)) if s < 0 else V((0.44, -0.30, 1.338))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.18 * s * X, chest + 0.263 * s * X - 0.672 * Z, "Root")
    p = head + V((s * 0.104, 0.023, -0.026))
    joint(f"Hair.{s}", p, p - 0.223 * Z, "Head")
    flag = V((s * 0.198, 0.047, 1.583))
    joint(f"Rush.{s}", flag, flag + 0.168 * s * X - 0.629 * Z, "Chest")
    joint(
        f"Skirt.{s}",
        flag + 0.168 * s * X - 0.629 * Z,
        flag + 0.222 * s * X - 1.174 * Z,
        f"Rush.{s}",
    )
    if s < 0:
        for j in range(4):
            pivot = wrist - 0.093 * Z - 0.016 * X + (0.034 - 0.021 * j) * F
            joint(f"Finger.{j}", pivot, pivot - 0.087 * Z, "Hand.-1")
grip = arms[1][2] + V((0.066, -0.061, -0.005))
foot = grip + V((-0.048, 0.072, -1.296))
top = grip + V((0.056, -0.013, 0.804))
joint("Pole", grip, top, "Hand.1")
joint("Ferrule", foot, foot + 0.071 * Z, "Pole")
joint("Frond", top - 0.073 * Z, top - 0.315 * Z, "Pole")
light = V((-0.241, -0.225, 1.068))
joint("Lamp", light, light - 0.303 * Z, "Root")
joint("Line", V((0.226, -0.119, 1.136)), V((0.311, -0.157, 0.785)), "Root")
joint("Bell", V((-0.127, -0.211, 1.172)), V((-0.141, -0.211, 1.013)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Reed cape",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-moth_winn_surname_ferryman.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.720
shader.inputs["Specular IOR Level"].default_value = 0.145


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


skin = finish("Windburn", (0.199, 0.109, 0.073), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Close shave", (0.083, 0.061, 0.042), rough=0.728)
silver = finish("Salt ash", (0.602, 0.556, 0.507), rough=0.735)
ash = finish("Washed grey", (0.229, 0.201, 0.172), rough=0.84)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old brass", (0.271, 0.158, 0.079), 0.72, 0.36)
tar = finish("Nubuck", (0.026, 0.017, 0.014), 0.07, 0.67)
ebony = finish("Black glass", (0.009, 0.007, 0.011), 0.51, 0.171)
linen = finish("Unbleached gauze", (0.218, 0.177, 0.137), rough=0.911)
blue = finish("Soot blue", (0.029, 0.033, 0.043), rough=0.83)
gilt = finish("Embroidered flax", (0.274, 0.219, 0.156), rough=0.818)
violet = finish("Dried lavender", (0.103, 0.063, 0.126), rough=0.793)
cloak = finish("Twilit cloth", (0.021, 0.023, 0.029), rough=0.712)
brow = finish("Grey umber", (0.052, 0.031, 0.019), rough=0.813)
tide = finish("Ink of the ebb", (0.036, 0.078, 0.093), rough=0.883)
bone = finish("Tooth tags", (0.597, 0.467, 0.303), rough=0.667)
reed = finish("Brown hemp", (0.133, 0.101, 0.069), rough=0.87)
gold = finish("Measuring brass", (0.356, 0.211, 0.063), 0.743, 0.293)
black = finish("Flooded braid", (0.022, 0.021, 0.016), 0.071, 0.49)
ash = finish("Mousy grey", (0.147, 0.136, 0.113), 0.078, 0.692)
sage = finish("Eel reed", (0.093, 0.092, 0.032), 0.059, 0.682)
olive = finish("Lesser rush", (0.047, 0.061, 0.021), 0.083, 0.622)
wood = finish("Boat oak", (0.119, 0.077, 0.051), 0.141, 0.418)
glass = finish("Still water", (0.612, 0.711, 0.731), 0.892, 0.111)
fire = finish("Flood flame", (0.953, 0.381, 0.071), 0.073, 0.238, 1.236)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.984,
    0.378,
    0.034,
    1,
)


def uv(x, y):
    return (x / 474, 1 - y / 720)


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
mm = 0.000491


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-269, 54, -129, 63),
    (-248, 98, -108, 109),
    (-201, 131, -71, 158),
    (-161, 149, -41, 177),
    (-113, 162, -16, 197),
    (-74, 171, -9, 207),
    (-31, 172, 2, 219),
    (0, 168, 9, 213),
    (58, 178, 21, 227),
    (116, 174, 22, 218),
    (176, 155, 21, 201),
    (228, 128, 32, 167),
    (264, 76, 38, 113),
    (283, 1, 36, 1),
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
    f = -27 * g(x - 108, z + 61, 63, 51) + 17 * g(x - 114, z + 145, 46, 39)
    f += 23 * g(x - 84, z - 3, 55, 32) - 29 * g(x - 71, z - 39, 62, 24)
    f -= (
        27 * g(x, z - 16, 21, 63)
        + 44 * g(x, z + 34, 26, 59)
        + 51 * g(x, z + 81, 29, 33)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 17 * g(x, z + 107, 14, 18)
    f += 12 * g(x - (46 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 19 * g(x, z + 154, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
    f += 8 * g(x, z + 201, 49, 13) - 13 * g(x, z + 241, 59, 29)
    f += 4 * g(x - 86, z + 39 + 0.004 * (x - 74) ** 2, 46, 6) + 3 * g(
        x - 152, z - 12, 28, 5
    )
    f += 3 * g(x - 13, z - 53, 6, 24) + 2 * cos(0.31 * z + 0.07 * x) * g(
        x - 119, z + 7, 38, 27
    )
    f += 4 * g(x - 91 + 0.37 * (z + 139), z + 157, 4, 43)
    for j in range(4):
        f += 3.31 * g(x, z - 79 - j * 21 - 0.001 * x * x, 96, 3.4)
        f += 4.07 * g(x - 142, z + 18 - j * 8 + 0.21 * (x - 117), 27, 2.8)
    f += 4 * g(x - 88, z + 66 + 0.007 * (x - 82) ** 2, 53, 7) + 4 * g(
        x - 79, z + 181, 7, 31
    )
    return f + 4 * g(x - 83, z + 141, 14, 39) - 7 * g(x - 57, z + 235, 26, 31)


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


art = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
aw, ah = art.size
pixels = np.array(art.pixels[:]).reshape(ah, aw, 4)[::-1, :, :3]
px = (247 + 0.144 * x + 0.006 * z) * aw / 474
py = (44 - 0.138 * z + 0.000025 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(528).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.495, 0.409, 0.375])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.671 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Mud and salt", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Moth • Reed ash", width=W, height=D)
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
oval(head - 0.207 * Z, 0.063 * X, 0.064 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -3 - 2 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Mire grey " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Moth iris " + str(s), width=192, height=64)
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
                (0.051, 0.032, 0.024)
                if r < 8.02
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.186 + tint, 0.168 + tint, 0.131 + tint)
                        if r <= 16
                        else (0.402, 0.314, 0.251)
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
                facepos(x, z + (15 if k else -11) * sin(pi * u), -0.27), v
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
        z = 32 + 12 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00158 * (1.11 - t),
            H,
            rng.choice([brow, brow, hair]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 4 + 21 * sin(pi * t), 1.6),
        lambda t: 0.00066 * sin(pi * t),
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
    ear = pt(s * 172, -21, -59)
    r = s * X
    oval(ear, 0.018 * X, 0.016 * Y, 0.029 * Z, skin, H)
    oval(ear + 0.008 * r - 0.023 * Z, 0.013 * X, 0.009 * Y, 0.011 * Z, skin, H)
    oval(ear + 0.012 * r + 0.011 * F, 0.008 * X, 0.005 * Y, 0.019 * Z, blush, H)
    rim = [
        ear + 0.013 * F - 0.024 * Z,
        ear + 0.017 * F + 0.009 * Z,
        ear + 0.022 * r + 0.014 * F + 0.029 * Z,
        ear + 0.029 * r + 0.027 * Z,
        ear + 0.024 * r + 0.004 * Y - 0.006 * Z,
        ear + 0.013 * r - 0.027 * Z,
    ]
    arc(rim, lambda u: 0.0026 + 0.0019 * sin(pi * u), H, skin, 21, 7)
    arc(
        [
            ear + 0.012 * r + 0.016 * F - 0.017 * Z,
            ear + 0.022 * r + 0.013 * F + 0.002 * Z,
            ear + 0.019 * r + 0.012 * F + 0.017 * Z,
        ],
        0.0022,
        H,
        skin,
        11,
        6,
    )
    bead(ear + 0.007 * r + 0.019 * F - 0.006 * Z, 0.005, H, skin)


def mouth(u, v, k):
    x = 139 * (u - 0.5)
    z = (
        -165
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -18) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.48, 0.336, 0.279]) + grad * np.array(
    [-0.027, -0.093, -0.043]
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
# Silvered lens with a small, dark reflection under a pale waterline.
p = facepos(84, 0, 18)
oval(p, 0.039 * X, 0.026 * Y, 0.042 * Z, glass, H, 26, 18)
ring(p, 0.042 * X, 0.044 * Z, 0.0038, H, brass, 32, 6)
arc(
    [p + 0.029 * X, p + 0.049 * X + 0.041 * Y, p + 0.061 * X + 0.143 * Y], 0.004, H, tar
)
for j in [0, 1]:
    arc(
        [
            p - 0.034 * X + 0.013 * F + j * 0.005 * Z,
            p + 0.0267 * F + 0.004 * Z + j * 0.002 * Z,
            p + 0.031 * X + 0.016 * F,
        ],
        0.001,
        H,
        pearl,
    )
shadow = p + 0.027 * F
bead(shadow + 0.008 * Z, 0.005, H, black)
oval(shadow - 0.006 * Z, 0.006 * X, 0.002 * Y, 0.012 * Z, black, H)
for s in sides:
    arc(
        [shadow + 0.003 * s * X - 0.013 * Z, shadow + 0.005 * s * X - 0.023 * Z],
        0.0017,
        H,
        black,
    )
    arc([shadow + 0.006 * s * X, shadow + 0.009 * s * X - 0.011 * Z], 0.0017, H, black)
    for j in range(141):
        level = rand(0.041, 0.17)
        p = head + V((rand(-0.025, 0.021), rand(-0.021, 0.041), 0.133))
        q = head + V((s * rand(0.086, 0.116), rand(-0.056, 0.104), 0.029))

        def lock(t):
            bend = V(
                (
                    0.012 * sin(17 * t + j),
                    0.021 * cos(13 * t + j),
                    0.006 * sin(8 * t + j),
                )
            )
            return path([p, p + 0.071 * s * X - 0.019 * Z, q, q - level * Z], t) + bend

        tube(
            lock,
            lambda t: 0.009 * (1.042 - t) ** 0.714,
            H,
            rng.choice((hair, ash, brow, ash)),
            16,
            4,
        )
    for j in range(38):
        p = head + V((s * rand(0.072, 0.101), rand(0.021, 0.089), 0.01))
        tube(
            lambda t: p
            + V((0.012 * sin(16 * t + j), 0.011 * cos(13 * t + j), -0.246 * t)),
            lambda t: 0.007 * (1.021 - t),
            group(f"Hair.{s}"),
            rng.choice((hair, ash, brow)),
            17,
            4,
        )
    for j in range(197):
        z = rand(-247, -114)
        x = min(section(z)[0] - 0.8, rand(11, 138))
        if x < 68 and z > -191:
            continue
        q = facepos(s * x, z, 1)
        arc(
            [q, q + 0.005 * F - rand(0.007, 0.022) * Z],
            lambda t: 0.001 * (1.023 - t),
            H,
            rng.choice((hair, ash, ash, silver)),
            3,
            4,
        )
# Matted underlayer follows the occipital curve, above the reed hood.
oval(head + 0.069 * Y + 0.025 * Z, 0.088 * X, 0.062 * Y, 0.119 * Z, hair, H, 22, 15)
nap = random.Random(9758)
for i in range(116):
    a = nap.uniform(-1.47, 1.47)
    q = head + (0.092 * sin(a)) * X + (0.073 + 0.064 * cos(a)) * Y + 0.046 * Z
    p = head + 0.074 * Y + 0.126 * Z
    d = nap.uniform(0.159, 0.277)

    def fall(t):
        return path(
            [
                p,
                p.lerp(q, 0.564) + 0.018 * Z,
                q,
                q + 0.012 * Y - 0.423 * d * Z,
                q - 0.021 * Y - d * Z,
            ],
            t,
        ) + V(
            (0.009 * sin(i + t * 16), 0.009 * cos(i + t * 15), 0.006 * sin(i + t * 17))
        )

    tube(
        fall,
        lambda t: 0.011 * (1.031 - t) ** 0.642,
        H,
        nap.choice([hair, ash, brow, ash, hair]),
        17,
        4,
    )
for j in range(46):
    s = (-1) ** j
    p = head + 0.103 * Z + 0.026 * X * s + 0.048 * F
    q = head + nap.uniform(0.044, 0.109) * X * s + 0.106 * F + 0.073 * Z
    a = nap.uniform(0.009, 0.057)
    arc(
        [p, p + 0.022 * Z + 0.043 * F, q, q - a * Z + 0.013 * F],
        lambda t: 0.005 * (1.03 - t),
        H,
        nap.choice((hair, ash, brow)),
        13,
        5,
    )

# Loop the weave around the waist. This keeps the pale tooth and rope paint
# on their own shapes instead of repeating them in horizontal bands.
fabric = finish("Ferry coat", (0.058, 0.049, 0.038), rough=0.724)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Winn • cross weave", width=512, height=512)
yy, xx = np.mgrid[0:512, 0:512]
thread = np.random.default_rng(291).normal(0.934, 0.193, (512, 512))
thread += 0.071 * np.cos(tau * (17 * xx + 3 * yy) / 512) + 0.082 * np.sin(
    tau * (11 * xx - 4 * yy) / 512
)
thread += 0.061 * np.cos(tau * (63 * xx - 48 * yy) / 512) + 0.036 * np.sin(
    tau * (104 * xx + 11 * yy) / 512
)
thread += 0.021 * np.cos(tau * (xx + yy) / 2)
pix = np.ones((512, 512, 4), np.float32)
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.163, 0.159, 0.104)), 0, 1)
image.pixels.foreach_set(pix.ravel())
image.pack()
node = canvas.nodes.new("ShaderNodeTexImage")
node.image = image
canvas.links.new(node.outputs[0], canvas.nodes["Principled BSDF"].inputs["Base Color"])


def jacket(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.213, 0.172, 1.041),
            (0.201, 0.15, 1.169),
            (0.214, 0.149, 1.283),
            (0.211, 0.139, 1.404),
            (0.228, 0.166, 1.54),
            (0.233, 0.134, 1.617),
            (0.21, 0.112, 1.661),
            (0.09, 0.088, 1.711),
        ],
        t,
    )
    d = 0.006 * sin(17 * a + 8 * t) + 0.005 * sin(27 * a - 11 * t)
    return (
        V(((x + d) * sin(a), -(y + d) * cos(a) - 0.012, z)),
        mix("Root", "Chest", ease((t - 0.078) / 0.216)),
        (v, t),
    )


grid(41, 68, jacket, fabric)
for s in sides:
    tube(
        lambda t: jacket(t, s * 0.011)[0] + 0.009 * F,
        0.009,
        lambda t: jacket(t, 0)[1],
        tar,
        31,
        6,
    )
oval(V((0, 0, 1.748)), 0.063 * X, 0.071 * Y, 0.108 * Z, skin, torso)
oval(V((0, -0.021, 1.742)), 0.068 * X, 0.078 * Y, 0.168 * Z, skin, torso)
for j in range(6):

    def wrapping(t):
        a = t * tau
        r = 0.238 - 0.022 * j
        return V(
            (
                r * sin(a),
                -(0.179 - 0.011 * j) * cos(a),
                1.578 + 0.027 * j - 0.076 * max(0, cos(a)) + 0.019 * sin(5 * a + 2 * j),
            )
        )

    tube(
        wrapping,
        0.031,
        torso,
        panel,
        58,
        8,
        lambda t, v: uv(197 + 18 * sin(tau * t), 119 + 23 * v),
    )
# Individual split rushes. Short reeds hang from the shoulders, the long outer layers
# lag the stride through a second joint at each knee.
for s in sides:

    def mantle(t, v):
        a = s * (0.596 + 2.587 * v)
        d = 0.014 * cos(22 * a + 5 * t)
        return (
            V(
                (
                    (0.18 + 0.168 * t + d) * sin(a),
                    -(0.112 + 0.113 * t + d) * cos(a),
                    1.661 - 0.449 * t + 0.03 * sin(13 * a),
                )
            ),
            mix("Chest", f"Rush.{s}", ease(t / 0.738)),
            uv(160 + 36 * v, 161 + 55 * t),
        )

    grid(24, 48, mantle, panel, s > 0)
    for j in range(103):
        u = rand(0.074, 0.96)
        p = mantle(u, rand(0.044, 0.968))[0]
        length = rand(0.216, 0.671) if u < 0.519 else rand(0.419, 0.819)
        dx = rand(0.012, 0.164) * s
        phase = rand(0, 6.28)

        def blade(t, v):
            w = 0.008 + (0.042 + 0.012 * sin(j)) * (0.54 + 0.513 * sin(3 * t)) * (
                1.019 - t * t
            )
            q = (
                p
                + t * V((dx, 0.076, -length))
                + 0.113 * sin(pi * t) * V((0.418 * s, 0.811 * sin(phase), 0))
            )
            q += V(
                (
                    0.016 * cos(9 * t + phase),
                    0.013 * sin(16 * t + phase),
                    0.011 * cos(11 * t + phase),
                )
            )
            return (
                q + (v - 0.5) * w * (cos(phase) * X + sin(phase) * Y),
                mix(f"Rush.{s}", f"Skirt.{s}", ease((0.966 - q.z) / 0.306)),
                uv(169 + 9 * v, 185 + 42 * t),
            )

        grid(13, 3, blade, rng.choice((sage, olive, panel, panel, reed)))
        tube(
            lambda t: blade(t, 0.52)[0],
            lambda t: 0.0034 * (1.021 - t),
            lambda t: blade(t, 0.52)[1],
            rng.choice((sage, hair, reed)),
            11,
            4,
        )

    def skirt(t, v):
        a = s * (0.174 + 3.085 * v)
        d = 0.008 * sin(12 * a + 5 * t) + 0.012 * cos(33 * a)
        return (
            V(
                (
                    (0.203 + 0.097 * t + d) * sin(a),
                    -(0.181 + 0.092 * t + d) * cos(a) + 0.066 * t,
                    1.168 - t * (0.511 + 0.121 * v + 0.051 * sin(13 * v) + 0.049 * s),
                )
            ),
            mix("Root", f"Fold.{s}", ease(t / 0.365)),
            (v, t),
        )

    grid(37, 47, skirt, fabric, s > 0)
    for j in range(26):
        q, w, _ = skirt(0.976, rand(0.01, 0.99))
        arc(
            [q, q - 0.023 * Z, q - 0.079 * Z + 0.019 * Y],
            lambda t: 0.004 * (1.017 - t),
            w,
            reed,
            7,
            4,
        )
    for j in range(4):
        tube(
            lambda t: mantle(0.119 + 0.127 * j + 0.027 * sin(36 * t), t)[0],
            0.004,
            torso,
            reed,
            47,
            5,
        )
    for j in range(13):
        tube(
            lambda t: mantle(0.14 + 0.392 * t, (j + 0.431 * t) / 13)[0],
            0.004,
            torso,
            reed,
            11,
            5,
        )
sash = [
    V((-0.207, 0.011, 1.703)),
    V((-0.126, -0.199, 1.521)),
    V((-0.048, -0.197, 1.412)),
    V((0.213, -0.109, 1.198)),
    V((0.237, 0.041, 1.213)),
    V((-0.051, 0.176, 1.486)),
    V((-0.166, 0.128, 1.636)),
    V((-0.221, 0.067, 1.694)),
]
arc(sash, 0.017, torso, tar, 48, 7)
for j in range(29):
    bead(path(sash, j / 28) + 0.017 * F, 0.004, torso, brass)
for j in range(4):
    ring(
        V((0, -0.011, 1.192 + 0.017 * j)),
        0.231 * X,
        0.196 * Y,
        0.016,
        waist,
        tar,
        44,
        6,
    )
ring(V((0, -0.222, 1.213)), 0.043 * X, 0.039 * Z, 0.008, waist, brass, 15, 6)
# A narrower weather collar turns under the tendons into the rush cape.
for j in range(3):

    def rolled(t):
        a = t * tau
        r = 0.151 - 0.019 * j + 0.004 * cos(6 * a)
        return V(
            (
                r * sin(a),
                -(0.139 - 0.008 * j) * cos(a),
                1.694
                + 0.026 * j
                - 0.033 * max(0, cos(a))
                + 0.013 * sin(3 * a + j * 0.79),
            )
        )

    tube(
        rolled,
        0.023,
        torso,
        panel,
        55,
        9,
        lambda t, v: uv(238 + 21 * sin(tau * t), 132 + 17 * v),
    )
for s in sides:
    arc(
        [
            V((s * 0.063, -0.028, 1.868)),
            V((s * 0.046, -0.068, 1.802)),
            V((s * 0.019, -0.091, 1.721)),
            V((s * 0.018, -0.083, 1.702)),
        ],
        lambda t: 0.011 * sin(pi * t) + 0.003,
        torso,
        skin,
        16,
        9,
    )
oval(V((0, -0.087, 1.764)), 0.024 * X, 0.014 * Y, 0.036 * Z, skin, torso)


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
        [0.114, 0.119, 0.116, 0.114, 0.111, 0.091, 0.087, 0.075, 0.059],
        lambda u, v: uv(258 + 11 * sin(tau * v), 473 + 101 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(151 + 11 * sin(tau * v), 681 - u * 46)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (142, 676))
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
        [0.084, 0.088, 0.091, 0.092, 0.081, 0.073, 0.059, 0.049, 0.039],
        lambda u, v: uv(
            (149 - 41 * u if u < 0.564 else 134 - 44 * u) + 9 * sin(tau * v),
            (224 + 66 * u if u < 0.564 else 192 + 147 * u),
        ),
    )
    textile(a, 0.084 * X, 0.109 * Y, 0.094 * Z, group(upper), (153, 177))
    hand = group(f"Hand.{s}")
    h = arms[s][2]
    for j in (0.37, 0.486, 0.617, 0.781, 0.913):
        tube(lambda u: sleeve(j + 0.009 * cos(tau * u), u), 0.006, sw(j), tar, 23, 6)
    if s < 0:
        oval(h - 0.046 * Z, 0.033 * X, 0.052 * Y, 0.078 * Z, skin, hand, 19, 11)
        arc(
            [
                h + 0.012 * X - 0.014 * Z,
                h + 0.028 * X + 0.041 * F - 0.056 * Z,
                h + 0.041 * X + 0.066 * F - 0.091 * Z,
                h + 0.048 * X + 0.071 * F - 0.112 * Z,
            ],
            lambda u: 0.017 - 0.007 * u,
            hand,
            skin,
            17,
            8,
        )
        for i in range(4):
            p = h - 0.093 * Z - 0.016 * X + (0.035 - 0.021 * i) * F
            length = [0.089, 0.098, 0.091, 0.078][i]
            w = group(f"Finger.{i}")

            def digit(t):
                return (
                    p + 0.029 * X * t * t - t * length * Z + 0.013 * (1.5 - i) * F * t
                )

            tube(
                digit,
                lambda u: 0.0117 + 0.0011 * cos(13 * u) - 0.0027 * u,
                w,
                skin,
                14,
                9,
            )
            oval(digit(1), 0.009 * X, 0.009 * Y, 0.01 * Z, skin, w, 9, 6)
            oval(
                digit(0.897) - 0.009 * X, 0.002 * X, 0.006 * Y, 0.009 * Z, reed, w, 8, 6
            )
            if i == 2:
                ring(p - 0.024 * Z, 0.013 * X, 0.012 * Y, 0.0025, w, brass, 12, 5)
    else:
        oval(h + 0.037 * X + 0.033 * F, 0.064 * X, 0.039 * Y, 0.058 * Z, skin, hand)
        for j in range(4):
            q = grip + (0.032 - 0.022 * j) * Z
            arc(
                [
                    q + 0.059 * Y + 0.015 * X,
                    q + 0.043 * X,
                    q + 0.031 * X + 0.036 * F,
                    q - 0.026 * X + 0.041 * F,
                ],
                lambda t: 0.013 - 0.004 * t,
                hand,
                skin,
                13,
                8,
            )
        arc(
            [
                h + 0.054 * Z,
                grip + 0.079 * Z - 0.036 * X,
                grip + 0.055 * Z - 0.047 * X + 0.021 * F,
                grip + 0.037 * Z + 0.039 * F - 0.029 * X,
            ],
            0.015,
            hand,
            skin,
            11,
            7,
        )

# Brass ferrule, weathered fluting and a narrow chain of names.
w = group("Pole")
length = (top - foot).length
direction = (top - foot).normalized()


def pole(t):
    return (
        foot.lerp(grip, t / 0.601) if t < 0.601 else grip.lerp(top, (t - 0.601) / 0.399)
    )


tube(
    pole,
    lambda t: 0.032 + 0.018 * exp(-t / 0.07) + 0.003 * sin(16 * t),
    w,
    panel,
    54,
    15,
    lambda t, v: uv(379 + 5 * cos(v * tau), 242 + 69 * t),
)
for i in range(9):
    a = tau * i / 9
    tube(
        lambda t: pole(t)
        + (0.031 + 0.012 * exp(-t / 0.079)) * (X * cos(a) + Y * sin(a)),
        0.0023,
        w,
        wood,
        33,
        4,
    )
q = group("Ferrule")
tube(
    lambda t: foot + 0.173 * direction * t, lambda t: 0.056 - 0.014 * t, q, brass, 9, 12
)
oval(foot, 0.056 * X, 0.056 * Y, 0.019 * Z, wood, q)
for t in [0.071, 0.079, 0.419, 0.543, 0.706, 0.928, 0.949, 0.967]:
    ring(pole(t), 0.046 * X, 0.046 * Y, 0.0057, w, reed)


def chain(u):
    t = 0.658 + 0.281 * u
    a = tau * 3.077 * u
    return pole(t) + 0.044 * (cos(a) * X + sin(a) * Y)


tube(chain, 0.003, w, brass, 92, 5)
for j in range(61):
    p = chain(j / 61)
    a = (chain((j + 1) / 61) - p).normalized()
    d = a.orthogonal().normalized()
    ring(p, 0.011 * a, 0.006 * (d if j % 2 else a.cross(d)), 0.002, w, brass, 9, 4)
    if j % 17 == 1:
        q = p + 0.036 * X - 0.049 * Z
        arc([p, q, q - 0.071 * Z], 0.012, w, bone, 9, 6)
        for k in range(4):
            bead(q + 0.011 * F - 0.014 * k * Z, 0.0026, w, tar)
bead(top, 0.041, w, wood)
for j in range(11):
    q = top - 0.071 * Z
    end = q + V((rand(0.059, 0.162), rand(-0.072, 0.089), -rand(0.143, 0.282)))
    arc(
        [q, q + 0.087 * X - 0.074 * Z, end],
        lambda t: 0.013 * (1.012 - t),
        group("Frond"),
        rng.choice((olive, sage, reed)),
        9,
        5,
    )
# Lantern, bronze bell and coiled line with a bolstered canvas pocket.
w = group("Lamp")
p = light - 0.167 * Z
ring(light - 0.041 * Z, 0.064 * X, 0.057 * Z, 0.006, w, brass)
tube(lambda t: p - 0.097 * Z + t * 0.181 * Z, 0.058, w, fire, 7, 16)
for j in range(8):
    d = 0.069 * (cos(j * tau / 8) * X + sin(j * tau / 8) * Y)
    arc([p + d - 0.109 * Z, p + d + 0.092 * Z], 0.005, w, tar, 3, 5)
for j in sides:
    oval(p + 0.101 * j * Z, 0.074 * X, 0.074 * Y, 0.029 * Z, tar, w)
    ring(p + 0.089 * j * Z, 0.082 * X, 0.082 * Y, 0.007, w, brass)
    ring(p + 0.066 * j * Z, 0.071 * X, 0.071 * Y, 0.003, w, gold)
w = group("Bell")
p = V((-0.134, -0.237, 1.169))
arc([p, p - 0.086 * Z], 0.011, w, tar)
tube(
    lambda t: p - 0.083 * Z - 0.077 * t * Z,
    lambda t: 0.019 + 0.044 * t * t,
    w,
    brass,
    16,
    13,
)
bead(p - 0.168 * Z, 0.017, w, gold)
w = group("Line")
p = V((0.22, -0.131, 1.104))
oval(
    p - 0.047 * Z + 0.039 * F,
    0.096 * X,
    0.042 * Y,
    0.121 * Z,
    panel,
    w,
    15,
    11,
    uv(279, 294),
)
arc(
    [p - 0.087 * X + 0.103 * F, p + 0.101 * F - 0.041 * Z, p + 0.076 * X + 0.088 * F],
    0.013,
    w,
    reed,
)
bead(p + 0.114 * F - 0.037 * Z, 0.013, w, brass)
for j in range(4):

    def coil(t):
        a = t * tau
        return p + V(
            (
                0.077 + 0.069 * sin(a) + 0.013 * j,
                0.017 + 0.031 * cos(a),
                -0.189 + 0.211 * cos(a) - 0.012 * j,
            )
        )

    tube(coil, 0.013, w, reed, 43, 6)
mesh.finish("Upstream Passage")
counts = dict(Idle=116, Move=42, Attack=86, Hit=28, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    walk = float(name == "Move")
    raisehand = cue(1, 14, 24, 39)
    wind = cue(7, 25, 29, 44)
    strike = cue(26, 44, 47, 68)
    recoil = cue(47, 59, 65, 82)
    hit = beat("Hit", 0, 0.168, 0.277, 0.671)
    back = beat("Hit", 0.26, 0.518, 0.614, 0.952)
    look = beat("Idle", 0.121, 0.286, 0.544, 0.793)
    cry = beat("Victory", 0.028, 0.34, 0.616, 0.971)
    tug = beat("Victory", 0.212, 0.398, 0.501, 0.791)
    kneel = beat("Yield", 0.041, 0.816)
    drop = beat("Yield", 0.327, 0.926)
    b = sin(p)
    shift = V(
        (
            0.013 * b
            + 0.041 * walk * sin(p)
            + 0.039 * raisehand
            - 0.071 * strike
            - 0.076 * hit,
            0.018 * cos(p)
            + 0.114 * wind
            - 0.221 * strike
            + 0.093 * hit
            - 0.059 * kneel,
            -0.017
            + 0.011 * b
            - 0.042 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.069 * wind
            - 0.094 * strike
            - 0.068 * hit
            - 0.163 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.215 * cos(phase) * Y + 0.132 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.171 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                -0.051
                - 0.083 * walk
                + 0.11 * walk * cos(phase)
                - 0.157 * strike
                + 0.117 * wind
                - 0.241 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.027
                    + 0.019 * sin(2 * p)
                    + 0.119 * walk
                    + 0.134 * hit
                    + 0.113 * kneel
                ),
            ),
            0.091 * kneel * Z,
        )
    key("Hem", Q(X, 0.053 * b - 0.074 * walk - 0.21 * hit - 0.196 * kneel))
    turn = Q(
        Z,
        0.043 * b
        + 0.116 * walk * cos(p)
        + 0.268 * wind
        - 0.319 * strike
        + 0.129 * recoil
        - 0.231 * hit
        + 0.144 * look,
    ) @ Q(
        X,
        0.02 * cos(p)
        + 0.064 * walk
        - 0.114 * wind
        + 0.281 * strike
        - 0.168 * hit
        + 0.138 * back
        + 0.319 * kneel
        - 0.074 * cry,
    )
    key("Chest", turn)
    gaze = Q(
        Z,
        0.043
        + 0.123 * b
        + 0.279 * look
        - 0.276 * wind
        + 0.249 * strike
        - 0.212 * back
        - 0.33 * cry,
    ) @ Q(
        X,
        -0.139
        + 0.041 * cos(2 * p)
        + 0.14 * look
        - 0.156 * wind
        + 0.019 * strike
        + 0.179 * hit
        - 0.208 * cry
        + 0.122 * tug
        + 0.387 * drop,
    )
    key("Head", gaze)
    for s in sides:
        key(
            f"Hair.{s}",
            Q(
                X,
                0.071 * sin(p + s)
                + 0.143 * walk
                - 0.214 * wind
                + 0.181 * strike
                + 0.213 * hit
                - 0.068 * drop,
            ),
        )
        key(
            f"Rush.{s}",
            turn.inverted()
            @ Q(
                X,
                0.038 * sin(p + s)
                + 0.146 * walk
                - 0.273 * wind
                + 0.248 * strike
                + 0.207 * hit
                - 0.071 * drop,
            )
            @ Q(Y, -s * (0.062 + 0.078 * wind + 0.126 * hit + 0.104 * drop)),
            0.069 * drop * Z,
        )
        key(
            f"Skirt.{s}",
            Q(
                X,
                0.053 * sin(2 * p + s)
                + 0.124 * walk
                - 0.103 * strike
                + 0.276 * recoil
                + 0.228 * back,
            ),
        )
    key(
        "Bell",
        Q(X, 0.077 * b - 0.156 * walk + 0.118 * wind - 0.273 * strike + 0.169 * hit),
    )
    key(
        "Lamp",
        Q(
            X,
            -0.08
            + 0.072 * b
            - 0.186 * walk
            - 0.311 * wind
            + 0.187 * strike
            - 0.317 * hit
            - 0.212 * kneel,
        )
        @ Q(Y, 0.119 * sin(p) - 0.107 * strike),
    )
    key(
        "Line",
        Q(
            X,
            -0.136
            + 0.082 * sin(p)
            + 0.123 * walk * cos(p)
            + 0.243 * wind
            - 0.317 * strike
            + 0.164 * recoil
            - 0.267 * hit
            - 0.111 * drop,
        ),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            pos = (
                h
                + V((-0.073, 0.142, 0.112)) * hit
                + V((-0.031, 0.193 * cos(p), 0.048)) * walk
                + V((0.107, -0.189, 0.355)) * wind
                + V((-0.184, 0.178, 0.161)) * strike
                + V((0.027, -0.212, 0.463)) * cry
                + V((0.092, -0.147, 0.154)) * kneel
            )
            rot = Q(X, -0.131 - 0.82 * wind - 1.308 * cry + 0.224 * hit - 0.419 * kneel)
        else:
            rot = (
                Q(Z, -0.091 * b - 0.28 * strike + 0.239 * wind - 0.452 * recoil)
                @ Q(
                    X,
                    -0.053
                    + 0.04 * b
                    + 0.189 * walk * cos(p)
                    + 0.414 * wind
                    - 1.193 * strike
                    - 0.327 * recoil
                    + 0.126 * hit
                    - 0.311 * tug
                    - 0.273 * kneel,
                )
                @ Q(
                    Y,
                    0.037 * cos(p)
                    + 0.072 * walk
                    - 0.083 * wind
                    - 0.098 * hit
                    - 0.079 * cry,
                )
            )
            point = (
                grip
                + V((0.023, -0.136 * cos(p), 0.051 * max(0, sin(p)))) * walk
                + V((0.142, 0.106, 0.189)) * wind
                + V((-0.111, -0.508, -0.027)) * strike
                + V((0.076, 0.054, 0.134)) * recoil
                + V((0.064, 0.037, 0.047)) * hit
                + V((-0.046, -0.049, 0.228)) * cry
            )
            point.z = max(point.z + shift.z, 0.031 - (rot @ (foot - grip)).z) - shift.z
            pos = point - rot @ (grip - h)
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.457 + Y * 0.362 - Z * 0.779
        )
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    for i in range(4):
        key(
            f"Finger.{i}",
            Q(
                Y,
                -0.193
                - 0.078 * i
                - 0.081 * cos(2 * p + i)
                - 0.436 * wind
                - 0.379 * hit
                - 0.249 * kneel
                + 0.171 * cry,
            ),
        )
    key("Pole", Q())
    key("Ferrule", Q())
    key(
        "Frond",
        Q(
            X,
            0.169 * sin(2 * p)
            + 0.364 * walk
            - 0.381 * wind
            + 0.639 * strike
            - 0.41 * recoil
            + 0.22 * hit,
        ),
    )


bake(rig, tuple(counts.values()), pose)
