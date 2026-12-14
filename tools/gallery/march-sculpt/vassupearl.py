"""Vassu Pearl • Nursery mason. Blender 4.3 -- model.glb."""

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
    "Vassu Pearl", bpy.data.armatures.new("Month thirteen")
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
rng = random.Random(3757342)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.011, 2.141))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.164, 0, 1.079))
    knee = V((s * 0.187, -0.079, 0.578))
    ankle = V((s * 0.217, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.331, 0, 1.809))
    elbow = V((s * 0.537, -0.039, 1.421))
    wrist = V((-0.527, -0.191, 1.054)) if s < 0 else V((0.238, -0.429, 1.303))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.217 * s * X, root + 0.377 * s * X - 0.614 * Z, "Root")
    t = V((s * 0.194, 0.213, 1.751))
    joint(f"Wing.{s}", t, t + s * 0.443 * X, "Chest")
    c = V((s * 0.348, -2.27, 0.049))
    joint(f"Chime.{s}", c, c + 0.412 * Z, "Root")
grip = arms[-1][2] + 0.047 * F - 0.072 * Z
joint("Trowel", grip, grip - 0.316 * Z, "Hand.-1")
arch = V((0, -0.331, 1.613))
joint("Lintel", arch, arch + 0.241 * Z, "Chest")
joint("Sill", arch, arch - 0.241 * Z, "Chest")
c = V((0, -2.27, 0.049))
joint("Chime.0", c, c + 0.412 * Z, "Root")
waistHook = V((-0.191, -0.249, 1.163))
joint("Keys", waistHook, waistHook - 0.238 * Z, "Root")

mesh.sculpt()


def finish(name, color, metal=0.0, rough=0.57, glow=0):
    m = material(name, color)
    m.metallic = metal
    m.roughness = rough
    if glow:
        m.use_nodes = True
        bs = m.node_tree.nodes["Principled BSDF"]
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/charnel_night/vassu_pearl.png"
)
panel = mesh.front = paint(
    "Masons cloth", painting if painting.is_file() else Path("vassu_pearl.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Chalk dust", (0.318, 0.277, 0.252), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.013, 0.007, 0.009), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.471, 0.439, 0.392), rough=0.784)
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
fire = finish("Ember light", (1, 0.581, 0.081), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Midnight", (0.018, 0.017, 0.051), rough=0.896)
wine = finish("Ocean", (0.009, 0.029, 0.039), rough=0.638)
warm = finish("Home", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Night stars", (0.271, 0.684, 1), 0.017, 0.501, 2.281)
obsidian = finish("Wet teeth", (0.014, 0.007, 0.017), 0.363, 0.127)
dark = finish("The deep", (0.003, 0.001, 0.002), 0.051, 0.808)
moon = finish("Mother of pearl", (0.611, 0.543, 0.661), 0.429, 0.214, 0.292)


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
mm = 0.000632


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 74, -133, 56),
    (-244, 127, -117, 96),
    (-211, 163, -67, 139),
    (-172, 166, -32, 171),
    (-127, 167, -12, 191),
    (-78, 179, -4, 211),
    (-41, 186, 3, 216),
    (0, 177, 6, 217),
    (57, 171, 7, 217),
    (113, 164, 15, 213),
    (166, 145, 21, 194),
    (212, 121, 27, 161),
    (264, 68, 32, 91),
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
    f = 0.039 * x * g(x, z + 111, 93, 62)
    x = abs(x)
    f -= 31 * g(x - 111, z + 66, 58, 44) + 13 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 37 * g(x + s * 3, z + 44, 26, 51)
        + 35 * g(x, z + 78, 29, 26)
    )
    f -= 37 * g(x - 41, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 6 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 2.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 25 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 11 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(845498).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.217 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.597, 0.546, 0.492]
pix[:, :, 0] += 0.014 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Salt stone", (0.384, 0.329, 0.292), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Vassu • Moonlight", width=W, height=D)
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
            4 - 12 * u + f * (-17 + 29 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Lake " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Vassu iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.478) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 8.02
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.163 + tint, 0.369 + tint, 0.581 + tint)
                        if r <= 16
                        else (0.483, 0.426, 0.377)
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
        z = 66 + 13 * sin(i * pi / 23) - 1.86 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([ash, ash, fold]),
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
    x = 182 * (u - 0.5)
    z = (
        -154
        - 3 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((17 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (11.1 + 6.7 * sin(pi * v) - 12.9 * v**3))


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
rgba[:, :, :3] = np.array([0.456, 0.361, 0.317]) + grad * np.array(
    [-0.116, -0.136, -0.142]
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
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0025 * F, H, (u, v)),
    fold,
)
oval(head + 0.026 * Y + 0.102 * Z, 0.126 * X, 0.129 * Y, 0.101 * Z, fold, H, 23, 16)
oval(head + 0.106 * Y + 0.024 * Z, 0.101 * X, 0.056 * Y, 0.123 * Z, fold, H, 23, 15)
for i in range(114):
    a = tau * 0.618 * i
    z = rand(0.091, 0.189) if cos(a) < -0.42 else rand(-0.011, 0.189)
    r = 0.144 * sqrt(max(0.093, 1 - ((z - 0.05) / 0.157) ** 2)) - 0.015
    d = sin(a) * X + cos(a) * Y
    e = cos(a) * X - sin(a) * Y
    p = head + r * d + z * Z + 0.014 * Y
    bend = rand(0.027, 0.057)
    curl = rand(4.1, 9.7)

    def crimp(t):
        b = t * curl + a
        return (
            p
            + (0.016 * sin(b) + bend * t) * e
            + 0.019 * cos(b) * d
            + 0.021 * sin(b + 1.167) * Z
            + 0.031 * sin(pi * t) * d
            - 0.036 * t * Z
        )

    tube(
        crimp,
        lambda t: 0.014 * (1.03 - t),
        H,
        ash if i % 7 == 0 else white if i % 3 else fold,
        19,
        5,
    )
    tube(
        lambda t: crimp(t) + 0.009 * d,
        lambda t: 0.003 * (1.03 - t),
        H,
        ash if i % 2 else fold,
        14,
        4,
    )


# A mason's coat, with an arched recess carved into its front.
def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.398, 0.302, 0.716),
            (0.373, 0.291, 0.931),
            (0.333, 0.272, 1.165),
            (0.343, 0.249, 1.378),
            (0.397, 0.272, 1.579),
            (0.409, 0.244, 1.774),
            (0.331, 0.209, 1.852),
            (0.139, 0.127, 1.986),
        ],
        t,
    )
    r = 0.009 * cos(18 * a + 3 * t) * max(0, 1 - 2 * t) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + z * Z


def gw(t, a):
    if t < 0.284:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease(t / 0.263))
    return mix("Root", "Chest", ease((t - 0.291) / 0.089))


grid(
    34,
    68,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(311 + 24 * sin(tau * v), 439 - 135 * t),
    ),
    panel,
)
grid(
    6,
    36,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.087 * Z, t), torso, (t, v)),
    skin,
)
tube(lambda v: gown(0.988, tau * v), 0.021, torso, brass, 41, 7)
for s in sides:
    grid(
        9,
        33,
        lambda t, v: (
            gown(0.814 + 0.125 * t, s * (0.801 + 2.33 * v), 0.019 + 0.017 * t)
            + 0.093 * t * Z,
            torso,
            (t, v),
        ),
        plum,
    )
    tube(
        lambda v: gown(0.939, s * (0.801 + 2.33 * v), 0.036) + 0.093 * Z,
        0.008,
        torso,
        gilt,
        33,
        6,
    )
    for j in range(3):
        tube(
            lambda v: gown(0.789 + j * 0.021, s * (0.793 + 1.366 * v), 0.017),
            0.005,
            torso,
            brass,
            28,
            6,
        )


def apron(t, v):
    a = (v - 0.5) * 1.331 + 0.199
    u = 0.024 + 0.239 * t
    return gown(u, a, 0.023 + 0.007 * cos(17 * v + 3 * t)), gw(u, a)


grid(21, 37, lambda t, v: (*apron(t, v), uv(436 + 257 * v, 964 - 277 * t)), panel)
for j in range(4):
    tube(
        lambda t: gown(0.272 + 0.011 * j + 0.026 * sin(tau * t), tau * t, 0.026),
        0.016,
        waist,
        tar,
        52,
        7,
    )
ring(gown(0.286, 0, 0.043), 0.051 * X, 0.041 * Z, 0.007, waist, brass, 8, 7)
for j in range(3):
    p = waistHook + 0.049 * F + 0.034 * j * X
    w = group("Keys")
    ring(p - 0.067 * Z, 0.024 * X, 0.029 * Z, 0.005, w, gilt)
    q = p - (0.189 + 0.036 * j) * Z
    arc([p - 0.093 * Z, q, q + 0.029 * X], 0.008, w, brass)
    arc([p + 0.051 * Z, p - 0.043 * Z], 0.011, w, tar)
for j in range(2):
    p = V((0.041 + 0.074 * j, -0.319, 0.939))
    arc([p, p + 0.162 * Z + 0.049 * X], 0.033, waist, scour)
    ring(p + 0.161 * Z + 0.049 * X, 0.029 * X, 0.03 * Y, 0.005, waist, linen)
    ring(p + 0.057 * Z + 0.017 * X, 0.037 * X, 0.037 * Y, 0.007, waist, tar)


# Village behind the doorway
def archivolt(a, r=0.225):
    return arch + r * (sin(a) * X + cos(a) * Z) - 0.064 * max(0, -cos(a)) ** 0.61 * Z


oval(arch - 0.038 * F - 0.027 * Z, 0.257 * X, 0.027 * Y, 0.286 * Z, dark, torso, 49, 16)
for i in range(3):
    tube(
        lambda t: archivolt(t * tau, 0.226 + 0.026 * i),
        0.016,
        torso,
        white if i == 1 else brass,
        61,
        8,
    )
for i in range(13):
    a = (i - 6) * pi / 12
    p = archivolt(a, 0.251) + 0.029 * F
    ring(p, 0.032 * X, 0.032 * Z, 0.006, torso, gilt, 15, 6)
    bead(p, 0.034 if i == 6 else 0.026, torso, moon)
for s in sides:
    jaw = group("Lintel" if s > 0 else "Sill")
    for i in range(9):
        a = (i - 4) * pi / 9 + (0 if s > 0 else pi)
        p = archivolt(a, 0.215)
        d = sin(a) * X + cos(a) * Z
        length = 0.069 + 0.067 * abs(cos(a)) + 0.014 * sin(i * 12.9)
        oval(p, 0.042 * X, 0.036 * Y, 0.036 * Z, blush, jaw, 15, 8)
        tube(
            lambda t: p
            - t * length * d
            + 0.031 * sin(t * pi) * F
            + 0.016 * sin(i) * t * X,
            lambda t: 0.037 * (1 - t**1.46) + 0.001,
            jaw,
            obsidian,
            19,
            12,
        )
for i in range(9):
    p = arch + 0.031 * (i - 4) * X - (0.113 - 0.031 * cos(i * 2.1)) * Z
    if i != 4:
        bead(p, 0.005, torso, warm)
    else:
        p = arch - 0.091 * Z
        arc(
            [
                p - 0.031 * X,
                p - 0.031 * X + 0.051 * Z,
                p + 0.078 * Z,
                p + 0.031 * X + 0.051 * Z,
                p + 0.031 * X,
            ],
            0.004,
            torso,
            brass,
        )
        for j in [-1, 0, 1]:
            oval(
                p + 0.016 * j * X + 0.026 * Z,
                0.006 * X,
                0.007 * Y,
                (0.031 - 0.011 * abs(j)) * Z,
                warm,
                torso,
                13,
                7,
            )
for s in sides:
    w = group(f"Wing.{s}")
    p = V((s * 0.194, 0.213, 1.751))
    q = V((s * 0.392, 0.351, 2.064))
    arc(
        [p, q, q + 0.061 * s * X, q + 0.092 * s * X - 0.039 * Z],
        lambda t: 0.069 * (1 - t) ** 0.67,
        w,
        wine,
        17,
        8,
    )
    arc(
        [q, q - 0.067 * s * X + 0.034 * Z, q - 0.105 * s * X - 0.038 * Z],
        lambda t: 0.033 * (1 - t) ** 0.77,
        w,
        charcoal,
    )

    def wing(t, v):
        foot = V(
            (
                s * (0.211 + 0.701 * v),
                0.459 + 0.142 * cos(pi * v),
                0.411 + 0.997 * v * v,
            )
        )
        return (
            q.lerp(foot, t)
            + 0.083 * t * sin(pi * 4 * v) ** 2 * Z
            + 0.044 * t * cos(8 * pi * v) * Y
            + 0.143 * sin(pi * t) * s * X
        )

    grid(35, 39, lambda t, v: (wing(t, v), w, uv(881 + 36 * v, 628 - 123 * t)), panel)
    for j in range(5):
        tube(lambda t: wing(t, j / 4), lambda t: 0.027 * (1.11 - t), w, wine, 29, 7)
        tube(
            lambda t: wing(t, j / 4) + 0.016 * (1 - t) * Y,
            lambda t: 0.007 * (1.044 - t),
            w,
            scour,
            21,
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
            + 0.006 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.004 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(
        38,
        27,
        lambda u, v: (point(u, v), weights(u), patch(u, v)),
        plum if upper.startswith("Arm.") else panel,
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
        [0.151, 0.152, 0.154, 0.139, 0.121, 0.113, 0.102, 0.098, 0.083],
        lambda u, v: uv(363 + 43 * sin(tau * v), 981 + 169 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(368 + 28 * sin(tau * v), 1457 - u * 84)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (422, 1387))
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
        [0.143, 0.155, 0.146, 0.127, 0.119, 0.132, 0.141, 0.133, 0.062],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.143 * X, 0.153 * Y, 0.147 * Z, group(upper), (321, 316))
    for i in [0.211, 0.281, 0.704, 0.823, 0.863, 0.911]:
        tube(lambda v: sleeve(i, v), 0.009, sw(i), brass if i != 0.911 else ash, 31, 6)
    for i in range(12):
        tube(
            lambda t: sleeve(0.279 + 0.431 * t, i / 12 + 0.019 * sin(11 * t)),
            0.0028,
            lambda t: sw(0.279 + 0.431 * t),
            gilt,
            23,
            4,
        )
    w = group(f"Hand.{s}")
    if s < 0:
        oval(h - 0.039 * Z, 0.068 * X, 0.054 * Y, 0.081 * Z, skin, w, 19, 11)
        for j in range(4):
            p = grip + 0.029 * (j - 1.5) * Z
            arc(
                [
                    p - 0.053 * X + 0.039 * Y,
                    p - 0.047 * X + 0.016 * F,
                    p + 0.039 * F,
                    p + 0.031 * X + 0.016 * F,
                ],
                lambda t: 0.016 - 0.004 * t,
                w,
                skin,
            )
            bead(p + 0.022 * X + 0.033 * F, 0.009, w, nail)
        arc(
            [
                h + 0.049 * X,
                grip + 0.063 * X + 0.033 * Z,
                grip + 0.034 * X + 0.031 * F + 0.021 * Z,
            ],
            0.021,
            w,
            skin,
        )
        tr = group("Trowel")
        arc([grip + 0.078 * Z, grip - 0.119 * Z], 0.027, tr, tar)
        ring(grip - 0.104 * Z, 0.029 * X, 0.029 * Y, 0.007, tr, gilt)
        q = grip + 0.094 * F - 0.193 * Z
        arc([grip - 0.112 * Z, grip - 0.143 * Z, q], 0.012, tr, silver)
        grid(
            13,
            9,
            lambda t, v: (
                q
                + (1 - t) * 0.084 * (2 * v - 1) * X
                - 0.191 * t * Z
                + 0.036 * t * F
                + 0.009 * abs(v - 0.5) * Y,
                tr,
                (t, v),
            ),
            silver,
        )
    else:
        oval(h - 0.061 * X, 0.104 * X, 0.063 * Y, 0.036 * Z, skin, w, 22, 12)
        for j in range(4):
            p = h - 0.116 * X + 0.026 * F * (j - 1.5)
            arc(
                [
                    p + 0.041 * X,
                    p - 0.061 * X,
                    p - 0.109 * X + 0.033 * Z,
                    p - 0.122 * X + 0.061 * Z,
                ],
                lambda t: 0.016 - 0.005 * t,
                w,
                skin,
            )
            bead(p - 0.127 * X + 0.046 * Z, 0.009, w, nail)
        arc(
            [
                h + 0.051 * F,
                h + 0.071 * F - 0.036 * X + 0.051 * Z,
                h + 0.061 * F - 0.092 * X + 0.069 * Z,
            ],
            0.023,
            w,
            skin,
        )

for s in [-1, 1, 0]:
    w = group(f"Chime.{s}")
    p = V((s * 0.348, -2.27, 0.049))
    light = warm if s else cold
    ring(p, 0.513 * X, 0.513 * Y, 0.009, w, light, 39, 5)
    for i in range(13):
        a = tau * i / 13
        d = sin(a) * X + cos(a) * Y
        q = p + 0.479 * d
        bead(q + 0.051 * Z, 0.024, w, light)
        tube(
            lambda t: q * (1 - t) + p * t + 0.042 * d * t + 0.681 * sin(t * 1.526) * Z,
            0.004,
            w,
            light,
            16,
            5,
        )
    bead(p + 0.696 * Z, 0.063, w, light)

mesh.finish("Month thirteen")
counts = dict(Idle=148, Move=68, Attack=114, Hit=37, Victory=127, Yield=104)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 114, b / 114, c / 114, d / 114)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(2, 17, 22, 34)
    rise = cue(11, 23, 27, 36)
    draw = cue(25, 36, 38, 49)
    close = cue(42, 52, 54, 65)
    stagger = cue(69, 85, 87, 113)
    toll = cue(57, 68, 71, 88)
    knock = beat("Hit", 0.009, 0.193, 0.243, 0.689)
    catch = beat("Hit", 0.202, 0.419, 0.516, 0.951)
    recognise = beat("Victory", 0.037, 0.279, 0.683, 0.968)
    lift = beat("Victory", 0.261, 0.539, 0.67, 0.867)
    grieve = beat("Yield", 0.049, 0.601)
    fall = beat("Yield", 0.294, 0.953)
    shift = V(
        (
            0.017 * sin(p)
            + 0.047 * walk * cos(p)
            - 0.035 * trace
            + 0.094 * listen
            - 0.061 * rise
            - 0.067 * draw
            + 0.083 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.231 * draw
            - 0.239 * close
            + 0.096 * stagger
            - 0.196 * toll
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.069 * draw
            - 0.072 * close
            - 0.091 * knock
            + 0.069 * toll
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.228 * cos(phase) * Y + 0.174 * max(0, sin(phase)) ** 2 * Z)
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
        0.029 * sin(p)
        + 0.133 * walk * cos(p)
        + 0.143 * trace
        - 0.149 * press
        - 0.296 * listen
        - 0.407 * rise
        + -0.297 * draw
        + 0.226 * close
        + 0.127 * stagger
        - 0.323 * knock
        + 0.21 * recognise
        - 0.137 * grieve,
    ) @ Q(
        X,
        0.014 * cos(p)
        + 0.089 * walk
        + 0.067 * trace
        + 0.093 * listen
        - 0.126 * rise
        + 0.164 * draw
        + 0.166 * close
        + 0.241 * toll
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.261 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.211 * trace
            + 0.252 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.248 * draw
            + 0.217 * close
            + 0.369 * knock
            + 0.127 * toll
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            0.044 * sin(p)
            + 0.129 * trace
            + 0.189 * press
            + 0.174 * listen
            - 0.029 * rise
            + 0.031 * draw
            - 0.068 * close
            + 0.137 * stagger
            + 0.203 * catch
            - 0.094 * recognise
            - 0.196 * lift
            + 0.231 * fall
            - 0.183 * toll,
        )
        @ Q(
            Y,
            -0.074
            + 0.063 * sin(p)
            - 0.101 * trace
            + 0.204 * press
            + 0.161 * listen
            + 0.204 * draw
            - 0.173 * close
            - 0.209 * knock
            - 0.219 * recognise
            + 0.197 * fall,
        ),
    )
    key(
        "Keys",
        Q(
            Y,
            0.071 * cos(2 * p)
            + 0.166 * walk * sin(p)
            + 0.231 * draw
            - 0.153 * close
            + 0.261 * knock,
        )
        @ Q(
            X,
            0.349
            + 0.054 * sin(p)
            + 0.111 * walk
            + 0.121 * draw
            + 0.11 * close
            + 0.126 * fall,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        low = s > 0
        lead = close if low else draw
        back = draw if low else close
        tip = press if low else trace
        # Shelter the threshold, then spread his wings before the three calls.
        if low:
            goal = h + V(
                (
                    0.084 * walk
                    + 0.086 * trace
                    + 0.028 * tip
                    + 0.371 * rise
                    + 0.473 * draw
                    + 0.237 * close
                    + 0.511 * toll
                    + 0.207 * stagger
                    + 0.146 * knock
                    + 0.081 * recognise
                    + 0.214 * lift
                    + 0.097 * grieve,
                    -0.117 * walk
                    - 0.034 * sin(p)
                    - 0.133 * tip
                    - 0.139 * listen
                    - 0.086 * draw
                    - 0.315 * close
                    - 0.132 * toll
                    - 0.152 * catch
                    - 0.133 * recognise
                    - 0.132 * fall,
                    0.023 * cos(p)
                    + 0.166 * walk
                    + 0.143 * tip
                    + 0.291 * listen
                    + 0.072 * rise
                    + 0.326 * draw
                    + 0.177 * close
                    + 0.411 * toll
                    - 0.051 * knock
                    + 0.374 * recognise
                    + 0.427 * lift
                    - 0.031 * grieve,
                )
            )
        else:
            goal = h + V(
                (
                    -0.081 * walk
                    + 0.071 * trace
                    - 0.044 * press
                    + 0.183 * listen
                    - 0.138 * rise
                    + 0.146 * draw
                    - 0.259 * close
                    - 0.317 * toll
                    + 0.058 * knock
                    - 0.116 * recognise
                    + 0.061 * fall,
                    -0.261 * walk * cos(p)
                    - 0.274 * tip
                    - 0.293 * listen
                    - 0.139 * rise
                    - 0.486 * draw
                    - 0.166 * close
                    - 0.031 * toll
                    - 0.083 * stagger
                    + 0.117 * knock
                    - 0.169 * recognise
                    - 0.289 * lift
                    - 0.059 * grieve,
                    0.013 * sin(p)
                    + 0.099 * walk
                    + 0.151 * tip
                    + 0.314 * listen
                    + 0.631 * rise
                    + 0.263 * draw
                    + 0.369 * close
                    + 0.731 * toll
                    + 0.152 * knock
                    + 0.271 * recognise
                    + 0.459 * lift
                    + 0.051 * grieve,
                )
            )
        rot = Q(
            Y, s * (0.082 * sin(p) + 0.236 * tip + 0.213 * toll - 0.194 * knock)
        ) @ Q(
            X,
            0.039 * cos(p)
            + 0.117 * walk
            + 0.081 * listen
            - 0.241 * rise
            - 0.214 * lead
            + 0.173 * recognise
            - 0.113 * fall,
        )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.721 * s * X + 0.197 * Y - 0.79 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        spread = (
            0.028
            + 0.044 * sin(p)
            + 0.139 * walk
            + 0.168 * listen
            + 0.361 * rise
            + 0.564 * lead
            + 0.374 * back
            + 0.674 * toll
            + 0.257 * knock
            + 0.219 * recognise
            + 0.441 * lift
            - 0.161 * fall
        )
        key(
            f"Wing.{s}",
            Q(Y, -s * spread)
            @ Q(
                Z,
                s
                * (
                    0.117 * sin(p)
                    + 0.164 * rise
                    + 0.139 * lead
                    + 0.194 * toll
                    - 0.149 * fall
                ),
            ),
        )
    key(
        "Trowel",
        Q(
            X,
            0.137 * sin(p)
            + 0.391 * walk * cos(p)
            - 0.341 * trace
            - 0.817 * draw
            - 0.561 * toll
            + 0.218 * knock
            - 0.367 * lift,
        ),
    )
    jaw = (
        0.021
        + 0.046 * cos(p)
        + 0.103 * press
        + 0.066 * listen
        + 0.255 * draw
        + 0.243 * close
        + 0.328 * toll
        + 0.129 * knock
        + 0.116 * recognise
        - 0.061 * fall
    )
    key("Lintel", Q(X, 0.451 * jaw), 0.081 * jaw * Z)
    key("Sill", Q(X, -0.491 * jaw), -0.081 * jaw * Z)
    for s, f in [(-1, 37), (1, 53), (0, 69)]:
        n = f"Chime.{s}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(f - 6, f, f + 3, f + 13),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
