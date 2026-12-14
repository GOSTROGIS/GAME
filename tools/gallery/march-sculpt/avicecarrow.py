"""Avice Carrow • Night orderly. Blender 4.3 -- model.glb."""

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
    "Avice Carrow", bpy.data.armatures.new("Two sleepers")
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
rng = random.Random(955224)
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
    elbow = V((s * 0.463, -0.049, 1.394))
    wrist = V((-0.562, -0.342, 1.692)) if s < 0 else V((0.544, -0.286, 1.063))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    t = wrist + 0.079 * F
    joint(f"Lamp.{s}", t, t - 0.427 * Z, f"Hand.{s}")
    joint(f"Wick.{s}", t - 0.417 * Z, t - 0.318 * Z, f"Lamp.{s}")
    c = V((s * 0.325, -2.046, 0.046))
    joint(f"Vigil.{s}", c, c + 0.361 * Z, "Root")
waistHook = V((0.164, -0.209, 1.224))
joint("Keys", waistHook, waistHook - 0.238 * Z, "Root")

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
    Path(__file__).resolve().parents[3]
    / "site/factions/order_of_the_last_bed/avice_carrow.png"
)
panel = mesh.front = paint(
    "Pearl ward", painting if painting.is_file() else Path("avice_carrow.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.193, 0.074, 0.038), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.013, 0.007, 0.009), rough=0.631)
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
    (-281, 0.1, -119, 0.1),
    (-266, 41, -127, 56),
    (-244, 82, -106, 96),
    (-211, 119, -67, 139),
    (-172, 146, -32, 171),
    (-127, 157, -12, 191),
    (-78, 179, -4, 211),
    (-41, 182, 3, 216),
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
        + 39 * g(x + s * 3, z + 44, 26, 51)
        + 41 * g(x, z + 78, 29, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 6 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 2.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 21 * g(x - 34, z - 49, 29, 17)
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


tone = np.random.default_rng(17869).normal(0.969, 0.048, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.46, 0.282, 0.182]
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
im = bpy.data.images.new("Avice • White cut", width=W, height=D)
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
            -3 + 8 * u + f * (-14 + 26 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Walnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Avice iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.536) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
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
    if s > 0:
        tube(
            lambda t: facepos(78 + 6 * t, 18 + 78 * t, 3),
            lambda t: 0.0021 * sin(pi * t) ** 0.46,
            H,
            linen,
            21,
            6,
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
        if s == 1 and 51 < x < 92:
            continue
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
rgba[:, :, :3] = np.array([0.384, 0.201, 0.166]) + grad * np.array(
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
for s in sides:
    tube(
        lambda t: facepos(s * (51 + 47 * t), -14 - 3 * sin(t * pi), 3),
        lambda t: 0.00059 * sin(pi * t),
        H,
        glass,
        14,
        4,
    )
    bead(pt(s * 195, 17, -163), 0.009, H, pearl)
oval(head + 0.041 * Y + 0.062 * Z, 0.108 * X, 0.111 * Y, 0.105 * Z, hair, H, 24, 18)
oval(head + 0.104 * Y - 0.013 * Z, 0.094 * X, 0.073 * Y, 0.101 * Z, hair, H, 19, 15)
bun = head + 0.051 * Y + 0.171 * Z
oval(bun, 0.101 * X, 0.099 * Y, 0.074 * Z, hair, H, 24, 15)
for i in range(23):
    a = tau * i / 23

    def coil(t):
        b = a + 9 * t
        return (
            bun
            + 0.098 * (sin(a) * X + cos(a) * Y)
            + 0.021 * cos(b) * Y
            + 0.021 * sin(b) * X
            + (0.061 - 0.127 * t) * Z
        )

    tube(coil, 0.011, H, hair if i % 4 else fold, 14, 5)
for s in sides:
    for i in range(26):
        p = head + V((s * rand(0.041, 0.091), rand(-0.064, -0.031), rand(0.106, 0.156)))
        q = head + V((s * rand(0.091, 0.113), rand(-0.037, 0.041), rand(0.023, 0.049)))
        end = head + V(
            (s * rand(0.093, 0.116), rand(0.003, 0.096), rand(-0.152, -0.036))
        )

        def lock(t):
            b = 26 * t + i
            return path([p, q, end], t) + 0.013 * sin(b) * X + 0.012 * cos(b) * Y

        tube(lock, lambda t: 0.009 * (1.039 - t), H, hair if i % 4 else fold, 31, 5)
    for i in range(3):
        v = s * sin(0.691 + 0.397 * i) * X + cos(0.691 + 0.397 * i) * Z
        p = bun + 0.139 * v
        arc([p, p - 0.076 * v], 0.0027, H, brass)
        bead(p, 0.009, H, pearl)

    def sash(t):
        a = pi * t
        return (
            head
            + s * 0.115 * sin(a) * X
            + 0.119 * cos(a) * F
            + (0.091 + 0.051 * cos(a) + 0.021 * sin(2 * a) * s) * Z
        )

    for j in range(-2, 3):
        tube(
            lambda t: sash(t) + j * 0.006 * Z, 0.008, H, wine if j == 1 else plum, 34, 6
        )
oval(head + 0.121 * F + 0.142 * Z, 0.021 * X, 0.012 * Y, 0.026 * Z, plum, H, 16, 9)
bead(head + 0.134 * F + 0.142 * Z, 0.009, H, pearl)


# Plum velvet under three tiers of brushed pearl linen.
def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.449, 0.386, 0.226),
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
    r = (0.023 * sin(17 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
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
        uv(428 + 29 * sin(tau * v), 1211 - 367 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    plum,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, plum, 46, 7)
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
for j in range(4):
    tube(lambda v: gown(0.552 + j * 0.011, tau * v, 0.019), 0.0137, waist, linen, 59, 8)
oval(V((0.068, -0.225, 1.266)), 0.034 * X, 0.037 * Y, 0.043 * Z, linen, waist)
for s in sides:

    def tie(t, v):
        u = 0.566 - (0.397 if s < 0 else 0.321) * t + 0.027 * v * t
        a = (
            0.291 * (1 - t)
            + (0.051 + 0.563 * t) * s
            + 0.303 * (v - 0.5)
            + 0.031 * sin(11 * t)
        )
        return gown(u, a, 0.049 + 0.011 * sin(9 * v + 4 * t)), gw(u, a)

    grid(26, 14, lambda t, v: (*tie(t, v), uv(354 + 11 * v, 360 + 71 * t)), panel)
    for v in [0, 0.091, 0.925, 1]:
        tube(
            lambda t: tie(t, v)[0],
            0.0028,
            lambda t: tie(t, v)[1],
            gilt if v in [0, 1] else linen,
            31,
            5,
        )
kw = group("Keys")
ring(waistHook - 0.033 * Z, 0.036 * X, 0.038 * Z, 0.0047, kw, brass)
arc([waistHook, waistHook + 0.039 * Z + 0.027 * Y], 0.009, waist, tar)
for i in range(3):
    a = (i - 1) * 0.47
    d = -cos(a) * Z + sin(a) * X
    e = cos(a) * X + sin(a) * Z
    p = waistHook - 0.033 * Z + 0.047 * d
    q = p + (0.096 + 0.021 * cos(3 * a)) * d + 0.061 * F
    ring(p, 0.013 * X, 0.015 * Z, 0.0038, kw, gilt, 13)
    arc([p + 0.013 * d, q], 0.0053, kw, brass)
    for j in [0, 0.014]:
        b = q - j * d
        arc([b, b + 0.017 * e], 0.005, kw, gilt)
# Gather a radial pleat into each of the stepped cape hems.
for row in range(3):

    def cape(t, v):
        a = v * tau
        u = t * (1 - 0.241 * row)
        r = 0.009 * sin(39 * a + u) + 0.004 * cos(53 * a) + row * 0.009
        x = 0.093 + 0.339 * u**0.721 + r
        y = 0.107 + 0.197 * u**0.634 + r
        z = (
            1.779
            - 0.413 * u**1.56
            + 0.014 * row
            + 0.132 * max(0, -sin(a)) ** 4 * u
            - 0.024 * cos(a)
        )
        z += 0.146 * max(0, cos(a)) ** 19 * u**1.018 + 0.008 * sin(39 * a) * u
        return x * sin(a) * X + y * cos(a) * F + z * Z

    def cw(t, v):
        a = tau * v
        return mix(
            "Chest",
            "Arm." + str(1 if sin(a) > 0 else -1),
            abs(sin(a)) ** 4 * t**2 * (0.68 - 0.211 * row),
        )

    grid(
        16,
        161,
        lambda t, v: (cape(t, v), cw(t, v), uv(351 + 27 * sin(75 * v), 259 + t * 133)),
        panel,
    )
    for t in [0.95, 1]:
        tube(
            lambda v: cape(t, v),
            0.0037 if t == 0.95 else 0.006,
            lambda v: cw(t, v),
            gilt if t == 0.95 else linen,
            163,
            5,
        )
    for i in range(21):
        tube(lambda t: cape(t, i / 21), 0.0015, lambda t: cw(t, i / 21), linen, 14, 4)
p = V((0, -0.264, 1.613))
ring(p + 0.041 * Z, 0.026 * X, 0.025 * Z, 0.006, torso, gilt)
for s in sides:
    c = p + s * 0.039 * X
    oval(c, 0.047 * X, 0.023 * Y, 0.025 * Z, brass, torso, 17, 9)
    for j in sides:
        for k in sides:
            bead(c + 0.039 * j * X + 0.019 * k * Z, 0.006, torso, gilt)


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
        lambda u, v: (boot(u, v), shoe, uv(447 + 21 * sin(tau * v), 1471 - u * 89)),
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
        [0.094, 0.097, 0.101, 0.087, 0.079, 0.069, 0.059, 0.046, 0.039],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (342, 713))
    for j in range(11):
        u = 0.321 + j * 0.058
        tube(
            lambda v: sleeve(u + 0.014 * sin(v * tau * 2 + j), v),
            0.009,
            sw(u),
            wine if j % 3 else plum,
            29,
            6,
        )
    tube(lambda v: sleeve(0.946, v), 0.006, sw(0.946), brass, 28, 6)
    w = group(f"Hand.{s}")
    oval(h + 0.029 * F, 0.042 * X, 0.061 * Y, 0.041 * Z, skin, w, 17, 11)
    c = h + 0.079 * F
    for j in range(4):
        p = c + 0.022 * s * (j - 1.5) * X - 0.002 * (j - 1.5) ** 2 * Z
        pts = [
            p + 0.04 * Y + 0.016 * Z,
            p + 0.032 * Z,
            p + 0.028 * F + 0.019 * Z,
            p + 0.029 * F - 0.011 * Z,
            p + 0.004 * F - 0.019 * Z,
        ]
        arc(pts, lambda t: 0.0131 - 0.0038 * t, w, skin, 15, 7)
        oval(pts[3] + 0.009 * F, 0.007 * X, 0.0017 * Y, 0.0081 * Z, nail, w, 9, 5)
    arc(
        [
            h - 0.029 * s * X,
            c - 0.051 * s * X + 0.023 * Z,
            c - 0.023 * s * X + 0.033 * F + 0.024 * Z,
        ],
        lambda t: 0.017 - 0.006 * t,
        w,
        skin,
    )
    lw = group(f"Lamp.{s}")
    fire = warm if s < 0 else cold
    ring(c - 0.066 * Z, 0.061 * X, 0.066 * Z, 0.0051, lw, brass)
    base = c - 0.433 * Z

    def cage(t, v):
        r, z = profile(
            [
                (0.012, 0.382),
                (0.017, 0.341),
                (0.036, 0.336),
                (0.031, 0.321),
                (0.056, 0.291),
                (0.106, 0.257),
                (0.091, 0.241),
            ],
            t,
        )
        return base + r * (sin(v * tau) * X + cos(v * tau) * Y) + z * Z

    grid(11, 12, lambda t, v: (cage(t, v), lw, (t, v)), brass)
    for z, r in [(0, 0.104), (0.028, 0.09), (0.246, 0.101), (0.315, 0.041)]:
        p = base + z * Z
        ring(p, r * X, r * Y, 0.007, lw, gilt, 6, 6)
        oval(p, r * X, r * Y, 0.011 * Z, charcoal, lw, 12, 6)
    for j in range(6):
        a = tau * j / 6
        d = sin(a) * X + cos(a) * Y
        e = cos(a) * X - sin(a) * Y
        p = base + d * 0.091
        arc([p - 0.014 * Z, p + 0.248 * Z], 0.008, lw, brass)
        bead(p - 0.016 * Z, 0.011, lw, gilt)
        arc(
            [
                p + 0.187 * Z,
                p - 0.008 * d + 0.031 * e + 0.221 * Z,
                p - 0.022 * d + 0.039 * e + 0.232 * Z,
            ],
            0.004,
            lw,
            gilt,
        )
    oval(base + 0.064 * Z, 0.036 * X, 0.036 * Y, 0.062 * Z, linen, lw, 17, 8)
    flame = group(f"Wick.{s}")
    tube(
        lambda t: base + (0.096 + 0.121 * t) * Z + 0.012 * sin(6 * t) * X,
        lambda t: 0.022 * (1.16 - t) * sin(t * pi) ** 0.39,
        flame,
        fire,
        17,
        8,
    )
    for i in range(4):
        tube(
            lambda t: base
            + (0.113 + 0.083 * t) * Z
            + 0.027 * (1 - t) * (sin(i * 1.57 + 5 * t) * X + cos(i * 1.57 + 5 * t) * Y),
            lambda t: 0.004 * sin(pi * t),
            flame,
            fire,
            13,
            5,
        )

# Two bedside pools, their high and low flames tracing separate pointed arches.
for s in sides:
    w = group(f"Vigil.{s}")
    mat = warm if s < 0 else cold
    p = V((s * 0.325, -2.046, 0.046))
    for r in [0.294, 0.407, 0.457]:
        ring(p, r * X, r * Y, 0.0063, w, mat, 41, 5)
    for i in range(11):
        a = tau * i / 11
        d = cos(a) * X + sin(a) * Y
        for j in sides:
            tube(
                lambda t: p
                + 0.403 * (cos(a + 0.284 * j * t) * X + sin(a + 0.284 * j * t) * Y)
                + (0.087 * t + 0.143 * t**2) * Z,
                lambda t: 0.007 * (1 - 0.89 * t),
                w,
                mat,
                13,
                5,
            )
        r = rand(0.107, 0.314)
        height = rand(0.366, 0.811)
        tube(
            lambda t: p + d * (r * (1 - t) ** 2 + 0.019 * sin(t * 8)) + height * t * Z,
            lambda t: 0.019 * (1 - t),
            w,
            mat,
            17,
            6,
        )
        for j in range(5):
            bead(
                p + d * rand(0.137, 0.427) + rand(0.037, 0.751) * Z,
                rand(0.003, 0.013),
                w,
                mat,
            )

mesh.finish("Two sleepers")
counts = dict(Idle=119, Move=53, Attack=96, Hit=28, Victory=111, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 96, b / 96, c / 96, d / 96)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(1, 13, 16, 27)
    rise = cue(12, 24, 27, 37)
    draw = cue(21, 38, 40, 47)
    close = cue(37, 51, 54, 68)
    stagger = cue(51, 66, 72, 93)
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
            - 0.098 * draw
            + 0.118 * close
            + 0.07 * knock
            - 0.069 * fall,
            0.011 * cos(p)
            + 0.049 * listen
            + 0.059 * rise
            - 0.197 * draw
            - 0.189 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.069 * draw
            - 0.072 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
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
        0.029 * sin(p)
        + 0.133 * walk * cos(p)
        + 0.143 * trace
        - 0.149 * press
        - 0.296 * listen
        - 0.407 * rise
        + 0.311 * draw
        - 0.364 * close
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
        + 0.191 * draw
        + 0.161 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.249 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.499 * trace
            + 0.503 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.248 * draw
            + 0.217 * close
            + 0.413 * knock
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
            + 0.364 * fall,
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
            - 0.121 * recognise
            + 0.197 * fall,
        ),
    )
    key(
        "Keys",
        Q(
            Y,
            0.071 * cos(2 * p)
            + 0.166 * walk * sin(p)
            + 0.197 * draw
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
        goal = h + V(
            (
                s
                * (
                    0.032 * cos(p)
                    + 0.063 * walk
                    - 0.164 * tip
                    - 0.117 * listen
                    + 0.086 * rise
                    - 0.303 * lead
                    + 0.132 * back
                    + 0.086 * stagger
                    + 0.137 * knock
                    - 0.079 * recognise
                    - 0.213 * lift
                    + 0.061 * fall
                ),
                0.113 * s * walk * cos(p)
                - 0.162 * tip
                - 0.176 * listen
                + 0.178 * rise
                - 0.349 * lead
                + 0.143 * back
                - 0.051 * stagger
                + 0.127 * knock
                - 0.132 * catch
                - 0.083 * recognise
                - 0.269 * lift
                + 0.081 * fall,
                0.029 * sin(p + s)
                + 0.142 * s * walk
                + (0.338 if low else -0.019) * tip
                + (0.246 if low else -0.298) * listen
                + 0.249 * rise
                + (0.37 if low else -0.283) * lead
                + (0.352 if low else -0.147) * back
                - 0.069 * stagger
                + 0.086 * s * knock
                + 0.169 * catch
                + (0.639 if low else 0.081) * recognise
                + 0.184 * lift
                - (0.073 if low else 0.543) * grieve
                - 0.045 * fall,
            )
        )
        rot = Q(
            Y,
            s
            * (
                0.044 * sin(p)
                - 0.21 * tip
                + 0.137 * lead
                - 0.163 * back
                + 0.174 * knock
            ),
        ) @ Q(
            X,
            0.04 * cos(p)
            + 0.133 * walk
            + 0.224 * listen
            - 0.193 * rise
            + 0.238 * lead
            - 0.193 * recognise
            + 0.17 * fall,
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
        pendulum = Q(
            X,
            0.064 * cos(p + s)
            + 0.196 * s * walk * sin(p)
            + 0.091 * tip
            + 0.197 * listen
            - 0.197 * rise
            - 0.836 * lead
            + 0.104 * back
            + 0.261 * knock
            - 0.217 * catch
            - 0.256 * recognise
            - 0.241 * fall,
        ) @ Q(
            Y,
            -s * (0.056 + 0.047 * sin(p) + 0.109 * walk + 0.139 * lead + 0.166 * fall),
        )
        key(f"Lamp.{s}", rot.inverted() @ pendulum)
        key(
            f"Wick.{s}",
            pendulum.inverted() @ Q(X, 0.089 * sin(6 * p + s) - 0.216 * lead),
        )
        n = f"Vigil.{s}"
        key(n, Q(), -shift)
        b = rig.pose.bones[n]
        f = 52 if low else 39
        b.scale = (0.0002 + 0.9998 * cue(f - 7, f, f + 4, f + 17),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
