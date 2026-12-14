"""Iress Pike • Thaw Witness. Blender 4.3 -- model.glb."""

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
    "Iress Pike", bpy.data.armatures.new("Thaw Witness")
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
rng = random.Random(774134)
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
    hip = V((s * 0.119, 0, 1.05))
    knee = V((s * 0.149, -0.058, 0.578))
    ankle = V((s * 0.184, 0.023 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.221, 0, 1.638))
    elbow = V((s * 0.309, 0.019, 1.346))
    wrist = V((s * 0.406, -0.118, 1.109))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.172 * s * X, chest + 0.231 * s * X - 0.557 * Z, "Root")
    for j in range(4):
        p = wrist - 0.091 * Z + 0.017 * s * X + (0.037 - 0.023 * j) * F
        joint(f"Finger.{s}.{j}", p, p - 0.088 * Z, f"Hand.{s}")
pack = V((0.141, 0.241, 1.531))
bell = V((0.432, 0.179, 1.461))
joint("Pack", pack, pack + 0.251 * Z, "Chest")
joint("Bell", bell, bell - 0.182 * Z, "Pack")
joint("Clapper", bell - 0.174 * Z, bell - 0.236 * Z, "Bell")
joint("Braid", V((-0.091, -0.074, 1.759)), V((-0.173, -0.227, 1.341)), "Chest")
joint("Veil", head - 0.094 * X + 0.017 * Y, head - 0.359 * X - 0.822 * Z, "Head")
joint("Book", V((-0.202, -0.213, 1.174)), V((-0.242, -0.253, 0.818)), "Root")
joint("Kerchief", V((0.089, -0.225, 1.142)), V((0.174, -0.285, 0.623)), "Root")
joint("Flower", bell, bell + 0.138 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Blossom",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-iress_pike_thaw_witness.webp",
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


skin = finish("Windburn", (0.291, 0.166, 0.129), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Chestnut", (0.047, 0.029, 0.021), rough=0.728)
silver = finish("Salt ash", (0.542, 0.488, 0.437), rough=0.735)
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
ash = finish("Mousy grey", (0.087, 0.076, 0.063), 0.078, 0.692)
sage = finish("Eel reed", (0.093, 0.092, 0.032), 0.059, 0.682)
olive = finish("Lesser rush", (0.047, 0.061, 0.021), 0.083, 0.622)
wood = finish("Split oak", (0.119, 0.077, 0.051), 0.141, 0.418)
glass = finish("Still water", (0.612, 0.711, 0.731), 0.892, 0.111)
fire = finish("Thaw flower", (1, 0.718, 0.239), 0.073, 0.238, 1.236)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    1,
    0.832,
    0.459,
    1,
)
tin = finish("Tarnished cup", (0.387, 0.317, 0.242), 0.711, 0.314)
copper = finish("Red copper", (0.437, 0.179, 0.084), 0.748, 0.238)
chalk = finish("Salt crust", (0.663, 0.607, 0.514), 0.171, 0.45)
petal = finish("Hawthorn", (0.881, 0.629, 0.476), 0.04, 0.511)
leaf = finish("Olive", (0.096, 0.108, 0.033), 0.091, 0.553)
oak = finish("Bleached oak", (0.456, 0.342, 0.239), 0.123, 0.582)


def uv(x, y):
    return (x / 480, 1 - y / 720)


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
mm = 0.000514


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-279, 0.1, -111, 0.1),
    (-264, 51, -129, 69),
    (-242, 99, -89, 119),
    (-201, 136, -58, 171),
    (-161, 148, -36, 191),
    (-113, 158, -17, 202),
    (-74, 171, -8, 213),
    (-31, 181, 6, 221),
    (0, 174, 17, 217),
    (58, 177, 19, 231),
    (116, 172, 21, 219),
    (176, 161, 29, 201),
    (228, 131, 37, 157),
    (264, 84, 41, 108),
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
    f = -25 * g(x - 113, z + 59, 64, 51) + 14 * g(x - 122, z + 142, 56, 47)
    f += 25 * g(x - 79, z - 3, 57, 31) - 24 * g(x - 77, z - 43, 64, 27)
    f -= (
        23 * g(x, z - 21, 25, 64)
        + 34 * g(x, z + 31, 25, 59)
        + 44 * g(x, z + 78, 28, 35)
    )
    f -= 23 * g(x - 33, z + 95, 16, 19) + 18 * g(x, z + 102, 14, 16)
    f += 10 * g(x - (46 - (z + 96) * 0.49), z + 138, 7, 42)
    f -= 19 * g(x, z + 148, 78, 43) + 5 * g(x - 11, z + 118, 5, 16)
    f += 8 * g(x, z + 197, 53, 12) - 16 * g(x, z + 236, 55, 29)
    f += 3 * g(x - 88, z + 37 + 0.004 * (x - 74) ** 2, 42, 6) + 4 * g(
        x - 146, z - 15, 25, 4
    )
    f += 4 * g(x - 12, z - 56, 5, 21)
    for j in range(3):
        f += 3.65 * g(x, z - 78 - j * 23 - 0.001 * x * x, 94, 3.4)
    return (
        f
        + 3 * g(x - 84, z + 52, 43, 5)
        + 5 * g(x - 87, z + 149, 9, 31)
        + 3 * g(x - 109, z + 71, 19, 6)
    )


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
px = (239 + 0.139 * x + 0.006 * z) * aw / 480
py = (44 - 0.142 * z + 0.000025 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(822).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.574, 0.44, 0.38])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.674 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(97):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Late frost", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Iress • Thaw linen", width=W, height=D)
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
oval(head - 0.207 * Z, 0.073 * X, 0.071 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (42 + 79 * u),
            -3 - 2 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Iress iris " + str(s), width=192, height=64)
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
                        (0.211 + tint, 0.142 + tint, 0.093 + tint)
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


def blossom(p, d, r, w, mat):
    d = d.normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    for j in range(5):
        theta = tau * j / 5
        u = cos(theta) * a + sin(theta) * b
        v = d.cross(u)
        oval(
            p + r * 0.627 * u,
            r * (0.538 * u + 0.14 * d),
            r * 0.361 * v,
            0.126 * r * d,
            mat,
            w,
            9,
            6,
        )
    oval(p + 0.121 * r * d, 0.271 * r * a, 0.271 * r * b, 0.24 * r * d, gold, w, 12, 7)


oval(head + 0.071 * Y + 0.027 * Z, 0.101 * X, 0.067 * Y, 0.124 * Z, hair, H, 24, 17)
for s in sides:
    for i in range(163):
        p = head + V((s * rand(0.008, 0.027), rand(-0.061, 0.087), rand(0.136, 0.153)))
        q = head + V((s * rand(0.091, 0.119), rand(-0.089, 0.073), rand(0.041, 0.112)))
        r = head + V((s * rand(0.087, 0.119), rand(0.061, 0.129), rand(-0.138, -0.034)))

        def lock(t):
            return path(
                [p, p + 0.052 * s * X + 0.006 * Z, q, q + 0.039 * Y - 0.044 * Z, r], t
            ) + 0.007 * V((sin(17 * t + i), cos(18 * t + i), cos(15 * t + i)))

        tube(
            lock,
            lambda t: 0.009 * (1.043 - t) ** 0.661,
            H,
            rng.choice((hair, brow, ash, ash, silver if i % 23 == 2 else hair)),
            16,
            4,
        )
    p = head + 0.099 * s * X - 0.049 * Z
    ring(p - 0.014 * Z, 0.011 * X, 0.019 * Z, 0.003, H, brass)
    bead(p - 0.032 * Z, 0.008, H, pearl)
# A single hawthorn flower over the gathered temple
p = head - 0.119 * X + 0.081 * F + 0.083 * Z
for i in range(7):
    d = V((-0.668 - 0.213 * sin(i), 0.123, cos(i * 1.14))).normalized()
    oval(p + 0.043 * d, 0.047 * d, 0.014 * Y, 0.019 * d.cross(Y), leaf, H, 10, 6)
blossom(p + 0.012 * F, F - 0.43 * X, 0.037, H, petal)
# Long locks across the nape end in the shadow of the scarf.
nap = random.Random(8422)
for j in range(81):
    a = nap.uniform(-1.23, 1.23)
    q = head + 0.109 * sin(a) * X + (0.067 + 0.073 * cos(a)) * Y + 0.048 * Z
    p = head + 0.068 * Y + 0.124 * Z
    d = nap.uniform(0.151, 0.248)

    def fall(t):
        return path(
            [
                p,
                p.lerp(q, 0.56) + 0.024 * Z,
                q,
                q + 0.011 * Y - 0.423 * d * Z,
                q - 0.009 * Y - d * Z,
            ],
            t,
        ) + V(
            (0.009 * sin(j + t * 16), 0.009 * cos(j + t * 15), 0.006 * sin(j + t * 17))
        )

    tube(
        fall,
        lambda t: 0.012 * (1.031 - t) ** 0.641,
        H,
        nap.choice((hair, ash, brow, hair)),
        15,
        4,
    )

fabric = finish("Blackthorn", (0.058, 0.049, 0.038), rough=0.724)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Thaw • cross weave", width=512, height=512)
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
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.202, 0.148, 0.184)), 0, 1)
image.pixels.foreach_set(pix.ravel())
image.pack()
node = canvas.nodes.new("ShaderNodeTexImage")
node.image = image
canvas.links.new(node.outputs[0], canvas.nodes["Principled BSDF"].inputs["Base Color"])

B = group("Root")


def beadset(c, w, r, mat):
    oval(c, r * X, r * Y, r * Z, mat, w, 12, 8)


def tunic(u, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.206, 0.179, 0.981),
            (0.234, 0.186, 1.079),
            (0.19, 0.16, 1.213),
            (0.193, 0.157, 1.332),
            (0.216, 0.189, 1.469),
            (0.229, 0.158, 1.574),
            (0.18, 0.117, 1.641),
            (0.073, 0.076, 1.709),
        ],
        u,
    )
    d = 0.007 * sin(21 * a + 3 * u) + 0.005 * sin(16 * a - 9 * u)
    return (
        V(((x + d) * sin(a), -(y + d) * cos(a), z)),
        mix("Root", "Chest", ease((u - 0.181) / 0.246)),
        uv(240 + 14 * sin(a), 216 - 48 * u),
    )


grid(37, 72, tunic, panel)
oval(V((0, -0.019, 1.739)), 0.074 * X, 0.08 * Y, 0.159 * Z, skin, torso)
for s in sides:
    arc(
        [
            V((s * 0.063, -0.034, 1.869)),
            V((s * 0.05, -0.068, 1.799)),
            V((s * 0.012, -0.091, 1.713)),
        ],
        lambda t: 0.005 * sin(pi * t) + 0.005,
        torso,
        skin,
        13,
        8,
    )
    for j in range(3):

        def tail(u, v):
            a = s * (0.044 + 0.097 * j + v * (3.126 - 0.166 * j))
            d = 0.014 * sin(36 * v + 4 * u) + 0.011 * cos(57 * v + u)
            h = (
                [0.788, 0.683, 0.611][j]
                + 0.044 * cos(11 * v + j)
                + 0.043 * sin(4 * v + s)
                + 0.011 * cos(46 * v + s)
            )
            x = 0.225 + 0.178 * u + 0.026 * j + d
            y = 0.193 + 0.124 * u + 0.036 * j + d
            return (
                V((x * sin(a), -y * cos(a), 1.145 - u * h)),
                mix("Root", f"Fold.{s}", ease(u / 0.442)),
                (
                    (v, u)
                    if not j
                    else uv([0, 164, 219][j] + 21 * sin(tau * v) + 7 * s, 405 + 85 * u)
                ),
            )

        grid(38, 81, tail, panel if j else fabric, s > 0)
        for i in range(61):
            q, w, _ = tail(1, i / 60)
            arc(
                [q, q - 0.011 * Z, q + 0.004 * X - rand(0.018, 0.051) * Z],
                lambda t: 0.003 * (1.019 - t),
                w,
                rng.choice((linen, tar, reed)),
                4,
                4,
            )
        tube(lambda t: tail(0.987, t)[0], 0.005, w, reed, 84, 4)

    def cap(t, v):
        a = tau * v
        return (
            V(
                (
                    s * (0.211 + 0.108 * t) + (0.094 + 0.038 * t) * cos(a),
                    (0.142 + 0.019 * t) * sin(a),
                    1.684 - 0.166 * t + 0.014 * sin(13 * a) * t + 0.058 * cos(a) * s,
                )
            ),
            mix("Chest", f"Arm.{s}", ease((t + 0.186) / 1.177)),
            (v, t),
        )

    grid(16, 51, cap, fabric, True)
    for j in range(41):
        p, w, _ = cap(1, j / 41)
        arc(
            [p, p - 0.021 * Z, p - rand(0.021, 0.047) * Z + 0.007 * s * X],
            lambda t: 0.003 * (1.06 - t),
            w,
            linen,
            4,
            4,
        )
    for j in range(4):
        p, w, _ = cap(0.33 + 0.134 * j, 0.738 + 0.042 * s * sin(j * 4))
        blossom(p + 0.009 * F, F, 0.016, w, petal)

    def shawl(t, v):
        a = s * (0.131 + 0.569 * t + 1.94 * v)
        return (
            V(
                (
                    (0.124 + 0.216 * t) * sin(a),
                    -(0.175 + 0.044 * t) * cos(a),
                    1.705 - 0.341 * t + 0.087 * sin(a * s) - 0.048 * cos(a),
                )
            ),
            torso,
            (v, t),
        )

    grid(28, 49, shawl, fabric, s > 0)
    tube(lambda t: shawl(1, t)[0], 0.008, torso, tar, 46, 5)
for j in range(3):
    ring(
        V((0, 0, 1.705 + 0.016 * j)),
        (0.136 - 0.009 * j) * X,
        (0.126 - 0.008 * j) * Y,
        0.021,
        torso,
        fabric,
    )
arc(
    [
        V((0.14, -0.051, 1.723)),
        V((0.091, -0.195, 1.537)),
        V((-0.149, -0.226, 1.226)),
        V((-0.198, -0.217, 1.145)),
    ],
    0.019,
    torso,
    tar,
)
for j in range(5):

    def bind(t):
        a = tau * t
        return V(
            (
                (0.229 - 0.005 * j) * sin(a),
                -(0.201 - 0.004 * j) * cos(a),
                1.071 + 0.038 * j + 0.034 * sin(a + j * 3.2),
            )
        )

    tube(bind, 0.026, B, tar if j < 3 else reed, 49, 8)
p = V((0, -0.221, 1.166))
arc(
    [
        p + V((x, 0, z))
        for x, z in [
            (-0.041, -0.031),
            (0.041, -0.031),
            (0.041, 0.031),
            (-0.041, 0.031),
            (-0.041, -0.031),
        ]
    ],
    0.005,
    B,
    tin,
    19,
    6,
)
arc([p, p + 0.032 * Z], 0.003, B, brass)
# The messenger harness sits just under the shawl
for s in sides:

    def strap(t):
        return path(
            [
                V((s * 0.121, 0.211, 1.394)),
                V((s * 0.171, 0.186, 1.684)),
                V((s * 0.176, -0.013, 1.732)),
                V((s * 0.182, -0.171, 1.592)),
                V((s * 0.141, -0.195, 1.37)),
                V((s * 0.181, -0.107, 1.154)),
            ],
            t,
        )

    grid(
        38,
        7,
        lambda t, v: (
            strap(t) + 0.047 * (v - 0.5) * X,
            torso,
            uv(267 + 8 * v, 131 + 51 * t),
        ),
        panel,
    )
    for h in [-1, 1]:
        tube(lambda t: strap(t) + h * 0.024 * X, 0.004, torso, reed, 36, 6)
    ring(strap(0.693) + 0.006 * F, 0.028 * X, 0.022 * Z, 0.004, torso, tin)


# Braid winds over the free shoulder
def plait(u):
    return path(
        [
            head - 0.092 * X + 0.067 * Y,
            head - 0.121 * X - 0.172 * Z + 0.106 * F,
            V((-0.141, -0.213, 1.592)),
            V((-0.156, -0.256, 1.399)),
            V((-0.177, -0.208, 1.185)),
        ],
        u,
    )


for j in range(3):
    tube(
        lambda t: plait(t)
        + 0.019 * (X * sin(tau * (9 * t + j / 3)) + Y * cos(tau * (9 * t + j / 3))),
        lambda t: 0.023 - 0.011 * t,
        lambda t: mix("Chest", "Braid", ease(t / 0.415)),
        [hair, ash, brow][j],
        111,
        7,
    )
for t in [0.453, 0.602, 0.708, 0.864, 0.951]:
    ring(plait(t), 0.037 * X, 0.038 * Y, 0.006, group("Braid"), brass)
# Three tiers of gathered, embroidered wedding linen
for j in range(3):

    def veil(u, v):
        d = 0.018 * sin(13 * v * pi + 4 * u) + 0.012 * sin(9 * pi * v - 3 * u)
        return (
            head
            + V(
                (
                    -0.092 - (0.149 + 0.072 * j) * u + d - 0.033 * sin(pi * u),
                    0.057 + v * 0.091 + (v - 0.512) * u * 0.411 - 0.077 * sin(pi * u),
                    0.097 - u * (0.339 + 0.249 * j + 0.061 * sin(7 * v)) - 0.049 * v,
                )
            ),
            mix("Head", "Veil", ease(u / 0.276)),
            uv(161 + 11 * cos(v * tau) - 7 * j, 112 + 63 * u),
        )

    grid(28, 64, veil, panel)
    for i in range(2):
        tube(
            lambda t: veil(0.941 + 0.052 * i, t)[0],
            0.004,
            group("Veil"),
            [brass, linen][i],
            64,
            4,
        )
    for i in range(11):
        p, w, _ = veil(0.926, i / 11)
        bead(p - 0.005 * X, 0.008, w, reed)


# Sash, loose kerchief and brass loupe
def linenfold(t, v):
    return (
        V(
            (
                0.097 + 0.051 * t + 0.109 * (v - 0.5),
                -0.247 - 0.199 * t + 0.019 * sin(17 * v + 4 * t),
                1.138 - (0.446 + 0.092 * v) * t,
            )
        ),
        group("Kerchief"),
        uv(255 + 13 * v, 328 + 119 * t),
    )


grid(31, 24, linenfold, panel, True)
ring(V((0.048, -0.259, 1.086)), 0.036 * X, 0.036 * Z, 0.007, B, brass)
oval(V((0.048, -0.259, 1.086)), 0.035 * X, 0.012 * Y, 0.035 * Z, glass, B)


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
        [0.113, 0.11, 0.101, 0.101, 0.1, 0.092, 0.084, 0.071, 0.066],
        lambda u, v: uv(157 + 11 * sin(tau * v), 575 + 65 * u),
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
        [0.091, 0.102, 0.098, 0.093, 0.091, 0.074, 0.061, 0.051, 0.039],
        lambda u, v: uv(
            (327 + 13 * u if u < 0.564 else 325 + 9 * u) + 9 * sin(tau * v),
            (225 + 32 * u if u < 0.564 else 263 + 29 * u),
        ),
    )
    textile(a, 0.084 * X, 0.109 * Y, 0.094 * Z, group(upper), (297, 161))
    for j in [0.462, 0.517, 0.59]:
        tube(
            lambda v: sleeve(j + 0.011 * sin(v * tau * 4 + j * 27), v),
            0.017,
            sw(j),
            panel,
            29,
            8,
            lambda t, v: uv(121 + 13 * v, 249 + 9 * t),
        )
    for j in range(9):
        tube(
            lambda v: sleeve(0.733 + 0.029 * j + 0.017 * sin(tau * v + j), v),
            0.008,
            sw(0.733 + 0.029 * j),
            [reed, tar, wood][j % 3],
            25,
            6,
        )
    for j in [0.537, 0.611, 0.682, 0.834, 0.921]:
        tube(
            lambda t: leg(j + 0.033 * s * cos(tau * t + j * 19), t),
            0.011,
            lw(j),
            tar,
            32,
            7,
        )
    hand = group(f"Hand.{s}")
    oval(h - 0.046 * Z, 0.037 * X, 0.057 * Y, 0.081 * Z, skin, hand, 19, 11)
    arc(
        [
            h - 0.012 * s * X - 0.014 * Z,
            h - 0.028 * s * X + 0.041 * F - 0.056 * Z,
            h - 0.041 * s * X + 0.066 * F - 0.091 * Z,
            h - 0.048 * s * X + 0.071 * F - 0.112 * Z,
        ],
        lambda u: 0.017 - 0.007 * u,
        hand,
        skin,
        17,
        8,
    )
    for i in range(4):
        p = h - 0.091 * Z + 0.017 * s * X + (0.037 - 0.023 * i) * F
        length = [0.089, 0.098, 0.091, 0.078][i]
        w = group(f"Finger.{s}.{i}")

        def digit(t):
            return (
                p - 0.031 * s * X * t * t - t * length * Z + 0.013 * (1.5 - i) * F * t
            )

        tube(
            digit, lambda u: 0.0121 + 0.0011 * cos(13 * u) - 0.0027 * u, w, skin, 14, 9
        )
        oval(digit(1), 0.009 * X, 0.009 * Y, 0.01 * Z, skin, w, 9, 6)
        oval(
            digit(0.897) + 0.009 * s * X, 0.002 * X, 0.006 * Y, 0.009 * Z, reed, w, 8, 6
        )
        if i == 2:
            ring(p - 0.024 * Z, 0.013 * X, 0.012 * Y, 0.0025, w, brass, 12, 5)


def box(c, x, y, z, w, m):
    for a, b, d in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda t, v: (c + s * d + (2 * v - 1) * a + (2 * t - 1) * b, w, (v, t)),
                m,
                s < 0,
            )


w = group("Pack")
box(pack - 0.217 * Z, 0.238 * X, 0.118 * Y, 0.229 * Z, w, wood)
# The oak stave ends show below a woven cradle and three crossed thongs
for j in range(4):
    p = pack + (0.125 * j - 0.178) * X + 0.134 * Y - 0.343 * Z
    blockwidth = 0.041 + 0.004 * sin(j)
    box(p, blockwidth * X, 0.023 * Y, 0.103 * Z, w, oak)
    bead(p + 0.025 * Y - 0.052 * Z, 0.013, w, brass)
for j in range(6):
    p = pack - 0.44 * Z + 0.026 * j * Z
    arc(
        [
            p - 0.247 * X - 0.051 * Y,
            p - 0.238 * X + 0.154 * Y,
            p + 0.23 * X + 0.154 * Y,
            p + 0.243 * X - 0.07 * Y,
        ],
        0.014,
        w,
        reed if j % 2 else tar,
        32,
        6,
    )
for s in sides:
    q = pack + 0.141 * Y
    arc(
        [
            q - 0.227 * s * X + 0.013 * Z,
            q + 0.021 * Y - 0.119 * Z,
            q + 0.216 * s * X - 0.291 * Z,
        ],
        0.017,
        w,
        tar,
    )
    arc(
        [
            q + 0.207 * s * X + 0.067 * Z,
            q + 0.199 * s * X - 0.293 * Z,
            q + 0.204 * s * X - 0.423 * Z,
        ],
        0.015,
        w,
        wood,
    )
    ring(q + 0.202 * s * X - 0.288 * Z, 0.034 * X, 0.022 * Z, 0.005, w, brass)
for j in range(4):
    axis = Q(Y, 0.081 * j - 0.044)
    x = axis @ X
    z = axis @ Z
    h = [0.293, 0.371, 0.341, 0.267][j]
    c = pack + X * (-0.171 + 0.127 * j) + Y * 0.097
    box(c + z * (h - 0.226) / 2, 0.059 * x, 0.024 * Y, 0.5 * (h + 0.226) * z, w, oak)
    for i in range(2):
        q = c + z * (h + 0.027)
        grid(
            8,
            1,
            lambda t, v: (
                q
                + 0.024 * (1 - 2 * i) * Y
                + 0.058 * (2 * v - 1) * (1 - t) * x
                + 0.069 * (t - 0.405) * z,
                w,
                (v, t),
            ),
            oak,
            i == 1,
        )
        for s in sides:
            arc(
                [
                    c + 0.024 * Y * (1 - 2 * i) + s * 0.058 * x - 0.166 * z,
                    c + 0.024 * Y * (1 - 2 * i) + s * 0.058 * x + h * z,
                ],
                0.004,
                w,
                reed,
                4,
                5,
            )
        # Ink a different count of leaf pairs on each board face
        q = c + (h - 0.091) * z + 0.027 * (1 - 2 * i) * Y
        arc([q, q + 0.116 * z], 0.004, w, tar, 8, 6)
        for k in range(j + 2):
            for s in sides:
                a = q + (0.091 * k / (j + 2)) * z
                arc(
                    [a, a + 0.023 * s * x + 0.013 * z, a + 0.032 * s * x + 0.031 * z],
                    0.0042,
                    w,
                    tar,
                    6,
                    5,
                )
    for s in sides:
        arc([c + 0.058 * x * s + h * z, c + (h + 0.067) * z], 0.024, w, oak, 6, 8)
for j in range(2):
    q = pack + V((0.026, 0.042, 0.026 + 0.116 * j))
    arc(
        [
            q - 0.26 * X,
            q - 0.243 * X + 0.112 * Y,
            q + 0.237 * X + 0.113 * Y,
            q + 0.269 * X,
            q + 0.233 * X - 0.106 * Y,
            q - 0.236 * X - 0.098 * Y,
            q - 0.26 * X,
        ],
        0.024,
        w,
        tar,
        52,
        9,
    )
    for i in range(7):
        bead(q + 0.142 * Y + 0.073 * (i - 3) * X, 0.009, w, brass)
arc([pack + 0.233 * X, pack + 0.293 * X + 0.034 * Z, bell], 0.011, w, reed)
q = group("Bell")
for j in range(8):
    a = j * tau / 8
    ring(bell - 0.019 * j * Z, 0.018 * X, 0.016 * Z, 0.004, q, brass, 13, 5)
p = bell - 0.183 * Z
oval(p, 0.066 * X, 0.066 * Y, 0.081 * Z, brass, q, 22, 17)
for j in range(3):
    ring(p + 0.026 * (1 - j) * Z, 0.063 * X, 0.063 * Y, 0.007, q, tin)
    for i in range(12):
        a = tau * i / 12
        bead(
            p + 0.066 * (X * cos(a) + Y * sin(a)) + 0.014 * (1 - 2 * j) * Z,
            0.008,
            q,
            tar,
        )
beadset(p - 0.091 * Z, group("Clapper"), 0.023, gold)
# A bound flower press
w = group("Book")
p = V((-0.229, -0.338, 0.969))
box(p, 0.087 * X, 0.039 * Y, 0.141 * Z, w, linen)
for s in sides:
    box(p + 0.044 * s * Y, 0.093 * X, 0.008 * Y, 0.149 * Z, w, wood)
arc([p - 0.087 * X - 0.146 * Z, p - 0.087 * X + 0.146 * Z], 0.051, w, tar)
arc([p - 0.12 * X + 0.061 * F, p + 0.096 * X + 0.061 * F], 0.015, w, tar)
blossom(p + 0.064 * F, F, 0.044, w, petal)
arc([p + 0.064 * F, p + 0.047 * X + 0.064 * F - 0.087 * Z], 0.004, w, reed)
# The broken frost flowers in a ring under the target
w = group("Flower")
ring(bell, 0.573 * X, 0.573 * Y, 0.009, w, fire, 52, 7)
for i in range(15):
    a = tau * i / 15
    d = cos(a) * X + sin(a) * Y
    p = bell + (0.376 + 0.129 * cos(7 * a)) * d
    b = p + (0.132 + 0.197 * abs(sin(4 * a))) * Z + 0.038 * d
    arc([p, p + 0.061 * Z - 0.079 * d, b], lambda t: 0.015 - 0.007 * t, w, fire, 11, 7)
    blossom(b, Z + 0.618 * d, 0.073, w, petal)
mesh.finish("Thaw Witness")
counts = dict(Idle=114, Move=44, Attack=92, Hit=28, Victory=108, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    walk = float(name == "Move")
    gather = cue(2, 21, 26, 39)
    pour = cue(26, 42, 56, 78)
    recoil = cue(51, 63, 69, 87)
    hit = beat("Hit", 0, 0.174, 0.263, 0.649)
    back = beat("Hit", 0.251, 0.521, 0.66, 0.913)
    look = beat("Idle", 0.101, 0.358, 0.614, 0.861)
    cry = beat("Victory", 0.061, 0.384, 0.642, 0.934)
    kneel = beat("Yield", 0.049, 0.804)
    drop = beat("Yield", 0.359, 0.978)
    b = sin(p)
    shift = V(
        (
            0.016 * b
            + 0.044 * walk * sin(p)
            - 0.041 * gather
            + 0.113 * pour
            - 0.072 * hit,
            0.017 * cos(p) + 0.138 * gather - 0.212 * pour + 0.09 * hit - 0.06 * kneel,
            -0.013
            + 0.009 * b
            - 0.045 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.061 * gather
            - 0.083 * pour
            - 0.081 * hit
            - 0.14 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.229 * cos(phase) * Y + 0.149 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.211 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                -0.041
                - 0.094 * walk
                + 0.111 * walk * cos(phase)
                - 0.164 * pour
                + 0.117 * gather
                - 0.214 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.058
                    + 0.026 * sin(2 * p)
                    + 0.156 * walk
                    + 0.137 * hit
                    + 0.14 * kneel
                ),
            ),
            (0.187 * kneel + 0.043 * pour) * Z,
        )
    turn = Q(
        Z,
        0.043 * b
        + 0.106 * walk * cos(p)
        - 0.331 * gather
        + 0.383 * pour
        - 0.143 * recoil
        - 0.259 * hit
        + 0.151 * look,
    ) @ Q(
        X,
        0.022 * cos(p)
        + 0.067 * walk
        - 0.107 * gather
        + 0.247 * pour
        - 0.164 * hit
        + 0.128 * back
        + 0.334 * kneel
        - 0.151 * cry,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.064
            + 0.131 * b
            + 0.304 * look
            + 0.214 * gather
            - 0.362 * pour
            - 0.184 * back
            + 0.235 * cry,
        )
        @ Q(
            X,
            -0.196
            + 0.047 * cos(2 * p)
            + 0.158 * look
            + 0.117 * gather
            + 0.036 * pour
            + 0.168 * hit
            - 0.191 * cry
            + 0.393 * drop,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.022 * b
            - 0.044 * walk * cos(2 * p)
            - 0.034 * gather
            + 0.053 * pour
            + 0.057 * hit,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            0.131 * b
            + 0.354 * walk * cos(2 * p)
            - 0.437 * gather
            + 0.494 * pour
            - 0.246 * hit
            + 0.327 * cry,
        )
        @ Q(Y, -0.144 - 0.114 * cos(2 * p) - 0.244 * pour),
    )
    key(
        "Clapper",
        Q(
            X,
            0.291 * sin(3 * p)
            - 0.391 * walk
            + 0.452 * gather
            - 0.536 * pour
            + 0.249 * hit,
        ),
    )
    key(
        "Braid",
        Q(Y, 0.032 * b - 0.087 * walk + 0.103 * gather - 0.167 * pour + 0.137 * hit)
        @ Q(X, -0.134 + 0.052 * sin(2 * p) - 0.179 * gather - 0.224 * kneel),
    )
    key(
        "Veil",
        Q(
            Y,
            0.052 * b
            + 0.19 * walk
            + 0.134 * gather
            + 0.242 * pour
            + 0.204 * hit
            + 0.196 * kneel,
        )
        @ Q(
            X,
            0.046 * sin(2 * p)
            + 0.212 * walk
            - 0.111 * gather
            + 0.071 * pour
            - 0.092 * recoil
            + 0.124 * hit,
        ),
    )
    key(
        "Book",
        Q(
            X,
            -0.094
            + 0.031 * b
            - 0.145 * walk
            - 0.167 * gather
            - 0.182 * pour
            - 0.131 * kneel,
        ),
    )
    key(
        "Kerchief",
        Q(X, -0.106 + 0.057 * sin(p) - 0.118 * walk - 0.132 * pour - 0.135 * kneel)
        @ Q(Y, 0.053 + 0.067 * b - 0.109 * walk - 0.164 * hit),
    )
    for s, (a, k, h) in arms.items():
        phase = p + pi * (s > 0)
        high = cue(
            14 if s > 0 else 27,
            31 if s > 0 else 43,
            46 if s > 0 else 56,
            63 if s > 0 else 74,
        )
        pos = (
            h
            + V((0.061 * s, 0.106, 0.143)) * hit
            + V((0.086 * s, 0.184 * cos(phase), 0.046)) * walk
            + V((0.095 * s, -0.164, 0.241)) * gather
            + V((-0.229 * s, -0.298, 0.316)) * pour
            + V((0.106 * s, -0.141, 0.304)) * high
            + V((0.227 * s, -0.117, 0.582)) * cry
            + V((0.107 * s, -0.125, 0.113)) * kneel
        )
        rot = Q(
            X,
            -0.144
            - 0.463 * gather
            - 0.743 * pour
            - 0.788 * high
            - 1.121 * cry
            + 0.277 * hit
            - 0.453 * kneel,
        )
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.476 + Y * 0.363 - Z * 0.798
        )
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
        for i in range(4):
            key(
                f"Finger.{s}.{i}",
                Q(
                    Y,
                    s
                    * (
                        0.186
                        + 0.066 * i
                        + 0.074 * cos(2 * p + i)
                        + 0.442 * gather
                        + 0.361 * hit
                        + 0.239 * kneel
                        - 0.288 * high
                    ),
                ),
            )
    key("Flower", Q(), V((0, -2.213, 0.061)) - shift - bell)
    mark = rig.pose.bones["Flower"]
    mark.scale = (0.002 + 0.998 * cue(33, 49, 55, 68),) * 3
    mark.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
