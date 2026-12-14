"""Linn Spoke • Tender of the eight cots. Blender 4.3 -- model.glb."""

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
    "Linn Spoke", bpy.data.armatures.new("The empty ward")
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
rng = random.Random(95281)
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
    knee = V((s * 0.152, -0.083, 0.578))
    ankle = V((s * 0.151, -0.043 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.235, 0, 1.638))
    elbow = V((s * 0.337, -0.031, 1.295))
    wrist = V((s * 0.422, -0.207, 1.103))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.247 * s * X, chest + 0.376 * s * X - 0.818 * Z, "Root")
    joint(
        f"Veil.{s}",
        head + 0.113 * s * X + 0.053 * Y,
        head + 0.224 * s * X + 0.185 * Y - 0.357 * Z,
        "Head",
    )
    joint(f"Drape.{s}", elbow, elbow - 0.33 * Z, "Root")
    w = V((0.122 * s, 0.127, 1.492))
    joint(f"Wing.{s}", w, w + 0.497 * s * X + 0.382 * Z, "Chest")
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.087 * F
joint("Crook", rail, rail + 0.17 * Z, "Hand.-1")
joint("Handle", bail, bail + 0.21 * Z, "Hand.1")
joint("Lamp", bail - 0.146 * Z, bail - 0.387 * Z, "Handle")
hub = rail + 0.421 * Z
joint("Wheel", hub, hub + 0.256 * Z, "Crook")
for j in range(8):
    a = tau * j / 8
    bed = hub + 0.292 * (X * sin(a) + Z * cos(a))
    joint(f"Cot.{j}", bed, bed + 0.119 * Z, "Wheel")

mesh.sculpt()
panel = mesh.front = paint(
    "Amber shroud",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/linn_spoke.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.721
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


skin = finish("Field skin", (0.261, 0.173, 0.118), rough=0.87)
blush = finish("Rosehip", (0.174, 0.079, 0.046), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Chestnut", (0.071, 0.039, 0.023), rough=0.728)
silver = finish("White gold", (0.362, 0.261, 0.149), rough=0.735)
ash = finish("Raw silk", (0.186, 0.107, 0.062), rough=0.84)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old brass", (0.438, 0.237, 0.081), 0.72, 0.36)
tar = finish("Nubuck", (0.026, 0.017, 0.014), 0.07, 0.67)
ebony = finish("Black glass", (0.009, 0.007, 0.011), 0.51, 0.171)
linen = finish("Unbleached gauze", (0.383, 0.273, 0.172), rough=0.911)
gilt = finish("Aureole", (0.771, 0.411, 0.139), 0.77, 0.32)
flax = finish("Waxed voile", (0.329, 0.244, 0.174), rough=0.865)
red = finish("Tarnish", (0.129, 0.063, 0.027), 0.381, 0.457)
charcoal = finish("Brocade", (0.241, 0.167, 0.088), 0.166, 0.652)
honey = finish("Embers", (0.817, 0.279, 0.042), 0.216, 0.212, 1.442)


def uv(x, y):
    return (x / 721, 1 - y / 721)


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
mm = 0.000554


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-273, 55, -132, 67),
    (-246, 96, -97, 111),
    (-219, 128, -55, 156),
    (-167, 144, -33, 179),
    (-119, 166, -17, 194),
    (-71, 179, -2, 213),
    (-31, 184, 2, 218),
    (0, 179, 11, 221),
    (56, 172, 14, 221),
    (117, 179, 24, 218),
    (169, 167, 27, 206),
    (224, 135, 31, 169),
    (265, 81, 36, 113),
    (283, 1, 35, 1),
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
    f = -23 * g(x - 111, z + 66, 54, 44) + 19 * g(x - 119, z + 145, 46, 39)
    f += 26 * g(x - 81, z - 3, 55, 32) - 17 * g(x - 74, z - 39, 62, 24)
    f -= (
        21 * g(x, z - 16, 21, 63)
        + 32 * g(x, z + 32, 25, 59)
        + 49 * g(x, z + 82, 29, 29)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 12 * g(x, z + 103, 16, 19)
    f += 8 * g(x - (44 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 22 * g(x, z + 151, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
    f += 8 * g(x, z + 201, 49, 13) - 13 * g(x, z + 241, 59, 29)
    f += 4 * g(x - 86, z + 39 + 0.004 * (x - 74) ** 2, 46, 6) + 3 * g(
        x - 152, z - 12, 28, 5
    )
    f += 3 * g(x - 13, z - 53, 6, 24) + 2 * cos(0.31 * z + 0.07 * x) * g(
        x - 119, z + 7, 38, 27
    )
    f += 4 * g(x - 91 + 0.37 * (z + 139), z + 157, 4, 43)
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


art = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
aw, ah = art.size
pixels = np.array(art.pixels[:]).reshape(ah, aw, 4)[::-1, :, :3]
px = (408 + 0.132 * x + 0.004 * z) * aw / 721
py = (69 - 0.114 * z + 0.000041 * z * z + 0.007 * x) * ah / 721
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(771).normal(0.911, 0.039, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.219 * dapple(78, 2, 46, 31) + 0.103 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.582, 0.451, 0.384])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.334 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Angelic pallor", (0.169, 0.087, 0.054), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Linn Spoke • Hollow Abbey", width=W, height=D)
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
oval(head - 0.207 * Z, 0.073 * X, 0.076 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -4 + 2 * u + f * (-12 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel sap " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Linn Spoke iris " + str(s), width=192, height=64)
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
                        (0.234 + tint, 0.227 + tint, 0.156 + tint)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00105, H, pearl)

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
    x = 147 * (u - 0.5)
    z = (
        -159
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
rgba[:, :, :3] = np.array([0.438, 0.309, 0.257]) + grad * np.array(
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
# Dark undercut and iron-grey corkscrew locks pressed out of the hood.
oval(head + 0.061 * Z + 0.041 * Y, 0.114 * X, 0.131 * Y, 0.133 * Z, hair, H, 31, 22)
for i in range(31):
    a = (i - 15) * 0.093
    base = head + V(
        (0.11 * sin(a), -0.09 + 0.089 * (1 - cos(a)), 0.131 * cos(a) + 0.036)
    )
    k = rand(0.068, 0.117) + 0.074 * abs(sin(a)) ** 3
    phase = rand(0, tau)

    def spiral(t):
        b = phase + 18 * t
        return base + V(
            (
                0.008 * cos(b) + 0.051 * sin(a) * t,
                0.01 * sin(b) - 0.019 * t,
                -k * t + 0.022 * (1 - cos(t * pi)),
            )
        )

    tube(
        spiral,
        lambda t: 0.008 - 0.005 * t,
        H,
        rng.choice([ash, ash, hair, silver]),
        34,
        6,
    )
    tube(lambda t: spiral(t) + 0.007 * F, 0.00185, H, silver, 34, 4)
for i in range(22):
    s = rng.choice(sides)
    a = rand(0.904, 1.499)
    b = rand(0, tau)

    def cork(t):
        return head + V(
            (
                s * (0.113 + 0.011 * cos(b + t * 24) + 0.022 * t),
                -0.096 + 0.021 * sin(t * 23 + b) + 0.032 * sin(a * 3),
                0.067 - t * (0.137 - 0.028 * cos(b)),
            )
        )

    tube(cork, lambda t: 0.0061 - 0.0045 * t, H, rng.choice([hair, ash, silver]), 43, 5)
for s in sides:
    ear = pt(s * 179, -24, -53)
    tip = ear + V((s * 0.106, 0.084, 0.021))
    arc(
        [ear, ear + V((0.046 * s, 0.027, 0.002)), tip],
        lambda t: 0.029 * (1 - t) ** 0.67,
        H,
        skin,
        13,
        8,
    )
    arc(
        [ear + V((s * 0.014, -0.019, 0.011)), tip],
        lambda t: 0.006 * (1 - t),
        H,
        blush,
        9,
    )
    for i in range(3):
        pin = ear + V((s * (0.019 + 0.017 * i), 0.014 * i, -0.031 + 0.006 * i))
        ring(pin, 0.014 * X, 0.024 * Z, 0.003, H, gilt)
        bead(pin - 0.024 * Z, 0.008, H, pearl)

    def crook(t):
        a = t * 5.14
        return head + V(
            (
                s * (0.085 + 0.101 * t + 0.062 * sin(a)),
                0.017 + 0.043 * sin(a * 1.3),
                0.056 + 0.049 * (1 - cos(a)) + 0.114 * t,
            )
        )

    tube(crook, lambda t: 0.048 * (1 - t) ** 0.8, H, red, 48, 14)
    for j in range(19):
        t = 0.048 * j
        tube(
            lambda v: crook(t + 0.026 * v),
            0.049 * (1 - t) ** 0.79,
            H,
            gilt if j in [6, 12] else brass,
            6,
            11,
        )
    w = group(f"Veil.{s}")
    # A torqued curl held by three strings of pearls.
    for j in range(6):
        a = tau * j / 6

        def twist(t):
            b = a + 19 * t
            return head + V(
                (
                    s * (0.094 + 0.038 * t + 0.021 * sin(b) + 0.017 * sin(t * 11)),
                    0.051 + 0.078 * t + 0.022 * cos(b) - 0.251 * t * (s < 0),
                    0.074 - 0.449 * t,
                )
            )

        tube(twist, lambda t: 0.016 - 0.008 * t, w, hair if j % 2 else ash, 39, 7)
        tube(lambda t: twist(t) + 0.009 * F, 0.002, w, silver, 39, 4)
    for j in range(3):
        t = 0.413 + j * 0.203
        knot = twist(t)
        ring(knot, 0.024 * X, 0.022 * Y, 0.005, w, gilt)
        bead(knot + 0.011 * F, 0.011, w, pearl)
disc = head + 0.221 * Y
ring(disc, 0.221 * X, 0.224 * Z, 0.006, torso, gilt, 88)
for j in range(16):
    a = tau * j / 16
    ray = sin(a) * X + cos(a) * Z
    tube(
        lambda t: disc + ray * (0.196 + t * (0.129 if j % 2 == 1 else 0.059)),
        lambda t: 0.005 * (1 - t) ** 0.77,
        torso,
        brass,
    )
    bead(disc + 0.221 * ray, 0.009, torso, gilt)
# Ringlets wound back over the crown in two braided banks.
for i in range(29):
    s = 1 if i % 2 else -1
    a = 0.021 + 0.039 * (i // 2)
    phase = i * 0.571

    def braid(t):
        b = 2.519 * t - 0.838
        return head + V(
            (
                s * (0.122 * sin(a * 2.753) + 0.009 * cos(phase + 19 * t)),
                0.041 + 0.141 * cos(b) * cos(a * 1.58) + 0.006 * sin(13 * t + phase),
                0.171 * sin(b) * cos(a * 1.59) + 0.019,
            )
        )

    tube(
        braid, lambda t: 0.016 * (1 - 0.37 * t), H, rng.choice([ash, hair, hair]), 28, 6
    )
    tube(lambda t: braid(t) + 0.014 * Y, 0.002, H, silver, 28, 4)
# Wisps sweep away from the tiny point in her hairline.
for s in sides:
    for j in range(10):
        h = j / 9

        def lock(t):
            a = t * (1.461 + 0.138 * h)
            z = 0.074 + 0.062 * h + 0.018 * sin(t * pi * 1.54) - 0.049 * t * t
            p = head + V(
                (
                    s * (0.108 + 0.009 * h) * sin(a),
                    -0.092 * cos(a) + 0.017 - 0.023 * sin(a) + 0.044 * h * h,
                    z,
                )
            )
            return p + V(
                (
                    s * 0.006 * cos(j * 2 + 15 * t),
                    0.004 * cos(j + 23 * t),
                    0.007 * sin(14 * t + j),
                )
            )

        tube(lock, lambda t: 0.011 * (1 - 0.419 * t), H, hair if j % 2 else ash, 27, 7)
        tube(lambda t: lock(t) + 0.009 * F, 0.0019, H, silver, 27, 4)
ring(head - 0.237 * Z, 0.088 * X, 0.089 * Y, 0.006, torso, gilt)


def jacket(t, a):
    x, y, z = profile(
        [
            (0.277, 0.206, 1.053),
            (0.234, 0.181, 1.174),
            (0.213, 0.179, 1.328),
            (0.251, 0.213, 1.477),
            (0.263, 0.186, 1.569),
            (0.257, 0.137, 1.633),
            (0.117, 0.111, 1.723),
        ],
        t,
    )
    d = 0.005 * sin(19 * a + 7 * t) + 0.003 * cos(39 * t - 9 * a)
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.074) / 0.236))


grid(
    36,
    74,
    lambda t, v: (jacket(t, v * tau), jt(t), uv(387 + 28 * sin(v * tau), 238 - 79 * t)),
    panel,
)
for s in sides:
    for i in range(2):
        tube(
            lambda t: jacket(t, s * (0.014 + 0.037 * i + 0.331 * t)),
            0.008,
            jt,
            gilt if i else tar,
            41,
        )
    for i in range(7):
        t = 0.34 + 0.059 * i
        bead(jacket(t, s * (0.137 + 0.331 * t)), 0.012, jt(t), brass)


def skirt(t, v):
    a = v * pi
    d = (0.005 + 0.023 * t) * sin(16 * a + 5 * t) + 0.006 * cos(27 * a - 8 * t)
    return V(
        (
            (0.237 + 0.189 * t**0.91 + d) * sin(a),
            -(0.192 + 0.176 * t**0.76 + d) * cos(a),
            1.196 - 0.971 * t + 0.032 * sin(7 * a) * t**4,
        )
    )


def swt(t, v):
    q = ease(t * 1.37)
    f = ease((0.573 - abs(v)) / 0.318)
    fade = ease((1 - abs(v)) / 0.21)
    return (
        ("Root", 1 - q * fade),
        ("Hem", q * f * fade),
        (f"Flap.{1 if v>=0 else -1}", q * (1 - f) * fade),
    )


for layer in range(3):
    width = [1, 0.923, 0.59][layer]
    length = [1, 0.918, 0.784][layer]

    def skirtpoint(t, v):
        q = v * width + (1 - abs(v)) * (-0.152 + (0.193 + 0.051 * layer) * t**1.3 * s)
        a = q * pi
        return (
            skirt(t * length, q)
            + 0.017 * layer * (sin(a) * X - cos(a) * Y)
            + t**2 * layer * 0.061 * (1 - cos(a)) * Z
        )

    def weight(t, v):
        return swt(t * length, v * width)

    def grain(t, v):
        return uv(341 + 37 * v, 293 + 226 * t)

    for s in sides:
        grid(
            36,
            55,
            lambda t, v: (skirtpoint(t, v * s), weight(t, v * s), grain(t, v * s)),
            panel,
            True,
        )
        for t in [0.942, 1]:
            tube(
                lambda v: skirtpoint(t, v * s),
                0.005,
                lambda v: weight(t, v * s),
                gilt,
                53,
            )
        tube(lambda t: skirtpoint(t, 0), 0.008, lambda t: weight(t, 0), brass, 52)
        stitch(
            lambda t: skirtpoint(t, 0.013 * s),
            lambda t: weight(t, 0.013 * s),
            linen,
            59,
            0.002,
        )
        for j in range(12):
            t = 0.077 * j + 0.063
            p = skirtpoint(t, 0)
            bead(p, 0.008, weight(t, 0), pearl)


# A double belt secures the angled opening.
def girdle(v):
    a = v * tau
    return V((0.269 * sin(a), -0.221 * cos(a), 1.166 + 0.054 * sin(a)))


for t in [-1, 0, 1]:
    tube(lambda v: girdle(v) + 0.033 * t * Z, 0.022, waist, tar if t else red, 72)
    for j in range(26):
        bead(
            girdle(j / 26)
            + 0.033 * t * Z
            + 0.022 * V((sin(j * tau / 26), -cos(j * tau / 26), 0)),
            0.007,
            waist,
            gilt,
        )
for s in sides:
    p = girdle(0.139 * s) - 0.143 * Z + 0.041 * s * X
    oval(p, 0.064 * X, 0.067 * Y, 0.111 * Z, pearl, waist)
    for j in range(7):
        a = tau * j / 7
        tube(
            lambda t: p
            + 0.07 * sin(t * pi) * (X * cos(a + 1.44 * t) + Y * sin(a + 1.44 * t))
            + 0.112 * Z * cos(t * pi),
            0.004,
            waist,
            brass,
            16,
        )
    arc([girdle(0.139 * s), p + 0.111 * Z], 0.018, waist, brass)
    ring(p, 0.065 * X, 0.068 * Y, 0.004, waist, gilt)
    for j in range(3):
        tube(
            lambda t: jacket(0.24 + 0.67 * t, s * (0.19 + 0.061 * j + 0.619 * t))
            + 0.012 * F,
            0.023 if j == 0 else 0.006,
            torso,
            tar if j == 0 else gilt,
            26,
        )


# From shoulder to hip, the loose outer stole bears the sign of the ward.
def cloth(t, v):
    return V(
        (
            0.209 + 0.153 * t + 0.211 * v - 0.159 * v * t,
            -0.071 - 0.107 * t - 0.089 * sin(7 * v + 3 * t) + 0.154 * v,
            1.636 - 0.887 * t - 0.084 * v + 0.068 * sin(5 * v + 1) * t,
        )
    )


grid(
    37,
    32,
    lambda t, v: (
        cloth(t, v),
        mix("Chest", "Root", ease(t * 1.511)),
        uv(442 + 31 * v, 246 + 224 * t),
    ),
    panel,
    True,
)
for v in [0, 1]:
    tube(
        lambda t: cloth(t, v),
        0.005,
        lambda t: mix("Chest", "Root", ease(t * 1.511)),
        brass,
        43,
    )
# Opposite wing arcs leave the wheel clear over the right shoulder.
for s in sides:
    w = group(f"Wing.{s}")

    def frame(t):
        if s < 0:
            return V(
                (
                    -0.111 - 0.868 * t,
                    0.17 + 0.336 * t,
                    1.476 - 0.576 * t * t - 0.091 * sin(t * pi),
                )
            )
        return V(
            (
                0.104 + 0.779 * t,
                0.154 + 0.233 * t,
                1.484 + 0.316 * t + 0.212 * sin(t * pi) - 0.169 * sin(t * tau),
            )
        )

    tube(frame, lambda t: 0.066 * (1 - t**2) ** 0.76, w, linen, 41, 11)
    for layer in range(3):
        for i in range(17):
            q = i / 16

            def rachis(t):
                return frame(q) + V(
                    (
                        s * (0.296 * t + 0.148 * sin(pi * t) - 0.235 * q * t * t),
                        0.057 * layer + 0.069 * sin(pi * t),
                        -(
                            0.339 + 0.609 * q**1.44
                            if s > 0
                            else 0.381 + 0.194 * sin(3 * q) + 0.091 * cos(24 * q)
                        )
                        * t,
                    )
                )

            length = [1, 0.689, 0.393][layer]

            def blade(t, v):
                return rachis(t * length) + V(
                    (
                        s * 0.067 * (2 * v - 1) * sin(t * pi) ** 0.643,
                        0.026 * sin(v * pi) * sin(pi * t) + 0.027 * v,
                        0.061 * (2 * v - 1) * sin(pi * t),
                    )
                )

            if i % 3 != 2 or s > 0 or layer:
                grid(
                    16,
                    6,
                    lambda t, v: (
                        blade(t, v),
                        w,
                        uv(
                            (554 if s > 0 else 168) + 34 * v,
                            139 + 141 * t + (178 if s < 0 else 0),
                        ),
                    ),
                    panel,
                    True,
                )
            tube(
                lambda t: blade(t, 0.51),
                lambda t: 0.0047 * (1 - t),
                w,
                gilt if i % 5 == 1 else flax,
                16,
                6,
            )
            if layer == 2:
                bead(blade(0.221, 0.5), 0.013, w, pearl)
            if i % 5 == 1 and layer == 0:
                for j in range(7):
                    bead(blade(j / 8, 0.5), 0.008, w, gilt)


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
        [0.102, 0.103, 0.101, 0.086, 0.069, 0.077, 0.065, 0.053, 0.046],
        lambda u, v: uv(348 + 11 * sin(tau * v), 430 + 97 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(362 + 17 * sin(tau * v), 603 - u * 63)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (322, 566))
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
        [0.085, 0.093, 0.079, 0.08, 0.079, 0.07, 0.058, 0.045, 0.039],
        lambda u, v: uv(
            (482 - 41 * u if u < 0.554 else 449 - 21 * u) + 10 * sin(tau * v),
            (206 + 123 * u if u < 0.554 else 244 + 102 * u),
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (451, 149))
    drape = group(f"Drape.{s}")

    def fall(t, v):
        a = tau * v
        return k + V(
            (
                s * (0.018 * t + (0.083 - 0.042 * t) * sin(a) + 0.019 * sin(5 * a + t)),
                (0.068 + 0.071 * t) * cos(a) + 0.021 * sin(9 * a - 6 * t),
                -0.627 * t
                + 0.021 * cos(a)
                + t**3 * (0.033 * cos(5 * a) + 0.107 * cos(2 * a)),
            )
        )

    grid(
        29,
        51,
        lambda t, v: (fall(t, v), drape, uv(266 + 15 * v, 288 + 117 * t)),
        panel,
        True,
    )
    for t in [0.058, 0.962, 1]:
        tube(lambda v: fall(t, v), 0.004, drape, brass if t == 1 else linen, 64)
    # Layered embroidered sleeve edges.
    for i in [0.164, 0.722, 0.756, 0.831, 0.891, 0.924]:
        tube(
            lambda t: sleeve(i + 0.008 * sin(tau * 5 * t), t),
            0.012 if i > 0.88 else 0.005,
            sw(i),
            red if i not in [0.722, 0.831] else gilt,
            29,
            7,
        )
    for j in range(8):
        for direction in [-1, 1]:

            def diamond(t):
                return sleeve(t * 0.717 + 0.081, j / 8 + direction * t * 0.41)

            tube(diamond, 0.0019, lambda t: sw(t * 0.717 + 0.081), gilt, 26, 4)
    w = group(f"Hand.{s}")
    oval(h, 0.055 * X, 0.049 * Y, 0.048 * Z, skin, w, 18, 12)
    ring(h - 0.017 * F, 0.058 * X, 0.058 * Z, 0.008, group(lower), red)
    c = rail if s < 0 else bail
    lateral = Z if s < 0 else X
    back = -X if s < 0 else Z
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.029 * back,
            q + 0.033 * F + 0.017 * back,
            q + 0.029 * F - 0.018 * back,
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

# A small ward in perpetual rotation. The beds hang level as the wheel moves.
rod = group("Crook")
wheel = group("Wheel")
arc([rail - 1.177 * Z, hub], 0.019, rod, red, 24, 11)
for y in [
    -1.125,
    -1.097,
    -1.16,
    -0.974,
    -0.594,
    -0.56,
    -0.518,
    -0.242,
    -0.074,
    0.076,
    0.151,
    0.182,
    0.231,
    0.319,
    0.381,
]:
    ring(rail + y * Z, 0.024 * X, 0.024 * Y, 0.006, rod, brass)
tube(
    lambda t: rail
    + (0.124 - t * 0.811) * Z
    + 0.019 * (X * cos(76 * t) + Y * sin(76 * t)),
    0.0025,
    rod,
    gilt,
    177,
    4,
)
ring(hub, 0.353 * X, 0.353 * Z, 0.008, wheel, brass, 68)
ring(hub, 0.327 * X, 0.327 * Z, 0.004, wheel, gilt, 68)
oval(hub, 0.052 * X, 0.038 * Y, 0.051 * Z, pearl, wheel)
ring(hub + 0.019 * F, 0.047 * X, 0.047 * Z, 0.009, wheel, brass)
for j in range(8):
    a = tau * j / 8
    stem = X * sin(a) + Z * cos(a)
    bed = hub + 0.292 * stem
    tube(lambda t: hub + t * 0.354 * stem, 0.007, wheel, brass)
    for i in range(5):
        bead(hub + (0.042 * i + 0.059) * stem, 0.012, wheel, gilt)
    w = group(f"Cot.{j}")
    bed += 0.086 * F
    arc([bed, bed - 0.092 * F], 0.008, w, brass)
    oval(bed, 0.083 * X, 0.044 * Y, 0.027 * Z, flax, w)
    oval(bed - 0.051 * X + 0.026 * Z, 0.022 * X, 0.038 * Y, 0.014 * Z, linen, w)
    for s in sides:
        x = bed + 0.074 * s * X
        for k in range(5):
            y = x + (k - 2) * 0.022 * Y
            arc([y - 0.036 * Z, y + 0.048 * Z], 0.003, w, gilt, 4)
        arc([x - 0.044 * Y + 0.048 * Z, x + 0.044 * Y + 0.048 * Z], 0.004, w, brass, 5)
        arc(
            [
                bed - 0.074 * X - 0.014 * Z + 0.044 * s * Y,
                bed + 0.074 * X - 0.014 * Z + 0.044 * s * Y,
            ],
            0.004,
            w,
            brass,
        )

    def gauze(t, v):
        return bed + V(
            (
                0.064 * v - 0.012,
                0.052 * sin(t * pi * 1.35) - 0.019 * t + 0.004 * sin(v * 17),
                0.03 - 0.105 * t**4 + 0.005 * sin(16 * v),
            )
        )

    grid(
        11,
        16,
        lambda t, v: (gauze(t, v), w, uv(452 + 21 * v, 394 + t * 42)),
        panel,
        True,
    )
# The hanging light is a pierced brass cage. The flame has its own bright core.
handle = group("Handle")
ring(bail - 0.083 * Z, 0.063 * X, 0.083 * Z, 0.009, handle, brass, 32)
lantern = group("Lamp")
pin = bail - 0.146 * Z
for i in range(5):
    ring(
        pin - i * 0.033 * Z,
        (X if i % 2 == 0 else Y) * 0.014,
        0.023 * Z,
        0.005,
        lantern,
        gilt,
        17,
    )
c = pin - 0.363 * Z
for s in sides:

    def lid(t, v):
        return (
            c
            + s * (0.127 + 0.079 * t) * Z
            + (0.094 * (1 - t * t) + 0.006) * (sin(tau * v) * X + cos(tau * v) * Y)
        )

    grid(12, 34, lambda t, v: (lid(t, v), lantern, (v, t)), brass)
    for k in [0, 0.47, 0.836]:
        tube(lambda t: lid(k, t), 0.006, lantern, gilt, 30)
bead(c - 0.217 * Z, 0.021, lantern, brass)
for j in range(8):
    a = tau * j / 8

    def bar(t):
        return (
            c
            + (0.131 - 0.262 * t) * Z
            + (0.071 + 0.024 * sin(t * pi)) * (sin(a) * X + cos(a) * Y)
        )

    tube(bar, 0.0053, lantern, brass, 16)
    bead(bar(0.5), 0.009, lantern, gilt)
    arc([bar(0.47), bar(0.273) + 0.009 * F, bar(0.051)], 0.003, lantern, red, 7)
ember = finish("Cot fire", (0.983, 0.628, 0.147), rough=0.217, glow=2.391)
oval(c - 0.046 * Z, 0.046 * X, 0.046 * Y, 0.069 * Z, honey, lantern)
tube(
    lambda t: c + (0.142 * t - 0.05) * Z + 0.016 * sin(7 * t) * X,
    lambda t: 0.041 * (1 - t**1.4),
    lantern,
    ember,
    17,
    9,
)
mesh.finish("The empty ward")
counts = dict(Idle=128, Move=48, Attack=92, Hit=32, Victory=120, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    wind = cue(1, 19, 26, 42)
    lift = cue(15, 31, 51, 71)
    strike = cue(27, 45, 46, 65)
    ripple = cue(43, 57, 63, 86)
    hit = beat("Hit", 0, 0.173, 0.255, 0.741)
    gasp = beat("Hit", 0.241, 0.437, 0.572, 0.94)
    celebrate = beat("Victory", 0.074, 0.383, 0.73, 0.951)
    raiseup = beat("Victory", 0.19, 0.428, 0.511, 0.811)
    nod = beat("Victory", 0.419, 0.538, 0.546, 0.731)
    kneel = beat("Yield", 0.052, 0.822)
    bow = beat("Yield", 0.226, 0.904)
    breath = sin(p)
    glance = beat("Idle", 0.19, 0.341, 0.61, 0.898)
    offset = V(
        (
            0.013 * breath
            + 0.041 * step * sin(p)
            + 0.093 * wind
            - 0.063 * strike
            + 0.09 * hit,
            -0.008 * breath
            + 0.131 * wind
            - 0.233 * strike
            + 0.086 * hit
            - 0.044 * gasp
            - 0.051 * bow,
            -0.027
            - 0.009 * breath
            - 0.039 * step
            - 0.016 * step * cos(2 * p)
            - 0.084 * wind
            - 0.081 * strike
            - 0.071 * hit
            - 0.039 * gasp
            - 0.111 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.162 * cos(phase) * F + 0.097 * swing**2 * Z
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
        - 0.259 * wind
        + 0.381 * strike
        + 0.24 * hit
        + 0.161 * gasp
        + 0.107 * glance,
    ) @ Q(
        X,
        0.021 * breath
        + 0.08 * step
        - 0.104 * wind
        + 0.249 * strike
        - 0.24 * hit
        + 0.139 * gasp
        + 0.319 * kneel
        - 0.106 * celebrate,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.362
            + 0.093 * breath
            - 0.216 * step
            - 0.156 * glance
            + 0.174 * wind
            - 0.584 * strike
            - 0.364 * hit
            - 0.206 * bow
            - 0.335 * celebrate,
        )
        @ Q(
            X,
            -0.175
            + 0.054 * cos(p)
            + 0.219 * glance
            + 0.092 * wind
            - 0.107 * strike
            + 0.113 * ripple
            + 0.539 * bow
            - 0.086 * celebrate
            + 0.221 * nod,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.094
                    + 0.036 * breath
                    + 0.107 * step
                    + 0.287 * wind
                    + 0.308 * lift
                    - 0.312 * strike
                    + 0.195 * hit
                    + 0.401 * celebrate
                    - 0.138 * kneel
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.083 * breath
                    + 0.258 * wind
                    - 0.49 * strike
                    + 0.136 * hit
                    + 0.485 * bow
                ),
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                X,
                0.023 * cos(p + s)
                - 0.131 * step
                - 0.177 * strike
                - 0.157 * hit
                + 0.084 * bow,
            )
            @ Q(Y, -s * (0.046 + 0.028 * breath + 0.074 * wind + 0.116 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.249
                    - 0.024 * breath
                    - 0.014 * glance
                    - 0.091 * wind
                    + 0.066 * lift
                    + 0.129 * strike
                    + 0.068 * ripple
                    - 0.146 * hit
                    + 0.133 * celebrate,
                    -0.093
                    - 0.052 * step * cos(p)
                    + 0.063 * wind
                    - 0.389 * strike
                    - 0.158 * ripple
                    - 0.076 * celebrate
                    - 0.134 * bow,
                    0.382
                    + 0.013 * breath
                    + 0.046 * glance
                    + 0.041 * step
                    + 0.118 * wind
                    + 0.064 * lift
                    - 0.184 * strike
                    - 0.071 * ripple
                    + 0.128 * hit
                    + 0.229 * celebrate
                    + 0.082 * raiseup
                    + -0.069 * bow,
                )
            )
            rotation = (
                Q(Z, 0.57 * lift + 0.102 * ripple)
                @ Q(
                    Y,
                    -0.177
                    + 0.044 * breath
                    - 0.094 * wind
                    + 0.132 * strike
                    + 0.096 * ripple
                    - 0.181 * hit
                    + 0.162 * bow,
                )
                @ Q(
                    X,
                    0.12
                    + 0.037 * breath
                    + 0.027 * glance
                    - 0.369 * wind
                    + 1.317 * strike
                    + 0.499 * ripple
                    + 0.165 * hit
                    + 0.204 * bow,
                )
                @ Q(Z, -0.094 * breath + 0.538 * ripple - 0.224 * step)
            )
        else:
            move = V(
                (
                    0.207
                    - 0.016 * breath
                    + 0.041 * glance
                    + 0.049 * wind
                    + 0.079 * lift
                    + 0.154 * strike
                    - 0.092 * ripple
                    + 0.031 * hit
                    + 0.133 * celebrate
                    - 0.037 * bow,
                    -0.066
                    + 0.107 * step * cos(p)
                    - 0.185 * wind
                    + 0.154 * strike
                    - 0.074 * ripple
                    - 0.095 * celebrate
                    - 0.211 * bow,
                    0.111
                    + 0.026 * breath
                    + 0.056 * glance
                    + 0.062 * step
                    + 0.213 * wind
                    + 0.132 * lift
                    - 0.114 * strike
                    + 0.082 * ripple
                    + 0.198 * hit
                    + 0.342 * celebrate
                    + 0.172 * raiseup
                    - 0.098 * bow,
                )
            )
            rotation = (
                Q(Z, 0.041 * breath - 0.137 * wind + 0.383 * strike + 0.219 * ripple)
                @ Q(
                    X,
                    0.053 * breath
                    + 0.132 * wind
                    - 0.141 * strike
                    + 0.13 * hit
                    + 0.079 * bow,
                )
                @ Q(Y, 0.037 * glance - 0.163 * lift + 0.138 * ripple)
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.481 + Y * 0.263 - Z * 0.777
        )
        key(
            f"Drape.{s}",
            Q(
                X,
                -0.073
                + 0.028 * breath
                - 0.163 * step
                - 0.21 * strike
                + 0.188 * wind
                - 0.241 * hit,
            )
            @ Q(Y, s * (-0.079 + 0.023 * cos(p) - 0.097 * lift)),
            start + top @ (k - a) - k,
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Crook")
    key("Handle")
    spin = (
        0.131 * sin(p)
        + 0.152 * step * sin(2 * p)
        - 0.471 * wind
        + 0.681 * lift
        + 0.244 * hit
        + 1.448 * celebrate
        - 0.611 * bow
    )
    spin += tau * ease((t - 0.256) / 0.461) if name == "Attack" else 0
    key("Wheel", Q(Y, spin))
    for j in range(8):
        key(f"Cot.{j}", Q(Y, -spin))
    key(
        "Lamp",
        Q(
            X,
            0.071 * sin(p * 2)
            + 0.211 * step * sin(p + 0.54)
            + 0.292 * wind
            - 0.28 * strike
            + 0.263 * ripple
            + 0.189 * hit
            - 0.184 * raiseup
            + 0.197 * bow,
        )
        @ Q(
            Y,
            -0.041 * breath
            - 0.058 * glance
            - 0.198 * wind
            + 0.149 * lift
            - 0.186 * strike
            + 0.199 * celebrate,
        ),
    )


bake(rig, tuple(counts.values()), pose)
