"""Wilma Gale • Mess steward. Blender 4.3 -- model.glb."""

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
    "Wilma Gale", bpy.data.armatures.new("Stay of sentence")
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
rng = random.Random(311589)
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
    ankle = V((s * 0.214, 0.003 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.312, 0, 1.631))
    elbow = V((s * 0.516, -0.049, 1.341))
    wrist = V((-0.531, -0.434, 1.572)) if s < 0 else V((0.574, -0.331, 1.374))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.231 * s * X, root + 0.381 * s * X - 0.571 * Z, "Root")
    t = wrist + 0.083 * F + 0.036 * Z
    joint("Tray" if s > 0 else "Ladle", t, t + 0.127 * Z, f"Hand.{s}")
c = V((0, -2.088, 0.041))
joint("Boil", c, c + 0.312 * Z, "Root")
waistHook = V((0.039, -0.337, 1.103))
joint("Keys", waistHook, waistHook - 0.266 * Z, "Root")
c = V((-0.208, -0.274, 1.129))
joint("Garlic", c, c - 0.237 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/bitter_guard/wilma_gale.png"
)
panel = mesh.front = paint(
    "Mustard wool", painting if painting.is_file() else Path("wilma_gale.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.117, 0.043, 0.017), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sloe", (0.057, 0.038, 0.029), rough=0.631)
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
nail = finish("Shell", (0.211, 0.093, 0.052), rough=0.611)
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
plum = finish("Prison indigo", (0.033, 0.026, 0.051), rough=0.896)
wine = finish("Mustard", (0.396, 0.139, 0.009), rough=0.638)
warm = finish("Coal fire", (0.988, 0.395, 0.041), 0.017, 0.571, 2.281)
cold = finish("Steam", (0.992, 0.838, 0.656), 0.017, 0.501, 2.281)
bright = finish("Unblemished", (0.817, 0.796, 0.714), 0.819, 0.174, 0.229)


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
mm = 0.000611


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 79, -128, 56),
    (-244, 129, -113, 96),
    (-211, 151, -67, 139),
    (-172, 184, -32, 171),
    (-127, 191, -12, 191),
    (-78, 179, -4, 211),
    (-41, 201, 3, 216),
    (0, 192, 6, 217),
    (57, 183, 7, 217),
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
        + 41 * g(x, z + 78, 41, 26)
    )
    f -= 37 * g(x - 43, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 5 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 9 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 4.7 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 24 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    f -= 17 * g(x - 116, z + 129, 59, 56)
    f += 8 * g(x - 54 + (z + 108) * 0.613, z + 161, 7, 49)
    return f + 1 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(711903).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.361 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.215 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.345, 0.154, 0.069]
pix[:, :, 0] += 0.017 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Burnt umber", (0.119, 0.041, 0.018), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Wilma • Kitchen smoke", width=W, height=D)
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
            1 - 8 * u + f * (-13 + 26 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Mahogany " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Wilma iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.556) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 9.111
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.139 + tint, 0.047 + tint, 0.016 + tint)
                        if r <= 16
                        else (0.587, 0.173, 0.138)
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
        lambda t: facepos(s * (16 + 29 * t), -101 + 5 * t + 7 * sin(pi * t), 3),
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
    tube(
        lambda t: aperture(t, 0.029) + 0.001 * F,
        lambda t: 0.00143 * sin(pi * t) ** 0.39,
        H,
        blush,
        26,
        5,
    )
    for j in range(3):
        tube(
            lambda t: aperture(
                0.979 - 0.171 * t, 0.169 + 0.206 * j + 0.079 * sin(6 * t)
            )
            + 0.0007 * F,
            lambda t: 0.00054 * (1 - t),
            H,
            blush,
            14,
            4,
        )
    for j in range(2):
        tube(
            lambda t: facepos(s * (37 + 68 * t), -27 - 11 * j - 7 * sin(t * pi), 1.4),
            lambda t: 0.00123 * sin(pi * t),
            H,
            fold,
            17,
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
        z = 47 + 22 * sin(i * pi / 23) + s * 2 - 0.78 * i + rand(-3, 3)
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
    x = 183 * (u - 0.5)
    z = (
        -154
        - 3 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((21 if k else -27) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.163, 0.069, 0.026]) + grad * np.array(
    [-0.047, -0.091, -0.037]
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
oval(head + 0.041 * Y + 0.072 * Z, 0.126 * X, 0.134 * Y, 0.121 * Z, white, H, 27, 17)
bun = head + 0.127 * Y + 0.169 * Z
oval(bun, 0.093 * X, 0.082 * Y, 0.089 * Z, ash, H, 21, 14)
for j in range(26):
    a = tau * j / 26

    def coil(t):
        b = a + 3 * t
        return (
            bun
            + 0.096 * sin(pi * t) * (cos(b) * X + sin(b) * Y)
            + 0.089 * cos(pi * t) * Z
        )

    tube(
        coil, lambda t: 0.0087 * sin(pi * t) ** 0.43, H, white if j % 3 else ash, 23, 5
    )
for s in sides:
    for i in range(28):
        p = head + V((s * rand(0.004, 0.071), rand(-0.071, 0.011), rand(0.104, 0.151)))
        q = head + V((s * rand(0.098, 0.136), rand(-0.091, -0.024), rand(0.047, 0.113)))
        end = head + V(
            (s * rand(0.109, 0.152), rand(-0.047, 0.063), rand(-0.109, -0.003))
        )

        def lock(t):
            b = i + (22 + i) * t
            return path([p, q, end], t) + 0.004 * sin(b) * X + 0.004 * cos(b) * Y

        tube(lock, lambda t: 0.0071 * (1.023 - t), H, white if i % 4 else ash, 33, 5)
        tube(lambda t: lock(t) + 0.009 * F + 0.007 * s * X, 0.0012, H, scour, 34, 4)
    bead(head + 0.118 * s * X + 0.025 * F - 0.069 * Z, 0.013, H, gilt)
    for j in range(5):

        def wrap(t):
            a = pi * t
            r = 0.142 + 0.012 * sin(7 * t + j)
            return (
                head
                + r * sin(a) * s * X
                + r * cos(a) * F
                + (0.089 + 0.014 * j - 0.162 * t + 0.029 * sin(a * 2 + 0.62 * s)) * Z
            )

        tube(wrap, 0.022, H, plum if j % 3 else blue, 39, 8)

    def knot(t):
        a = pi * t
        return (
            head
            + 0.067 * sin(a) * s * X
            + (0.122 + 0.026 * cos(2 * a)) * F
            + (0.143 + 0.039 * sin(2 * a)) * Z
        )

    tube(knot, 0.026, H, plum, 19, 8)
oval(head + 0.129 * F + 0.157 * Z, 0.033 * X, 0.036 * Y, 0.042 * Z, blue, H, 19, 13)


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.481, 0.416, 0.302),
            (0.477, 0.426, 0.474),
            (0.438, 0.392, 0.719),
            (0.384, 0.319, 1.078),
            (0.343, 0.286, 1.249),
            (0.404, 0.319, 1.456),
            (0.348, 0.254, 1.591),
            (0.164, 0.169, 1.741),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.456:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.236))
    return mix("Root", "Chest", ease((t - 0.451) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(288 + 28 * sin(tau * v), 1026 - 193 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.014, torso, linen, 46, 7)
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
oval(head - 0.195 * Z, 0.123 * X, 0.135 * Y, 0.144 * Z, skin, torso, 23, 15)


def apron(t, v):
    a = (v - 0.5) * (1.576 + 0.311 * sin(pi * t))
    u = 0.071 + 0.422 * t + 0.077 * v * (1 - t)
    return gown(u, a, 0.021 + 0.008 * sin(5 * v + 17 * t)), gw(u, a)


grid(38, 41, lambda t, v: (*apron(t, v), uv(398 + 291 * v, 1087 - 461 * t)), panel)
for j in range(3):
    tube(lambda v: gown(0.488 + j * 0.011, v * tau, 0.036), 0.021, waist, scour, 51, 8)
for j in range(3):
    tube(
        lambda t: gown(0.469 + j * 0.007 + 0.027 * sin(t * tau), t * tau, 0.049),
        0.011,
        waist,
        tar,
        54,
        6,
    )
for s in sides:
    grid(
        29,
        7,
        lambda t, v: (
            gown(0.492 + 0.454 * t, s * (0.571 + 0.076 * v + 0.579 * t), 0.025),
            gw(0.492 + 0.454 * t, 0),
            uv(458 + 23 * v, 733 + 261 * t),
        ),
        panel,
    )
    p = V((0, 0.374, 1.18))
    tube(
        lambda t: p + 0.093 * s * sin(pi * t) * X + 0.043 * sin(2 * pi * t) * Z,
        0.021,
        waist,
        scour,
        23,
        6,
    )
    arc(
        [
            p,
            p + 0.049 * Y + 0.071 * s * X - 0.144 * Z,
            p + 0.095 * Y + 0.139 * s * X - 0.321 * Z,
        ],
        0.026,
        waist,
        scour,
        14,
        7,
    )


def pocket(t, v):
    a = (v - 0.5) * 0.386 + 0.302
    u = 0.253 + 0.119 * t + 0.008 * sin(4 * v) * t
    return gown(u, a, 0.047 + 0.021 * sin(v * pi)), gw(u, a)


grid(13, 13, lambda t, v: (*pocket(t, v), uv(593 + 79 * v, 907 - 128 * t)), panel)
tube(lambda t: pocket(1, t)[0], 0.007, lambda t: pocket(1, t)[1], reed, 16, 6)
for i in range(2):
    p = waistHook + 0.059 * F + 0.04 * i * X
    w = group("Keys")
    ring(p, 0.031 * X, 0.032 * Z, 0.007, w, brass)
    q = p - (0.152 + 0.064 * i) * Z
    arc(
        [p - 0.027 * Z, q, q + 0.027 * X, q + 0.021 * Z + 0.027 * X], 0.008, w, charcoal
    )
    arc([p + 0.043 * Z, p + 0.007 * Z], 0.011, w, tar)
for i in range(4):
    p = V((-0.208, -0.274, 1.129))
    w = group("Garlic")
    q = p + 0.023 * (-1) ** i * X + 0.157 * F - (0.131 + 0.052 * i) * Z
    arc([p, q + 0.049 * Z, q], 0.007, w, reed)
    for j in range(6):
        bead(q + 0.019 * (cos(j) * X + sin(j) * F), 0.023, w, scour if j % 3 else linen)
p = V((0.153, -0.309, 1.528))
oval(p, 0.027 * X, 0.013 * Y, 0.042 * Z, silver, torso, 19, 11)
arc([p, p - 0.121 * Z + 0.034 * X], 0.008, torso, silver)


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
        (plum if u < 0.636 else skin) if upper.startswith("Arm.") else panel,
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
        [0.137, 0.141, 0.139, 0.121, 0.107, 0.109, 0.101, 0.081, 0.073],
        lambda u, v: uv(354 + 24 * sin(tau * v), 1227 + 102 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(332 + 21 * sin(tau * v), 1422 - u * 68)),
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
        [0.142, 0.147, 0.139, 0.133, 0.126, 0.097, 0.082, 0.067, 0.049],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.138 * X, 0.137 * Y, 0.121 * Z, group(upper), (419, 408))
    w = group(f"Hand.{s}")
    c = h + 0.083 * F + 0.036 * Z
    for j in range(9):
        u = 0.154 + j * 0.061
        tube(
            lambda v: sleeve(u + 0.024 * sin(v * tau * 3 + j), v),
            0.021,
            sw(u),
            wine if j < 2 else plum if j < 7 else scour,
            31,
            6,
        )
    if s < 0:
        oval(
            h + 0.034 * F + 0.028 * Z, 0.054 * X, 0.054 * Y, 0.074 * Z, skin, w, 18, 11
        )
        for j in range(4):
            p = c + 0.027 * (j - 1.5) * Z
            pts = [
                p - 0.043 * X + 0.046 * Y,
                p - 0.056 * X,
                p - 0.026 * X + 0.033 * F + 0.008 * Z,
                p + 0.014 * X + 0.033 * F + 0.007 * Z,
                p + 0.032 * X + 0.009 * F,
            ]
            arc(pts, lambda t: 0.0163 - 0.003 * t, w, skin, 17, 7)
            bead(pts[3] + 0.011 * F, 0.007, w, nail)
        arc(
            [h + 0.03 * X, c + 0.039 * X + 0.037 * Y, c + 0.026 * X + 0.016 * Z],
            0.019,
            w,
            skin,
        )
        fl = group("Ladle")
        arc([c - 0.184 * Z, c + 0.229 * Z], 0.015, fl, bright, 7, 11)
        ring(c - 0.184 * Z, 0.018 * X, 0.018 * Z, 0.008, fl, bright)
        p = c + 0.321 * Z

        def scoop(u, v):
            a = u * pi / 2
            return (
                p
                + 0.099 * sin(a) * (X * cos(tau * v) + Z * sin(tau * v))
                + 0.069 * cos(a) * Y
            )

        grid(19, 41, lambda t, v: (scoop(t, v), fl, (t, v)), bright)
        ring(p, 0.099 * X, 0.099 * Z, 0.005, fl, bright, 41, 6)
    else:
        oval(h + 0.043 * F, 0.061 * X, 0.088 * Y, 0.033 * Z, skin, w, 19, 10)
        for j in range(4):
            p = c + 0.024 * (j - 1.5) * X
            pts = [
                p - 0.036 * Z + 0.037 * Y,
                p - 0.041 * Z + 0.056 * F,
                p - 0.029 * Z + 0.085 * F,
                p - 0.026 * X + 0.106 * F,
            ]
            arc(pts, lambda t: 0.0167 - 0.004 * t, w, skin, 16, 7)
            bead(pts[3] + 0.008 * F, 0.007, w, nail)
        arc(
            [
                h + 0.043 * X,
                c + 0.101 * X + 0.017 * Z,
                c + 0.112 * X + 0.046 * F + 0.063 * Z,
            ],
            0.016,
            w,
            skin,
        )
        bw = group("Tray")
        oval(c + 0.019 * Z, 0.172 * X, 0.172 * Y, 0.026 * Z, silver, bw, 33, 11)
        ring(c + 0.037 * Z, 0.171 * X, 0.171 * Y, 0.007, bw, iron, 41, 6)
        oval(c + 0.047 * Z, 0.137 * X, 0.137 * Y, 0.09 * Z, silver, bw, 37, 15)
        ring(c + 0.049 * Z, 0.136 * X, 0.136 * Y, 0.006, bw, brass, 41, 6)
        bead(c + 0.147 * Z, 0.017, bw, iron)
        ring(c + 0.154 * Z, 0.021 * X, 0.021 * Y, 0.006, bw, silver, 21, 6)

w = group("Boil")
c = V((0, -2.088, 0.041))
for r in [0.577, 0.46, 0.41]:
    ring(c, r * X, r * Y, 0.008, w, warm, 39, 5)
for j in range(21):
    a = j * tau / 21
    d = cos(a) * X + sin(a) * Y

    def boil(t):
        return (
            c
            + (0.113 + 0.399 * t) * d
            + (0.376 + 0.224 * sin(a * 6)) * sin(pi * t * 0.796) * Z
        )

    tube(boil, lambda t: 0.011 * (1.137 - t), w, warm, 21, 5)
    bead(boil(0.937), 0.023, w, cold)
    bead(boil(0.611) + 0.099 * Z, 0.013, w, cold)

mesh.finish("Stay of sentence")
counts = dict(Idle=126, Move=64, Attack=98, Hit=34, Victory=117, Yield=109)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    trace = beat("Idle", 0.071, 0.238, 0.304, 0.637)
    press = beat("Idle", 0.329, 0.627, 0.712, 0.933)
    listen = cue(4, 19, 23, 34)
    rise = cue(14, 32, 38, 48)
    draw = cue(35, 47, 51, 66)
    close = cue(48, 59, 65, 79)
    stagger = cue(65, 77, 82, 97)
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
            - 0.031 * close
            + 0.073 * stagger
            + 0.116 * knock
            - 0.077 * fall,
            -0.019
            + 0.009 * sin(p)
            - 0.033 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.037 * listen
            - 0.113 * draw
            - 0.031 * close
            - 0.079 * knock
            - 0.033 * catch
            - 0.088 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.163 * cos(phase) * Y + 0.123 * max(0, sin(phase)) ** 2 * Z)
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
        + 0.416 * draw
        + 0.079 * close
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
        + 0.264 * draw
        + 0.117 * close
        - 0.194 * knock
        + 0.167 * catch
        - 0.107 * recognise
        + 0.291 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.044 * cos(p)
            - 0.119 * walk * cos(p)
            - 0.318 * trace
            + 0.349 * press
            - 0.131 * listen
            + 0.307 * rise
            - 0.371 * draw
            + 0.071 * close
            + 0.413 * knock
            - 0.25 * recognise
            + 0.37 * lift
            - 0.173 * fall,
        )
        @ Q(
            X,
            -0.117
            + 0.074 * sin(p)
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
            + 0.257 * fall,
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
            0.331
            + 0.034 * sin(p)
            + 0.111 * walk
            + 0.121 * draw
            + 0.11 * close
            + 0.126 * fall,
        ),
    )
    key(
        "Garlic",
        Q(X, 0.379 + 0.067 * cos(p) + 0.186 * walk + 0.139 * draw + 0.244 * fall)
        @ Q(Y, 0.133 * sin(p) + 0.184 * walk * cos(p) - 0.177 * draw + 0.126 * close),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.033 * cos(p)
                    + 0.074 * walk
                    + 0.083 * trace
                    - 0.104 * press
                    - 0.087 * listen
                    - 0.231 * rise
                    + 0.286 * draw
                    + 0.094 * close
                    + 0.141 * knock
                    - 0.264 * recognise
                    - 0.127 * lift
                    + 0.096 * fall,
                    -0.091 * walk * cos(p)
                    - 0.127 * press
                    - 0.149 * listen
                    - 0.241 * rise
                    + 0.141 * draw
                    + 0.043 * close
                    + 0.104 * knock
                    - 0.117 * catch
                    - 0.314 * recognise
                    - 0.117 * fall,
                    0.018 * sin(p)
                    + 0.069 * walk
                    + 0.199 * press
                    + 0.106 * listen
                    + 0.029 * rise
                    + 0.257 * draw
                    + 0.071 * close
                    + 0.087 * knock
                    + 0.166 * catch
                    + 0.102 * recognise
                    + 0.153 * lift
                    - 0.169 * grieve,
                )
            )
            tilt = Q(
                X,
                0.031 * cos(p)
                + 0.047 * walk * sin(p)
                + 0.071 * press
                + 0.083 * draw
                - 0.064 * knock
                + 0.043 * lift,
            )
        else:
            goal = h + V(
                (
                    -0.051 * walk
                    + 0.181 * trace
                    - 0.054 * press
                    + 0.114 * listen
                    - 0.157 * rise
                    + 0.493 * draw
                    + 0.016 * close
                    - 0.166 * knock
                    + 0.092 * recognise
                    + 0.142 * lift
                    - 0.103 * fall,
                    0.136 * walk * cos(p)
                    - 0.124 * trace
                    + 0.071 * listen
                    + 0.196 * rise
                    - 0.351 * draw
                    - 0.187 * close
                    + 0.094 * knock
                    + 0.191 * recognise
                    - 0.231 * lift
                    + 0.112 * grieve,
                    0.028 * cos(p)
                    - 0.219 * walk
                    + 0.047 * trace
                    - 0.264 * listen
                    + 0.329 * rise
                    - 0.274 * draw
                    - 0.167 * close
                    + 0.103 * stagger
                    + 0.192 * knock
                    + 0.257 * recognise
                    + 0.119 * lift
                    - 0.424 * grieve,
                )
            )
            tilt = Q(
                Y,
                -0.137
                + 0.076 * cos(p)
                + 0.329 * trace
                + 0.133 * draw
                + 0.411 * close
                - 0.316 * knock
                + 0.162 * lift,
            ) @ Q(
                X,
                0.109 * sin(p)
                + 0.413 * listen
                - 0.746 * rise
                + 1.774 * draw
                + 0.759 * close
                + 0.449 * knock
                + 1.011 * fall,
            )
        rot = Q(
            Y, s * (0.063 * sin(p) - 0.171 * press + 0.089 * knock - 0.101 * draw)
        ) @ Q(
            X,
            0.077 * cos(p)
            + 0.119 * walk
            + 0.171 * listen
            - 0.266 * rise
            + (0.033 if s > 0 else 0.784) * draw
            - 0.187 * recognise
            + 0.171 * fall,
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
        key("Tray" if s > 0 else "Ladle", rot.inverted() @ tilt)
    key("Boil", Q(), -shift)
    b = rig.pose.bones["Boil"]
    b.scale = (0.0002 + 0.9998 * cue(42, 48, 53, 67),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
