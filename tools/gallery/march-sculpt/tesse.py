"""Tesse Amble • Shadow-Midwife. Blender 4.3 -- model.glb."""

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
    "Tesse Amble", bpy.data.armatures.new("Hearthmere shadows")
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
rng = random.Random(19279)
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
    shoulder = V((s * 0.235, 0, 1.638))
    elbow = V((s * 0.337, -0.031, 1.295))
    wrist = V((s * 0.422, -0.207, 1.103))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.238 * s * X, chest + 0.328 * s * X - 0.624 * Z, "Root")
    for j in range(4):
        pivot = wrist + 0.089 * F + (j - 1.5) * 0.022 * Z
        joint(f"Finger.{s}.{j}", pivot, pivot + 0.088 * F, f"Hand.{s}")
    ghost = V((s * 0.255, 0.142, 1.965))
    joint(f"Profile.{s}", ghost, ghost + 0.117 * Z, "Chest")
    start = V((s * 0.275, 0.123, 1.571))
    elbow = V((s * 0.483, 0.229, 1.622))
    wrist = V((s * 0.474, 0.074, 1.736))
    joint(f"Spirit.{s}", start, elbow, "Chest")
    joint(f"Echo.{s}", elbow, wrist, f"Spirit.{s}")
    joint(f"Palm.{s}", wrist, wrist - 0.111 * s * X, f"Echo.{s}")
    joint(
        f"Plait.{s}",
        head + 0.156 * Y + s * 0.06 * X,
        head + 0.231 * Y - 0.343 * Z + s * 0.149 * X,
        "Head",
    )
shutters = []
for i, (x, z) in enumerate(
    [(-0.064, 1.517), (0.064, 1.517), (-0.124, 1.363), (0, 1.363), (0.124, 1.363)]
):
    c = V((x, -0.237 + 0.047 * (i > 1) + 0.021 * (abs(x) > 0.09), z))
    turn = Q(Z, 0.257 * x / 0.124) @ Q(X, -0.126)
    shutters.append((c, turn))
    hinge = c + turn @ (-0.044 * X + 0.011 * F)
    joint(f"Glass.{i}", hinge, hinge + 0.093 * Z, "Chest")

mesh.sculpt()
panel = mesh.front = paint(
    "Soot-blue civic apron",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-tesse_amble_shadow_midwife.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.812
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


skin = finish("Field skin", (0.158, 0.081, 0.051), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Banked ash", (0.019, 0.014, 0.012), rough=0.728)
silver = finish("Temple grey", (0.114, 0.099, 0.089), rough=0.735)
ash = finish("Old walnut", (0.047, 0.038, 0.034), rough=0.84)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old brass", (0.271, 0.158, 0.079), 0.72, 0.36)
tar = finish("Nubuck", (0.026, 0.017, 0.014), 0.07, 0.67)
ebony = finish("Black glass", (0.009, 0.007, 0.011), 0.51, 0.171)
linen = finish("Unbleached gauze", (0.218, 0.177, 0.137), rough=0.911)
blue = finish("Soot blue", (0.029, 0.033, 0.043), rough=0.83)
gilt = finish("Embroidered flax", (0.274, 0.219, 0.156), rough=0.818)
violet = finish("Dried lavender", (0.103, 0.063, 0.126), rough=0.793)
cloak = finish("Twilit cloth", (0.021, 0.023, 0.029), rough=0.712)
ghost = finish("Other breath", (0.043, 0.036, 0.063), 0.09, 0.64)
ghost.use_nodes = True
ghost.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.563
ghost.surface_render_method = "BLENDED"
spectre = ghost.node_tree.nodes["Principled BSDF"].inputs
spectre["Base Color"].default_value = (0.043, 0.036, 0.063, 1)
spectre["Roughness"].default_value = 0.836
spectre["Specular IOR Level"].default_value = 0.108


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
mm = 0.000566


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-272, 56, -132, 67),
    (-253, 101, -97, 111),
    (-216, 143, -55, 156),
    (-167, 154, -33, 179),
    (-119, 166, -17, 194),
    (-71, 183, -2, 213),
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
    f = -25 * g(x - 111, z + 61, 63, 51) + 17 * g(x - 113, z + 145, 46, 39)
    f += 24 * g(x - 84, z - 3, 55, 32) - 24 * g(x - 71, z - 39, 62, 24)
    f -= (
        24 * g(x, z - 16, 21, 63)
        + 32 * g(x, z + 32, 25, 59)
        + 47 * g(x, z + 81, 29, 33)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 17 * g(x, z + 107, 14, 18)
    f += 8 * g(x - (44 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 19 * g(x, z + 154, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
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
px = (282 + 0.136 * x - 0.005 * z) * aw / 537
py = (56 - 0.171 * z + 0.000041 * z * z + 0.007 * x) * ah / 812
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(874).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 46, 31) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.481, 0.346, 0.284])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.631 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Civic midwife", (0.169, 0.087, 0.054), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Tesse • Ember freckles", width=W, height=D)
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
            -4 + 2 * u + f * (-12 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel sap " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Tesse iris " + str(s), width=192, height=64)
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


# Off-centre part, swept temples and two grey plaits.
def crown(a, t):
    bottom = 0.531 * cos(a) - 0.053 + 0.043 * cos(4 * a)
    b = bottom + t * (pi / 2 - bottom)
    return head + V(
        (
            0.117 * sin(a) * cos(b),
            0.012 - 0.159 * cos(a) * cos(b),
            0.003 + 0.175 * sin(b),
        )
    )


grid(33, 74, lambda t, v: (crown(v * tau, t), H, (v, t)), hair)
for s in sides:
    for j in range(48):
        phase = 2.97 * j / 48

        def curl(t):
            a = 0.124 + s * (phase + 0.621 * t + 0.076 * sin(t * 13 + phase * 4))
            return crown(a, t) + V(
                (
                    0.004 * cos(11 * t),
                    0.004 * sin(14 * t),
                    0.004 * cos(t * 17 + phase * 3),
                )
            )

        tube(
            curl,
            lambda t: 0.009 * (1 - 0.59 * t),
            H,
            rng.choice([hair, ash, hair]),
            28,
            5,
        )
        tube(
            lambda t: curl(t) + 0.008 * (curl(t) - head).normalized(),
            0.00114,
            H,
            rng.choice([ash, silver, ash]),
            32,
            4,
        )
    for j in range(16):
        a = rand(0.733, 1.317)
        phase = j * 0.317

        def loose(t):
            pt = crown(a * s + 0.169, 0)
            return (
                path(
                    [
                        pt,
                        head + V((s * 0.096, -0.093, 0.046)),
                        head + V((s * 0.117, -0.064, 0.011)),
                        head + V((s * 0.104, -0.063, -0.037)),
                        head + V((s * 0.114, -0.071, -0.091 - 0.042 * sin(phase))),
                    ],
                    t,
                )
                + 0.007 * X * sin(29 * t + phase)
                + 0.009 * Y * cos(19 * t + phase)
            )

        tube(
            loose,
            lambda t: 0.0031 * (1 - 0.79 * t),
            H,
            rng.choice([hair, ash, silver]),
            36,
            5,
        )
    for i in range(6):

        def braid(t):
            b = i * tau / 6 + t * 23
            return head + V(
                (
                    s * (0.046 + 0.018 * t) + 0.022 * cos(b),
                    0.154 + 0.104 * sin(1.69 * t) + 0.024 * sin(b),
                    -0.391 * t,
                )
            )

        tube(
            braid,
            lambda t: 0.02 - 0.012 * t,
            group(f"Plait.{s}"),
            rng.choice([hair, ash, silver]),
            51,
            7,
        )
    ring(braid(0.883), 0.029 * X, 0.031 * Y, 0.005, group(f"Plait.{s}"), brass)
for s in sides:
    for j in range(28):
        q = rand(-0.011, 0.021)

        def sweep(t):
            pt = path(
                [
                    head + V((0.016, 0.007, 0.144)),
                    head + V((0.015 + s * (0.031 + q), -0.107, 0.137 + q)),
                    head + V((s * 0.052, -0.123, 0.093 + q)),
                    head + V((s * 0.085, -0.106, 0.057 + q)),
                    head + V((s * 0.113, -0.067, 0.028 + q)),
                    head + V((s * 0.097, 0.019, -0.016)),
                ],
                t,
            )
            return pt + V(
                (
                    0.008 * cos(q * 431 + t * 21),
                    0.011 * sin(q * 381 + t * 23),
                    0.005 * cos(q * 423 + t * 17),
                )
            )

        tube(
            sweep,
            lambda t: 0.006 - 0.003 * t,
            H,
            rng.choice([hair, hair, ash, ash, silver]),
            28,
            5,
        )


def jacket(t, a):
    x, y, z = profile(
        [
            (0.251, 0.181, 1.087),
            (0.217, 0.174, 1.236),
            (0.212, 0.159, 1.351),
            (0.236, 0.203, 1.472),
            (0.249, 0.195, 1.555),
            (0.246, 0.133, 1.633),
            (0.209, 0.129, 1.689),
            (0.105, 0.106, 1.731),
        ],
        t,
    )
    d = 0.005 * sin(16 * a + 5 * t) + 0.003 * cos(41 * t - 7 * a)
    return V(((x + d) * sin(a), -(y + d) * cos(a), z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.082) / 0.163))


grid(
    38,
    68,
    lambda t, v: (jacket(t, v * tau), jt(t), uv(267 + 28 * sin(tau * v), 403 - 47 * t)),
    panel,
)
for i in range(4):
    tube(
        lambda t: jacket(0.929 + 0.012 * i, t * tau) + 0.013 * i * Z,
        0.016,
        torso,
        blue,
        52,
        8,
    )


def cape(t, v):
    a = v * tau
    d = 0.006 * cos(5 * t + 6 * a) + 0.004 * cos(14 * t - 3 * a)
    return V(
        (
            (0.344 - 0.232 * t + d) * sin(a),
            -(0.235 - 0.131 * t + d) * cos(a),
            1.547
            + 0.151 * t
            + 0.045 * cos(a)
            + 0.028 * cos(2 * a)
            - 0.025 * sin(3 * a) * sin(t * pi) ** 2,
        )
    )


grid(
    28,
    84,
    lambda t, v: (cape(t, v), torso, uv(163 + 12 * sin(tau * v), 239 - 33 * t)),
    panel,
)
for t in [0, 0.072, 0.894]:
    tube(lambda v: cape(t, v), 0.0053, torso, blue, 86, 6)
stitch(lambda v: cape(0.038, v), torso, gilt, 146)
for i in range(56):
    v = i / 56
    p = cape(0.157, v)
    a = v * tau
    tangent = cos(a) * X + sin(a) * Y
    oval(
        p,
        0.016 * tangent + 0.008 * Z,
        0.002 * (X * sin(a) - Y * cos(a)),
        0.003 * Z,
        gilt,
        torso,
        7,
        4,
    )
pin = cape(0.303, 0.075) + 0.038 * F
oval(pin, 0.033 * X, 0.013 * Y, 0.033 * Z, brass, torso)
ring(pin + 0.009 * F, 0.024 * X, 0.024 * Z, 0.003, torso, tar)
for j in range(7):
    arc(
        [
            pin + 0.015 * F,
            pin + 0.015 * F + 0.021 * (X * cos(j * tau / 7) + Z * sin(j * tau / 7)),
        ],
        0.002,
        torso,
        tar,
    )


def skirt(t, v):
    a = v * pi
    d = (0.006 + 0.017 * t) * sin(18 * a + 3 * t) + 0.008 * cos(24 * a - 7 * t)
    return V(
        (
            (0.221 + 0.168 * t**0.82 + d) * sin(a),
            -(0.181 + 0.131 * t**0.78 + d) * cos(a),
            1.214 - 0.837 * t + 0.046 * sin(6 * a) * t**4,
        )
    )


def swt(t, v):
    q = ease(t * 1.541)
    f = ease((0.526 - abs(v)) / 0.29)
    return (("Root", 1 - q), ("Hem", q * f), (f"Flap.{1 if v>=0 else -1}", q * (1 - f)))


for layer in range(4):
    width = [1, 1, 0.236, 0.118][layer]
    length = [1, 0.802, 0.72, 0.573][layer]

    def skirtpoint(t, v):
        q = v * width
        a = q * pi
        return (
            skirt(t * length, q)
            + 0.016 * layer * (sin(a) * X - cos(a) * Y)
            + t**3 * 0.014 * sin(16 * a + layer) * Z
        )

    def weight(t, v):
        return swt(t * length, v * width)

    def grain(t, v):
        if layer == 0:
            return uv(146 + 9 * sin(9 * v), 595 + 62 * t)
        if layer == 3:
            return uv(275 + 60 * v, 364 + 169 * t)
        return uv(262 + 26 * sin(9 * v), 386 + 42 * t)

    grid(
        36,
        96 if layer < 2 else 46,
        lambda t, v: (
            skirtpoint(t, v * 2 - 1),
            weight(t, v * 2 - 1),
            grain(t, v * 2 - 1),
        ),
        panel,
        True,
    )
    tube(
        lambda v: skirtpoint(1, 2 * v - 1),
        0.0045,
        lambda v: weight(1, 2 * v - 1),
        linen if not layer else cloak,
        101,
    )
    stitch(
        lambda v: skirtpoint(0.981, 2 * v - 1),
        lambda v: weight(0.981, 2 * v - 1),
        gilt,
        int(width * 197) + 12,
        0.0013,
    )
    if layer > 1:
        for s in sides:
            tube(lambda t: skirtpoint(t, s), 0.004, lambda t: weight(t, s), cloak, 45)
            stitch(lambda t: skirtpoint(t, 0.981 * s), lambda t: weight(t, s), gilt, 41)


def belt(a):
    return V((0.253 * sin(a), -0.231 * cos(a), 1.183 + 0.014 * sin(3 * a)))


for j in range(4):
    tube(lambda t: belt(t * tau) + 0.013 * (j - 1.5) * Z, 0.017, waist, tar, 74)
for j in range(28):
    bead(belt(tau * j / 28) * 1.014 - 0.016 * Z, 0.004, waist, brass)
for s in sides:
    c = belt(s * 1.103) - 0.126 * Z + 0.028 * s * X
    textile(c, 0.084 * X, 0.091 * Y, 0.119 * Z, waist, (376, 444), 23, 19)
    ring(c + 0.068 * Z, 0.082 * X, 0.089 * Y, 0.009, waist, tar)
    ring(c + 0.081 * F, 0.062 * X, 0.081 * Z, 0.004, waist, tar)
    bead(c + 0.097 * F, 0.012, waist, brass)
    for i in range(2):
        tube(
            lambda t: c + 0.02 * s * X + 0.025 * (i - 0.5) * Y + 0.127 * t * Z,
            0.009,
            waist,
            tar,
        )
# Lavender, measuring loop, glass vials and a folded birthing cloth.
c = belt(-0.649)
ring(c - 0.237 * Z, 0.028 * X, 0.073 * Z, 0.006, waist, brass)
arc([c, c - 0.17 * Z], 0.008, waist, tar)
for j in range(9):
    a = c + X * rand(-0.026, 0.026)
    b = c - X * rand(0.049, 0.12) - Z * rand(0.18, 0.284) + 0.043 * F
    arc([a, b], 0.0023, waist, gilt)
    for k in range(9):
        bead(a.lerp(b, 0.72 + 0.034 * k) + 0.005 * X * cos(2 * k), 0.006, waist, violet)
for j in range(3):
    p = belt(0.687 + 0.133 * j) + 0.038 * F
    oval(p, 0.021 * X, 0.021 * Y, 0.054 * Z, ebony, waist)
    ring(p, 0.023 * X, 0.023 * Y, 0.006, waist, tar)
    bead(p + 0.054 * Z, 0.015, waist, brass)
grid(
    22,
    14,
    lambda t, v: (
        belt(0.529)
        + V(
            (
                0.11 * v + 0.038 * t,
                -0.044 + 0.017 * cos(9 * v + 3 * t) - 0.073 * t,
                -0.372 * t + 0.039 * v,
            )
        ),
        waist,
        uv(319 + 11 * v, 367 + 48 * t),
    ),
    panel,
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
        [0.102, 0.103, 0.101, 0.086, 0.069, 0.077, 0.065, 0.053, 0.046],
        lambda u, v: uv(156 + 11 * sin(tau * v), 694 + 71 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(169 + 19 * sin(tau * v), 782 - u * 63)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (162, 743))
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
            (177 - 48 * u if u < 0.554 else 141 - 31 * u) + 10 * sin(tau * v),
            (206 + 123 * u if u < 0.554 else 244 + 102 * u),
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (167, 215))
    for i in [0.482, 0.523, 0.557, 0.913, 0.961]:
        tube(
            lambda t: sleeve(i + 0.014 * sin(t * tau), t),
            0.017 if i < 0.7 else 0.006,
            sw(i),
            linen if i < 0.7 else tar,
            33,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.04 * X, 0.039 * Y, 0.042 * Z, skin, w)
    oval(h + 0.046 * F, 0.024 * X, 0.059 * Y, 0.051 * Z, skin, w)
    for j in range(4):
        q = h + 0.089 * F + (j - 1.5) * 0.022 * Z
        digit = group(f"Finger.{s}.{j}")
        l = [0.064, 0.081, 0.094, 0.084][j]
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
            blush,
            digit,
        )
        bead(pts[-1], 0.008, digit, skin)
        arc(
            [h + s * 0.02 * X, q - 0.027 * F + s * 0.019 * X, q + s * 0.008 * X],
            0.002,
            w,
            blush,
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


def slab(c, x, y, z, m, w):
    for i, j, k in [(x, y, z), (y, z, x), (z, x, y)]:
        for s in sides:
            grid(
                1,
                1,
                lambda u, v: (c + i * (2 * v - 1) + j * (2 * u - 1) + s * k, w, (u, v)),
                m,
                s < 0,
            )


# Five independent glazed leaves stand proud of five recessed wells.
glow = finish("Lit windows", (0.489, 0.276, 0.108), 0.12, 0.457, 1.24)
for i, (c, q) in enumerate(shutters):
    x, y, z = q @ X, q @ F, q @ Z
    slab(c - 0.033 * y, 0.052 * x, 0.026 * y, 0.069 * z, tar, torso)
    slab(c - 0.006 * y, 0.036 * x, 0.001 * y, 0.051 * z, glow, torso)
    for s in sides:
        slab(c + s * 0.045 * x, 0.006 * x, 0.015 * y, 0.067 * z, brass, torso)
        slab(c + s * 0.061 * z, 0.044 * x, 0.015 * y, 0.006 * z, brass, torso)
        ring(
            c + s * 0.065 * z + 0.016 * y, 0.01 * x, 0.012 * z, 0.004, torso, brass, 12
        )
        for r in sides:
            bead(c + 0.044 * s * x + 0.017 * y + 0.059 * r * z, 0.006, torso, tar)
    w = group(f"Glass.{i}")
    slab(c + 0.007 * y, 0.039 * x, 0.003 * y, 0.055 * z, ebony, w)
    for s in sides:
        slab(c + 0.01 * y + s * 0.036 * x, 0.0019 * x, 0.0015 * y, 0.055 * z, tar, w)
    bead(c + 0.014 * y + 0.031 * x, 0.005, w, brass)
for s in sides:
    # The twin silhouettes look away from each other. Cut a full profile
    # for each one with a distinct brow, nose, philtrum and lower lip.
    center = V((s * 0.255, 0.142, 1.965))
    ph = group(f"Profile.{s}")

    def silhouette(t, v):
        z, x, r, w = profile(
            [
                (-0.121, 0.055, 0.001, 0.001),
                (-0.115, 0.057, 0.039, 0.031),
                (-0.095, 0.031, 0.071, 0.059),
                (-0.081, 0.04, 0.074, 0.063),
                (-0.071, 0.042, 0.078, 0.066),
                (-0.061, 0.044, 0.066, 0.069),
                (-0.054, 0.036, 0.083, 0.071),
                (-0.044, 0.022, 0.084, 0.073),
                (-0.038, 0.033, 0.108, 0.075),
                (-0.031, 0.036, 0.111, 0.075),
                (0.004, -0.002, 0.11, 0.077),
                (0.019, -0.005, 0.108, 0.079),
                (0.032, -0.006, 0.124, 0.079),
                (0.061, -0.017, 0.114, 0.076),
                (0.094, -0.019, 0.092, 0.067),
                (0.115, -0.018, 0.071, 0.061),
                (0.128, -0.021, 0.053, 0.046),
                (0.139, -0.017, 0.001, 0.001),
            ],
            t,
        )
        a = tau * v
        return center + s * X * (x + r * cos(a)) + Z * z + Y * w * sin(a)

    grid(85, 29, lambda t, v: (silhouette(t, v), ph, (t, v)), ghost, s < 0)
    arc(
        [
            center - s * 0.039 * X - 0.037 * Z,
            center - s * 0.043 * X - 0.139 * Z,
            center - 0.271 * Z,
            center + 0.012 * s * X - 0.417 * Z,
        ],
        lambda t: 0.063 + 0.03 * t,
        mix("Chest", f"Profile.{s}", 0.56),
        ghost,
        27,
        13,
    )
    for k in range(12):
        a = rand(0.043, 0.088)
        arc(
            [
                center + 0.057 * Z,
                center + V((-s * a, 0.027, 0.071)),
                center + V((-s * (a + 0.051), 0.076, -0.011)),
                center + V((-s * (a + 0.033), 0.09, -0.193)),
            ],
            lambda t: 0.014 * (1 - 0.951 * t),
            ph,
            ghost,
            17,
            5,
        )
    start = V((s * 0.275, 0.123, 1.571))
    elbow = V((s * 0.483, 0.229, 1.622))
    wrist = V((s * 0.474, 0.074, 1.736))
    arm, fore, palm = f"Spirit.{s}", f"Echo.{s}", f"Palm.{s}"
    arc(
        [start, elbow, wrist],
        lambda t: spline([0.078, 0.051, 0.042, 0.038, 0.024], t),
        lambda t: mix(arm, fore, ease((t - 0.394) / 0.212)),
        ghost,
        35,
        18,
    )
    w = group(palm)
    oval(
        wrist + 0.029 * Z - s * 0.023 * X,
        0.042 * X - 0.027 * s * Z,
        0.032 * Y,
        0.026 * X + 0.031 * s * Z,
        ghost,
        w,
    )
    for j in range(4):
        q = wrist - s * 0.046 * X + 0.048 * Z + Y * (j - 1.5) * 0.019
        arc(
            [
                q,
                q - 0.032 * s * X + 0.02 * Z,
                q - 0.063 * s * X + 0.014 * Z,
                q - 0.079 * s * X + (j - 2) * 0.005 * Z,
            ],
            lambda t: 0.0092 - 0.005 * t,
            w,
            ghost,
            14,
            6,
        )
    arc(
        [wrist, wrist - 0.043 * s * X - 0.01 * Z, wrist - 0.076 * s * X + 0.007 * Z],
        0.011,
        w,
        ghost,
        12,
        7,
    )
mesh.finish("One twin, two shadows")
counts = dict(Idle=124, Move=44, Attack=92, Hit=28, Victory=112, Yield=88)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 92, b / 92, c / 92, d / 92)

    step = float(name == "Move")
    seal = cue(2, 21, 25, 39)
    flare = cue(9, 29, 57, 78)
    strike = cue(28, 43, 45, 64)
    recoil = cue(41, 56, 59, 84)
    hit = beat("Hit", 0, 0.24, 0.31, 0.741)
    gasp = beat("Hit", 0.269, 0.54, 0.63, 0.957)
    vote = beat("Victory", 0.013, 0.39, 0.745, 0.987)
    hail = beat("Victory", 0.301, 0.474, 0.613, 0.876)
    nod = beat("Victory", 0.599, 0.731, 0.798, 0.947)
    kneel = beat("Yield", 0.057, 0.864)
    bow = beat("Yield", 0.273, 0.953)
    breath = sin(p)
    glance = beat("Idle", 0.132, 0.326, 0.512, 0.809)
    offset = V(
        (
            0.012 * breath
            + 0.041 * step * sin(p)
            - 0.063 * seal
            + 0.049 * strike
            + 0.082 * hit,
            -0.012 * breath
            + 0.13 * seal
            - 0.207 * strike
            + 0.086 * hit
            - 0.027 * gasp
            - 0.061 * bow,
            -0.029
            - 0.011 * breath
            - 0.032 * step
            - 0.019 * step * cos(2 * p)
            - 0.123 * seal
            - 0.089 * strike
            - 0.086 * hit
            - 0.041 * gasp
            - 0.24 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.164 * cos(phase) * F + 0.085 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.162 * s * X)
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.03
                    + 0.019 * sin(2 * p + s)
                    + step * (0.074 + 0.053 * cos(phase))
                    + 0.094 * seal
                    + 0.137 * strike
                    + 0.205 * kneel
                ),
            )
            @ Q(
                X,
                0.021
                + 0.022 * cos(p + s)
                + 0.067 * step
                + 0.163 * strike
                - 0.041 * seal,
            ),
        )
    key("Hem", Q(X, -0.029 - 0.139 * step - 0.126 * seal - 0.146 * hit - 0.313 * kneel))
    turn = Q(
        Z,
        0.043 * breath
        + 0.13 * step * sin(p)
        - 0.237 * seal
        + 0.26 * strike
        - 0.338 * hit
        + 0.179 * gasp
        + 0.124 * glance,
    ) @ Q(
        X,
        0.029 * breath
        + 0.077 * step
        - 0.117 * seal
        + 0.348 * strike
        - 0.236 * hit
        + 0.161 * gasp
        + 0.437 * kneel
        - 0.057 * vote,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.036
            - 0.113 * breath
            + 0.296 * seal
            - 0.218 * strike
            - 0.341 * glance
            - 0.161 * hit
            + 0.14 * nod,
        )
        @ Q(
            X,
            -0.033
            + 0.041 * cos(p * 2)
            - 0.066 * seal
            - 0.26 * strike
            + 0.174 * recoil
            + 0.198 * gasp
            - 0.126 * vote
            + 0.241 * nod
            + 0.396 * bow,
        )
        @ Q(Y, 0.032 * sin(p) - 0.117 * glance + 0.129 * seal - 0.123 * gasp),
    )
    for i in range(5):
        opening = cue(4 + 3 * i, 15 + 3 * i, 63 - 2 * i, 75 - 2 * i)
        key(
            f"Glass.{i}",
            Q(Z, -1.34 * opening - 0.876 * vote - 0.083 * gasp - 0.031 * (1 - cos(p))),
        )
    for s, (a, k, h) in arms.items():
        key(
            f"Plait.{s}",
            Q(
                X,
                0.061 * cos(p + s)
                - 0.107 * step
                + 0.157 * strike
                - 0.21 * hit
                + 0.306 * bow,
            )
            @ Q(Y, s * (0.039 * breath + 0.197 * seal + 0.121 * hit)),
        )
        key(
            f"Profile.{s}",
            Q(
                Z,
                -s
                * (
                    0.073
                    + 0.094 * sin(p + s)
                    + 0.876 * seal
                    + 1.351 * strike
                    - 0.319 * recoil
                    + 0.231 * hit
                    + 0.638 * vote
                ),
            )
            @ Q(X, 0.061 * cos(p) + 0.177 * step + 0.236 * gasp + 0.36 * bow)
            @ Q(Y, s * (0.097 * seal - 0.194 * strike + 0.168 * vote)),
        )
        start = chest + turn @ (a - chest)
        move = V(
            (
                s
                * (
                    0.017 * breath
                    - 0.214 * seal
                    - 0.283 * strike
                    + 0.147 * recoil
                    + 0.121 * hit
                    - 0.232 * vote
                    - 0.173 * bow
                ),
                0.151 * s * step * cos(p)
                - 0.251 * seal
                - 0.343 * strike
                - 0.127 * recoil
                - 0.237 * vote
                - 0.196 * bow,
                0.019 * breath
                + 0.041 * step
                + 0.369 * seal
                + 0.181 * strike
                + 0.201 * recoil
                + 0.155 * hit
                + 0.316 * vote
                + 0.209 * hail
                - 0.124 * bow,
            )
        )
        rotation = (
            Q(Z, -s * (0.108 + 0.647 * seal + 0.334 * strike + 0.41 * vote))
            @ Q(
                X,
                0.896
                + 0.066 * breath
                - 1.422 * seal
                - 0.841 * strike
                - 0.491 * recoil
                - 1.489 * vote
                - 0.113 * bow
                - 0.16 * step,
            )
            @ Q(Y, s * (1.197 * vote + 0.571 * strike))
        )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.691 + Y * 0.257 - Z * 0.681
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        for i in range(4):
            close = beat("Attack", 0.05 + i * 0.013, 0.205 + i * 0.013, 0.267, 0.441)
            curl = (
                0.137
                + 0.041 * (3 - i)
                + 0.062 * sin(p + i)
                + 0.896 * close
                + 0.223 * step
                + 0.447 * hit
                + 0.356 * bow
                - 0.129 * strike
                - 0.174 * vote
            )
            key(
                f"Finger.{s}.{i}",
                Q(Z, -s * curl)
                @ Q(X, (1.5 - i) * (0.021 + 0.114 * vote + 0.111 * strike)),
            )
        # The second pair of hands draws apart, then reaches over her
        # shoulders. Solve in the chest frame to follow her forward lean.
        a = V((s * 0.275, 0.123, 1.571))
        k = V((s * 0.483, 0.229, 1.622))
        h = V((s * 0.474, 0.074, 1.736))
        pull = cue(25 + 3 * s, 43 + s, 46 + s, 68 + 2 * s)
        target = h + V(
            (
                s
                * (
                    0.022 * breath
                    + 0.068 * seal
                    - 0.226 * pull
                    + 0.09 * hit
                    + 0.014 * vote
                ),
                -0.037 * sin(p + s)
                - 0.092 * seal
                - 0.546 * pull
                - 0.181 * vote
                + 0.086 * bow,
                0.024 * sin(p + s)
                + 0.114 * seal
                - 0.046 * pull
                + 0.029 * hit
                + 0.117 * vote
                - 0.228 * bow,
            )
        )
        delta = target - a
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.001
        )
        top, bottom, slide = solve(
            a, k, h, a, target, s * 0.962 * X + 0.612 * Y - 0.521 * Z
        )
        key(f"Spirit.{s}", top)
        key(f"Echo.{s}", top.inverted() @ bottom)
        key(
            f"Palm.{s}",
            bottom.inverted()
            @ Q(Z, s * (0.088 * breath + 1.257 * pull - 0.286 * seal - 0.398 * bow))
            @ Q(Y, s * (0.137 * breath - 0.428 * pull + 0.447 * vote)),
        )


bake(rig, tuple(counts.values()), pose)
