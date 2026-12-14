"""Berm Collet • Rod carver of the White Wells. Blender 4.3 -- model.glb."""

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
    "Berm Collet", bpy.data.armatures.new("False measure")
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
rng = random.Random(55132)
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
    hip = V((s * 0.133, 0, 1.05))
    knee = V((s * 0.148, -0.081, 0.578))
    ankle = V((s * 0.194, 0.006 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.239, 0, 1.669))
    elbow = V((s * 0.417, -0.031, 1.417))
    wrist = V((-0.491, -0.349, 1.683)) if s < 0 else V((0.402, -0.411, 1.384))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Skirt.{s}", root + 0.153 * s * X, root + 0.183 * s * X - 0.521 * Z, "Root")
    joint(f"Wristcloth.{s}", elbow, elbow - 0.417 * Z, f"Arm.{s}")
    joint(
        f"Braid.{s}",
        head + 0.013 * s * X + 0.073 * F - 0.121 * Z,
        head + 0.04 * s * X + 0.281 * F - 0.366 * Z,
        "Head",
    )
rail = arms[1][2] + 0.087 * F
joint("Rod", rail, rail + 0.496 * Z, "Hand.1")
tip = rail + 0.804 * Z
joint("RuleTip", tip, tip + 0.061 * Z, "Rod")
for j in range(4):
    o = arms[-1][2] + 0.081 * Z + 0.023 * (j - 1.5) * X
    joint(f"Finger.{j}", o, o + 0.073 * Z, "Hand.-1")
satchel = root - 0.267 * X + 0.126 * F + 0.113 * Z
joint("Satchel", satchel, satchel - 0.231 * Z, "Root")
for j in range(3):
    a = root + (0.029 + 0.079 * j) * X + 0.206 * F + 0.062 * Z
    joint(f"Weight.{j}", a, a - 0.114 * Z, "Root")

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
    Path(__file__).resolve().parents[3] / "site/factions/white_wells/berm_collet.png"
)
panel = mesh.front = paint(
    "Salt-worn russet", painting if painting.is_file() else Path("berm_collet.png")
)
panel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.846
# Only small textile patches are sampled. Keep the original painting in the gallery.
atlas = next(n.image for n in panel.node_tree.nodes if n.type == "TEX_IMAGE")
if atlas.size[0] > 608:
    atlas.scale(608, round(atlas.size[1] * 608 / atlas.size[0]))
    atlas.pack()
skin = finish("Salt sun", (0.146, 0.072, 0.037), rough=0.797)
blush = finish("Thumbprint", (0.183, 0.048, 0.034), rough=0.799)
fold = finish("Soot", (0.031, 0.012, 0.009), rough=0.749)
hair = finish("Charred cedar", (0.066, 0.041, 0.034), rough=0.631)
silver = finish("Tarnish", (0.241, 0.229, 0.193), 0.713, 0.387)
ash = finish("Pale umber", (0.211, 0.163, 0.121), rough=0.784)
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


def uv(x, y):
    return (x / 528, 1 - y / 784)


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
mm = 0.000518


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 0.1, -127, 0.1),
    (-267, 43, -96, 68),
    (-242, 101, -72, 121),
    (-211, 124, -47, 141),
    (-166, 143, -31, 168),
    (-115, 158, -14, 192),
    (-82, 181, -7, 207),
    (-41, 188, -1, 221),
    (0, 183, 3, 218),
    (58, 182, 14, 219),
    (118, 177, 19, 213),
    (168, 151, 22, 193),
    (229, 119, 29, 149),
    (269, 61, 31, 94),
    (283, 1, 32, 1),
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
    f = 4.1 * sin(0.279 * z + 0.021 * x) * g(x, z - 93, 116, 46) + 0.026 * x * g(
        x, z + 126, 107, 56
    )
    x = abs(x)
    f += -32 * g(x - 112, z + 58, 52, 39) + 27 * g(x - 147, z + 127, 39, 61)
    f += 17 * g(x - 76, z + 2, 63, 26) - 23 * g(x - 71, z - 38, 69, 31)
    f -= (
        42 * g(x, z - 17, 25, 63)
        + 41 * g(x, z + 39, 27, 54)
        + 69 * g(x, z + 74, 35, 33)
    )
    f -= 44 * g(x - 38, z + 86, 23, 21) + 19 * g(x, z + 95, 21, 27)
    f += 16 * g(x - (46 - (z + 93) * 0.891), z + 126, 9, 58) + 14 * g(
        x - 91, z + 132, 12, 28
    )
    f -= 26 * g(x, z + 157, 76, 49) + 5 * g(x - 15, z + 123, 7, 18)
    f += 7 * g(x, z + 201, 46, 17) - 13 * g(x, z + 229, 49, 31)
    f += 4 * cos(z * 0.326 + x * 0.11) * g(x - 134, z + 14, 43, 29) + 5 * g(
        x - 86, z + 28 + 0.004 * (x - 91) ** 2, 38, 5
    )
    f += 24 * g(x - 33, z + 99, 12, 8) + 9 * g(x - 59, z + 89, 6, 21)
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


tone = np.random.default_rng(53168).normal(0.969, 0.067, (D, W))
tone += 0.097 * dapple(117, -62, 52, 43) + 0.061 * dapple(0, -68, 22, 41)
tone -= 0.319 * dapple(81, 1, 51, 32) + 0.135 * dapple(0, -198, 53, 13)
tone -= (
    0.179 * dapple(42, -94, 27, 13)
    + 0.304 * dapple(0, -106, 33, 11)
    + 0.137 * dapple(117, -144, 28, 37)
)
tone += 0.161 * dapple(0, -47, 21, 48) + 0.125 * dapple(109, -76, 23, 27)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.487, 0.344, 0.242]
pix[:, :, 0] += 0.059 * dapple(118, -77, 54, 35)
pix[:, :, 1] -= 0.019 * dapple(116, -69, 49, 31)
for i in range(121):
    u = rng.choice([1, -1]) * rng.randrange(49, 157)
    v = rng.randrange(76, 139)
    pix[v : v + 2, u : u + 2, :3] *= rand(0.516, 0.841)
complexion = finish("Rod carver", (0.195, 0.107, 0.071), rough=0.911)

complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.139
tree = complexion.node_tree
im = bpy.data.images.new("Berm • Sun marks", width=W, height=D)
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
oval(head - 0.207 * Z, 0.063 * X, 0.067 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (36 + 86 * u),
            -4 + 6 * u + f * (-11 + 23 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Cedar brown " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Berm iris " + str(s), width=192, height=64)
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
                (0.029, 0.021, 0.028)
                if r < 8.02
                else (
                    (0.109, 0.108, 0.142)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.396 + tint, 0.269 + tint, 0.131 + tint)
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
    x = 178 * (u - 0.5)
    z = (
        -157
        + 21 * (2 * u - 1) ** 2
        + 7 * (u - 0.5)
        - 4 * abs(2 * u - 1) ** 2
        + ((12 if k else -11) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((27 if k else -34) * v + 2.3 * cos(5 * pi * u) * v)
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
# Crooked smile and old dark notches in a row of cedar-stained teeth.
for j in range(9):
    u = 0.112 + j * 0.097
    q = mouth(u, 0, 1)
    oval(
        q + (-0.00211) * F - 0.0029 * Z,
        0.00423 * X,
        0.00174 * F,
        rand(0.0031, 0.0042) * Z,
        scour if j != 6 else cedar,
        H,
        10,
        7,
    )
    if j not in [1, 3, 5]:
        oval(
            mouth(u, 0, 0) - 0.00216 * F + 0.0015 * Z,
            0.0034 * X,
            0.0017 * F,
            0.0027 * Z,
            scour,
            H,
            9,
            5,
        )
for s in sides:
    # Temple curls and crinkles at the corner of each eye.
    for j in range(34):
        a = rand(0.811, 2.637)
        o = head + 0.111 * X * s * sin(a) + 0.126 * F * cos(a) + rand(0.009, 0.117) * Z

        def curl(t):
            return (
                o
                + Z * (-0.191 * t + 0.017 * cos(15 * t + j))
                + X * (s * 0.024 * sin(pi * t) + 0.009 * cos(22 * t + j))
                + 0.022 * Y * sin(16 * t + a)
            )

        tube(curl, lambda u: 0.009 * (1.039 - u), H, hair if j % 3 else ash, 19, 5)
    for j in range(5):
        tube(
            lambda t: facepos(
                s * (118 + 46 * t), -4 + (j - 2) * (3 + 7 * t) + 0.8 * cos(13 * t), 2
            ),
            0.00086,
            H,
            blush,
            12,
            4,
        )
    for j in range(28):
        start = facepos(s * (7 + 1.89 * j), -114 + 6 * sin(j + 0.32), 11)
        end = facepos(s * (92 + 1.067 * j), -143 - 1.147 * j, 11)
        arc(
            [start, start.lerp(end, 0.617) + 0.008 * Z + 0.018 * F, end],
            lambda t: 0.0033 * (1.097 - t),
            H,
            ash if j % 2 else hair,
            9,
            5,
        )
    # Braided beard tips ride on independent hinges, held by three copper collets.
    w = group(f"Braid.{s}")
    for j in range(38):
        x = rand(12, 139)
        p = facepos(s * x, -179 - 0.376 * (129 - x), 8)
        b = head + 0.023 * s * X + 0.139 * F - 0.173 * Z
        end = head + 0.018 * s * X + 0.211 * F - 0.367 * Z

        def braid(t):
            a = 24 * t + 0.88 * j
            return (
                path([p, b, b.lerp(end, 0.413) + 0.019 * F, end], t)
                + X * 0.013 * sin(a)
                + Z * 0.012 * cos(a)
            )

        tube(
            braid,
            lambda t: 0.0044 * (1.156 - t),
            w,
            ash if j % 4 else hair if j % 3 else scour,
            32,
            5,
        )
    for i in range(3):
        d = head + 0.022 * s * X + (0.151 + 0.021 * i) * F - (0.183 + 0.076 * i) * Z
        ring(d, 0.023 * X, 0.024 * Y, 0.006, w, gilt, 13, 5)
        for k in sides:
            arc(
                [
                    d + 0.02 * F - 0.017 * X,
                    d + 0.024 * F + 0.014 * k * Z,
                    d + 0.02 * F + 0.017 * X,
                ],
                0.004,
                w,
                brass,
                6,
                5,
            )


# A broad woven hat. Salt nodules collect along each raised rib.
def cone(u, v):
    a = tau * v
    r = 0.319 * (1 - u**1.181) + 0.012
    return (
        head
        + r * (sin(a) * X + cos(a) * F)
        + (0.052 + 0.154 * u + 0.053 * cos(a) * (1 - u) + 0.009 * sin(5 * a) * r) * Z
    )


grid(21, 52, lambda t, v: (cone(t, v), H, uv(169 + 88 * v, 55 - 31 * t)), panel)
for i in range(21):
    tube(lambda t: cone(i / 21, t), 0.0034, H, reed if i % 3 else tar, 51, 4)
for i in range(28):
    tube(lambda t: cone(t, i / 28), 0.0041, H, tar, 14, 5)
    if i % 4 == 0:
        for j in range(6):
            bead(cone(j / 7, i / 28) + 0.004 * Z, rand(0.003, 0.009), H, chalk)
for j in range(131):
    q = cone(0, j / 131)
    bead(q, rand(0.003, 0.011), H, ash if j % 3 else chalk)
ring(head + 0.203 * Z, 0.029 * X, 0.029 * Y, 0.01, H, brass)
oval(head + 0.211 * Z, 0.024 * X, 0.024 * Y, 0.027 * Z, tar, H)


# Six independent courses, each marked with groups of four counts and a slash.
def coat(t, v):
    a = tau * v
    x, y, z = profile(
        [
            (0.223, 0.197, 1.039),
            (0.209, 0.174, 1.216),
            (0.228, 0.184, 1.471),
            (0.237, 0.178, 1.604),
            (0.109, 0.113, 1.701),
        ],
        t,
    )
    return X * x * sin(a) + F * y * cos(a) + Z * z


grid(
    21,
    39,
    lambda t, v: (
        coat(t, v),
        mix("Root", "Chest", ease((t - 0.049) * 3)),
        uv(201 + 34 * v, 163 + 57 * t),
    ),
    panel,
)
for i in range(6):
    w = group("Chest") if i else waist

    def splint(t, v):
        a = (v - 0.5) * 2.69
        r = 0.202 + 0.027 * (1 - t) + 0.016 * cos(12 * a + i)
        return (sin(a) * X + cos(a) * F) * r + Z * (
            1.136 + 0.074 * i + 0.101 * t - 0.029 * cos(a)
        )

    grid(7, 24, lambda t, v: (splint(t, v), w, uv(184 + 92 * v, 203 + 31 * t)), panel)
    for t in [0.0, 0.971]:
        tube(lambda v: splint(t, v), 0.006, w, brass, 39, 5)
    for j in range(5):
        for k in range(5):
            tube(
                lambda t: splint(
                    0.142 + 0.526 * t,
                    0.054 + 0.195 * j + 0.022 * (k if k < 4 else 3.7 * t),
                )
                + 0.011 * F,
                0.0022,
                w,
                chalk,
                5,
                4,
            )
for j in range(3):
    tube(
        lambda v: coat(0.053 + 0.044 * j, v)
        + 0.017 * (X * sin(tau * v) + F * cos(tau * v)),
        0.026,
        waist,
        tar,
        41,
        7,
    )
for s in sides:
    arc(
        [
            V((0.188 * s, 0.129, 1.578)),
            V((0.223 * s, 0.014, 1.683)),
            V((0.156 * s, -0.186, 1.583)),
        ],
        0.032,
        torso,
        tar,
    )

    def skirt(t, v):
        a = (v * 3.39 - 0.217) * s
        d = 0.016 * sin(21 * a + 4 * t) + 0.011 * cos(14 * a)
        r = 0.364 - 0.161 * t + d
        h = (
            0.48
            + 0.058 * s
            + 0.074 * sin(4 * a)
            + 0.046 * cos(7 * a)
            + 0.137 * (1 - abs(sin(a)))
        )
        return r * (X * sin(a) + F * cos(a)) + Z * (h + t * (1.171 - h))

    def cloth(t):
        return mix(f"Skirt.{s}", "Root", ease((t - 0.58) * 2.4))

    grid(
        24,
        63,
        lambda t, v: (skirt(t, v), cloth(t), uv(186 + 61 * v, 567 - 203 * t)),
        panel,
        s < 0,
    )
    for j in range(27):
        o = skirt(0, j / 27)
        arc(
            [o, o + 0.021 * X - 0.053 * Z],
            lambda t: 0.009 * (1.037 - t),
            cloth(0),
            reed if j % 3 else tar,
            6,
            4,
        )
# Front and rear sling, pegs and a fan of freshly hewn cedar splints.
for s in sides:
    points = [
        V((0.148, 0, 1.694)),
        V((0.117, -0.187 * s, 1.577)),
        V((-0.076, -0.251 * s, 1.317)),
        satchel + 0.066 * Z,
    ]

    def strap(t, v):
        return path(points, t) + 0.063 * (v - 0.5) * X + 0.009 * s * F

    def wear(t):
        return mix("Chest", "Satchel", ease((t - 0.513) / 0.483))

    grid(
        31,
        5,
        lambda t, v: (strap(t, v), wear(t), uv(215 + 17 * v, 167 + 113 * t)),
        tar,
        s < 0,
    )
    for v in [0.0, 1.0]:
        tube(lambda t: strap(t, v), 0.004, wear, brass, 28, 5)
W = group("Satchel")
oval(satchel - 0.178 * Z, 0.149 * X, 0.127 * Y, 0.187 * Z, tar, W, 17, 13)
ring(satchel - 0.067 * Z, 0.139 * X, 0.114 * Y, 0.013, W, brass)
for i in range(27):
    q = satchel - 0.094 * Z + rand(-0.094, 0.094) * X + rand(-0.077, 0.067) * F
    v = q + rand(0.197, 0.336) * Z + rand(-0.107, 0.063) * X + rand(0.027, 0.117) * F
    arc([q, v], lambda t: 0.013 - 0.004 * t, W, cedar if i % 4 else reed, 6, 5)
    bead(v, 0.009, W, gilt)
arc([satchel + 0.137 * F - 0.134 * Z, satchel + 0.071 * F - 0.283 * Z], 0.017, W, tar)
for j in range(3):
    c = root + (0.029 + 0.079 * j) * X + 0.206 * F + 0.062 * Z
    w = group(f"Weight.{j}")
    ring(c, 0.039 * X, 0.041 * Z, 0.008, w, brass)
    r = 0.053 - 0.009 * j
    p = c - 0.101 * Z
    oval(p, r * X, r * Y, 0.078 * Z, brass, w)
    ring(p - 0.021 * Z, r * X, r * Y, 0.009, w, gilt)
grid(
    7,
    39,
    lambda t, v: (
        coat(1, v).lerp(head - 0.214 * Z, t),
        torso,
        uv(205 + 39 * v, 155 + 31 * t),
    ),
    panel,
)
for j in range(3):
    tube(
        lambda v: coat(0.972, v)
        + (0.013 + 0.014 * j) * Z
        + 0.031 * cos(v * tau + j * pi) * Z,
        0.022,
        torso,
        panel,
        37,
        6,
        sampled(178, 155, 13, 28),
    )
for s in sides:
    arc(
        [
            head - 0.084 * Z + 0.059 * s * X,
            head - 0.179 * Z + 0.038 * F + 0.049 * s * X,
            head - 0.252 * Z + 0.057 * F + 0.013 * s * X,
        ],
        lambda t: 0.012 * sin(pi * t),
        torso,
        skin,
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
        [0.104, 0.115, 0.117, 0.103, 0.091, 0.077, 0.066, 0.061, 0.057],
        lambda u, v: uv(141 + 18 * sin(tau * v), 642 + 61 * u),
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
                0.093 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(137 + 28 * sin(tau * v), 751 - u * 71)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.091 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (151, 707))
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
        [0.081, 0.083, 0.074, 0.063, 0.061, 0.056, 0.049, 0.043, 0.037],
        lambda u, v: uv(
            58 + 26 * sin(tau * v),
            464 + 136 * u,
        ),
    )
    textile(a, 0.101 * X, 0.104 * Y, 0.117 * Z, group(upper), (151, 178))

    # Rags fall from the wide cuff. A woven edge crosses each shoulder.
    def robe(t, v):
        p = sleeve(t * 0.552, v)
        axis = path([a, k, h], t * 0.552)
        d = (p - axis).normalized()
        return (
            p
            + d * (0.037 + 0.052 * t**3 + 0.011 * sin(19 * v + 7 * t))
            - 0.093 * t**3 * Z
        )

    grid(
        16,
        28,
        lambda t, v: (robe(t, v), sw(0.552 * t), uv(139 + 19 * v, 164 + 42 * t)),
        panel,
    )
    for t in [0.029, 0.949]:
        tube(lambda v: robe(t, v), 0.008, sw(0.552 * t), tar, 28, 6)
    w = group(f"Wristcloth.{s}")

    def rag(t, v):
        a = tau * v
        d = cos(a) * X + sin(a) * F
        length = 0.358 + 0.073 * cos(13 * a) + 0.017 * sin(41 * a)
        return (
            k
            + 0.084 * s * X
            + 0.109 * d
            + t * (0.074 * s * X + 0.051 * Y - length * Z)
            + 0.022 * sin(19 * a) * d
        )

    grid(
        12,
        49,
        lambda t, v: (rag(t, v), w, uv(94 + 31 * cos(tau * v), 207 + 123 * t)),
        panel,
        True,
    )
    for j in range(16):
        p = rag(1, j / 16)
        arc(
            [p, p + 0.017 * X - 0.089 * Z],
            lambda t: 0.011 * (1.018 - t),
            w,
            tar if j % 4 else reed,
            6,
            4,
        )
    for i in [0.644, 0.673, 0.887, 0.917]:
        tube(lambda t: sleeve(i, t), 0.007, sw(i), tar, 26, 6)
    w = group(f"Hand.{s}")
    oval(h, 0.042 * X, 0.043 * Y, 0.041 * Z, skin, w, 17, 11)
    if s < 0:
        oval(h + 0.046 * Z, 0.057 * X, 0.025 * Y, 0.059 * Z, skin, w, 19, 13)
        # Four separate surviving fingers and a seam where the thumb ended.
        for j in range(4):
            g = group(f"Finger.{j}")
            p = h + 0.081 * Z + 0.023 * (j - 1.5) * X
            b = (
                p
                + 0.023 * (j - 1.5) * X
                + 0.008 * Y
                + (0.116 - 0.012 * abs(j - 1.75)) * Z
            )
            arc(
                [p, p.lerp(b, 0.483) + 0.007 * F, b],
                lambda t: 0.0136 - 0.0054 * t,
                g,
                skin,
                12,
                8,
            )
            oval(p + 0.046 * Z, 0.012 * X, 0.014 * Y, 0.014 * Z, skin, g, 9, 7)
            oval(b, 0.0081 * X, 0.0081 * Y, 0.0091 * Z, skin, g, 11, 8)
            oval(b + 0.0078 * F - 0.006 * Z, 0.0061 * X, 0.0018 * Y, 0.0091 * Z, ash, g)
            arc(
                [p, p - 0.036 * Z + 0.023 * F, h + 0.023 * F],
                lambda t: 0.0041 - 0.002 * t,
                w,
                blush,
            )
        oval(h + 0.049 * X + 0.034 * Z, 0.018 * X, 0.021 * Y, 0.016 * Z, skin, w, 15, 9)
        arc(
            [
                h + 0.056 * X + 0.011 * F + 0.019 * Z,
                h + 0.063 * X + 0.013 * F + 0.031 * Z,
                h + 0.054 * X + 0.015 * F + 0.043 * Z,
            ],
            0.002,
            w,
            blush,
        )
    else:
        oval(
            h + 0.041 * F + 0.011 * X, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w, 19, 13
        )
        for j in range(4):
            q = rail + (j - 1.5) * 0.024 * Z
            pts = [
                q - 0.036 * F + 0.027 * X,
                q + 0.012 * F + 0.038 * X,
                q + 0.039 * F + 0.017 * X,
                q + 0.037 * F - 0.018 * X,
                q + 0.007 * F - 0.039 * X,
            ]
            arc(pts, lambda t: 0.0139 - 0.0036 * t, w, skin, 17, 8)
            oval(pts[2] + 0.011 * F, 0.007 * Z, 0.002 * F, 0.008 * X, ash, w)
        arc(
            [
                rail - 0.061 * F + 0.029 * Z,
                rail - 0.034 * F + 0.056 * Z,
                rail + 0.024 * F + 0.056 * Z + 0.022 * X,
            ],
            0.016,
            w,
            skin,
        )

W = group("Rod")


def bark(t):
    return (
        rail
        + (-1.179 + 1.863 * t) * Z
        + (0.009 * t * sin(21 * t) + 0.037 * max(0, 6 * t - 5) ** 2) * X
        + 0.007 * cos(19 * t) * F
    )


tube(
    bark,
    lambda t: 0.026 + 0.003 * sin(16 * t),
    W,
    panel,
    51,
    11,
    lambda t, v: uv(346 + 13 * v, 544 - 138 * t),
)
for j in range(6):

    def fibre(t):
        a = j * tau / 6 + sin(t * 12) + 1.9 * t
        return bark(t) + 0.026 * (cos(a) * X + sin(a) * Y)

    tube(fibre, 0.0031, W, cedar if j % 4 else reed, 43, 4)
for k in range(13):
    q = bark(0.723 + 0.013 * k)
    ring(q, 0.028 * X, 0.028 * Y, 0.004, W, brass if k % 4 else chalk, 14, 5)
arc(
    [
        bark(0.866),
        bark(0.914) - 0.047 * X,
        bark(0.943) - 0.067 * X,
        bark(0.972) - 0.031 * X,
    ],
    lambda t: 0.026 * (1.033 - t),
    W,
    panel,
    14,
    7,
    lambda t, v: uv(356 + 11 * v, 121 - 37 * t),
)
oval(bark(0), 0.029 * X, 0.029 * Y, 0.032 * Z, brass, W, 13, 9)
arc([bark(1), tip], lambda t: 0.032 * (1.018 - t), group("RuleTip"), iron, 12, 9)
ring(bark(1), 0.032 * X, 0.032 * Y, 0.007, W, brass)
mesh.finish("False measure")
counts = dict(Idle=118, Move=51, Attack=86, Hit=26, Victory=101, Yield=89)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 86, b / 86, c / 86, d / 86)

    walk = float(name == "Move")
    count = beat("Idle", 0.061, 0.274, 0.436, 0.843)
    mark = cue(1, 18, 24, 39)
    sight = cue(11, 29, 34, 44)
    thrust = cue(30, 45, 48, 68)
    reel = cue(47, 64, 71, 83)
    hit = beat("Hit", 0.017, 0.138, 0.217, 0.544)
    wobble = beat("Hit", 0.213, 0.412, 0.538, 0.926)
    joy = beat("Victory", 0.034, 0.326, 0.714, 0.921)
    wave = beat("Victory", 0.258, 0.386, 0.558, 0.713)
    laugh = beat("Victory", 0.341, 0.588, 0.649, 0.863)
    fold = beat("Yield", 0.073, 0.691)
    sink = beat("Yield", 0.264, 0.941)
    shift = V(
        (
            0.017 * sin(p)
            + 0.058 * walk * cos(p)
            - 0.033 * mark
            - 0.081 * thrust
            + 0.092 * hit,
            0.017 * cos(p)
            + 0.062 * sight
            - 0.193 * thrust
            + 0.113 * hit
            - 0.071 * sink,
            -0.039
            + 0.012 * sin(2 * p)
            - 0.028 * walk
            - 0.019 * walk * cos(2 * p)
            - 0.054 * mark
            - 0.097 * thrust
            - 0.083 * hit
            - 0.061 * wobble
            - 0.174 * fold,
        )
    )
    key("Root", Q(), shift)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s > 0)
        goal = h + walk * (0.194 * cos(phase) * Y + 0.148 * max(0, sin(phase)) ** 2 * Z)
        u, v, slide = solve(a, k, h, a + shift, goal, F + 0.219 * s * X)
        key(f"Thigh.{s}", u, slide)
        key(f"Shin.{s}", u.inverted() @ v)
        key(f"Foot.{s}", v.inverted())
        key(
            f"Skirt.{s}",
            Q(
                Y,
                -s
                * (
                    0.029
                    + 0.021 * cos(p)
                    + 0.123 * walk
                    + 0.079 * mark
                    + 0.136 * thrust
                    + 0.181 * hit
                    + 0.152 * fold
                ),
            )
            @ Q(X, 0.117 * walk * cos(phase) - 0.134 * thrust - 0.122 * fold),
            0.084 * fold * Z,
        )
    key(
        "Hem", Q(X, -0.026 - 0.151 * walk - 0.236 * thrust - 0.173 * hit - 0.171 * sink)
    )
    turn = Q(
        Z,
        0.041 * sin(p)
        + 0.139 * walk * cos(p)
        - 0.226 * count
        + 0.277 * mark
        + 0.246 * sight
        - 0.514 * thrust
        + 0.111 * hit
        + 0.264 * joy
        - 0.261 * wave,
    ) @ Q(
        X,
        0.082
        + 0.024 * sin(2 * p)
        + 0.093 * walk
        - 0.076 * mark
        + 0.117 * sight
        + 0.237 * thrust
        - 0.216 * hit
        + 0.119 * wobble
        - 0.179 * joy
        + 0.341 * fold,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.096 * sin(p)
            - 0.158 * walk * cos(p)
            - 0.319 * count
            + 0.131 * mark
            - 0.337 * sight
            + 0.319 * thrust
            + 0.284 * reel
            - 0.241 * hit
            + 0.23 * wave,
        )
        @ Q(
            X,
            -0.191
            + 0.049 * sin(p)
            + 0.117 * count
            + 0.141 * mark
            - 0.072 * sight
            - 0.089 * thrust
            + 0.192 * reel
            + 0.061 * wobble
            - 0.131 * joy
            + 0.133 * laugh * sin(5 * p)
            + 0.389 * sink,
        ),
    )
    key(
        "Satchel",
        Q(
            X,
            0.063 * cos(2 * p)
            + 0.231 * walk * sin(p)
            + 0.173 * mark
            - 0.217 * thrust
            + 0.181 * hit
            - 0.156 * joy
            + 0.219 * fold,
        ),
    )
    for i in range(3):
        key(
            f"Weight.{i}",
            Q(
                X,
                0.116 * sin(p + i)
                + 0.236 * walk * cos(p + i)
                + 0.221 * mark
                - 0.367 * thrust
                + 0.164 * reel
                + 0.311 * hit
                + 0.144 * joy
                + 0.137 * fold,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            delta = V(
                (
                    0.017 * sin(p)
                    + 0.091 * count
                    + 0.118 * mark
                    + 0.149 * sight
                    - 0.147 * thrust
                    + 0.092 * hit
                    - 0.127 * wave,
                    0.083 * walk * cos(p)
                    - 0.167 * count
                    - 0.093 * mark
                    + 0.216 * thrust
                    + 0.091 * hit
                    - 0.171 * joy
                    - 0.067 * fold,
                    0.019 * sin(2 * p)
                    - 0.142 * walk
                    + 0.093 * count
                    - 0.119 * mark
                    - 0.151 * thrust
                    + 0.118 * reel
                    - 0.184 * hit
                    + 0.218 * wave
                    - 0.487 * fold,
                )
            )
            target = h + delta
            rot = (
                Q(
                    Z,
                    0.293
                    + 0.166 * sin(p)
                    + 0.241 * count
                    + 0.461 * mark
                    - 0.133 * thrust
                    + 0.211 * hit,
                )
                @ Q(
                    Y,
                    -0.177
                    + 0.137 * count
                    + 0.139 * mark
                    - 0.396 * thrust
                    + 0.243 * hit
                    + 0.267 * wave
                    - 0.721 * fold,
                )
                @ Q(
                    X,
                    0.116 * sin(p)
                    + 0.149 * walk
                    + 0.224 * sight
                    - 0.416 * thrust
                    - 0.192 * hit
                    + 0.751 * fold,
                )
            )
        else:
            delta = V(
                (
                    0.027 * cos(p)
                    - 0.069 * mark
                    - 0.097 * sight
                    + 0.171 * reel
                    + 0.073 * hit
                    + 0.061 * wave,
                    0.051 * walk * sin(p)
                    + 0.079 * mark
                    + 0.151 * sight
                    - 0.059 * reel
                    - 0.137 * hit
                    + 0.073 * fold,
                    0.016 * cos(p)
                    + 0.054 * walk
                    + 0.167 * mark
                    + 0.136 * sight
                    + 0.071 * reel
                    + 0.122 * hit
                    + 0.267 * joy
                    - 0.058 * fold,
                )
            )
            target = (h + delta).lerp(V((0, -0.657, 1.607)) - shift, thrust)
            rot = (
                Q(
                    Y,
                    0.071
                    + 0.06 * sin(p)
                    + 0.131 * walk
                    - 0.248 * mark
                    - 0.191 * sight
                    + 0.319 * hit
                    + 0.226 * reel
                    + 0.259 * joy
                    + 0.419 * fold,
                )
                @ Q(
                    X,
                    0.081
                    + 0.036 * cos(p)
                    + 0.093 * walk
                    + 0.163 * mark
                    + 0.703 * sight
                    + 0.321 * reel
                    - 0.139 * hit
                    + 0.349 * wave
                    + 0.961 * fold,
                )
            ).slerp(Q(X, pi / 2), thrust)
        d = target - start
        target = start + d.normalized() * min(
            d.length, (a - k).length + (h - k).length - 0.003
        )
        u, v, slide = solve(
            a, k, h, start, target, 0.701 * s * X + 0.339 * Y - 0.651 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ u, turn.inverted() @ slide)
        key(f"Forearm.{s}", u.inverted() @ v)
        key(f"Hand.{s}", rot, target - h)
        key(
            f"Wristcloth.{s}",
            u.inverted()
            @ Q(
                X,
                0.089 * sin(p + s)
                + 0.234 * walk * cos(p + s)
                + 0.193 * sight
                - 0.246 * thrust
                + 0.316 * hit
                + 0.176 * wave
                - 0.134 * fold,
            ),
        )
        key(
            f"Braid.{s}",
            Q(
                Y,
                0.086 * sin(p + s)
                + 0.112 * walk
                - 0.117 * mark
                + 0.191 * thrust
                + 0.197 * hit
                + 0.083 * laugh,
            )
            @ Q(
                X,
                0.107 * cos(2 * p)
                + 0.117 * sight
                + 0.263 * thrust
                - 0.217 * hit
                - 0.194 * joy
                - 0.377 * sink,
            ),
        )
    for i in range(4):
        bend = beat(
            "Idle",
            0.076 + 0.049 * i,
            0.217 + 0.049 * i,
            0.421 + 0.049 * i,
            0.684 + 0.049 * i,
        )
        key(
            f"Finger.{i}",
            Q(
                X,
                0.073
                + 0.113 * sin(p + i)
                + 0.799 * bend
                + 0.423 * mark
                + 0.316 * thrust
                + 0.568 * hit
                + 0.371 * fold,
            )
            @ Q(Y, (i - 1.5) * (0.044 + 0.138 * joy - 0.117 * hit + 0.081 * sight)),
        )
    # The polished rule slides through a fixed grip to reveal the final mark.
    key("Rod", Q(), 0.636 * thrust * Z)
    key("RuleTip")


bake(rig, tuple(counts.values()), pose)
