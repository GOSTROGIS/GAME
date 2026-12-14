"""Tesk Marrow • Ebb Counter. Blender 4.3 -- model.glb."""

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
    "Tesk Marrow", bpy.data.armatures.new("The last weight")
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
rng = random.Random(93414)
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
    hip = V((s * 0.132, 0, 1.05))
    knee = V((s * 0.171, -0.051, 0.578))
    ankle = V((s * 0.214, 0.031 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.227, 0, 1.621))
    elbow = V((s * 0.331, -0.044, 1.299))
    wrist = V((-0.437, -0.155, 1.069)) if s < 0 else V((0.557, -0.286, 1.112))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Flap.{s}", chest + 0.211 * s * X, chest + 0.347 * s * X - 0.645 * Z, "Root")
    joint(
        f"Braid.{s}",
        head + V((s * 0.102, -0.037, -0.055)),
        head + V((s * 0.137, -0.174, -0.303)),
        "Head",
    )
    if s < 0:
        for j in range(4):
            pivot = wrist + 0.089 * F + (j - 1.5) * 0.022 * Z
            joint(f"Finger.{j}", pivot, pivot + 0.084 * F, "Hand.-1")
bail = arms[1][2] + 0.087 * F
pivot = bail - 0.239 * Z
joint("Handle", bail, bail + 0.094 * Z, "Hand.1")
joint("Beam", pivot, pivot + 0.184 * X, "Handle")
for s in sides:
    end = pivot + s * 0.164 * X
    joint(f"Slings.{s}", end, end - 0.207 * Z, "Beam")
    joint(f"Pan.{s}", end - 0.207 * Z, end - 0.256 * Z, f"Slings.{s}")
joint("Purse", V((-0.226, -0.148, 1.013)), V((-0.256, -0.164, 0.81)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Ebb linen",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-tesk_marrow_ebb_counter.webp",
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


skin = finish("Windburn", (0.199, 0.109, 0.073), rough=0.87)
blush = finish("Rosehip", (0.102, 0.039, 0.026), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Brine white", (0.421, 0.373, 0.331), rough=0.728)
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
bone = finish("Carved counters", (0.308, 0.258, 0.203), rough=0.667)
reed = finish("Brown hemp", (0.133, 0.101, 0.069), rough=0.87)
gold = finish("Balance brass", (0.356, 0.211, 0.063), 0.743, 0.293)


def uv(x, y):
    return (x / 534, 1 - y / 812)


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
    (-281, 0.1, -144, 0.1),
    (-269, 48, -132, 69),
    (-248, 87, -104, 118),
    (-201, 141, -66, 156),
    (-161, 154, -35, 181),
    (-113, 162, -16, 197),
    (-74, 178, -5, 213),
    (-31, 181, 2, 219),
    (0, 172, 14, 221),
    (58, 173, 21, 227),
    (116, 174, 22, 218),
    (176, 159, 27, 201),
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
    f = -25 * g(x - 111, z + 61, 63, 51) + 29 * g(x - 113, z + 145, 46, 39)
    f += 24 * g(x - 84, z - 3, 55, 32) - 24 * g(x - 71, z - 39, 62, 24)
    f -= (
        27 * g(x, z - 16, 21, 63)
        + 43 * g(x, z + 32, 26, 59)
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
    for j in range(4):
        f += 1.86 * g(x, z - 79 - j * 21 - 0.001 * x * x, 96, 3.4)
        f += 3.19 * g(x - 142, z + 18 - j * 8 + 0.21 * (x - 117), 27, 2.8)
    f += 4 * g(x - 88, z + 66 + 0.007 * (x - 82) ** 2, 53, 7) + 4 * g(
        x - 79, z + 181, 7, 31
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


art = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
aw, ah = art.size
pixels = np.array(art.pixels[:]).reshape(ah, aw, 4)[::-1, :, :3]
px = (261 + 0.13 * x - 0.006 * z) * aw / 534
py = (41 - 0.173 * z + 0.000045 * z * z + 0.018 * x) * ah / 812
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(874).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.361 * dapple(78, 2, 46, 31) + 0.142 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.522, 0.383, 0.318])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.531 * (photo - base)
pix[:, :, 0] += 0.024 * dapple(91, -66, 62, 48)
for i in range(328):
    u = rng.choice([1, -1]) * rng.randrange(20, 173)
    v = rng.randrange(119, 246)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.558, 0.824)
complexion = finish("Ebb counter", (0.199, 0.109, 0.073), rough=0.932)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.101
tree = complexion.node_tree
im = bpy.data.images.new("Tesk • Ember freckles", width=W, height=D)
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

    colour = finish("Ebb brown " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Tesk iris " + str(s), width=192, height=64)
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
                        (0.292 + tint, 0.213 + tint, 0.158 + tint)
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
            rng.choice([brow, brow, hair]),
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


# Ink follows the throat rather than the braids. The tide marks stay
# on the chest bone so a nod cannot pull them up over the jaw.
def neck(t, v):
    a = v * tau
    d = 0.067 + 0.042 * (1 - t) ** 3 + 0.007 * t + 0.0022 * cos(a * 6 + 2 * t)
    return V((d * sin(a), -0.015 - (d + 0.004) * cos(a), 1.595 + 0.268 * t))


grid(29, 57, lambda t, v: (neck(t, v), torso, (v, t)), skin)
for j in range(4):
    tube(
        lambda v: neck(0.366 + j * 0.058 + 0.012 * cos(v * tau * 11), v),
        0.0026,
        torso,
        tide,
        111,
        6,
    )


def crown(t, a):
    b = 0.601 * cos(a) + 0.019 + 0.041 * cos(5 * a)
    b += t * (pi / 2 - b)
    return head + V(
        (
            0.107 * sin(a) * cos(b),
            0.011 - 0.135 * cos(a) * cos(b),
            0.004 + 0.159 * sin(b),
        )
    )


grid(29, 77, lambda t, v: (crown(t, tau * v), H, (v, t)), ash)
oval(head + 0.017 * Z + 0.091 * Y, 0.089 * X, 0.078 * Y, 0.107 * Z, ash, H, 31, 17)
for s in sides:
    for j in range(41):
        a = j / 41 * pi

        def wave(t):
            return crown(
                t, s * (a + 0.76 * t + 0.077 * cos(15 * t + a * 9)) - 0.147
            ) + 0.004 * V((cos(t * 24 + a), sin(t * 32 + a), sin(t * 23 + a)))

        tube(wave, 0.0078, H, rng.choice([hair, hair, ash]), 22, 5)
        tube(
            lambda t: wave(t) + 0.0066 * (wave(t) - head).normalized(),
            0.0017,
            H,
            silver,
            23,
            4,
        )
    for j in range(17):
        q = rand(-0.023, 0.018)

        def lock(t):
            return path(
                [
                    head + V((-0.023, 0.008, 0.134)),
                    head + V((-0.017 + s * 0.048, -0.086, 0.132 + q)),
                    head + V((s * 0.059, -0.117, 0.079 + q)),
                    head + V((s * 0.097, -0.094, 0.031 + q)),
                    head + V((s * 0.102, -0.062, -0.053 + q)),
                ],
                t,
            ) + 0.009 * V(
                (cos(18 * t + q * 287), sin(24 * t + q * 126), sin(22 * t + q * 163))
            )

        tube(
            lock,
            lambda t: 0.005 * (1 - 0.731 * t),
            H,
            rng.choice([ash, hair, silver]),
            27,
            5,
        )
    for j in range(11):
        a = rand(0.428, 1.081)

        def loose(t):
            return head + V(
                (
                    s * (0.073 + 0.027 * a + 0.012 * cos(17 * t + a * 7)),
                    -0.091 - 0.019 * cos(14 * t + a * 3),
                    0.078 - 0.216 * t * a,
                )
            )

        tube(
            loose,
            lambda t: 0.0032 - 0.0027 * t,
            H,
            rng.choice([ash, hair, silver]),
            28,
            4,
        )
    bead(head + V((s * 0.102, -0.016, -0.048)), 0.009, H, brass)
    ring(head + V((s * 0.103, -0.018, -0.068)), X * 0.013, Z * 0.019, 0.003, H, brass)
    w = group(f"Braid.{s}")

    def core(t):
        return head + path(
            [
                V((s * 0.089, 0.016, -0.011)),
                V((s * 0.111, -0.066, -0.117)),
                V((s * 0.134, -0.141, -0.211)),
                V((s * 0.145, -0.218, -0.311)),
                V((s * 0.144, -0.256, -0.417)),
            ],
            t,
        )

    for i in range(6):

        def knot(t):
            a = 39 * t + tau * i / 6
            return (
                core(t)
                + (0.013 - 0.004 * t) * cos(a) * X
                + 0.008 * sin(2 * a) * Y
                + 0.004 * sin(a) * Z
            )

        tube(knot, lambda t: 0.0094 - 0.005 * t, w, [hair, ash, silver][i % 3], 76, 6)
    for t in [0.266, 0.771, 0.812, 0.838]:
        ring(core(t), 0.017 * X, 0.014 * Y, 0.003, w, brass if t != 0.812 else tar)
    for j in range(14):
        a = rand(-0.029, 0.026)
        arc(
            [
                core(0.861),
                core(0.913) + a * X,
                core(1) + 0.63 * a * X + rand(-0.021, 0.018) * Z,
            ],
            lambda t: 0.0039 - 0.0032 * t,
            w,
            rng.choice([silver, hair, ash]),
        )

# Strands are drawn into the rear knot and closed with two bone pins.
for j in range(35):
    a = j * tau / 35

    def bun(t):
        b = a + 3 * t + 0.114 * sin(9 * t + a)
        d = pi * (t - 0.5)
        return (
            head
            + 0.083 * Y
            + 0.008 * Z
            + V((0.105 * cos(b) * cos(d), 0.103 * sin(d), 0.117 * sin(b) * cos(d)))
        )

    tube(bun, 0.0093, H, rng.choice([ash, hair, ash]), 28, 6)
    tube(lambda t: bun(t) + 0.005 * Y, 0.0017, H, silver, 29, 4)
for s in sides:
    c = head + V((s * 0.103, 0.139, 0.069))
    arc([head - s * 0.046 * X + 0.134 * Y - 0.061 * Z, c], 0.004, H, brass)
    bead(c, 0.009, H, bone)
    for i in range(4):

        def wisp(t):
            return c + V(
                (
                    s * 0.034 * sin(pi * t) + 0.004 * t * cos(13 * t + i),
                    0.007 * i * t,
                    -0.17 * t + 0.014 * t * i,
                )
            )

        tube(wisp, lambda t: 0.0056 - 0.005 * t, H, rng.choice([tar, blue]), 24, 5)


def jacket(t, a):
    x, y, z = profile(
        [
            (0.259, 0.209, 1.074),
            (0.234, 0.18, 1.187),
            (0.202, 0.169, 1.298),
            (0.21, 0.17, 1.413),
            (0.233, 0.184, 1.511),
            (0.241, 0.139, 1.617),
            (0.21, 0.113, 1.641),
            (0.099, 0.095, 1.667),
        ],
        t,
    )
    d = 0.008 * cos(26 * a + 9 * t) + 0.007 * sin(19 * a - 6 * t)
    return V(((x + d) * sin(a), -(y + d) * cos(a) - 0.012, z))


def jt(t):
    return mix("Root", "Chest", ease((t - 0.074) / 0.239))


grid(
    36,
    78,
    lambda t, v: (jacket(t, v * tau), jt(t), uv(140 + 11 * cos(tau * v), 245 - 31 * t)),
    panel,
)
# Diagonal exchange sash with brass keepers and a small sounding tube.
for i in range(8):
    tube(
        lambda v: jacket(0.123 + 0.033 * i + 0.041 * cos(v * tau), v * tau),
        0.023,
        jt(0.123 + i * 0.033),
        [tar, blue, cloak, reed][i % 4],
        66,
        7,
    )


def shoulder(t, v):
    return path(
        [
            V((-0.296, -0.031, 1.367)),
            V((-0.193, -0.167, 1.556)),
            V((-0.151, -0.039, 1.682)),
            V((-0.188, 0.117, 1.497)),
            V((-0.218, 0.149, 1.129)),
        ],
        t,
    ) * V((v, 1, 1))


for s in sides:

    def shawl(t, v):
        a = shoulder(t, s)
        return a + V(
            (
                (v - 0.5) * 0.136,
                cos(3 * tau * v) * 0.009 + 0.023 * sin(pi * v),
                0.014 * cos(9 * v),
            )
        )

    grid(
        43, 17, lambda t, v: (shawl(t, v), torso, uv(301 + 13 * v, 162 + 72 * t)), panel
    )
    for v in [0, 1]:
        tube(lambda t: shawl(t, v), 0.008, torso, tar, 43)
# A hand knotted net over the right shoulder.
for i in range(7):
    for k in [-1, 1]:

        def strand(t):
            a = pi * t
            q = 0.215 + 0.019 * i + 0.013 * k * sin(9 * t)
            return V(
                (q, -0.178 * cos(a), 1.517 + 0.138 * sin(a) - 0.069 * (i / 6) ** 2)
            )

        tube(strand, 0.004, torso, reed, 26, 5)
    for k in range(5):
        bead(strand((k + 0.4) / 5), 0.006, torso, brass)
    p = strand(0)
    arc([p, p - 0.087 * Z], 0.004, torso, reed)


def strap(t, v):
    return (
        path(
            [
                V((-0.33, -0.119, 0.938)),
                V((-0.181, -0.226, 1.181)),
                V((0.011, -0.229, 1.368)),
                V((0.134, -0.181, 1.592)),
                V((0.163, -0.018, 1.667)),
                V((0.126, 0.141, 1.526)),
                V((-0.212, 0.19, 1.201)),
                V((-0.33, 0.055, 1.013)),
            ],
            t,
        )
        + 0.069 * (v - 0.5) * X
    )


grid(
    53,
    7,
    lambda t, v: (strap(t, v), jt(min(1, t * 3)), uv(255 + 12 * v, 264 - 16 * t)),
    panel,
)
for v in [0, 1]:
    tube(lambda t: strap(t, v), 0.006, lambda t: jt(min(1, t * 3)), tar, 52)
    stitch(lambda t: strap(t, 0.054 + 0.892 * v), lambda t: jt(min(1, t * 3)), reed, 84)
for i in range(8):
    bead(strap(0.147 + 0.039 * i, 0.5) + 0.005 * F, 0.004, torso, brass)
c = strap(0.351, 0.5) + 0.013 * F
ring(c, 0.041 * X - 0.018 * Z, 0.033 * Z + 0.019 * X, 0.006, torso, brass)
c = strap(0.23, 0.5) + 0.048 * F
tube(lambda t: c - 0.116 * t * Z - 0.061 * t * X, 0.022, torso, brass, 13, 14)
for i in range(4):
    ring(
        c - 0.033 * i * Z - 0.017 * i * X,
        0.026 * X - 0.011 * Z,
        0.026 * Y,
        0.004,
        torso,
        tar,
    )


# Ledger in a worn leather sleeve. Four protruding leaves and a quill.
def ledger(t, v, d):
    return V(
        (
            -0.315 + 0.144 * v + 0.031 * t,
            -0.227 - 0.043 * d - 0.012 * v,
            1.179 + 0.247 * t - 0.032 * v,
        )
    )


for q in [0, 1]:
    grid(
        6,
        6,
        lambda t, v: (ledger(t, v, q), torso, uv(168 + 32 * v, 286 - 66 * t)),
        panel,
    )
    for i in [0, 1]:
        tube(lambda t: ledger(t, i, q), 0.007, torso, tar, 14)
        tube(lambda t: ledger(i, t, q), 0.007, torso, tar, 14)
    grid(4, 4, lambda t, v: (ledger(t, q, v), torso, (t, v)), tar)
for i in range(4):
    grid(
        4,
        4,
        lambda t, v: (
            ledger(1 + (0.074 + 0.049 * i) * t, v * 0.92 + 0.04, 0.12 + 0.21 * i),
            torso,
            (t, v),
        ),
        linen,
    )
grid(5, 4, lambda t, v: (ledger(0.41 + 0.146 * t, v, 1.106), torso, (t, v)), tar)
ring(ledger(0.472, 0.551, 1.201), 0.017 * X, 0.021 * Z, 0.004, torso, brass)
c = ledger(0.51, 0.924, 1.117)
arc([c, c + 0.089 * X + 0.262 * Z], 0.003, torso, reed)
oval(
    c + 0.076 * X + 0.211 * Z, 0.019 * X, 0.005 * Y, 0.027 * X + 0.061 * Z, linen, torso
)


# Ragged outer panels, divided over the breeches.
def hem(t, v, d):
    a = v * pi
    r = (
        0.237
        + 0.142 * t
        + 0.016 * t * sin(a * 17 + 7 * t)
        + 0.021 * sin(pi * t)
        + d * 0.018
    )
    return V(
        (
            r * sin(a),
            -(r - 0.016) * cos(a),
            1.177
            - t * (0.634 - 0.088 * d)
            + t**4 * (0.029 * cos(5 * a) + 0.009 * cos(51 * a) + 0.057 * v),
        )
    )


def hw(t, v):
    q = ease(t * 1.58)
    z = ease((0.596 - abs(v)) / 0.282)
    e = ease((1 - abs(v)) / 0.189)
    return (
        ("Root", 1 - q * e),
        ("Hem", q * z * e),
        (f"Flap.{1 if v>=0 else -1}", q * (1 - z) * e),
    )


for layer in range(3):

    def part(t, v):
        a = (v * 2 - 1) * [1, 0.962, 0.141][layer] + [0, 0, 0.067][layer]
        if layer == 1:
            a = a * 0.897 + (0.108 if a >= 0 else -0.108)
        return (
            hem(t, a, layer),
            hw(t, a),
            uv(
                *[
                    (195 + 11 * cos(6 * v), 509 + 64 * t),
                    (257 + 19 * sin(17 * v), 433 + 77 * t),
                    (263 + 48 * v, 432 + 104 * t),
                ][layer]
            ),
        )

    div = 128 if layer < 2 else 38
    for st in [0, 0.501]:
        grid(29, div // 2, lambda t, v: part(t, st + 0.499 * v), panel, True)
        tube(
            lambda v: part(1, st + 0.499 * v)[0],
            0.004,
            lambda v: part(1, st + 0.499 * v)[1],
            reed,
            div // 2,
        )
    for j in range(div):
        c, w, _ = part(1, (j + 0.5) / div)
        arc(
            [c, c - 0.022 * Z + rand(-0.008, 0.008) * X, c - rand(0.023, 0.047) * Z],
            0.0015,
            w,
            linen if not layer else tar,
            4,
            4,
        )


def belt(a):
    return V((0.273 * sin(a), -0.259 * cos(a), 1.168 + 0.027 * cos(a + 0.917)))


for i in range(4):
    tube(
        lambda v: belt(v * tau) - 0.021 * i * Z,
        0.023,
        waist,
        tar if i < 2 else reed,
        76,
    )
ring(belt(0.101) + 0.028 * F, 0.066 * X, 0.034 * Z, 0.008, waist, brass)
# Five hanging weights, each carved with its own tally.
for j in range(5):
    a = -0.391 + j * 0.363
    q = belt(a) + 0.027 * (X * sin(a) - Y * cos(a)) - 0.059 * Z
    r = 0.065 + 0.023 * (j % 3)
    e = X * cos(a) + Y * sin(a)
    f = X * sin(a) - Y * cos(a)
    c = q - (0.064 + r) * Z + 0.122 * f
    ring(q - 0.019 * Z, 0.021 * e, 0.023 * Z, 0.005, waist, brass)
    arc([q - 0.022 * Z, q + 0.042 * f - 0.023 * Z, c + 0.032 * Z], 0.008, waist, reed)
    oval(c, 0.045 * e, 0.022 * f, r * Z, bone, waist, 12, 8)
    arc([c + 0.022 * f - 0.034 * Z, c + 0.022 * f + 0.039 * Z], 0.002, waist, tar)
    for i in range(2 + j % 3):
        for s in sides:
            p = c + 0.022 * f + 0.017 * (i - 1.5) * Z
            arc([p, p + 0.019 * s * e + 0.014 * Z], 0.0016, waist, tar)
w = group("Purse")
c = V((-0.293, -0.272, 0.814))
arc([belt(-1.037), c], 0.009, w, reed)
textile(c, 0.086 * X, 0.067 * Y, 0.113 * Z, w, (162, 451), 18, 14)
ring(c + 0.071 * Z, 0.066 * X, 0.049 * Y, 0.008, w, tar)

# A V-shaped wrap covers the top of the shirt above the ledger.
for s in sides:

    def wrap(t):
        return path(
            [
                V((s * 0.18, -0.016, 1.649)),
                V((s * 0.103, -0.142, 1.616)),
                V((s * 0.052, -0.201, 1.496)),
                V((s * 0.012, -0.213, 1.407)),
            ],
            t,
        )

    tube(wrap, 0.021, torso, cloak, 31, 8)
    stitch(lambda t: wrap(t) + 0.019 * F, torso, reed, 23, 0.002)
for s in sides:
    tube(lambda t: wrap(t) + 0.013 * s * X, 0.008, torso, reed, 37, 6)
for j in range(3):
    tube(
        lambda v: jacket(0.831 + j * 0.049, v * tau) + 0.006 * F,
        0.005,
        torso,
        blue,
        62,
        5,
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
        [0.107, 0.116, 0.118, 0.111, 0.103, 0.091, 0.074, 0.067, 0.057],
        lambda u, v: uv(170 + 16 * sin(tau * v), 606 + 151 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(156 + 16 * sin(tau * v), 789 - u * 71)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.084 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (154, 744))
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
        [0.081, 0.084, 0.088, 0.091, 0.089, 0.067, 0.055, 0.046, 0.039],
        lambda u, v: uv(
            (151 - 64 * u if u < 0.564 else 134 - 44 * u) + 9 * sin(tau * v),
            (196 + 104 * u if u < 0.564 else 192 + 147 * u),
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (164, 174))
    for i in [0.419, 0.481, 0.536]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(11 * t), t),
            0.016,
            sw(i),
            panel,
            37,
            8,
            sampled(139, 218, 11, 21),
        )
    for i in [0.631, 0.674, 0.814, 0.837, 0.866]:
        tube(
            lambda t: sleeve(i + 0.009 * cos(13 * pi * t), t),
            0.0037,
            sw(i),
            tide,
            57,
            5,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.046 * X, 0.042 * Y, 0.046 * Z, skin, w)
    if s < 0:
        oval(h + 0.046 * F, 0.024 * X, 0.059 * Y, 0.051 * Z, skin, w)
        for j in range(4):
            q = h + 0.089 * F + (j - 1.5) * 0.022 * Z
            digit = group(f"Finger.{j}")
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

# The grip, beam, triple suspension and pan each have their own
# pivot. Every hanging line terminates on a bail on the rolled rim.
w = group("Handle")
arc([bail + 0.066 * Z, bail - 0.16 * Z], 0.018, w, brass, 12, 10)
for s in sides:
    arc(
        [bail - 0.067 * Z, pivot + 0.061 * Z + 0.024 * s * Y, pivot + 0.024 * s * Y],
        0.011,
        w,
        brass,
    )
for i in [0.063, -0.061, -0.122]:
    ring(bail + i * Z, 0.021 * X, 0.019 * Y, 0.004, w, tar)
bead(bail + 0.078 * Z, 0.023, w, gold)
arc([pivot - 0.036 * Y, pivot + 0.036 * Y], 0.014, w, gold)
w = group("Beam")
arc([pivot - 0.169 * X, pivot + 0.169 * X], 0.012, w, gold, 13, 9)
for s in sides:
    end = pivot + s * 0.164 * X
    arc([pivot + 0.073 * Z, end - 0.023 * s * X], 0.005, w, brass)
    arc([pivot, pivot + 0.087 * Z], 0.005, w, brass)
    ring(end, 0.014 * X, 0.014 * Z, 0.0045, w, gold)
    bead(end, 0.008, w, tar)
    sling = group(f"Slings.{s}")
    pan = group(f"Pan.{s}")
    center = end - 0.207 * Z
    for j in range(3):
        a = j * tau / 3 + 0.196
        to = center + 0.077 * (cos(a) * X + sin(a) * Y)
        arc([end, to], 0.0029, sling, brass, 17, 6)
        for k in range(5):
            bead(end.lerp(to, 0.134 + 0.164 * k), 0.0039, sling, gold)
        ring(to, 0.007 * (sin(a) * X - cos(a) * Y), 0.008 * Z, 0.0026, pan, gold, 13, 5)

    def dish(t, v):
        radius, height = profile(
            [
                (0.001, -0.036),
                (0.036, -0.031),
                (0.061, -0.021),
                (0.077, -0.008),
                (0.079, 0),
                (0.073, 0.001),
                (0.054, -0.016),
                (0.025, -0.024),
                (0.001, -0.026),
            ],
            t,
        )
        return center + radius * (sin(v * tau) * X - cos(v * tau) * Y) + height * Z

    grid(27, 42, lambda t, v: (dish(t, v), pan, (v, t)), brass)
    ring(center, 0.078 * X, 0.078 * Y, 0.004, pan, gold, 37)
    ring(center - 0.029 * Z, 0.042 * X, 0.042 * Y, 0.003, pan, tar, 31)
    bead(center - 0.038 * Z, 0.009, pan, gold)
mesh.finish("The last weight")
counts = dict(Idle=116, Move=42, Attack=86, Hit=28, Victory=104, Yield=84)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    step = float(name == "Move")
    wind = cue(1, 16, 21, 36)
    lift = cue(7, 22, 41, 68)
    strike = cue(21, 39, 40, 61)
    follow = cue(31, 47, 52, 74)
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
            - 0.203 * strike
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
            - 0.224 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.181 * cos(phase) * F + 0.089 * swing**2 * Z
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
        0.049 * breath
        + 0.141 * step * sin(p)
        + 0.46 * wind
        - 0.613 * strike
        + 0.264 * hit
        - 0.213 * gasp
        + 0.124 * glance,
    ) @ Q(
        X,
        0.029 * breath
        + 0.082 * step
        - 0.093 * wind
        + 0.274 * strike
        - 0.251 * hit
        + 0.147 * gasp
        + 0.381 * kneel
        - 0.071 * grant,
    )
    key("Chest", turn)
    look = (
        Q(
            Z,
            0.041
            + 0.125 * breath
            - 0.361 * wind
            + 0.519 * strike
            + 0.276 * glance
            + 0.208 * hit
            + 0.153 * nod,
        )
        @ Q(
            X,
            -0.083
            + 0.031 * cos(p * 2)
            + 0.074 * wind
            - 0.148 * strike
            + 0.19 * follow
            + 0.183 * gasp
            + 0.16 * grant
            - 0.184 * drink
            + 0.224 * nod
            + 0.393 * bow,
        )
        @ Q(Y, 0.037 * sin(p) + 0.132 * glance - 0.104 * wind + 0.144 * gasp)
    )
    key("Head", look)
    key(
        "Purse",
        Q(
            X,
            -0.062 * sin(2 * p)
            - 0.11 * step
            - 0.214 * wind
            + 0.229 * strike
            - 0.091 * hit,
        )
        @ Q(Y, 0.063 + 0.119 * step + 0.152 * wind + 0.163 * bow),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Braid.{s}",
            look.inverted()
            @ Q(
                X,
                0.089
                + 0.037 * cos(2 * p + s)
                - 0.061 * step
                - 0.061 * strike
                - 0.097 * bow,
            )
            @ Q(Y, -s * (0.054 + 0.028 * breath + 0.083 * wind + 0.067 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.021 * breath
                    + 0.246 * wind
                    - 0.192 * lift
                    - 0.124 * strike
                    - 0.112 * hit
                    + 0.244 * grant
                    + 0.136 * bow,
                    -0.115 * step * cos(p)
                    - 0.331 * wind
                    + 0.126 * strike
                    + 0.161 * follow
                    - 0.234 * grant
                    - 0.083 * drink
                    - 0.182 * bow,
                    0.013 * breath
                    + 0.053 * step
                    + 0.32 * wind
                    + 0.206 * lift
                    + 0.097 * strike
                    + 0.219 * hit
                    + 0.301 * grant
                    + 0.163 * drink
                    - 0.069 * bow,
                )
            )
            rotation = (
                Q(Z, 0.168 * glance + 0.521 * wind - 0.419 * strike + 0.417 * grant)
                @ Q(
                    X,
                    1.046
                    + 0.064 * breath
                    - 1.223 * wind
                    - 0.577 * lift
                    - 1.141 * grant
                    - 0.273 * bow,
                )
                @ Q(Y, -0.942 * grant)
            )
        else:
            move = V(
                (
                    0.024 * breath
                    + 0.111 * wind
                    + 0.109 * lift
                    - 0.463 * strike
                    - 0.191 * follow
                    + 0.093 * hit
                    - 0.036 * grant
                    + 0.061 * step
                    + 0.038 * bow,
                    0.109 * step * cos(p)
                    + 0.121 * wind
                    - 0.507 * strike
                    - 0.114 * follow
                    - 0.176 * grant
                    - 0.131 * bow,
                    0.019 * breath
                    + 0.068 * step
                    + 0.287 * wind
                    + 0.329 * lift
                    + 0.092 * strike
                    - 0.123 * follow
                    + 0.18 * hit
                    + 0.374 * grant
                    + 0.299 * drink
                    - 0.117 * bow,
                )
            )
            rotation = Q(
                Y, 0.095 * breath - 0.31 * wind + 0.138 * strike + 0.153 * grant
            ) @ Q(
                X,
                -0.024
                + 0.068 * breath
                + 0.17 * step
                + 0.663 * wind
                - 1.296 * strike
                - 0.337 * follow
                + 0.227 * hit
                - 0.241 * bow,
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.712 + Y * 0.221 - Z * 0.734
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        if s < 0:
            for i in range(4):
                curl = (
                    0.124
                    + 0.06 * (3 - i)
                    + 0.061 * sin(p + i)
                    + 0.819 * wind
                    + 0.203 * step
                    + 0.456 * hit
                    + 0.31 * bow
                    - 0.126 * strike
                    - 0.171 * grant
                )
                key(
                    f"Finger.{i}",
                    Q(Z, curl)
                    @ Q(X, (1.5 - i) * (0.024 + 0.107 * grant + 0.121 * strike)),
                )
    key("Handle")
    beam = Q(Z, 0.066 * breath - 0.331 * wind + 0.512 * strike - 0.371 * follow) @ Q(
        Y,
        0.076 * sin(2 * p)
        + 0.153 * step * cos(p)
        + 0.324 * wind
        - 0.366 * strike
        + 0.193 * follow
        - 0.213 * hit
        + 0.144 * grant,
    )
    key("Beam", rotation.inverted() @ beam)
    whip = cue(28, 41, 43, 59)
    settle = cue(46, 59, 62, 81)
    for s in sides:
        pendulum = Q(
            X,
            0.11 * cos(2 * p + s)
            + 0.226 * step * sin(p)
            - 0.496 * wind
            - 1.147 * whip
            + 0.373 * settle
            + 0.173 * hit
            - 0.224 * grant,
        ) @ Q(
            Y,
            -s * (0.04 + 0.023 * sin(p + s) + 0.187 * wind + 0.11 * hit)
            + 0.266 * strike
            - 0.216 * follow,
        )
        key(f"Slings.{s}", beam.inverted() @ pendulum)
        key(f"Pan.{s}", Q())


bake(rig, tuple(counts.values()), pose)
