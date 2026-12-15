"""Elspie Mull • Breath nurse. Blender 4.3 -- model.glb."""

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

rig = mesh.rig = bpy.data.objects.new("Elspie Mull", bpy.data.armatures.new("Survivor"))
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones = mesh.bones = rig.data.edit_bones
bones.new("Root")
F = mesh.F = -Y
R = mesh.R = X
sides = (-1, 1)
rng = random.Random(166889)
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
    hip = V((s * 0.134, 0, 1.047))
    knee = V((s * 0.155, -0.073, 0.578))
    ankle = V((s * 0.211, 0.016 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.239, 0, 1.622))
    elbow = V((s * 0.463, -0.106, 1.253 if s < 0 else 1.316))
    wrist = V((-0.356, -0.432, 1.323)) if s < 0 else V((0.477, -0.471, 1.491))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + s * 0.207 * X, root + s * 0.356 * X - 0.446 * Z, "Root")
    c = V((s * 0.209, -0.029, 1.607))
    joint(f"Shawl.{s}", c, c - 0.451 * Z, "Chest")
    p = head + s * 0.096 * X + 0.059 * F - 0.089 * Z
    joint(f"Braid.{s}", p, p - 0.302 * Z, "Head")
grip = arms[-1][2] + 0.089 * F + 0.053 * Z
joint("Conch", grip, grip + 0.218 * Z, "Hand.-1")
bubble = arms[1][2] + 0.137 * F + 0.134 * Z
joint("Air", bubble, bubble + 0.104 * Z, "Root")
p = V((0, -2.113, 0.039))
joint("Wake", p, p + 0.242 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/tide_mothers/elspie_mull.png"
)
panel = mesh.front = paint(
    "Sea cloth", painting if painting.is_file() else Path("elspie_mull.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.284, 0.133, 0.067), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Sea spray", (0.416, 0.353, 0.283), rough=0.631)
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
blue = finish("Night tide", (0.017, 0.021, 0.051), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (1, 0.581, 0.081), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Indigo", (0.017, 0.027, 0.171), rough=0.896)
wine = finish("Marsh teal", (0.017, 0.053, 0.066), rough=0.638)
warm = finish("Sea breath", (0.193, 0.894, 1), 0.017, 0.571, 2.281)
cold = finish("Lost sailor", (0.343, 0.416, 1), 0.017, 0.501, 2.281)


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
mm = 0.000553


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 59, -117, 64),
    (-244, 97, -114, 99),
    (-211, 122, -71, 139),
    (-172, 143, -28, 163),
    (-127, 156, -12, 191),
    (-78, 171, -4, 211),
    (-41, 178, 3, 216),
    (0, 169, 6, 217),
    (57, 173, 7, 217),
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
    f -= 41 * g(x - 111, z + 66, 58, 44) + 5 * g(x - 76, z + 57, 41, 38)
    f += 16 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 48 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 84, 28, 25)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 13 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= (
        39 * g(x, z + 149, 54, 35)
        + 5 * cos(0.37 * x) * g(x, z + 159, 61, 45)
        + 5 * g(x - 13, z + 119, 6, 17)
    )
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 7 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 6.4 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 24 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + 34 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(166889).normal(0.969, 0.048, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.303 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
tone -= 0.067 * dapple(117, -109, 14, 21) + 0.211 * dapple(129, -13, 33, 13)
tone += 0.117 * dapple(102, -81, 29, 21)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.533, 0.368, 0.229]
pix[:, :, 0] += 0.069 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.041 * dapple(116, -69, 49, 31)
for i in range(122):
    u = rng.choice([1, -1]) * rng.randrange(22, 111)
    v = rng.randrange(83, 116)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.439, 0.771)
complexion = finish("Weathered", (0.196, 0.077, 0.032), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Elspie • Old sun", width=W, height=D)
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
oval(head - 0.207 * Z, 0.061 * X, 0.083 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (38 + 83 * u), -4 + 9 * u + f * (-15 + 28 * v), 2.1 + 7.6 * f
        )

    colour = finish("Sky " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Elspie iris " + str(s), width=192, height=64)
    pixel = np.ones((64, 192, 4), np.float32)
    for row in range(64):
        for col in range(192):
            u, v = col / 191, row / 63
            dx = (u - 0.47) * 82
            dz = (v - 0.643) * 26 * sin(pi * u) ** 0.74 + 8 * (u - 0.49)
            r = sqrt(dx**2 + dz**2)
            from math import atan2

            a = atan2(dz, dx)
            tint = 0.024 * sin(37 * a + sin(13 * a)) + 0.013 * sin(49 * a)
            value = (
                (0.029, 0.021, 0.028)
                if r < 10.224
                else (
                    (0.109, 0.108, 0.142)
                    if r < 11 or 16 < r < 18
                    else (
                        (0.239 + tint, 0.339 + tint, 0.383 + tint)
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
        z = 41 + 27 * sin(i * pi / 23) + s * 3 - 0.42 * i + rand(-3, 3)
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
    x = 106 * (u - 0.5)
    z = (
        -151
        - 11 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((22 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.369, 0.159, 0.093]) + grad * np.array(
    [-0.067, -0.104, -0.048]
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
for i in range(16):
    a = i * tau / 16
    u = 89 * sin(a)
    v = -161 + 56 * cos(a)

    def dot(t, b):
        return facepos(u + 9 * t * cos(tau * b), v + 9 * t * sin(tau * b), 2.63)

    grid(5, 13, lambda t, b: (dot(t, b), H, (t, b)), plum)
oval(head + 0.036 * Y + 0.067 * Z, 0.113 * X, 0.127 * Y, 0.121 * Z, ash, H, 26, 16)
oval(head + 0.094 * Y - 0.017 * Z, 0.113 * X, 0.084 * Y, 0.137 * Z, ash, H, 26, 13)
for s in sides:
    for i in range(27):
        p = facepos(s * (11 + i), 142 + 1.566 * i, 7)
        q = facepos(s * 119, 81 + 1.617 * i, 21)
        r = head + 0.11 * s * X - 0.013 * Y
        tube(
            lambda t: path([p, q, r], t) + 0.004 * sin(12 * t + i * 0.67) * Z,
            0.005,
            H,
            hair if i % 3 else ash,
            21,
            5,
        )
    for i in range(29):
        angle = 0.06 + i * 0.038

        def crown(t):
            a = angle + 0.41 * t
            v = 0.076 + 1.555 * t + 0.031 * sin(9 * t + i * 0.4)
            return (
                head
                + 0.036 * Y
                + 0.067 * Z
                + s * 0.116 * sin(v) * X
                - 0.13 * cos(v) * cos(a) * Y
                + 0.124 * cos(v) * sin(a) * Z
                + 0.002 * sin(i * 2 + t * 17) * Z
            )

        tube(crown, 0.0035, H, hair if i % 4 == 2 else ash, 27, 6)
    for i in range(11):
        p = facepos(s * (49 + 4 * i), 156 + 3 * i, 14)
        q = head + 0.092 * s * X + 0.088 * F + 0.051 * Z
        r = head + 0.116 * s * X + 0.067 * F - 0.048 * Z
        end = head + 0.109 * s * X + 0.1 * F - (0.161 + 0.033 * cos(i)) * Z

        def curl(t):
            u = 9 * t + i * 0.33 + s
            return (
                path([p, q, r, end], t)
                + 0.011 * sin(u) * X
                + 0.006 * cos(2 * u) * Y
                + 0.007 * sin(3 * u) * Z
            )

        tube(curl, lambda t: 0.0027 * (1 - 0.84 * t), H, hair if i % 3 else ash, 43, 5)

    def rope(t):
        return path(
            [
                head + 0.101 * s * X + 0.011 * Y - 0.034 * Z,
                head + 0.112 * s * X + 0.091 * F - 0.149 * Z,
                V((0.118 * s, -0.186, 1.641)),
                V((0.095 * s, -0.227, 1.411)),
            ],
            t,
        )

    def weight(t):
        return mix("Head", f"Braid.{s}", ease((t - 0.114) / 0.324))

    for j in range(3):

        def braid(t):
            a = 38 * t + tau * j / 3
            return rope(t) + 0.018 * sin(a) * X + 0.012 * cos(2 * a) * F

        tube(
            braid,
            lambda t: 0.014 * (1 - 0.314 * t),
            weight,
            hair if j != 2 else ash,
            61,
            7,
        )
        tube(lambda t: braid(t) + 0.012 * F, 0.002, weight, chalk, 61, 4)
    for u in [0.409, 0.789, 0.939]:
        for j in range(9):
            a = tau * j / 9
            bead(
                rope(u) + 0.029 * (cos(a) * X + sin(a) * Y),
                0.011,
                weight(u),
                plum if u < 0.9 else brass,
            )
    for i in range(12):
        p = rope(1)
        arc(
            [
                p,
                p + 0.011 * sin(i) * X - 0.031 * Z,
                p + 0.016 * sin(i * 2) * X - 0.081 * Z + 0.014 * F,
            ],
            lambda t: 0.005 * (1 - t),
            weight(1),
            hair,
        )


def hood(t, v):
    a = tau * v
    squeeze = 1 - t**3
    r = (0.159 + 0.017 * cos(7 * a) + 0.023 * t) * squeeze
    return (
        head
        + (0.078 - 0.104 * cos(a) * squeeze + 0.319 * t) * Y
        + (0.009 + 0.193 * cos(a) * squeeze - 0.423 * t * t) * Z
        + r * sin(a) * X
    )


grid(
    32,
    56,
    lambda t, v: (hood(t, v), H, uv(293 + 42 * sin(tau * v), 286 + 77 * t)),
    panel,
)
tube(lambda v: hood(0, v), 0.012, H, wine, 41, 6)


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.394, 0.34, 0.227),
            (0.407, 0.36, 0.398),
            (0.381, 0.325, 0.729),
            (0.321, 0.274, 1.036),
            (0.212, 0.157, 1.261),
            (0.239, 0.191, 1.485),
            (0.249, 0.176, 1.625),
            (0.086, 0.089, 1.764),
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
        uv(211 + 31 * sin(tau * v), 1272 - 238 * t),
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
    a = (v - 0.5) * (1.315 + 0.131 * sin(pi * t))
    u = 0.118 + 0.443 * t + 0.016 * sin(9 * v)
    return gown(u, a, 0.026 + 0.007 * sin(17 * v + 21 * t)), gw(u, a)


grid(41, 41, lambda t, v: (*apron(t, v), uv(338 + 217 * v, 1088 - 326 * t)), panel)
for j in range(6):
    tube(
        lambda t: gown(
            0.546 + 0.011 * j + 0.013 * sin(3 * tau * t + j), tau * t, 0.034
        ),
        0.015,
        waist,
        reed if j % 2 else scour,
        48,
        7,
    )
for s in sides:

    def cord(t):
        u, a = 0.561 - 0.34 * t, 0.317 * s + 0.063 * sin(4 * t)
        r, w = gown(u, a, 0.046), gw(u, a)
        return r, w

    for j in range(3):
        tube(
            lambda t: cord(t)[0]
            + 0.011 * (cos(43 * t + tau * j / 3) * X + sin(43 * t + tau * j / 3) * Y),
            0.007,
            lambda t: cord(t)[1],
            reed if j == 1 else scour,
            59,
            6,
        )
    for j in range(4):
        t = 0.199 + 0.031 * j
        r, w = cord(t)
        ring(r, 0.026 * X, 0.029 * Y, 0.008, w, reed, 14, 6)
    for j in range(3):
        bead(cord(1)[0] - 0.023 * j * Z, 0.014, cord(1)[1], pearl if j == 2 else plum)

    def cape(t, v):
        a = 0.216 + 0.967 * t + (pi - 0.216 - 0.967 * t) * v
        x, y, z = profile(
            [
                (0.137, 0.126, 1.765),
                (0.346, 0.204, 1.673),
                (0.471, 0.237, 1.492),
                (0.541, 0.282, 1.236),
                (0.641, 0.419, 0.938),
            ],
            t,
        )
        r = 0.021 * sin(19 * a + 3 * t) + 0.013 * cos(11 * a + 7 * t)
        return (
            (x + r) * sin(a) * s * X
            + ((y + r) * cos(a) - 0.079 * t) * F
            + (z - 0.286 * t * t * v + 0.096 * t * sin(a * 4 - 0.42)) * Z
        )

    def cw(t, v):
        return mix(
            "Chest", f"Shawl.{s}", ease((1 - v) / 0.09) * ease((t - 0.113) / 0.411)
        )

    grid(
        42,
        57,
        lambda t, v: (cape(t, v), cw(t, v), uv(251 + 39 * cos(v * 11), 257 + 93 * t)),
        panel,
    )
    for j in range(4):
        tube(
            lambda v: cape(0.112 + 0.037 * j + 0.044 * cos(v * 11), v),
            0.026,
            torso,
            wine,
            47,
            7,
        )
    tube(lambda v: cape(0.967, v), 0.009, lambda v: cw(0.967, v), plum, 77, 6)
    tube(
        lambda v: cape(0.929 + 0.041 * cos(v * 43), v),
        0.011,
        lambda v: cw(0.929, v),
        plum,
        97,
        6,
    )
    for j in range(29):
        p = cape(1, j / 28)
        w = cw(1, j / 28)
        bead(p, 0.014, w, plum)
        if j % 2:
            continue
        arc([p, p - 0.049 * Z], 0.004, w, brass)
        oval(
            p - 0.046 * Z,
            0.017 * X,
            0.013 * Y,
            0.024 * Z,
            pearl if j % 4 else brass,
            w,
            11,
            7,
        )
        arc([p + 0.011 * F - 0.031 * Z, p + 0.014 * F - 0.059 * Z], 0.002, w, fold)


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
        blue if upper.startswith("Arm.") else panel,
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
        [0.131, 0.139, 0.128, 0.113, 0.102, 0.096, 0.091, 0.088, 0.066],
        lambda u, v: uv(231 + 31 * sin(tau * v), 1025 + 135 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(261 + 32 * sin(tau * v), 1471 - u * 66)),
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
        [0.121, 0.124, 0.113, 0.087, 0.09, 0.097, 0.091, 0.063, 0.041],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.089 * X, 0.088 * Y, 0.087 * Z, group(upper), (388, 295))
    for j in range(4):
        u = 0.821 + 0.027 * j
        tube(
            lambda t: sleeve(u + 0.017 * sin(t * tau * 3), t),
            0.014,
            sw(u),
            tar if j < 3 else linen,
            31,
            7,
        )
    ring(sleeve(0.861, 0.417), 0.023 * X, 0.019 * Z, 0.007, sw(0.86), brass, 8, 6)
    w = group(f"Hand.{s}")
    if s > 0:
        p = h + 0.071 * F
        oval(p, 0.056 * X, 0.081 * Y, 0.031 * Z, skin, w, 19, 13)
        for j in range(4):
            r = p + 0.025 * (j - 1.5) * X + 0.047 * F
            v = [0.087, 0.103, 0.092, 0.071][j]
            arc(
                [
                    r,
                    r + 0.41 * v * F + 0.009 * Z,
                    r + 0.77 * v * F + 0.026 * Z,
                    r + v * F + 0.054 * Z,
                ],
                lambda t: 0.014 - 0.004 * t,
                w,
                skin,
                17,
                7,
            )
            bead(r + v * F + 0.054 * Z, 0.01, w, skin)
            bead(r + v * F + 0.052 * Z + 0.009 * F, 0.006, w, nail)
        arc(
            [
                h,
                p - 0.039 * X,
                p - 0.069 * X + 0.017 * F + 0.027 * Z,
                p - 0.072 * X + 0.047 * F + 0.051 * Z,
            ],
            lambda t: 0.019 - 0.006 * t,
            w,
            skin,
        )
        for i in range(3):
            tube(
                lambda t: p
                + (0.081 * t - 0.042) * X
                + 0.031 * sin(pi * t) ** 0.37 * Z
                + (0.019 * i - 0.013 - 0.012 * sin(pi * t)) * F,
                0.0008,
                w,
                blush,
                18,
                4,
            )
    else:
        c = grip
        oval(
            h + 0.051 * F + 0.039 * Z, 0.054 * X, 0.067 * Y, 0.054 * Z, skin, w, 19, 11
        )
        for i in range(4):
            p = c + 0.026 * (i - 1.5) * Z
            arc(
                [
                    p - 0.043 * X + 0.024 * Y,
                    p - 0.037 * X + 0.041 * F,
                    p + 0.021 * X + 0.071 * F,
                    p + 0.044 * X + 0.057 * F,
                ],
                lambda t: 0.014 - 0.004 * t,
                w,
                skin,
                19,
                7,
            )
            bead(p + 0.046 * X + 0.061 * F, 0.006, w, nail)
        arc(
            [
                h,
                c + 0.041 * X + 0.041 * Y,
                c + 0.054 * X + 0.026 * F + 0.024 * Z,
                c + 0.041 * X + 0.056 * F + 0.071 * Z,
            ],
            lambda t: 0.017 - 0.005 * t,
            w,
            skin,
        )
        w = group("Conch")
        p = c + 0.027 * F + 0.127 * Z
        shell = finish("Nacre", (0.681, 0.359, 0.264), 0.317, 0.254)

        def coil(t):
            a = 6.4 * pi * t
            z = 0.166 - 0.166 * t
            return p + (0.017 + 0.059 * t) * (cos(a) * X + sin(a) * F) + z * Z

        tube(coil, lambda t: 0.01 + 0.074 * t, w, scour, 83, 11)
        tip = coil(0)
        arc([tip, tip + 0.067 * Z], lambda t: 0.017 * (1 - t), w, ash)
        for i in range(37):
            t = i / 37
            d = cos(6.4 * pi * t) * X + sin(6.4 * pi * t) * F
            r = coil(t) + (0.01 + 0.047 * t) * d
            arc(
                [r, r + (0.031 + 0.037 * t) * d + 0.023 * Z],
                lambda t: 0.016 * (1 - t),
                w,
                pearl,
                6,
                6,
            )
        arc(
            [p, p - 0.079 * Z, p + 0.023 * X - 0.227 * Z],
            lambda t: 0.087 - 0.069 * t,
            w,
            scour,
            21,
            11,
        )

        def lip(t, v):
            a = tau * v
            return (
                p
                + (0.066 + 0.091 * t * cos(a)) * X
                + (0.044 + 0.067 * t * t + 0.004 * t * sin(13 * a)) * F
                + (0.139 * t * sin(a) - 0.041) * Z
            )

        grid(17, 54, lambda t, v: (lip(t, v), w, (t, v)), shell)
        tube(lambda t: lip(1, t), 0.007, w, pearl, 61, 7)
        tube(lambda t: lip(0.947, t), 0.005, w, glass, 61, 6)

membrane = finish("Sea glass", (0.311, 0.651, 0.813), 0.112, 0.091)
membrane.use_nodes = True
node = membrane.node_tree.nodes["Principled BSDF"]
node.inputs["Base Color"].default_value = (0.311, 0.651, 0.813, 1)
node.inputs["Metallic"].default_value = 0.112
node.inputs["Roughness"].default_value = 0.091
node.inputs["Alpha"].default_value = 0.276
membrane.surface_render_method = "BLENDED"
w = group("Air")
bead(bubble, 0.046, w, membrane)
ring(bubble, 0.046 * X, 0.046 * Z, 0.0016, w, silver, 35, 6)
bead(bubble + 0.017 * X + 0.031 * F + 0.031 * Z, 0.007, w, warm)
bead(bubble - 0.029 * X + 0.029 * F - 0.021 * Z, 0.004, w, cold)
w = group("Wake")
p = V((0, -2.113, 0.039))
ring(p, 0.571 * X, 0.571 * Y, 0.006, w, warm, 55, 7)
p += 0.563 * Z
oval(p, 0.558 * X, 0.558 * Y, 0.558 * Z, membrane, w, 37, 19)
for i in range(4):
    ring(
        p,
        0.559 * (cos(i * pi / 4) * X + sin(i * pi / 4) * Y),
        0.559 * Z,
        0.003,
        w,
        cold,
        51,
        5,
    )
for j in range(21):
    a = tau * j / 21
    q = p + 0.552 * (cos(a) * X + sin(a) * Y)
    bead(q + rand(-0.217, 0.347) * Z, rand(0.011, 0.037), w, warm)

mesh.finish("Survivor")
counts = dict(Idle=124, Move=61, Attack=113, Hit=34, Victory=139, Yield=103)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 113, b / 113, c / 113, d / 113)

    walk = float(name == "Move")
    listen = beat("Idle", 0.047, 0.264, 0.362, 0.639)
    blow = beat("Idle", 0.412, 0.634, 0.737, 0.941)
    inhale = cue(1, 18, 21, 33)
    kiss = cue(19, 33, 39, 54)
    push = cue(36, 53, 61, 79)
    follow = cue(59, 71, 76, 88)
    returnAir = cue(74, 91, 95, 111)
    hit = beat("Hit", 0.017, 0.14, 0.212, 0.584)
    catch = beat("Hit", 0.176, 0.468, 0.53, 0.951)
    greet = beat("Victory", 0.033, 0.317, 0.739, 0.941)
    floatUp = beat("Victory", 0.293, 0.571, 0.648, 0.882)
    drop = beat("Yield", 0.017, 0.536)
    fold = beat("Yield", 0.346, 0.914)
    shift = V(
        (
            0.027 * cos(p)
            + 0.061 * walk * cos(p)
            - 0.046 * listen
            + 0.024 * blow
            - 0.087 * inhale
            + 0.061 * kiss
            + 0.067 * push
            - 0.046 * follow
            - 0.091 * hit
            + 0.04 * greet
            - 0.079 * drop,
            0.006 * sin(p)
            + 0.036 * listen
            + 0.079 * inhale
            - 0.103 * kiss
            - 0.241 * push
            - 0.146 * follow
            + 0.084 * returnAir
            + 0.118 * hit
            - 0.109 * greet
            - 0.036 * drop,
            -0.017
            + 0.009 * sin(p)
            - 0.029 * walk
            - 0.023 * walk * cos(2 * p)
            - 0.04 * inhale
            - 0.049 * push
            - 0.031 * follow
            - 0.071 * hit
            - 0.024 * catch
            - 0.047 * fold,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.149 * cos(phase) * Y + 0.151 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.171 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.061
                    + 0.019 * sin(p)
                    + 0.06 * walk
                    + 0.079 * push
                    + 0.113 * hit
                    + 0.094 * drop
                ),
            )
            @ Q(X, -0.033 - 0.188 * walk * cos(phase) - 0.09 * inhale - 0.11 * drop),
        )
    key(
        "Hem",
        Q(
            X,
            -0.049
            - 0.192 * walk
            - 0.093 * inhale
            - 0.13 * follow
            - 0.136 * hit
            - 0.211 * fold,
        ),
    )
    turn = Q(
        Z,
        0.028 * cos(p)
        + 0.11 * walk * cos(p)
        - 0.196 * listen
        + 0.213 * blow
        - 0.22 * inhale
        + 0.192 * kiss
        - 0.346 * push
        + 0.126 * follow
        + 0.134 * returnAir
        + 0.296 * hit
        + 0.137 * greet
        - 0.181 * drop,
    ) @ Q(
        X,
        0.017 * sin(p)
        + 0.071 * walk
        + 0.083 * listen
        + 0.087 * blow
        - 0.11 * inhale
        + 0.127 * kiss
        + 0.164 * push
        + 0.122 * follow
        - 0.196 * hit
        + 0.129 * catch
        - 0.141 * greet
        + 0.248 * fold,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.041 * cos(p)
            - 0.116 * walk * cos(p)
            - 0.233 * listen
            + 0.291 * blow
            - 0.176 * inhale
            + 0.091 * kiss
            + 0.311 * push
            - 0.127 * follow
            + 0.069 * returnAir
            - 0.193 * hit
            - 0.194 * greet
            + 0.377 * drop,
        )
        @ Q(
            X,
            -0.077
            + 0.034 * sin(p)
            + 0.106 * listen
            + 0.183 * blow
            - 0.184 * inhale
            + 0.203 * kiss
            + 0.184 * push
            + 0.069 * follow
            + 0.213 * catch
            - 0.102 * greet
            - 0.114 * floatUp
            + 0.256 * fold,
        )
        @ Q(
            Y,
            0.041 * cos(p)
            - 0.273 * listen
            + 0.179 * blow
            + 0.237 * inhale
            - 0.047 * kiss
            + 0.097 * push
            - 0.197 * follow
            - 0.243 * hit
            + 0.169 * greet
            - 0.103 * drop,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s > 0:
            goal = h + V(
                (
                    0.039 * cos(p)
                    - 0.056 * walk
                    - 0.141 * blow
                    + 0.049 * listen
                    + 0.17 * inhale
                    - 0.344 * kiss
                    - 0.291 * push
                    + 0.164 * follow
                    + 0.193 * hit
                    - 0.177 * catch
                    - 0.147 * greet
                    + 0.187 * floatUp
                    + 0.071 * fold,
                    -0.169 * walk * cos(p)
                    + 0.123 * blow
                    + 0.129 * listen
                    + 0.079 * inhale
                    + 0.19 * kiss
                    - 0.327 * push
                    - 0.133 * follow
                    + 0.139 * hit
                    - 0.097 * catch
                    - 0.181 * greet
                    + 0.141 * drop,
                    0.04 * sin(p)
                    - 0.239 * walk
                    + 0.111 * blow
                    - 0.199 * listen
                    - 0.18 * inhale
                    + 0.184 * kiss
                    + 0.059 * push
                    - 0.147 * follow
                    - 0.203 * hit
                    + 0.079 * catch
                    + 0.123 * greet
                    + 0.197 * floatUp
                    - 0.449 * fold,
                )
            )
            rot = Q(
                Z,
                -0.161
                - 0.067 * sin(p)
                - 0.423 * blow
                + 0.129 * listen
                + 0.107 * walk
                - 0.16 * inhale
                - 0.481 * kiss
                - 0.073 * push
                + 0.27 * hit
                - 0.141 * greet,
            ) @ Q(
                X,
                -0.044
                + 0.039 * sin(p)
                + 0.057 * walk
                - 0.079 * inhale
                - 0.083 * kiss
                + 0.149 * push
                + 0.237 * hit
                + 0.124 * drop,
            )
        else:
            goal = h + V(
                (
                    0.091 * walk
                    + 0.131 * listen
                    + 0.037 * blow
                    + 0.196 * inhale
                    - 0.109 * kiss
                    - 0.086 * push
                    + 0.146 * follow
                    - 0.103 * hit
                    + 0.079 * greet
                    + 0.131 * floatUp
                    - 0.113 * drop,
                    0.139 * walk * cos(p)
                    + 0.116 * listen
                    - 0.017 * blow
                    + 0.016 * inhale
                    + 0.131 * kiss
                    + 0.167 * push
                    - 0.079 * follow
                    + 0.139 * hit
                    - 0.111 * catch
                    - 0.114 * greet
                    + 0.116 * fold,
                    0.029 * cos(p)
                    - 0.134 * walk
                    + 0.361 * listen
                    - 0.107 * blow
                    + 0.214 * inhale
                    - 0.137 * kiss
                    + 0.043 * push
                    + 0.037 * follow
                    + 0.149 * hit
                    + 0.106 * catch
                    + 0.24 * greet
                    - 0.141 * floatUp
                    - 0.269 * fold,
                )
            )
            rot = Q(
                Y,
                0.081 * cos(p)
                + 0.094 * walk
                + 0.227 * listen
                - 0.171 * blow
                + 0.147 * inhale
                - 0.113 * push
                + 0.211 * follow
                - 0.246 * hit
                + 0.13 * greet
                - 0.319 * fold,
            ) @ Q(
                X,
                0.076 * sin(p)
                - 0.263 * listen
                + 0.221 * kiss
                + 0.139 * hit
                - 0.191 * greet,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.831 * s * X + 0.196 * Y - 0.763 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key(
            f"Shawl.{s}",
            Q(
                Y,
                -s
                * (
                    0.103
                    + 0.071 * cos(p)
                    + 0.149 * walk
                    + 0.141 * inhale
                    + 0.237 * push
                    + 0.174 * hit
                    + 0.101 * greet
                    + 0.063 * fold
                ),
            )
            @ Q(X, 0.163 + 0.067 * sin(p) + 0.113 * push + 0.216 * hit),
        )
        key(
            f"Braid.{s}",
            Q(
                Y,
                -s
                * (
                    0.056
                    + 0.071 * sin(p)
                    + 0.194 * walk
                    + 0.071 * listen
                    + 0.147 * push
                    + 0.196 * hit
                    + 0.131 * greet
                ),
            )
            @ Q(
                X,
                -0.079
                - 0.044 * sin(p)
                - 0.21 * walk
                - 0.113 * listen
                - 0.136 * push
                - 0.127 * hit
                - 0.146 * fold,
            ),
        )
        if s < 0:
            key(
                "Conch",
                Q(
                    Y,
                    -0.061
                    + 0.071 * sin(p)
                    + 0.13 * listen
                    - 0.081 * kiss
                    + 0.16 * hit
                    - 0.107 * greet,
                )
                @ Q(
                    X,
                    0.074 * cos(p)
                    - 0.127 * walk
                    + 0.161 * listen
                    - 0.174 * push
                    + 0.083 * follow
                    - 0.113 * fold,
                ),
            )
        else:
            q = (
                goal
                + rot @ (0.137 * F + 0.134 * Z)
                + (0.026 * sin(2 * p) + 0.137 * floatUp) * Z
            )
            f = cue(48, 63, 77, 79)
            target = q.lerp(V((0, -2.113, 0.602)) - shift, f) + 0.166 * sin(pi * f) * Z
            key("Air", Q(), target - bubble)
            b = rig.pose.bones["Air"]
            b.scale = (1 - 0.9998 * cue(63, 64, 78, 89),) * 3
            b.keyframe_insert("scale", frame=round(t * counts[name]))
    key("Wake", Q(), -shift)
    b = rig.pose.bones["Wake"]
    b.scale = (0.0002 + 0.9998 * cue(58, 63, 67, 81),) * 3
    b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
