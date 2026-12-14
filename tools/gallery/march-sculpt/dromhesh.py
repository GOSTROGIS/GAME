"""Drom Hesh • Boundary Host. Blender 4.3 -- model.glb."""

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
    "Drom Hesh", bpy.data.armatures.new("Last survey")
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
rng = random.Random(67161)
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
    hip = V((s * 0.148, 0, 1.05))
    knee = V((s * 0.197, -0.063, 0.578))
    ankle = V((s * 0.248, 0.029 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.263, 0, 1.648))
    elbow = V((s * 0.421, -0.021, 1.371))
    wrist = V((s * 0.489, -0.159, 1.084))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Fold.{s}", chest + 0.19 * s * X, chest + 0.286 * s * X - 0.61 * Z, "Root")
    for j in range(4):
        p = wrist - 0.097 * Z + 0.028 * s * X + (0.042 - 0.026 * j) * F
        joint(f"Finger.{s}.{j}", p, p - 0.104 * Z, f"Hand.{s}")
case = V((0, 0.243, 1.59))
roll = case + 0.229 * Z + 0.124 * Y
joint("Pack", case, case - 0.484 * Z, "Chest")
joint("Roll", roll, roll + 0.194 * X, "Pack")
cups = {}
for s in sides:
    c = case + 0.309 * s * X + 0.219 * Y - 0.253 * Z
    cups[s] = c
    joint(f"Cup.{s}", c, c - 0.219 * Z, "Pack")
joint("Sash", V((0, -0.216, 1.179)), V((-0.016, -0.239, 0.51)), "Root")
joint("Chart", V((-0.266, -0.208, 1.143)), V((-0.341, -0.191, 0.847)), "Root")
stations = []
for i in range(4):
    p = V((0.084 + 0.059 * i, -0.274 + 0.012 * i, 1.144))
    goal = V(([-0.29, 0.29, 0.29, -0.29][i], -[1.872, 1.872, 2.291, 2.291][i], 0.522))
    stations.append((p, goal))
    joint(f"Survey.{i}", p, p - 0.492 * Z, "Root")
    joint(f"Point.{i}", p - 0.492 * Z, p - 0.445 * Z, f"Survey.{i}")

mesh.sculpt()
panel = mesh.front = paint(
    "Weathered linen",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-drom_hesh_boundary_host.webp",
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


skin = finish("Windburn", (0.274, 0.148, 0.098), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Soot curl", (0.041, 0.024, 0.016), rough=0.728)
silver = finish("Salt ash", (0.437, 0.389, 0.341), rough=0.735)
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
ash = finish("Mousy grey", (0.106, 0.085, 0.071), 0.078, 0.692)
sage = finish("Eel reed", (0.093, 0.092, 0.032), 0.059, 0.682)
olive = finish("Lesser rush", (0.047, 0.061, 0.021), 0.083, 0.622)
wood = finish("Chestnut", (0.119, 0.077, 0.051), 0.141, 0.418)
glass = finish("Still water", (0.612, 0.711, 0.731), 0.892, 0.111)
fire = finish("Boundary fire", (0.338, 0.834, 0.959), 0.073, 0.238, 1.236)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.342,
    0.826,
    0.958,
    1,
)
rust = finish("Madder", (0.173, 0.031, 0.019), rough=0.711)
skinny = finish("Strap", (0.083, 0.038, 0.022), rough=0.655)
tin = finish("Hammered tin", (0.241, 0.196, 0.147), 0.769, 0.366)


def uv(x, y):
    return (x / 466, 1 - y / 720)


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
mm = 0.000564


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -101, 0.1),
    (-269, 64, -94, 62),
    (-248, 121, -84, 123),
    (-201, 159, -53, 174),
    (-161, 171, -31, 192),
    (-113, 182, -17, 197),
    (-74, 185, -1, 209),
    (-31, 181, 9, 218),
    (0, 178, 17, 215),
    (58, 181, 25, 231),
    (116, 177, 21, 212),
    (176, 156, 13, 198),
    (228, 129, 19, 159),
    (264, 81, 36, 117),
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
    f = -23 * g(x - 113, z + 66, 68, 71) - 11 * g(x - 129, z + 142, 56, 47)
    f += 26 * g(x - 84, z - 3, 59, 31) - 31 * g(x - 77, z - 41, 67, 27)
    f -= (
        23 * g(x, z - 16, 28, 64)
        + 36 * g(x, z + 34, 34, 59)
        + 49 * g(x, z + 81, 33, 38)
    )
    f -= 21 * g(x - 36, z + 91, 17, 22) + 16 * g(x, z + 107, 13, 16)
    f += 9 * g(x - (48 - (z + 92) * 0.51), z + 135, 6, 46)
    f -= 21 * g(x, z + 154, 84, 43) + 5 * g(x - 11, z + 121, 5, 17)
    f += 6 * g(x, z + 201, 54, 13) - 17 * g(x, z + 241, 64, 31)
    f += 4 * g(x - 88, z + 38 + 0.004 * (x - 74) ** 2, 47, 7) + 4 * g(
        x - 157, z - 12, 26, 6
    )
    f += 5 * g(x - 13, z - 53, 5, 23)
    for j in range(3):
        f += 3.41 * g(x, z - 81 - j * 24 - 0.001 * x * x, 89, 4.3)
    return f + 3 * g(x - 94, z + 54, 45, 4)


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
px = (262 + 0.137 * x + 0.006 * z) * aw / 466
py = (40 - 0.115 * z + 0.000025 * z * z - 0.003 * x) * ah / 720
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(811).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 41, 22) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.558, 0.419, 0.357])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.571 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Freckles", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Drom • Surveyor", width=W, height=D)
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
oval(head - 0.207 * Z, 0.111 * X, 0.106 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (42 + 82 * u),
            -5 + 4 * u + f * (-11 + 24 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Walnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Drom iris " + str(s), width=192, height=64)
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
# Grey concentrated in the long ends below the jaw
for s in sides:
    oval(
        head + 0.083 * s * X + 0.028 * Y,
        0.046 * X,
        0.112 * Y,
        0.104 * Z,
        hair,
        H,
        16,
        15,
    )
    for j in range(183):
        p = head + V((s * rand(0.013, 0.048), rand(-0.043, 0.061), rand(0.141, 0.166)))
        q = head + V((s * rand(0.101, 0.128), rand(-0.094, 0.117), rand(0.036, 0.102)))

        def curl(t):
            return path(
                [p, p + 0.041 * s * X + 0.01 * Z, q, q - 0.115 * Z + 0.023 * Y], t
            ) + 0.009 * V((cos(t * 25 + j), sin(t * 25 + j), sin(t * 19 + j)))

        tube(
            curl,
            lambda t: 0.011 * (1.017 - t) ** 0.724,
            H,
            rng.choice([hair, brow, hair, ash, hair]),
            17,
            4,
        )
    for j in range(298):
        z = rand(-259, -68)
        x = rand(4, section(z)[0])
        if x < 83 and z > -194 or x < 128 and z > -121:
            continue
        p = facepos(s * x, z, 1)
        d = rand(0.026, 0.055)

        def lock(t):
            return (
                p
                + (0.012 * t + 0.0027 * sin(12 * t + j)) * F
                + (0.003 * cos(t * 14 + j) - 0.018 * t * t * s) * X
                - d * t * Z
            )

        tube(
            lock,
            lambda t: 0.008 * (1.047 - t) ** 0.85,
            H,
            rng.choice(
                [ash, hair, hair, brow] + ([silver, ash] if z < -212 and x < 86 else [])
            ),
            8,
            4,
        )
    for i in range(61):
        p = facepos(s * rand(1, 43), rand(-137, -113), 4)
        q = facepos(s * rand(68, 92), rand(-174, -139), 16)
        arc(
            [
                p,
                p + 0.009 * F + 0.015 * s * X - 0.009 * Z,
                q,
                q + 0.013 * s * X - 0.031 * Z,
            ],
            lambda t: 0.005 * (1.061 - t),
            H,
            rng.choice((brow, hair, hair, ash)),
            9,
            5,
        )
    ring(head + 0.111 * s * X - 0.071 * Z, 0.013 * X, 0.021 * Z, 0.004, H, gold)
oval(head + 0.076 * Y + 0.012 * Z, 0.115 * X, 0.081 * Y, 0.145 * Z, hair, H, 22, 15)
for i in range(99):
    a = rand(-1.48, 1.48)
    q = head + (0.116 * sin(a)) * X + (0.078 + 0.079 * cos(a)) * Y + 0.058 * Z
    p = head + 0.066 * Y + 0.161 * Z
    arc(
        [p, q + 0.066 * Z - 0.031 * Y, q, q - 0.071 * Z + 0.019 * Y, q - 0.133 * Z],
        lambda t: 0.018 * (1.06 - t),
        H,
        rng.choice([hair, ash, brow, hair]),
        14,
        6,
    )
for j in range(3):
    arc(
        [
            facepos(-81, -73 - j * 7, 2),
            facepos(-117, -103 - j * 7, 2),
            facepos(-145, -164 - j * 6, 1),
        ],
        0.0013,
        H,
        blush,
    )

fabric = finish("Surveyor coat", (0.058, 0.049, 0.038), rough=0.724)
fabric.use_nodes = True
canvas = fabric.node_tree
image = bpy.data.images.new("Hesh • cross weave", width=512, height=512)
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
pix[:, :, :3] = np.clip(thread[:, :, None] * np.array((0.211, 0.169, 0.138)), 0, 1)
image.pixels.foreach_set(pix.ravel())
image.pack()
node = canvas.nodes.new("ShaderNodeTexImage")
node.image = image
canvas.links.new(node.outputs[0], canvas.nodes["Principled BSDF"].inputs["Base Color"])

B = group("Root")


def ell(c, x, y, z, w, m):
    oval(c, x * X, y * Y, z * Z, m, w, 18, 12)


def buckle(p, r, w, tilt=0):
    q = Q(Y, tilt)
    x = q @ (r * X)
    z = q @ (0.734 * r * Z)
    arc([p - x - z, p + x - z, p + x + z, p - x + z, p - x - z], 0.005, w, brass, 16, 6)
    arc([p - z, p + 0.003 * F], 0.004, w, brass, 3, 5)


def coat(u, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.251, 0.192, 0.962),
            (0.266, 0.213, 1.118),
            (0.254, 0.219, 1.218),
            (0.289, 0.221, 1.384),
            (0.317, 0.194, 1.529),
            (0.311, 0.152, 1.637),
            (0.252, 0.147, 1.702),
            (0.108, 0.103, 1.746),
        ],
        u,
    )
    d = 0.007 * sin(16 * a + 5 * u) + 0.005 * sin(27 * a - 9 * u)
    return (
        V(((x + d) * sin(a), -(y + d) * cos(a), z)),
        mix("Root", "Chest", ease((u - 0.213) / 0.256)),
        uv(279 + 23 * sin(a), 224 - 52 * u),
    )


grid(51, 86, coat, panel)
ell(V((0, 0, 1.734)), 0.116, 0.118, 0.172, torso, skin)
ell(V((0, -0.129, 1.644)), 0.153, 0.071, 0.117, torso, skin)
for j in range(13):
    a = j * pi / 6
    arc(
        [
            V((0.063 * k * sin(a), -0.202 + 0.003 * k * k, 1.655 + 0.059 * k * cos(a)))
            for k in [0.38, 0.82, 1]
        ],
        0.002,
        torso,
        hair,
        4,
        4,
    )
for s in sides:

    def edge(t):
        return path(
            [
                V((s * 0.102, -0.046, 1.747)),
                V((s * 0.147, -0.158, 1.708)),
                V((s * 0.134, -0.211, 1.641)),
                V((s * 0.039, -0.235, 1.477)),
            ],
            t,
        )

    tube(edge, 0.025, torso, panel, 24, 11, lambda t, v: uv(308 + 7 * v, 129 + 55 * t))

    def side(u, v):
        a = s * (0.612 + 2.53 * v + 0.14 * u)
        x = 0.269 + 0.067 * sin(2.11 * u)
        return (
            V(
                (
                    x * sin(a),
                    -(0.231 - 0.062 * u) * cos(a),
                    1.176 + u * 0.513 - 0.044 * cos(a) * u,
                )
            ),
            mix("Root", "Chest", ease(u / 0.269)),
            (v, u),
        )

    grid(34, 42, side, fabric, s < 0)
    tube(lambda t: side(t, 0.001)[0], 0.009, lambda t: side(t, 0)[1], reed)

    # Split coat tails, separate from the trousers
    def tail(u, v):
        a = s * (0.478 + 2.681 * v + 0.086 * sin(3 * v + u))
        d = 0.017 * sin(29 * v + u * 3)
        return (
            V(
                (
                    (0.279 + 0.179 * u + d) * sin(a),
                    -(0.219 + 0.151 * u + d) * cos(a),
                    1.174 - u * (0.54 + 0.121 * v + 0.056 * cos(v * 7 + s)),
                )
            ),
            mix("Root", f"Fold.{s}", ease(u / 0.39)),
            (v, u),
        )

    grid(39, 61, tail, fabric, s > 0)
    for j in [0.917, 0.984]:
        tube(lambda t: tail(j, t)[0], 0.005, group(f"Fold.{s}"), reed, 68, 5)
    tube(
        lambda t: tail(0.951 + 0.024 * cos(42 * pi * t), t)[0],
        0.003,
        group(f"Fold.{s}"),
        reed,
        159,
        4,
    )

    # Shoulder cape
    def cap(u, v):
        a = tau * v
        return (
            V(
                (
                    s * (0.237 + 0.125 * u) + (0.101 + 0.023 * u) * cos(a),
                    (0.179 + 0.026 * u) * sin(a),
                    1.689 - 0.236 * u + 0.021 * sin(8 * a) * u + 0.047 * cos(a) * s,
                )
            ),
            mix("Chest", f"Arm.{s}", ease((u + 0.211) / 1.163)),
            uv(160 + 19 * sin(a), 123 + 42 * u),
        )

    grid(19, 49, cap, panel, True)
    tube(lambda t: cap(1, t)[0], 0.007, cap(1, 0)[1], reed, 44, 6)
for j in range(4):

    def scarf(t):
        a = tau * t
        return V(
            (
                (0.184 + 0.019 * j) * sin(a),
                -(0.212 + 0.014 * j) * cos(a) + 0.021,
                1.757
                - 0.016 * j
                - 0.213 * max(0, cos(a)) ** 2
                + 0.026 * sin(2 * a + j * 0.31),
            )
        )

    tube(
        scarf,
        0.021,
        torso,
        panel,
        64,
        9,
        lambda t, v: uv(305 + 6 * sin(t * tau), 166 + 18 * v),
    )


def baldric(t):
    return path(
        [
            V((-0.258, 0.162, 1.637)),
            V((-0.24, 0.041, 1.746)),
            V((-0.218, -0.166, 1.671)),
            V((-0.14, -0.248, 1.58)),
            V((0.111, -0.25, 1.314)),
            V((0.241, -0.169, 1.16)),
        ],
        t,
    )


grid(
    56,
    7,
    lambda t, v: (
        baldric(t) + (v - 0.5) * (0.069 * X + 0.057 * Z),
        torso,
        uv(204 + 16 * v, 135 + 11 * t),
    ),
    panel,
)
for s in sides:
    tube(
        lambda t: baldric(t) + s * (0.036 * X + 0.029 * Z), 0.006, torso, skinny, 39, 6
    )
for t in [0.562, 0.732, 0.875]:
    buckle(baldric(t) + 0.008 * F, 0.043, torso, 0.71)
for i in range(5):
    ring(
        V((0, 0, 1.096 + 0.032 * i)),
        (0.288 - 0.005 * i) * X,
        0.242 * Y,
        0.023,
        B,
        skinny if i < 3 else rust,
        51,
        9,
    )
buckle(V((-0.025, -0.269, 1.144)), 0.047, B)
buckle(V((-0.087, -0.251, 1.217)), 0.036, B, 0.08)
# Long red woven sash with loose fringe
for j in range(2):
    w = group("Sash")

    def hanging(t, v):
        return (
            V(
                (
                    -0.014 - 0.055 * j + 0.022 * sin(7 * t + j) + 0.097 * (v - 0.5),
                    -0.247 - 0.141 * t - 0.018 * j + 0.012 * cos(9 * v + 3 * t),
                    1.152 - t * (0.713 - 0.273 * j + 0.019 * v),
                )
            ),
            w,
            uv(247 + 15 * v, 325 + 44 * t),
        )

    grid(39, 14, hanging, panel, True)
    for i in range(12):
        q = hanging(1, i / 11)[0]
        arc([q, q + 0.005 * X - 0.026 * Z, q - 0.051 * Z], 0.003, w, rust, 5, 5)
# Compass in its own gimbal
p = V((-0.209, -0.245, 1.429))
ring(p + 0.091 * Z, 0.016 * X, 0.023 * Z, 0.004, torso, brass)
for r, m in [(0.071, gold), (0.059, brass), (0.017, gold)]:
    ring(p, r * X, r * Z, 0.005, torso, m)
for i in range(8):
    a = tau * i / 8
    arc(
        [p, p + 0.064 * (X * cos(a) + Z * sin(a))],
        lambda t: 0.009 * (1.033 - t),
        torso,
        brass,
        5,
        6,
    )
bead(p, 0.011, torso, pearl)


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
        [0.133, 0.151, 0.151, 0.149, 0.122, 0.109, 0.096, 0.084, 0.082],
        lambda u, v: uv(155 + 11 * sin(tau * v), 504 + 102 * u),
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
        [0.126, 0.124, 0.119, 0.105, 0.105, 0.083, 0.067, 0.062, 0.052],
        lambda u, v: uv(
            (146 - 37 * u if u < 0.564 else 111 - 8 * u) + 9 * sin(tau * v),
            (216 + 65 * u if u < 0.564 else 277 + 13 * u),
        ),
    )
    textile(a, 0.125 * X, 0.146 * Y, 0.123 * Z, group(upper), (153, 139))
    for j in [0.409, 0.438, 0.479, 0.518]:
        tube(
            lambda t: sleeve(j + 0.01 * sin(11 * t + j * 44), t),
            0.019,
            sw(j),
            panel,
            33,
            8,
            lambda t, v: uv(119 + 9 * v, 235 + 12 * t),
        )
    if s < 0:
        grid(
            13,
            24,
            lambda u, v: (
                sleeve(0.601 + 0.293 * u, v)
                + 0.005 * (X * cos(tau * v) + Y * sin(tau * v)),
                sw(0.601 + 0.293 * u),
                uv(101 + 13 * sin(v * tau), 296 + 28 * u),
            ),
            panel,
        )
        for j in [0.622, 0.701, 0.84, 0.891]:
            tube(lambda t: sleeve(j, t), 0.008, sw(j), tin, 29, 6)
        tube(
            lambda t: sleeve(0.751 + 0.122 * sin(5 * tau * t), t),
            0.004,
            sw(0.75),
            brass,
            64,
            5,
        )
    else:
        for j in [0.771, 0.803, 0.841, 0.869]:
            tube(
                lambda t: sleeve(j + 0.009 * cos(j * 61 + t * 6), t),
                0.011,
                sw(j),
                skinny,
                27,
                6,
            )
    for j in [0.539, 0.612, 0.676, 0.742, 0.811]:
        tube(
            lambda t: leg(j + 0.038 * s * cos(tau * t + j * 11), t),
            0.011,
            lw(j),
            skinny,
            32,
            7,
        )
    hand = group(f"Hand.{s}")
    ell(h - 0.057 * Z, 0.043, 0.061, 0.084, hand, skin)
    arc(
        [
            h - 0.017 * s * X,
            h - 0.031 * s * X + 0.051 * F - 0.041 * Z,
            h - 0.059 * s * X + 0.073 * F - 0.103 * Z,
            h - 0.072 * s * X + 0.066 * F - 0.126 * Z,
        ],
        lambda t: 0.021 - 0.007 * t,
        hand,
        skin,
        16,
        9,
    )
    for i in range(4):
        p = h - 0.097 * Z + 0.028 * s * X + (0.042 - 0.026 * i) * F
        length = [0.098, 0.109, 0.101, 0.082][i]
        w = group(f"Finger.{s}.{i}")

        def digit(t):
            return (
                p - 0.044 * s * X * t * t - t * length * Z + 0.009 * (1.5 - i) * F * t
            )

        tube(
            digit, lambda u: 0.0151 + 0.0013 * cos(13 * u) - 0.0032 * u, w, skin, 14, 9
        )
        ell(digit(1), 0.011, 0.012, 0.011, w, skin)
        ell(digit(0.89) + 0.011 * s * X, 0.003, 0.009, 0.01, w, reed)
        if i == 2:
            ring(p - 0.026 * Z, 0.015 * X, 0.015 * Y, 0.0028, w, brass, 12, 5)


# Rounded, partly filled packs, gusset, flap and strap seams
def satchel(c, x, y, z, w, flap, material, photo):
    def side(t, a):
        d = (
            0.986
            - 0.243 * abs(t * 2 - 1) ** 7
            + 0.034 * sin(6 * a + 3 * t) * sin(pi * t)
        )

        def power(q):
            return abs(q) ** 0.587 * (1 if q >= 0 else -1)

        return c + V((x * d * power(sin(a)), -y * d * power(cos(a)), z * (2 * t - 1)))

    grid(
        21,
        52,
        lambda t, v: (
            side(t, v * tau),
            w,
            uv(photo[0] + 12 * cos(tau * v), photo[1] + 26 * t),
        ),
        panel,
    )
    ell(c + 0.942 * z * Z, 0.897 * x, 0.822 * y, 0.124 * z, w, material)
    ell(c - 0.942 * z * Z, 0.897 * x, 0.822 * y, 0.127 * z, w, material)
    for i in [0.067, 0.907]:
        tube(lambda t: side(i, t * tau), 0.007, w, skinny, 51, 7)
    for s in sides:
        p = c + 0.553 * x * s * X + 1.042 * flap * y * Y
        arc(
            [
                p - 0.947 * z * Z,
                p + 0.243 * z * Z,
                p + 0.913 * z * Z,
                c + 0.553 * x * s * X + 0.996 * z * Z,
            ],
            0.014,
            w,
            skinny,
        )
        buckle(p + 0.146 * z * Z + 0.013 * flap * Y, 0.029, w)

    def lid(u, v):
        return (
            c
            + (v - 0.5) * 1.921 * x * X
            + (1.036 * z - u * z * (0.772 + 0.106 * sin(pi * v))) * Z
            + flap * y * (0.173 + 0.918 * sin(pi * min(0.5, u * 1.74))) * Y
        )

    grid(
        17,
        29,
        lambda t, v: (lid(t, v), w, uv(photo[0] + 21 * v, photo[1] - 17 * t)),
        panel,
        flap < 0,
    )
    tube(lambda t: lid(1, t), 0.008, w, reed, 22, 6)


w = group("Pack")
satchel(case + 0.14 * Y - 0.25 * Z, 0.314, 0.201, 0.392, w, 1, skinny, (85, 139))
for s in sides:
    satchel(
        case + 0.278 * s * X + 0.113 * Y - 0.191 * Z,
        0.113,
        0.122,
        0.132,
        w,
        1,
        skinny,
        (141, 365),
    )
    arc(
        [
            case + 0.213 * s * X - 0.56 * Z,
            case + 0.221 * s * X + 0.169 * Z,
            V((s * 0.241, 0, 1.732)),
            V((s * 0.301, -0.132, 1.523)),
            V((s * 0.271, -0.124, 1.228)),
        ],
        0.024,
        w,
        skinny,
        28,
        9,
    )
satchel(
    V((-0.293, -0.21, 0.961)),
    0.118,
    0.084,
    0.144,
    group("Chart"),
    -1,
    skinny,
    (155, 376),
)
for j in range(3):
    p = V((-0.352 + 0.061 * j, -0.207, 1.041))
    tube(
        lambda t: p + t * (0.149 + 0.037 * cos(3 * j)) * Z + 0.025 * t * X,
        0.022,
        group("Chart"),
        bone,
    )
    ring(p + 0.019 * Z, 0.026 * X, 0.026 * Y, 0.003, group("Chart"), reed)
w = group("Roll")
tube(
    lambda t: roll + (t - 0.5) * 0.894 * X,
    lambda t: 0.135 + 0.008 * cos(17 * t) + 0.007 * sin(49 * t),
    w,
    panel,
    56,
    31,
    lambda t, v: uv(127 + 58 * t, 61 + 27 * v),
)
for s in sides:
    p = roll + 0.447 * s * X
    ell(p, 0.009, 0.137, 0.137, w, fabric)

    def spiral(t):
        a = tau * 3.73 * t
        return p + 0.008 * s * X + (0.012 + 0.119 * t) * (cos(a) * Y + sin(a) * Z)

    tube(spiral, 0.013, w, reed, 114, 8)
    tube(lambda t: spiral(t) + 0.011 * s * X, 0.005, w, rust, 121, 5)
    for t in [0.212, 0.235, 0.392]:
        ring(roll + t * s * X, 0.148 * Y, 0.148 * Z, 0.016, w, skinny, 32, 7)
    p = cups[s]
    c = p - 0.16 * Z + 0.024 * s * X
    q = group(f"Cup.{s}")
    arc(
        [p + 0.091 * Z - 0.036 * s * X, p, c + 0.069 * Z - 0.042 * s * X],
        0.009,
        w,
        skinny,
    )
    ring(c + 0.079 * Z, 0.088 * X, 0.104 * Z, 0.008, q, tin)
    tube(
        lambda t: c + (t - 0.5) * 0.151 * Z, lambda t: 0.069 + 0.018 * t, q, tin, 11, 24
    )
    ell(c - 0.074 * Z, 0.068, 0.068, 0.004, q, tin)
    ring(c + 0.076 * Z, 0.088 * X, 0.088 * Y, 0.006, q, brass)
    ring(c + 0.009 * Z + 0.084 * s * X, 0.027 * X, 0.047 * Z, 0.007, q, tin)
# Hollow brass cases hold four marked survey rods.
for i, (p, goal) in enumerate(stations):
    for j in range(2):
        q = p - (0.096 + 0.117 * j) * Z
        tube(lambda t: q - 0.068 * t * Z, 0.032, B, skinny, 7, 12)
        for t in [0, 0.063]:
            ring(q - t * Z, 0.033 * X, 0.033 * Y, 0.004, B, brass, 15, 6)
        buckle(q + 0.034 * F - 0.029 * Z, 0.02, B)
    w = group(f"Survey.{i}")
    tube(lambda t: p - t * 0.483 * Z, 0.021, w, wood, 10, 14)
    ell(p, 0.024, 0.024, 0.028, w, brass)
    for j in range(13):
        ring(
            p - (0.023 + 0.036 * j) * Z,
            0.022 * X,
            0.022 * Y,
            0.0026,
            w,
            brass if j % 3 == 0 else tin,
            14,
            5,
        )
    tube(
        lambda t: p - (0.451 + 0.041 * t) * Z,
        lambda t: 0.023 - 0.019 * t,
        w,
        gold,
        8,
        10,
    )
    w = group(f"Point.{i}")
    c = p - 0.492 * Z
    # Collapsed survey seal expands on touchdown
    for r in [0.331, 0.458]:
        ring(c, r * X, r * Y, 0.009, w, fire, 47, 6)
    for j in range(12):
        a = tau * j / 12
        tube(
            lambda t: c
            + (0.326 + 0.131 * t) * (X * cos(a) + Y * sin(a))
            + 0.047 * sin(pi * t) * Z,
            0.006,
            w,
            fire,
            6,
            5,
        )
mesh.finish("Last survey")
counts = dict(Idle=116, Move=48, Attack=106, Hit=30, Victory=114, Yield=81)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 106, b / 106, c / 106, d / 106)

    walk = float(name == "Move")
    read = cue(2, 19, 31, 52)
    thrust = cue(20, 36, 61, 85)
    repack = cue(63, 78, 84, 104)
    hit = beat("Hit", 0, 0.204, 0.243, 0.532)
    back = beat("Hit", 0.273, 0.658, 0.719, 0.938)
    look = beat("Idle", 0.128, 0.362, 0.514, 0.839)
    cry = beat("Victory", 0.05, 0.362, 0.693, 0.964)
    salute = beat("Victory", 0.196, 0.473, 0.582, 0.814)
    kneel = beat("Yield", 0.071, 0.726)
    drop = beat("Yield", 0.343, 0.924)
    b = sin(p)
    shift = V(
        (
            0.019 * b
            + 0.041 * walk * sin(p)
            + 0.057 * read
            - 0.052 * thrust
            - 0.078 * hit,
            0.014 * cos(p)
            + 0.107 * read
            - 0.136 * thrust
            + 0.107 * hit
            - 0.076 * kneel,
            -0.014
            + 0.011 * b
            - 0.033 * walk
            - 0.027 * walk * cos(2 * p)
            - 0.081 * read
            - 0.052 * thrust
            - 0.078 * hit
            - 0.173 * kneel,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        target = h + walk * (
            0.239 * cos(phase) * Y + 0.159 * max(0, sin(phase)) ** 2 * Z
        )
        uq, lq, delta = solve(a, k, h, a + shift, target, F + 0.261 * s * X)
        key(f"Thigh.{s}", uq, delta)
        key(f"Shin.{s}", uq.inverted() @ lq)
        key(f"Foot.{s}", lq.inverted())
        key(
            f"Fold.{s}",
            Q(
                X,
                -0.04
                - 0.091 * walk
                + 0.12 * walk * cos(phase)
                - 0.096 * thrust
                + 0.109 * read
                - 0.198 * kneel,
            )
            @ Q(
                Y,
                -s
                * (
                    0.071
                    + 0.023 * sin(2 * p)
                    + 0.137 * walk
                    + 0.119 * hit
                    + 0.151 * kneel
                ),
            ),
            0.081 * kneel * Z,
        )
    turn = Q(
        Z,
        0.048 * b
        + 0.121 * walk * cos(p)
        + 0.291 * read
        - 0.207 * thrust
        + 0.227 * repack
        - 0.182 * hit
        + 0.164 * look,
    ) @ Q(
        X,
        0.053
        + 0.03 * cos(p)
        + 0.093 * walk
        + 0.097 * read
        + 0.123 * thrust
        - 0.216 * hit
        + 0.167 * back
        + 0.427 * kneel
        - 0.147 * cry,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.056
            + 0.098 * b
            + 0.312 * look
            - 0.163 * read
            + 0.217 * thrust
            - 0.222 * back
            - 0.247 * cry,
        )
        @ Q(
            X,
            -0.218
            + 0.053 * cos(2 * p)
            + 0.128 * look
            + 0.297 * read
            - 0.09 * thrust
            + 0.191 * repack
            + 0.207 * hit
            - 0.219 * cry
            + 0.196 * salute
            + 0.391 * drop,
        ),
    )
    key(
        "Pack",
        Q(
            X,
            0.024 * b
            - 0.069 * walk * cos(2 * p)
            + 0.038 * read
            - 0.027 * thrust
            + 0.046 * hit
            - 0.031 * kneel,
        ),
    )
    key("Roll", Q())
    key(
        "Sash",
        Q(
            X,
            -0.122
            + 0.086 * b
            - 0.181 * walk
            - 0.123 * read
            - 0.224 * thrust
            + 0.142 * hit
            - 0.316 * kneel,
        )
        @ Q(Y, 0.099 * b - 0.161 * thrust),
    )
    key(
        "Chart",
        Q(
            X,
            -0.115
            + 0.067 * b
            - 0.12 * walk
            + 0.047 * read
            - 0.181 * thrust
            + 0.119 * hit
            - 0.241 * kneel,
        ),
    )
    for s, (a, k, h) in arms.items():
        phase = p + pi * (s > 0)
        key(
            f"Cup.{s}",
            Q(
                X,
                0.116 * sin(2 * p + s)
                + 0.248 * walk * sin(phase)
                - 0.218 * read
                + 0.171 * thrust
                - 0.243 * hit
                - 0.123 * drop,
            )
            @ Q(
                Y, -s * (0.148 + 0.071 * b + 0.246 * cry + 0.151 * walk + 0.167 * back)
            ),
        )
        q = cue(
            25 if s == -1 else 40,
            35 if s == -1 else 49,
            44 if s == -1 else 65,
            74 if s == -1 else 82,
        )
        pos = (
            h
            + V((0.076 * s, 0.133, 0.128)) * hit
            + V((0.048 * s, 0.226 * cos(phase), 0.044)) * walk
            + V((-0.101 * s, -0.239, 0.312)) * read
            + V((0.084 * s, -0.211, 0.266)) * thrust
            + V((-0.159 * s, -0.239, 0.218)) * q
            + V((0.217 * s, -0.152, 0.592)) * cry
            + V((-0.344 * s, -0.236, 0.293)) * salute
            + V((0.098 * s, -0.201, 0.104)) * kneel
        )
        rot = Q(
            X,
            -0.117
            + 0.121 * cos(phase) * walk
            - 0.664 * read
            - 0.481 * thrust
            - 0.847 * q
            + 0.382 * hit
            - 1.649 * cry
            + 0.277 * salute
            - 0.469 * kneel,
        )
        start = chest + turn @ (a - chest)
        uq, lq, delta = solve(
            a, k, h, start, pos, X * s * 0.546 + Y * 0.417 - Z * 0.744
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
                        0.198
                        + 0.053 * i
                        + 0.077 * cos(2 * p + i)
                        + 0.324 * read
                        + 0.317 * hit
                        + 0.257 * kneel
                        - 0.217 * q
                    ),
                ),
            )
    for i, (p0, goal) in enumerate(stations):
        f = 39 + 8 * i
        out = cue(f - 27, f, f + 9, f + 35)
        lift = sin(pi * out)
        pos = p0.lerp(goal - shift, out) + 1.12 * lift * Z
        key(f"Survey.{i}", Q(Y, 0.274 * lift * (1 if i % 2 else -1)), pos - p0)
        key(f"Point.{i}", Q(Z, 0.526 * out))
        scale = 0.002 + 0.998 * cue(f - 4, f, f + 4, f + 9)
        mark = rig.pose.bones[f"Point.{i}"]
        mark.scale = (scale,) * 3
        mark.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
