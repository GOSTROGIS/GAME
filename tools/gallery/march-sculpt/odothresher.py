"""Odo Thresher • Keeper of judicial tea. Blender 4.3 -- model.glb."""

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
    "Odo Thresher", bpy.data.armatures.new("Boiling point")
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
rng = random.Random(128713)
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
    hip = V((s * 0.182, 0, 1.057))
    knee = V((s * 0.186, -0.059, 0.578))
    ankle = V((s * 0.211, 0.016 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.335, 0, 1.642))
    elbow = V((s * 0.593, -0.106, 1.327))
    wrist = V((-0.551, -0.501, 1.55)) if s < 0 else V((0.654, -0.393, 1.167))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.216 * s * X, root + 0.371 * s * X - 0.529 * Z, "Root")
    grip = wrist + 0.083 * F + 0.036 * Z
    joint("Scoop" if s < 0 else "Teapot", grip, grip + 0.117 * Z, f"Hand.{s}")
    p = V((0.397 * s, -2.149, 0.041))
    joint(f"Brew.{s}", p, p + 0.216 * Z, "Root")
mouse = V((-0.333, -0.104, 1.764))
joint("Mouse", mouse, mouse + 0.082 * F, "Chest")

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
    Path(__file__).resolve().parents[3] / "site/factions/pale_assize/odo_thresher.png"
)
panel = mesh.front = paint(
    "Assize velvet", painting if painting.is_file() else Path("odo_thresher.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Cinnamon", (0.361, 0.163, 0.081), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Frost", (0.593, 0.487, 0.379), rough=0.631)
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
blue = finish("Cobalt", (0.013, 0.038, 0.157), rough=0.914)
linen = finish("Clean linen", (0.691, 0.578, 0.454), rough=0.857)
velvet = finish("Old rust", (0.173, 0.046, 0.011), rough=0.793)
white = finish("Ash dust", (0.216, 0.194, 0.171), rough=0.957)
stone = finish("Vesicular rock", (0.036, 0.026, 0.019), rough=0.851)
fire = finish("Ember light", (1, 0.581, 0.081), 0.087, 0.387, 1.77)
coal = finish("Banked fire", (0.803, 0.061, 0.009), 0.077, 0.539, 0.513)
glass = finish("Wet eye", (0.686, 0.577, 0.503), 0.261, 0.185)
plum = finish("Port", (0.077, 0.006, 0.013), rough=0.896)
wine = finish("Marsh teal", (0.017, 0.053, 0.066), rough=0.638)
warm = finish("Boiled sugar", (0.994, 0.791, 0.467), 0.017, 0.571, 2.281)
cold = finish("Cinnamon", (0.951, 0.211, 0.034), 0.017, 0.501, 2.281)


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
mm = 0.000633


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -119, 0.1),
    (-266, 97, -84, 86),
    (-244, 154, -76, 137),
    (-211, 178, -53, 171),
    (-172, 191, -36, 191),
    (-127, 198, -12, 191),
    (-78, 204, -4, 211),
    (-41, 201, 3, 216),
    (0, 186, 6, 217),
    (57, 179, 7, 217),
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
    f -= 39 * g(x - 111, z + 66, 58, 44) + 5 * g(x - 76, z + 57, 41, 38)
    f += 16 * g(x - 79, z, 52, 27) - 18 * g(x - 87, z - 41, 71, 32)
    f -= (
        21 * g(x, z - 17, 24, 57)
        + 57 * g(x + s * 3, z + 44, 26, 51)
        + 48 * g(x, z + 84, 39, 33)
    )
    f -= 29 * g(x - 37, z + 87, 19, 18) + 13 * g(x, z + 99, 18, 17)
    f += 13 * g(x - 29, z + 96, 9, 7) + 5 * g(x - 51, z + 86, 7, 14)
    f += 13 * g(x - 46 + (z + 93) * 0.67, z + 134, 8, 42)
    f -= 24 * g(x, z + 141, 76, 42) + 5 * g(x - 13, z + 119, 6, 17)
    f += 14 * g(x, z + 184, 48, 13) - 17 * g(x, z + 227, 46, 31)
    f += 7 * g(x - 84, z + 31 + 0.004 * (x - 85) ** 2, 43, 6)
    f += 6.1 * sin(0.29 * z - 0.0019 * x * x) * g(x, z - 92, 74, 37)
    f -= 24 * g(x - 34, z - 49, 29, 17)
    f += 5 * g(x - 11 - 0.134 * z, z - 38, 9, 39)
    return f + -17 * g(x - 149, z + 131, 37, 51)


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


tone = np.random.default_rng(128713).normal(0.969, 0.048, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.606, 0.384, 0.244]
pix[:, :, 0] += 0.134 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.068 * dapple(116, -69, 49, 31)
for i in range(126):
    u = rng.choice([1, -1]) * rng.randrange(22, 111)
    v = rng.randrange(83, 116)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.439, 0.771)
complexion = finish("Weathered", (0.196, 0.077, 0.032), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Odo • Old sun", width=W, height=D)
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
oval(head - 0.207 * Z, 0.111 * X, 0.107 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(s * (38 + 83 * u), 2 - 8 * u + f * (-11 + 15 * v), 2.1 + 7.6 * f)

    colour = finish("Toffee " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Odo iris " + str(s), width=192, height=64)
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
                    if r < 11 or 18 < r < 20
                    else (
                        (0.281 + tint, 0.121 + tint, 0.047 + tint)
                        if r <= 18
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
        z = 31 + 24 * sin(i * pi / 23) + s * 3 - 0.42 * i + rand(-3, 3)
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
    x = 159 * (u - 0.5)
    z = (
        -148
        - 21 * (2 * u - 1) ** 2
        + 5 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((1 if k else -2) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((16 if k else -17) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.38, 0.201, 0.117]) + grad * np.array(
    [-0.079, -0.103, -0.076]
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
    oval(
        head + 0.114 * s * X + 0.029 * Y - 0.029 * Z,
        0.036 * X,
        0.093 * Y,
        0.133 * Z,
        ash,
        H,
        21,
        13,
    )
    for j in range(59):
        a = j * 0.119
        p = (
            head
            + s * rand(0.089, 0.112) * X
            + rand(0.007, 0.052) * Y
            + rand(0.051, 0.121) * Z
        )
        q = (
            head
            + s * rand(0.124, 0.15) * X
            + rand(-0.043, 0.037) * Y
            + rand(-0.069, 0.039) * Z
        )
        end = facepos(s * rand(109, 159), rand(-241, -167), 7) + 0.017 * s * X

        def curl(t):
            u = 14 * t + a
            return (
                path([p, q, end], t)
                + 0.013 * cos(u) * X
                + 0.013 * sin(u) * Y
                + 0.009 * sin(2 * u) * Z
            )

        tube(
            curl,
            lambda t: 0.0092 * sin(pi * t) ** 0.57,
            H,
            hair if j % 3 else ash,
            29,
            5,
        )
        tube(lambda t: curl(t) + 0.006 * F, 0.0012, H, chalk, 24, 4)
    for j in range(26):
        x = 114 + j * 2
        p = facepos(s * x, -91, -9)
        q = facepos(s * x, -147, 11)
        end = facepos(s * (x - 29), -226, 6)
        tube(
            lambda t: path([p, q, end], t) + 0.003 * sin(18 * t + j) * X,
            0.002,
            H,
            hair,
            16,
            5,
        )
for j in range(49):
    x = 2 * j - 48
    p = facepos(x * 2, 119, -8)
    arc(
        [p, p + 0.015 * F + 0.027 * Z, p + 0.01 * F + 0.052 * Z - 0.011 * X],
        lambda t: 0.003 * sin(t * pi),
        H,
        hair,
    )


def cap(t, a):
    r, z = profile(
        [
            (0.128, 0.076),
            (0.133, 0.107),
            (0.197, 0.099),
            (0.201, 0.131),
            (0.169, 0.173),
            (0.082, 0.192),
            (0.001, 0.181),
        ],
        t,
    )
    u = 0.009 * cos(23 * a + 4 * t) * sin(pi * t)
    return (
        head
        - 0.034 * t * X
        + (r + u) * (sin(a) * X + cos(a) * F)
        + (z + 0.013 * sin(a) + u) * Z
    )


grid(
    28,
    63,
    lambda t, v: (cap(t, tau * v), H, uv(419 + 43 * sin(v * tau), 73 - 24 * t)),
    panel,
)
oval(head + 0.125 * Z, 0.138 * X, 0.15 * Y, 0.057 * Z, plum, H)
for t in [0.031, 0.129]:
    tube(lambda v: cap(t, v * tau), 0.004, H, gilt, 43, 6)
for i in range(43):
    a = pi * (i / 42 - 0.5)
    p = head + 0.117 * Z
    q = head + 0.136 * sin(a) * X + (0.034 + 0.135 * cos(a)) * Y + 0.039 * Z
    r = head + 0.132 * sin(a) * X + (0.029 + 0.141 * cos(a)) * Y - 0.089 * Z
    tube(
        lambda t: path([p, q, r], t) + 0.006 * sin(19 * t + i) * Y,
        0.011,
        H,
        hair if i % 3 else ash,
        21,
        5,
    )


def gown(t, a, extra=0):
    x, y, z = profile(
        [
            (0.519, 0.429, 0.253),
            (0.501, 0.419, 0.511),
            (0.453, 0.414, 0.814),
            (0.388, 0.379, 1.109),
            (0.411, 0.384, 1.333),
            (0.409, 0.336, 1.546),
            (0.356, 0.267, 1.683),
            (0.114, 0.133, 1.775),
        ],
        t,
    )
    r = (0.011 * sin(21 * a + 2 * t) + 0.007 * cos(19 * a + t * 5)) * (
        1 - 0.82 * t
    ) + extra
    return (x + r) * sin(a) * X + (y + r) * cos(a) * F + (z + 0.004 * sin(11 * a)) * Z


def gw(t, a):
    if t < 0.427:
        leaf = "Hem" if cos(a) > 0.516 else "Skirt." + str(1 if sin(a) > 0 else -1)
        return mix(leaf, "Root", ease((t - 0.179) / 0.236))
    return mix("Root", "Chest", ease((t - 0.451) / 0.182))


grid(
    41,
    84,
    lambda t, v: (
        gown(t, tau * v),
        gw(t, tau * v),
        uv(205 + 47 * sin(tau * v), 1141 - 337 * t),
    ),
    panel,
)
grid(
    6,
    33,
    lambda t, v: (gown(1, tau * v).lerp(head - 0.159 * Z, t), torso, (t, v)),
    blue,
)
tube(lambda v: gown(0.999, tau * v), 0.027, torso, linen, 46, 7)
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
    a = (v - 0.5) * 1.07
    u = 0.101 + 0.376 * t + 0.012 * sin(pi * v)
    return gown(u, a, 0.023), gw(u, a)


grid(41, 26, lambda t, v: (*apron(t, v), uv(354 + 311 * v, 1261 - 521 * t)), panel)
for i in range(5):
    tube(lambda t: gown(0.477 + i * 0.011, tau * t, 0.019), 0.014, waist, tar, 56, 6)
ring(gown(0.499, 0, 0.044), 0.071 * X, 0.048 * Z, 0.008, waist, gilt, 8, 7)
for s in sides:

    def bib(t, v):
        a = (0.46 - 0.188 * t) * (0.062 + v) * s
        return gown(0.977 - 0.241 * t, a, 0.037)

    grid(19, 13, lambda t, v: (bib(t, v), torso, (t, v)), linen)
    tube(lambda t: bib(0.949, t), 0.003, torso, white, 19, 6)
    for j in range(17):
        t = j / 16
        p = gown(0.872 - 0.221 * t, s * (1 - t) * 1.268, 0.048)
        ring(
            p, 0.017 * X + 0.011 * (-1) ** j * Y, 0.026 * Z, 0.006, torso, brass, 12, 6
        )
        if j % 3 == 1:
            bead(p, 0.012, torso, gilt)
    for j in range(11):
        p = gown(0.227 + j * 0.058, s * 0.677, 0.024)
        bead(p, 0.009, gw(0.227 + j * 0.058, 0), brass)
    tube(
        lambda t: gown(0.177 + t * 0.681, s * 0.701, 0.014),
        0.005,
        lambda t: gw(0.177 + t * 0.681, 0),
        gilt,
        33,
        6,
    )
p = gown(0.589, 0, 0.062)
oval(p, 0.063 * X, 0.017 * Y, 0.078 * Z, brass, torso, 19, 11)
ring(p + 0.014 * F, 0.053 * X, 0.062 * Z, 0.005, torso, gilt)
for s in sides:
    c = p + 0.022 * F
    arc([c - 0.033 * Z, c + 0.033 * Z], 0.004, torso, gilt)
    arc(
        [c + 0.017 * Z, c + 0.031 * s * X + 0.017 * Z, c + 0.028 * s * X - 0.007 * Z],
        0.003,
        torso,
        gilt,
    )
    arc(
        [
            c + 0.012 * s * X - 0.006 * Z,
            c + 0.028 * s * X - 0.015 * Z,
            c + 0.041 * s * X - 0.006 * Z,
        ],
        0.004,
        torso,
        gilt,
    )
p = V((-0.237, -0.361, 1.033))
for j in range(6):
    q = p + 0.021 * sin(tau * j / 6) * X + 0.019 * cos(tau * j / 6) * F
    arc(
        [q - 0.067 * X - 0.092 * Z, q + 0.053 * X + 0.149 * Z],
        0.014,
        waist,
        cedar if j % 2 else velvet,
        7,
        7,
    )
    bead(q - 0.067 * X - 0.092 * Z, 0.011, waist, tar)
for j in range(3):
    ring(p + 0.008 * j * Z, 0.047 * X - 0.021 * Z, 0.037 * Y, 0.005, waist, reed)
w = group("Mouse")
p = mouse + 0.035 * Z
oval(p, 0.062 * X, 0.043 * Y, 0.049 * Z, tar, w, 21, 13)
q = p + 0.048 * X + 0.029 * F + 0.01 * Z
oval(q, 0.039 * X, 0.029 * Y, 0.034 * Z, reed, w, 18, 11)
for s in sides:
    r = q + 0.022 * s * X + 0.014 * Z
    oval(r, 0.016 * X, 0.007 * Y, 0.024 * Z, reed, w, 14, 9)
    oval(r + 0.005 * F, 0.013 * X, 0.005 * Y, 0.021 * Z, blush, w, 13, 8)
    r = q + 0.017 * s * X + 0.027 * F
    bead(r, 0.006, w, fold)
    bead(r + 0.005 * F, 0.002, w, pearl)
    for i in range(3):
        arc(
            [
                q + 0.033 * F - 0.016 * Z,
                q + 0.063 * s * X + 0.061 * F - 0.031 * Z + 0.021 * i * Z,
            ],
            0.00055,
            w,
            ash,
            5,
            3,
        )
    arc(
        [
            p + 0.014 * s * X,
            p + 0.038 * s * X + 0.017 * F - 0.047 * Z,
            p + 0.032 * s * X + 0.047 * F - 0.046 * Z,
        ],
        0.008,
        w,
        skin,
    )
bead(q + 0.034 * F - 0.012 * Z, 0.008, w, blush)
arc(
    [
        p - 0.05 * X,
        p - 0.11 * X - 0.033 * Z,
        p - 0.136 * X + 0.089 * Y - 0.048 * Z,
        p - 0.181 * X + 0.039 * Y - 0.099 * Z,
    ],
    lambda t: 0.006 - 0.004 * t,
    w,
    skin,
    21,
    6,
)
# The clerk's mouse has a flat shoulder perch, stitched into the velvet yoke.
for s in sides:
    p = V((s * 0.328, -0.065, 1.666))
    oval(p, 0.168 * X, 0.189 * Y, 0.107 * Z, plum, torso, 27, 16)
    oval(p + 0.073 * Z, 0.113 * X, 0.116 * Y, 0.023 * Z, velvet, torso, 23, 11)
    for i in range(2):
        ring(
            p + 0.032 * i * Z,
            (0.165 - 0.004 * i) * X,
            (0.188 - 0.005 * i) * Y,
            0.007,
            torso,
            brass,
        )
    for j in range(24):
        a = tau * j / 24
        bead(p + 0.167 * cos(a) * X + 0.19 * sin(a) * Y, 0.009, torso, gilt)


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
        [0.131, 0.139, 0.128, 0.113, 0.102, 0.096, 0.091, 0.088, 0.066],
        lambda u, v: uv(391 + 37 * sin(tau * v), 892 + 162 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(301 + 29 * sin(tau * v), 1471 - u * 46)),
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
        [0.141, 0.161, 0.167, 0.146, 0.138, 0.147, 0.129, 0.081, 0.057],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.089 * X, 0.088 * Y, 0.087 * Z, group(upper), (388, 295))
    for j in range(8):
        u = 0.399 + 0.049 * j
        tube(
            lambda v: sleeve(u + 0.017 * cos(6 * v * tau + j), v),
            0.018,
            sw(u),
            velvet if j != 7 else gilt,
            39,
            7,
        )
    tube(lambda v: sleeve(0.92, v), 0.013, sw(0.92), linen, 31, 7)
    for j in range(4):
        bead(sleeve(0.734 + 0.052 * j, 0.21), 0.01, sw(0.734 + 0.052 * j), brass)
    w = group(f"Hand.{s}")
    c = h + 0.083 * F + 0.036 * Z
    oval(h + 0.034 * F + 0.028 * Z, 0.047 * X, 0.051 * Y, 0.061 * Z, skin, w, 18, 11)
    for j in range(4):
        p = c + 0.024 * (j - 1.5) * Z
        pts = [
            p + 0.047 * s * X + 0.047 * Y,
            p + 0.047 * s * X + 0.006 * F,
            p + 0.024 * s * X + 0.033 * F + 0.014 * Z,
            p - 0.014 * s * X + 0.031 * F + 0.009 * Z,
            p - 0.03 * s * X + 0.009 * F,
        ]
        arc(pts, lambda t: 0.0137 - 0.004 * t, w, skin, 17, 7)
        bead(pts[3] + 0.008 * F, 0.006, w, nail)
    arc(
        [
            h - 0.021 * s * X,
            c - 0.034 * s * X + 0.043 * Y,
            c - 0.029 * s * X + 0.012 * Z,
        ],
        0.015,
        w,
        skin,
    )
    if s < 0:
        w = group("Scoop")
        arc([c - 0.129 * Z, c + 0.152 * Z], 0.021, w, tar, 8, 11)
        for j in [-1, 1]:
            r = c + j * 0.121 * Z
            ring(r, 0.024 * X, 0.024 * Y, 0.006, w, gilt, 19, 6)
        bead(c - 0.131 * Z, 0.026, w, brass)
        p = c + 0.096 * X + 0.156 * Z

        def bowl(t, a):
            return (
                p
                + 0.134 * sin(t * pi / 2) * cos(a) * X
                + 0.091 * sin(t * pi / 2) * sin(a) * Y
                - 0.079 * cos(t * pi / 2) * Z
            )

        grid(19, 36, lambda t, v: (bowl(t, tau * v), w, (t, v)), brass)
        ring(p, 0.134 * X, 0.091 * Y, 0.005, w, gilt, 34, 6)
        oval(p, 0.127 * X, 0.084 * Y, 0.051 * Z, chalk, w, 21, 11)
        for i in range(112):
            a = rand(0, tau)
            r = rand(0, 0.935)
            q = (
                p
                + 0.12 * cos(a) * r * X
                + 0.076 * sin(a) * r * Y
                + 0.051 * sqrt(1 - r * r) * Z
            )
            oval(q, 0.012 * X, 0.011 * Y, 0.014 * Z, pearl if i % 2 else linen, w, 5, 4)
        for i in range(29):
            bead(
                p + rand(-0.046, 0.034) * X + rand(-0.029, 0.026) * Y + 0.063 * Z,
                rand(0.002, 0.006),
                w,
                cedar,
            )
    else:
        w = group("Teapot")
        p = c - 0.291 * Z
        tube(
            lambda t: c + 0.124 * cos(pi * t) * X + 0.146 * (sin(pi * t) - 1) * Z,
            0.016,
            w,
            charcoal,
            33,
            9,
        )
        ceramic = finish("Faience", (0.724, 0.682, 0.597), 0.071, 0.19)
        oval(p, 0.166 * X, 0.153 * Y, 0.134 * Z, ceramic, w, 37, 21)
        for j in [-1, 1]:
            bead(p + 0.118 * j * X + 0.119 * Z, 0.027, w, brass)
        for z in [-0.119, 0.114, 0.139]:
            ring(p + z * Z, 0.088 * X, 0.086 * Y, 0.01, w, blue)
        oval(p + 0.139 * Z, 0.096 * X, 0.096 * Y, 0.024 * Z, ceramic, w, 23, 11)
        bead(p + 0.173 * Z, 0.018, w, ceramic)
        arc(
            [
                p + 0.129 * X,
                p + 0.196 * X + 0.021 * Z,
                p + 0.223 * X + 0.091 * Z,
                p + 0.269 * X + 0.139 * Z,
            ],
            lambda t: 0.049 - 0.031 * t,
            w,
            ceramic,
            24,
            11,
        )
        q = p + 0.269 * X + 0.139 * Z
        ring(q, 0.023 * X - 0.013 * Z, 0.021 * Y, 0.004, w, blue)
        oval(q, 0.022 * X - 0.013 * Z, 0.021 * Y, 0.003 * Z, tar, w, 17, 9)
        for j in range(12):
            a = j * tau / 12

            def sprig(t, v):
                b = a + 0.079 * sin(6 * t) + v
                z = 1.474 * t - 0.757
                return (
                    p
                    + 0.169 * cos(z) * sin(b) * X
                    + 0.156 * cos(z) * cos(b) * F
                    + 0.136 * sin(z) * Z
                )

            tube(lambda t: sprig(t, 0), 0.0027, w, blue, 19, 5)
            for k in range(6):
                t = 0.1 + 0.128 * k
                tube(
                    lambda u: sprig(t + 0.131 * u, (-1) ** k * 0.161 * u),
                    lambda u: 0.007 * sin(pi * u) ** 0.72,
                    w,
                    blue,
                    9,
                    6,
                )
        for j in range(2):
            tube(
                lambda t: q
                + t * 0.117 * Z
                + 0.012 * sin(8 * t + j) * X
                + 0.014 * sin(4 * t + j) * Y,
                lambda t: 0.0027 * sin(pi * t) ** 0.71,
                w,
                white,
                17,
                5,
            )

for s in sides:
    p = V((s * 0.397, -2.149, 0.041))
    w = group(f"Brew.{s}")
    ring(p, 0.553 * X, 0.553 * Y, 0.007, w, warm if s < 0 else cold, 51, 7)
    for j in range(11):
        a = tau * j / 11
        d = cos(a) * X + sin(a) * Y
        e = cos(a) * Y - sin(a) * X
        if s < 0:
            for i in range(14 if not j else 0):
                t = i / 14
                q = (
                    p
                    + 0.903 * t * Y
                    + (0.755 + 0.464 * t + 0.274 * t * (1 - t)) * Z
                    + 0.039 * sin(i * 2) * X
                )
                oval(
                    q,
                    0.021 * X,
                    0.018 * Y,
                    0.026 * Z,
                    warm if i % 4 else chalk,
                    w,
                    6,
                    5,
                )
            for i in range(10):
                t = i * 0.091
                q = (
                    p
                    + 0.441 * t * d
                    + (0.091 + 0.724 * sin(2.661 * t) + 0.147 * sin(j * 3) * t) * Z
                )
                oval(
                    q,
                    0.031 * d,
                    0.031 * e,
                    0.034 * Z,
                    warm if i % 4 else chalk,
                    w,
                    5,
                    4,
                )
        else:
            if j == 0:
                tube(
                    lambda t: p
                    + 0.179 * t * X
                    + 1.088 * t * Y
                    + (0.67 + 0.362 * t + 0.135 * t * (1 - t)) * Z,
                    lambda t: 0.021 - 0.012 * t,
                    w,
                    cold,
                    26,
                    6,
                )
            tube(
                lambda t: p
                + (0.181 + 0.329 * t) * d
                + 0.071 * sin(7 * t) * e
                + (0.831 + 0.164 * sin(5 * a)) * sin(t * pi) * Z,
                lambda t: 0.022 * (1 - 0.716 * t),
                w,
                cold,
                24,
                6,
            )

mesh.finish("Boiling point")
counts = dict(Idle=146, Move=69, Attack=112, Hit=36, Victory=132, Yield=103)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 112, b / 112, c / 112, d / 112)

    walk = float(name == "Move")
    taste = beat("Idle", 0.034, 0.241, 0.323, 0.562)
    twitch = beat("Idle", 0.365, 0.529, 0.576, 0.871)
    check = cue(2, 14, 18, 26)
    gather = cue(14, 25, 28, 37)
    scatter = cue(25, 39, 43, 53)
    lift = cue(43, 53, 56, 64)
    pour = cue(53, 65, 69, 83)
    wipe = cue(70, 84, 91, 107)
    knock = beat("Hit", 0.016, 0.152, 0.213, 0.537)
    catch = beat("Hit", 0.194, 0.447, 0.511, 0.913)
    salute = beat("Victory", 0.054, 0.318, 0.636, 0.963)
    toast = beat("Victory", 0.278, 0.512, 0.581, 0.793)
    lose = beat("Yield", 0.017, 0.572)
    lower = beat("Yield", 0.316, 0.891)
    shift = V(
        (
            0.013 * sin(p)
            + 0.059 * walk * cos(p)
            - 0.026 * taste
            + 0.047 * check
            - 0.061 * gather
            - 0.093 * scatter
            + 0.067 * lift
            + 0.093 * pour
            - 0.051 * wipe
            - 0.073 * knock
            + 0.043 * salute
            + 0.037 * lose,
            0.007 * cos(p)
            + 0.037 * check
            + 0.044 * gather
            - 0.236 * scatter
            + 0.046 * lift
            - 0.213 * pour
            + 0.084 * wipe
            + 0.127 * knock
            - 0.119 * salute
            - 0.059 * lose,
            -0.021
            + 0.013 * sin(p)
            - 0.021 * walk
            - 0.019 * walk * cos(2 * p)
            - 0.069 * check
            - 0.052 * scatter
            - 0.063 * pour
            - 0.071 * knock
            - 0.031 * catch
            - 0.048 * lose,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.151 * cos(phase) * Y + 0.143 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.207 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.043
                    + 0.011 * sin(p)
                    + 0.079 * walk
                    + 0.081 * check
                    + 0.044 * pour
                    + 0.074 * knock
                    + 0.081 * lose
                ),
            )
            @ Q(X, -0.061 - 0.127 * walk * cos(phase) - 0.062 * scatter - 0.078 * lose),
        )
    key(
        "Hem",
        Q(
            X,
            -0.041
            - 0.213 * walk
            - 0.067 * check
            - 0.134 * pour
            - 0.091 * knock
            - 0.146 * lower,
        ),
    )
    turn = Q(
        Z,
        0.039 * sin(p)
        + 0.079 * walk * cos(p)
        - 0.131 * taste
        - 0.117 * check
        - 0.236 * gather
        + 0.291 * scatter
        + 0.171 * lift
        - 0.33 * pour
        + 0.159 * wipe
        - 0.163 * knock
        + 0.111 * salute
        - 0.069 * lose,
    ) @ Q(
        X,
        0.017 * cos(p)
        + 0.039 * walk
        + 0.089 * taste
        + 0.141 * check
        - 0.087 * gather
        + 0.089 * scatter
        + 0.057 * pour
        - 0.148 * knock
        + 0.136 * catch
        - 0.083 * salute
        + 0.199 * lower,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.048 * cos(p)
            - 0.081 * walk * cos(p)
            - 0.261 * taste
            + 0.366 * twitch
            - 0.219 * check
            - 0.271 * gather
            - 0.217 * scatter
            + 0.191 * lift
            + 0.379 * pour
            - 0.291 * wipe
            - 0.397 * knock
            - 0.181 * salute
            + 0.228 * lower,
        )
        @ Q(
            X,
            -0.079
            + 0.033 * sin(p)
            + 0.224 * taste
            + 0.161 * twitch
            + 0.24 * check
            - 0.061 * gather
            + 0.094 * scatter
            + 0.139 * lift
            + 0.213 * pour
            + 0.251 * catch
            - 0.126 * salute
            - 0.134 * toast
            + 0.274 * lower,
        )
        @ Q(
            Y,
            -0.036
            + 0.047 * sin(p)
            - 0.161 * taste
            + 0.129 * twitch
            + 0.149 * check
            + 0.119 * scatter
            - 0.221 * pour
            - 0.173 * knock
            + 0.141 * salute
            + 0.161 * lose,
        ),
    )
    key(
        "Mouse",
        Q(
            Z,
            0.261 * sin(3 * p)
            + 0.524 * taste
            - 0.618 * check
            + 0.761 * scatter
            - 0.757 * pour
            + 0.881 * knock
            + 0.419 * toast
            - 0.583 * lower,
        )
        @ Q(X, 0.137 * sin(4 * p) + 0.206 * twitch - 0.171 * lift),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.031 * cos(p)
                    + 0.157 * taste
                    - 0.06 * twitch
                    + 0.059 * check
                    - 0.171 * gather
                    + 0.162 * scatter
                    - 0.091 * lift
                    + 0.183 * wipe
                    - 0.113 * knock
                    + 0.094 * salute
                    + 0.069 * toast
                    - 0.131 * lose,
                    0.129 * walk * cos(p)
                    + 0.081 * taste
                    + 0.043 * check
                    + 0.106 * gather
                    - 0.296 * scatter
                    + 0.099 * lift
                    - 0.081 * pour
                    - 0.104 * wipe
                    + 0.027 * knock
                    - 0.121 * salute
                    + 0.079 * lose,
                    0.014 * sin(p)
                    - 0.183 * walk
                    + 0.081 * taste
                    - 0.119 * twitch
                    + 0.033 * check
                    + 0.269 * gather
                    - 0.187 * scatter
                    - 0.169 * lift
                    - 0.066 * pour
                    + 0.191 * wipe
                    + 0.183 * knock
                    + 0.079 * salute
                    + 0.146 * toast
                    - 0.451 * lower,
                )
            )
            tilt = Q(
                Y,
                0.061 * sin(p)
                - 0.181 * taste
                - 0.191 * gather
                + 0.263 * scatter
                + 0.134 * wipe
                - 0.271 * knock
                + 0.143 * salute,
            ) @ Q(
                X,
                -0.059
                + 0.074 * cos(p)
                - 0.147 * walk
                - 0.224 * check
                - 0.417 * gather
                + 1.477 * scatter
                + 0.291 * lift
                - 0.171 * wipe
                - 0.129 * knock
                + 0.174 * toast
                - 0.463 * lower,
            )
            rot = Q(
                X,
                0.084 * cos(p)
                - 0.127 * walk
                - 0.113 * gather
                + 1.357 * scatter
                + 0.221 * lift
                - 0.229 * knock
                - 0.296 * lower,
            )
        else:
            goal = h + V(
                (
                    0.091 * walk
                    + 0.054 * taste
                    - 0.161 * twitch
                    + 0.041 * check
                    + 0.073 * gather
                    + 0.103 * scatter
                    - 0.081 * lift
                    - 0.112 * pour
                    + 0.114 * wipe
                    + 0.051 * knock
                    - 0.134 * salute
                    - 0.026 * toast
                    + 0.119 * lose,
                    -0.121 * walk * cos(p)
                    - 0.126 * twitch
                    - 0.116 * check
                    + 0.149 * scatter
                    - 0.149 * lift
                    - 0.479 * pour
                    + 0.121 * wipe
                    + 0.114 * knock
                    - 0.147 * salute
                    - 0.041 * toast
                    - 0.064 * lose,
                    0.031 * cos(p)
                    + 0.071 * walk
                    + 0.214 * twitch
                    + 0.331 * check
                    + 0.117 * gather
                    + 0.183 * scatter
                    + 0.551 * lift
                    + 0.301 * pour
                    + 0.119 * wipe
                    + 0.286 * knock
                    + 0.251 * salute
                    + 0.331 * toast
                    - 0.264 * lose,
                )
            )
            tilt = (
                Q(Z, -0.681 * pour)
                @ Q(
                    Y,
                    0.037 * cos(p)
                    + 0.191 * walk * sin(p)
                    - 0.126 * twitch
                    + 0.139 * check
                    - 0.156 * lift
                    + 1.286 * pour
                    + 0.207 * knock
                    - 0.146 * toast
                    + 0.22 * lower,
                )
                @ Q(
                    X,
                    0.071 * sin(2 * p)
                    - 0.112 * walk
                    - 0.126 * gather
                    + 0.211 * scatter
                    - 0.194 * lift
                    + 0.243 * pour
                    - 0.163 * wipe
                    + 0.172 * catch
                    - 0.161 * toast,
                )
            )
            rot = (
                Q(Z, -0.641 * pour)
                @ Q(
                    Y,
                    0.039 * sin(p)
                    - 0.113 * check
                    + 0.126 * knock
                    - 0.063 * lift
                    + 1.165 * pour,
                )
                @ Q(
                    X,
                    0.091 * cos(p)
                    + 0.134 * walk
                    - 0.116 * lift
                    + 0.123 * pour
                    - 0.213 * salute
                    + 0.137 * lower,
                )
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.812 * s * X + 0.137 * Y - 0.851 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
        key("Scoop" if s < 0 else "Teapot", rot.inverted() @ tilt)
        n = f"Brew.{s}"
        key(n, Q(), -shift)
        j = 41 if s < 0 else 66
        b = rig.pose.bones[n]
        b.scale = (0.0002 + 0.9998 * cue(j - 7, j, j + 4, j + 15),) * 3
        b.keyframe_insert("scale", frame=round(t * counts[name]))


bake(rig, tuple(counts.values()), pose)
