"""Ilse Crow • Grave Tithe. Blender 4.3 -- model.glb."""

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
    "Ilse Crow", bpy.data.armatures.new("Grave Tithe")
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
rng = random.Random(774135)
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
    hip = V((s * 0.128, 0, 1.05))
    knee = V((s * 0.157, -0.038, 0.578))
    ankle = V((s * 0.247, 0.063 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.211, 0, 1.649))
    elbow = V((s * 0.383, 0.019, 1.354))
    wrist = V((-0.518, -0.311, 1.158)) if s < 0 else V((0.311, -0.357, 1.302))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.164 * s * X, chest + 0.234 * s * X - 0.504 * Z, "Root")
    joint(f"Fringe.{s}", head + 0.081 * s * X, head + 0.089 * s * X - 0.16 * Z, "Head")
parcel = V((-0.382, -0.307, 1.196))
satchel = V((0.316, -0.223, 1.349))
seal = satchel + 0.146 * F + 0.063 * Z
joint("Parcel", parcel, parcel + 0.211 * Z, "Hand.-1")
joint("Satchel", satchel, satchel + 0.112 * Z, "Hand.1")
joint("Seal", seal, seal + 0.041 * F, "Satchel")
joint("Ponytail", head + 0.099 * Y + 0.041 * Z, head + 0.209 * Y - 0.17 * Z, "Head")
joint("Cowl", chest + 0.127 * F, chest + 0.171 * F - 0.532 * Z, "Root")
joint("Crow", seal, seal + 0.121 * F, "Root")
for s in sides:
    joint(f"Wing.{s}", seal + 0.032 * s * X, seal + 0.297 * s * X, "Crow")

mesh.sculpt()
panel = mesh.front = paint(
    "Grave wax",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/grave-tithe/ilse-crow-v1.png",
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


skin = finish("Windburn", (0.278, 0.139, 0.087), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Crow black", (0.012, 0.008, 0.006), rough=0.728)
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
ash = finish("Mousy grey", (0.022, 0.014, 0.011), 0.078, 0.692)
sage = finish("Eel reed", (0.093, 0.092, 0.032), 0.059, 0.682)
olive = finish("Lesser rush", (0.047, 0.061, 0.021), 0.083, 0.622)
wood = finish("Split oak", (0.119, 0.077, 0.051), 0.141, 0.418)
glass = finish("Still water", (0.612, 0.711, 0.731), 0.892, 0.111)
fire = finish("Red sealing wax", (0.671, 0.125, 0.062), 0.073, 0.238, 0.496)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.761,
    0.126,
    0.081,
    1,
)
tin = finish("Tarnished cup", (0.387, 0.317, 0.242), 0.711, 0.314)
copper = finish("Red copper", (0.437, 0.179, 0.084), 0.748, 0.238)
chalk = finish("Salt crust", (0.663, 0.607, 0.514), 0.171, 0.45)
red = finish("Tithe", (0.074, 0.012, 0.011), rough=0.858)
wrapping = finish("Shroud", (0.213, 0.136, 0.077), rough=0.968)
twine = finish("Twine", (0.066, 0.037, 0.016), rough=0.776)
wing = finish("Raven iridescence", (0.054, 0.067, 0.086), 0.338, 0.364)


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
mm = 0.000462


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -121, 0.1),
    (-257, 39, -126, 62),
    (-227, 88, -96, 116),
    (-199, 122, -54, 154),
    (-158, 146, -36, 183),
    (-106, 158, -19, 197),
    (-71, 169, -7, 218),
    (-28, 177, 3, 224),
    (0, 168, 9, 221),
    (58, 179, 16, 233),
    (116, 169, 21, 218),
    (176, 159, 26, 196),
    (228, 122, 37, 157),
    (264, 75, 39, 108),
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
    f = -27 * g(x - 112, z + 61, 51, 48) + 5 * g(x - 122, z + 142, 56, 47)
    f += 25 * g(x - 79, z - 3, 57, 31) - 24 * g(x - 77, z - 43, 64, 27)
    f -= (
        19 * g(x, z - 22, 19, 61)
        + 34 * g(x, z + 31, 25, 59)
        + 44 * g(x, z + 79, 26, 31)
    )
    f -= 16 * g(x - 32, z + 95, 16, 19) + 18 * g(x, z + 102, 14, 16)
    f += 5 * g(x - (46 - (z + 96) * 0.49), z + 138, 7, 42)
    f -= 19 * g(x, z + 148, 78, 43) + 5 * g(x - 11, z + 118, 5, 16)
    f += 8 * g(x, z + 197, 53, 12) - 16 * g(x, z + 236, 55, 29)
    f += 3 * g(x - 88, z + 37 + 0.004 * (x - 74) ** 2, 42, 6) + 4 * g(
        x - 146, z - 15, 25, 4
    )
    f += 4 * g(x - 12, z - 56, 5, 21)
    for j in range(3):
        f += 1.09 * g(x, z - 78 - j * 23 - 0.001 * x * x, 94, 3.4)
    return f + 3 * g(x - 84, z + 52, 43, 5) + 2 * g(x - 87, z + 149, 8, 29)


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
px = (257 + 0.124 * x + 0.006 * z) * aw / 480
py = (91 - 0.115 * z + 0.000025 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(472).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.563, 0.402, 0.328])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.528 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(97):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Last errand", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Ilse • Grave count", width=W, height=D)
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
            s * (36 + 89 * u),
            -5 + 9 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Cinder brown " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Ilse iris " + str(s), width=192, height=64)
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
                        (0.156 + tint, 0.116 + tint, 0.074 + tint)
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
# Centre part and face-framing wisps
oval(head + 0.061 * Y + 0.037 * Z, 0.097 * X, 0.078 * Y, 0.114 * Z, hair, H, 26, 14)
for s in sides:
    for i in range(149):
        p = head + V((s * rand(0.001, 0.026), rand(-0.061, 0.06), rand(0.12, 0.141)))
        q = head + V((s * rand(0.082, 0.107), rand(-0.079, 0.079), rand(0.041, 0.092)))
        r = head + V((s * rand(0.038, 0.072), rand(0.068, 0.139), rand(-0.097, 0.016)))

        def lock(t):
            return path(
                [p, p + 0.052 * s * X + 0.009 * Z, q, q + 0.037 * Y - 0.029 * Z, r], t
            ) + 0.003 * V((sin(15 * t + i), cos(16 * t + i), cos(15 * t + i)))

        tube(
            lock,
            lambda t: 0.008 * (1.014 - t) ** 0.724,
            H,
            rng.choice((hair, hair, hair, ash)),
            15,
            4,
        )
    for i in range(23):
        q = head + V((s * rand(0.006, 0.039), -0.047, 0.131))
        r = head + V((s * rand(0.081, 0.094), -0.078, -0.017))
        l = rand(0.051, 0.161)
        arc(
            [
                q,
                q + 0.043 * F - 0.045 * Z,
                r,
                r + 0.016 * F - 0.037 * Z,
                r + 0.033 * Y - l * Z,
            ],
            lambda t: 0.003 * (1.029 - t),
            lambda t: mix("Head", f"Fringe.{s}", ease((t - 0.318) / 0.351)),
            rng.choice((ash, hair)),
            18,
            4,
        )
    bead(head + 0.093 * s * X - 0.058 * Z, 0.007, H, brass)
w = group("Ponytail")
for i in range(106):
    p = head + 0.108 * Y + 0.063 * Z + 0.042 * sin(i) * X
    v = V((rand(-0.077, 0.079), rand(0.191, 0.241), rand(-0.231, -0.147)))
    arc(
        [
            p,
            p + 0.062 * Y,
            head + v * 0.813 + 0.083 * Z,
            head + v,
            head + v - 0.095 * Z + 0.052 * Y,
        ],
        lambda t: 0.012 * (1.031 - t),
        w,
        rng.choice([hair, ash, hair]),
        14,
        4,
    )
ring(head + 0.146 * Y + 0.058 * Z, 0.053 * X, 0.053 * Z, 0.012, w, red)
for s in sides:
    for i in range(25):
        p = head + V((s * rand(0.004, 0.024), -0.063, 0.124))
        q = head + V((s * rand(0.073, 0.091), -0.075, 0.034))
        arc(
            [p, p + 0.027 * F - 0.011 * Z, q, q + 0.021 * Y - 0.061 * Z],
            lambda t: 0.0049 * (1.06 - t),
            H,
            rng.choice([hair, ash, hair]),
            12,
            4,
        )

fabric = finish("Funeral wool", (0.058, 0.049, 0.038), rough=0.724)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Crow • cross weave", width=512, height=512)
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
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.136, 0.13, 0.127)), 0, 1)
image.pixels.foreach_set(pix.ravel())
image.pack()
node = canvas.nodes.new("ShaderNodeTexImage")
node.image = image
canvas.links.new(node.outputs[0], canvas.nodes["Principled BSDF"].inputs["Base Color"])

B = group("Root")


def beadset(c, r, w, mat):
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


grid(37, 72, lambda t, v: (tunic(t, v)[0], tunic(t, v)[1], (v, t)), fabric)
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
    for i in range(2):

        def skirt(t, v):
            a = s * (0.064 + 0.413 * i + v * (3.074 - 0.418 * i))
            r = 0.014 * cos(31 * v + 4 * t) + 0.003 * sin(45 * v)
            h = 0.587 - 0.169 * i + 0.071 * sin(5 * v + s) + 0.071 * v
            p = V(
                (
                    (0.237 + 0.128 * t + 0.024 * i + r) * sin(a),
                    -(0.206 + 0.089 * t + 0.039 * i + r) * cos(a),
                    1.144 - t * h,
                )
            )
            return p, mix("Root", f"Fold.{s}", ease(t / 0.429)), (v, t)

        grid(31, 52, skirt, fabric, s > 0)
        tube(lambda t: skirt(1, t)[0], 0.006, group(f"Fold.{s}"), tar, 54, 4)

    def cap(t, v):
        a = tau * v
        return (
            V(
                (
                    s * (0.198 + 0.106 * t) + (0.082 + 0.023 * t) * cos(a),
                    (0.144 + 0.019 * t) * sin(a),
                    1.683 - 0.186 * t + 0.012 * sin(11 * a) * t + 0.046 * cos(a) * s,
                )
            ),
            mix("Chest", f"Arm.{s}", ease((t + 0.197) / 1.131)),
            (v, t),
        )

    grid(18, 51, cap, fabric, True)
    tube(lambda t: cap(1, t)[0], 0.009, cap(1, 0)[1], tar, 48, 5)

    def harness(t):
        return path(
            [
                V((s * 0.166, 0.121, 1.661)),
                V((s * 0.172, 0.004, 1.713)),
                V((s * 0.152, -0.137, 1.633)),
                V((s * 0.004, -0.21 - 0.013 * s, 1.446)),
                V((-s * 0.159, -0.163, 1.248)),
                V((-s * 0.182, -0.122, 1.151)),
            ],
            t,
        )

    grid(
        38,
        7,
        lambda t, v: (
            harness(t) + (v - 0.5) * (0.041 * X - 0.039 * s * Z),
            torso,
            (v, t),
        ),
        tar,
    )
    for h in sides:
        tube(
            lambda t: harness(t) + h * (0.021 * X - 0.019 * s * Z),
            0.003,
            torso,
            wood,
            42,
            4,
        )
    ring(harness(0.425) + 0.014 * F, 0.025 * X, 0.027 * Z, 0.005, torso, brass)
for j in range(5):

    def wrap(t):
        a = t * tau
        return V(
            (
                (0.168 - 0.011 * j) * sin(a),
                -(0.149 - 0.006 * j) * cos(a) - 0.013,
                1.687
                + 0.023 * j
                - 0.097 * max(0, cos(a)) ** 2
                + 0.021 * sin(2 * a + j * 0.567),
            )
        )

    tube(wrap, 0.022, torso, fabric, 57, 10)
for j in range(3):
    ring(V((0, 0, 1.106 + 0.033 * j)), 0.231 * X, 0.221 * Y, 0.022, B, tar)
ring(V((0, -0.246, 1.138)), 0.037 * X, 0.037 * Z, 0.006, B, brass)


def flap(t, v):
    return (
        V(
            (
                0.131 * (v - 0.5) + 0.023 * sin(t * 6),
                -0.212 - 0.099 * t + 0.007 * sin(v * 18),
                1.097 - t * (0.257 + 0.064 * v),
            )
        ),
        group("Cowl"),
        uv(211 + 11 * v, 329 + 47 * t),
    )


grid(32, 24, flap, panel, True)
# Rear harness and the split ends of the mourning scarf
for s in sides:

    def strap(t):
        return path(
            [
                V((0.166 * s, 0.121, 1.661)),
                V((0.144 * s, 0.166, 1.602)),
                V((0.022 * s, 0.224 + 0.011 * s, 1.439)),
                V((-0.134 * s, 0.164, 1.197)),
                V((-0.189 * s, 0.136, 1.148)),
            ],
            t,
        )

    grid(
        32,
        6,
        lambda t, v: (strap(t) + (v - 0.5) * (0.04 * X - 0.039 * s * Z), torso, (v, t)),
        tar,
        True,
    )
    for h in sides:
        tube(
            lambda t: strap(t) + h * (0.021 * X - 0.019 * s * Z),
            0.003,
            torso,
            wood,
            38,
            4,
        )
    ring(strap(0.711) + 0.013 * Y, 0.023 * X, 0.021 * Z, 0.004, torso, brass)
for i in range(2):

    def streamer(t, v):
        return (
            V(
                (
                    -0.089 - 0.077 * i + 0.057 * sin(t * 4 + i) + 0.073 * (v - 0.5),
                    0.154 + 0.094 * t + 0.017 * sin(9 * v + t),
                    1.746 - t * (0.334 + 0.17 * i + 0.061 * v),
                )
            ),
            torso,
            uv(235 + 11 * v, 149 + 14 * t),
        )

    grid(23, 13, streamer, panel)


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
        [0.101, 0.116, 0.114, 0.112, 0.091, 0.085, 0.079, 0.068, 0.058],
        lambda u, v: uv(204 + 8 * sin(tau * v), 426 + 121 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(173 + 9 * sin(tau * v), 631 - u * 22)),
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
            (331 + 13 * u if u < 0.564 else 302 + 17 * u) + 9 * sin(tau * v),
            (215 + 26 * u if u < 0.564 else 274 + 8 * u),
        ),
    )
    textile(a, 0.084 * X, 0.109 * Y, 0.094 * Z, group(upper), (302, 182))
    for i in range(7):
        u = 0.331 + 0.053 * i
        tube(
            lambda t: sleeve(u + 0.017 * cos(t * tau + i), t), 0.012, sw(u), red, 27, 6
        )
    for i in range(5):
        u = 0.716 + 0.061 * i
        tube(
            lambda t: sleeve(u + 0.018 * cos(t * tau + i), t), 0.014, sw(u), tar, 27, 6
        )
    for i in range(11):
        u = 0.53 + 0.027 * i
        tube(
            lambda t: leg(u + 0.026 * cos(t * tau + i * 0.9), t),
            0.009,
            lw(u),
            red if i < 8 else tar,
            27,
            7,
        )
    hand = group(f"Hand.{s}")
    if s < 0:
        oval(h, 0.034 * X, 0.055 * Y, 0.081 * Z, tar, hand, 18, 11)
        for i in range(4):
            p = h + 0.021 * i * Y - 0.036 * Y - 0.041 * Z
            q = p - 0.071 * Z + 0.019 * X
            r = q + 0.038 * X - 0.024 * Z
            arc([p, p - 0.037 * Z, q], 0.014, hand, tar, 9, 8)
            arc(
                [q, q + 0.012 * X - 0.019 * Z, r],
                lambda t: 0.014 - 0.004 * t,
                hand,
                skin,
                8,
                8,
            )
            beadset(r, 0.009, hand, skin)
        arc(
            [
                h + 0.028 * Z,
                h + 0.046 * F + 0.056 * Z,
                h + 0.021 * X + 0.083 * F + 0.039 * Z,
            ],
            0.016,
            hand,
            tar,
        )
        arc(
            [
                h + 0.021 * X + 0.083 * F + 0.039 * Z,
                h + 0.054 * X + 0.097 * F + 0.024 * Z,
            ],
            0.013,
            hand,
            skin,
        )
    else:
        oval(h, 0.079 * X, 0.032 * Y, 0.064 * Z, tar, hand, 18, 11)
        for i in range(4):
            p = h + (0.029 - 0.021 * i) * Z
            q = p - 0.093 * X
            r = q - 0.019 * X + 0.049 * Y
            arc([p, p - 0.044 * X + 0.014 * F, q], 0.016, hand, tar, 9, 8)
            arc(
                [q, q - 0.021 * X + 0.016 * Y, r],
                lambda t: 0.014 - 0.003 * t,
                hand,
                skin,
                8,
                8,
            )
            beadset(r, 0.01, hand, skin)
        arc([h + 0.026 * X, h + 0.068 * Z, h - 0.044 * X + 0.069 * Z], 0.017, hand, tar)
        arc(
            [h - 0.044 * X + 0.069 * Z, h - 0.077 * X + 0.063 * Z + 0.017 * Y],
            0.013,
            hand,
            skin,
        )


# Each shroud has a separate cinched waist and six independently wound ties
def bundle(c, x, y, z, w, m, tied):
    def point(t, v):
        a = tau * v

        def sq(q):
            return abs(q) ** 0.354 * (1 if q > 0 else -1)

        b = (t - 0.5) * pi
        r = abs(cos(b)) ** 0.327
        if tied:
            r *= (
                1
                - 0.072 * exp(-cos(a) ** 2 / 0.01)
                - 0.042 * exp(-b * b / 0.033)
                + 0.023 * sin(13 * a + b * 3)
            )
        return (
            c + V((x * r * sq(cos(a)), y * r * sq(sin(a)), z * sq(sin(b)))),
            w,
            uv(138 + 14 * cos(a), 256 + 21 * t),
        )

    grid(32, 56, point, m)
    if tied:
        tube(lambda t: point(0.5, t)[0], 0.005, w, twine, 57, 6)
        for i in range(2):
            tube(lambda t: point(t, 0.25 + 0.5 * i)[0], 0.005, w, twine, 27, 6)
            tube(lambda t: point(t, 0.5 * i)[0], 0.005, w, twine, 27, 6)
        p = c - y * 0.896 * Y
        for s in sides:
            arc(
                [
                    p,
                    p + 0.041 * s * X + 0.009 * F + 0.022 * Z,
                    p + 0.024 * s * X + 0.01 * F,
                    p,
                    p + 0.035 * s * X - 0.045 * Z + 0.018 * F,
                ],
                0.0034,
                w,
                reed,
                16,
                5,
            )


w = group("Parcel")
for j in range(3):
    c = parcel + (0.013 * j - 0.011) * X + (0.039 * j - 0.042) * Y + (j - 1) * 0.153 * Z
    bundle(c, 0.126 - j * 0.004, 0.107, 0.074, w, panel, True)
w = group("Satchel")
bundle(satchel, 0.115, 0.121, 0.136, w, tar, False)
for s in sides:
    p = satchel + 0.072 * s * X
    arc(
        [
            p - 0.108 * Y - 0.104 * Z,
            p - 0.129 * Y + 0.068 * Z,
            p + 0.127 * Z - 0.102 * Y,
            p + 0.143 * Z,
            p + 0.111 * Y + 0.128 * Z,
            p + 0.119 * Y - 0.109 * Z,
        ],
        0.014,
        w,
        wood,
        26,
        7,
    )
    ring(p + 0.141 * F + 0.09 * Z, 0.018 * X, 0.022 * Z, 0.004, w, brass)
beadset(seal, 0.019, w, red)
# A folded messenger breaks from the seal
w = group("Crow")
oval(seal, 0.061 * X, 0.163 * Y, 0.061 * Z, wing, w, 9, 7)
oval(seal + 0.114 * F + 0.038 * Z, 0.048 * X, 0.063 * Y, 0.048 * Z, ink, w, 10, 7)
arc(
    [seal + 0.149 * F + 0.033 * Z, seal + 0.241 * F + 0.017 * Z],
    lambda t: 0.026 * (1 - 0.97 * t),
    w,
    brass,
    4,
    5,
)
for s in sides:
    beadset(seal + 0.142 * F + 0.052 * Z + 0.036 * s * X, 0.008, w, fire)
    for i in range(8):
        q = seal + 0.041 * s * X + (0.102 - 0.03 * i) * F
        d = V((s * (0.262 - 0.011 * i), 0.014 * i - 0.053, 0.052 - 0.003 * i))
        p = q + 0.439 * d + 0.044 * Z
        arc(
            [q, p, q + d],
            lambda t: 0.035 * (1 - 0.962 * t * t),
            group(f"Wing.{s}"),
            wing if i % 2 else ink,
            8,
            5,
        )
    for i in range(3):
        arc(
            [seal + 0.124 * Y, seal + (0.267 + 0.02 * i) * Y + 0.034 * s * i * X],
            lambda t: 0.029 * (1 - 0.97 * t),
            w,
            wing,
            6,
            5,
        )
mesh.finish("Grave Tithe")
counts = dict(Idle=112, Move=42, Attack=84, Hit=26, Victory=102, Yield=78)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 84, b / 84, c / 84, d / 84)

    walk = float(name == "Move")
    gather = cue(2, 21, 26, 39)
    pour = cue(22, 36, 48, 71)
    recoil = cue(47, 58, 67, 82)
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
            - 0.154 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.181 * cos(phase) * Y + 0.131 * max(0, sin(phase)) ** 2 * Z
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
            0.106 * kneel * Z,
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
        + 0.183 * pour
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
            -0.241
            + 0.123 * b
            + 0.304 * look
            + 0.214 * gather
            - 0.362 * pour
            - 0.184 * back
            + 0.235 * cry,
        )
        @ Q(
            X,
            -0.049
            + 0.037 * cos(2 * p)
            + 0.158 * look
            + 0.117 * gather
            + 0.036 * pour
            + 0.168 * hit
            - 0.191 * cry
            + 0.393 * drop,
        ),
    )
    for s in sides:
        key(
            f"Fringe.{s}",
            Q(
                X,
                0.076 * sin(p + s)
                + 0.167 * walk
                - 0.184 * gather
                + 0.193 * pour
                + 0.164 * hit
                - 0.084 * drop,
            ),
        )
    key(
        "Ponytail",
        Q(Y, 0.157 * b - 0.157 * walk + 0.337 * gather - 0.229 * pour + 0.443 * hit)
        @ Q(
            X,
            -0.053 + 0.112 * sin(2 * p) - 0.22 * gather + 0.234 * pour + 0.265 * kneel,
        ),
    )
    key(
        "Cowl",
        Q(
            X,
            -0.107
            + 0.052 * b
            - 0.148 * walk
            - 0.221 * gather
            - 0.195 * pour
            - 0.214 * kneel,
        ),
    )
    for s, (a, k, h) in arms.items():
        if s < 0:
            pos = (
                h
                + V((-0.061, 0.054, 0.169)) * hit
                + V((-0.021, 0.061 * cos(p), 0.053)) * walk
                + V((-0.091, -0.042, 0.188)) * gather
                + V((-0.116, 0.093, 0.124)) * pour
                + V((-0.068, -0.067, 0.244)) * cry
                + V((-0.089, -0.143, 0.116)) * kneel
            )
            rot = Q(
                Z, -0.063 - 0.074 * b - 0.083 * gather + 0.155 * pour - 0.194 * hit
            ) @ Q(Y, 0.047 * sin(2 * p) - 0.167 * gather + 0.114 * pour - 0.121 * cry)
        else:
            rot = Q(
                Z, -0.051 + 0.048 * b - 0.151 * gather + 0.241 * pour - 0.149 * hit
            ) @ Q(
                X,
                0.041 * cos(p)
                + 0.056 * walk
                - 0.158 * gather
                + 0.127 * pour
                - 0.166 * hit
                - 0.183 * cry,
            )
            pos = (
                h
                + V((0.031, -0.073 * cos(p), 0.054 * max(0, sin(p)))) * walk
                + V((0.109, 0.044, 0.096)) * gather
                + V((-0.138, -0.386, 0.082)) * pour
                + V((0.071, 0.058, 0.148)) * recoil
                + V((0.083, 0.021, 0.071)) * hit
                + V((-0.068, -0.183, 0.243)) * cry
            )
            out = cue(30, 44, 47, 66)
            start = pos + rot @ (seal - h)
            point = (
                start.lerp(V((0, -2.232, 1.042)) - shift, out)
                + 0.217 * sin(pi * out) * Z
            )
            key("Crow", Q(X, 0.096 * out), point - seal)
            mark = rig.pose.bones["Crow"]
            mark.scale = (0.002 + 0.998 * cue(29, 39, 49, 64),) * 3
            mark.keyframe_insert("scale", frame=round(t * counts[name]))
            for j in sides:
                key(f"Wing.{j}", Q(Y, j * (0.281 + 0.674 * sin(7 * p))))
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.868 + Y * 0.083 - Z * 0.247
        )
        key(f"Arm.{s}", turn.inverted() @ uq, turn.inverted() @ delta)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    key("Parcel", Q())
    key("Satchel", Q())
    key("Seal", Q())


bake(rig, tuple(counts.values()), pose)
