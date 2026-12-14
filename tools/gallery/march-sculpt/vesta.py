"""Vesta Sill • Keeper of the common depth. Blender 4.3 -- model.glb."""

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
    "Vesta Sill", bpy.data.armatures.new("Before the measure")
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
rng = random.Random(51806)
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
    shoulder = V((s * 0.218, 0, 1.652))
    elbow = V((s * 0.305, -0.051, 1.306))
    wrist = V((-0.384, -0.36, 1.205)) if s < 0 else V((0.418, -0.377, 1.302))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.223 * s * X, chest + 0.362 * s * X - 0.842 * Z, "Root")
    joint(
        f"Veil.{s}",
        head + 0.136 * s * X + 0.049 * Y,
        head + 0.213 * s * X + 0.224 * Y - 0.534 * Z,
        "Head",
    )
    joint(
        f"Drop.{s}",
        head + 0.128 * s * X - 0.057 * Y,
        head + 0.139 * s * X - 0.057 * Y - 0.183 * Z,
        "Head",
    )
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.087 * F
joint("Handle", rail, rail + 0.17 * Z, "Hand.-1")
joint("Bucket", rail, rail - 0.315 * Z, "Handle")
joint("Water", rail - 0.306 * Z, rail - 0.208 * Z, "Bucket")
joint("Measure", bail, bail + 0.3 * Z, "Hand.1")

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


skin = finish("Sun-warmed skin", (0.186, 0.097, 0.052), rough=0.786)
blush = finish("Desert rose", (0.119, 0.046, 0.024), rough=0.802)
fold = finish("Silt", (0.031, 0.011, 0.006), rough=0.877)
hair = finish("Bitumen", (0.009, 0.006, 0.004), rough=0.49)
ash = finish("Datewood", (0.031, 0.014, 0.006), rough=0.592)
pearl = finish("White stones", (0.709, 0.676, 0.54), 0.077, 0.296)
brass = finish("Wrought copper", (0.422, 0.141, 0.057), 0.793, 0.281)
tar = finish("Black cedar", (0.033, 0.018, 0.012), 0.082, 0.46)
flax = finish("Bleached linen", (0.476, 0.413, 0.296), rough=0.823)
red = finish("Dark verdigris", (0.018, 0.067, 0.067), rough=0.781)
gilt = finish("Gold wire", (0.448, 0.243, 0.084), 0.753, 0.31)
charcoal = finish("Blue steel", (0.009, 0.021, 0.024), 0.42, 0.417)
green = finish("River glass", (0.024, 0.233, 0.194), 0.34, 0.213)
water = finish("The first draw", (0.009, 0.107, 0.121), 0.396, 0.147)
foil = finish("Copper gauze", (0.284, 0.071, 0.027), 0.614, 0.462)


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
mm = 0.000531


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-268, 49, -116, 81),
    (-243, 92, -91, 111),
    (-214, 129, -66, 146),
    (-166, 152, -36, 181),
    (-117, 172, -15, 197),
    (-74, 183, -1, 213),
    (-31, 186, 3, 225),
    (0, 182, 9, 222),
    (58, 187, 12, 224),
    (117, 192, 15, 221),
    (174, 182, 17, 202),
    (224, 149, 24, 177),
    (265, 83, 27, 104),
    (283, 1, 28, 1),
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


# Broad temples, narrow chin and a high nasal bridge.
def feature(x, z):
    x = abs(x)
    f = -24 * g(x - 106, z + 72, 63, 45) + 6 * g(x - 112, z + 133, 47, 39)
    f += 27 * g(x - 81, z, 49, 34) - 19 * g(x - 74, z - 39, 63, 24)
    f -= (
        26 * g(x, z - 17, 22, 63)
        + 37 * g(x, z + 42, 24, 59)
        + 41 * g(x, z + 79, 32, 32)
    )
    f -= 21 * g(x - 29, z + 91, 17, 23) + 21 * g(x, z + 109, 13, 21)
    f += 4 * g(x - (39 - (z + 97) * 0.423), z + 131, 6, 37)
    f -= 23 * g(x, z + 149, 68, 41) + 4 * g(x - 11, z + 126, 6, 19)
    f += 8 * g(x, z + 196, 44, 11) - 12 * g(x, z + 235, 52, 28)
    f += 5 * g(x - 85, z + 39 + 0.005 * (x - 71) ** 2, 39, 5) + 3 * g(
        x - 133, z - 14, 26, 4
    )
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


tone = np.random.default_rng(165).normal(0.91, 0.054, (D, W))
tone += 0.095 * dapple(108, -61, 49, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.338 * dapple(81, -4, 52, 29) + 0.132 * dapple(0, -192, 51, 15)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.514, 0.359, 0.264]
pix[:, :, 0] += 0.051 * dapple(98, -74, 48, 37)
for i in range(311):
    u = rng.choice([1, -1]) * rng.randrange(9, 147)
    v = rng.randrange(139, 199)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.576, 0.873)
complexion = finish("Waste frontier", (0.186, 0.097, 0.052), rough=0.897)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Vesta • Salt dust", width=W, height=D)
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
            -6 + 11 * u + f * (-13 + 28 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Reed green " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Vesta iris " + str(s), width=192, height=64)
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
                        (0.154 + tint, 0.288 + tint, 0.247 + tint)
                        if r <= 16
                        else (0.461, 0.391, 0.324)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00132, H, pearl)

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
    x = 145 * (u - 0.5)
    z = (
        -157
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -23) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.471, 0.316, 0.243]) + grad * np.array(
    [-0.014, -0.073, -0.029]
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
# The same copper inlay follows the concentric steps of the wells on
# each woven strip. A rippling band marks the old high water line.
panel = mesh.front = finish("Well steps", (0.054, 0.109, 0.106), rough=0.771)
panel.use_nodes = True
layer = panel.node_tree
layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.746
layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.184
u, v = np.meshgrid(np.arange(768) / 768, np.arange(896) / 896)
qx = u * 10
qy = v * 8
x = qx - np.floor(qx) - 0.5
y = qy - np.floor(qy) - 0.5
ringing = np.maximum(abs(x), abs(y))
base = np.array([0.102, 0.216, 0.221]) * (0.86 + 0.141 * np.cos(3.1 * qx))[:, :, None]
stone = np.array([0.66, 0.577, 0.406])
base = np.where((abs(ringing - 0.373) < 0.021)[:, :, None], stone * 0.68, base)
base = np.where(
    (abs(ringing - 0.212) < 0.032)[:, :, None], np.array([0.368, 0.457, 0.411]), base
)
base = np.where((abs(x) + abs(y) < 0.102)[:, :, None], stone, base)
base = np.where(
    (abs(y - 0.133 * np.sin(qx * 3.14159)) < 0.031)[:, :, None],
    [0.46, 0.237, 0.127],
    base,
)
base = np.where((u < 0.174)[:, :, None], [0.195, 0.139, 0.108], base)
grain = (
    np.random.default_rng(837).normal(1, 0.066, u.shape)
    + 0.038 * np.cos(1101 * v)
    + 0.035 * np.sin(1347 * u)
)
pixels = np.ones((*u.shape, 4), np.float32)
pixels[:, :, :3] = base * grain[:, :, None]
image = bpy.data.images.new("High water", width=768, height=896)
image.pixels.foreach_set(pixels.ravel())
image.pack()
mapnode = layer.nodes.new("ShaderNodeTexImage")
mapnode.image = image
layer.links.new(mapnode.outputs[0], layer.nodes["Principled BSDF"].inputs["Base Color"])


# Smooth dark hair beneath a segmented circlet.
def crown(t, a):
    b = 0.47 * cos(a) + 0.171 + 0.052 * cos(5 * a)
    b += t * (pi / 2 - b)
    return head + V(
        (
            0.109 * sin(a) * cos(b),
            0.016 - 0.148 * cos(a) * cos(b),
            0.005 + 0.164 * sin(b),
        )
    )


grid(27, 67, lambda t, v: (crown(t, tau * v), H, (v, t)), hair)
for i in range(53):
    tube(
        lambda t: crown(t, tau * i / 53 + 0.342 * t),
        0.0034,
        H,
        ash if i % 4 == 0 else hair,
        22,
        5,
    )
for i in range(4):
    ring(
        head + V((0, 0.011, 0.092 + 0.011 * i)),
        0.114 * X,
        0.153 * Y,
        0.009,
        H,
        brass if i in [0, 3] else charcoal,
        57,
    )
for i in range(17):
    a = (i - 8) * 0.171
    c = head + V((0.119 * sin(a), 0.011 - 0.162 * cos(a), 0.109))
    oval(c, 0.008 * X, 0.007 * Y, 0.012 * Z, pearl if i % 2 else green, H)
p = head + V((0, -0.153, 0.09))
oval(p, 0.018 * X, 0.009 * Y, 0.027 * Z, gilt, H)
oval(p + 0.008 * F, 0.013 * X, 0.006 * Y, 0.021 * Z, green, H)
# A rolled crest, then a veil of coppercloth that falls into two fans.
oval(head + V((0, 0.062, 0.119)), 0.132 * X, 0.174 * Y, 0.088 * Z, foil, H, 45, 24)
for i in range(8):
    ring(
        head + V((0, 0.069, 0.116 + 0.01 * i)),
        (0.136 - 0.00069 * i * i) * X,
        (0.174 - 0.00082 * i * i) * Y,
        0.005,
        H,
        brass if i % 3 else gilt,
        57,
    )
for s in sides:

    def veil(t, v):
        a = -0.694 + 2.265 * v
        d = 0.016 * cos(25 * v + 4 * t) + 0.005 * sin(61 * v - 9 * t)
        return head + V(
            (
                s * ((0.118 + 0.154 * t + d) * cos(a) + 0.035 * sin(t * pi) * cos(a)),
                0.049 + (0.163 + 0.123 * t + d) * sin(a),
                0.139
                - 0.671 * t
                + 0.052 * cos(a) * sin(pi * t)
                + 0.061 * cos(5 * v) * t,
            )
        )

    def vw(t, v):
        return mix("Head", f"Veil.{s}", ease(t * 1.86) * ease((1 - v) * 3))

    grid(37, 64, lambda t, v: (veil(t, v), vw(t, v), (v, t)), foil, s < 0)
    for v in [0, 0.041, 0.113, 0.308, 0.528, 0.703, 0.922]:
        tube(
            lambda t: veil(t, v),
            0.005 if v == 0 else 0.0023,
            lambda t: vw(t, v),
            brass if v else gilt,
            43,
        )
    tube(lambda v: veil(1, v), 0.005, lambda v: vw(1, v), gilt, 47)
    for i in range(15):
        v = i / 15
        q = veil(1, v)
        end = q - Z * (0.021 + 0.016 * sin(i * 2))
        arc([q, end], 0.002, vw(1, v), brass)
        bead(end, 0.0055, vw(1, v), pearl)
    c = head + V((s * 0.128, -0.068, 0.08))
    for j in range(4):
        q = c + 0.008 * X * j * s + 0.011 * Y * j
        w = group(f"Drop.{s}")
        l = 0.213 - 0.027 * j
        arc([q, q - 0.082 * Z + 0.018 * F, q - l * Z], 0.0028, w, gilt)
        for k in range(8):
            t = k / 8
            bead(
                q - l * t * Z + 0.018 * sin(t * pi) * F,
                0.005,
                w,
                pearl if k % 2 else brass,
            )
        oval(q - l * Z, 0.009 * X, 0.009 * Y, 0.017 * Z, green, w)
    # Kohl extends the almond-shaped outer corners.
    tube(
        lambda t: facepos(s * (40 + 96 * t), -3 + 12 * t + 12 * sin(t * pi), 4.31),
        lambda t: 0.0005 + 0.00091 * sin(pi * t),
        H,
        hair,
        28,
    )
    for i in range(3):
        bead(facepos(s * (116 + i * 9), -58 - i * 4, 2.4), 0.0017, H, pearl)


def torsoShape(t, a):
    x, y, z = profile(
        [
            (0.226, 0.175, 1.086),
            (0.197, 0.168, 1.161),
            (0.166, 0.143, 1.286),
            (0.179, 0.138, 1.364),
            (0.218, 0.18, 1.485),
            (0.221, 0.153, 1.572),
            (0.199, 0.127, 1.657),
            (0.087, 0.091, 1.72),
        ],
        t,
    )
    d = 0.004 * cos(29 * a - 8 * t) + 0.004 * sin(19 * a + 11 * t)
    return V(((x + d) * sin(a), -(y + d) * cos(a) - 0.013, z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.079) / 0.241))


grid(
    35,
    79,
    lambda t, v: (torsoShape(t, v * tau), jt(t), (0.21 + v * 0.768, 0.61 * t)),
    panel,
)
for j in range(7):
    i = 0.104 + 0.043 * j
    tube(
        lambda v: torsoShape(i + 0.031 * cos(v * tau + 1), v * tau),
        0.017,
        jt(i),
        red if j % 3 else brass,
        68,
    )


# The tile necklace descends over the shoulder in stepped tiers.
def mantle(t, v):
    a = tau * v
    r = 0.116 + 0.206 * t + 0.009 * sin(26 * a) * t
    return V(
        (
            r * sin(a),
            -0.012 - (r - 0.094 * t * t) * cos(a),
            1.756 - 0.203 * t - 0.059 * t * cos(a) ** 2 + 0.027 * t * sin(a),
        )
    )


grid(17, 83, lambda t, v: (mantle(t, v), torso, (v, t)), charcoal)
for t in [0.02, 0.16, 0.261, 0.632, 0.869, 1]:
    tube(
        lambda v: mantle(t, v),
        0.009,
        torso,
        brass if t not in [0.16, 0.869] else gilt,
        96,
        7,
    )
for i in range(44):
    v = i / 44
    for t, r, m in [(0.439, 0.039, brass if i % 3 else green), (0.747, 0.016, pearl)]:
        p = mantle(t, v)
        tangent = (mantle(t, v + 0.002) - p).normalized()
        towards = (mantle(t + 0.003, v) - p).normalized()
        oval(
            p,
            0.013 * tangent,
            0.008 * tangent.cross(towards),
            r * towards,
            m,
            torso,
            11,
            7,
        )
for j in range(3):
    for i in range(45):
        t = i / 44
        p = (
            mantle(0.94, 0.772 + 0.456 * t)
            + 0.025 * F
            - 0.155 * (1 - 0.209 * j) * sin(t * pi) * Z
        )
        bead(p, 0.0078, torso, gilt if i % 5 else pearl)
med = V((0, -0.266, 1.347))
oval(med, 0.048 * X, 0.014 * Y, 0.053 * Z, brass, torso)
ring(med + 0.011 * F, 0.042 * X, 0.046 * Z, 0.004, torso, gilt)
# Front elevation of a well-house.
for line in [
    [(-0.026, 0.01), (0, 0.027), (0.026, 0.01), (-0.026, 0.01)],
    [(-0.019, 0.008), (-0.019, -0.017), (0.019, -0.017), (0.019, 0.008)],
    [(0, 0.011), (0, -0.003)],
]:
    for a, b in zip(line, line[1:]):
        arc([med + V((x, -0.018, z)) for x, z in [a, b]], 0.0027, torso, charcoal)
bead(med + 0.018 * F - 0.008 * Z, 0.006, torso, green)


def swt(t, v):
    q = ease(t * 1.33)
    f = ease((0.531 - abs(v)) / 0.29)
    e = ease((1 - abs(v)) / 0.22)
    return (
        ("Root", 1 - q * e),
        ("Hem", q * f * e),
        (f"Flap.{1 if v>=0 else -1}", q * (1 - f) * e),
    )


for layer in [0, 1, 2]:

    def robe(t, v):
        l = [1, 0.829, 0.748][layer]
        a = v * pi if layer != 2 else v * 0.529 + 0.112 * t
        r = (
            0.206
            + 0.191 * t**0.818
            + 0.027 * sin(pi * t)
            + 0.014 * layer
            + 0.015 * t * cos(23 * a - 3 * t)
        )
        return V(
            (
                sin(a) * r,
                -cos(a) * (r - 0.017) + 0.038 * t,
                1.165
                - 0.968 * t * l
                + 0.025 * t * sin(7 * a)
                + (0 if layer == 0 else 0.134 * t * sin(a + 0.47)),
            )
        )

    def rw(t, v):
        return swt(t, v if layer != 2 else v * 0.156)

    grid(
        39,
        102 if layer != 2 else 38,
        lambda t, v: (
            robe(t, 2 * v - 1),
            rw(t, 2 * v - 1),
            (0.201 + 0.798 * v, 0.903 * t),
        ),
        [flax, red, panel][layer],
        True,
    )
    for t in [0.917, 0.972, 1]:
        tube(
            lambda v: robe(t, v * 2 - 1),
            0.005,
            lambda v: rw(t, v * 2 - 1),
            gilt if t != 1 else brass,
            147,
        )
    stitch(
        lambda v: robe(0.946, v * 2 - 1),
        lambda v: rw(0.946, v * 2 - 1),
        flax,
        101,
        0.0019,
    )
    if layer == 2:
        for s in sides:
            tube(lambda t: robe(t, s), 0.007, lambda t: rw(t, s), brass, 51)
        for i in range(13):
            v = i / 6 - 1
            q = robe(1, v)
            arc([q, q - 0.062 * Z], 0.002, rw(1, v), brass)
            bead(q - 0.064 * Z, 0.009, rw(1, v), pearl)


def girdle(a):
    return V((0.239 * sin(a), -0.226 * cos(a), 1.158 + 0.027 * cos(a * 2 + 0.021)))


for i in range(3):
    tube(
        lambda v: girdle(tau * v) - 0.019 * i * Z,
        0.021,
        waist,
        brass if i == 1 else tar,
        78,
    )
for i in range(19):
    a = tau * i / 19
    oval(
        girdle(a) - 0.018 * Z + 0.018 * (sin(a) * X - cos(a) * Y),
        0.013 * X,
        0.013 * Y,
        0.028 * Z,
        green,
        waist,
    )
# Mouthfuls bought back from the road.
for s in sides:
    c = girdle(1.221 * s) - 0.129 * Z + 0.071 * s * X
    arc([c, c + 0.141 * Z - 0.052 * s * X], 0.021, waist, tar)
    oval(c, 0.073 * X, 0.076 * Y, 0.096 * Z, tar, waist, 22, 17)
    ring(c + 0.044 * Z, 0.078 * X, 0.081 * Y, 0.007, waist, gilt)
    for i in range(11):
        a = i * tau / 11
        oval(
            c + 0.057 * Z + 0.052 * (sin(a) * X - cos(a) * Y),
            0.017 * X,
            0.021 * Y,
            0.026 * Z,
            pearl,
            waist,
            11,
            7,
        )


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
        [0.096, 0.091, 0.082, 0.075, 0.061, 0.071, 0.062, 0.053, 0.046],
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
        [0.081, 0.088, 0.077, 0.073, 0.066, 0.069, 0.058, 0.056, 0.043],
        lambda u, v: uv(
            227 + 96 * v,
            356 + 288 * u,
        ),
    )
    textile(a, 0.082 * X, 0.088 * Y, 0.081 * Z, group(upper), (239, 319))
    for i in [0.149, 0.197, 0.235, 0.661, 0.704, 0.739, 0.857, 0.896, 0.933]:
        tube(
            lambda t: sleeve(i, t),
            0.008 if i < 0.7 else 0.009,
            sw(i),
            brass if i in [0.149, 0.661, 0.739, 0.933, 0.896] else gilt,
            37,
            7,
        )
    for j in range(11):
        t = j / 11
        oval(sleeve(0.796, t), 0.013 * X, 0.019 * Y, 0.015 * Z, green, sw(0.796))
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

# Independent pivot at the first bucket's bail, with a second axis for
# the free surface of the remaining water.
w = group("Handle")
arc([rail - 0.074 * Z, rail + 0.076 * Z], 0.023, w, tar, 13, 11)
for s in sides:
    ring(rail + 0.063 * s * Z, 0.027 * X, 0.027 * Y, 0.006, w, brass)
    arc(
        [
            rail - 0.051 * Z,
            rail + 0.106 * s * X - 0.079 * Z,
            rail + 0.155 * s * X - 0.21 * Z,
            rail + 0.15 * s * X - 0.289 * Z,
        ],
        0.009,
        w,
        brass,
        37,
        8,
    )
    bead(rail + 0.15 * s * X - 0.289 * Z, 0.017, w, gilt)
w = group("Bucket")


def vessel(t, v):
    a = tau * v
    r, z = profile(
        [
            (0.001, -0.501),
            (0.099, -0.498),
            (0.114, -0.469),
            (0.121, -0.412),
            (0.132, -0.319),
            (0.146, -0.249),
            (0.142, -0.234),
            (0.13, -0.233),
            (0.12, -0.249),
            (0.107, -0.336),
            (0.09, -0.458),
            (0.001, -0.47),
        ],
        t,
    )
    return rail + r * (sin(a) * X - cos(a) * Y) + z * Z


grid(47, 57, lambda t, v: (vessel(t, v), w, (t, v)), brass)
for t in [0.143, 0.231, 0.328, 0.437, 0.568]:
    tube(lambda v: vessel(t, v), 0.008, w, tar if t == 0.328 else gilt, 63)
for j in range(17):
    v = j / 17
    tube(lambda t: vessel(0.128 + 0.312 * t, v), 0.0048, w, charcoal, 21)
    oval(vessel(0.364, v + 0.027), 0.011 * X, 0.011 * Y, 0.021 * Z, green, w)
    bead(vessel(0.274, v + 0.027), 0.007, w, gilt)
w = group("Water")
c = rail - 0.306 * Z
oval(c, 0.121 * X, 0.121 * Y, 0.017 * Z, water, w, 44, 9)
for i in [0, 1, 2]:
    ring(c + 0.014 * Z, 0.029 * (1 + i) * X, 0.023 * (1 + i) * Y, 0.0019, w, green)
# Graduations are divided into hands. One band has been cut short.
w = group("Measure")
arc([bail - 0.639 * Z, bail + 0.838 * Z], 0.019, w, tar, 21, 14)
for j in range(-6, 9):
    p = bail + j * 0.095 * Z
    if j:
        ring(p, 0.021 * X, 0.021 * Y, 0.0043, w, brass, 22)
        for k in range(1, 4):
            ring(p + k * 0.021 * Z, 0.02 * X, 0.02 * Y, 0.0013, w, flax, 16, 4)
    if j in [-6, 8]:
        oval(p, 0.027 * X, 0.027 * Y, 0.072 * Z, brass, w)
arc([bail - 0.616 * Z, bail - 0.553 * Z], 0.026, w, brass)
p = bail + 0.895 * Z
ring(p, 0.068 * X, 0.078 * Z, 0.011, w, brass, 42, 8)
ring(p, 0.051 * X, 0.059 * Z, 0.004, w, gilt, 33)
oval(p, 0.023 * X, 0.024 * Y, 0.049 * Z, green, w, 21, 15)
bead(p + 0.016 * F, 0.011, w, pearl)
mesh.finish("The first bucket")
counts = dict(Idle=126, Move=44, Attack=88, Hit=26, Victory=108, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    wind = cue(0, 19, 22, 37)
    lift = cue(11, 25, 39, 61)
    strike = cue(26, 42, 43, 62)
    follow = cue(34, 48, 53, 73)
    hit = beat("Hit", 0, 0.226, 0.304, 0.784)
    gasp = beat("Hit", 0.314, 0.567, 0.611, 0.963)
    grant = beat("Victory", 0.024, 0.426, 0.704, 0.984)
    drink = beat("Victory", 0.241, 0.449, 0.516, 0.689)
    nod = beat("Victory", 0.639, 0.784, 0.828, 0.946)
    kneel = beat("Yield", 0.074, 0.836)
    bow = beat("Yield", 0.216, 0.932)
    breath = sin(p)
    glance = beat("Idle", 0.134, 0.316, 0.478, 0.711)
    offset = V(
        (
            0.009 * breath
            + 0.037 * step * sin(p)
            + 0.042 * wind
            - 0.104 * strike
            + 0.051 * hit,
            -0.006 * breath
            + 0.081 * wind
            - 0.187 * strike
            + 0.052 * hit
            - 0.037 * gasp
            - 0.073 * bow,
            -0.022
            - 0.007 * breath
            - 0.038 * step
            - 0.019 * step * cos(2 * p)
            - 0.083 * wind
            - 0.091 * strike
            - 0.052 * hit
            - 0.047 * gasp
            - 0.15 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.158 * cos(phase) * F + 0.084 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.184 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.027
                    + 0.016 * sin(2 * p + s)
                    + step * (0.086 + 0.051 * cos(phase))
                    + 0.196 * wind
                    + 0.156 * strike
                    + 0.174 * kneel
                    + 0.112 * hit
                ),
            )
            @ Q(
                X,
                0.017
                + 0.016 * cos(p + s)
                + 0.051 * step
                + 0.118 * strike
                - 0.038 * wind,
            ),
            0.065 * kneel * Z + X * s * (0.075 * wind + 0.094 * hit + 0.047 * step),
        )
    key(
        "Hem",
        Q(X, -0.034 - 0.156 * step - 0.161 * wind - 0.143 * hit - 0.241 * kneel),
        0.082 * kneel * Z - 0.042 * (wind + hit) * X + 0.044 * (wind + hit + step) * F,
    )
    turn = Q(
        Z,
        0.037 * breath
        + 0.099 * step * sin(p)
        + 0.437 * wind
        - 0.536 * strike
        - 0.279 * hit
        + 0.148 * gasp
        - 0.143 * glance,
    ) @ Q(
        X,
        0.018 * breath
        + 0.072 * step
        - 0.119 * wind
        + 0.247 * strike
        - 0.238 * hit
        + 0.169 * gasp
        + 0.383 * kneel
        - 0.046 * grant,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.026
            + 0.091 * breath
            - 0.388 * wind
            + 0.437 * strike
            + 0.311 * glance
            - 0.189 * hit
            + 0.156 * nod,
        )
        @ Q(
            X,
            -0.063
            + 0.037 * cos(p * 2)
            + 0.114 * wind
            - 0.136 * strike
            + 0.178 * follow
            + 0.176 * gasp
            - 0.153 * grant
            + 0.331 * nod
            + 0.372 * bow,
        )
        @ Q(Y, 0.019 * sin(p) - 0.111 * glance + 0.142 * wind - 0.171 * gasp),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Veil.{s}",
            Q(
                X,
                0.036 * cos(p + s)
                + 0.116 * step
                + 0.16 * strike
                + 0.06 * hit
                + 0.17 * bow,
            )
            @ Q(Y, -s * (0.049 + 0.026 * breath + 0.196 * wind + 0.119 * hit)),
        )
        key(
            f"Drop.{s}",
            Q(
                X,
                0.041 * cos(p + s)
                - 0.136 * step
                - 0.328 * strike
                + 0.237 * follow
                + 0.271 * hit
                - 0.47 * bow,
            )
            @ Q(Y, -s * (0.058 + 0.043 * breath + 0.171 * wind + 0.16 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.017 * breath
                    + 0.031 * wind
                    - 0.213 * lift
                    - 0.075 * strike
                    - 0.139 * hit
                    + 0.144 * grant
                    - 0.038 * bow,
                    -0.076 * step * cos(p)
                    - 0.154 * wind
                    + 0.264 * strike
                    + 0.099 * follow
                    - 0.184 * grant
                    - 0.127 * drink
                    - 0.157 * bow,
                    0.024 * breath
                    + 0.066 * step
                    + 0.287 * wind
                    + 0.134 * lift
                    + 0.071 * strike
                    + 0.131 * hit
                    + 0.217 * grant
                    + 0.214 * drink
                    - 0.091 * bow,
                )
            )
            rotation = (
                Q(Y, 0.053 * breath + 0.13 * wind - 0.331 * strike + 0.141 * grant)
                @ Q(Z, 0.133 * glance - 0.282 * lift + 0.234 * strike + 0.17 * hit)
                @ Q(X, 0.051 * cos(p) + 0.241 * wind - 0.126 * strike - 0.207 * bow)
            )
        else:
            move = V(
                (
                    0.016 * breath
                    + 0.126 * wind
                    + 0.037 * lift
                    - 0.204 * strike
                    - 0.134 * follow
                    + 0.104 * hit
                    + 0.174 * grant,
                    0.112 * step * cos(p)
                    + 0.162 * wind
                    - 0.376 * strike
                    + 0.077 * follow
                    + 0.112 * grant
                    - 0.096 * bow,
                    0.017 * breath
                    + 0.039 * step
                    + 0.147 * wind
                    + 0.21 * lift
                    - 0.127 * strike
                    - 0.179 * follow
                    + 0.116 * hit
                    + 0.067 * grant
                    - 0.129 * bow,
                )
            )
            rotation = (
                Q(Z, 0.093 - 0.284 * strike - 0.336 * follow)
                @ Q(
                    Y,
                    0.077 * breath
                    + 0.446 * wind
                    + 0.178 * lift
                    - 0.063 * strike
                    + 0.281 * grant
                    + 0.266 * hit,
                )
                @ Q(
                    X,
                    0.037
                    + 0.071 * breath
                    - 0.644 * wind
                    + 0.194 * lift
                    + 1.261 * strike
                    + 0.612 * follow
                    + 0.071 * hit
                    + 0.587 * bow,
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
            a, k, h, start, target, X * s * 0.687 + Y * 0.191 - Z * 0.706
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            key("Handle")
            swing = (
                0.046 * sin(p * 2)
                - 0.159 * step * cos(p)
                + 0.186 * wind
                + 0.21 * strike
                - 0.221 * follow
                - 0.184 * grant
                - 0.227 * hit
            )
            key(
                "Bucket",
                rotation.inverted()
                @ Q(X, swing)
                @ Q(Z, 0.18 * breath + 0.341 * grant - 0.371 * strike),
            )
            key(
                "Water",
                Q(X, -0.617 * swing + 0.036 * sin(p * 4))
                @ Q(Y, 0.024 * breath + 0.117 * follow - 0.053 * wind),
            )
    key("Measure")


bake(rig, tuple(counts.values()), pose)
