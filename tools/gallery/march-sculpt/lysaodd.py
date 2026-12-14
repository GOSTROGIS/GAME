"""Lysa Odd • Gate midwife. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Lysa Odd", bpy.data.armatures.new("Last week"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(451072)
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
    elbow = V((s * 0.396, 0.053, 1.387))
    wrist = V((-0.429, -0.334, 1.673)) if s < 0 else V((0.493, -0.286, 1.224))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    t = wrist + (0.079 * F + 0.046 * Z if s < 0 else 0.051 * F - 0.013 * Z)
    joint(f"Cuff.{s}", elbow, elbow + 0.184 * F, f"Forearm.{s}")
bootie = arms[-1][2] + 0.063 * X + 0.057 * F + 0.052 * Z
joint("Wool", bootie, bootie - 0.121 * Z, "Hand.-1")
stick = arms[1][2] + 0.076 * F
joint("Ashwood", stick, stick + 0.091 * Z, "Hand.1")
basket = V((0, 0.263, 1.528))
joint("Wicker", basket, basket - 0.273 * Z, "Chest")
threshold = V((0, -2.117, 0.043))
joint("Gate", threshold, threshold + 0.331 * Z, "Root")
for s in sides:
    c = threshold + 0.387 * s * X
    joint(f"Door.{s}", c, c + 0.352 * Z, "Gate")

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


painting = (
    Path(__file__).resolve().parents[3] / "site/factions/ash_porters/lysa_odd.png"
)
panel = mesh.front = paint(
    "Gate linen", painting if painting.is_file() else Path("lysa_odd.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Warm tan", (0.216, 0.099, 0.064), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Chestnut", (0.047, 0.023, 0.008), rough=0.631)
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
blush = finish("Dimple", (0.113, 0.034, 0.021), rough=0.914)
nail = finish("Shell", (0.349, 0.171, 0.113), rough=0.611)
sock = finish("Lost wool", (0.326, 0.013, 0.008), rough=0.911)
rib = finish("Spun wool", (0.493, 0.024, 0.009), rough=0.867)
blue = finish("Night teal", (0.008, 0.031, 0.046), rough=0.914)
linen = finish("Clean linen", (0.626, 0.503, 0.394), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (0.991, 0.141, 0.016), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)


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
mm = 0.000517


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -114, 0.1),
    (-266, 47, -117, 58),
    (-244, 92, -93, 106),
    (-211, 131, -59, 149),
    (-172, 163, -31, 174),
    (-127, 173, -18, 196),
    (-78, 183, -6, 213),
    (-41, 181, 2, 217),
    (0, 176, 8, 219),
    (57, 178, 11, 221),
    (113, 167, 19, 219),
    (166, 151, 21, 197),
    (212, 119, 29, 158),
    (264, 69, 37, 91),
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
    f -= 35 * g(x - 111, z + 66, 58, 44) + 13 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 39 * g(x + s * 3, z + 44, 26, 51)
        + 47 * g(x, z + 78, 29, 26)
    )
    f -= 26 * g(x - 34, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 9 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 6 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 2.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 21 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    # The cheek lifts above each dimple and folds back below its pit.
    f += (23 + s * 3) * g(x - 117 + (z + 109) * 0.107, z + 109 - s * 9, 16, 23)
    f -= 9 * g(x - 134, z + 101, 14, 28)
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


tone = np.random.default_rng(5281).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.259 * dapple(117, -109, 14, 21) + 0.157 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.527, 0.363, 0.283]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Lysa • Salt wind", width=W, height=D)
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
            -4 + 6 * u + f * (-12 + 23 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Walnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Lysa iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.566) * 24 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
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
                        (0.224 + tint, 0.117 + tint, 0.046 + tint)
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
        z = 52 + 14 * sin(i * pi / 23) + s * 5 - 1.441 * i + rand(-3, 3)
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
    x = 171 * (u - 0.5)
    z = (
        -148
        + 19 * (2 * u - 1) ** 2
        + 13 * (u - 0.5)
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
rgba[:, :, :3] = np.array([0.483, 0.321, 0.238]) + grad * np.array(
    [-0.117, -0.187, -0.127]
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
# A wet highlight at the lower lid and the crease under each dimple.
for s in sides:
    tube(
        lambda t: facepos(s * (51 + 47 * t), -12 - 3 * sin(t * pi), 3),
        lambda t: 0.00066 * sin(pi * t),
        H,
        glass,
        14,
        4,
    )
    tube(
        lambda t: facepos(s * (116 + 6 * sin(t * pi)), -97 + s * 9 - 29 * t, 3),
        lambda t: 0.00117 * sin(pi * t),
        H,
        blush,
        11,
        4,
    )
    for j in range(17):
        x = rand(49, 147)
        z = rand(-73, -36)
        bead(facepos(s * x, z, 1.2), rand(0.00037, 0.00117), H, blush)
    ring(pt(s * 199, 1, -161), 0.019 * X, 0.027 * Z, 0.004, H, brass, 19, 6)
oval(head + 0.039 * Y + 0.063 * Z, 0.108 * X, 0.112 * Y, 0.107 * Z, hair, H, 21, 16)
oval(head + 0.104 * Y - 0.021 * Z, 0.126 * X, 0.089 * Y, 0.091 * Z, hair, H, 21, 16)


def wreath(t):
    a = tau * t
    return (
        head
        + (0.132 * sin(a)) * X
        + (0.039 - 0.094 * cos(a)) * Y
        + (0.072 + 0.122 * cos(a)) * Z
    )


tube(wreath, 0.021, H, hair, 44, 12)
for k in range(8):

    def braid(t):
        a = tau * t
        b = 9 * a + tau * k / 8
        return (
            wreath(t)
            + 0.039 * cos(b) * (0.91 * sin(a) * X + cos(a) * Z)
            + 0.041 * sin(b) * (Y + 0.29 * Z)
        )

    tube(braid, 0.014, H, hair if k % 3 else fold, 139, 5)
    tube(lambda t: braid(t) + 0.012 * F, 0.002, H, ash if k % 3 else hair, 138, 4)
for s in sides:
    for i in range(23):
        p = head + V((s * rand(0, 0.031), rand(-0.117, -0.039), rand(0.132, 0.157)))
        q = head + V((s * rand(0.102, 0.123), rand(-0.071, -0.021), rand(0.031, 0.047)))
        end = head + V(
            (s * rand(0.107, 0.154), rand(-0.023, 0.067), rand(-0.183, -0.088))
        )
        mid = p.lerp(q, 0.514) + 0.019 * Z

        def lock(t):
            return (
                path([p, mid, q, end], t)
                + 0.006 * sin(18 * t + i) * X
                + 0.011 * sin(19 * t + i) * Y
            )

        tube(lock, lambda t: 0.008 * (1.042 - t), H, hair if i % 6 else ash, 19, 5)


def linenband(t):
    a = tau * t
    return head + 0.12 * sin(a) * X + 0.132 * cos(a) * F + (0.049 + 0.101 * cos(a)) * Z


for i in [-1, 0, 1]:
    tube(lambda t: linenband(t) + i * 0.006 * Z, 0.0064, H, linen, 41, 6)
for i in range(42):
    a = i * 2.399

    def coil(t):
        b = a + 7 * t
        return (
            head
            + 0.108 * sin(a) * X
            + 0.121 * Y
            + 0.044 * Z
            + 0.027 * cos(b) * Y
            + 0.027 * sin(b) * X
            - 0.179 * t * Z
        )

    tube(coil, lambda t: 0.011 * (1.012 - t), H, hair if i % 3 else fold, 13, 5)


# Soot-dark wool, pressed white apron and folded sash.
def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.457, 0.396, 0.269),
            (0.426, 0.364, 0.479),
            (0.389, 0.336, 0.742),
            (0.321, 0.274, 1.036),
            (0.242, 0.193, 1.281),
            (0.289, 0.223, 1.483),
            (0.284, 0.187, 1.623),
            (0.101, 0.107, 1.764),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.557:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.339))
    return mix("Root", "Chest", ease((t - 0.552) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(259 + 19 * sin(tau * v), 1151 - 253 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, blue, 46, 7)
for s in sides:
    arc(
        [
            head - 0.091 * Z + 0.071 * s * X,
            head - 0.177 * Z + 0.061 * F + 0.061 * s * X,
            head - 0.249 * Z + 0.079 * F + 0.019 * s * X,
        ],
        lambda t: 0.017 * sin(pi * t),
        torso,
        skin,
    )


def apron(t, v):
    a = (v - 0.5) * (1.511 + 0.249 * sin(pi * t))
    u = 0.046 + 0.837 * t
    return gown(u, a, 0.021 + 0.008 * sin(5 * v + 23 * t)), gw(u, a)


grid(41, 31, lambda t, v: (*apron(t, v), uv(409 + 154 * v, 1231 - 696 * t)), panel)
for v in [0, 1]:
    tube(lambda t: apron(t, v)[0], 0.0052, lambda t: apron(t, v)[1], linen, 43, 5)
tube(lambda v: apron(0, v)[0], 0.0051, lambda v: apron(0, v)[1], linen, 31, 6)
for j in range(3):
    u = 0.547 + 0.013 * j
    tube(
        lambda t: gown(u, tau * t, 0.041),
        0.014,
        waist,
        panel,
        49,
        7,
        sampled(485, 777, 28, 51),
    )


# The badge is a miniature of the portal. It opens again at the end of the cane.
def arch(c, r):
    def at(t):
        return c + r * (-cos(t * pi) * X + sin(t * pi) * Z)

    return at


def badge(c):
    ring(c, 0.048 * X, 0.051 * Z, 0.006, torso, brass)
    oval(c, 0.047 * X, 0.007 * Y, 0.049 * Z, tar, torso, 21, 7)
    tube(arch(c + 0.011 * F, 0.029), 0.0036, torso, gilt, 16, 6)
    for s in sides:
        arc(
            [c + 0.011 * F + s * 0.029 * X, c + 0.011 * F + s * 0.029 * X - 0.026 * Z],
            0.004,
            torso,
            gilt,
        )


def strap(t):
    return gown(0.86, 1.903 * (t - 0.5), 0.052)


tube(strap, 0.021, torso, tar, 31, 6)
badge(strap(0.5) + 0.027 * F)
for s in sides:
    points = [
        strap(0.5 + 0.439 * s),
        V((s * 0.191, -0.141, 1.706)),
        V((s * 0.166, 0, 1.771)),
        V((s * 0.189, 0.211, 1.64)),
        V((-s * 0.186, 0.241, 1.16)),
    ]
    grid(
        21,
        7,
        lambda t, v: (path(points, t) + 0.071 * (v - 0.5) * X, torso, (t, v)),
        tar,
    )
    for i in sides:
        tube(lambda t: path(points, t) + 0.032 * i * X, 0.004, torso, reed, 24, 6)
    p = points[0]
    ring(p + 0.016 * F, 0.027 * X, 0.024 * Z, 0.0049, torso, brass, 14, 6)
    arc(
        [
            p,
            V((s * 0.257, -0.134, 1.468)),
            V((s * 0.309, 0.001, 1.313)),
            V((s * 0.251, 0.239, 1.16)),
        ],
        0.021,
        torso,
        tar,
        21,
        8,
    )
# A willow basket deep enough to cradle a traveller, dusted with cool ash.
w = group("Wicker")


def wicker(t, v, r=0):
    a = tau * v
    x = 0.293 + 0.112 * t + r
    return (
        (0.457 + 0.024 * t) * Y
        + (0.998 + 0.696 * t) * Z
        + x * sin(a) * X
        + (0.213 + 0.056 * t + r) * cos(a) * F
    )


grid(13, 51, lambda t, v: (wicker(t, v), w, (t, v)), reed)
for j in range(22):
    t = (j + 0.5) / 22
    tube(
        lambda v: wicker(t, v, 0.009 + 0.009 * cos(tau * v * 12 + pi * j)),
        0.0157,
        w,
        reed if j % 4 else cedar,
        54,
        5,
    )
for j in range(24):
    tube(lambda t: wicker(t, j / 24, 0.011), 0.011, w, tar if j % 6 else brass, 9, 5)
for t in [0, 0.971, 1]:
    tube(lambda v: wicker(t, v, 0.018), 0.022, w, tar, 49, 7)
oval(0.457 * Y + 0.997 * Z, 0.298 * X, 0.217 * Y, 0.031 * Z, tar, w, 21, 7)
oval(0.477 * Y + 1.661 * Z, 0.409 * X, 0.269 * Y, 0.151 * Z, white, w, 26, 16)
for j in range(103):
    a = rand(0, tau)
    r = rand(0.016, 0.953)
    p = V(
        (
            0.396 * r * sin(a),
            0.477 + 0.267 * r * cos(a),
            1.659 + 0.151 * sqrt(1 - r * r),
        )
    )
    v = rand(0.013, 0.042)
    oval(p, v * X, v * Y, v * Z, ash if j % 4 else white, w, 7, 5)


def yoke(t, a):
    return (
        X * (0.104 + 0.089 * t) * sin(a)
        + F * (0.119 + 0.094 * t) * cos(a)
        + (1.777 - 0.074 * t - 0.043 * t * max(0, cos(a)) ** 2) * Z
    )


grid(9, 42, lambda t, v: (yoke(t, tau * v), torso, (t, v)), blue)
for t in [0, 0.876]:
    tube(lambda v: yoke(t, tau * v), 0.006, torso, velvet, 39, 6)
grid(
    5,
    38,
    lambda t, v: (yoke(0, tau * v).lerp(head - 0.151 * Z, t), torso, (t, v)),
    linen,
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
        lambda u, v: uv(327 + 27 * sin(tau * v), 1212 + 131 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(266 + 33 * sin(tau * v), 1471 - u * 89)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (263, 1403))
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
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (286, 1085))

    # A rolled wool sleeve exposes the forearm and tapers into a copper cuff.
    def robe(t, v):
        u = t * 0.644
        p = sleeve(u, v)
        d = (p - path([a, k, h], u)).normalized()
        return (
            p
            + d * (0.027 + 0.023 * t + 0.008 * sin(21 * t + v * 17))
            - 0.034 * t**3 * Z
        )

    grid(
        19,
        31,
        lambda t, v: (
            robe(t, v),
            sw(0.644 * t),
            uv(298 + 14 * sin(tau * v), 416 + t * 48),
        ),
        panel,
    )
    for f in [0.836, 0.894, 0.957, 1]:
        tube(
            lambda v: robe(f, v),
            0.011,
            group(f"Cuff.{s}"),
            velvet if f > 0.91 else blue,
            31,
            7,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.041 * X, 0.039 * Y, 0.042 * Z, skin, w, 16, 11)
    if s < 0:
        oval(
            h + 0.029 * Z + 0.027 * F, 0.047 * X, 0.031 * Y, 0.061 * Z, skin, w, 16, 12
        )
        for i in range(4):
            p = bootie + 0.021 * (1.5 - i) * Z
            q = p - 0.087 * X + 0.019 * Y
            pts = [
                q,
                q + 0.043 * X + 0.031 * F + 0.021 * Z,
                p + 0.021 * F,
                p + 0.007 * Y - 0.004 * Z,
            ]
            arc(pts, lambda t: 0.0126 - 0.0046 * t, w, skin, 14, 7)
            oval(pts[2] + 0.009 * F, 0.0071 * X, 0.002 * Y, 0.0074 * Z, nail, w, 9, 5)
        arc(
            [
                h + 0.011 * X,
                bootie + 0.033 * Y - 0.028 * Z,
                bootie + 0.033 * Y + 0.009 * Z,
            ],
            lambda t: 0.018 - 0.006 * t,
            w,
            skin,
        )
    else:
        oval(h + 0.037 * F, 0.041 * X, 0.044 * Y, 0.047 * Z, skin, w, 17, 11)
        for i in range(4):
            p = stick + (0.034 - 0.023 * i) * Z
            pts = [
                p + 0.026 * X + 0.041 * Y,
                p + 0.041 * X,
                p + 0.021 * X + 0.041 * F,
                p - 0.019 * X + 0.039 * F,
                p - 0.031 * X + 0.021 * F,
            ]
            arc(pts, lambda t: 0.0141 - 0.0036 * t, w, skin, 14, 7)
            oval(pts[3] + 0.009 * F, 0.008 * X, 0.002 * Y, 0.007 * Z, nail, w)
        arc(
            [
                h - 0.041 * X + 0.01 * Z,
                stick - 0.039 * X + 0.053 * Z,
                stick + 0.037 * F + 0.041 * Z,
            ],
            0.014,
            w,
            skin,
        )

w = group("Ashwood")


def cane(t):
    return (
        stick
        + (0.009 * sin(11 * t) * X + 0.007 * cos(17 * t) * F) * sin(pi * t)
        + (-1.151 + 1.248 * t) * Z
    )


tube(cane, 0.022, w, panel, 38, 11, sampled(757, 1011, 17, 126))
for f in [0.006, 0.941, 0.981]:
    ring(cane(f), 0.022 * X, 0.022 * Y, 0.004, w, brass, 14, 6)
oval(cane(0), 0.023 * X, 0.024 * Y, 0.024 * Z, tar, w, 13, 9)
p = cane(1) + 0.059 * X
tube(arch(p, 0.059), 0.022, w, tar, 23, 9)
for j in range(4):
    a = pi * (0.071 + 0.276 * j)
    q = arch(p, 0.059)(a / pi)
    ring(q, 0.022 * Y, 0.022 * (-cos(a) * X + sin(a) * Z), 0.002, w, brass, 13, 5)
oval(p + 0.059 * X, 0.023 * X, 0.023 * Y, 0.024 * Z, tar, w, 14, 8)
w = group("Wool")


def stocking(t, v):
    a = tau * v
    r = 0.033 + 0.004 * cos(21 * a)
    return bootie + r * (sin(a) * X + cos(a) * F) + (0.01 - 0.081 * t) * Z


grid(8, 43, lambda t, v: (stocking(t, v), w, (t, v)), sock, True)
for i in range(3):
    tube(lambda v: stocking(0.041 + 0.079 * i, v), 0.0031, w, rib, 29, 5)
q = bootie - 0.083 * Z + 0.017 * X
oval(q, 0.063 * X, 0.037 * Y, 0.031 * Z, sock, w, 21, 12)
ring(q - 0.021 * Z, 0.055 * X, 0.032 * Y, 0.005, w, rib, 24, 5)
for j in range(8):
    tube(
        lambda t: q
        + 0.059 * (sin(pi * (t - 0.5)) * X)
        + (0.031 * cos(pi * (t - 0.5)) + 0.002 * sin(37 * t)) * F
        + (0.011 - 0.003 * j) * Z,
        0.0016,
        w,
        rib,
        17,
        4,
    )
# The Gate flares from a cold ring. Paired leaves close on the beat.
c = threshold
w = group("Gate")
p = c + 0.416 * Z
for r, m in [(0.369, fire), (0.403, stone), (0.438, coal)]:
    tube(arch(p, r), 0.017, w, m, 28, 7)
for s in sides:
    arc([c + 0.41 * s * X, p + 0.41 * s * X], 0.029, w, stone, 11, 7)
    arc([c + 0.397 * s * X + 0.02 * F, p + 0.397 * s * X + 0.02 * F], 0.012, w, fire)
    for j in range(6):
        q = c + 0.391 * s * X + 0.072 * j * Z
        ring(q, 0.043 * X, 0.044 * Y, 0.007, w, coal, 12, 5)
    door = group(f"Door.{s}")
    for j in range(6):
        x = s * (0.023 + 0.063 * j)
        q = c + x * X
        top = q + (0.416 + sqrt(0.359**2 - x * x)) * Z
        arc([q, top], 0.027, door, coal if j % 3 else fire, 9, 7)
    for z in [0.119, 0.373]:
        arc(
            [
                c + 0.367 * s * X + 0.033 * F + z * Z,
                c + 0.031 * s * X + 0.033 * F + z * Z,
            ],
            0.017,
            door,
            stone,
        )
for j in range(24):
    a = j * tau / 24
    d = sin(a) * X + cos(a) * Y
    arc(
        [c + 0.191 * d, c + 0.314 * d + rand(0.043, 0.154) * Z],
        lambda t: 0.013 * (1.011 - t),
        w,
        fire,
        4,
        4,
    )
ring(c, 0.424 * X, 0.424 * Y, 0.013, w, fire, 29, 6)

mesh.finish("Last week")
counts = dict(Idle=127, Move=52, Attack=93, Hit=29, Victory=109, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 93, b / 93, c / 93, d / 93)

    walk = float(name == "Move")
    trace = beat("Idle", 0.047, 0.236, 0.457, 0.871)
    press = beat("Idle", 0.297, 0.431, 0.563, 0.79)
    listen = cue(1, 14, 19, 31)
    rise = cue(12, 27, 34, 44)
    draw = cue(21, 39, 42, 49)
    close = cue(37, 46, 52, 73)
    stagger = cue(51, 67, 70, 91)
    knock = beat("Hit", 0.019, 0.167, 0.286, 0.731)
    catch = beat("Hit", 0.234, 0.484, 0.557, 0.969)
    recognise = beat("Victory", 0.061, 0.293, 0.753, 0.931)
    lift = beat("Victory", 0.237, 0.432, 0.619, 0.817)
    grieve = beat("Yield", 0.039, 0.64)
    fall = beat("Yield", 0.316, 0.961)
    shift = V(
        (
            0.023 * sin(p)
            + 0.053 * walk * cos(p)
            - 0.042 * trace
            - 0.123 * listen
            + 0.117 * rise
            - 0.054 * close
            + 0.087 * knock
            - 0.081 * fall,
            0.014 * cos(p)
            + 0.051 * listen
            - 0.034 * rise
            - 0.091 * draw
            - 0.178 * close
            + 0.051 * stagger
            + 0.121 * knock
            - 0.082 * fall,
            -0.021
            + 0.012 * sin(p)
            - 0.037 * walk
            - 0.018 * walk * cos(2 * p)
            - 0.053 * listen
            - 0.024 * draw
            - 0.068 * close
            - 0.091 * knock
            - 0.046 * catch
            - 0.101 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.183 * cos(phase) * Y + 0.151 * max(0, sin(phase)) ** 2 * Z)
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
        0.031 * sin(p)
        + 0.149 * walk * cos(p)
        - 0.171 * trace
        - 0.229 * listen
        + 0.286 * rise
        - 0.141 * draw
        - 0.276 * close
        + 0.177 * knock
        - 0.17 * recognise
        - 0.194 * fall,
    ) @ Q(
        X,
        0.027 * cos(p)
        + 0.078 * walk
        + 0.074 * trace
        + 0.076 * listen
        - 0.141 * rise
        + 0.137 * draw
        + 0.181 * close
        - 0.241 * knock
        + 0.169 * catch
        - 0.089 * recognise
        + 0.261 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.089 * sin(p)
            - 0.189 * walk * cos(p)
            - 0.313 * trace
            + 0.231 * press
            - 0.369 * listen
            - 0.187 * rise
            + 0.249 * draw
            + 0.296 * close
            - 0.161 * knock
            - 0.297 * recognise
            + 0.241 * lift
            + 0.291 * fall,
        )
        @ Q(
            X,
            0.036 * cos(p)
            + 0.196 * trace
            - 0.119 * press
            + 0.171 * listen
            - 0.119 * rise
            + 0.123 * draw
            - 0.061 * close
            + 0.19 * stagger
            + 0.16 * catch
            + 0.239 * recognise
            - 0.387 * lift
            + 0.316 * fall,
        )
        @ Q(
            Y,
            -0.183
            + 0.051 * sin(p)
            + 0.096 * trace
            + 0.226 * press
            + 0.114 * listen
            + 0.214 * rise
            + 0.093 * close
            - 0.139 * knock
            - 0.167 * recognise
            + 0.017 * fall,
        ),
    )
    key(
        "Wicker",
        Q(
            X,
            -0.037
            + 0.071 * cos(p)
            + 0.073 * walk * sin(2 * p)
            + 0.097 * rise
            - 0.073 * close
            + 0.127 * knock
            - 0.113 * grieve,
        )
        @ Q(Y, 0.044 * sin(p) + 0.059 * walk - 0.103 * listen + 0.076 * close),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.019 * sin(p)
                    + 0.157 * trace
                    + 0.103 * press
                    + 0.174 * listen
                    - 0.123 * rise
                    + 0.101 * draw
                    + 0.167 * close
                    + 0.129 * knock
                    + 0.106 * recognise
                    + 0.117 * lift
                    + 0.249 * fall,
                    0.063 * walk * cos(p)
                    - 0.069 * trace
                    + 0.064 * press
                    - 0.061 * listen
                    + 0.148 * rise
                    - 0.061 * close
                    + 0.083 * knock
                    - 0.079 * recognise
                    - 0.121 * lift
                    - 0.051 * fall,
                    0.021 * cos(p)
                    - 0.163 * walk
                    + 0.091 * trace
                    - 0.111 * press
                    + 0.097 * listen
                    + 0.171 * rise
                    - 0.193 * draw
                    - 0.131 * close
                    - 0.233 * knock
                    + 0.118 * recognise
                    + 0.146 * lift
                    - 0.316 * grieve
                    - 0.07 * fall,
                )
            )
            rot = Q(
                Y,
                0.076 * sin(p)
                + 0.161 * trace
                - 0.341 * press
                + 0.167 * listen
                + 0.219 * rise
                - 0.297 * close
                + 0.311 * knock
                + 0.216 * recognise
                + 0.113 * lift
                - 0.419 * grieve,
            ) @ Q(
                X,
                0.029 * cos(p)
                + 0.318 * trace
                - 0.127 * listen
                - 0.214 * rise
                + 0.239 * close
                + 0.147 * knock
                - 0.213 * lift
                + 0.391 * fall,
            )
        else:
            goal = h + V(
                (
                    0.024 * cos(p)
                    + 0.089 * walk
                    + 0.039 * trace
                    + 0.096 * listen
                    + 0.114 * rise
                    - 0.291 * draw
                    - 0.107 * close
                    + 0.159 * stagger
                    + 0.077 * knock
                    + 0.139 * recognise
                    + 0.157 * fall,
                    -0.143 * walk * cos(p)
                    + 0.067 * trace
                    + 0.161 * listen
                    - 0.061 * rise
                    - 0.371 * draw
                    - 0.229 * close
                    + 0.168 * stagger
                    - 0.107 * knock
                    + 0.067 * recognise
                    - 0.083 * fall,
                    0.018 * sin(p)
                    + 0.117 * walk
                    + 0.06 * trace
                    + 0.087 * listen
                    + 0.329 * rise
                    + 0.284 * draw
                    + 0.114 * close
                    + 0.074 * stagger
                    + 0.136 * knock
                    + 0.086 * catch
                    + 0.078 * recognise
                    + 0.113 * grieve,
                )
            )
            rot = Q(
                Y,
                -0.036
                + 0.048 * cos(p)
                + 0.163 * walk
                - 0.126 * listen
                - 0.593 * rise
                + 0.286 * draw
                + 0.283 * close
                - 0.138 * stagger
                + 0.331 * knock
                - 0.148 * lift
                - 0.184 * fall,
            ) @ Q(
                X,
                0.039 * sin(p)
                + 0.109 * walk
                + 0.041 * listen
                - 0.251 * rise
                - 1.081 * draw
                - 0.734 * close
                + 0.163 * stagger
                + 0.331 * knock
                - 0.117 * recognise
                - 0.131 * grieve,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.677 * s * X + 0.171 * Y - 0.763 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key(
            f"Cuff.{s}",
            Q(
                X,
                0.019 * sin(2 * p + s)
                + 0.047 * walk
                - 0.051 * draw
                + 0.049 * knock
                - 0.031 * fall,
            ),
        )
    key(
        "Wool",
        Q(
            X,
            0.096 * cos(p)
            + 0.137 * walk
            - 0.121 * listen
            + 0.297 * rise
            - 0.231 * close
            + 0.263 * knock
            - 0.217 * lift
            - 0.241 * fall,
        ),
    )
    key("Ashwood")
    key("Gate", Q(), -shift)
    b = rig.pose.bones["Gate"]
    b.scale = (0.0002 + 0.9998 * cue(23, 36, 53, 69),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s in sides:
        key(f"Door.{s}", Q(Z, -s * 1.394 * cue(11, 25, 37, 46)))


bake(rig, tuple(counts.values()), pose)
