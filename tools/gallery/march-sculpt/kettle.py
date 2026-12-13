"""Bram Kettle • Foundry cook of Cinderward. Blender 4.3 -- model.glb."""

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
    "Bram Kettle", bpy.data.armatures.new("The missing tooth")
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
rng = random.Random(6197)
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
    hip = V((s * 0.151, 0, 1.05))
    knee = V((s * 0.192, -0.051, 0.578))
    ankle = V((s * 0.231, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.286, 0, 1.632))
    elbow = V((s * 0.396, -0.072, 1.256))
    wrist = V((-0.242, -0.391, 1.427)) if s < 0 else V((0.429, -0.284, 1.351))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Tie.{s}",
        chest + 0.274 * Y,
        chest + 0.056 * s * X + 0.293 * Y - 0.332 * Z,
        "Root",
    )
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.086 * F
joint("Kettle", rail, rail - 0.23 * Z, "Hand.-1")
joint("Ladle", bail, bail + 0.246 * Z, "Hand.1")
kettle_lid = rail - 0.164 * Z
joint("Lid", kettle_lid, kettle_lid + 0.044 * Z, "Kettle")
for j in range(5):
    p = rail - 0.154 * Z - 0.165 * X + 0.097 * F
    joint(f"Steam.{j}", p, p + 0.11 * Z, "Kettle")

mesh.sculpt()
panel = mesh.front = paint(
    "Unbleached towelling",
    Path(__file__).resolve().parents[3] / "site/infirmary/bram_kettle.webp",
)
shader = panel.node_tree.nodes["Principled BSDF"]
shader.inputs["Roughness"].default_value = 0.79
shader.inputs["Specular IOR Level"].default_value = 0.206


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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Umber iris", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 430, 1 - y / 724)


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


skin = finish("Stove warmth", (0.204, 0.098, 0.057))
blush = finish("Warm ochre", (0.136, 0.058, 0.033))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.024, 0.014, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.148, 0.106, 0.071))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.00061


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


# High bald crown, wide zygoma, soft jowls and a short chin.
profiles = [
    (-281, 1, -132, 0.1),
    (-269, 57, -116, 79),
    (-244, 117, -81, 123),
    (-201, 149, -55, 156),
    (-167, 169, -28, 179),
    (-114, 182, -16, 204),
    (-74, 187, -2, 213),
    (-39, 187, 8, 216),
    (0, 185, 13, 218),
    (64, 179, 16, 222),
    (114, 164, 21, 211),
    (178, 141, 21, 186),
    (225, 104, 24, 144),
    (252, 74, 24, 98),
    (272, 47, 24, 61),
    (281, 23, 24, 27),
    (283, 1, 24, 1),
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
    x = abs(x)
    f = -32 * g(x - 113, z + 62, 56, 42) + 2 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        17 * g(x, z - 16, 32, 69)
        + 29 * g(x, z + 38, 38, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 1.687 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 5.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 13 * g(x - 37, z + 80, 31, 21) + 11 * g(x, z + 85, 47, 39)
    f -= 14 * g(x - 103, z + 122, 68, 49) + 7 * g(x, z + 219, 51, 31)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 564 / D - 281
x = np.sin(a) * np.array([section(v)[0] for v in z[:, 0]])[:, None]


def dapple(x0, z0, w, h):
    return np.exp(-((abs(x) - x0) ** 2 / w**2 + (z - z0) ** 2 / h**2)) * np.clip(
        np.cos(a), 0, 1
    )


tone = np.random.default_rng(4092).normal(0.87, 0.065, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.507 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.083
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
# Resample the painted brow and crown onto the curved skin atlas.
# Eyes, lip edges and hairline receive independent geometry.
art = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
aw, ah = art.size
pixels = np.array(art.pixels[:]).reshape(ah, aw, 4)[::-1, :, :3]
px = 206 + 0.491 * x + 0.036 * z
py = 104 - 0.392 * z + 0.000293 * z * z - 0.033 * x
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
base = tone[:, :, None] * np.array([0.501, 0.363, 0.274])
blend = (
    np.clip((np.cos(a) - 0.31) / 0.47, 0, 1)
    * np.clip((z + 147) / 71, 0, 1)
    * np.clip((202 - z) / 43, 0, 1)
    * np.clip((158 - abs(x)) / 31, 0, 1)
)
blend *= 1 - 0.884 * dapple(82, 0, 49, 21)
pix[:, :, :3] = base + blend[:, :, None] * 0.724 * (photo - base)
pix[:, :, 0] += 0.032 * dapple(87, -76, 61, 48)

complexion = finish("Foundry skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Bram • firelit complexion", width=W, height=D)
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


grid(138, 146, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.207 * Z, 0.112 * X, 0.112 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    # Paint the pupil and iris onto the curved aperture so the upper lid
    # covers the top of the iris, even in three-quarter view.
    def aperture(u, v):
        f = sin(pi * u) ** 0.74
        return facepos(
            s * (39 + 82 * u),
            -5 + 7 * u + f * (-11.5 + 22 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Roasted umber " + str(s), (0.138, 0.093, 0.051), rough=0.50)
    colour.use_nodes = True
    layer = colour.node_tree
    eye_image = bpy.data.images.new("Bram iris " + str(s), width=192, height=64)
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
                (0.051, 0.032, 0.024)
                if r < 8.17
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.227 + tint, 0.142 + tint, 0.09 + tint)
                        if r <= 16
                        else (0.405, 0.341, 0.274)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00112, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (11 if k else -9) * sin(pi * u), -0.27), v
            ) + 0.00121 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00091 if k else 0.00051,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 33 + 15 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00145 * (1.1 - t),
            H,
            rng.choice([wood, hair, hair]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 6 + 12 * sin(pi * t), 1.6),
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
    oval(facepos(s * 31, -102, 3), 0.006 * X, 0.002 * F, 0.0021 * Z, fold, H)
    ear = pt(s * 190, -16, -82)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.013 * X, Y * 0.012, Z * 0.032, 0.0035, H, skin)
    oval(ear + 0.014 * s * X + 0.004 * F, 0.005 * X, 0.011 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 144 * (u - 0.5)
    z = (
        -155
        - 4 * abs(2 * u - 1) ** 2
        + ((3 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.105, 0.042, 0.032), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.407, 0.264, 0.211]) + grad * np.array(
    [-0.009, -0.062, -0.018]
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
    lambda u, v: (mouth(u, 0, 0).lerp(mouth(u, 0, 1), v) - 0.0008 * F, H, (u, v)),
    fold,
)
tar = finish("Ink black", (0.016, 0.014, 0.013), 0.33, 0.5)
ash = finish("Iron-grey", (0.082, 0.061, 0.047))
hemp = finish("Waxed cotton", (0.157, 0.111, 0.078))
cloud = finish("Silver curls", (0.366, 0.318, 0.283))
shadow = finish("Coils", (0.029, 0.022, 0.021))
wine = finish("Dried plum", (0.084, 0.023, 0.027))
# Stippled two-tone beard. The soft undercoat wraps the mandible, then
# whiskers trail over it in separate grey and dark currents.
coal = finish("Soot beard", (0.009, 0.005, 0.004), rough=0.88)
streak = finish("Salt streak", (0.238, 0.202, 0.184), rough=0.829)
umberhair = finish("Warm beard", (0.035, 0.017, 0.009), rough=0.916)
for m in [hair, ash, shadow]:
    m.roughness = 0.942


def beardfield(t, v):
    a = (v - 0.5) * 2.83
    top = -195 + 142 * (abs(a) / 1.415) ** 2.21 + sin(18 * a) * 5
    lower = -271 + 91 * (abs(a) / 1.415) ** 1.69
    z = top + (lower - top) * t
    w, y, d = section(z)
    x = w * sin(a)
    p = facepos(x, z)
    p += X * sin(a) * 0.009 * t + 0.004 * F
    p += F * 0.018 * sin(t * pi * 0.74) - Z * 0.006 * t
    return p


grid(19, 91, lambda t, v: (beardfield(t, v), H, (t, v)), coal)
for j in range(830):
    t = rand(-0.092, 0.898)
    v = rand(0.008, 0.992)
    p = beardfield(t, v)
    shift = rand(-0.031, 0.031)
    q = beardfield(min(1, t + 0.244), v + shift) + F * 0.003
    extent = rand(0.006, 0.014)
    a = rand(-0.003, 0.003)
    line = [
        p + 0.001 * Y,
        p.lerp(q, 0.31) + F * 0.004 + a * X,
        q - a * X,
        q - Z * extent + X * rand(-0.004, 0.004) + Y * 0.004,
    ]
    m = rng.choice([coal, hair, shadow, umberhair])
    if 0.031 < abs(v - 0.5) < 0.142 and t > 0.124 and rng.random() < 0.72:
        m = rng.choice([streak, streak, ash])
    tube(lambda u: path(line, u), lambda u: 0.0014 * (1 - u**1.91), H, m, 7, 4)
for s in sides:
    for i in range(178):
        t = rand(0, 1)
        x = 3 + 72 * t
        z = -111 - rand(0, 17) - 24 * t * t
        start = facepos(s * x, z, 1)
        mid = facepos(s * (x + 12), z - 7, 15)
        tail = facepos(s * (x + 23), z - 18 - 33 * t, 14)
        line = [start, mid, tail, tail + 0.004 * s * X - 0.004 * Z]
        tube(
            lambda u: path(line, u),
            lambda u: 0.00189 * (1 - u**1.46),
            H,
            rng.choice([hair, coal, hair, umberhair, ash]),
            8,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.319, 0.233, 0.904),
            (0.306, 0.249, 1.087),
            (0.312, 0.266, 1.279),
            (0.324, 0.258, 1.411),
            (0.326, 0.234, 1.519),
            (0.298, 0.193, 1.608),
            (0.221, 0.146, 1.683),
            (0.122, 0.121, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x + fold) * sin(a),
            -(y + fold) * cos(a) - 0.017 - 0.018 * u,
            z + 0.044 * (1 - u) ** 7 * sin(3 * a),
        )
    )


def jw(t):
    return mix("Hem", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        uv(42 + 19 * sin(tau * v), 423 - 101 * u),
    ),
    panel,
)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(92 + 14 * t, 297 + 38 * v)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: fn(t, k * width * 0.5), 0.0028, w, wood, 36, 5)
        stitch(lambda t: fn(t, k * width * 0.37) + 0.003 * F, w, straw, 32)


def buckle(p, angle, w, r):
    a = Q(Y, angle) @ X
    b = Q(Y, angle) @ Z
    corners = [p + r * (a * i + b * k) for i, k in [(-1, 1), (1, 1), (1, -1), (-1, -1)]]
    for i in range(4):
        arc([corners[i], corners[(i + 1) % 4]], 0.005, w, brass, 3, 7)
        bead(corners[i], 0.006, w, copper)
    arc([p - r * b, p + r * b], 0.003, w, copper, 3)
    arc([p, p + a * r * 1.27 + 0.004 * F], 0.003, w, brass, 4)


# Pinned under the shoulder braces, the apron falls over the knees.
# Each seam follows the same hem deflection as the surrounding hide.
def apron(t, v):
    a = (v - 0.5) * (2.463 - 0.832 * t)
    if t < 0.484:
        p = jerkin(0, a, 0.019)
        p.z = 0.467 + 0.437 * t / 0.484 + 0.016 * cos(6 * a) + t * 0.024 * sin(3 * a)
        p += F * (0.486 - t) * (0.153 + 0.037 * sin(9 * a))
        return p
    u = 0.646 * (t - 0.484) / 0.516
    p = jerkin(u, a, 0.021)
    p.z += 0.029 * cos(2 * a) * t
    return p


def aw(t):
    return jw(max(0, (t - 0.484) / 0.516 * 0.646))


grid(68, 44, lambda t, v: (apron(t, v), aw(t), uv(86 + 52 * v, 531 - 93 * t)), panel)
for v in [0.012, 0.987]:
    tube(lambda t: apron(t, v), 0.005, aw, dark, 63, 6)
    stitch(lambda t: apron(t, 0.031 if v < 0.5 else 0.969) + 0.005 * F, aw, hemp, 73)
for t in [0.018, 0.973]:
    tube(lambda v: apron(t, v), 0.008, aw(t), dark, 34, 6)
    stitch(
        lambda v: apron(t - 0.013 if t > 0.5 else t + 0.012, v) + F * 0.006,
        aw(t),
        straw,
        54,
    )
for s in sides:

    def strap(t, d):
        return (
            path(
                [
                    apron(0.958, 0.5 + s * 0.351),
                    V((s * 0.196, -0.235, 1.529)),
                    V((s * 0.204, -0.166, 1.665)),
                    V((s * 0.189, -0.012, 1.744)),
                    V((s * 0.151, 0.143, 1.684)),
                    V((s * 0.043, 0.234, 1.526)),
                    V((-s * 0.156, 0.226, 1.326)),
                    V((-s * 0.219, 0.192, 1.191)),
                ],
                t,
            )
            + d * X
        )

    leather_band(strap, lambda t: torso, 0.065)
    p = strap(0.107, 0) + 0.015 * F
    buckle(p, -0.064 * s, torso, 0.031)
    for j in range(3):
        bead(strap(0.022 + 0.16 * j, 0) + 0.008 * F, 0.007, torso, brass)
    # Loose apron ties pinned to the rear knot.
    w = group(f"Tie.{s}")

    def knot(t):
        return V(
            (
                0.069 * s * sin(pi * t * 0.73) + 0.041 * t,
                0.262 + 0.031 * sin(t * 4),
                1.20 - 0.339 * t + 0.051 * t * s,
            )
        )

    grid(
        24,
        4,
        lambda t, v: (knot(t) + 0.04 * (v - 0.5) * X, w, uv(91 + v * 11, 411 + t * 51)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: knot(t) + 0.02 * k * X, 0.002, w, straw, 19, 4)


def belt(t, d):
    return jerkin(0.216, t * tau, 0.026) + d * Z


leather_band(belt, lambda t: waist, 0.066)
textile(V((0, 0.253, 1.193)), 0.056 * X, 0.048 * Y, 0.035 * Z, waist, (91, 478))


# A double-striped rag over the left shoulder, with unpicked warp ends.
def cloth(t, v):
    p = path(
        [
            V((0.306, -0.269, 1.33)),
            V((0.278, -0.232, 1.596)),
            V((0.263, -0.132, 1.711)),
            V((0.26, 0.018, 1.763)),
            V((0.274, 0.166, 1.657)),
            V((0.306, 0.207, 1.406)),
        ],
        t,
    )
    p += X * (v - 0.5) * (0.137 + 0.062 * abs(0.5 - t))
    n = F * cos(pi * t) + Z * sin(pi * t)
    p += n * (
        0.016 + 0.009 * cos(tau * (3.12 * v + 0.26 * t)) + 0.004 * sin(37 * v + 3 * t)
    )
    return p


grid(51, 37, lambda t, v: (cloth(t, v), torso, uv(23 + 44 * v, 341 + 48 * t)), panel)
for t in [0.062, 0.082, 0.101, 0.893, 0.916, 0.937]:
    tube(lambda v: cloth(t, v), 0.004, torso, wine, 44, 6)
for j in range(35):
    p = cloth(0, j / 35)
    arc(
        [p, p - Z * 0.009, p - Z * rand(0.014, 0.032) + X * rand(-0.008, 0.008)],
        0.0016,
        torso,
        hemp,
    )
for j in range(2):
    tube(
        lambda v: jerkin(0.93 + 0.049 * j, v * tau, 0.006),
        0.011,
        torso,
        panel,
        45,
        8,
        sampled(21, 361, 23, 38),
    )


# A stitched patch measures the six shifts since the foreman last ate.
def patch(t, v):
    return (
        apron(0.176 + 0.221 * t, 0.535 + 0.318 * v)
        + F * (0.009 + 0.012 * sin(pi * v))
        + 0.007 * X
    )


grid(
    23,
    18,
    lambda t, v: (patch(t, v), aw(0.176 + 0.221 * t), uv(115 + 24 * v, 443 + 37 * t)),
    panel,
)
for v in [0.024, 0.976]:
    stitch(lambda t: patch(t, v) + 0.002 * F, aw(0.287), hemp, 17)
for t in [0.053, 0.944]:
    stitch(lambda v: patch(t, v) + 0.002 * F, aw(0.287), hemp, 19)
for i in range(6):
    p = patch(0.621, 0.144 + 0.141 * i)
    arc([p - Z * 0.029, p + Z * 0.012 + 0.004 * X], 0.0026, aw(0.287), floss)
for j in range(4):
    p = jerkin(0.694 + 0.051 * j, 0.018, 0.019)
    oval(p, 0.009 * X, 0.005 * F, 0.009 * Z, wood, torso)
for s in sides:
    line = [
        jerkin(0.676, 0.009 * s, 0.015),
        jerkin(0.817, 0.164 * s, 0.013),
        jerkin(0.942, 0.416 * s, 0.008),
        jerkin(0.98, 1.23 * s, 0.011),
    ]
    arc(line, 0.014, torso, panel, 24, 9, sampled(23, 356, 22, 43))
    stitch(lambda t: path(line, t) + 0.014 * F, torso, straw, 23)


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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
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
        [0.135, 0.133, 0.125, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(98 + 18 * sin(tau * v), 459 + 57 * u),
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
                0.081 * sin(a) * q,
                -(0.153 * q * cos(a) + 0.057 - 0.04 * t),
                -0.1106 + 0.174 * t - 0.062 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        39,
        lambda u, v: (boot(u, v), shoe, uv(96 + 13 * sin(tau * v), 521 - u * 53)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (110, 488))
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
        [0.119, 0.136, 0.126, 0.116, 0.108, 0.094, 0.088, 0.079, 0.055],
        lambda u, v: uv(
            42 + 21 * sin(tau * v) if u < 0.535 else 117 + 47 * sin(tau * v),
            312 + 206 * u if u < 0.535 else 566 + 78 * u,
        ),
    )
    textile(a, 0.133 * X, 0.146 * Y, 0.126 * Z, group(upper), (41, 341))
    for i in [0.267, 0.401, 0.475, 0.509, 0.539]:
        tube(
            lambda t: sleeve(i + 0.017 * sin(tau * 3 * t), t),
            0.018 if i > 0.43 else 0.008,
            sw(i),
            panel,
            38,
            8,
            sampled(21, 365, 21, 42),
        )
    w = group(f"Hand.{s}")
    c = rail if s < 0 else bail
    lateral = Z
    back = X * s
    oval(h + 0.046 * F + 0.014 * back, 0.052 * X, 0.069 * Y, 0.052 * Z, skin, w)
    for j in range(4):
        q = c + (j - 1.5) * 0.025 * lateral
        pts = [
            q - 0.036 * F + 0.028 * back,
            q + 0.012 * F + 0.036 * back,
            q + 0.038 * F + 0.017 * back,
            q + 0.032 * F - 0.018 * back,
            q + 0.007 * F - 0.031 * back,
        ]
        arc(pts, lambda t: 0.0145 - 0.004 * t, w, skin, 15, 9)
        oval(pts[2] + 0.009 * F, 0.007 * lateral, 0.003 * F, 0.008 * back, blush, w)
        arc(
            [
                pts[2] - 0.009 * lateral + 0.012 * F,
                pts[2] + 0.009 * lateral + 0.012 * F,
            ],
            0.0009,
            w,
            blush,
        )
    arc(
        [
            c - 0.061 * F + 0.031 * lateral,
            c - 0.039 * F + 0.057 * lateral,
            c + 0.014 * F + 0.053 * lateral + 0.022 * back,
        ],
        0.016,
        w,
        skin,
    )

# Hammered copper. Alternating rows of shallow circular punches displace
# the metal itself, allowing the bright spots to travel as the pot rocks.
metal = finish("Forge copper", (0.364, 0.123, 0.045), 0.816, 0.319)
patina = finish("Smoked rim", (0.105, 0.043, 0.024), 0.751, 0.352)
tinning = finish("White tin", (0.325, 0.311, 0.264), 0.828, 0.359)
W = group("Kettle")
centre = rail - 0.296 * Z


def pot(t, v):
    z, r = profile(
        [
            (-0.137, 0.001),
            (-0.131, 0.089),
            (-0.119, 0.132),
            (-0.092, 0.155),
            (-0.059, 0.171),
            (0.002, 0.181),
            (0.066, 0.162),
            (0.099, 0.143),
            (0.119, 0.108),
            (0.132, 0.095),
        ],
        t,
    )
    a = tau * v
    row = round(t * 16)
    b = (v * 39 - 0.5 * (row % 2) + 0.5) % 1 - 0.5
    y = t * 16 - row
    r -= 0.00356 * max(0, 1 - 4 * (b * b + y * y)) ** 1.43
    return centre + Z * z + r * (X * sin(a) + F * cos(a))


grid(91, 183, lambda t, v: (pot(t, v), W, (v, t)), metal)
for z, r, m in [(-0.127, 0.108, patina), (0.119, 0.109, patina), (0.13, 0.096, brass)]:
    ring(centre + z * Z, r * X, r * Y, 0.006, W, m, 50)
for s in sides:
    pivot = rail + s * 0.145 * X - 0.18 * Z
    ring(pivot, 0.021 * Y, 0.023 * Z, 0.007, W, brass)
    bead(pivot, 0.014, W, patina)
    arc(
        [
            pivot,
            rail + 0.166 * s * X - 0.092 * Z,
            rail + 0.124 * s * X - 0.018 * Z,
            rail,
        ],
        0.015,
        W,
        metal,
        24,
        12,
    )
    for j in range(4):
        ring(
            rail + 0.059 * s * X + 0.008 * s * j * X - 0.006 * Z,
            0.015 * Y,
            0.015 * Z,
            0.002,
            W,
            patina,
            16,
        )
arc([rail - 0.063 * X, rail + 0.063 * X], 0.017, W, wood)
hood = group("Lid")
oval(kettle_lid, 0.108 * X, 0.108 * Y, 0.022 * Z, metal, hood, 41, 18)
ring(kettle_lid, 0.111 * X, 0.111 * Y, 0.005, hood, patina, 44)
arc([kettle_lid, kettle_lid + 0.034 * Z], 0.011, hood, brass)
oval(kettle_lid + 0.043 * Z, 0.024 * X, 0.024 * Y, 0.011 * Z, patina, hood)
nozzle = -0.8 * X + 0.6 * F
mouth = centre + nozzle * 0.276 + 0.169 * Z
curve = [
    centre + nozzle * 0.141 - 0.04 * Z,
    centre + nozzle * 0.196 + 0.004 * Z,
    centre + nozzle * 0.222 + 0.112 * Z,
    mouth,
]
arc(curve, lambda t: 0.027 + 0.026 * (1 - t) ** 2 + 0.007 * t**7, W, metal, 26, 15)
normal = (curve[-1] - curve[-2]).normalized()
right = normal.cross(Z).normalized()
up = normal.cross(right)
ring(mouth, 0.034 * right, 0.034 * up, 0.004, W, brass)
oval(mouth, 0.034 * right, 0.034 * up, 0.002 * normal, ink, W)
# Ladle with a hollow bowl and loop.
L = group("Ladle")
arc([bail - 0.131 * Z, bail + 0.214 * Z], 0.017, L, wood, 13, 12)
for j in range(3):
    ring(bail + (0.149 + 0.012 * j) * Z, 0.018 * X, 0.018 * Y, 0.003, L, brass)
ring(bail - 0.147 * Z, 0.022 * X, 0.028 * Z, 0.005, L, copper)
arc([bail + 0.173 * Z, bail + 0.313 * Z], 0.013, L, tinning)
cup = bail + 0.376 * Z


def bowl(t, v):
    a = tau * v
    return (
        cup + 0.092 * t * X * sin(a) + 0.103 * t * Z * cos(a) + Y * 0.066 * (1 - t * t)
    )


grid(21, 47, lambda t, v: (bowl(t, v), L, (t, v)), tinning)
ring(cup, 0.092 * X, 0.103 * Z, 0.004, L, brass, 48)
for j in range(5):
    w = group(f"Steam.{j}")
    p = rail - 0.154 * Z - 0.165 * X + 0.097 * F
    tube(
        lambda t: p + 0.023 * X * sin(7 * t + j) + 0.074 * t * F + 0.182 * t * Z,
        lambda t: 0.008 * sin(pi * t) ** 0.52,
        w,
        linen,
        18,
        5,
    )
mesh.finish("Workers' measure")
counts = dict(Idle=112, Move=48, Attack=82, Hit=23, Victory=102, Yield=79)


def pose(name, t, p, key, beat):
    frame = round(counts[name] * t)

    def cue(a, b, c, d):
        return beat("Attack", a / 82, b / 82, c / 82, d / 82)

    step = float(name == "Move")
    wind = cue(1, 19, 22, 41)
    sling = cue(12, 26, 27, 38)
    slam = cue(28, 42, 43, 63)
    toss = cue(15, 36, 41, 67)
    ringout = cue(42, 49, 54, 76)
    hit = beat("Hit", 0, 0.209, 0.27, 0.834)
    back = beat("Hit", 0.217, 0.512, 0.591, 0.98)
    salute = beat("Victory", 0.056, 0.39, 0.576, 0.907)
    search = beat("Victory", 0.296, 0.477, 0.572, 0.827)
    kneel = beat("Yield", 0.057, 0.826)
    bow = beat("Yield", 0.366, 0.971)
    breath = sin(p)
    offset = V(
        (
            0.014 * breath
            + 0.057 * step * cos(p)
            + 0.064 * wind
            - 0.092 * slam
            - 0.076 * hit,
            -0.007 * breath + 0.113 * wind - 0.139 * slam + 0.088 * hit,
            -0.029
            - 0.014 * breath
            - 0.026 * step
            - 0.022 * step * cos(p * 2)
            - 0.047 * wind
            - 0.103 * slam
            - 0.075 * hit
            - 0.217 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Hem", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    turn = Q(
        Z,
        0.038 * breath
        + 0.101 * step * sin(p)
        + 0.359 * wind
        - 0.481 * slam
        + 0.203 * hit
        - 0.117 * search,
    ) @ Q(
        X,
        0.015 * breath
        + 0.064 * step
        - 0.067 * sling
        + 0.211 * slam
        - 0.218 * hit
        + 0.147 * back
        + 0.237 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.073
            - 0.114 * breath
            - 0.404 * wind
            + 0.312 * slam
            + 0.146 * sling
            - 0.219 * search
            + 0.247 * hit,
        )
        @ Q(
            X,
            -0.087
            + 0.039 * cos(p * 2)
            + 0.233 * wind
            - 0.082 * slam
            + 0.218 * ringout
            + 0.267 * back
            - 0.188 * salute
            + 0.558 * bow,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Tie.{s}",
            Q(
                Y,
                -s
                * (
                    0.062
                    + 0.068 * sin(2 * p + s)
                    + 0.129 * step
                    + 0.183 * kneel
                    + 0.087 * hit
                ),
            )
            @ Q(X, 0.092 + 0.073 * cos(p + s) + 0.129 * step + 0.196 * slam),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.025 * breath
                    - 0.083 * wind
                    - 0.114 * toss
                    - 0.124 * hit
                    - 0.129 * kneel,
                    -0.043 * step * cos(p) - 0.094 * wind - 0.086 * toss - 0.146 * bow,
                    0.016 * breath
                    + 0.024 * step
                    + 0.041 * sling
                    + 0.161 * toss
                    + 0.082 * hit
                    - 0.098 * kneel
                    + 0.181 * salute,
                )
            )
            rotation = Q(
                Y, 0.042 * breath - 0.169 * wind - 0.174 * hit - 0.152 * kneel
            ) @ Q(
                X,
                0.054 * cos(p)
                + 0.117 * step
                - 0.116 * toss
                + 0.138 * salute
                + 0.175 * bow,
            )
        else:
            move = V(
                (
                    0.021 * breath
                    + 0.103 * sling
                    - 0.249 * slam
                    - 0.053 * ringout
                    + 0.054 * hit
                    - 0.031 * kneel,
                    -0.089 * step * cos(p)
                    - 0.013 * breath
                    + 0.204 * sling
                    - 0.448 * slam
                    - 0.139 * ringout
                    - 0.157 * salute
                    - 0.128 * bow,
                    0.016 * breath
                    + 0.036 * step
                    + 0.201 * wind
                    + 0.286 * sling
                    - 0.088 * slam
                    + 0.162 * ringout
                    + 0.117 * hit
                    + 0.388 * salute
                    - 0.17 * kneel,
                )
            )
            rotation = Q(Y, 0.051 * breath - 0.066 * salute + 0.139 * hit) @ Q(
                X, 0.036 * step - 0.098 * sling + 0.243 * slam + 0.143 * bow
            )
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.003
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
    key(
        "Kettle",
        Q(
            X,
            0.039 * sin(p * 2)
            + 0.078 * step
            - 0.226 * toss
            - 0.112 * hit
            - 0.104 * bow,
        )
        @ Q(Y, 0.126 * wind - 0.219 * toss),
    )
    key(
        "Ladle",
        Q(
            X,
            0.265
            + 0.118 * breath
            - 0.747 * sling
            + 1.115 * slam
            + 0.314 * ringout
            - 0.224 * step
            + 0.464 * hit
            + 0.536 * bow,
        )
        @ Q(Y, 0.194 * sling - 0.249 * slam - 0.271 * salute),
    )
    key(
        "Lid",
        Q(Y, 0.062 * sin(2 * p) + 0.263 * toss + 0.141 * hit),
        Z * (0.003 + 0.002 * sin(p * 2) + 0.046 * toss + 0.018 * hit),
    )
    for j in range(5):
        active = cue(19 + j * 2, 29 + j * 2, 46 + j, 57 + j * 3)
        n = f"Steam.{j}"
        key(
            n,
            Q(Y, -0.46 + 0.184 * j + 0.149 * breath) @ Q(X, 0.209 * sin(2 * p + j)),
            X * (-0.062 + 0.009 * j - 0.126 * active)
            + F * 0.072
            + Z * (0.008 * j + 0.027 + 0.094 * active),
        )
        b = rig.pose.bones[n]
        b.scale = (0.00001 + active * (0.76 + 0.077 * j),) * 3
        b.keyframe_insert("scale", frame=frame)


bake(rig, tuple(counts.values()), pose)
