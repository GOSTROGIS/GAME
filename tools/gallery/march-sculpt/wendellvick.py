"""Wendell Vick • Inspector of seals. Blender 4.3 -- model.glb."""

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
    "Wendell Vick", bpy.data.armatures.new("Marriage date")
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
rng = random.Random(523759)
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
    hip = V((s * 0.129, 0, 1.05))
    knee = V((s * 0.161, -0.079, 0.578))
    ankle = V((s * 0.179, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.247, 0, 1.647))
    elbow = V((s * 0.466, -0.031, 1.372))
    wrist = V((-0.474, -0.387, 1.691)) if s < 0 else V((0.329, -0.36, 1.428))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
joint("Lip", head + 0.129 * F - 0.104 * Z, head + 0.129 * F - 0.126 * Z, "Head")
bag = V((-0.344, -0.184, 1.12))
joint("Post", bag, bag - 0.267 * Z, "Root")
seal = V((0.136, -0.313, 1.107))
joint("Stamp", seal, seal - 0.134 * Z, "Root")
cards = arms[1][2] + 0.071 * F + 0.061 * Z
joint("Letters", cards, cards + 0.226 * Z, "Hand.1")
for j, x in enumerate([-0.29, 0.29, -0.18, 0.18, -0.08, 0.08]):
    joint(f"Leaf.{j}", cards, cards + 0.19 * Z, "Letters")
    p = V((x, -2.041, 0.043))
    joint(f"Mark.{j}", p, p + 0.212 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/fen_post/wendell_vick.png"
)
panel = mesh.front = paint(
    "Rushlight brocade", painting if painting.is_file() else Path("wendell_vick.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Peach", (0.334, 0.177, 0.107), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sable", (0.032, 0.014, 0.007), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.194, 0.161, 0.126), rough=0.784)
pearl = finish("Opal", (0.803, 0.729, 0.596), 0.121, 0.129)
brass = finish("Cast brass", (0.388, 0.201, 0.071), 0.774, 0.327)
tar = finish("Oiled leather", (0.067, 0.029, 0.013), 0.051, 0.551)
gilt = finish("Filed edges", (0.636, 0.386, 0.164), 0.689, 0.394)
charcoal = finish("Blackened brass", (0.073, 0.046, 0.026), 0.781, 0.359)
iron = finish("White steel", (0.512, 0.531, 0.581), 0.89, 0.231)
chalk = finish("Chalk", (0.692, 0.557, 0.443), 0.028, 0.686)
cedar = finish("Cedar cut", (0.351, 0.138, 0.033), 0.037, 0.648)
reed = finish("Split rush", (0.142, 0.078, 0.031), 0.017, 0.837)
scour = finish("Cedar stain", (0.436, 0.332, 0.203), rough=0.711)
blush = finish("Soft crease", (0.113, 0.034, 0.021), rough=0.914)
nail = finish("Shell", (0.349, 0.171, 0.113), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (0.991, 0.141, 0.016), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Mulberry", (0.077, 0.011, 0.019), rough=0.896)
wine = finish("Wine ribbon", (0.155, 0.023, 0.042), rough=0.638)
warm = finish("Vesper", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Matins", (0.151, 0.607, 1), 0.017, 0.501, 2.281)
midnight = finish("Midnight", (0.011, 0.013, 0.032), rough=0.831)
bronze = finish("Eyeglass", (0.287, 0.136, 0.037), 0.801, 0.337)
red = finish("Hot wax", (0.477, 0.023, 0.009), 0.116, 0.283)
blood = finish("Coagulated", (0.203, 0.009, 0.003), 0.019, 0.513)
envelope = finish("Oat paper", (0.57, 0.381, 0.217), rough=0.863)
paper = finish("Cream", (0.67, 0.519, 0.318), rough=0.937)
flash = finish("Fire seal", (0.979, 0.092, 0.017), 0.029, 0.48, 1.691)
letter = finish("Writing", (0.983, 0.594, 0.183), 0.026, 0.51, 1.213)


def uv(x, y):
    return (x / 1024, 1 - y / 1536)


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
mm = 0.000619


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -71, 0.1),
    (-269, 61, -67, 87),
    (-251, 98, -63, 127),
    (-219, 131, -54, 149),
    (-172, 156, -38, 164),
    (-118, 171, -14, 192),
    (-79, 179, -6, 216),
    (-41, 181, 3, 217),
    (0, 178, 9, 217),
    (57, 178, 13, 215),
    (113, 171, 19, 211),
    (166, 161, 24, 189),
    (212, 131, 28, 159),
    (264, 74, 32, 91),
    (283, 1, 39, 1),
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
    s = 1 if x > 0 else -1
    x = abs(x)
    f = -31 * g(x - 134, z + 91, 61, 84) - 13 * g(x - 114, z + 47, 37, 29)
    f += 21 * g(x - 79, z + 3, 42, 28) - 23 * g(x - 69, z - 47, 51, 37)
    f -= (
        21 * g(x, z - 9, 26, 54) + 37 * g(x, z + 47, 27, 44) + 47 * g(x, z + 71, 37, 31)
    )
    f -= 31 * g(x - 39, z + 78, 21, 23) + 11 * g(x, z + 98, 17, 12)
    f += 19 * g(x - 33, z + 93, 11, 8) + 9 * g(x - 57, z + 81, 7, 16)
    f += 12 * g(x - 62 + (z + 101) * 0.43, z + 132, 9, 51)
    f -= 18 * g(x, z + 157, 67, 39) + 6 * g(x - 17, z + 121, 8, 19)
    f += 12 * g(x, z + 196, 48, 11) - 29 * g(x, z + 226, 49, 31)
    f += 9 * g(x - 81, z + 37 + 0.004 * (x - 85) ** 2, 41, 7)
    f += 6 * sin(0.29 * z - 0.0011 * x * x) * g(x, z - 116, 81, 41)
    f -= 28 * g(x - 28, z - 64, 22, 31)
    f += 17 * g(x - 16 - 0.113 * z, z - 56, 8, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


import numpy as np

W, D = 416, 264
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(4626).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.157 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.599, 0.416, 0.304]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(12):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Wendell • Rushlight", width=W, height=D)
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


grid(121, 143, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.073 * X, 0.084 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (38 + 83 * u),
            -3 - 3 * u + f * (-18 + 37 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Walnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Wendell iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.497) * 37 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 9.31
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 15 < r < 17
                    else (
                        (0.224 + tint, 0.117 + tint, 0.046 + tint)
                        if r <= 15
                        else (0.621, 0.544, 0.473)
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
    tube(
        lambda t: facepos(s * (14 + 26 * t), -101 + 5 * t + 7 * sin(pi * t), 3),
        lambda t: 0.0027 * sin(pi * t) ** 0.67,
        H,
        fold,
        19,
        7,
    )
    tube(
        lambda t: facepos(s * (39 + 18 * sin(t * pi)), -75 - 29 * t, 1),
        lambda t: 0.00142 * sin(pi * t) ** 0.59,
        H,
        blush,
        16,
        5,
    )
    for j in range(3):
        tube(
            lambda t: facepos(s * (108 + 49 * t), -3 + (j - 2) * (2 + 8 * t), 1.9),
            lambda t: 0.00067 * sin(t * pi),
            H,
            fold,
            12,
            5,
        )
    tube(
        lambda t: facepos(s * (53 + 49 * t), -84 - 56 * t, 2.9),
        lambda t: 0.00094 * sin(pi * t),
        H,
        fold,
        19,
        5,
    )
    for j in range(2):
        tube(
            lambda t: facepos(s * (1 + 93 * t), 79 + j * 19 + 9 * cos(t * 5), 1.1),
            lambda t: 0.00041 * sin(t * pi),
            H,
            blush,
            19,
            5,
        )

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0017 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00124 if k else 0.00031,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 69 + 6 * sin(i * pi / 23) + s * 5 - 2.012 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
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
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 31, -98, 4.1), 0.006 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 183, 5, -67)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 138 * (u - 0.5)
    z = (
        -149
        - 22 * (2 * u - 1) ** 2
        + 6 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((10 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((23 if k else -34) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (8.1 + 5.9 * sin(pi * v) - 8.4 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**3.2))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.384, 0.201, 0.166]) + grad * np.array(
    [-0.117, -0.187, -0.127]
)
gradient.pixels.foreach_set(rgba.ravel())
gradient.pack()
liptex.image = gradient
t.links.new(liptex.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
for k in [0, 1]:
    grid(
        42,
        12,
        lambda u, v: (
            mouth(u, v, k),
            H if k else mix("Head", "Lip", sin(pi * u) * (1 - v * v)),
            (u, v),
        ),
        lip,
    )
grid(
    36,
    4,
    lambda u, v: (
        mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0025 * F,
        mix("Head", "Lip", sin(pi * u) * (1 - v)),
        (u, v),
    ),
    fold,
)
for s in sides:
    tube(
        lambda t: facepos(s * (51 + 48 * t), -17 - 5 * sin(t * pi), 3),
        lambda t: 0.00078 * sin(pi * t),
        H,
        glass,
        14,
        5,
    )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (15 + 83 * t), 94 + 19 * j + 4 * sin(7 * t) - 11 * t * t, 1.3
            ),
            lambda t: 0.00074 * sin(pi * t),
            H,
            blush,
            21,
            5,
        )
    for j in range(8):
        tube(
            lambda t: facepos(
                s * (21 + 107 * t), 76 - 49 * t + 6 * sin(t * pi) + 1.6 * j, 3
            ),
            lambda t: 0.0017 * sin(pi * t) ** 0.64,
            H,
            hair,
            23,
            6,
        )
    c = head + 0.173 * F - 0.034 * Z + 0.047 * s * X
    ring(c, 0.025 * X, 0.023 * Z, 0.00177, H, bronze, 36, 6)
    arc(
        [
            c + 0.025 * s * X,
            c + 0.042 * s * X + 0.011 * Z,
            head + 0.117 * s * X + 0.045 * F - 0.011 * Z,
            head + 0.129 * s * X + 0.017 * Y - 0.017 * Z,
        ],
        0.00189,
        H,
        bronze,
        23,
    )
    bead(c + 0.029 * s * X, 0.0031, H, gilt)
    oval(
        head + 0.114 * s * X + 0.019 * Y + 0.008 * Z,
        0.042 * X,
        0.093 * Y,
        0.047 * Z,
        hair,
        H,
        23,
        14,
    )
    for j in range(42):
        x = rand(0.103, 0.119)
        y = rand(-0.041, 0.084)

        def wave(t):
            return (
                head
                + s * X * (x - 0.076 * (1 - t) ** 4 + 0.037 * sin(t * pi))
                + (y + 0.021 * cos(6 * t)) * Y
                + (0.14 - 0.174 * t + 0.013 * sin(7 * t + j)) * Z
            )

        tube(
            wave,
            lambda t: (0.006 if j % 3 else 0.002) * sin(pi * t) ** 0.42,
            H,
            hair if j % 7 else fold,
            23,
            5,
        )
    for j in range(11):
        p = head + V((s * rand(0.016, 0.094), -0.039, 0.159))
        q = head + V((s * rand(0.109, 0.129), -0.027, rand(-0.024, 0.05)))
        tube(
            lambda t: p.lerp(q, t)
            + 0.013 * sin(7 * t + j) * Y
            + 0.021 * sin(pi * t) * Z,
            lambda t: 0.0012 * sin(pi * t),
            H,
            hair,
            15,
            5,
        )
arc(
    [
        head
        + 0.173 * F
        - 0.033 * Z
        + s * 0.023 * X
        + 0.017 * Z * (1 - s * s)
        + 0.019 * (1 - s * s) * F
        for s in [-1, -0.5, 0, 0.5, 1]
    ],
    0.0022,
    H,
    bronze,
    19,
)
oval(head + 0.095 * Y + 0.039 * Z, 0.122 * X, 0.066 * Y, 0.131 * Z, hair, H, 28, 19)


def doublet(t, v, r=0):
    a = tau * v
    x, y, z = profile(
        [
            (0.373, 0.318, 0.817),
            (0.361, 0.312, 0.937),
            (0.322, 0.294, 1.119),
            (0.359, 0.307, 1.281),
            (0.322, 0.263, 1.483),
            (0.304, 0.217, 1.627),
            (0.137, 0.149, 1.74),
        ],
        t,
    )
    k = 0.008 * sin(21 * a + 9 * t) + 0.004 * cos(24 * t + 3 * a) + r
    return V(
        (
            (x + k) * sin(a),
            -(y + k) * cos(a),
            z + 0.014 * sin(6 * a) * (1 - t) - 0.044 * max(0, cos(a)) * t,
        )
    )


def dw(t):
    return mix("Root", "Chest", ease((t - 0.317) / 0.274))


grid(
    39, 71, lambda t, v: (doublet(t, v), dw(t), uv(383 + 93 * v, 516 - 204 * t)), panel
)
tube(lambda v: doublet(0, v), 0.008, waist, midnight, 66, 5)
for i in range(7):
    p = doublet(0.407 + i * 0.076, 0.037, 0.013)
    oval(p, 0.021 * X, 0.011 * Y, 0.02 * Z, bronze, dw(0.407 + i * 0.076), 14, 9)
    ring(
        p + 0.009 * F, 0.014 * X, 0.014 * Z, 0.0025, dw(0.407 + i * 0.076), brass, 14, 5
    )
for j in range(3):
    tube(lambda v: doublet(0.294 + j * 0.021, v, 0.022), 0.018, waist, tar, 61, 7)


def buckle(c, w, d, metal):
    pts = [
        c + d * (i * X + j * 0.803 * Z)
        for i, j in [(-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]
    ]
    for a, b in zip(pts, pts[1:]):
        arc([a, b], 0.006, w, metal)
    arc([c - d * X, c + 0.007 * F], 0.003, w, metal)


buckle(doublet(0.309, 0.041, 0.047), waist, 0.032, brass)


def collar(t, v):
    a = tau * v
    return doublet(1, v).lerp(head - 0.117 * Z + 0.072 * (sin(a) * X + cos(a) * F), t)


grid(8, 49, lambda t, v: (collar(t, v), torso, (t, v)), linen)
for s in sides:

    def fall(t, v):
        a = pi * t + 0.193 * (1 - v)
        return doublet(1, s * a / tau, 0.009) + v * (
            (0.101 - 0.091 * cos(a)) * Z + 0.061 * (sin(a) * s * X + cos(a) * F)
        )

    grid(
        23, 11, lambda t, v: (fall(t, v), torso, uv(427 + 34 * t, 489 - 103 * v)), panel
    )
    tube(lambda t: fall(t, 1), 0.009, torso, linen, 29, 6)
    tube(lambda t: fall(t, 0.867), 0.003, torso, brass, 23, 5)


# A curved messenger strap follows the belly and returns over the shoulder.
def strap(t):
    a = 0.176 * (t - 0.569)
    return doublet(0.269 + 0.713 * t, a, 0.044)


grid(
    31,
    7,
    lambda t, v: (
        strap(t) + 0.064 * (v - 0.5) * X,
        dw(0.269 + 0.713 * t),
        uv(476 + 21 * v, 571 - 66 * t),
    ),
    panel,
)
for s in sides:
    tube(
        lambda t: strap(t) + s * 0.029 * X,
        0.004,
        lambda t: dw(0.269 + 0.713 * t),
        tar,
        32,
        6,
    )
buckle(strap(0.437) + 0.01 * F, torso, 0.029, brass)
arc(
    [
        strap(1),
        V((0.163, -0.082, 1.752)),
        V((0.186, 0.121, 1.714)),
        V((0.163, 0.242, 1.568)),
        V((-0.227, 0.284, 1.176)),
        bag,
    ],
    0.026,
    torso,
    tar,
    33,
    8,
)
arc([strap(0), bag + 0.067 * F], 0.031, waist, tar)
w = group("Post")
c = bag - 0.131 * Z - 0.013 * X + 0.033 * F


def satchel(t, v):
    a = tau * v

    def shape(x):
        return (1 if x > 0 else -1) * abs(x) ** 0.446

    r = 0.917 + 0.077 * sin(pi * t)
    return (
        c
        + r * (shape(cos(a)) * 0.184 * X + shape(sin(a)) * 0.112 * Y)
        + (0.311 * t - 0.144) * Z
    )


grid(15, 34, lambda t, v: (satchel(t, v), w, uv(216 + 102 * v, 918 - 166 * t)), panel)
for t in [0, 1]:
    grid(
        4,
        34,
        lambda u, v: (satchel(t, v).lerp(c + (0.311 * t - 0.144) * Z, u), w, (u, v)),
        tar,
    )
    tube(lambda v: satchel(t, v), 0.009, w, tar, 39, 5)
for j in range(13):
    p = c + 0.1 * Z + rand(-0.027, 0.097) * X
    q = p + 0.142 * Z + rand(-0.019, 0.019) * X + rand(-0.017, 0.017) * Y
    arc([p, q], 0.0061, w, gilt)
    arc([q, q + rand(0.009, 0.027) * Z], 0.0021, w, linen)


def flap(t, v):
    return (
        c
        + (v - 0.5) * 0.344 * X
        + (0.076 + 0.054 * sin(t * pi / 2)) * F
        + (0.181 - 0.149 * t + 0.021 * cos(tau * v)) * Z
    )


grid(17, 17, lambda t, v: (flap(t, v), w, uv(171 + 114 * v, 716 + 103 * t)), panel)
tube(lambda v: flap(1, v), 0.006, w, tar, 23, 6)
m = flap(0.903, 0.5) + 0.011 * F
buckle(m, w, 0.036, gilt)
arc([m - 0.036 * X + 0.028 * Z, m, m + 0.036 * X + 0.028 * Z], 0.004, w, gilt)
w = group("Stamp")
arc([seal, seal - 0.19 * Z], 0.016, w, tar)
ring(seal, 0.025 * X, 0.029 * Z, 0.006, w, brass)
oval(seal - 0.097 * Z, 0.037 * X, 0.037 * Y, 0.052 * Z, cedar, w, 19, 11)
oval(seal - 0.18 * Z, 0.052 * X, 0.052 * Y, 0.023 * Z, brass, w, 19, 8)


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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        skin if upper.startswith("Arm.") else panel,
    )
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
        [0.119, 0.113, 0.111, 0.108, 0.097, 0.091, 0.081, 0.071, 0.058],
        lambda u, v: uv(329 + 23 * sin(tau * v), 1114 + 171 * u),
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
                0.087 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(314 + 21 * sin(tau * v), 1439 - u * 66)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (312, 1381))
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
        [0.094, 0.097, 0.101, 0.087, 0.079, 0.069, 0.059, 0.046, 0.039],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (493, 407))

    # The gathered slashes open on a second fabric around the knee.
    def trunks(t, v):
        u = 0.079 + t * 0.451
        d = leg(u, v) - path(list(legs[s]), u)
        return leg(u, v) + d.normalized() * (
            0.021 + 0.059 * sin(pi * t) + 0.008 * sin(tau * v * 9)
        )

    for j in range(24):
        grid(
            11,
            5,
            lambda t, v: (
                trunks(t, (v + j) / 24),
                lw(0.079 + t * 0.451),
                uv(337 + 26 * v, 921 + 111 * t),
            ),
            panel if j % 3 else charcoal,
        )
    tube(lambda v: leg(0.514, v), 0.023, lw(0.514), midnight, 34, 8)
    buckle(legs[s][2] + 0.14 * F - 0.007 * Z, shoe, 0.027, brass)

    def slashes(t, v):
        u = 0.014 + 0.947 * t
        d = (sleeve(u, v) - path([a, k, h], u)).normalized()
        return sleeve(u, v) + d * (
            0.013
            + 0.081 * sin(t * pi) ** 0.86
            + 0.015 * sin(tau * 9 * v + 3 * t) * sin(pi * t)
        )

    for j in range(18):
        grid(
            24,
            7,
            lambda t, v: (
                slashes(t, (v + j) / 18),
                sw(0.014 + 0.947 * t),
                uv((216 if j % 2 else 386) + 36 * v, (491 if j % 2 else 361) + 65 * t),
            ),
            panel,
        )
    for t in [0.395, 0.801, 0.866, 0.917]:
        tube(
            lambda v: slashes(t, v),
            0.008,
            sw(0.014 + 0.947 * t),
            midnight if t < 0.85 else linen,
            41,
            6,
        )
    w = group(f"Hand.{s}")
    oval(h + 0.041 * F + 0.019 * Z, 0.043 * X, 0.044 * Y, 0.062 * Z, skin, w, 18, 14)
    if s < 0:
        for j in range(4):
            p = h + 0.041 * F + (0.027 + 0.027 * j) * Z
            q = p + 0.077 * X + 0.036 * F + 0.016 * (j - 1) * Z
            pts = [
                p - 0.021 * X,
                p + 0.009 * X + 0.026 * F + 0.034 * Z,
                p + 0.047 * X + 0.039 * F + 0.024 * Z,
                q,
            ]
            arc(pts, lambda t: 0.013 - 0.004 * t, w, skin, 19, 8)
            oval(q + 0.008 * F, 0.011 * X, 0.002 * Y, 0.0069 * Z, red, w, 10, 6)
            bead(q + 0.005 * X, 0.008, w, blood)
        q = h + 0.091 * X + 0.067 * F + 0.001 * Z
        arc(
            [h + 0.016 * X, q - 0.039 * X - 0.014 * Z, q],
            lambda t: 0.018 - 0.006 * t,
            w,
            skin,
            13,
            8,
        )
        oval(q + 0.011 * F, 0.009 * X, 0.002 * Y, 0.007 * Z, red, w, 11, 5)
    else:
        for j in range(4):
            p = cards + (0.033 - 0.024 * j) * Z
            q = p - 0.03 * X + 0.041 * F
            arc(
                [
                    p + 0.041 * X + 0.031 * Y,
                    p + 0.064 * X + 0.031 * F,
                    p + 0.027 * X + 0.061 * F,
                    q,
                ],
                lambda t: 0.013 - 0.003 * t,
                w,
                skin,
                18,
                8,
            )
            oval(q + 0.01 * F, 0.008 * X, 0.002 * Y, 0.007 * Z, nail, w)
        arc(
            [
                h - 0.023 * X,
                cards - 0.046 * X + 0.037 * Y,
                cards - 0.051 * X + 0.066 * Z,
            ],
            0.016,
            w,
            skin,
        )

# An independent hinge and a receiving impression for every letter.
for j, x in enumerate([-0.29, 0.29, -0.18, 0.18, -0.08, 0.08]):
    w = group(f"Leaf.{j}")
    angle = (j - 2.5) * 0.236
    u = sin(angle) * X + cos(angle) * Z
    v = cos(angle) * X - sin(angle) * Z
    c = cards + 0.119 * u + 0.007 * (j - 2) * F
    grid(
        7,
        5,
        lambda t, a: (c + (t - 0.5) * 0.296 * u + (a - 0.5) * 0.107 * v, w, (t, a)),
        paper if j % 2 else envelope,
    )
    for s in sides:
        p = c + 0.148 * u + s * 0.053 * v
        arc([p, c + 0.043 * u], 0.0021, w, gilt, 3, 4)
        arc([p, p - 0.295 * u], 0.0023, w, linen, 3, 4)
    p = c + 0.051 * u + 0.004 * F
    oval(p, 0.024 * X, 0.005 * Y, 0.024 * Z, blood, w, 19, 9)
    ring(p + 0.005 * F, 0.017 * X, 0.017 * Z, 0.003, w, red, 18, 5)
    arc([p + 0.009 * F - 0.01 * u, p + 0.009 * F + 0.01 * u], 0.0027, w, red, 4, 4)
    w = group(f"Mark.{j}")
    p = V((x, -2.041, 0.043))
    for r in [0.19, 0.237, 0.493]:
        ring(p, r * X, r * Y, 0.006, w, flash if r < 0.4 else letter, 37, 6)
    for k in range(8):
        a = tau * k / 8
        d = cos(a) * X + sin(a) * Y
        arc(
            [p + 0.186 * d, p + 0.453 * d + 0.173 * Z, p + 0.399 * d + 0.238 * Z],
            lambda t: 0.011 * (1 - t),
            w,
            flash,
            9,
            5,
        )
        for i in range(2):
            a0 = rand(0.143, 0.381)
            c = p + a0 * d + rand(0.081, 0.509) * Z
            grid(
                2,
                3,
                lambda t, h: (
                    c + 0.061 * (t - 0.5) * Z + 0.039 * (h - 0.5) * d.cross(Z),
                    w,
                    (t, h),
                ),
                letter,
            )
    # Wax impression in the shape of a folded envelope.
    corners = [
        p + 0.144 * i * X + 0.094 * k * Y
        for i, k in [(-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]
    ]
    for a, b in zip(corners, corners[1:]):
        arc([a, b], 0.007, w, letter)
    arc([corners[1], p - 0.04 * Y, corners[2]], 0.006, w, flash)

mesh.finish("Marriage date")
counts = dict(Idle=128, Move=53, Attack=105, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 105, b / 105, c / 105, d / 105)

    walk = float(name == "Move")
    trace = beat("Idle", 0.041, 0.183, 0.317, 0.592)
    press = beat("Idle", 0.386, 0.647, 0.723, 0.947)
    listen = cue(1, 9, 14, 22)
    rise = cue(9, 19, 23, 32)
    draw = cue(21, 31, 66, 79)
    close = cue(57, 66, 69, 81)
    stagger = cue(68, 78, 84, 101)
    knock = beat("Hit", 0.009, 0.13, 0.224, 0.606)
    catch = beat("Hit", 0.172, 0.361, 0.497, 0.931)
    recognise = beat("Victory", 0.047, 0.239, 0.707, 0.969)
    lift = beat("Victory", 0.294, 0.498, 0.65, 0.847)
    grieve = beat("Yield", 0.068, 0.529)
    fall = beat("Yield", 0.281, 0.918)
    rhythm = sum(
        (1 if j % 2 else -1) * cue(26 + 7 * j, 31 + 7 * j, 32 + 7 * j, 36 + 7 * j)
        for j in range(6)
    )
    stamp = abs(rhythm)
    shift = V(
        (
            0.023 * cos(p)
            + 0.047 * walk * cos(p)
            - 0.056 * trace
            + 0.081 * press
            + 0.099 * listen
            - 0.069 * rise
            + 0.107 * rhythm
            - 0.062 * close
            + 0.093 * knock
            - 0.041 * fall,
            0.012 * sin(p)
            - 0.028 * listen
            + 0.089 * rise
            - 0.132 * draw
            - 0.098 * stamp
            - 0.036 * close
            + 0.067 * stagger
            + 0.138 * knock
            - 0.081 * fall,
            -0.014
            + 0.009 * sin(p)
            - 0.026 * walk
            - 0.014 * walk * cos(2 * p)
            - 0.046 * listen
            - 0.039 * draw
            - 0.043 * stamp
            - 0.047 * close
            - 0.078 * knock
            - 0.037 * catch
            - 0.114 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.169 * cos(phase) * Y + 0.123 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.244 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.024
                    + 0.016 * sin(p)
                    + 0.107 * walk
                    + 0.111 * listen
                    + 0.097 * close
                    + 0.086 * knock
                    + 0.077 * grieve
                ),
            )
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw - 0.116 * grieve),
        )
    key(
        "Hem",
        Q(
            X,
            -0.039
            - 0.233 * walk
            - 0.061 * listen
            - 0.127 * close
            - 0.114 * knock
            - 0.206 * fall,
        ),
    )
    turn = Q(
        Z,
        0.043 * sin(p)
        + 0.157 * walk * cos(p)
        - 0.196 * trace
        + 0.241 * press
        + 0.189 * listen
        - 0.293 * rise
        - 0.289 * rhythm
        + 0.137 * close
        - 0.218 * stagger
        - 0.306 * knock
        + 0.169 * recognise
        - 0.317 * lift
        - 0.121 * grieve,
    ) @ Q(
        X,
        0.029 * cos(p)
        + 0.074 * walk
        + 0.034 * trace
        + 0.109 * listen
        - 0.147 * rise
        + 0.083 * draw
        + 0.151 * stamp
        + 0.096 * close
        - 0.213 * knock
        + 0.177 * catch
        - 0.117 * recognise
        + 0.147 * lift
        + 0.279 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.074 * sin(p)
            - 0.096 * walk
            - 0.493 * trace
            + 0.413 * press
            + 0.219 * listen
            - 0.281 * rise
            + 0.261 * rhythm
            + 0.297 * close
            - 0.212 * stagger
            + 0.253 * knock
            + 0.418 * recognise
            - 0.553 * lift
            - 0.233 * fall,
        )
        @ Q(
            X,
            -0.031
            + 0.049 * cos(p)
            + 0.127 * trace
            + 0.279 * press
            + 0.127 * listen
            - 0.073 * rise
            + 0.127 * draw
            - 0.096 * stamp
            - 0.161 * close
            + 0.149 * stagger
            + 0.231 * catch
            - 0.146 * recognise
            + 0.341 * lift
            + 0.291 * fall,
        )
        @ Q(
            Y,
            0.111
            + 0.048 * sin(p)
            - 0.23 * trace
            + 0.131 * press
            + 0.093 * listen
            - 0.213 * rise
            + 0.16 * rhythm
            - 0.141 * knock
            - 0.189 * recognise
            + 0.111 * fall,
        ),
    )
    # Tiny involuntary pulses in his lower lip quicken during the six impressions.
    key(
        "Lip",
        Q(X, 0.076 * sin(7 * p)),
        0.0018 * sin(13 * p) * Z - 0.0021 * stamp * Z + 0.0013 * cos(11 * p) * F,
    )
    key(
        "Post",
        Q(
            X,
            0.118
            + 0.171 * walk * cos(p)
            + 0.171 * trace
            + 0.111 * rise
            + 0.114 * stamp
            + 0.126 * knock
            + 0.11 * fall,
        )
        @ Q(Y, 0.111 + 0.127 * walk + 0.129 * draw + 0.137 * knock),
    )
    key(
        "Stamp",
        Q(Y, 0.116 * sin(2 * p) + 0.27 * walk + 0.206 * rhythm + 0.27 * knock)
        @ Q(X, 0.112 + 0.134 * cos(p) + 0.107 * walk + 0.113 * stamp + 0.346 * knock),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.027 * sin(p)
                    - 0.054 * walk
                    + 0.189 * trace
                    + 0.086 * press
                    + 0.211 * listen
                    - 0.106 * rise
                    + 0.319 * draw
                    + 0.086 * rhythm
                    + 0.124 * close
                    - 0.079 * knock
                    + 0.157 * recognise
                    + 0.143 * lift
                    - 0.076 * fall,
                    0.133 * walk * cos(p)
                    - 0.198 * trace
                    - 0.059 * press
                    - 0.117 * listen
                    + 0.149 * rise
                    - 0.236 * draw
                    - 0.144 * stamp
                    + 0.048 * close
                    - 0.063 * stagger
                    + 0.123 * knock
                    - 0.047 * recognise
                    - 0.159 * lift
                    + 0.036 * fall,
                    0.017 * cos(p)
                    - 0.317 * walk
                    + 0.039 * trace
                    - 0.109 * press
                    - 0.233 * listen
                    + 0.239 * rise
                    - 0.173 * draw
                    - 0.226 * stamp
                    - 0.091 * close
                    - 0.186 * stagger
                    - 0.113 * knock
                    + 0.154 * catch
                    + 0.157 * recognise
                    - 0.249 * lift
                    - 0.496 * grieve
                    - 0.146 * fall,
                )
            )
            rot = Q(
                Y,
                0.062 * sin(p)
                + 0.271 * trace
                - 0.416 * press
                + 0.327 * listen
                - 0.193 * rise
                + 0.257 * draw
                + 0.391 * rhythm
                + 0.215 * knock
                + 0.137 * recognise,
            ) @ Q(
                X,
                0.067 * cos(p)
                + 0.193 * walk
                - 0.198 * trace
                + 0.151 * press
                + 0.327 * listen
                - 0.131 * rise
                + 0.296 * draw
                + 0.921 * stamp
                + 0.201 * close
                - 0.156 * stagger
                + 0.329 * knock
                + 0.169 * catch
                - 0.279 * recognise
                + 0.317 * lift
                + 0.783 * fall,
            )
        else:
            goal = h + V(
                (
                    0.033 * cos(p)
                    + 0.116 * walk
                    + 0.113 * trace
                    - 0.197 * press
                    - 0.096 * listen
                    + 0.087 * rise
                    + 0.198 * draw
                    - 0.117 * rhythm
                    + 0.047 * close
                    - 0.147 * stagger
                    - 0.107 * knock
                    + 0.163 * recognise
                    - 0.257 * lift
                    + 0.146 * fall,
                    -0.137 * walk * cos(p)
                    - 0.047 * trace
                    - 0.214 * press
                    - 0.171 * listen
                    - 0.079 * rise
                    + 0.066 * draw
                    - 0.151 * stamp
                    - 0.127 * close
                    - 0.134 * stagger
                    - 0.093 * knock
                    - 0.137 * recognise
                    - 0.174 * lift
                    + 0.037 * fall,
                    0.023 * sin(p)
                    - 0.227 * walk
                    - 0.082 * trace
                    + 0.103 * press
                    + 0.197 * listen
                    + 0.073 * rise
                    + 0.179 * draw
                    + 0.071 * rhythm
                    + 0.186 * close
                    - 0.128 * stagger
                    - 0.15 * knock
                    + 0.126 * catch
                    + 0.317 * recognise
                    - 0.218 * lift
                    - 0.211 * grieve
                    - 0.207 * fall,
                )
            )
            rot = Q(
                Y,
                0.107 * sin(p)
                + 0.141 * walk
                + 0.096 * trace
                - 0.193 * press
                - 0.137 * listen
                + 0.196 * rise
                - 0.183 * draw
                + 0.274 * rhythm
                + 0.121 * knock
                - 0.193 * lift
                - 0.264 * fall,
            ) @ Q(
                X,
                0.052 * cos(p)
                + 0.176 * walk
                + 0.207 * trace
                - 0.163 * listen
                + 0.187 * rise
                + 0.246 * stamp
                + 0.308 * knock
                - 0.117 * recognise
                + 0.416 * fall,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.811 * s * X + 0.251 * Y - 0.313 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
    key(
        "Letters",
        Q(Y, -0.047 + 0.069 * sin(p) + 0.113 * walk + 0.11 * draw + 0.152 * close),
    )
    for j in range(6):
        f = 31 + j * 7
        key(
            f"Leaf.{j}",
            Q(
                Y,
                (j - 2.5)
                * (
                    0.017 * sin(2 * p)
                    + 0.054 * rise
                    - 0.091 * stagger
                    + 0.037 * recognise
                    - 0.101 * fall
                ),
            )
            @ Q(X, 0.231 * cue(f - 5, f, f + 1, f + 7)),
        )
        n = f"Mark.{j}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 5, f, f + 1, f + 7),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
