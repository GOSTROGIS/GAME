"""Edda Key • Warden of the Empty Bed. Blender 4.3 -- model.glb."""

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
    "Edda Key", bpy.data.armatures.new("The final lock")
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
rng = random.Random(87128)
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
joint("Master", rail, rail + 0.17 * Z, "Hand.-1")
joint("Ring", bail, bail + 0.21 * Z, "Hand.1")
joint("Keys", bail - 0.146 * Z, bail - 0.387 * Z, "Ring")

mesh.sculpt()
panel = mesh.front = paint(
    "Pearl raiment",
    Path(__file__).resolve().parents[3] / "site/infirmary/procession/edda_key.webp",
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


skin = finish("Field skin", (0.229, 0.143, 0.092), rough=0.87)
blush = finish("Rosehip", (0.174, 0.079, 0.046), rough=0.84)
fold = finish("Crease", (0.035, 0.013, 0.006), rough=0.9)
hair = finish("Fallen night", (0.022, 0.009, 0.005), rough=0.728)
silver = finish("Caramel", (0.134, 0.077, 0.034), rough=0.735)
ash = finish("Warm chestnut", (0.071, 0.033, 0.013), rough=0.84)
pearl = finish("Reflection", (0.689, 0.611, 0.544), 0.3, 0.277)
brass = finish("Old brass", (0.438, 0.237, 0.081), 0.72, 0.36)
tar = finish("Nubuck", (0.026, 0.017, 0.014), 0.07, 0.67)
ebony = finish("Black glass", (0.009, 0.007, 0.011), 0.51, 0.171)
linen = finish("Unbleached gauze", (0.383, 0.273, 0.172), rough=0.911)
gilt = finish("Aureole", (0.771, 0.411, 0.139), 0.77, 0.32)
flax = finish("Waxed voile", (0.329, 0.244, 0.174), rough=0.865)
red = finish("Tarnish", (0.129, 0.063, 0.027), 0.381, 0.457)
charcoal = finish("Brocade", (0.241, 0.167, 0.088), 0.166, 0.652)
honey = finish("Fire opal", (0.427, 0.124, 0.049), 0.216, 0.212, 0.376)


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
mm = 0.000579


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -144, 0.1),
    (-271, 62, -132, 67),
    (-238, 99, -97, 111),
    (-211, 129, -55, 156),
    (-167, 152, -33, 179),
    (-119, 169, -17, 194),
    (-71, 181, -2, 213),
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
    f = -21 * g(x - 105, z + 72, 51, 48) + 16 * g(x - 113, z + 145, 46, 39)
    f += 22 * g(x - 84, z - 3, 55, 32) - 15 * g(x - 71, z - 39, 62, 24)
    f -= (
        20 * g(x, z - 16, 21, 63)
        + 32 * g(x, z + 32, 25, 59)
        + 44 * g(x, z + 85, 32, 26)
    )
    f -= 23 * g(x - 32, z + 91, 17, 23) + 11 * g(x, z + 105, 16, 17)
    f += 8 * g(x - (44 - (z + 92) * 0.47), z + 135, 7, 52)
    f -= 25 * g(x, z + 157, 76, 42) + 4 * g(x - 11, z + 121, 5, 17)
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
px = (345 + 0.147 * x + 0.007 * z) * aw / 721
py = (57 - 0.137 * z + 0.000041 * z * z + 0.007 * x) * ah / 721
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
tone = np.random.default_rng(519).normal(0.883, 0.052, (D, W))
tone += 0.104 * dapple(107, -56, 49, 43) + 0.086 * dapple(0, -67, 21, 43)
tone -= 0.253 * dapple(78, 2, 46, 31) + 0.097 * dapple(0, -195, 52, 11)
base = tone[:, :, None] * np.array([0.571, 0.428, 0.355])
blend = (
    np.clip((np.cos(a) - 0.36) / 0.44, 0, 1)
    * np.clip((z + 201) / 67, 0, 1)
    * np.clip((176 - z) / 51, 0, 1)
    * np.clip((151 - abs(x)) / 42, 0, 1)
)
blend *= 1 - 0.935 * dapple(82, 0, 54, 23)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = base + blend[:, :, None] * 0.399 * (photo - base)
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
im = bpy.data.images.new("Edda Key • Hollow Abbey", width=W, height=D)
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
oval(head - 0.207 * Z, 0.076 * X, 0.079 * Y, 0.153 * Z, skin, torso, 26, 17)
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
    eye_image = bpy.data.images.new("Edda Key iris " + str(s), width=192, height=64)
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
        z = 32 + 23 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
oval(head + 0.059 * Z + 0.042 * Y, 0.114 * X, 0.134 * Y, 0.133 * Z, hair, H, 31, 22)
for i in range(31):
    a = (i - 15) * 0.088
    base = head + V(
        (0.117 * sin(a), -0.09 + 0.089 * (1 - cos(a)), 0.131 * cos(a) + 0.042)
    )
    k = rand(0.068, 0.117) + 0.074 * abs(sin(a)) ** 3
    phase = rand(0, tau)

    def spiral(t):
        b = phase + 18 * t
        return base + V(
            (
                0.012 * cos(b) + 0.03 * sin(a) * t,
                0.01 * sin(b) - 0.024 * t,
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
                s * (0.121 + 0.007 * cos(b + t * 24) + 0.022 * t),
                -0.081 + 0.017 * sin(t * 23 + b) + 0.032 * sin(a * 3),
                0.067 - t * (0.191 - 0.028 * cos(b)),
            )
        )

    tube(cork, lambda t: 0.0061 - 0.0045 * t, H, rng.choice([hair, ash, silver]), 43, 5)
# The chapel left half her crown in the lock. One fluted hollow horn remains.
for s in sides:
    ear = pt(s * 184, -19, -61)
    arc(
        [
            ear,
            ear + 0.036 * Y + 0.009 * Z + 0.035 * s * X,
            ear + 0.089 * Y + 0.027 * Z + 0.076 * s * X,
        ],
        lambda t: 0.021 * (1 - t) ** 0.67,
        H,
        skin,
        16,
        9,
    )
    ring(ear + 0.022 * s * X - 0.045 * Z, 0.013 * X, 0.042 * Z, 0.0025, H, gilt)
    bead(ear + 0.022 * s * X - 0.083 * Z, 0.011, H, pearl)
    w = group(f"Veil.{s}")
    for i in range(16):
        a = rand(-0.371, 2.09)
        opening = head + V((s * 0.099 * cos(a), 0.122 * sin(a) + 0.015, 0.084))
        length = rand(0.23, 0.427)

        def hairpin(t):
            q = a * 6 + 24 * t
            return opening + V(
                (
                    s * (0.039 * sin(t * pi * 0.61) + 0.019 * cos(q)),
                    0.017 * sin(q) + 0.114 * t,
                    -length * t,
                )
            )

        tube(
            hairpin,
            lambda t: 0.019 * (1 - t**3),
            w,
            rng.choice([ash, hair, hair]),
            39,
            7,
        )
        tube(
            lambda t: hairpin(t) + 0.012 * s * X,
            lambda t: 0.002 * (1 - t),
            w,
            silver,
            39,
            5,
        )


def thorn(t):
    a = t * 5.03
    return head + V(
        (
            0.106 + 0.113 * t + 0.091 * sin(a),
            0.007 - 0.033 * t,
            -0.022 + 0.102 * (1 - cos(a)) + 0.103 * t,
        )
    )


tube(thorn, lambda t: 0.056 * (1 - t) ** 0.797, H, red, 46, 18)
for i in range(20):
    t = 0.046 * i
    tube(
        lambda u: thorn(t + 0.029 * u),
        0.057 * (1 - t) ** 0.797,
        H,
        brass if i in [2, 5, 11, 17] else charcoal,
        4,
        13,
    )
for j in [-1, 1]:
    arc(
        [
            thorn(0),
            thorn(0) + V((-0.028, -0.084, 0.024 * j)),
            facepos(94, 31 if j > 0 else -67, 3),
        ],
        lambda t: 0.012 * (1 - t),
        H,
        gilt,
        12,
    )
disc = head + 0.246 * Y
ring(disc, 0.221 * X, 0.206 * Z, 0.004, torso, gilt, 86)
ring(disc, 0.251 * X, 0.237 * Z, 0.003, torso, brass, 86)
for j in range(36):
    a = tau * j / 36
    ray = sin(a) * X + cos(a) * Z
    tube(
        lambda t: disc + (0.191 + t * (0.188 if j % 4 == 0 else 0.092)) * ray,
        lambda t: 0.004 * (1 - t) ** 0.52,
        torso,
        gilt,
        6,
    )
    bead(disc + 0.241 * ray, 0.008, torso, gilt)
# Centre part swept into the ringlets covering both temples.
for s in sides:
    for j in range(19):
        h = j / 18

        def sweep(t):
            a = t * (1.431 + 0.221 * h)
            z = 0.083 + 0.073 * h + 0.011 * sin(t * tau) - 0.054 * t**2
            p = head + V(
                (
                    s * (0.111 + 0.007 * h) * sin(a),
                    -0.098 * cos(a) + 0.016 - 0.021 * sin(a) + 0.055 * h * h,
                    z,
                )
            )
            return p + V(
                (
                    s * 0.007 * cos(j * 2.1 + 9 * t),
                    0.003 * cos(j + 16 * t),
                    0.005 * sin(9 * t + j),
                )
            )

        tube(sweep, lambda t: 0.012 * (1 - 0.533 * t), H, hair if j % 4 else ash, 26, 7)
        tube(lambda t: sweep(t) + 0.009 * F, 0.0019, H, ash if j % 3 else silver, 26, 4)
ring(head - 0.233 * Z, 0.086 * X, 0.083 * Y, 0.006, torso, gilt)
ring(head - 0.221 * Z, 0.089 * X, 0.084 * Y, 0.006, torso, red)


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
    lambda t, v: (jacket(t, v * tau), jt(t), uv(355 + 41 * sin(v * tau), 241 - 95 * t)),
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
            (0.237 + 0.217 * t**0.91 + d) * sin(a),
            -(0.192 + 0.164 * t**0.76 + d) * cos(a),
            1.196 - 0.982 * t + 0.022 * sin(7 * a) * t**4,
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
    width = [1, 0.853, 0.319][layer]
    length = [1, 0.954, 0.872][layer]

    def skirtpoint(t, v):
        q = v * width
        a = q * pi
        return (
            skirt(t * length, q)
            + 0.017 * layer * (sin(a) * X - cos(a) * Y)
            + t**2 * layer * 0.044 * (1 - cos(a)) * Z
        )

    def weight(t, v):
        return swt(t * length, v * width)

    def grain(t, v):
        return uv(346 + 91 * v, 398 + 203 * t)

    grid(
        45,
        108,
        lambda t, v: (
            skirtpoint(t, v * 2 - 1),
            weight(t, v * 2 - 1),
            grain(t, v * 2 - 1),
        ),
        [panel, panel, panel][layer],
        True,
    )
    for t in [1, 0.976, 0.929]:
        tube(
            lambda v: skirtpoint(t, 2 * v - 1),
            0.006 if t == 1 else 0.003,
            lambda v: weight(t, 2 * v - 1),
            charcoal if t == 1 else gilt,
            121,
        )
    stitch(
        lambda v: skirtpoint(0.953, 2 * v - 1),
        lambda v: weight(0.953, 2 * v - 1),
        flax,
        int(width * 179) + 13,
        0.00152,
    )
    if layer == 2:
        for s in sides:
            tube(lambda t: skirtpoint(t, s), 0.006, lambda t: weight(t, s), tar, 51)
            stitch(lambda t: skirtpoint(t, 0.982 * s), lambda t: weight(t, s), flax, 53)
        for j in range(7):
            v = j / 3 - 1
            tube(lambda t: skirtpoint(t, v), 0.003, lambda t: weight(t, v), tar, 51)
# Pearl armour with interlocking plates, keyhole neckline and the split belt.
for s in sides:
    oval(V((0.226 * s, 0.004, 1.648)), 0.109 * X, 0.136 * Y, 0.109 * Z, pearl, torso)
    for i in range(4):
        ring(
            V((0.226 * s, 0.004, 1.648)),
            0.109 * X,
            0.136 * cos(i * 0.41) * Y + 0.112 * sin(i * 0.41) * Z,
            0.005,
            torso,
            brass,
        )
    for j in range(4):

        def chain(t):
            return V(
                (
                    s * 0.22 * t,
                    -0.214 + 0.103 * t**2 - 0.043 * sin(t * pi),
                    1.495 + 0.191 * t - 0.069 * j * (1 - t) - 0.076 * sin(pi * t),
                )
            )

        tube(chain, 0.006, torso, gilt, 24)
        for i in range(11):
            bead(chain(i / 11), 0.009, torso, red if i % 3 == 1 else brass)
    tube(
        lambda t: jacket(0.31 + 0.055 * cos(t * pi), t * pi * s)
        + 0.018 * (sin(t * pi) * X * s - cos(t * pi) * Y),
        0.023,
        torso,
        tar,
        38,
    )
for j in range(7):
    a = tau * j / 7
    p = V((0, -0.241, 1.473))
    arc(
        [p, p + 0.067 * (X * cos(a) + Z * sin(a))],
        lambda t: 0.012 * (1 - t),
        torso,
        gilt,
    )
bead(p, 0.022, torso, honey)


def girdle(v):
    a = tau * v
    return V(
        (
            0.284 * sin(a),
            -0.247 * cos(a),
            1.186 + 0.036 * sin(2 * a) + 0.014 * cos(5 * a),
        )
    )


for j in [0, 1, 2]:
    tube(
        lambda t: girdle(t) - 0.023 * j * Z, 0.018, waist, brass if j != 1 else tar, 72
    )
for j in range(33):
    a = tau * j / 33
    ring(
        girdle(j / 33) + 0.019 * (X * sin(a) - Y * cos(a)) - 0.031 * Z,
        0.029 * Z,
        0.022 * (cos(a) * X + sin(a) * Y),
        0.004,
        waist,
        gilt,
        13,
    )
for s in sides:

    def drop(t):
        return (
            girdle(0.334 * t * s)
            + 0.038 * V((sin(t * 2.1) * s, -cos(t * 2.1), 0))
            - 0.141 * sin(t * pi) * Z
        )

    tube(drop, 0.006, waist, gilt, 38)
    for j in range(22):
        bead(drop(j / 22), 0.009, waist, brass)
# The left wing is intact. The other shows the round bare vaults
# between disconnected scallops of parchment.
for s in sides:
    w = group(f"Wing.{s}")

    def frame(t):
        return V(
            (
                s * (0.109 + 0.884 * t),
                0.151 + 0.263 * t + 0.067 * sin(t * pi),
                1.488 + 0.446 * t + 0.142 * sin(pi * t) - 0.182 * sin(t * tau),
            )
        )

    tube(
        frame, lambda t: 0.059 * (1 - t) ** 0.71, w, red if s > 0 else charcoal, 42, 12
    )
    for j in range(18):
        v = j / 17
        length = (
            (0.319 + 1.014 * v**1.42)
            if s < 0
            else 0.411 + 0.191 * sin(v * pi) + 0.114 * cos(v * 31)
        )

        def shaft(t):
            return frame(v) + V(
                (
                    s * (0.231 * t + 0.149 * sin(t * pi * 0.83) - 0.283 * v * t * t),
                    0.034 * sin(9 * v + 4 * t),
                    -length * t,
                )
            )

        tube(
            shaft, lambda t: 0.027 * (1 - t) ** 0.72, w, linen if s < 0 else red, 17, 6
        )
        for i in range(3):
            if s > 0 and v < 0.682 and i < 2:
                continue

            def vane(t, u):
                q = t * [1, 0.593, 0.321][i]
                return shaft(q) + V(
                    (
                        s * 0.068 * (2 * u - 1) * sin(t * pi) ** 0.51,
                        0.032 * i + 0.024 * sin(u * pi) * sin(t * pi),
                        0.049 * (2 * u - 1) * sin(t * pi),
                    )
                )

            grid(
                17,
                6,
                lambda t, u: (
                    vane(t, u),
                    w,
                    uv((94 if s < 0 else 515) + 27 * u, 114 + 121 * t),
                ),
                panel,
                True,
            )
            tube(
                lambda t: vane(t, 0.5),
                lambda t: 0.0043 * (1 - t),
                w,
                brass if j % 4 == 1 else linen,
                14,
                5,
            )
        if s == 1 and j % 2 == 1 and v < 0.682:
            ring(shaft(0.431), 0.061 * X, 0.103 * Z, 0.007, w, red)
        if j % 4 == 1:
            tube(lambda t: shaft(0.759 * t) + 0.026 * F, 0.004, w, gilt, 16)
            for k in range(7):
                bead(shaft(0.114 * k) + 0.026 * F, 0.009, w, brass)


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
        lambda u, v: uv(339 + 11 * sin(tau * v), 484 + 94 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(339 + 19 * sin(tau * v), 621 - u * 63)),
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
            (281 - 44 * u if u < 0.554 else 228 - 27 * u) + 10 * sin(tau * v),
            (206 + 123 * u if u < 0.554 else 244 + 102 * u),
        ),
    )
    textile(a, 0.089 * X, 0.099 * Y, 0.097 * Z, group(upper), (297, 164))
    drape = group(f"Drape.{s}")

    def fall(t, v):
        a = tau * v
        return k + V(
            (
                s * (0.018 * t + (0.083 - 0.042 * t) * sin(a) + 0.019 * sin(5 * a + t)),
                (0.068 + 0.071 * t) * cos(a) + 0.021 * sin(9 * a - 6 * t),
                -0.692 * t
                + 0.021 * cos(a)
                + t**3 * (0.033 * cos(5 * a) + 0.107 * cos(2 * a)),
            )
        )

    grid(
        29,
        51,
        lambda t, v: (fall(t, v), drape, uv(202 + 15 * v, 272 + 140 * t)),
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


# Four lobes, pearls around a lamp and an open stair-step bit.
def latch(c, axis, across, length, w, enamel):
    side = across.normalized()
    d = axis.normalized()
    flat = side.cross(d).normalized()

    def p(x, z):
        return c + length * (x * side + z * d)

    band = 0.027 * length
    arc([p(0, 0.092), p(0, 1)], band, w, brass, 6, 11)
    for z in [0.136, 0.173, 0.237, 0.69, 0.731, 0.941, 0.98]:
        ring(
            p(0, z),
            0.035 * length * side,
            0.035 * length * flat,
            0.012 * length,
            w,
            gilt,
            13,
            5,
        )
    for i in range(4):
        a = pi * i * 0.5
        mid = p(0.104 * cos(a), 0.104 * sin(a))
        ring(
            mid, 0.092 * length * side, 0.092 * length * d, 0.012 * length, w, gilt, 23
        )
        bead(mid, 0.022 * length, w, brass)
    ring(c, 0.058 * length * side, 0.058 * length * d, 0.017 * length, w, gilt, 19)
    oval(c, 0.056 * length * side, 0.056 * length * d, 0.046 * length * flat, enamel, w)
    arc(
        [
            p(0.024, 0.775),
            p(0.141, 0.775),
            p(0.141, 0.805),
            p(0.087, 0.805),
            p(0.087, 0.868),
            p(0.137, 0.868),
            p(0.137, 0.912),
            p(0.019, 0.912),
        ],
        0.019 * length,
        w,
        gilt,
        14,
    )
    arc([p(0.015, 0.844), p(0.054, 0.844)], 0.021 * length, w, brass)
    arc([p(0.052, 0.779), p(0.052, 0.916)], 0.019 * length, w, brass)


master = group("Master")
latch(rail + 0.231 * Z, -Z, X, 0.611, master, pearl)
handle = group("Ring")
ring(bail - 0.085 * Z, 0.091 * X, 0.085 * Z, 0.011, handle, gilt, 42, 8)
stack = group("Keys")
for j in range(5):
    a = 0.344 * (j - 2)
    c = bail - 0.085 * Z + 0.091 * sin(a) * X - 0.085 * cos(a) * Z
    d = sin(0.51 * a) * X - cos(0.51 * a) * Z
    ring(c, 0.028 * Y, 0.047 * d, 0.006, handle, brass)
    latch(
        c + 0.062 * d + 0.022 * Y * (j % 2),
        d,
        cos(0.51 * a) * X + sin(0.51 * a) * Z + 0.216 * Y * (j % 2),
        [0.227, 0.268, 0.316, 0.243, 0.211][j],
        stack,
        pearl,
    )
for j in range(3):
    a = V((-0.06 + 0.057 * j, -0.273, 1.115 - 0.044 * j))
    arc([girdle((j - 1) * 0.037), a], 0.005, waist, gilt)
    latch(
        a,
        -Z + F * 0.192 + X * (j - 1) * 0.204,
        X,
        [0.243, 0.196, 0.238][j],
        waist,
        honey,
    )
mesh.finish("The final lock")
counts = dict(Idle=124, Move=44, Attack=88, Hit=28, Victory=108, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    wind = cue(2, 15, 23, 38)
    lift = cue(13, 28, 48, 62)
    strike = cue(22, 38, 42, 61)
    ripple = cue(33, 48, 57, 82)
    hit = beat("Hit", 0, 0.131, 0.249, 0.666)
    gasp = beat("Hit", 0.188, 0.398, 0.487, 0.868)
    celebrate = beat("Victory", 0.093, 0.344, 0.782, 0.957)
    raiseup = beat("Victory", 0.251, 0.461, 0.612, 0.798)
    nod = beat("Victory", 0.487, 0.599, 0.661, 0.747)
    kneel = beat("Yield", 0.122, 0.735)
    bow = beat("Yield", 0.18, 0.892)
    breath = sin(p)
    glance = beat("Idle", 0.09, 0.294, 0.577, 0.92)
    offset = V(
        (
            0.013 * breath
            + 0.041 * step * sin(p)
            - 0.074 * wind
            + 0.054 * strike
            + 0.09 * hit,
            -0.008 * breath
            + 0.076 * wind
            - 0.201 * strike
            + 0.086 * hit
            - 0.044 * gasp
            - 0.051 * bow,
            -0.027
            - 0.009 * breath
            - 0.039 * step
            - 0.016 * step * cos(2 * p)
            - 0.068 * wind
            - 0.081 * strike
            - 0.071 * hit
            - 0.039 * gasp
            - 0.127 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.171 * cos(phase) * F + 0.094 * swing**2 * Z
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
        - 0.371 * wind
        + 0.454 * strike
        + 0.286 * hit
        + 0.161 * gasp
        + 0.107 * glance,
    ) @ Q(
        X,
        0.021 * breath
        + 0.08 * step
        - 0.104 * wind
        + 0.286 * strike
        - 0.157 * hit
        + 0.139 * gasp
        + 0.328 * kneel
        - 0.106 * celebrate,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.111
            + 0.09 * breath
            + 0.063 * step
            + 0.433 * wind
            - 0.471 * strike
            - 0.254 * hit
            - 0.188 * bow
            + 0.341 * celebrate
            - 0.288 * glance,
        )
        @ Q(
            X,
            -0.163
            + 0.051 * cos(p)
            + 0.206 * glance
            + 0.138 * wind
            - 0.081 * strike
            + 0.165 * ripple
            + 0.44 * bow
            - 0.178 * celebrate
            + 0.217 * nod,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Wing.{s}",
            Q(
                Y,
                -s
                * (
                    0.057
                    + 0.047 * breath
                    + 0.121 * step
                    + 0.341 * wind
                    + 0.25 * lift
                    - 0.139 * strike
                    + 0.169 * hit
                    + 0.429 * celebrate
                    - 0.134 * kneel
                ),
            )
            @ Q(
                Z,
                s
                * (
                    0.091 * breath
                    + 0.623 * wind
                    - 0.471 * strike
                    + 0.247 * hit
                    + 0.396 * bow
                ),
            ),
        )
        key(
            f"Veil.{s}",
            Q(
                X,
                0.031 * cos(p + s)
                - 0.121 * step
                - 0.182 * strike
                - 0.127 * hit
                + 0.087 * bow,
            )
            @ Q(Y, -s * (0.029 + 0.019 * breath + 0.093 * wind + 0.161 * hit)),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    0.094
                    - 0.027 * breath
                    - 0.212 * wind
                    + 0.086 * lift
                    + 0.273 * strike
                    + 0.104 * ripple
                    - 0.177 * hit
                    - 0.058 * celebrate
                    + 0.119 * raiseup,
                    -0.338
                    - 0.039 * step * cos(p)
                    + 0.087 * wind
                    - 0.281 * strike
                    - 0.142 * ripple
                    - 0.082 * celebrate
                    - 0.068 * bow,
                    0.514
                    + 0.028 * breath
                    + 0.076 * glance
                    - 0.048 * step
                    + 0.161 * wind
                    - 0.054 * lift
                    + 0.069 * strike
                    - 0.112 * ripple
                    - 0.191 * hit
                    + 0.381 * celebrate
                    + 0.074 * raiseup
                    - 0.472 * bow,
                )
            )
            rotation = (
                Q(
                    Y,
                    0.028 * breath
                    - 0.206 * wind
                    - 0.678 * ripple
                    - 0.244 * hit
                    + 0.256 * bow,
                )
                @ Q(
                    X,
                    0.033 * breath
                    + 0.276 * glance
                    + 0.379 * wind
                    - 1.641 * strike
                    - 0.323 * ripple
                    + 0.086 * hit
                    - 0.374 * bow,
                )
                @ Q(Z, -0.125 * breath + 1.214 * ripple - 0.29 * step)
            )
        else:
            move = V(
                (
                    0.098
                    - 0.018 * breath
                    + 0.031 * glance
                    + 0.194 * wind
                    + 0.122 * lift
                    + 0.123 * strike
                    - 0.068 * ripple
                    + 0.033 * hit
                    + 0.268 * celebrate
                    - 0.081 * bow,
                    -0.023
                    + 0.099 * step * cos(p)
                    - 0.054 * wind
                    + 0.087 * strike
                    - 0.109 * ripple
                    - 0.092 * celebrate
                    - 0.197 * bow,
                    -0.018
                    + 0.017 * breath
                    + 0.035 * glance
                    + 0.054 * step
                    + 0.161 * wind
                    + 0.171 * lift
                    - 0.218 * strike
                    + 0.057 * ripple
                    + 0.173 * hit
                    + 0.318 * celebrate
                    + 0.157 * raiseup
                    - 0.113 * bow,
                )
            )
            rotation = (
                Q(Z, 0.051 * breath - 0.218 * wind + 0.398 * strike + 0.419 * ripple)
                @ Q(
                    X,
                    0.047 * breath
                    + 0.099 * wind
                    - 0.141 * strike
                    + 0.16 * hit
                    + 0.107 * bow,
                )
                @ Q(Y, 0.026 * glance - 0.135 * lift + 0.187 * ripple)
            )
        delta = h + move - start
        target = (
            h
            + move
            - delta.normalized()
            * max(0, delta.length - (a - k).length - (h - k).length + 0.002)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, X * s * 0.649 + Y * 0.322 - Z * 0.693
        )
        key(
            f"Drape.{s}",
            Q(
                X,
                -0.097
                + 0.018 * breath
                - 0.186 * step
                - 0.29 * strike
                + 0.135 * wind
                - 0.272 * hit,
            )
            @ Q(Y, s * (-0.063 + 0.027 * cos(p) - 0.177 * lift)),
            start + top @ (k - a) - k,
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key("Master")
    key("Ring")
    key(
        "Keys",
        Q(
            X,
            0.061 * sin(p * 2)
            + 0.267 * step * sin(p + 0.52)
            + 0.318 * wind
            - 0.394 * strike
            + 0.213 * ripple
            + 0.163 * hit
            - 0.121 * raiseup
            + 0.182 * bow,
        )
        @ Q(
            Y,
            -0.033 * breath
            - 0.044 * glance
            - 0.194 * wind
            + 0.139 * lift
            - 0.18 * strike
            + 0.211 * celebrate,
        ),
    )


bake(rig, tuple(counts.values()), pose)
