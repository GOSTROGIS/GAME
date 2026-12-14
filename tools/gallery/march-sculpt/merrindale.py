"""Merrin Dale • Maker of brass ounces. Blender 4.3 -- model.glb."""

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
    "Merrin Dale", bpy.data.armatures.new("Cinnamon proof")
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
rng = random.Random(662507)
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
    elbow = V((s * 0.449, 0.021, 1.373))
    wrist = V((-0.441, -0.313, 1.728)) if s < 0 else V((0.384, -0.39, 1.133))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.197 * s * X, root + 0.347 * s * X - 0.614 * Z, "Root")
    joint(f"Cuff.{s}", elbow, elbow + 0.15 * F, f"Forearm.{s}")
ounce = arms[-1][2] + 0.106 * F + 0.113 * Z + 0.087 * X
joint("Ounce", ounce, ounce + 0.087 * Z, "Hand.-1")
mould = arms[1][2] + 0.113 * F + 0.136 * Z
joint("Mould", mould, mould + 0.193 * Z, "Hand.1")
centre = V((0, -2.125, 0.046))
joint("Press", centre, centre + 0.316 * Z, "Root")
for j in range(3):
    p = V((-0.194 + 0.078 * j, -0.257, 1.191))
    joint(f"Scale.{j}", p, p - 0.169 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/pale_assize/merrin_dale.png"
)
panel = mesh.front = paint(
    "Sherry", painting if painting.is_file() else Path("merrin_dale.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Honey", (0.229, 0.106, 0.061), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Mahogany", (0.044, 0.013, 0.006), rough=0.631)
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
metal = finish("Burnished", (0.691, 0.354, 0.081), 0.733, 0.229)
yellow = finish("Gilt", (0.493, 0.207, 0.019), 0.709, 0.284)
rose = finish("Ransom", (0.983, 0.414, 0.049), 0.341, 0.472, 2.19)
brown = finish("Orchard", (0.057, 0.016, 0.006), rough=0.743)
cinnamon = finish("Quill", (0.217, 0.052, 0.018), rough=0.87)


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
mm = 0.000523


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -123, 0.1),
    (-266, 39, -129, 52),
    (-244, 73, -101, 94),
    (-211, 111, -64, 141),
    (-172, 137, -34, 173),
    (-127, 151, -14, 196),
    (-78, 169, -5, 209),
    (-41, 179, 3, 219),
    (0, 164, 6, 217),
    (57, 167, 7, 219),
    (113, 163, 15, 216),
    (166, 141, 21, 191),
    (212, 117, 27, 159),
    (264, 63, 32, 94),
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
    f -= 39 * g(x - 111, z + 66, 58, 44) + 13 * g(x - 76, z + 57, 41, 38)
    f += 19 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 39 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 78, 29, 26)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 13 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 6 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 4.1 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 21 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return (
        f
        + 13 * g(x - 147, z + 117, 32, 53)
        + (43 if s > 0 else 7) * g(x - 128, z + 117, 27, 39)
    )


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


tone = np.random.default_rng(7418).normal(0.969, 0.048, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.527, 0.331, 0.239]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(51):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Smoked cheeks", (0.195, 0.107, 0.071), rough=0.911)
pix[:, :, :3] *= (1 - 0.591 * np.exp(-(((x - 128) / 33) ** 2) - ((z + 119) / 38) ** 2))[
    :, :, None
]

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Merrin • Cinnamon ash", width=W, height=D)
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
            -8 + 13 * u + f * (-11 + 21 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Walnut " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Merrin iris " + str(s), width=192, height=64)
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
                        (0.224 + tint, 0.173 + tint, 0.064 + tint)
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
        z = 31 + 25 * sin(i * pi / 23) + s * 5 - 0.219 * i + rand(-3, 3)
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
    x = 159 * (u - 0.5)
    z = (
        -151
        + 9 * (2 * u - 1) ** 2
        + 16 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((13 if k else -16) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (8.1 + 4.9 * sin(pi * v) - 8.4 * v**3))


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
        lambda t: facepos(s * (52 + 43 * t), -14 + 6 * t - 4 * sin(t * pi), 3),
        lambda t: 0.00064 * sin(pi * t),
        H,
        glass,
        14,
        5,
    )
    bead(pt(s * 198, -1, -151), 0.007, H, brass)
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (26 + 79 * t), 78 + 19 * j + 4 * sin(7 * t) - 11 * t * t, 1.4
            ),
            lambda t: 0.00071 * sin(pi * t),
            H,
            blush,
            21,
            5,
        )
oval(head + 0.088 * Y + 0.019 * Z, 0.104 * X, 0.089 * Y, 0.136 * Z, hair, H, 26, 18)
oval(head + 0.038 * Y + 0.09 * Z, 0.106 * X, 0.111 * Y, 0.079 * Z, hair, H, 26, 18)
for s in sides:
    for j in range(31):
        p = head + V((s * rand(0.001, 0.084), rand(-0.081, -0.047), rand(0.099, 0.131)))
        q = head + V((s * rand(0.092, 0.103), rand(-0.053, -0.017), rand(0.017, 0.059)))
        end = head + V(
            (s * rand(0.097, 0.116), rand(0.017, 0.121), rand(-0.161, -0.047))
        )

        def wave(t):
            a = 17 * t + j
            return (
                path([p, p.lerp(q, 0.49) + 0.019 * Z, q, end], t)
                + 0.011 * sin(a) * X
                + 0.011 * cos(a) * Y
            )

        tube(
            wave,
            lambda t: 0.009 * min(1, t * 8) * (1.027 - t) ** 0.74,
            H,
            rng.choice([fold, hair, hair, reed]),
            27,
            6,
        )
        if j % 5 == 0:
            tube(lambda t: wave(t) + 0.004 * F, 0.0013, H, ash, 27, 4)


def cap(t, v):
    a = tau * v
    r = (0.129 + 0.004 * sin(9 * a + 7 * t)) * cos(t * pi * 0.499)
    return (
        head
        + r * (sin(a) * X + 1.172 * cos(a) * F)
        + 0.026 * Y
        + (0.031 + 0.093 * cos(a) + (0.157 - 0.087 * cos(a)) * sin(pi * t / 2)) * Z
    )


grid(
    21,
    49,
    lambda t, v: (
        cap(t, v),
        H,
        uv(426 + 41 * sin(tau * v) * (1 - t), 68 + 17 * cos(tau * v) * (1 - t)),
    ),
    panel,
)
for t in [0, 0.066, 0.127]:
    tube(lambda v: cap(t, v), 0.0047, H, linen, 48, 6)
for s in sides:

    def knot(t, v):
        a = tau * v
        r = 0.046 - 0.029 * t
        return (
            head
            + s * (0.065 + 0.139 * t) * X
            + 0.031 * Y
            + (0.093 + 0.029 * sin(3 * t)) * Z
            + r * sin(a) * Y
            + (0.067 - 0.019 * t) * cos(a) * Z
            - 0.012 * sin(2 * a + 8 * t) * Y
        )

    grid(
        17,
        26,
        lambda t, v: (knot(t, v), H, uv(343 + 16 * sin(v * tau), 69 + 37 * t)),
        panel,
    )
    grid(
        9,
        26,
        lambda t, v: (knot(1, v).lerp(knot(0.78, 0.5) + 0.041 * Z, t), H, (t, v)),
        ash,
    )
    tube(lambda v: knot(1, v), 0.004, H, linen, 28, 5)


# Laced kirtle with a narrow spice-dusted apron.
def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.416, 0.363, 0.218),
            (0.408, 0.361, 0.42),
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
        uv(254 + 33 * sin(tau * v), 1237 - 323 * t),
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


def apron(t, v):
    a = (v - 0.5) * (1.511 + 0.249 * sin(pi * t))
    u = 0.159 + 0.387 * t
    return gown(u, a, 0.021 + 0.008 * sin(5 * v + 23 * t)), gw(u, a)


grid(41, 31, lambda t, v: (*apron(t, v), uv(331 + 284 * v, 1081 - 363 * t)), panel)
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
        sampled(486, 565, 39, 21),
    )


def bodice(t, v):
    return gown(0.557 + 0.293 * t, tau * v, 0.016), gw(0.557 + 0.293 * t, tau * v)


grid(23, 47, lambda t, v: (*bodice(t, v), uv(481 + 59 * v, 477 - 134 * t)), panel)
for s in sides:
    tube(
        lambda t: bodice(t, s * 0.021)[0],
        0.005,
        lambda t: bodice(t, s * 0.021)[1],
        tar,
        23,
        6,
    )
    for i in range(7):
        tube(
            lambda u: bodice((i + u) / 7, s * 0.021 * (1 - 2 * u))[0] + 0.007 * F,
            0.0027,
            lambda u: bodice((i + u) / 7, 0)[1],
            gilt,
            9,
            5,
        )

    def tie(t):
        return (
            0.246 * Y
            + 1.237 * Z
            + 0.093 * s * X * sin(tau * t)
            + 0.061 * Z * sin(pi * t)
            + 0.021 * Y * t
        )

    tube(tie, 0.019, waist, linen, 32, 7)
    arc(
        [
            tie(1),
            0.312 * Y + 1.183 * Z + 0.069 * s * X,
            0.367 * Y + 0.973 * Z + 0.127 * s * X,
        ],
        0.023,
        waist,
        linen,
        17,
        6,
    )
    grid(
        13,
        8,
        lambda t, v: (
            gown(0.843 + 0.151 * t, s * (0.546 + 0.421 * v + 0.443 * t), 0.02),
            torso,
            (t, v),
        ),
        tar,
    )
tube(lambda t: gown(0.529, t * tau, 0.044), 0.017, waist, tar, 49, 7)
for j in range(3):
    w = group(f"Scale.{j}")
    p = V((-0.194 + 0.078 * j, -0.257, 1.191))
    q = p + 0.073 * F - (0.114 + 0.024 * j) * Z
    arc([p, q], 0.004, w, brass)
    r = 0.041 - 0.005 * j
    oval(q, r * X, r * Y, 0.041 * Z, brass, w, 16, 9)
    for k in [-1, 1]:
        ring(q + 0.031 * k * Z, 0.913 * r * X, 0.913 * r * Y, 0.005, w, metal)
    bead(q + 0.049 * Z, 0.016, w, yellow)
for i in range(5):
    p = V((0.118 + 0.021 * i, -0.253, 1.203))
    arc(
        [p, p + 0.104 * F + 0.047 * X - (0.168 + 0.031 * sin(i)) * Z],
        0.014,
        waist,
        cinnamon,
    )
for j in range(3):
    ring(
        V((0.167, -0.301, 1.127 - 0.007 * j)), 0.069 * X, 0.027 * Y, 0.0036, waist, rib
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
        lambda u, v: uv(258 + 21 * sin(tau * v), 1403 + 37 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(254 + 26 * sin(tau * v), 1469 - u * 63)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.087 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (259, 1433))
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
    textile(a, 0.103 * X, 0.103 * Y, 0.097 * Z, group(upper), (343, 349))

    def puff(t, v):
        u = t * 0.611
        d = (sleeve(u, v) - path([a, k, h], u)).normalized()
        return (
            sleeve(u, v)
            + d
            * (0.027 + 0.037 * t + 0.011 * sin(17 * t + v * 31) + 0.007 * cos(39 * t))
            - 0.047 * t**3 * Z
        )

    grid(
        26,
        37,
        lambda t, v: (
            puff(t, v),
            sw(0.611 * t),
            uv(308 + 19 * sin(v * tau), 327 + t * 67),
        ),
        panel,
    )
    for t in [0.867, 0.929, 0.993]:
        tube(lambda v: puff(t, v), 0.017, group(f"Cuff.{s}"), linen, 37, 7)
    w = group(f"Hand.{s}")
    oval(h + 0.048 * F + 0.026 * Z, 0.047 * X, 0.053 * Y, 0.057 * Z, skin, w, 18, 12)
    if s < 0:
        for j in range(4):
            p = ounce + 0.037 * Z - 0.026 * j * X + 0.012 * j * Z + 0.013 * j * Y
            q = h + 0.041 * F + 0.051 * Z - 0.021 * j * X
            bent = p - 0.023 * X - 0.017 * Z
            arc(
                [q, q + 0.008 * X + 0.039 * Z, bent],
                lambda t: 0.014 - 0.003 * t,
                w,
                skin,
                13,
                7,
            )
            arc([bent, p - 0.011 * X + 0.002 * Z, p], 0.011, w, metal, 12, 7)
        arc(
            [
                h + 0.021 * X,
                ounce - 0.049 * X - 0.067 * Z,
                ounce - 0.021 * X - 0.049 * Z,
            ],
            0.016,
            w,
            skin,
        )
        arc([ounce - 0.021 * X - 0.049 * Z, ounce - 0.033 * Z], 0.012, w, metal)
    else:
        for j in range(4):
            p = mould - 0.137 * Z + 0.034 * (j - 1.5) * X
            q = p + 0.058 * F + 0.011 * Z
            arc([p + 0.084 * Y + 0.016 * Z, p - 0.011 * Z, q], 0.015, w, skin)
            arc(
                [q, q + 0.009 * F + 0.042 * Z - 0.011 * X],
                lambda t: 0.014 - 0.004 * t,
                w,
                metal,
            )
        arc(
            [
                h + 0.031 * X,
                mould + 0.111 * X - 0.106 * Z,
                mould + 0.137 * X - 0.061 * Z,
            ],
            0.017,
            w,
            skin,
        )
        arc(
            [mould + 0.137 * X - 0.061 * Z, mould + 0.136 * X - 0.033 * Z + 0.027 * F],
            0.013,
            w,
            metal,
        )

o = group("Ounce")
m = group("Mould")
p = group("Press")


# The cup is a relief surface with six scooped depressions.
def carve(t, v):
    a = tau * v
    r = 0.139 * t
    x = r * sin(a)
    z = r * cos(a)
    depth = 0.051
    for j in range(6):
        b = tau * j / 6
        u = x * sin(b) + z * cos(b)
        w = x * cos(b) - z * sin(b)
        depth -= (
            0.039 * max(0, 1 - ((u - 0.067) / 0.051) ** 2 - (w / 0.032) ** 2) ** 0.611
        )
    return mould + x * X + z * Z + depth * F


grid(
    36,
    95,
    lambda t, v: (
        carve(t, v),
        m,
        uv(599 + 63 * sin(tau * v) * t, 536 + 56 * cos(tau * v) * t),
    ),
    panel,
)
grid(9, 47, lambda u, v: (carve(1, v) - 0.091 * u * F, m, (u, v)), brown)
oval(mould + 0.041 * Y, 0.14 * X, 0.011 * Y, 0.141 * Z, brown, m, 39, 9)
ring(mould + 0.052 * F, 0.133 * X, 0.133 * Z, 0.006, m, cedar, 47)
bead(mould + 0.053 * F, 0.017, m, brown)
for j in range(6):
    a = tau * j / 6
    d = sin(a) * X + cos(a) * Z
    e = cos(a) * X - sin(a) * Z
    oval(ounce + 0.021 * d, 0.019 * d, 0.011 * F, 0.009 * e, metal, o, 13, 9)
    axy = sin(a) * X + cos(a) * Y
    ring(centre + 0.214 * axy, 0.197 * axy, 0.106 * axy.cross(Z), 0.007, p, rose, 19, 6)
    for k in range(3):

        def plume(t):
            theta = a + 0.163 * k + 0.29 * t
            return (
                centre
                + (0.131 + 0.319 * t) * (sin(theta) * X + cos(theta) * Y)
                + 0.72 * t**0.799 * Z
            )

        tube(plume, lambda t: 0.016 * (1 - t), p, rose if k == 1 else metal, 22, 6)
        for i in range(5):
            bead(plume(rand(0.137, 1)) + 0.084 * Z, rand(0.006, 0.021), p, rose)
bead(ounce, 0.009, o, yellow)
for r in [0.451, 0.509]:
    ring(centre, r * X, r * Y, 0.006, p, rose, 43, 5)

mesh.finish("Cinnamon proof")
counts = dict(Idle=124, Move=56, Attack=94, Hit=27, Victory=127, Yield=98)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 94, b / 94, c / 94, d / 94)

    walk = float(name == "Move")
    trace = beat("Idle", 0.036, 0.189, 0.31, 0.598)
    press = beat("Idle", 0.329, 0.596, 0.75, 0.923)
    listen = cue(1, 13, 16, 29)
    rise = cue(11, 25, 29, 41)
    draw = cue(23, 37, 42, 54)
    close = cue(43, 53, 56, 71)
    stagger = cue(56, 69, 73, 91)
    knock = beat("Hit", 0.019, 0.137, 0.243, 0.643)
    catch = beat("Hit", 0.236, 0.451, 0.596, 0.931)
    recognise = beat("Victory", 0.031, 0.24, 0.696, 0.981)
    lift = beat("Victory", 0.274, 0.477, 0.586, 0.853)
    grieve = beat("Yield", 0.063, 0.606)
    fall = beat("Yield", 0.286, 0.959)
    shift = V(
        (
            0.021 * cos(p)
            + 0.056 * walk * cos(p)
            - 0.039 * trace
            + 0.063 * press
            - 0.094 * listen
            + 0.074 * rise
            - 0.103 * draw
            + 0.126 * close
            + 0.073 * knock
            - 0.061 * fall,
            0.009 * sin(p)
            + 0.047 * listen
            - 0.036 * rise
            + 0.141 * draw
            - 0.267 * close
            + 0.079 * stagger
            + 0.114 * knock
            - 0.081 * fall,
            -0.019
            + 0.009 * cos(p)
            - 0.027 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.041 * listen
            - 0.031 * draw
            - 0.101 * close
            - 0.081 * knock
            - 0.036 * catch
            - 0.098 * grieve,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.197 * cos(phase) * Y + 0.162 * max(0, sin(phase)) ** 2 * Z)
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
            @ Q(X, -0.027 - 0.149 * walk * cos(phase) - 0.063 * draw - 0.01 * grieve),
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
        0.047 * cos(p)
        + 0.164 * walk * cos(p)
        - 0.234 * trace
        + 0.197 * press
        - 0.227 * listen
        + 0.296 * rise
        + 0.409 * draw
        - 0.441 * close
        + 0.181 * stagger
        - 0.226 * knock
        + 0.197 * recognise
        - 0.137 * lift
        - 0.253 * fall,
    ) @ Q(
        X,
        0.029 * sin(p)
        + 0.087 * walk
        + 0.079 * trace
        + 0.119 * listen
        - 0.141 * rise
        - 0.173 * draw
        + 0.267 * close
        - 0.217 * knock
        + 0.163 * catch
        - 0.116 * recognise
        + 0.117 * lift
        + 0.236 * fall,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.119
            + 0.043 * sin(p)
            - 0.161 * walk
            - 0.297 * trace
            + 0.477 * press
            - 0.219 * listen
            - 0.191 * rise
            - 0.203 * draw
            + 0.496 * close
            - 0.137 * stagger
            + 0.153 * knock
            + 0.373 * recognise
            - 0.493 * lift
            + 0.31 * fall,
        )
        @ Q(
            X,
            0.039
            + 0.054 * cos(p)
            + 0.096 * trace
            + 0.236 * press
            + 0.183 * listen
            - 0.14 * rise
            - 0.043 * draw
            - 0.091 * close
            + 0.154 * stagger
            + 0.163 * catch
            - 0.181 * recognise
            + 0.117 * lift
            + 0.247 * fall,
        )
        @ Q(
            Y,
            -0.124
            + 0.039 * sin(p)
            - 0.134 * trace
            + 0.229 * press
            + 0.073 * listen
            + 0.203 * rise
            + 0.083 * close
            - 0.154 * knock
            - 0.21 * recognise
            + 0.09 * fall,
        ),
    )
    for j in range(3):
        key(
            f"Scale.{j}",
            Q(
                Y,
                0.031 * sin(3 * p + j)
                + 0.116 * walk * sin(2 * p + j)
                + 0.181 * draw
                - 0.146 * close
                + 0.162 * knock,
            )
            @ Q(
                X,
                0.184
                + 0.071 * cos(p + j)
                + 0.126 * walk
                + 0.139 * close
                + 0.113 * knock,
            ),
        )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.021 * sin(p)
                    - 0.069 * walk
                    + 0.127 * trace
                    + 0.08 * press
                    + 0.193 * listen
                    + 0.243 * rise
                    - 0.146 * draw
                    - 0.171 * close
                    + 0.163 * stagger
                    + 0.101 * knock
                    + 0.137 * recognise
                    + 0.079 * lift
                    - 0.114 * fall,
                    0.119 * walk * cos(p)
                    - 0.076 * trace
                    - 0.191 * press
                    - 0.131 * listen
                    - 0.26 * rise
                    + 0.07 * draw
                    + 0.199 * close
                    - 0.169 * stagger
                    + 0.067 * knock
                    - 0.089 * recognise
                    - 0.096 * lift
                    + 0.033 * fall,
                    0.018 * sin(p)
                    - 0.31 * walk
                    + 0.017 * trace
                    - 0.263 * press
                    - 0.279 * listen
                    - 0.177 * rise
                    + 0.237 * draw
                    - 0.316 * close
                    - 0.159 * stagger
                    - 0.203 * knock
                    + 0.117 * catch
                    - 0.181 * recognise
                    + 0.167 * lift
                    - 0.426 * grieve
                    - 0.176 * fall,
                )
            )
            rot = Q(
                Y,
                0.103 * sin(p)
                + 0.224 * trace
                - 0.261 * press
                + 0.127 * listen
                + 0.184 * rise
                - 0.341 * draw
                + 0.263 * close
                + 0.34 * knock
                - 0.143 * recognise
                + 0.216 * lift
                - 0.37 * grieve,
            ) @ Q(
                X,
                0.043 * cos(p)
                + 0.119 * walk
                + 0.247 * trace
                + 0.129 * listen
                + 0.306 * rise
                - 0.193 * draw
                + 0.261 * close
                + 0.119 * knock
                - 0.191 * lift
                + 0.436 * fall,
            )
        else:
            goal = h + V(
                (
                    0.036 * cos(p)
                    + 0.103 * walk
                    + 0.074 * trace
                    - 0.17 * press
                    + 0.083 * listen
                    - 0.271 * rise
                    + 0.103 * draw
                    - 0.431 * close
                    + 0.071 * stagger
                    + 0.167 * knock
                    - 0.109 * recognise
                    + 0.147 * lift
                    + 0.136 * fall,
                    -0.149 * walk * cos(p)
                    + 0.017 * trace
                    - 0.076 * press
                    - 0.063 * listen
                    - 0.163 * rise
                    + 0.19 * draw
                    - 0.421 * close
                    + 0.069 * stagger
                    - 0.117 * knock
                    - 0.197 * recognise
                    - 0.129 * lift
                    + 0.077 * fall,
                    0.023 * cos(p)
                    + 0.131 * walk
                    + 0.079 * trace
                    + 0.201 * press
                    + 0.134 * listen
                    + 0.229 * rise
                    + 0.706 * draw
                    + 0.137 * close
                    + 0.177 * stagger
                    + 0.116 * knock
                    + 0.079 * catch
                    + 0.347 * recognise
                    + 0.123 * lift
                    + 0.076 * grieve,
                )
            )
            rot = Q(
                Y,
                -0.091
                + 0.067 * cos(p)
                + 0.207 * walk
                - 0.134 * listen
                - 0.363 * rise
                + 0.317 * draw
                - 0.284 * close
                - 0.117 * stagger
                + 0.296 * knock
                - 0.27 * lift
                - 0.184 * fall,
            ) @ Q(
                X,
                -0.076
                + 0.063 * sin(p)
                + 0.126 * walk
                + 0.057 * listen
                - 0.137 * rise
                - 0.237 * draw
                + 1.432 * close
                + 0.034 * stagger
                + 0.29 * knock
                - 0.136 * recognise
                - 0.153 * grieve,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.771 * s * X + 0.237 * Y - 0.567 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key(
            f"Cuff.{s}",
            Q(
                X,
                0.024 * sin(2 * p + s)
                + 0.039 * walk
                - 0.047 * draw
                + 0.036 * knock
                - 0.019 * fall,
            ),
        )
    key("Ounce")
    key("Mould")
    key("Press", Q(), -shift)
    b = rig.pose.bones["Press"]
    b.scale = (0.0002 + 0.9998 * cue(42, 54, 59, 76),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
