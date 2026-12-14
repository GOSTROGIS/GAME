"""Osse Bellam • Newly returned cooper. Blender 4.3 -- model.glb."""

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
    "Osse Bellam", bpy.data.armatures.new("Tomorrow’s callers")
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
rng = random.Random(237168)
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
    hip = V((s * 0.149, 0, 1.05))
    knee = V((s * 0.167, -0.078, 0.578))
    ankle = V((s * 0.198, 0.004 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.267, 0, 1.663))
    elbow = V((s * 0.458, 0.021, 1.399))
    wrist = V((-0.524, -0.339, 1.616)) if s < 0 else V((0.483, -0.341, 1.249))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Stave.{s}", root + 0.231 * s * X, root + 0.319 * s * X - 0.363 * Z, "Root")
    k = V((s * 0.241, 0.039, 1.661))
    joint(f"Drape.{s}", k, k + 0.116 * Y - 0.469 * Z, "Chest")
    k = V((s * 0.094, -0.226, 1.528 + 0.061 * s))
    joint(f"Knot.{s}", k, k - 0.188 * Z, "Chest")
palm = arms[-1][2] + 0.087 * Z
for i in range(5):
    p = palm + (0.053 * X - 0.019 * Z if i == 4 else 0.029 * (i - 1.5) * X + 0.03 * Z)
    joint(f"Palm.{i}", p, p + 0.068 * Z, "Hand.-1")
paperroot = arms[1][2] + 0.083 * F + 0.042 * Z
joint("List", paperroot, paperroot + 0.113 * F, "Hand.1")
for i in range(3):
    p = paperroot + (0.107 + 0.076 * i) * F
    joint(f"Name.{i}", p, p + 0.076 * F, "List" if i == 0 else f"Name.{i-1}")
for s in sides:
    c = V((0.302 * s, -1.948, 0.058))
    joint(f"Caller.{s}", c, c + 0.177 * Z, "Root")
    for i in range(5):
        p = c + (
            0.116 * s * X + 0.159 * Z if i == 4 else 0.059 * (i - 1.5) * X + 0.264 * Z
        )
        joint(f"Wave.{s}.{i}", p, p + 0.135 * Z, f"Caller.{s}")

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
    Path(__file__).resolve().parents[3] / "site/factions/tide_mothers/osse_bellam.png"
)
panel = mesh.front = paint(
    "Cooper apron", painting if painting.is_file() else Path("osse_bellam.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Deep tan", (0.195, 0.093, 0.056), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Slate", (0.106, 0.086, 0.074), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.292, 0.264, 0.216), rough=0.784)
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
pink = finish("New hands", (0.577, 0.213, 0.157), rough=0.439)
rose = finish("Palm lines", (0.317, 0.09, 0.063), rough=0.661)
nail = finish("Shell pink", (0.689, 0.367, 0.271), rough=0.457)
kelp = finish("Kelp", (0.053, 0.061, 0.012), 0.101, 0.264)
stem = finish("Seaweed midrib", (0.117, 0.109, 0.019), 0.188, 0.277)
cord = finish("The second knot", (0.347, 0.016, 0.009), 0.021, 0.616)
red = finish("Twine", (0.192, 0.007, 0.004), rough=0.571)
cap = finish("Indigo hat", (0.029, 0.021, 0.047), rough=0.821)
paper = finish("Caller list", (0.581, 0.411, 0.239), rough=0.836)
salt = finish("Shore foam", (0.248, 0.606, 0.577), 0.117, 0.281, 0.637)
light = finish("Returning hands", (0.984, 0.327, 0.169), 0.074, 0.291, 0.671)
sash = finish("Tarred hem", (0.013, 0.009, 0.017), rough=0.686)
glass = finish("Ocean glass", (0.053, 0.129, 0.137), 0.426, 0.187)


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
mm = 0.000568


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -101, 0.1),
    (-269, 53, -102, 71),
    (-249, 111, -91, 111),
    (-214, 147, -53, 158),
    (-172, 167, -33, 183),
    (-113, 181, -18, 191),
    (-78, 191, -3, 205),
    (-39, 187, 1, 216),
    (0, 176, 5, 217),
    (58, 174, 12, 222),
    (116, 166, 22, 218),
    (167, 141, 29, 189),
    (218, 117, 34, 144),
    (257, 71, 35, 87),
    (283, 1, 33, 1),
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
    f = 0.083 * x * g(x, z + 61, 103, 43)
    x = abs(x)
    f -= 39 * g(x - 121, z + 61, 61, 39) + 21 * g(x - 72, z + 53, 67, 39)
    f += 17 * g(x - 78, z, 53, 27) - 19 * g(x - 89, z - 48, 74, 31)
    f -= (
        26 * g(x, z - 13, 29, 58)
        + 46 * g(x, z + 41, 34, 56)
        + 61 * g(x, z + 71, 38, 29)
    )
    f -= 43 * g(x - 39, z + 84, 24, 21) + 21 * g(x, z + 97, 18, 18)
    f += 17 * g(x - 33, z + 94, 11, 8) + 9 * g(x - 58, z + 79, 6, 16)
    f += 19 * g(x - 51 + (z + 83) * 0.683, z + 126, 8, 46) - 15 * g(
        x - 61 + (z + 85) * 0.749, z + 133, 13, 42
    )
    f -= 37 * g(x, z + 149, 81, 44) + 7 * g(x - 15, z + 113, 7, 22)
    f += 14 * g(x, z + 194, 64, 16) - 18 * g(x, z + 222, 53, 31)
    f += 6 * cos(0.367 * z - 0.136 * x) * g(x - 139, z + 11, 41, 29) + 9 * g(
        x - 87, z + 34 + 0.005 * (x - 87) ** 2, 39, 6
    )
    f += 6 * sin(0.281 * z + 0.0013 * x * x) * g(x - 51, z - 87, 101, 39) + 6 * g(
        x - 17 - 0.17 * z, z - 46, 6, 34
    )
    f += 17 * g(x, z + 151 - 0.002 * x**2, 61, 15)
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


tone = np.random.default_rng(4761).normal(0.969, 0.067, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.492, 0.351, 0.278]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Tide line", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Osse • Salt wind", width=W, height=D)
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


grid(111, 129, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.094 * X, 0.104 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (38 + 83 * u),
            -6 + 9 * u + f * (-9 + 20 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Sea glass " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Osse iris " + str(s), width=192, height=64)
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
                        (0.216 + tint, 0.231 + tint, 0.193 + tint)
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
        lambda t: facepos(s * (17 + 33 * t), -101 + 5 * t + 7 * sin(pi * t), 3),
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
    for j in range(4):
        tube(
            lambda t: facepos(s * (108 + 49 * t), -3 + (j - 2) * (2 + 8 * t), 1.9),
            lambda t: 0.00121 * sin(t * pi),
            H,
            fold,
            12,
            5,
        )
    tube(
        lambda t: facepos(s * (53 + 49 * t), -84 - 56 * t, 2.9),
        lambda t: 0.0017 * sin(pi * t),
        H,
        fold,
        19,
        5,
    )
    for j in range(2):
        tube(
            lambda t: facepos(s * (1 + 93 * t), 79 + j * 19 + 9 * cos(t * 5), 1.1),
            lambda t: 0.00082 * sin(t * pi),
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
        z = 27 + 27 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([hair, ash, fold]),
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
    oval(facepos(s * 37, -98, 4.7), 0.006 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 179, -2, -67)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 202 * (u - 0.5)
    z = (
        -151
        + 28 * (2 * u - 1) ** 2
        + 11 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((14 if k else -21) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((28 if k else -42) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (15.4 + 7.9 * sin(pi * v) - 17.6 * v**3))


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
rgba[:, :, :3] = np.array([0.381, 0.251, 0.179]) + grad * np.array(
    [-0.069, -0.154, -0.117]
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
# A broad laugh. Uneven incisors appear between the moustache and lower lip.
for i in range(10):
    u = 0.118 + 0.084 * i
    q = mouth(u, 0, 1)
    oval(
        q - 0.0037 * Z - 0.0015 * F,
        0.00496 * X,
        0.0021 * Y,
        rand(0.0037, 0.00543) * Z,
        scour,
        H,
        10,
        7,
    )
    if i not in [2, 7]:
        oval(
            mouth(u, 0, 0) + 0.0014 * Z - 0.0011 * F,
            0.0041 * X,
            0.0021 * Y,
            0.0026 * Z,
            scour,
            H,
            8,
            6,
        )
oval(
    mouth(0.494, 0, 0) + 0.0037 * Z - 0.0024 * F,
    0.021 * X,
    0.002 * Y,
    0.0036 * Z,
    rose,
    H,
    14,
    7,
)
for s in sides:
    for j in range(30):
        p = facepos(s * (4 + 1.61 * j), -107 + 5 * cos(j + 0.2), 11)
        q = facepos(s * (83 + 1.47 * j), -128 - 1.672 * j, 18)
        arc(
            [p, p.lerp(q, 0.542) + 0.009 * Z + 0.015 * F, q],
            lambda t: 0.0037 * (1.019 - t),
            H,
            hair if j % 2 else ash,
            12,
            5,
        )
    for j in range(82):
        x = rand(1, 153)
        z = -204 + 0.0027 * x**2 + rand(-4, 9)
        p = facepos(s * x, z, 4)
        end = (
            head
            + 0.00073 * s * x * X
            + (0.149 - 0.000341 * x) * F
            - (0.211 - 0.000512 * x + rand(-0.017, 0.017)) * Z
        )

        def lock(t):
            return (
                p.lerp(end, t)
                + 0.024 * sin(pi * t) * F
                + 0.012 * sin((12 + j % 9) * t + j) * X
                + 0.012 * cos((16 + j % 11) * t + j) * Y
                + 0.007 * sin(19 * t + j) * Z
            )

        tube(
            lock,
            lambda t: 0.0059 * (1.047 - t),
            H,
            rng.choice([hair, ash, ash, scour]),
            17,
            5,
        )
        if not j % 13:
            q = lock(0.934)
            arc([q, q - 0.034 * Z], lambda t: 0.002 * (1 - 0.4 * t), H, silver)
            bead(q - 0.037 * Z, 0.0037, H, pearl)
    for j in range(21):
        a = rand(1.203, 2.991)
        c = head + 0.114 * sin(a) * s * X + 0.128 * cos(a) * F + 0.047 * Z
        tube(
            lambda t: c
            + (0.024 * s * X - 0.181 * Z + 0.047 * Y) * t
            + 0.019 * sin(17 * t + j) * X
            + 0.021 * cos(17 * t + j) * Y,
            lambda t: 0.0087 * (1.013 - t),
            H,
            ash if j % 3 else hair,
            21,
            5,
        )


# His half-staved crown remains wedged in the puckered cap.
def bonnet(t, v):
    a = v * tau
    r = (0.131 + 0.009 * cos(13 * a + 6 * t)) * cos(t * pi / 2) ** 0.457
    return (
        head
        + r * (sin(a) * X + 1.161 * cos(a) * F)
        + (0.041 + 0.147 * t + (0.029 * cos(a) + 0.027 * sin(a)) * (1 - t)) * Z
        + t * 0.021 * Y
    )


grid(16, 51, lambda t, v: (bonnet(t, v), H, (t, v)), cap)
for j in range(3):
    tube(lambda t: bonnet(0.056 * j, t), 0.013, H, cap if j != 1 else sash, 52, 6)


def band(t):
    a = tau * t
    return (
        head
        + 0.119 * sin(a) * X
        + 0.143 * cos(a) * F
        + (0.107 + 0.019 * sin(a) + 0.019 * cos(a)) * Z
    )


tube(band, 0.013, H, brass, 44, 8)
for j in range(18):
    c = band(j / 18)
    d = sin(tau * j / 18) * X + cos(tau * j / 18) * F
    v = Z.cross(d)
    bead(c + 0.016 * d, 0.006, H, glass)
    if j % 3:
        continue
    arc(
        [c, c + 0.036 * Z, c + 0.057 * Z + 0.016 * d],
        lambda t: 0.011 * (1.021 - t),
        H,
        gilt,
        9,
        6,
    )
    for s in sides:
        arc(
            [
                c + 0.016 * Z,
                c + 0.017 * s * v + 0.037 * Z,
                c + 0.024 * s * v + 0.031 * Z,
            ],
            lambda t: 0.006 * (1.015 - t),
            H,
            brass,
            8,
            5,
        )


# Damp linen under a girdled hide apron.
def body(t, a):
    x, y, z = profile(
        [
            (0.303, 0.216, 1.012),
            (0.261, 0.212, 1.166),
            (0.279, 0.233, 1.361),
            (0.314, 0.234, 1.492),
            (0.292, 0.176, 1.619),
            (0.159, 0.141, 1.723),
            (0.091, 0.101, 1.748),
        ],
        t,
    )
    r = (0.006 * sin(a * 21 + t * 7) + 0.009 * cos(a * 19 - t * 9)) * (1 - 0.331 * t)
    return sin(a) * (x + r) * X + cos(a) * (y + r) * F + z * Z


def cw(t):
    return mix("Root", "Chest", ease((t - 0.086) / 0.341))


grid(
    33,
    59,
    lambda t, v: (body(t, tau * v), cw(t), uv(334 + 23 * cos(tau * v), 478 - 159 * t)),
    panel,
)
grid(
    8,
    51,
    lambda t, v: (
        body(1, tau * v).lerp(head - 0.169 * Z, t),
        torso,
        uv(328 + 22 * v, 326 + 24 * t),
    ),
    panel,
)
for s in sides:
    arc(
        [
            head - 0.091 * Z + 0.061 * s * X,
            head - 0.196 * Z + 0.066 * F + 0.081 * s * X,
            head - 0.261 * Z + 0.094 * F + 0.039 * s * X,
        ],
        lambda t: 0.027 * sin(pi * t),
        torso,
        skin,
    )
    tube(
        lambda t: body(0.94 - 0.331 * t, s * (1.711 - 1.681 * t)) + 0.017 * F,
        0.031,
        torso,
        panel,
        24,
        8,
        sampled(344, 379, 39, 51),
    )


def apron(t, v):
    a = (v - 0.5) * (1.571 + 0.614 * (1 - t))
    return (
        body(0.812 * t, a) + 0.024 * (sin(a) * X + cos(a) * F) - 0.039 * cos(2 * a) * Z
    )


grid(
    21,
    37,
    lambda t, v: (apron(t, v), cw(0.812 * t), uv(479 + 113 * v, 629 - 269 * t)),
    panel,
)


def hem(t, v):
    a = (v - 0.5) * (1.583 + 0.531 * t)
    r = 0.39 - 0.073 * t + 0.011 * cos(21 * a + 11 * t)
    return (
        r * (sin(a) * X + cos(a) * F)
        + (0.484 + 0.043 * sin(a * 4) + 0.011 * cos(21 * a) + 0.632 * t) * Z
    )


grid(
    24,
    43,
    lambda t, v: (
        hem(t, v),
        mix("Hem", "Root", ease((t - 0.396) * 2)),
        uv(423 + 173 * v, 1072 - 471 * t),
    ),
    panel,
)
for v in [0, 1]:
    tube(
        lambda t: hem(t, v),
        0.007,
        lambda t: mix("Hem", "Root", ease((t - 0.396) * 2)),
        tar,
        27,
        5,
    )
    stitch(
        lambda t: hem(t, 0.029 + v * 0.942) + 0.004 * F,
        lambda t: mix("Hem", "Root", ease((t - 0.396) * 2)),
        reed,
        26,
        0.002,
    )


def buckle(c, x, y, w):
    for s in sides:
        arc([c + x * s - y, c + x * s + y], 0.006, w, brass)
        arc([c - x + y * s, c + x + y * s], 0.006, w, brass)
    arc([c, c + x * 1.2], 0.005, w, gilt)


for j in range(3):
    tube(
        lambda t: 0.321 * sin(tau * t) * X
        + 0.311 * cos(tau * t) * F
        + (1.128 + 0.026 * j) * Z,
        0.027,
        waist,
        tar,
        43,
        7,
    )
buckle(V((-0.053, -0.342, 1.161)), 0.057 * X, 0.041 * Z, waist)
# The split oak skirt: each plate has a copper facing on the hoops.
for s in sides:
    w = group(f"Stave.{s}")
    for i in range(7):

        def stave(t, v):
            a = s * (0.961 + (i + v) * 0.301 - 0.071 * t)
            r = 0.426 - 0.124 * t + 0.013 * sin(i * 3.71)
            return (
                r * (sin(a) * X + cos(a) * F)
                + (0.622 + 0.051 * cos(1.67 * i) + 0.504 * t) * Z
            )

        grid(
            9,
            5,
            lambda t, v: (
                stave(t, v),
                w,
                uv(293 + 46 * v + 21 * (i % 3), 916 - 247 * t),
            ),
            panel,
            s < 0,
        )
        tube(lambda t: stave(t, 0.017), 0.007, w, tar, 11, 5)
        tube(lambda v: stave(0, v), 0.006, w, reed, 8, 5)
        for f in [0.037, 0.363, 0.816]:
            arc([stave(f, 0), stave(f, 0.51), stave(f, 1)], 0.017, w, tar, 8, 6)
            p = stave(f, 0.537)
            bead(p + 0.017 * V((p.x, p.y, 0)).normalized(), 0.009, w, gilt)
    points = [
        V((0.173 * s, -0.217, 1.517)),
        V((0.211 * s, -0.126, 1.689)),
        V((0.207 * s, 0, 1.76)),
        V((0.159 * s, 0.174, 1.65)),
        V((0.038 * s, 0.264, 1.211)),
    ]
    grid(
        19,
        5,
        lambda t, v: (path(points, t) + 0.083 * (v - 0.5) * X, torso, (t, v)),
        tar,
    )
    for k in sides:
        tube(lambda t: path(points, t) + 0.037 * k * X, 0.006, torso, reed, 21)
    buckle(points[0] + 0.012 * F, 0.047 * X, 0.042 * Z, torso)
# The hoop is fractured at shoulder level and riveted over the old break.
w = group("Drape.-1")


def hoop(t):
    a = t * 5.806 + 0.149
    return V((-0.326 + 0.119 * sin(a), 0.249 * sin(a), 1.422 + 0.359 * cos(a)))


grid(51, 7, lambda t, v: (hoop(t) + 0.077 * (v - 0.5) * X, w, (t, v)), iron)
for s in sides:
    tube(lambda t: hoop(t) + 0.036 * s * X, 0.007, w, brass, 43, 6)
for i in range(13):
    bead(hoop((i + 0.5) / 13) - 0.009 * X, 0.011, w, brass)
# The other shoulder still carries ribbons of kelp.
w = group("Drape.1")
for j in range(17):
    start = V((rand(0.167, 0.334), rand(-0.043, 0.071), rand(1.735, 1.806)))
    end = V((rand(0.345, 0.461), rand(0.054, 0.372), rand(0.498, 1.212)))
    knee = V((0.384 + rand(-0.051, 0.071), -0.096 + 0.221 * sin(j), 1.62))

    def frond(t, v):
        a = 2.717 * sin(5 * t + j)
        p = (
            path([start, knee, end.lerp(knee, 0.492), end], t)
            + 0.029 * sin(23 * t + j) * X
        )
        return p + (0.077 + 0.021 * sin(46 * t + j)) * (v - 0.5) * (1 - t**4) * (
            cos(a) * X + sin(a) * Y
        )

    grid(21, 4, lambda t, v: (frond(t, v), w, (t, v)), kelp)
    tube(lambda t: frond(t, 0.5), lambda t: 0.006 * (1.018 - t), w, stem, 24, 5)
    bead(frond(1, 0.5), 0.007, w, glass)


# Two separate knots on a twisted rope, matching the count of returns.
def twist(t):
    a = tau * t
    return V((0.347 * sin(a), -0.289 * cos(a), 1.53 + 0.148 * sin(a)))


for i in range(3):
    tube(
        lambda t: twist(t)
        + 0.009 * cos(t * 119 + i * 2.094) * Z
        + 0.008 * sin(t * 119 + i * 2.094) * F,
        0.009,
        torso,
        cord if i else red,
        158,
        5,
    )
for s in sides:
    c = V((0.094 * s, -0.294, 1.528 + 0.061 * s))
    w = group(f"Knot.{s}")

    def knot(t):
        a = tau * t
        return c + 0.019 * (
            (sin(a) + 2 * sin(2 * a)) * X
            + (cos(a) - 2 * cos(2 * a)) * Z
            - sin(3 * a) * F
        )

    tube(knot, 0.013, torso, red, 53, 7)
    tube(lambda t: knot(t) + 0.009 * cos(48 * pi * t) * F, 0.009, torso, cord, 87, 6)
    for j in sides:
        tube(
            lambda t: c + 0.021 * j * X - 0.237 * t * Z + 0.006 * sin(34 * t) * X,
            0.009,
            w,
            cord if j > 0 else red,
            24,
            6,
        )
for s in sides:
    tube(
        lambda t: body(0.932 - 0.161 * t, s * (1.521 - 1.317 * t)) + 0.033 * F,
        0.022,
        torso,
        panel,
        16,
        7,
        sampled(295, 299, 47, 63),
    )
for s in sides:
    q = body(0.771, s * 0.204) + 0.033 * F
    textile(q, 0.022 * X, 0.021 * Y, 0.022 * Z, torso, (356, 369), 11, 8)
    ring(q + 0.015 * F, 0.014 * X, 0.016 * Z, 0.004, torso, brass, 13, 5)
    arc(
        [
            q + 0.018 * F,
            q + 0.024 * F - 0.029 * s * X - 0.026 * Z,
            V((0.019 * s, -0.258, 1.593)),
        ],
        0.005,
        torso,
        reed,
        9,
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
        [0.159, 0.146, 0.142, 0.131, 0.137, 0.119, 0.101, 0.094, 0.074],
        lambda u, v: uv(353 + 39 * sin(tau * v), 1071 + 247 * u),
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
                0.102 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(362 + 43 * sin(tau * v), 1473 - u * 179)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.099 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (373, 1297))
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
        [0.113, 0.117, 0.127, 0.119, 0.109, 0.096, 0.081, 0.061, 0.051],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.137 * X, 0.141 * Y, 0.131 * Z, group(upper), (305, 339))

    def cuff(t, v):
        p = sleeve(0.607 * t, v)
        d = p - path([a, k, h], 0.607 * t)
        return (
            p
            + (0.026 + 0.019 * sin(t * 29 + v * 16) + 0.009 * cos(v * 23) + 0.03 * t**3)
            * d.normalized()
            - 0.051 * t**4 * Z
        )

    grid(
        19,
        31,
        lambda t, v: (
            cuff(t, v),
            sw(0.607 * t),
            uv(321 + 39 * sin(tau * v), 329 + t * 101),
        ),
        panel,
    )
    for f in [0.836, 0.917, 0.986]:
        tube(
            lambda v: cuff(f, v),
            0.016,
            sw(0.607 * f),
            panel,
            31,
            6,
            sampled(296, 339, 27, 53),
        )
    for j in range(3):
        tube(
            lambda v: sleeve(0.926 + 0.021 * j, v),
            0.0037,
            sw(0.943),
            blush if j % 2 else tar,
            28,
            5,
        )
    w = group(f"Hand.{s}")
    oval(h, 0.049 * X, 0.047 * Y, 0.047 * Z, skin, w, 14, 9)
    if s < 0:
        # The returning palm faces the viewer, with crossed creases at its heel.
        oval(h + 0.031 * Z, 0.051 * X, 0.036 * Y, 0.053 * Z, pink, w, 17, 11)
        oval(palm - 0.017 * Z, 0.067 * X, 0.033 * Y, 0.072 * Z, pink, w, 23, 16)
        oval(
            palm + 0.032 * X + 0.014 * F - 0.031 * Z,
            0.038 * X,
            0.023 * Y,
            0.042 * Z,
            pink,
            w,
            13,
            9,
        )
        for points in [
            [(-53, -2), (1, -6), (46, 14)],
            [(-39, -14), (14, 0), (46, 8)],
            [(31, 14), (11, -7), (4, -31), (17, -66)],
            [(-27, -58), (8, -48), (21, -57)],
        ]:
            arc(
                [
                    palm + 0.001 * (x * X + z * Z) + (0.034 - 0.008 * (x / 58) ** 2) * F
                    for x, z in points
                ],
                lambda t: 0.00161 * sin(t * pi),
                w,
                rose,
                12,
                5,
            )
        for j in range(5):
            g = group(f"Palm.{j}")
            p = palm + (
                0.053 * X - 0.019 * Z if j == 4 else 0.029 * (j - 1.5) * X + 0.03 * Z
            )
            d = (
                0.083 * X + 0.047 * Z
                if j == 4
                else (j - 1.5) * 0.016 * X + [0.087, 0.116, 0.127, 0.112][j] * Z
            )
            pts = [
                p - 0.013 * Z,
                p + 0.297 * d + 0.003 * F,
                p + 0.667 * d + 0.009 * F,
                p + d + 0.017 * F,
            ]
            arc(
                pts,
                lambda t: (0.019 if j == 4 else 0.0153) - 0.0041 * t,
                g,
                pink,
                13,
                9,
            )
            q = pts[-1]
            oval(q, 0.012 * X, 0.012 * Y, 0.014 * Z, pink, g, 11, 7)
            oval(q + 0.009 * Y, 0.0081 * X, 0.003 * Y, 0.01 * Z, nail, g, 9, 5)
            for b in pts[1:-1]:
                arc(
                    [
                        b - 0.008 * X + 0.011 * F,
                        b + 0.014 * F,
                        b + 0.008 * X + 0.011 * F,
                    ],
                    0.0011,
                    g,
                    rose,
                    6,
                    4,
                )
    else:
        oval(h + 0.059 * F, 0.059 * X, 0.079 * Y, 0.029 * Z, pink, w, 19, 11)
        for i in range(4):
            p = h + 0.107 * F + 0.024 * (i - 1.5) * X
            q = p + (0.092 - 0.016 * abs(i - 1)) * F + 0.043 * Z
            arc(
                [p, p + 0.051 * F, q - 0.011 * Z, q],
                lambda t: 0.0141 - 0.0038 * t,
                w,
                pink,
                13,
                8,
            )
            oval(q, 0.011 * X, 0.012 * Y, 0.013 * Z, pink, w, 10, 6)
            oval(q + 0.011 * F, 0.008 * X, 0.002 * Y, 0.01 * Z, nail, w, 9, 5)
        arc(
            [
                h + 0.044 * F - 0.037 * X,
                h + 0.071 * F - 0.063 * X + 0.041 * Z,
                h + 0.123 * F - 0.054 * X + 0.057 * Z,
            ],
            lambda t: 0.019 - 0.006 * t,
            w,
            pink,
            16,
            8,
        )

# The first page is held flat. The tail curls back from each new name.
w = group("List")


def listpage(t, v):
    return (
        paperroot
        + 0.137 * (v - 0.5) * X
        + (0.107 * t - 0.071) * F
        + 0.011 * sin(t * pi) * Z
    )


grid(6, 7, lambda t, v: (listpage(t * 1.674, v), w, (t, v)), paper)
c = paperroot - 0.079 * F + 0.035 * Z
arc([c - 0.077 * X, c + 0.077 * X], 0.036, w, paper, 16, 13)
for s in sides:
    oval(c + 0.077 * s * X, 0.004 * X, 0.026 * Y, 0.026 * Z, tar, w, 11, 6)
    ring(c + 0.082 * s * X, 0.019 * Y, 0.019 * Z, 0.003, w, paper, 13, 5)
for i in range(3):
    p = paperroot + (0.107 + 0.076 * i) * F
    w = group(f"Name.{i}")

    def page(t, v):
        return (
            p
            + 0.077 * t * F
            + (0.134 + 0.006 * cos(t * 11)) * (v - 0.5) * X
            + 0.003 * sin(13 * v) * Z
        )

    grid(5, 8, lambda t, v: (page(t, v), w, (t, v)), paper)
    for j in range(3):
        for k in range(3):
            arc(
                [
                    page(
                        0.164 + 0.238 * j + rand(-0.041, 0.041),
                        0.093 + 0.269 * k + 0.057 * b,
                    )
                    + 0.002 * Z
                    for b in range(5)
                ],
                0.0016,
                w,
                tar,
                8,
                4,
            )
# A pair of returning hands. They rise separately, one for each of the
# two knots. Their wide palms and fingers fold with the incoming tide.
for s in sides:
    c = V((0.302 * s, -1.948, 0.058))
    b = group(f"Caller.{s}")
    for j in range(3):
        r = 0.096 + 0.081 * j
        ring(c - 0.036 * Z, r * X, r * Y, 0.007, b, salt, 34, 6)
    for j in range(21):
        a = tau * j / 21
        d = sin(a) * X + cos(a) * Y
        q = c + 0.264 * d + rand(0.071, 0.187) * Z
        arc(
            [c + 0.151 * d - 0.026 * Z, c + 0.211 * d + 0.094 * Z, q],
            lambda t: 0.019 * (1.021 - t),
            b,
            salt,
            8,
            4,
        )
        bead(q + 0.033 * Z, 0.012, b, salt)
    oval(c + 0.076 * Z, 0.091 * X, 0.069 * Y, 0.097 * Z, salt, b)
    oval(c + 0.188 * Z, 0.134 * X, 0.064 * Y, 0.133 * Z, light, b)
    for j in range(5):
        p = c + (
            0.116 * s * X + 0.159 * Z if j == 4 else 0.059 * (j - 1.5) * X + 0.264 * Z
        )
        q = p + (
            0.155 * s * X + 0.107 * Z
            if j == 4
            else 0.019 * (j - 1.5) * X + [0.189, 0.223, 0.247, 0.216][j] * Z
        )
        w = group(f"Wave.{s}.{j}")
        arc(
            [p, p.lerp(q, 0.57) + 0.019 * F, q],
            lambda t: 0.037 - 0.013 * t,
            w,
            light,
            13,
            8,
        )
        oval(q, 0.024 * X, 0.024 * Y, 0.026 * Z, light, w, 11, 7)

mesh.finish("Tomorrow’s callers")
counts = dict(Idle=118, Move=53, Attack=98, Hit=27, Victory=123, Yield=92)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 98, b / 98, c / 98, d / 98)

    walk = float(name == "Move")
    laugh = beat("Idle", 0.063, 0.263, 0.401, 0.613)
    read = beat("Idle", 0.477, 0.691, 0.819, 0.964)
    invite = cue(4, 16, 19, 32)
    unfurl = cue(11, 26, 54, 84)
    first = cue(23, 37, 42, 51)
    second = cue(38, 52, 57, 71)
    recoil = cue(57, 68, 76, 94)
    hit = beat("Hit", 0.013, 0.149, 0.291, 0.616)
    sway = beat("Hit", 0.198, 0.473, 0.631, 0.964)
    reach = beat("Victory", 0.031, 0.251, 0.739, 0.896)
    cheer = beat("Victory", 0.221, 0.387, 0.571, 0.761)
    sit = beat("Yield", 0.061, 0.614)
    drop = beat("Yield", 0.298, 0.964)
    shift = V(
        (
            0.026 * sin(p)
            + 0.056 * walk * cos(p)
            - 0.093 * invite
            + 0.109 * first
            - 0.093 * second
            + 0.079 * hit
            - 0.041 * drop,
            0.019 * cos(p)
            + 0.063 * invite
            - 0.161 * first
            - 0.184 * second
            + 0.083 * recoil
            + 0.061 * hit
            - 0.091 * sit,
            -0.029
            + 0.012 * sin(p)
            - 0.027 * walk
            - 0.026 * walk * cos(2 * p)
            + 0.017 * laugh * sin(5 * p)
            - 0.071 * invite
            - 0.113 * first
            - 0.086 * second
            - 0.061 * hit
            - 0.111 * sway
            - 0.219 * sit,
        )
    )
    key("Root", Q(), shift)
    turn = Q(
        Z,
        0.057 * sin(p)
        + 0.161 * walk * cos(p)
        + 0.231 * read
        - 0.231 * invite
        + 0.193 * unfurl
        + 0.323 * first
        - 0.541 * second
        + 0.239 * hit
        - 0.277 * reach
        + 0.183 * drop,
    ) @ Q(
        X,
        0.034 * cos(p)
        + 0.063 * walk
        - 0.109 * laugh
        + 0.163 * read
        + 0.114 * invite
        + 0.237 * first
        + 0.194 * second
        - 0.173 * recoil
        - 0.27 * hit
        + 0.173 * sway
        - 0.139 * reach
        + 0.348 * drop,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.091 * sin(p)
            - 0.173 * walk * cos(p)
            + 0.251 * read
            + 0.113 * invite
            - 0.316 * first
            + 0.344 * second
            - 0.181 * recoil
            - 0.221 * hit
            + 0.221 * reach,
        )
        @ Q(
            X,
            -0.106
            + 0.032 * cos(p)
            - 0.259 * laugh
            + 0.081 * laugh * cos(6 * p)
            + 0.321 * read
            + 0.119 * invite
            + 0.143 * unfurl
            - 0.178 * first
            - 0.177 * second
            + 0.166 * recoil
            + 0.183 * sway
            - 0.263 * cheer
            + 0.341 * drop,
        )
        @ Q(
            Y,
            0.117
            + 0.031 * cos(p)
            - 0.226 * laugh
            - 0.311 * read
            - 0.229 * second
            + 0.181 * hit
            - 0.141 * drop,
        ),
    )
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.212 * cos(phase) * Y + 0.163 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.297 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Stave.{s}",
            Q(
                Y,
                -s
                * (
                    0.047
                    + 0.039 * sin(p)
                    + 0.147 * walk
                    + 0.107 * first
                    + 0.073 * second
                    + 0.098 * hit
                    + 0.191 * sit
                ),
            )
            @ Q(X, -0.046 - 0.171 * walk * cos(phase) - 0.091 * first - 0.193 * drop),
        )
        key(
            f"Knot.{s}",
            Q(
                X,
                -0.076
                + 0.096 * sin(2 * p + s)
                - 0.183 * walk
                - 0.181 * first
                - 0.223 * second
                - 0.16 * hit
                - 0.161 * drop,
            )
            @ Q(Y, 0.096 * cos(p + s) + 0.194 * invite - 0.341 * second),
        )
        key(
            f"Drape.{s}",
            Q(
                Y,
                -s
                * (
                    0.041
                    + 0.029 * cos(p)
                    + 0.139 * walk
                    + 0.118 * invite
                    + 0.131 * first
                    + 0.185 * second
                    + 0.114 * hit
                    + 0.171 * reach
                    + 0.081 * sit
                ),
            )
            @ Q(
                X,
                0.046 * sin(2 * p + s)
                + 0.134 * walk
                + 0.137 * first
                + 0.179 * second
                + 0.131 * hit
                - 0.117 * drop,
            ),
        )
    key(
        "Hem",
        Q(
            X,
            -0.039
            - 0.317 * walk
            - 0.103 * invite
            - 0.162 * first
            - 0.184 * second
            - 0.097 * hit
            - 0.384 * sit,
        ),
    )
    for s, (a, k, h) in arms.items():
        shoulder = chest + turn @ (a - chest)
        if s < 0:
            goal = h + V(
                (
                    0.019 * sin(p)
                    - 0.136 * laugh
                    + 0.249 * read
                    + 0.167 * invite
                    + 0.203 * first
                    + 0.229 * second
                    - 0.166 * hit
                    - 0.071 * reach
                    + 0.146 * drop,
                    0.093 * walk * cos(p)
                    - 0.143 * read
                    + 0.053 * invite
                    - 0.401 * first
                    - 0.389 * second
                    + 0.113 * recoil
                    + 0.137 * hit
                    + 0.059 * reach
                    - 0.097 * drop,
                    0.016 * sin(p)
                    - 0.163 * walk
                    + 0.069 * laugh
                    - 0.183 * read
                    + 0.129 * invite
                    - 0.293 * first
                    - 0.189 * second
                    + 0.117 * recoil
                    - 0.237 * hit
                    + 0.34 * reach
                    - 0.473 * drop,
                )
            )
            rot = Q(
                Y,
                0.036
                + 0.19 * sin(p)
                + 0.361 * laugh
                + 0.273 * invite
                - 0.364 * first
                + 0.671 * second
                + 0.371 * hit
                + 0.293 * reach * sin(5 * p)
                - 0.491 * drop,
            ) @ Q(
                X,
                0.096
                + 0.081 * sin(p)
                + 0.556 * read
                + 0.147 * invite
                + 0.733 * first
                + 0.649 * second
                - 0.191 * recoil
                + 0.374 * hit
                - 0.287 * reach
                + 1.231 * drop,
            )
        else:
            goal = h + V(
                (
                    0.017 * cos(p)
                    - 0.181 * read
                    - 0.197 * invite
                    - 0.116 * unfurl
                    + 0.221 * first
                    - 0.213 * second
                    + 0.179 * hit
                    + 0.166 * reach
                    + 0.021 * drop,
                    -0.113 * walk * cos(p)
                    - 0.089 * read
                    - 0.137 * invite
                    - 0.244 * unfurl
                    + 0.127 * first
                    - 0.291 * second
                    - 0.077 * hit
                    + 0.137 * reach
                    - 0.128 * sit,
                    0.017 * cos(p)
                    + 0.041 * walk
                    + 0.087 * laugh
                    + 0.251 * read
                    + 0.199 * invite
                    + 0.291 * unfurl
                    + 0.071 * first
                    - 0.127 * second
                    + 0.118 * recoil
                    + 0.097 * hit
                    + 0.417 * reach
                    + 0.179 * cheer
                    - 0.131 * drop,
                )
            )
            rot = Q(
                Y,
                0.073 * cos(p)
                + 0.346 * read
                + 0.213 * invite
                - 0.351 * first
                + 0.292 * second
                + 0.327 * hit
                + 0.241 * cheer,
            ) @ Q(
                X,
                -0.069
                + 0.071 * sin(p)
                - 0.417 * read
                - 0.217 * invite
                - 0.119 * unfurl
                - 0.203 * first
                + 0.427 * second
                + 0.371 * hit
                - 0.477 * reach
                + 0.477 * drop,
            )
        d = goal - shoulder
        goal = shoulder + d.normalized() * min(
            d.length, (a - k).length + (k - h).length - 0.004
        )
        u, v, slide = solve(
            a, k, h, shoulder, goal, 0.683 * s * X + 0.194 * Y - 0.794 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, goal - h)
    for i in range(5):
        curl = cue(8 + i, 16 + i, 19 + i, 26 + i) + cue(55 + i, 61 + i, 67 + i, 83 + i)
        key(
            f"Palm.{i}",
            Q(
                X,
                0.097
                + 0.087 * sin(2 * p + i * 0.47)
                + 0.61 * curl
                + 0.417 * hit
                + 0.427 * read
                - 0.174 * cheer
                + 0.661 * drop,
            )
            @ Q(Y, (i - 1.5) * (0.076 * laugh - 0.031 * curl + 0.064 * reach)),
        )
    key("List")
    for i in range(3):
        key(
            f"Name.{i}",
            Q(
                X,
                0.713
                + 0.093 * cos(2 * p - i)
                + 0.121 * walk
                - 0.131 * read
                - 0.698 * unfurl
                + 0.217 * hit
                - 0.326 * cheer
                + 0.187 * drop,
            ),
        )
    for s, f in [(-1, 41), (1, 53)]:
        n = f"Caller.{s}"
        key(n, Q(Z, 0.043 * sin(p)), -shift)
        bone = rig.pose.bones[n]
        bone.scale = (0.0002 + 0.9998 * cue(f - 8, f, f + 6, f + 16),) * 3
        bone.keyframe_insert("scale", frame=round(t * counts[name]))
        for i in range(5):
            key(
                f"Wave.{s}.{i}",
                Q(X, 0.143 + 1.393 * cue(f, f + 5, f + 7, f + 14))
                @ Q(Y, 0.147 * (i - 1.5)),
            )


bake(rig, tuple(counts.values()), pose)
