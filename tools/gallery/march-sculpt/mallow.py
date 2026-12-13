"""Ruun Mallow • Fosterer of the altered. Blender 4.3 -- model.glb."""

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
    "Ruun Mallow", bpy.data.armatures.new("The final seam")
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
rng = random.Random(11741)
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
    shoulder = V((s * 0.267, 0, 1.645))
    elbow = V((s * 0.36, -0.034, 1.238))
    wrist = V((-0.279, -0.424, 1.298)) if s < 0 else V((0.341, -0.357, 1.234))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Braid.{s}",
        head + V((s * 0.13, -0.019, -0.057)),
        head + V((s * 0.183, -0.184, -0.392)),
        "Head",
    )
    joint(
        f"Flap.{s}",
        chest + V((s * 0.214, 0, 0.081)),
        chest + V((s * 0.273, 0.113, -0.636)),
        "Root",
    )
rail = arms[-1][2] + 0.087 * F
bail = arms[1][2] + 0.086 * F
for s, h in [(-1, rail), (1, bail)]:
    joint(f"Fan.{s}", h, h + 0.242 * Z, f"Hand.{s}")
    for j in range(7):
        joint(f"Quill.{s}.{j}", h + 0.037 * Z, h + 0.361 * Z, f"Fan.{s}")
    joint(f"Ribbon.{s}", h, h - 0.181 * Z, f"Fan.{s}")

mesh.sculpt()
panel = mesh.front = paint(
    "Mulberry quilting",
    Path(__file__).resolve().parents[3] / "site/infirmary/ruun_mallow.webp",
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


skin = finish("Warm bark", (0.132, 0.051, 0.028))
blush = finish("Warm ochre", (0.078, 0.024, 0.012))
fold = finish("Warm folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.024, 0.014, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.57, 0.265, 0.074), 0.18, 0.5)
sclera = finish("Ivory", (0.148, 0.106, 0.071))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000607


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


# Heavy orbital shelf, broken nose, wide cheekbones and cleft square jaw.
profiles = [
    (-281, 1, -102, 0.1),
    (-272, 65, -105, 93),
    (-244, 123, -82, 117),
    (-206, 158, -48, 154),
    (-158, 166, -34, 181),
    (-106, 168, -8, 196),
    (-74, 186, 0, 209),
    (-39, 184, 7, 219),
    (0, 179, 8, 209),
    (64, 172, 19, 228),
    (123, 175, 24, 217),
    (181, 151, 19, 188),
    (236, 126, 24, 141),
    (269, 76, 21, 87),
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
    signed = x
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
    f -= 12 * g(x - 77, z - 29, 64, 33) + 9 * g(x - 45, z + 88, 31, 27)
    f += 6 * g(signed + 113 + (z + 66) * 0.59, z + 66, 5, 48)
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
px = 235 + 0.491 * x + 0.041 * z
py = 144 - 0.47 * z + 0.000329 * z * z + 0.028 * x
photo = pixels[np.clip(py, 0, ah - 1).astype(int), np.clip(px, 0, aw - 1).astype(int)]
base = tone[:, :, None] * np.array([0.389, 0.251, 0.191])
blend = (
    np.clip((np.cos(a) - 0.31) / 0.47, 0, 1)
    * np.clip((z + 147) / 71, 0, 1)
    * np.clip((202 - z) / 43, 0, 1)
    * np.clip((158 - abs(x)) / 31, 0, 1)
)
blend *= 1 - 0.884 * dapple(82, 0, 49, 21)
pix[:, :, :3] = base + blend[:, :, None] * 0.754 * (photo - base)
pix[:, :, 0] += 0.032 * dapple(87, -76, 61, 48)

complexion = finish("Dusk skin", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.063
tree = complexion.node_tree
im = bpy.data.images.new("Ruun • warm dusk", width=W, height=D)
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
            -4 + 2 * u + f * (-12 + 27 * v + 4 * v * (1 - u)),
            2.1 + 7.6 * f,
        )

    colour = finish("Hazel sap " + str(s), (0.138, 0.093, 0.051), rough=0.751)
    colour.use_nodes = True
    layer = colour.node_tree
    layer.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.043
    layer.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.682
    eye_image = bpy.data.images.new("Ruun iris " + str(s), width=192, height=64)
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
                if r < 8.02
                else (
                    (0.125, 0.072, 0.042)
                    if r < 9 or 16 < r < 18
                    else (
                        (0.328 + tint, 0.201 + tint, 0.087 + tint)
                        if r <= 16
                        else (0.402, 0.314, 0.251)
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
    bead(aperture(0.49 - 0.047 * s, 0.731) + F * 0.00047, 0.00113, H, pearl)

    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (11 if k else -9) * sin(pi * u), -0.27), v
            ) + 0.00102 * F * sin(pi * v) * sin(pi * u)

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
        z = 28 + 23 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00187 * (1.13 - t),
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
    x = 151 * (u - 0.5)
    z = (
        -151
        + 5 * abs(2 * u - 1) ** 2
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
rgba[:, :, :3] = np.array([0.311, 0.171, 0.129]) + grad * np.array(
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
streak = finish("Salt streak", (0.113, 0.093, 0.081), rough=0.829)
umberhair = finish("Warm beard", (0.035, 0.013, 0.007), rough=0.916)
for m in [hair, ash, shadow]:
    m.roughness = 0.942


def beardfield(t, v):
    a = (v - 0.5) * 2.83
    top = -198 + 127 * (abs(a) / 1.415) ** 2.21 + sin(18 * a) * 5
    lower = -259 + 88 * (abs(a) / 1.415) ** 1.69
    z = top + (lower - top) * t
    w, y, d = section(z)
    x = w * sin(a)
    p = facepos(x, z)
    p += X * sin(a) * 0.009 * t + 0.004 * F
    p += F * 0.018 * sin(t * pi * 0.74) - Z * 0.006 * t
    return p


grid(19, 91, lambda t, v: (beardfield(t, v), H, (t, v)), coal)
for j in range(483):
    t = rand(-0.092, 0.898)
    v = rand(0.008, 0.992)
    p = beardfield(t, v)
    shift = rand(-0.031, 0.031)
    q = beardfield(min(1, t + 0.244), v + shift) + F * 0.003
    extent = rand(0.004, 0.011)
    a = rand(-0.003, 0.003)
    line = [
        p + 0.001 * Y,
        p.lerp(q, 0.31) + F * 0.004 + a * X,
        q - a * X,
        q - Z * extent + X * rand(-0.004, 0.004) + Y * 0.004,
    ]
    m = rng.choice([coal, hair, shadow, umberhair])
    if 0.059 < abs(v - 0.5) < 0.181 and t > 0.124 and rng.random() < 0.116:
        m = rng.choice([streak, streak, ash])
    tube(lambda u: path(line, u), lambda u: 0.00154 * (1 - u**1.91), H, m, 7, 4)
for s in sides:
    for i in range(178):
        t = rand(0, 1)
        x = 3 + 72 * t
        z = -119 - rand(0, 15) - 13 * t * t
        start = facepos(s * x, z, 1)
        mid = facepos(s * (x + 12), z - 7, 15)
        tail = facepos(s * (x + 23), z - 18 - 33 * t, 14)
        line = [start, mid, tail, tail + 0.004 * s * X - 0.004 * Z]
        tube(
            lambda u: path(line, u),
            lambda u: 0.00207 * (1 - u**1.46),
            H,
            rng.choice([hair, coal, hair, umberhair, ash]),
            8,
            4,
        )
# Antlers, split ears and black plaits frame the old tear under the left eye.
burr = finish("Pear bark", (0.108, 0.052, 0.026), rough=0.615)
tine = finish("Antler points", (0.272, 0.173, 0.096), rough=0.521)
pitch = finish("Pitch curls", (0.009, 0.006, 0.009), rough=0.671)
winehair = finish("Clove hair", (0.031, 0.017, 0.021), rough=0.682)
rind = finish("Cuff patina", (0.156, 0.077, 0.043), 0.714, 0.42)
U = V


# A closely fitted cap continues under the coils and closes the rear
# part at the occiput. Individual curls taper at both ends.
def hairline(v):
    a = tau * v
    return (
        0.771
        - 0.035 * cos(a * 4) * max(0, cos(a)) ** 3
        - 0.398 * ease((abs(sin(a * 0.5)) - 0.603) / 0.308)
    )


def coiffure(t, v):
    u = hairline(v) * (1 - t) + t
    p = skull(u, v)
    return p + (p - head).normalized() * (0.008 + 0.002 * sin(33 * v + 4 * t))


grid(36, 69, lambda t, v: (coiffure(t, v), H, (v, t)), pitch)
for j in range(49):
    v = j / 49
    side = 1 if v < 0.5 else -1

    def coil(t):
        return (
            coiffure(t, v + side * 0.13 * t)
            + 0.004 * X * cos(19 * t + j)
            + 0.009 * Z * sin(11 * t + j * 0.6) * t
        )

    tube(
        coil,
        lambda t: 0.0106
        * (1 - 0.976 * t)
        * (0.28 + 0.72 * ease(t * 6))
        * (0.83 + 0.19 * sin(19 * t + j)),
        H,
        rng.choice([pitch, coal, hair]),
        18,
        6,
    )
for s in sides:
    side = s * X
    ear = pt(181 * s, -38, -57)

    def membrane(t, v):
        width = 0.054 * sin(0.46 + 2.66 * t) * (1 - 0.51 * t)
        p = (
            ear
            + side * 0.094 * t
            + 0.012 * t * Y
            + Z * (0.089 * t**1.76 - 0.042 * (1 - t))
        )
        p += (Z + 0.34 * Y) * v * width
        p += 0.027 * Y * sin(pi * v) * sin(t * pi)
        return p

    grid(26, 17, lambda t, v: (membrane(t, v), H, (t, v)), blush)
    for v in [0, 0.99, 0.68]:
        tube(
            lambda t: membrane(t, v),
            lambda t: 0.008 * (1.08 - t * 0.821),
            H,
            skin,
            22,
            7,
        )
    for j in range(2):
        ring(
            ear + side * (0.013 + 0.012 * j) - 0.039 * Z,
            X * 0.009,
            Z * (0.014 + 0.005 * j),
            0.0026,
            H,
            rind,
        )
    # Horn ribs follow each fork. Growth rings flatten toward the tips.
    main = [
        pt(s * 132, -142, 139),
        pt(s * 168, -164, 163),
        pt(s * 211, -146, 206),
        pt(s * 236, -116, 266),
        pt(s * 225, -81, 339),
    ]
    lines = [
        main,
        [main[2], pt(s * 272, -122, 224), pt(s * 315, -97, 272)],
        [main[3], pt(s * 271, -96, 277), pt(s * 279, -86, 302)],
    ]
    for i, line in enumerate(lines):
        radius = [0.025, 0.012, 0.009][i]
        tube(
            lambda t: path(line, t),
            lambda t: radius * (1 - 0.957 * t) * (1 + 0.044 * sin(t * 115)),
            H,
            burr,
            26,
            12,
        )
        for j in range(9):
            d = tau * j / 9
            offset = 0.948 * (cos(d) * Y + sin(d) * (side - Z).normalized())
            tube(
                lambda t: path(line, t) + offset * radius * (1 - 0.957 * t),
                lambda t: 0.00131 * (1 - t),
                H,
                tine if j % 3 else wood,
                17,
                4,
            )
        for j in range(3 if i == 0 else 1):
            p = path(line, 0.041 + j * 0.034)
            normal = (line[1] - line[0]).normalized()
            a = normal.orthogonal().normalized()
            b = normal.cross(a)
            r = radius * (1 - j * 0.033)
            ring(p, r * a, r * b, 0.002, H, rind, 16, 5)
        tube(
            lambda t: path(line, 0.769 + 0.231 * t),
            lambda t: radius * 0.266 * (1 - t),
            H,
            tine,
            8,
            7,
        )
    # Long scalp locks wrap the occipital mass and fall onto the shoulders.
    for j in range(45):
        t = j / 44
        top = (
            head
            + side * rand(0.005, 0.042)
            + U((0, -0.09 + 0.174 * t, 0.091 + rand(0, 0.018)))
        )
        line = [
            top,
            head
            + side * (0.044 + 0.033 * t)
            + U((0, -0.133 + 0.24 * t, 0.149 + 0.006 * cos(9 * t))),
            head
            + side * (0.107 + 0.031 * sin(t * pi))
            + U((0, -0.104 + 0.236 * t, 0.089)),
            head + side * (0.118 - 0.112 * t**3) + U((0, -0.012 + 0.191 * t, 0.044)),
            head + side * (0.163 - 0.145 * t**3) + U((0, 0.018 + 0.146 * t, -0.071)),
            head + side * (0.236 - 0.183 * t**2) + U((0, 0.039 + 0.136 * t, -0.176)),
            head
            + side * (0.25 - 0.237 * t**3)
            + U((0, 0.071 + 0.137 * t, rand(-0.343, -0.242))),
        ]
        phase = rand(0, tau)

        def curl(u):
            sweep = 0.009 + 0.011 * u
            return path(line, u) + sweep * (
                X * sin(36 * u + phase) + Y * cos(36 * u + phase)
            )

        tube(
            curl,
            lambda u: 0.0143 * (1 - 0.957 * u**4) * (0.18 + 0.82 * ease(u * 10)),
            H,
            rng.choice([pitch, coal, hair]),
            34,
            7,
        )
        for i in range(2):
            a = rand(0, tau)

            def fly(u):
                return curl(u) + 0.014 * (1 - u**3) * (
                    X * sin(u * 34 + a) + Y * cos(u * 34 + a)
                )

            tube(fly, lambda u: 0.00196 * (1 - u), H, winehair if i else hair, 27, 4)
    # The front coils start inside the cap to hide the ends of the locks.
    for j in range(31):
        t = j / 30
        top = head + side * 0.008 + U((0, -0.139 + 0.185 * t, 0.101 + 0.042 * t))
        line = [
            top,
            head
            + side * (0.027 + 0.014 * t)
            + U((0, -0.145 + 0.202 * t, 0.127 + 0.03 * t)),
            head
            + side * 0.073
            + U((0, -0.128 + 0.242 * t, 0.148 + 0.019 * sin(7 * t))),
            head + side * 0.126 + U((0, -0.091 + 0.232 * t, 0.111 + 0.019 * t)),
            head + side * 0.143 + U((0, -0.051 + 0.204 * t, 0.057)),
        ]
        phase = rand(0, tau)

        def twist(t):
            return path(line, t) + 0.008 * (
                X * cos(t * 18 + phase) + Z * sin(t * 18 + phase)
            )

        tube(
            twist,
            lambda u: 0.009 * max(0.023, sin(pi * u) ** 0.56),
            H,
            rng.choice([pitch, coal, hair]),
            23,
            7,
        )
        for k in range(2):
            tube(
                lambda u: twist(u)
                + 0.009 * (Y * cos(13 * u + k) + Z * sin(13 * u + k)),
                lambda u: 0.00103 * sin(pi * u) ** 0.46,
                H,
                winehair if k else hair,
                19,
                4,
            )
    # A handful of unruly baby hairs lie against the forehead and temple.
    for j in range(16):
        v = s * rand(0.021, 0.191)
        root = coiffure(0.049, v)
        end = skull(hairline(v) - 0.024, v + s * 0.022)
        arc(
            [root, root.lerp(end, 0.54) + 0.009 * F, end],
            lambda t: 0.0022 * (1 - t),
            H,
            pitch,
            8,
            4,
        )
    # A separate plait settles over the mantle.
    w = group(f"Braid.{s}")
    line = [
        head + V((s * 0.127, -0.018, -0.011)),
        head + V((s * 0.141, -0.055, -0.091)),
        head + V((s * 0.163, -0.154, -0.156)),
        head + V((s * 0.171, -0.222, -0.239)),
        head + V((s * 0.161, -0.289, -0.312)),
        head + V((s * 0.142, -0.312, -0.393)),
    ]
    for j in range(3):
        d = tau * j / 3
        tube(
            lambda t: path(line, t)
            + 0.013 * (X * sin(t * 39 + d) + Y * cos(t * 79 + 2 * d)),
            lambda t: 0.015 * (1 - 0.94 * t**9),
            w,
            [pitch, hair, coal][j],
            86,
            8,
        )
    for u in [0.318, 0.658, 0.863]:
        c = path(line, u)
        normal = (path(line, u + 0.01) - path(line, u - 0.01)).normalized()
        a = normal.cross(X).normalized()
        b = normal.cross(a)
        r = 0.029 * (1 - 0.357 * u**5)
        arc([c - 0.014 * normal, c + 0.014 * normal], r, w, rind, 4, 17)
        for n in [-1, 0, 1]:
            ring(c + 0.014 * n * normal, r * a, r * b, 0.0023, w, brass, 19, 5)
for i in range(2):
    tube(
        lambda t: facepos(-78 - 74 * t, -33 - 69 * t - 22 * i + 6 * sin(6 * t), 1.54),
        lambda t: 0.00134 * sin(pi * t),
        H,
        blush,
        18,
        5,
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
        uv(32 + 19 * sin(tau * v), 444 - 84 * u),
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


# Split, quilted overskirt. Quilting bulges between crossing rows of
# stitches, fading at the turn of each lapel.
brocade = finish("Plum binding", (0.086, 0.026, 0.032), rough=0.779)
faded = finish("Mulberry", (0.163, 0.067, 0.067), rough=0.712)
gilt = finish("Tarnished silk", (0.317, 0.172, 0.071), 0.193, 0.471)
bone = finish("Oat piping", (0.422, 0.298, 0.211), rough=0.72)
stem = finish("Rose madder", (0.129, 0.037, 0.026), rough=0.74)
for s in sides:

    def skirt(t, v):
        a = s * (0.017 + 0.132 * (1 - t) + v * (pi - 0.017 - 0.102 * (1 - t)))
        puff = 0.014 * abs(sin(9 * pi * v + 5 * pi * t) * sin(9 * pi * v - 5 * pi * t))
        r = 0.419 - 0.091 * t + puff + 0.019 * sin(a * 9 + 2 * t)
        return V(
            (
                r * sin(a),
                -(r - 0.038) * cos(a) - 0.018 - 0.047 * max(0, cos(a)) * (1 - t),
                0.369
                + 0.836 * t
                + 0.053 * (1 - t) ** 4 * sin(6 * a)
                - 0.044 * v * (1 - t),
            )
        )

    def weight(t):
        return mix(f"Flap.{s}", "Root", ease((t - 0.728) * 3.67))

    grid(
        41,
        69,
        lambda t, v: (skirt(t, v), weight(t), uv(36 + 18 * sin(10 * v), 473 - 104 * t)),
        panel,
    )
    for t in [0.012, 0.045, 0.956]:
        tube(lambda v: skirt(t, v), 0.006, weight(t), faded, 49, 5)
    for v in [0.018, 0.043]:
        tube(lambda t: skirt(t, v), 0.008, weight, brocade, 31, 5)
    for direction in [-1, 1]:
        for row in range(-4, 14):
            lo = max(0, -row / 5 if direction > 0 else (row - 9) / 5)
            hi = min(1, (9 - row) / 5 if direction > 0 else row / 5)
            if hi <= lo:
                continue

            def diagonal(t):
                u = lo + (hi - lo) * t
                return skirt(u, (row + direction * 5 * u) / 9)

            tube(diagonal, 0.00236, lambda t: weight(lo + (hi - lo) * t), gilt, 25, 4)

    # A spare sleeve down either side of the back with a scalloped open end.
    def spare(t, v):
        c = path(
            [
                V((0.206 * s, 0.119, 1.663)),
                V((0.267 * s, 0.201, 1.435)),
                V((0.311 * s, 0.228, 1.225)),
                V((0.233 * s, 0.297, 0.948)),
                V((0.271 * s, 0.302, 0.749)),
            ],
            t,
        )
        r = (
            0.083
            + 0.031 * sin(2 * pi * t)
            + 0.058 * t**5
            + 0.0087 * sin(7 * tau * v + 4 * t)
        )
        return (
            c
            + r * (cos(tau * v) * X + 0.697 * sin(tau * v) * Y)
            + 0.04 * t**4 * sin(tau * 4 * v) * Z
        )

    def freeweight(t):
        return mix("Chest", f"Flap.{s}", ease((t - 0.325) / 0.37))

    grid(
        36,
        31,
        lambda t, v: (
            spare(t, v),
            freeweight(t),
            uv(52 + 23 * sin(v * tau), 611 - 128 * t),
        ),
        panel,
    )
    for t in [0.778, 0.823, 0.888, 0.987]:
        tube(
            lambda v: spare(t, v),
            0.006,
            freeweight(t),
            faded if t > 0.85 else gilt,
            36,
            5,
        )
    for i in range(9):
        tube(
            lambda t: spare(t, i / 9 + 0.033 * sin(8 * t)),
            0.002,
            freeweight,
            gilt,
            22,
            4,
        )


def belt(t, d):
    return jerkin(0.289, t * tau, 0.023) + Z * d


leather_band(belt, lambda u: waist, 0.108)
# The nursery sling is folded and empty in the courtyard. An embroidered
# branch crosses the binding on each side of the knot.
knot = V((-0.061, -0.334, 1.335))
wrap = [
    knot,
    V((0.113, -0.292, 1.492)),
    V((0.234, -0.207, 1.658)),
    V((0.25, -0.041, 1.736)),
    V((0.185, 0.121, 1.711)),
    V((0.062, 0.222, 1.477)),
    V((-0.094, 0.284, 1.249)),
    V((-0.324, 0.024, 1.212)),
    V((-0.241, -0.223, 1.261)),
    knot,
]


def sling(t, d):
    a = path(wrap, t)
    tangent = (path(wrap, t + 0.0001) - path(wrap, t - 0.0001)).normalized()
    n = V((a.x, a.y, max(0, a.z - 1.558) * 1.35)).normalized()
    across = tangent.cross(n).normalized()
    width = 0.112 - 0.057 * cos(tau * t) ** 19
    return (
        a
        + d * across * width
        + n * (0.026 + 0.007 * cos(d * 15 + 14 * t) + 0.012 * sin(d * 8 - 6 * t))
    )


def ww(t):
    return mix("Chest", "Root", ease((t - 0.53) * 7) * ease((0.989 - t) * 7))


grid(
    104,
    24,
    lambda t, v: (sling(t, v * 2 - 1), ww(t), uv(286 + 34 * v, 405 + 31 * sin(5 * t))),
    panel,
)
for d in [-0.96, -0.837, 0.862, 0.979]:
    tube(lambda t: sling(t, d), 0.0047, ww, bone if abs(d) > 0.941 else stem, 93, 5)
for a, b in [(0.026, 0.32), (0.402, 0.627), (0.751, 0.976)]:

    def branch(t):
        return sling(a + (b - a) * t, 0.155 * sin(tau * 1.76 * t))

    tube(branch, 0.0035, lambda t: ww(a + (b - a) * t), stem, 36, 5)
    for j in range(17):
        t = 0.06 + j * 0.054
        p = branch(t)
        q = sling(a + (b - a) * (t + 0.052), (-1) ** j * 0.424)
        w = ww(a + (b - a) * t)
        arc([p, q], 0.002, w, stem, 5, 4)
        oval(q, (q - p) * 0.39, X * 0.008, Y * 0.009, stem, w, 9, 5)
for j in range(6):
    ring(knot + 0.018 * (j - 3) * X, Y * 0.074, Z * 0.059, 0.018, torso, bone, 23, 9)
for s in sides:

    def ends(t, d):
        return (
            knot
            + X * (s * (0.073 + 0.096 * t + 0.043 * sin(5 * t)) + 0.058 * d)
            + F * (0.012 + 0.008 * sin(7 * d) + 0.029 * t)
            - Z * t * (0.468 + 0.056 * s)
        )

    def et(t):
        return mix("Chest", "Hem", ease((t - 0.16) * 3))

    grid(
        29,
        14,
        lambda u, v: (ends(u, 2 * v - 1), et(u), uv(174 + 42 * v, 655 + 34 * u)),
        panel,
    )
    for d in [-0.889, 0.887]:
        tube(lambda t: ends(t, d), 0.004, et, stem, 26, 5)
    for i in range(17):
        p = ends(1, i / 8 - 1)
        arc(
            [p, p - Z * 0.021, p + X * rand(-0.006, 0.006) - Z * rand(0.026, 0.057)],
            0.002,
            et(1),
            bone,
            4,
            4,
        )
    tube(
        lambda t: jerkin(0.729 + 0.239 * t, s * (0.023 + 1.712 * t), 0.019),
        0.018,
        torso,
        bone,
        28,
        8,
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
        lambda u, v: uv(48 + 13 * sin(tau * v), 525 + 71 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(57 + 12 * sin(tau * v), 659 - u * 46)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (48, 633))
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
            36 + 22 * sin(tau * v),
            364 + 234 * u,
        ),
    )
    textile(a, 0.133 * X, 0.146 * Y, 0.126 * Z, group(upper), (43, 356))
    # Double sleeve border, quilted with staggered ochre crosses.
    for i in [0.164, 0.722, 0.756, 0.831, 0.891, 0.924]:
        tube(
            lambda t: sleeve(i + 0.008 * sin(tau * 5 * t), t),
            0.012 if i > 0.88 else 0.005,
            sw(i),
            brocade if i not in [0.722, 0.831] else gilt,
            29,
            7,
        )
    for j in range(8):
        for direction in [-1, 1]:

            def diamond(t):
                return sleeve(t * 0.717 + 0.081, j / 8 + direction * t * 0.41)

            tube(diamond, 0.0019, lambda t: sw(t * 0.717 + 0.081), gilt, 26, 4)
    w = group(f"Hand.{s}")
    oval(h, 0.055 * X, 0.049 * Y, 0.048 * Z, skin, w, 18, 12)
    ring(h - 0.017 * F, 0.058 * X, 0.058 * Z, 0.008, group(lower), brocade)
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

# The fosterer's fans are fitted to a sewing bobbin. Each of the fourteen
# separate pinions is split into two offset vanes and a tapered rachis.
opalescent = finish("Chrysalis pearl", (0.658, 0.552, 0.478), 0.241, 0.319)
ivory = finish("Cream vane", (0.451, 0.342, 0.267), 0.16, 0.447)
rose = finish("Rose vane", (0.286, 0.138, 0.111), 0.256, 0.42)
heart = finish("Heart of nacre", (0.856, 0.51, 0.178), 0.227, 0.283, 0.486)
for s, h in [(-1, rail), (1, bail)]:
    w = group(f"Fan.{s}")
    arc([h - 0.134 * Z, h + 0.093 * Z], 0.022, w, rind, 8, 12)
    for i in range(13):
        ring(
            h + Z * (0.012 * i - 0.079), 0.022 * X, 0.022 * Y, 0.0026, w, brocade, 15, 4
        )
    for i in [-0.093, 0.088]:
        ring(h + i * Z, 0.027 * X, 0.027 * Y, 0.007, w, gilt)
    pivot = h + 0.089 * Z
    oval(pivot, 0.064 * X, 0.026 * Y, 0.061 * Z, rind, w, 23, 12)
    for i in range(8):
        a = tau * i / 8
        d = X * sin(a) + Z * cos(a)
        oval(
            pivot + 0.028 * d + 0.022 * F,
            0.024 * d,
            0.011 * Y,
            0.011 * d.cross(Y),
            opalescent,
            w,
            10,
            6,
        )
    bead(pivot + 0.034 * F, 0.017, w, heart)
    for i in range(7):
        length = 0.394 - 0.021 * abs(3 - i) + 0.016 * sin(i)
        w = group(f"Quill.{s}.{i}")
        q = h + 0.037 * Z + F * (i - 3) * 0.006

        def spine(t):
            return q + length * t * Z + 0.042 * s * t**2 * X + Y * 0.029 * sin(pi * t)

        tube(spine, lambda t: 0.0067 * (1 - t**1.76), w, gilt, 14, 6)
        for k in sides:

            def vane(t, v):
                rip = 0.113 * sin(41 * t + i) + 0.072 * sin(127 * t + 2 * i)
                spread = (0.047 + 0.007 * k + 0.01 * cos(i)) * sin(t * pi) ** 0.661
                a = t * 0.819 + 0.159
                return (
                    spine(a)
                    + X * (v * k * spread * (1 + rip))
                    + Z * 0.054 * v * (1 - t)
                    - F * (0.006 * v**2 - 0.004 * sin(t * 27) * v)
                )

            grid(
                25,
                5,
                lambda t, v: (vane(t, v), w, (v, t)),
                ivory if (i + k) % 3 else opalescent,
            )
            spot = vane(0.771, 0.431)
            oval(spot, 0.006 * X, 0.002 * Y, 0.014 * Z, gilt, w, 8, 5)
            for j in range(9):
                t = (j + 0.5) / 10
                tube(
                    lambda v: vane(t, v) + F * 0.0018,
                    0.0014,
                    w,
                    rose if j < 3 else gilt if j == 6 else opalescent,
                    6,
                    4,
                )
    w = group(f"Ribbon.{s}")
    for j in range(3):

        def silk(t, v):
            return (
                h
                - 0.108 * Z
                + X * (s * 0.064 * sin(6 * t + j) + 0.017 * (v - 0.5))
                + Y * 0.041 * sin(7 * t + j)
                - Z * t * (0.217 + 0.041 * j)
            )

        grid(16, 3, lambda t, v: (silk(t, v), w, (v, t)), faded if j else brocade)
        for k in [0, 1]:
            tube(lambda t: silk(t, k), 0.0016, w, gilt, 18, 4)
        bead(silk(1, 0.5), 0.008, w, brass)
mesh.finish("Borrowed wings")
counts = dict(Idle=122, Move=42, Attack=88, Hit=26, Victory=112, Yield=86)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 88, b / 88, c / 88, d / 88)

    step = float(name == "Move")
    close = cue(0, 18, 23, 39)
    guard = cue(5, 22, 27, 44)
    bloom = cue(13, 31, 53, 76)
    slash = cue(26, 44, 45, 69)
    ripple = cue(37, 49, 51, 74)
    hit = beat("Hit", 0, 0.237, 0.28, 0.681)
    back = beat("Hit", 0.314, 0.583, 0.641, 0.938)
    praise = beat("Victory", 0.014, 0.474, 0.749, 0.979)
    shelter = beat("Victory", 0.17, 0.386, 0.469, 0.638)
    incline = beat("Victory", 0.504, 0.666, 0.733, 0.895)
    kneel = beat("Yield", 0.071, 0.863)
    bow = beat("Yield", 0.26, 0.937)
    breath = sin(p)
    glance = beat("Idle", 0.173, 0.313, 0.526, 0.741)
    offset = V(
        (
            0.012 * breath
            + 0.043 * step * sin(p)
            + 0.058 * close
            - 0.085 * slash
            - 0.102 * hit,
            -0.011 * breath
            + 0.112 * close
            - 0.174 * slash
            + 0.047 * hit
            - 0.024 * back
            - 0.07 * bow,
            -0.034
            - 0.015 * breath
            - 0.037 * step
            - 0.023 * step * cos(2 * p)
            - 0.089 * close
            - 0.081 * slash
            - 0.081 * hit
            - 0.046 * back
            - 0.237 * kneel,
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
        0.051 * breath
        + 0.137 * step * sin(p)
        + 0.472 * close
        - 0.543 * slash
        + 0.293 * hit
        - 0.217 * back
        - 0.117 * glance,
    ) @ Q(
        X,
        0.021 * breath
        + 0.061 * step
        + 0.069 * guard
        + 0.227 * slash
        - 0.229 * hit
        + 0.112 * back
        + 0.316 * kneel
        - 0.086 * praise,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.011
            + 0.136 * breath
            - 0.377 * close
            + 0.344 * slash
            + 0.138 * guard
            + 0.221 * glance
            + 0.237 * hit
            - 0.211 * incline,
        )
        @ Q(
            X,
            -0.003
            + 0.048 * cos(p * 2)
            + 0.079 * close
            - 0.133 * slash
            + 0.231 * ripple
            + 0.228 * back
            - 0.216 * praise
            + 0.33 * incline
            + 0.479 * bow,
        )
        @ Q(
            Y,
            0.033 * sin(p)
            + 0.091 * glance
            + 0.193 * guard
            - 0.145 * back
            + 0.17 * incline,
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Braid.{s}",
            Q(
                Y,
                s
                * (
                    0.027 * sin(2 * p + s)
                    + 0.121 * step
                    + 0.218 * guard
                    + 0.096 * hit
                    + 0.133 * bow
                ),
            )
            @ Q(
                X,
                -0.021
                + 0.043 * cos(p + s)
                - 0.133 * step
                - 0.166 * slash
                - 0.268 * bow,
            ),
        )
        key(
            f"Flap.{s}",
            Q(
                Y,
                -s
                * (
                    0.047
                    + 0.027 * sin(2 * p + s)
                    + 0.149 * step
                    + 0.138 * kneel
                    + 0.061 * hit
                    + 0.118 * slash
                ),
            )
            @ Q(X, 0.066 + 0.046 * cos(p + s) + 0.152 * step + 0.201 * slash),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.016 * breath
                    + 0.164 * close
                    - 0.218 * bloom
                    - 0.127 * ripple
                    - 0.105 * hit
                    - 0.085 * kneel
                    - 0.116 * shelter,
                    -0.06 * step * cos(p)
                    - 0.084 * guard
                    + 0.236 * slash
                    - 0.149 * bow
                    - 0.071 * praise,
                    0.013 * breath
                    + 0.041 * step
                    + 0.243 * guard
                    + 0.216 * slash
                    + 0.138 * hit
                    - 0.182 * kneel
                    + 0.294 * praise
                    + 0.14 * shelter,
                )
            )
            rotation = Q(
                Y, 0.067 * breath + 0.286 * guard - 0.179 * hit - 0.136 * kneel
            ) @ Q(
                X,
                0.047 * cos(p)
                + 0.121 * step
                - 0.221 * slash
                + 0.261 * praise
                + 0.173 * bow,
            )
        else:
            move = V(
                (
                    0.022 * breath
                    + 0.212 * close
                    - 0.323 * slash
                    - 0.173 * ripple
                    + 0.123 * hit
                    - 0.094 * kneel
                    + 0.109 * shelter,
                    -0.111 * step * cos(p)
                    - 0.011 * breath
                    + 0.21 * guard
                    - 0.493 * slash
                    - 0.089 * ripple
                    - 0.121 * praise
                    - 0.103 * bow,
                    0.023 * breath
                    + 0.074 * step
                    + 0.196 * guard
                    + 0.149 * bloom
                    - 0.096 * slash
                    - 0.143 * ripple
                    + 0.146 * hit
                    + 0.347 * praise
                    - 0.176 * kneel
                    + 0.143 * shelter,
                )
            )
            rotation = Q(Y, 0.076 * breath - 0.173 * praise + 0.148 * hit) @ Q(
                X, 0.041 * step - 0.108 * guard + 0.192 * slash + 0.16 * bow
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
        if s < 0:
            fan = Q(
                Y,
                -0.296
                + 0.182 * glance
                + 0.641 * close
                - 0.675 * bloom
                + 0.19 * hit
                - 0.547 * kneel
                + 0.257 * shelter,
            ) @ Q(X, 0.183 - 0.192 * guard - 0.296 * slash + 0.264 * back + 0.453 * bow)
        else:
            fan = (
                Q(
                    X,
                    0.297
                    + 0.161 * breath
                    - 0.431 * guard
                    + 1.107 * slash
                    + 0.571 * ripple
                    - 0.163 * step
                    + 0.503 * hit
                    + 0.667 * bow,
                )
                @ Q(Y, 0.206 + 0.43 * guard - 0.117 * slash + 0.074 * praise)
                @ Q(Z, 0.411 * slash)
            )
        key(f"Fan.{s}", fan)
        for i in range(7):
            openwork = cue(10 + i * 2, 26 + i * 1.3, 51 + i, 71 + i)
            angle = (
                0.102
                + 0.011 * breath
                + 0.024 * glance
                + 0.174 * openwork
                + 0.014 * step
                + 0.042 * hit
                + 0.181 * praise
                - 0.062 * bow
            )
            key(
                f"Quill.{s}.{i}",
                Q(Y, s * (i - 3) * angle)
                @ Q(X, 0.027 * sin(2 * p + i * 0.453) + 0.044 * ripple * (i - 3)),
            )
        key(
            f"Ribbon.{s}",
            fan.inverted()
            @ Q(X, 0.073 * sin(3 * p + s) + 0.316 * slash - 0.372 * back + 0.197 * step)
            @ Q(Y, s * (0.104 * breath + 0.176 * praise + 0.296 * bloom)),
        )


bake(rig, tuple(counts.values()), pose)
