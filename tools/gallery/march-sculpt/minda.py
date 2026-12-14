"""Minda Lap • Keeper’s widow. Blender 4.3 -- model.glb."""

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
    "Minda Lap", bpy.data.armatures.new("The Rime Lanterns")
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
rng = random.Random(116630)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.019, 1.921))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.127, 0, 1.05))
    knee = V((s * 0.159, -0.051, 0.578))
    ankle = V((s * 0.191, 0.021 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.229, 0, 1.624))
    elbow = V((s * 0.312, 0.006, 1.301))
    wrist = V((s * 0.387, -0.204 + 0.02 * s, 1.005 - 0.019 * s))
    if s < 0:
        wrist = V((-0.417, -0.278, 1.519))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.062 * Z, f"Hand.{s}")
joint("Veil", head - 0.112 * Z, head - 0.496 * Z, "Head")
for i in range(4):
    q = head + 0.096 * Z + 0.071 * Y + 0.278 * Y * i
    joint(f"Train.{i}", q, q + 0.278 * Y, "Head" if i == 0 else f"Train.{i-1}")
grip = {s: arms[s][2] - 0.061 * Z + 0.024 * F for s in sides}
joint("Lantern", grip[-1], grip[-1] + 0.47 * Z, "Hand.-1")
joint("Shoes", grip[1], grip[1] - 0.161 * Z, "Hand.1")
for s in sides:
    q = grip[1] + 0.079 * s * X - 0.197 * Z
    joint(f"Boot.{s}", q, q - 0.229 * Z, "Shoes")
joint("Light", grip[-1] + 0.401 * Z, grip[-1] + 0.401 * Z + 0.219 * F, "Lantern")

mesh.sculpt()
panel = mesh.front = paint(
    "Widow’s weeds",
    Path(__file__).resolve().parents[3] / "site/factions/rime_watch/minda_lap.png",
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
eye = finish("Wintry eyes", (0.097, 0.139, 0.146), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.021, 0.023, 0.033))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.284, 0.207, 0.118), 0.74, 0.333)
copper = finish("Wire", (0.197, 0.146, 0.097), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


def uv(x, y):
    return (x / 420, 1 - y / 630)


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


skin = finish("Salt skin", (0.379, 0.263, 0.212))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.183, 0.169, 0.151))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.238, 0.259, 0.263), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000524


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 78, -98, 112),
    (-207, 108, -67, 149),
    (-173, 134, -39, 175),
    (-121, 149, -18, 195),
    (-79, 171, -3, 213),
    (-41, 173, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the widow’s pointed chin and weary eyes.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 25 * g(x - 132, z + 129, 39, 46)
    f += 28 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 46 * g(x, z + 38, 24, 52)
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
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Minda. Fine pores and liver spots wrap
# around the face, with a narrow warm ridge along the bridge and hooded orbit.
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


tone = np.random.default_rng(439).normal(0.931, 0.058, (D, W))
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
pix[:, :, :3] = tone[:, :, None] * [0.646, 0.559, 0.51]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Keeper’s blood", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Minda • weathered cheeks", width=W, height=D)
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


grid(114, 128, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-11 + 29 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.493 + s * 0.011, 0.504)
    for r, d, m in [(0.0083, 0.0017, eye), (0.0047, 0.0028, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00136, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0026 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.0015 if k else 0.0007, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 27 + 27 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([wood, hair, whisker]),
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
    oval(facepos(s * 28, -104, 1), 0.006 * X, 0.002 * F, 0.0026 * Z, fold, H)

    # One folded pinna per side, carved from rim to concha.
    def pinna(t, v):
        a = tau * v
        r = t * (1 + 0.091 * cos(3 * a))
        return pt(
            s * (178 + 33 * r * sin(a) + 13 * r * cos(a)),
            4 - 18 * r + 21 * r * sin(a) + 7 * sin(11 * t),
            -51 + 57 * r * cos(a),
        )

    grid(19, 33, lambda t, v: (pinna(t, v), H, (t, v)), skin)
    tube(lambda v: pinna(0.95, v), 0.0024, H, skin, 43, 6)
    tube(lambda v: pinna(0.6, v * 0.779) + 0.001 * F, 0.0016, H, blush, 23, 5)
    oval(pinna(0.22, 0.572), 0.004 * X, 0.002 * Y, 0.007 * Z, fold, H)


def mouth(u, v, k):
    x = 145 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
        + ((6 if k else -8) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.8 + 4.6 * sin(pi * v) - 7.6 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.158, 0.047, 0.027), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.5 * (1 - Vlip**1.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.554, 0.413, 0.357]) + grad * np.array(
    [-0.037, -0.097, -0.069]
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
tar = finish("Black pitch", (0.013, 0.014, 0.016), 0.189, 0.614)
velvet = finish("Mourning crêpe", (0.013, 0.015, 0.022), rough=0.91)
weft = finish("Silk warp", (0.036, 0.041, 0.056), rough=0.661)
frost = finish("Ice pearl", (0.351, 0.551, 0.667), 0.346, 0.216, 0.132)
silver = finish("Pewter", (0.258, 0.292, 0.319), 0.734, 0.337)
thread = finish("Green silver", (0.109, 0.141, 0.161), 0.616, 0.386)
oil = finish("Whale oil", (0.971, 0.419, 0.095), 0.069, 0.227, 2.627)
blue = finish("Winter shelf", (0.067, 0.34, 0.516), 0.284, 0.26, 0.669)
for mat, col in (
    (blue, (0.067, 0.34, 0.516)),
    (oil, (0.971, 0.419, 0.095)),
    (frost, (0.351, 0.551, 0.667)),
):
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *col,
        1,
    )


def ice(c, r, w):
    oval(c, r * X, r * Y, r * 1.169 * Z, frost, w, 8, 6)
    bead(c + r * (0.718 * F + 0.41 * Z - 0.483 * X), r * 0.259, w, pearl)


for s in sides:
    eye0 = facepos(s * 103, -21, 2.41)
    tube(
        lambda t: facepos(s * (64 + 72 * t), -27 - 9 * sin(t * pi), 1.1),
        lambda t: 0.00076 * sin(pi * t),
        H,
        blush,
        19,
        4,
    )
    tube(
        lambda t: facepos(s * (84 + 62 * t), -26 - 15 * sin(t * pi), 0.74),
        lambda t: 0.00034 * sin(pi * t),
        H,
        fold,
        21,
        4,
    )
    for j in range(12):
        p = aperture(0.169 + 0.059 * j, 1)
        arc(
            [p, p + 0.003 * F + 0.003 * Z, p + 0.006 * F + 0.005 * Z + 0.003 * s * X],
            lambda t: 0.00096 * (1 - t),
            H,
            sable,
            5,
            4,
        )
    arc([pt(s * 184, -28, -106), pt(s * 184, -28, -106) - 0.048 * Z], 0.0016, H, silver)
    ice(pt(s * 184, -28, -106) - 0.047 * Z, 0.0093, H)


# A double-lined mourning cowl keeps its pearlwork tied to each ridge.
def mantilla(t, v, r=0):
    a = pi * (2 * v - 1)
    x, y, z, q = profile(
        [
            (0.002, 0.002, 0.178, 0.021),
            (0.092, 0.121, 0.149, 0.011),
            (0.133, 0.157, 0.062, -0.004),
            (0.139, 0.155, -0.083, -0.01),
            (0.18, 0.184, -0.204, 0.009),
            (0.312, 0.271, -0.293, 0.028),
            (0.351, 0.297, -0.372, 0.034),
            (0.324, 0.291, -0.541, 0.076),
            (0.365, 0.308, -0.692, 0.116),
        ],
        t,
    )
    opening = 0.906 * ease((t - 0.184) / 0.163) - 0.481 * ease((t - 0.422) / 0.207)
    a = a * (1 - opening / pi)
    k = (
        0.008 * sin(31 * a + t * 4)
        + 0.008 * cos(21 * a - 3 * t)
        + 0.006 * sin(47 * a - 11 * t)
    )
    dr = k * min(1, t * 3) + r
    return head + V(
        (
            (x + dr) * sin(a),
            q + (y + dr) * cos(a),
            z
            + 0.139 * ease((t - 0.623) / 0.369) * (1 - cos(a))
            + 0.011 * t * sin(13 * a),
        )
    )


def silk(t):
    return mix("Head", "Veil", ease((t - 0.326) / 0.379))


grid(
    56,
    102,
    lambda t, v: (mantilla(t, v), silk(t), uv(122 + 32 * v, 71 + 152 * t)),
    panel,
)
for s in sides:
    v = 0.5 + 0.5 * s
    for i in range(3):
        tube(
            lambda t: mantilla(t, v - 0.006 * i * s, 0.005),
            0.0029,
            silk,
            silver if i == 1 else velvet,
            47,
            5,
        )
    for j in range(16):
        t = 0.144 + 0.049 * j
        ice(mantilla(t, v - 0.004 * s, 0.009), 0.006 + 0.002 * sin(j), silk(t))
for i in range(22):
    v = (i + 0.5) / 22
    tube(lambda t: mantilla(t, v, 0.002), 0.0015, silk, weft, 44, 5)
    for j in range(6):
        t = 0.28 + 0.128 * j + 0.032 * (i % 2)
        ice(mantilla(t, v, 0.004), 0.0046 + 0.002 * rand(0, 1), silk(t))
    p = mantilla(1, v)
    q = p - (0.019 + 0.037 * sin(i * 1.217) ** 2) * Z
    arc([p, q], 0.0016, silk(1), silver, 3)
    ice(q, 0.007, silk(1))


# The wind catches the free selvedges and fans them out behind her.
def train(u, v):
    d = u * 1.117
    return head + V(
        (
            0.37 * d + (0.109 + 0.421 * u) * (v - 0.5),
            0.071 + d,
            0.096
            - 0.183 * u
            - 0.321 * v
            + 0.031 * sin(16 * u + 5 * v)
            + 0.018 * sin(47 * v),
        )
    )


def wind(u):
    i = max(0, min(2, int(4 * u - 0.24)))
    return mix(f"Train.{i}", f"Train.{i+1}", ease(4 * u - i - 0.24))


for j in range(6):

    def strand(t, v):
        return (
            train(
                t * (0.69 + 0.226 * abs(sin(3.749 * j)) + 0.05 * sin(v * 7)),
                (j + 0.86 * v) / 6,
            )
            + 0.071 * t * sin(9 * t + j) * Z
        )

    grid(
        37,
        7,
        lambda t, v: (strand(t, v), wind(t), uv(227 + 31 * v, 81 + 21 * t)),
        panel,
    )
    tube(lambda t: strand(t, 0), lambda t: 0.0026 * (1 - t * t), wind, thread, 31, 5)
    for i in range(10):
        t = 0.094 * i + 0.037
        ice(strand(t, 0), 0.0049 * (1 - 0.436 * t), wind(t))
# Pewter flyaways escape over the temples and cast fine shadows below the eyes.
for s in sides:
    for j in range(37):
        k = rand(0, 1)
        p = facepos(s * (4 + 62 * k), 128 + 29 * k, 4)
        q = pt(s * (147 + 34 * k), -186 + 53 * k, 56 - 82 * k)
        end = pt(s * (196 + rand(-19, 27)), -136 + 34 * k, -rand(219, 459))
        u = [
            p,
            p.lerp(q, 0.397) + 0.028 * F + 0.013 * Z,
            q,
            q.lerp(end, 0.39) + (0.016 + 0.012 * k) * F + 0.007 * s * X,
            end,
        ]

        def stray(t):
            return path(u, t) + t * 0.005 * (
                sin(22 * t + 32 * k) * X + cos(18 * t + 23 * k) * F
            )

        tube(
            stray,
            lambda t: rand(0.0021, 0.0037) * (1.02 - t),
            H,
            rng.choice([hair, sable, whisker, weft]),
            22,
            5,
        )
    for j in range(3):
        tube(
            lambda t: facepos(s * (109 + 41 * t), -9 + j * 4 + (j - 2) * 13 * t, 1.24),
            lambda t: 0.00041 * sin(pi * t),
            H,
            blush,
            14,
            4,
        )
    for j in range(2):
        tube(
            lambda t: facepos(
                s * (34 + 42 * t + j * 7 + 13 * sin(pi * t)), -101 - 79 * t, 1.16
            ),
            lambda t: 0.00056 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.243, 0.204, 0.904),
            (0.217, 0.181, 1.087),
            (0.197, 0.147, 1.279),
            (0.196, 0.174, 1.411),
            (0.223, 0.197, 1.519),
            (0.217, 0.141, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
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
        uv(245 + 17 * sin(tau * v), 317 - 129 * u),
    ),
    panel,
)
for j in range(7):
    t = 0.176 + j * 0.091
    oval(jerkin(t, 0.025, 0.005), 0.011 * X, 0.005 * Y, 0.011 * Z, brass, jw(t), 11, 6)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(235 + 26 * t, 383 + 14 * v)),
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


iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)


# Layered marine wool, waist pouch, scrimshaw bell, hip flask.
def skirt(t, v, r=0):
    a = v * tau
    folds = 0.032 * sin(19 * a - 4 * t + 0.281 * sin(33 * a)) + 0.021 * cos(10 * a + t)
    q = 0.213 + 0.218 * t + folds * (0.248 + 0.75 * t) + r
    return V(
        (
            q * sin(a),
            -(q + 0.017) * cos(a) + 0.073 * t,
            1.242 - 0.943 * t + 0.016 * t**3 * cos(a) + 0.017 * sin(31 * a),
        )
    )


def skirtW(t, v):
    s = -1 if v > 0.5 else 1
    return mix("Root", f"Apron.{s}", ease(t * 2.31) * ease(abs(sin(tau * v)) * 4))


for j in range(3):
    end = 1 - 0.176 * j

    def layer(t, v):
        u = t * (end + 0.022 * sin(16 * v + j) - 0.019 * cos(57 * v))
        a = v * (1 - 0.041 * t * j) + 0.02 * t * j
        return skirt(u, a, j * 0.023)

    grid(
        51,
        87,
        lambda t, v: (
            layer(t, v),
            skirtW(t, v),
            uv(173 + 26 * sin(tau * v), 337 + 182 * t * end),
        ),
        panel,
    )
    tube(lambda v: layer(1, v), 0.005, lambda v: skirtW(1, v), weft, 117, 6)
    for i in range(43):
        v = rand(0.014, 0.986)
        p = layer(1, v)
        arc(
            [p, p - 0.019 * Z, p - 0.041 * Z + rand(-0.011, 0.014) * X],
            lambda t: 0.0044 * (1 - t),
            skirtW(1, v),
            leather,
        )
leather_band(lambda t, d: jerkin(0.311 + d, tau * t, 0.034), lambda t: waist, 0.068)
buckle(jerkin(0.311, -0.16, 0.054), 0.091, waist, 0.037)
for s in sides:

    def ivory(t):
        return chest + V(
            (
                s * (0.091 + 0.306 * t),
                -0.23 + 0.056 * t,
                0.453 - 0.284 * t + 0.081 * sin(t * pi),
            )
        )

    tube(ivory, lambda t: 0.067 * (1.022 - t) ** 0.729, torso, linen, 28, 16)
    for t in [0.083, 0.213, 0.47]:
        radius = 0.069 * (1 - t) ** 0.731
        ring(
            ivory(t),
            radius * Y,
            radius * ((ivory(t + 0.01) - ivory(t)).normalized().cross(Y)),
            0.007,
            torso,
            brass,
        )
    for i in range(13):
        t = i / 13
        p = ivory(t) - 0.057 * (1 - t) * Z
        q = p - (0.027 + 0.149 * rand(0.271, 1)) * Z
        arc([p, q], lambda u: 0.007 * (1 - u), torso, silver, 5, 5)
        ice(p.lerp(q, 0.661), 0.0066, torso)
    for i in range(3):
        c = jerkin(0.56 + i * 0.061, s * 0.261, 0.036)
        arc(
            [c, c + 0.119 * s * X - 0.124 * Z, c + 0.166 * s * X - 0.093 * Z],
            0.003,
            torso,
            brass,
            13,
            4,
        )
p = chest + 0.296 * F + 0.441 * Z
for i in range(3):
    ring(
        p + i * 0.006 * F,
        (0.059 - 0.013 * i) * X,
        (0.059 - 0.013 * i) * Z,
        0.005,
        torso,
        brass if i != 1 else silver,
    )
oval(p, 0.03 * X, 0.022 * F, 0.03 * Z, eye, torso)
for i in range(9):
    ice(p + 0.049 * (X * sin(i * tau / 9) + Z * cos(i * tau / 9)), 0.006, torso)
for i in range(3):
    p = jerkin(0.29, 0.46 + i * 0.164, 0.079)
    q = p + 0.059 * F + 0.039 * X - (0.124 + 0.053 * i) * Z
    arc([p, p + 0.044 * X + 0.038 * F, q], 0.008, waist, leather)
    if i == 1:
        oval(q, 0.069 * X, 0.061 * F, 0.069 * Z, eye, waist)
        for j in range(7):
            ring(
                q,
                0.068 * Z,
                0.063 * (X * cos(j * pi / 7) + F * sin(j * pi / 7)),
                0.003,
                waist,
                brass,
                19,
                5,
            )
    else:
        arc([q, q - 0.089 * Z], lambda t: 0.011 + 0.031 * t * t, waist, brass)
        ring(q - 0.089 * Z, 0.039 * X, 0.039 * Y, 0.006, waist, brass)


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

    limit = 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
    )
    if limit < 1:
        grid(
            16,
            29,
            lambda u, v: (
                point(limit + u * (1 - limit), v),
                weights(limit + u * (1 - limit)),
                (u, v),
            ),
            skin,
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
        [0.117, 0.113, 0.113, 0.102, 0.094, 0.095, 0.079, 0.072, 0.061],
        lambda u, v: uv(231 + 16 * sin(tau * v), 357 + 105 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 584 - 36 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (135, 561))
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
        [0.079, 0.092, 0.084, 0.069, 0.074, 0.066, 0.061, 0.051, 0.036],
        lambda u, v: uv(
            111 + 11 * sin(tau * v),
            186 + 117 * u,
        ),
    )
    textile(a, 0.091 * X, 0.109 * Y, 0.107 * Z, group(upper), (105, 161))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(123, 191 if i < 0.55 else 269, 14, 17),
        )

    for i in range(13):
        t = 0.531 + 0.033 * i
        tube(
            lambda v: sleeve(t + 0.036 * v, v),
            0.006,
            sw(t),
            leather if i % 3 else iron,
            32,
            7,
        )
        for v in [0.311, 0.369]:
            bead(sleeve(t + 0.036 * v, v), 0.0057, sw(t), brass)
    for t in [0.147, 0.372, 0.96]:
        for j in [0, 1]:
            tube(
                lambda v: sleeve(t + 0.018 * j, v),
                0.008,
                sw(t),
                iron if j == 0 else brass,
                33,
            )
        buckle(sleeve(t, 0.43) + 0.012 * F, 0.187 * s, sw(t), 0.019)
    for i in range(12):
        t = 0.57 + i * 0.031
        tube(
            lambda v: leg(t - 0.031 * v, v),
            0.006,
            lw(t),
            leather if i % 3 else iron,
            32,
        )
    buckle(leg(0.847, 0.5) + 0.019 * F, 0, lw(0.847), 0.042)
    for i in range(4):
        bead(leg(0.689 + 0.039 * i, 0.492), 0.006, lw(0.813), brass)
# Four fingers close around the grip or the carrying loop.
for s in sides:
    c = grip[s]
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.042 * X, 0.049 * Y, 0.045 * Z, skin, w, 17, 11)
    oval(h - 0.033 * Z, 0.043 * X, 0.051 * Y, 0.067 * Z, skin, w, 15, 13)
    for i in range(4):
        p = c + (0.038 - 0.022 * i) * Z
        seq = [
            p - 0.031 * F + 0.024 * s * X,
            p + 0.021 * F + 0.039 * s * X,
            p + 0.043 * F + 0.021 * s * X,
            p + 0.038 * F - 0.021 * s * X,
            p + 0.017 * F - 0.026 * s * X,
        ]
        arc(seq, lambda t: 0.0137 - 0.004 * t, w, skin, 15, 8)
        for q in seq[1:-1]:
            oval(q, 0.011 * X, 0.011 * Y, 0.0123 * Z, skin, w, 9, 5)
        oval(seq[-1] - 0.01 * s * X, 0.004 * X, 0.009 * Y, 0.008 * Z, blush, w)
    arc(
        [
            h,
            h - 0.041 * s * X + 0.012 * F,
            c - 0.042 * s * X + 0.026 * F + 0.039 * Z,
            c - 0.023 * s * X + 0.043 * F + 0.021 * Z,
        ],
        lambda t: 0.021 - 0.008 * t,
        group(f"Thumb.{s}"),
        skin,
        13,
        8,
    )
# Oil lantern. Barrel ribs pass behind the two-level flue and fasten to its feet.
w = group("Lantern")
c = grip[-1]
arc([c - 1.247 * Z, c + 0.351 * Z], 0.026, w, wood, 11, 13)
for j in range(14):
    p = c + (0.284 - j * 0.112) * Z
    for d in [-0.009, 0.009]:
        ring(p + d * Z, 0.028 * X, 0.028 * Y, 0.005, w, brass, 13, 6)
    if j % 3 == 0:
        tube(
            lambda t: p + 0.031 * (X * cos(7 * t) + Y * sin(7 * t)) + 0.109 * t * Z,
            0.003,
            w,
            silver,
            17,
            5,
        )
arc([c - 1.181 * Z, c - 1.236 * Z], 0.034, w, brass, 4)
p = c + 0.391 * Z
oval(p, 0.119 * X, 0.119 * Y, 0.149 * Z, oil, w, 24, 18)
for s in sides:
    arc(
        [p + 0.112 * s * Z, p + 0.224 * s * Z],
        lambda t: 0.124 - 0.072 * t,
        w,
        brass,
        13,
        17,
    )
    for j in range(6):
        r = 0.137 - 0.013 * j
        ring(
            p + (0.111 + 0.018 * j) * s * Z,
            r * X,
            r * F,
            0.009,
            w,
            copper if j % 2 else silver,
            21,
        )
    for j in range(17):
        q = p + 0.121 * (X * cos(tau * j / 17) + Y * sin(tau * j / 17)) + 0.122 * s * Z
        ice(q, 0.009, w)
        if s < 0:
            arc(
                [q, q - 0.071 * Z - 0.034 * sin(11 * j) * Z],
                lambda t: 0.011 * (1 - t),
                w,
                frost,
                6,
                4,
            )
for j in range(9):
    v = cos(tau * j / 9) * X + sin(tau * j / 9) * Y
    arc(
        [
            p + v * 0.096 - 0.162 * Z,
            p + v * 0.131 - 0.073 * Z,
            p + v * 0.139 + 0.071 * Z,
            p + v * 0.087 + 0.171 * Z,
        ],
        0.007,
        w,
        brass,
        12,
        6,
    )
for j in [-1, 0, 1]:
    ring(p + 0.054 * j * Z, 0.13 * X, 0.13 * F, 0.004, w, copper)
ring(p + 0.211 * Z, 0.073 * X, 0.053 * Z, 0.011, w, iron, 24)
# The tower keeps walking. The two worn-down boots lift out of phase.
w = group("Shoes")
for s in sides:
    c = grip[1]
    q = c + 0.079 * s * X - 0.197 * Z
    for side in sides:
        arc(
            [c, c + 0.023 * s * X - 0.063 * Z, q + 0.041 * side * Y],
            0.006,
            w,
            leather,
            6,
            5,
        )
    w1 = group(f"Boot.{s}")
    arc([q, q - 0.192 * Z], lambda t: 0.069 - 0.027 * t, w1, leather, 11, 13)
    for t in [0, 0.083, 0.71, 0.84]:
        r = 0.071 - 0.026 * t
        ring(
            q - 0.192 * t * Z, r * X, r * F, 0.006, w1, wood if t == 0 else brass, 17, 5
        )
    for i in range(6):
        c = q - 0.024 * (1 + i) * Z + (0.073 - 0.004 * i) * F
        for k in [-1, 1]:
            arc(
                [c + 0.021 * k * X, c - 0.021 * k * X - 0.017 * Z],
                0.0027,
                w1,
                thread,
                4,
                5,
            )
    c = q + 0.041 * F - 0.196 * Z
    textile(c, 0.067 * X, 0.109 * Y, 0.068 * Z, w1, (310, 432))
    oval(c - 0.051 * Z, 0.068 * X, 0.117 * Y, 0.019 * Z, tar, w1, 19, 8)
    ring(c - 0.046 * Z, 0.068 * X, 0.117 * F, 0.0046, w1, thread, 24, 6)
# A wick mark unspools along the staff light during the late part of the sweep.
w = group("Light")
p = grip[-1] + 0.401 * Z
for j in range(4):
    u = X * cos(j * pi * 0.5) + Z * sin(j * pi * 0.5)
    v = u.cross(F)
    tube(
        lambda t: p
        + 1.177 * t * F
        + 0.091 * sin(pi * t) * (u * cos(11 * t) + v * sin(11 * t)),
        lambda t: 0.013 * (1.04 - t),
        w,
        oil if j % 2 else frost,
        39,
        6,
    )
for j in range(9):
    r = 0.129 - 0.012 * j
    c = p + (0.16 + 0.121 * j) * F
    tube(
        lambda t: c + r * (X * cos(4 * t + j) + Z * sin(4 * t + j)),
        0.0041,
        w,
        blue,
        21,
        5,
    )

mesh.finish("One light inland")
counts = dict(Idle=132, Move=54, Attack=97, Hit=28, Victory=114, Yield=91)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 31, 49)
    sweep = cue(11, 25, 40, 67)
    vent = cue(29, 49, 49.01, 75)
    recover = cue(53, 65, 75, 97)
    hit = beat("Hit", 0, 0.243, 0.328, 0.761)
    back = beat("Hit", 0.287, 0.517, 0.651, 1)
    trace = beat("Victory", 0.021, 0.324, 0.613, 0.961)
    listen = beat("Victory", 0.284, 0.546, 0.678, 0.902)
    kneel = beat("Yield", 0.019, 0.799)
    bow = beat("Yield", 0.23, 0.957)
    breath = sin(p)
    offset = V(
        (
            0.017 * breath
            + 0.041 * step * cos(p)
            - 0.055 * inhale
            + 0.037 * vent
            + 0.041 * hit,
            -0.008 * breath
            + 0.089 * inhale
            - 0.171 * vent
            + 0.154 * recover
            + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.093 * vent
            - 0.054 * back
            - 0.057 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.206 * step * cos(phase) * F + 0.12 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        -0.03
        + 0.049 * breath
        + 0.091 * step * cos(p)
        - 0.316 * inhale
        + 0.257 * vent
        - 0.169 * hit
        + 0.207 * trace,
    ) @ Q(
        X,
        0.013
        + 0.027 * cos(p)
        + 0.084 * step
        - 0.153 * inhale
        + 0.146 * vent
        - 0.201 * hit
        + 0.159 * back
        + 0.339 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.091
            + 0.109 * breath
            + 0.411 * inhale
            - 0.219 * vent
            + 0.143 * hit
            + 0.191 * trace,
        )
        @ Q(X, -0.097 + 0.051 * cos(p) - 0.069 * inhale - 0.164 * trace + 0.311 * bow),
    )
    key(
        "Veil",
        Q(
            X,
            0.13
            + 0.076 * sin(p + 0.628)
            + 0.219 * step
            + 0.067 * inhale
            - 0.139 * vent
            + 0.072 * hit
            - 0.086 * trace
            - 0.381 * bow,
        ),
    )
    for i in range(4):
        key(
            f"Train.{i}",
            Q(
                X,
                0.076 * sin(2 * p - 0.917 * i)
                + 0.084 * step * cos(2 * p - i * 0.77)
                + 0.078 * inhale
                - 0.116 * vent
                + 0.093 * hit
                - 0.137 * trace
                + 0.067 * bow,
            )
            @ Q(
                Z,
                -0.104 * sin(p - i * 0.71)
                + 0.052 * step
                + 0.091 * inhale
                + 0.124 * vent
                - 0.061 * hit
                - 0.096 * trace,
            ),
        )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.287 * step * max(0, cos(p) * s)
                - 0.133 * vent
                - 0.093 * hit
                - 0.071 * trace
                - 0.162 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Boot.{s}",
            Q(
                X,
                0.081 * sin(p + 0.771 * s)
                + 0.216 * step * cos(p + 0.793 * s)
                + 0.136 * inhale
                - 0.261 * vent
                + 0.227 * hit
                - 0.113 * trace
                - 0.154 * bow,
            ),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.016 * breath
                + 0.019 * step * cos(p)
                + 0.043 * inhale
                - 0.037 * vent
                + 0.053 * hit
                - 0.087 * listen
                + 0.015 * kneel,
            ),
        )
    key(
        "Lantern",
        Q(
            X,
            0.021 * sin(p)
            - 0.024 * step * cos(p)
            + 0.087 * inhale
            - 0.021 * vent
            - 0.113 * hit
            + 0.076 * trace,
        ),
    )
    key(
        "Shoes",
        Q(
            X,
            0.054 * sin(p)
            - 0.126 * step * cos(p)
            - 0.076 * inhale
            + 0.113 * vent
            + 0.117 * hit
            - 0.139 * trace,
        ),
    )
    key("Light")
    ray = rig.pose.bones["Light"]
    ray.scale = V((1, 1, 1)) * (0.0001 + cue(37, 49, 49.01, 67))
    ray.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.14
                + 0.031 * breath
                - 0.052 * step
                - 0.117 * inhale
                + 0.083 * vent
                + 0.076 * hit
                - 0.016 * trace,
            ) @ Q(
                X,
                0.027
                + 0.037 * breath
                + 0.091 * step * cos(p)
                - 0.273 * inhale
                + 0.106 * vent
                - 0.064 * hit
                + 0.167 * trace
                - 0.044 * kneel,
            )
            target = h + V(
                (
                    -0.036 * breath
                    - 0.041 * step
                    - 0.12 * inhale
                    + 0.151 * vent
                    + 0.074 * hit
                    - 0.036 * trace,
                    -0.024 * breath
                    - 0.071 * step * cos(p)
                    + 0.113 * inhale
                    - 0.566 * vent
                    + 0.017 * hit
                    - 0.124 * trace
                    - 0.121 * bow,
                    0.021 * cos(p)
                    + 0.023 * step
                    + 0.359 * inhale
                    + 0.077 * vent
                    + 0.156 * hit
                    + 0.263 * trace
                    - 0.037 * kneel,
                )
            )
        else:
            hand = Q(
                X,
                0.027
                + 0.037 * breath
                - 0.116 * step * cos(p)
                - 0.157 * inhale
                + 0.144 * vent
                + 0.077 * hit
                + 0.076 * listen
                - 0.034 * kneel,
            )
            target = h + V(
                (
                    0.029 * breath
                    + 0.063 * step
                    + 0.196 * inhale
                    + 0.146 * vent
                    - 0.067 * hit
                    - 0.088 * trace,
                    -0.034 * breath
                    + 0.127 * step * cos(p)
                    - 0.183 * inhale
                    + 0.189 * vent
                    + 0.079 * hit
                    - 0.241 * trace
                    - 0.122 * bow,
                    0.046
                    + 0.017 * breath
                    + 0.089 * step
                    + 0.224 * inhale
                    + 0.173 * vent
                    + 0.081 * hit
                    + 0.312 * trace
                    + 0.051 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.486 * s * X + 0.763 * Y - 0.542 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
