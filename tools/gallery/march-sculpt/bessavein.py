"""Bessa Vein • Weather Bailiff. Blender 4.3 -- model.glb."""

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
    "Bessa Vein", bpy.data.armatures.new("Disputed Forecast")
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
rng = random.Random(151236)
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
    knee = V((s * 0.152, -0.036, 0.578))
    ankle = V((s * 0.195, 0.019 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.209, 0, 1.641))
    elbow = V((s * 0.297, 0.004, 1.335))
    wrist = V((-0.382, -0.127, 1.103)) if s < 0 else V((0.434, -0.192, 1.172))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.19 * s * X, chest + 0.261 * s * X - 0.832 * Z, "Root")
    p = head + V((s * 0.086, -0.019, -0.021))
    joint(f"Curl.{s}", p, p - 0.16 * Z, "Head")
    if s < 0:
        for j in range(4):
            pivot = wrist - 0.095 * Z - 0.016 * X + (0.035 - 0.021 * j) * F
            joint(f"Finger.{j}", pivot, pivot - 0.073 * Z, "Hand.-1")
brooch = V((-0.197, -0.167, 1.668))
joint("Ribbon", brooch, brooch - 0.341 * Z, "Chest")
joint("Wake", brooch - 0.341 * Z, brooch - 0.746 * Z, "Ribbon")
joint("Point", brooch - 0.746 * Z, brooch - 0.971 * Z, "Wake")
joint("Roll", V((0.222, -0.149, 1.194)), V((0.222, -0.148, 0.898)), "Root")
joint("Satchel", V((-0.222, -0.184, 1.129)), V((-0.236, -0.198, 0.841)), "Root")
joint("Lantern", V((0, -0.229, 1.117)), V((0, -0.229, 0.873)), "Root")
grip = arms[1][2] + V((0.073, -0.059, -0.019))
joint("Vane", grip, grip + 0.078 * X, "Hand.1")
for j in range(7):
    joint(f"Rib.{j}", grip, grip + 0.18 * Z, "Vane")
for j in range(3):
    joint(f"Rain.{j}", grip, grip + 0.08 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Bailiff leathers",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-bessa_vein_weather_bailiff.webp",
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
black = finish("Crow", (0.018, 0.016, 0.016), 0.075, 0.537)
smoke = finish("Storm grey", (0.139, 0.121, 0.103), 0.086, 0.574)
copper = finish("Observation copper", (0.558, 0.204, 0.114), 0.609, 0.304)
paper = finish("Rain paper", (0.596, 0.529, 0.429), 0.024, 0.741)
iron = finish("Gutter iron", (0.074, 0.069, 0.062), 0.578, 0.393)
storm = finish("Sleet", (0.236, 0.527, 0.702), 0.146, 0.206, 1.127)
storm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.257,
    0.441,
    0.578,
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
mm = 0.000497


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -121, 0.1),
    (-269, 53, -114, 67),
    (-248, 82, -93, 109),
    (-201, 126, -49, 161),
    (-161, 143, -31, 183),
    (-113, 156, -14, 197),
    (-74, 168, -3, 205),
    (-31, 163, 6, 219),
    (0, 162, 13, 216),
    (58, 167, 21, 225),
    (116, 163, 24, 219),
    (176, 151, 26, 202),
    (228, 119, 31, 176),
    (264, 67, 39, 106),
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
    f = -19 * g(x - 108, z + 61, 63, 51) + 13 * g(x - 107, z + 145, 46, 39)
    f += 17 * g(x - 84, z - 3, 55, 32) - 23 * g(x - 71, z - 39, 62, 24)
    f -= (
        27 * g(x, z - 16, 21, 63)
        + 35 * g(x, z + 34, 26, 59)
        + 43 * g(x, z + 76, 29, 33)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 17 * g(x, z + 107, 14, 18)
    f += 6 * g(x - (46 - (z + 92) * 0.47), z + 135, 7, 52)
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
        f += 2.17 * g(x, z - 79 - j * 21 - 0.001 * x * x, 96, 3.4)
        f += 2.04 * g(x - 142, z + 18 - j * 8 + 0.21 * (x - 117), 27, 2.8)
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
px = (243 + 0.147 * x - 0.004 * z) * aw / 474
py = (46 - 0.128 * z + 0.000043 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(389).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.559, 0.431, 0.394])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.971 * dapple(82, 19, 72, 62)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.336 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Copper weather", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Bessa • Winter cheeks", width=W, height=D)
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

    colour = finish("Chestnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Bessa iris " + str(s), width=192, height=64)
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
                    (0.118, 0.081, 0.032)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.194 + tint, 0.132 + tint, 0.089 + tint)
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
    ear = pt(s * 161, -21, -59)
    r = s * X
    oval(ear, 0.018 * X, 0.016 * Y, 0.029 * Z, skin, H)
    oval(ear + 0.008 * r - 0.023 * Z, 0.013 * X, 0.009 * Y, 0.011 * Z, skin, H)
    oval(ear + 0.012 * r + 0.011 * F, 0.008 * X, 0.005 * Y, 0.019 * Z, blush, H)
    rim = [
        ear + 0.013 * F - 0.024 * Z,
        ear + 0.017 * F + 0.009 * Z,
        ear + 0.022 * r + 0.014 * F + 0.029 * Z,
        ear + 0.023 * r + 0.024 * Z,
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


# Divided silver forelock over a low coil, loose curls clear the collar.
def crop(t, v):
    a = tau * v
    b = 0.022 + t * (1.385 - 0.767 * cos(a) + 0.119 * sin(4 * a))
    return head + V(
        (
            0.108 * sin(a) * sin(b),
            0.009 - 0.121 * cos(a) * sin(b),
            0.013 + 0.153 * cos(b),
        )
    )


grid(
    31,
    57,
    lambda t, v: (crop(t, v), H, uv(191 + 21 * sin(v * tau), 54 + 17 * t)),
    black,
)
oval(head + 0.119 * Y + 0.024 * Z, 0.108 * X, 0.077 * Y, 0.091 * Z, black, H, 24, 16)
for s in sides:
    r = s * X
    for j in range(78):
        a = rand(-0.022, 0.031)
        u = rand(-0.013, 0.011)
        p = head - 0.012 * X + V((u, -0.077 + a, 0.134 + u))
        pts = [
            p,
            head + 0.054 * r + V((0.003, -0.039 + a, 0.136 + u)),
            head + 0.102 * r + V((u, 0.013 + a, 0.086 + u)),
            head + 0.085 * r + V((u, 0.094 + a, 0.036 + u)),
            head + V((u, 0.153 + a, -0.014 + u)),
        ]

        def lock(t):
            return path(pts, t) + V(
                (
                    0.009 * cos(21 * t + j),
                    0.013 * sin(17 * t + j),
                    0.011 * cos(27 * t + j),
                )
            )

        tube(
            lock,
            lambda t: 0.0037 * sin(pi * t) ** 0.51 + 0.00036,
            H,
            rng.choice((hair, black, black, brow, smoke)),
            21,
            5,
        )
    for i in range(12):
        p = head + V((-0.011, -0.079 + rand(-0.014, 0.02), 0.144))
        tip = head + 0.089 * r - 0.052 * Y + 0.024 * Z
        arc(
            [
                p,
                p + 0.046 * r - 0.019 * Z,
                tip + 0.028 * Z,
                tip + 0.026 * Y,
                tip + 0.021 * Y - 0.047 * Z,
            ],
            lambda t: 0.002 * (1.031 - t),
            H,
            ash if i % 4 else silver,
            21,
            5,
        )
    for j in range(8):
        w = group(f"Curl.{s}")
        p = head + V((s * rand(0.086, 0.119), rand(0.009, 0.069), rand(-0.074, 0.062)))
        tube(
            lambda t: p
            - 0.199 * t * Z
            + 0.018 * sin(18 * t + j) * X
            + 0.012 * cos(15 * t + j) * Y,
            lambda t: 0.0051 * (1.016 - t),
            w,
            rng.choice((hair, black, smoke)),
            37,
            6,
        )
for j in range(83):
    a = rand(0, tau)

    def coil(t):
        u = a + t * 1.97
        b = pi * t
        return (
            head
            + V(
                (
                    0.109 * cos(u) * sin(b),
                    0.118 + 0.081 * sin(u) * sin(b),
                    0.025 + 0.092 * cos(b),
                )
            )
            + 0.003 * cos(37 * t + j) * X
        )

    tube(coil, rand(0.0014, 0.0043), H, rng.choice((hair, ash, black, brow)), 21, 5)
for j in range(20):
    p = head + V((-0.023, -0.092, 0.13 + rand(-0.006, 0.006)))
    arc(
        [
            p,
            p - 0.039 * X - 0.011 * Z,
            p - 0.062 * X - 0.048 * Z,
            p - 0.084 * X - 0.076 * Z + 0.024 * Y,
            p - 0.091 * X - 0.062 * Z + 0.063 * Y,
        ],
        lambda t: 0.0019 * (1.011 - t),
        H,
        rng.choice((silver, ash, hair)),
        21,
        4,
    )

# Loop the weave around the waist. This keeps the pale tooth and rope paint
# on their own shapes instead of repeating them in horizontal bands.
fabric = finish("Rain leather", (0.058, 0.049, 0.038), rough=0.418)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Bessa • cross weave", width=512, height=512)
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
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.169, 0.16, 0.164)), 0, 1)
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


# Stand collar falls back beneath the chin so the jaw turns independently.
def collar(t, v):
    a = 0.549 + v * (tau - 1.098)
    r = 0.10 + 0.034 * t + 0.007 * cos(19 * a)
    return (
        V((r * sin(a), -r * cos(a), 1.625 + 0.167 * t - 0.048 * t * cos(a))),
        torso,
        (t, v),
    )


grid(21, 46, collar, fabric)
tube(lambda v: collar(1, v)[0], 0.007, torso, iron, 31, 6)
for s in sides:
    arc(
        [
            V((s * 0.069, -0.039, 1.714)),
            V((s * 0.052, -0.113, 1.637)),
            V((0, -0.164, 1.569)),
            V((s * 0.029, -0.183, 1.471)),
        ],
        0.021,
        torso,
        linen,
        18,
        7,
    )
    # The rain cape and its reinforced epaulette overlap at the brooch.
    for j in range(2):

        def cape(t, v):
            a = s * (0.594 + v * 2.581)
            x = (
                0.14
                + (0.244 - 0.037 * j) * sin(1.317 * t)
                + 0.014 * sin(19 * v + 0.171 * t)
            )
            y = 0.12 + 0.107 * t + 0.016 * cos(16 * v)
            z = (
                1.713
                - t * (0.313 - 0.118 * j + 0.032 * cos(3 * a))
                + 0.029 * sin(t * pi)
            )
            return V((x * sin(a), -y * cos(a), z)), torso, (t, v)

        grid(19, 44, cape, fabric, s > 0)
        tube(lambda u: cape(1, u)[0], 0.009, torso, iron, 46, 6)
    w = group(f"Fold.{s}")

    def skirt(t, v):
        a = s * (0.231 + 2.991 * v)
        d = 0.009 * sin(18 * a + 5 * t) + 0.009 * cos(33 * a)
        return (
            V(
                (
                    (0.224 + 0.206 * t + d) * sin(a),
                    -(0.172 + 0.196 * t + d) * cos(a) + 0.087 * t,
                    1.232 - t * (0.709 + 0.188 * v + 0.033 * sin(13 * v) + 0.041 * s),
                )
            ),
            mix("Root", f"Fold.{s}", ease(t / 0.381)),
            (v, t),
        )

    grid(43, 54, skirt, fabric, s > 0)
    for v in (0.009, 0.859):
        tube(lambda u: skirt(u, v)[0], 0.009, lambda u: skirt(u, v)[1], tar, 33, 5)
    tube(lambda v: skirt(1, v)[0], 0.007, w, iron, 41, 4)
    for i in range(14):
        p, w, _ = skirt(i / 14, 0.026)
        bead(p - 0.006 * Y, 0.005, w, brass)

    def fold(t, v):
        q, w, _ = skirt(0.433 * t, v * 0.457)
        return q + 0.043 * s * X + 0.027 * F, w, (t, v)

    grid(18, 21, fold, fabric, s > 0)
    tube(lambda v: fold(1, v)[0], 0.006, lambda v: fold(1, v)[1], tar, 18, 4)
# Narrow cross-body strap running under the observation ribbon.
sash = [
    V((-0.223, -0.079, 1.643)),
    V((-0.123, -0.188, 1.562)),
    V((0.054, -0.173, 1.439)),
    V((0.216, -0.084, 1.286)),
    V((0.221, 0.089, 1.271)),
    V((0.023, 0.177, 1.403)),
    V((-0.193, 0.112, 1.582)),
    V((-0.221, -0.014, 1.683)),
]
arc(sash, 0.022, torso, tar, 49, 9)
for j in range(26):
    p = path(sash, j / 25)
    bead(p + 0.021 * F, 0.004, torso, brass)
for j in range(3):
    ring(
        V((0, -0.011, 1.19 + 0.027 * j)), 0.231 * X, 0.196 * Y, 0.021, waist, tar, 45, 7
    )
ring(V((0.046, -0.218, 1.222)), 0.052 * X, 0.044 * Z, 0.009, waist, brass, 27, 7)
oval(brooch, 0.039 * X, 0.018 * Y, 0.039 * Z, copper, torso)
ring(brooch + 0.016 * F, 0.031 * X, 0.031 * Z, 0.004, torso, brass)
bead(brooch + 0.021 * F, 0.013, torso, gold)
for j, length in enumerate([0.249, 0.579, 0.943]):

    def pennant(t, v):
        z = t * length
        x = 0.121 * z if j == 2 else (-0.164 * z if j == 0 else 0.037 * z)
        end = 0.023 * (1 - 2 * abs(v - 0.5)) * t**21
        q = brooch + V(
            (
                x + 0.041 * (v - 0.5) + 0.008 * sin(17 * t),
                -0.051 * sin(pi * t / 2) - 0.028 * t - 0.009 * j,
                -z + end,
            )
        )
        w = (
            mix("Ribbon", "Wake", ease((z - 0.281) / 0.121))
            if z < 0.546
            else mix("Wake", "Point", ease((z - 0.672) / 0.121))
        )
        return q, w, uv(219 + 9 * v, 244 + 61 * t)

    grid(51, 7, pennant, copper)
    for v in [0.021, 0.979]:
        tube(
            lambda u: pennant(u, v)[0], 0.0017, lambda u: pennant(u, v)[1], gold, 51, 4
        )
    for i in range(1, 17):
        q, w, _ = pennant(i / 17, 0.716)
        arc([q - 0.011 * X, q + 0.002 * F], 0.0011, w, brass, 2, 4)
# A fine pale neckcloth sits over the inner edge of the leather cape.
for j in range(6):
    t = tau * j / 6
    arc(
        [
            V((-0.064, 0.008, 1.722)),
            V((-0.061, -0.076, 1.687)),
            V((0, -0.156 + 0.006 * sin(t), 1.656 + 0.013 * cos(t))),
            V((0.033 + 0.009 * cos(t), -0.177, 1.59)),
            V((0.04 + 0.011 * sin(t), -0.206, 1.491)),
        ],
        0.009,
        torso,
        linen,
        26,
        6,
    )
oval(V((0, -0.159, 1.643)), 0.044 * X, 0.031 * Y, 0.041 * Z, linen, torso)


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
        [0.114, 0.119, 0.116, 0.121, 0.107, 0.092, 0.079, 0.077, 0.059],
        lambda u, v: uv(267 + 14 * sin(tau * v), 413 + 144 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(149 + 11 * sin(tau * v), 689 - u * 47)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (133, 684))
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
        [0.083, 0.091, 0.092, 0.089, 0.081, 0.073, 0.061, 0.053, 0.044],
        lambda u, v: uv(
            (148 - 27 * u if u < 0.564 else 134 - 44 * u) + 9 * sin(tau * v),
            (211 + 61 * u if u < 0.564 else 192 + 147 * u),
        ),
    )
    oval(a, 0.089 * X, 0.109 * Y, 0.094 * Z, fabric, group(upper))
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
            p = h - 0.095 * Z - 0.016 * X + (0.035 - 0.021 * i) * F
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
        oval(
            h + 0.034 * X + 0.016 * F,
            0.06 * X,
            0.039 * Y,
            0.051 * Z,
            skin,
            hand,
            19,
            11,
        )
        for i in range(4):
            p = h + 0.059 * X + (0.026 - 0.019 * i) * Z
            arc(
                [
                    p,
                    p + 0.037 * X + 0.026 * F,
                    p + 0.039 * X + 0.074 * F,
                    p + 0.006 * X + 0.078 * F,
                ],
                lambda t: 0.0118 - 0.003 * t,
                hand,
                skin,
                13,
                7,
            )
        arc(
            [
                h + 0.043 * Z,
                h + 0.014 * X + 0.071 * F + 0.019 * Z,
                h + 0.067 * X + 0.084 * F + 0.003 * Z,
            ],
            0.014,
            hand,
            skin,
            10,
            8,
        )

# Six thin pleated leaves span seven separately hinged ribs.
w = group("Vane")
arc([grip - 0.133 * Z, grip + 0.047 * Z], 0.013, w, reed)
oval(grip + 0.025 * F, 0.024 * X, 0.008 * Y, 0.024 * Z, brass, w)
ring(grip - 0.191 * Z, 0.019 * X, 0.071 * Z, 0.004, w, tar)


def ray(j):
    a = 0.057 + 0.222 * j
    return sin(a) * X + cos(a) * Z


for j in range(7):
    n = f"Rib.{j}"
    u = group(n)
    tube(lambda t: grip + 0.269 * t * ray(j), 0.005, u, brass, 12, 6)
    bead(grip + ray(j) * 0.269, 0.008, u, gold)
    if j == 6:
        continue

    def pleat(t, v):
        q = (
            grip
            + (0.041 + 0.218 * t) * ray(j).lerp(ray(j + 1), v)
            + 0.007 * sin(pi * v) * Y
        )
        return q, mix(n, f"Rib.{j+1}", v), uv(379 + 18 * v, 319 + 14 * t)

    grid(15, 9, pleat, paper if j % 2 else linen)
    for t in (0.4, 0.893):
        tube(
            lambda v: pleat(t, v)[0] + 0.002 * F,
            0.0016,
            lambda v: pleat(t, v)[1],
            iron,
            11,
            4,
        )
    for i in range(j + 2):
        p, w, _ = pleat(0.49 + i * 0.048, 0.419)
        bead(p + 0.002 * F, 0.002, w, iron)
# Storage tube, punched lantern, flap satchel and leather keeper.
w = group("Roll")
p = V((0.264, -0.114, 1.199))
arc([p, p + 0.041 * X - 0.331 * Z], 0.038, w, tar)
for t in [0, 0.027, 0.288, 0.323]:
    ring(p + 0.121 * t * X - t * Z, 0.044 * X, 0.044 * Y, 0.006, w, brass)
w = group("Lantern")
p = V((0, -0.229, 1.128))
ring(p, 0.019 * X, 0.026 * Z, 0.004, w, brass)
arc([p - 0.019 * Z, p - 0.111 * Z], 0.005, w, gold)
oval(p - 0.163 * Z, 0.041 * X, 0.041 * Y, 0.069 * Z, paper, w)
for t in [0.096, 0.127, 0.202, 0.226]:
    ring(p - t * Z, 0.047 * X, 0.047 * Y, 0.006, w, brass)
for i in range(8):
    d = 0.044 * (cos(tau * i / 8) * X + sin(tau * i / 8) * Y)
    arc([p + d - 0.098 * Z, p + d - 0.224 * Z], 0.004, w, gold)
w = group("Satchel")
p = V((-0.268, -0.204, 0.971))


def bag(t, v):
    a = tau * v
    w0 = 0.033 + 0.116 * (max(0, sin(pi * t))) ** 0.26
    return (
        p
        + w0
        * (X * (abs(cos(a)) ** 0.49) * (1 if cos(a) > 0 else -1) + 0.578 * Y * sin(a))
        + 0.272 * Z * (t - 0.5),
        w,
        uv(162 + 17 * sin(a), 326 + 42 * t),
    )


grid(22, 29, bag, panel)
for s in sides:
    q = p + s * 0.089 * X + 0.071 * F
    arc([q - 0.109 * Z, q + 0.097 * Z, q + 0.166 * Z + 0.042 * Y], 0.013, w, tar)
    ring(q + 0.031 * Z, 0.023 * X, 0.029 * Z, 0.004, w, brass)
bead(p + 0.097 * F, 0.021, w, brass)
for j in range(3):
    w = group(f"Rain.{j}")
    ring(grip, 0.53 * X, 0.53 * Y, 0.013, w, storm, 39, 6)
    for i in range(14):
        a = tau * i / 14
        p = grip + 0.53 * (sin(a) * X + cos(a) * Y)
        arc(
            [
                p,
                p + 0.129 * Z + 0.017 * Y,
                p + (0.233 + 0.087 * cos(3 * a)) * Z + 0.081 * Y,
            ],
            lambda t: 0.016 * (1.019 - t),
            w,
            storm,
            6,
            5,
        )
mesh.finish("Disputed Forecast")
counts = dict(Idle=116, Move=42, Attack=86, Hit=28, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    walk = float(name == "Move")
    close = cue(1, 14, 21, 34)
    raisehand = cue(6, 24, 35, 62)
    fling = cue(24, 44, 53, 77)
    fall = cue(45, 59, 61, 81)
    hit = beat("Hit", 0, 0.191, 0.269, 0.558)
    back = beat("Hit", 0.21, 0.431, 0.597, 0.937)
    look = beat("Idle", 0.136, 0.349, 0.558, 0.864)
    speak = beat("Victory", 0.027, 0.264, 0.746, 0.977)
    oath = beat("Victory", 0.221, 0.376, 0.649, 0.827)
    kneel = beat("Yield", 0.031, 0.714)
    drop = beat("Yield", 0.339, 0.96)
    b = sin(p)
    shift = V(
        (
            0.013 * b
            + 0.041 * walk * sin(p)
            + 0.064 * raisehand
            - 0.117 * fling
            - 0.068 * hit,
            0.012 * cos(p)
            + 0.096 * close
            - 0.146 * fling
            + 0.067 * hit
            - 0.043 * kneel,
            -0.019
            + 0.012 * b
            - 0.036 * walk
            - 0.024 * walk * cos(2 * p)
            - 0.064 * close
            - 0.037 * fall
            - 0.062 * hit
            - 0.151 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.193 * cos(phase) * Y + 0.118 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.17 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                -0.019
                - 0.093 * walk
                + 0.113 * walk * cos(phase)
                - 0.092 * fling
                + 0.121 * close
                - 0.241 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.031
                    + 0.021 * sin(2 * p)
                    + 0.126 * walk
                    + 0.152 * hit
                    + 0.117 * kneel
                ),
            ),
            (0.128 * kneel + 0.058 * walk + 0.027 * hit) * Z,
        )
    key("Hem", Q(X, 0.047 * b - 0.071 * walk - 0.21 * hit - 0.183 * kneel))
    body = Q(
        Z,
        0.053 * b
        + 0.149 * walk * cos(p)
        + 0.389 * raisehand
        - 0.381 * fling
        + 0.129 * fall
        - 0.312 * hit
        + 0.15 * look,
    ) @ Q(
        X,
        0.018 * cos(p)
        + 0.061 * walk
        - 0.161 * close
        + 0.138 * fling
        - 0.223 * hit
        + 0.188 * back
        + 0.311 * kneel
        - 0.064 * speak,
    )
    key("Chest", body)
    gaze = Q(
        Z,
        0.059
        + 0.121 * b
        + 0.393 * look
        - 0.296 * close
        + 0.227 * fling
        - 0.236 * back
        - 0.247 * speak,
    ) @ Q(
        X,
        -0.066
        + 0.031 * cos(2 * p)
        + 0.163 * look
        - 0.134 * close
        + 0.088 * fling
        + 0.201 * hit
        - 0.127 * speak
        + 0.139 * oath
        + 0.386 * drop,
    )
    key("Head", gaze)
    for s in sides:
        key(
            f"Curl.{s}",
            Q(
                X,
                0.047 * sin(p + s)
                + 0.164 * walk
                - 0.288 * close
                + 0.196 * fling
                + 0.233 * hit
                - 0.129 * drop,
            ),
        )
    key(
        "Roll",
        Q(X, 0.071 * b - 0.132 * walk + 0.141 * close - 0.196 * fling + 0.198 * hit),
    )
    key(
        "Satchel",
        Q(
            X,
            -0.076
            + 0.041 * b
            - 0.17 * walk
            - 0.217 * close
            + 0.177 * fling
            - 0.259 * hit
            - 0.183 * kneel,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            -0.172
            + 0.055 * sin(p)
            + 0.146 * walk * cos(p)
            + 0.143 * close
            - 0.318 * fling
            - 0.238 * hit
            - 0.191 * drop,
        )
        @ Q(Y, 0.134 * b - 0.312 * fling),
    )
    for i, n in enumerate(("Ribbon", "Wake", "Point")):
        key(
            n,
            Q(
                X,
                -0.054
                + 0.073 * sin(2 * p + i)
                - 0.102 * walk
                - 0.115 * close
                + 0.104 * fling
                - 0.211 * hit
                + 0.087 * fall,
            )
            @ Q(
                Y,
                0.034 * sin(p + i)
                + 0.116 * close
                - 0.168 * fling
                + 0.094 * back
                - 0.071 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        if s < 0:
            pos = (
                h
                + V((-0.118, 0.126, 0.094)) * hit
                + V((-0.024, 0.164 * cos(p), 0.063)) * walk
                + V((0.079, -0.176, 0.214)) * close
                + V((-0.082, 0.121, 0.067)) * fling
                + V((0.026, -0.118, 0.378)) * speak
                + V((0.069, -0.126, 0.154)) * kneel
            )
            rot = Q(
                X, -0.119 - 0.617 * close - 1.538 * speak + 0.219 * hit - 0.408 * kneel
            )
        else:
            pos = (
                h
                + V((0.013, -0.162 * cos(p), 0.076)) * walk
                + V((-0.111, -0.157, 0.634)) * raisehand
                + V((-0.408, -0.411, 0.217)) * fling
                + V((0.068, 0.074, -0.117)) * fall
                + V((0.043, 0.022, 0.146)) * hit
                + V((-0.227, -0.169, 0.473)) * speak
                + V((-0.036, -0.113, -0.039)) * kneel
            )
            rot = Q(
                Y,
                -0.081
                + 0.064 * b
                - 0.267 * look
                - 0.791 * raisehand
                + 0.531 * fling
                + 0.244 * hit
                - 0.366 * speak
                + 0.691 * kneel,
            ) @ Q(Z, -0.123 - 0.152 * walk - 0.832 * fling)
            location = pos + shift + rot @ (grip - h)
            hand = rot
        start = chest + body @ (a - chest)
        uq, lq, disp = solve(a, k, h, start, pos, X * s * 0.486 + Y * 0.393 - Z * 0.699)
        key(f"Arm.{s}", body.inverted() @ uq, body.inverted() @ disp)
        key(f"Forearm.{s}", uq.inverted() @ lq)
        key(f"Hand.{s}", rot, pos - h)
    for i in range(4):
        key(
            f"Finger.{i}",
            Q(
                Y,
                -0.167
                - 0.088 * i
                - 0.061 * cos(2 * p + i)
                - 0.351 * close
                - 0.417 * hit
                - 0.243 * kneel
                - (0.837 if i else -0.217) * speak,
            ),
        )
    key("Vane", Q())
    for j in range(7):
        key(
            f"Rib.{j}",
            Q(
                Y,
                (3 - j)
                * 0.222
                * (
                    0.059
                    + 0.047 * b
                    + 0.361 * walk
                    + 0.857 * close
                    - 0.126 * fling
                    + 0.519 * hit
                    + 0.713 * drop
                    + 0.676 * oath
                ),
            ),
        )
    for j in range(3):
        f = 39 + 9 * j
        out = cue(f - 13, f, f + 1, f + 15)
        origin = location + hand @ (0.189 * ray(1 + 2 * j))
        end = V(((1 - j) * 0.377, -2.172, 0.078))
        point = origin.lerp(end, out) + 0.176 * sin(pi * out) * Z
        n = f"Rain.{j}"
        key(n, Q(Z, tau * out), point - shift - grip)
        rig.pose.bones[n].scale = (0.009 + 0.991 * out,) * 3
        rig.pose.bones[n].keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
