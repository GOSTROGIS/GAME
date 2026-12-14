"""Ewan Prell • Collector of pennies. Blender 4.3 -- model.glb."""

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
    "Ewan Prell", bpy.data.armatures.new("The Penny Mourners")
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
rng = random.Random(142381)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.017, 1.916))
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
    shoulder = V((s * 0.227, 0, 1.638))
    elbow = V((s * 0.348, -0.011, 1.324))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.445, -0.463, 1.256)) if s < 0 else V((0.369, -0.309, 1.701))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.071 * Z, f"Hand.{s}")
    joint(
        f"Mantle.{s}",
        chest + 0.196 * Y + 0.211 * s * X,
        chest + 0.428 * Y + 0.407 * s * X - 0.871 * Z,
        "Chest",
    )
grip = arms[-1][2] - 0.034 * Z + 0.051 * F
joint("Frame", grip, grip - 0.742 * Z, "Hand.-1")
coin = arms[1][2] + 0.149 * Z + 0.041 * F - 0.037 * X
joint("Penny", coin, coin + 0.048 * X, "Hand.1")
joint("Plume", head - 0.123 * X + 0.157 * Z, head - 0.261 * X + 0.265 * Z, "Head")
for i in range(7):
    p = grip - (0.227 + 0.064 * i) * Z
    joint(f"Count.{i}", p, p + 0.039 * X, "Frame")
purse = V((0.226, -0.207, 1.177))
joint("Purse", purse, purse - 0.251 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Market brocade",
    Path(__file__).resolve().parents[3] / "site/factions/penny_mourners/ewan_prell.png",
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
eye = finish("Unlit eye", (0.049, 0.098, 0.142), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.219, 0.157, 0.109))
leather = finish("Saddle hide", (0.041, 0.027, 0.019))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.257, 0.154, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


# Small UV islands use the portrait as a fabric atlas. Downsample once in
# Blender to keep the delivered texture in proportion to its screen coverage.
woven = next(node.image for node in panel.node_tree.nodes if node.type == "TEX_IMAGE")
woven.scale(672, 1008)
woven.pack()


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


skin = finish("Salt skin", (0.254, 0.138, 0.091))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.176, 0.121, 0.077))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000525


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 98, -111, 112),
    (-207, 118, -78, 149),
    (-173, 134, -49, 175),
    (-121, 144, -23, 195),
    (-79, 166, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the mourner’s uplifted gaze and narrow jaw.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 3 * g(x - 128, z + 133, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 48 * g(x, z + 38, 23, 52)
        + 32 * g(x, z + 82, 31, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 3 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.18 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 0.7 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.04 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.22 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 7 * g(x - 37, z + 80, 31, 21) + 5 * g(x, z + 85, 47, 39)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ewan. Fine pores and liver spots wrap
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


tone = np.random.default_rng(8811).normal(0.907, 0.061, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.313 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(156):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.012 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.584, 0.423, 0.364]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ewan • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Shop lamp", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Coal", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-13 + 31 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.52 - s * 0.012, 0.551)
    for r, d, m in [
        (0.0082, 0.00196, eye),
        (0.0037, 0.0028, sable),
    ]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00152, H, pearl)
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
    for i in range(33):
        x = 16 + i * 3.51
        z = 53 - 29 * i / 24 + 7 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.00178 * (1.021 - t),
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
    for i in [0]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.0006 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 31, -102, 3), 0.005 * X, 0.002 * F, 0.0022 * Z, umber, H)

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
    x = 128 * (u - 0.5)
    z = (
        -168
        - (4 + 7 * (2 * u - 1)) * abs(2 * u - 1) ** 2
        + ((7 if k else -9) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((24 if k else -27) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (10.2 + 4.6 * sin(pi * v) - 10.5 * v**3))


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
rgba[:, :, :3] = np.array([0.502, 0.353, 0.32]) + grad * np.array(
    [-0.051, -0.093, -0.059]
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
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
velvet = finish("Rook velvet", (0.011, 0.008, 0.014), rough=0.964)
teal = finish("Mallard lining", (0.014, 0.076, 0.083), rough=0.754)
ribbon = finish("Worn penny", (0.282, 0.082, 0.032), 0.691, 0.386)
tar = finish("Soft kid", (0.021, 0.013, 0.009), rough=0.731)
ivory = finish("Cambric", (0.621, 0.514, 0.423), rough=0.879)
kid = finish("Mourning glove", (0.558, 0.493, 0.461), rough=0.559)
white = finish("Pale flax", (0.468, 0.349, 0.241))
silver = finish("Winter wheat", (0.603, 0.493, 0.387))


def penny(c, w, r):
    oval(c, r * X, 0.003 * Y, r * Z, ribbon, w, 21, 9)
    ring(c + 0.002 * F, 0.907 * r * X, 0.907 * r * Z, 0.0017, w, brass, 17, 5)
    oval(c + 0.004 * F, 0.316 * r * X, 0.002 * F, 0.449 * r * Z, copper, w, 9, 6)


for s in sides:
    for i in range(57):
        a = (0.007 + i * 0.055) * s

        def curl(t):
            b = a + 0.082 * sin(4 * t)
            z = (
                0.172
                - (0.117 + 0.119 * ease((abs(a) - 0.312) / 1.148) + 0.007 * cos(i * 2))
                * t
            )
            d = 0.031 * sin(pi * t) + 0.004 * sin(t * 11 + i)
            return head + V(((0.087 + d) * sin(b), -(0.111 + d) * cos(b), z))

        tube(
            curl,
            lambda t: 0.012 * (1 - 0.86 * t**4),
            H,
            rng.choice([white, silver, white]),
            16,
            6,
        )
        for j in range(2):
            tube(
                lambda t: curl(t)
                + 0.011 * (sin(a + 0.147 * j) * X + cos(a + 0.142 * j) * F),
                lambda t: 0.0017 * (1 - t * t),
                H,
                rng.choice([white, silver, linen]),
                14,
                4,
            )
# A single track of coal-coloured tears.
tube(
    lambda t: facepos(-75 - 8 * sin(9 * t), -17 - 95 * t, 3),
    lambda t: 0.0016 + 0.0007 * cos(t * 11),
    H,
    tear,
    27,
    6,
)
p = facepos(-78, -111, 4)
oval(p, 0.003 * X, 0.003 * Y, 0.005 * Z, tear, H, 11, 7)
bead(p + 0.003 * F, 0.00097, H, pearl)
a = Q(Y, -0.331)
c = head + 0.113 * Z
oval(c, a @ (0.212 * X), 0.194 * Y, a @ (0.067 * Z), velvet, H, 38, 19)
for j in range(26):
    p = a @ (cos(tau * j / 26) * X + sin(tau * j / 26) * Y)
    arc(
        [
            c + 0.113 * p - 0.017 * Z,
            c + 0.196 * p,
            c + 0.146 * p + 0.074 * Z,
            c + 0.001 * p + 0.081 * Z,
        ],
        lambda t: 0.023 * sin(pi * t),
        H,
        velvet,
        17,
        6,
    )
for i in range(3):
    penny(c + a @ ((-0.147 + 0.043 * i) * X) + (0.158 + 0.021 * i) * F, H, 0.019)


def spine(t):
    return head + V(
        (
            -0.104 - 0.281 * t,
            0.014 * cos(t * 5),
            0.136 + 0.144 * sin(pi * t) + 0.088 * t,
        )
    )


w = group("Plume")
tube(spine, 0.003, w, tar, 39)
for i in range(49):
    t = i / 51
    c = spine(t)
    for s in sides:
        arc(
            [c, c - 0.017 * X + 0.036 * s * Z, c - 0.049 * X + 0.021 * s * Z],
            lambda u: 0.0031 * (1 - u),
            w,
            velvet,
            9,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.249, 0.197, 1.087),
            (0.226, 0.183, 1.279),
            (0.228, 0.172, 1.411),
            (0.274, 0.204, 1.519),
            (0.249, 0.145, 1.608),
            (0.196, 0.121, 1.683),
            (0.097, 0.098, 1.726),
        ],
        u,
    )
    fold = 0.007 * sin(a * 17 + u * 7) + 0.004 * cos(31 * a - u * 11) + extra
    return V(
        (
            (x * 0.891 + fold) * sin(a),
            -(y * 0.867 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(455 + 32 * sin(3 * tau * v), 657 - 294 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(458 + 55 * t, 562 + 14 * v)),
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


# Three starched tiers. The ruff is sewn continuously round the neck.
for j in range(3):

    def lace(t, v):
        a = v * tau
        r = 0.096 + (0.128 + 0.016 * j) * t
        return V(
            (
                r * sin(a),
                -0.018 - r * cos(a),
                1.771 - 0.034 * j - 0.047 * t + 0.029 * t * sin(27 * a + j * 0.48),
            )
        )

    grid(13, 167, lambda t, v: (lace(t, v), torso, (t, v)), ivory)
    tube(lambda v: lace(1, v), 0.003, torso, white, 183, 5)
for s in sides:
    for i in range(3):
        t = 0.487 + 0.116 * i
        penny(jerkin(t, s * 0.497, 0.011), torso, 0.019)
    tube(lambda t: jerkin(0.242 + 0.562 * t, s * 0.241, 0.008), 0.004, torso, tar, 43)


def peplum(t, v):
    a = v * tau
    k = 0.216 + 0.089 * t + 0.013 * sin(23 * a)
    return V(
        (
            k * sin(a),
            -(k - 0.028) * cos(a) - 0.011,
            1.221 - 0.351 * t + 0.017 * t * sin(8 * a),
        )
    )


def pw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.667) * ease(3.5 * abs(sin(tau * v))),
    )


grid(
    23,
    98,
    lambda t, v: (
        peplum(t, v),
        pw(t, v),
        uv(475 + 48 * sin(6 * tau * v), 586 + 166 * t),
    ),
    panel,
)
for i in range(24):
    v = i / 24
    tube(lambda t: peplum(t, v), 0.004, lambda t: pw(t, v), velvet, 11, 5)
tube(lambda t: jerkin(0.606 * t + 0.196, 0, 0.011), 0.004, torso, tar, 29)


def belt(t, d):
    return jerkin(0.289 + d, t * tau, 0.039)


leather_band(belt, lambda t: waist, 0.059)
buckle(belt(0.041, 0) + 0.026 * F, -0.031, waist, 0.037)
arc([belt(0.124, 0), purse], 0.009, waist, brass)
c = purse - 0.234 * Z
w = group("Purse")
for i in range(8):
    p = purse - 0.018 * i * Z
    ring(p, 0.009 * X, 0.016 * Z, 0.003, w, brass, 13, 5)
oval(c, 0.069 * X, 0.057 * Y, 0.094 * Z, tar, w, 19, 13)
ring(c + 0.042 * Z, 0.069 * X, 0.057 * Y, 0.006, w, brass)
penny(c + 0.058 * F, w, 0.026)
for s in sides:
    w = lambda t: mix("Chest", f"Mantle.{s}", ease((t - 0.078) / 0.469))

    def cape(t, v, d):
        a = v * 1.927 - 0.33
        r = 0.332 + 0.183 * t + 0.029 * sin(32 * v + 4 * t) + d
        return V(
            (
                s * r * cos(a),
                r * sin(a) + 0.109 * t,
                1.689
                - 0.061 * v
                - t * 1.349
                + t**7 * (0.086 * cos(v * 49) + 0.057 * sin(96 * v)),
            )
        )

    grid(38, 103, lambda t, v: (cape(t, v, 0), w(t), (t, v)), teal)
    grid(
        38,
        103,
        lambda t, v: (
            cape(t, v, 0.007),
            w(t),
            uv(439 + 21 * cos(v * 19), 569 + t * 172),
        ),
        panel,
    )
    tube(lambda t: cape(t, 0, 0.003), 0.009, w, tar, 49)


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
        [0.111, 0.109, 0.103, 0.079, 0.068, 0.079, 0.057, 0.051, 0.046],
        lambda u, v: uv(399 + 17 * sin(tau * v), 821 + 394 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(412 + 19 * sin(tau * v), 1441 - 62 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (434, 1421))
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
    buckle(boot(0.439, 0) + 0.001 * F, 0.007, shoe, 0.023)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.104, 0.135, 0.129, 0.109, 0.091, 0.082, 0.077, 0.053, 0.047],
        lambda u, v: uv(724 + 21 * sin(v * tau), 369 + u * 169),
    )
    oval(a, 0.117 * X, 0.114 * Y, 0.117 * Z, velvet, group(upper))
    for j in range(10):

        def puff(t, v):
            u = 0.031 + t * 0.387
            b = (j + v + 0.158 * sin(t * pi)) / 10
            c = path([a, k, h], u)
            return c.lerp(
                sleeve(u, b), 1.038 + sin(t * pi) * (0.066 + 0.246 * sin(pi * v))
            )

        grid(19, 6, lambda t, v: (puff(t, v), group(upper), (t, v)), velvet)
        tube(
            lambda t: puff(t, 0.021),
            lambda t: 0.0083 * sin(pi * t),
            group(upper),
            teal,
            19,
            6,
        )
    for j in range(5):
        u = 0.817 + 0.037 * j
        tube(lambda v: sleeve(u + 0.006 * sin(31 * v), v), 0.009, sw(u), kid, 39, 5)
    w = group(f"Hand.{s}")
    oval(h, 0.046 * X, 0.046 * F, 0.059 * Z, kid, w, 17, 12)
    for j in range(4):
        if s < 0:
            p = grip + (0.036 - 0.024 * j) * X
            u = [
                p - 0.032 * F + 0.034 * Z,
                p + 0.029 * Z,
                p + 0.028 * F + 0.021 * Z,
                p + 0.03 * F - 0.016 * Z,
                p + 0.018 * F - 0.029 * Z,
            ]
        else:
            p = h + (0.026 * j - 0.037) * X
            u = (
                [
                    p,
                    p + 0.054 * Z,
                    coin + 0.048 * X + 0.006 * Z,
                    coin + 0.021 * X + 0.016 * F,
                ]
                if j == 0
                else [
                    p,
                    p + 0.041 * Z,
                    p + 0.048 * F + 0.044 * Z,
                    p + 0.059 * F + 0.014 * Z,
                    p + 0.053 * F - 0.008 * Z,
                ]
            )
        arc(u, lambda t: 0.013 - 0.005 * t, w, kid, 17, 8)
        for q in u[1:-1]:
            bead(q, 0.012, w, kid)
    u = (
        [
            h,
            h + 0.053 * X,
            grip + 0.061 * X + 0.032 * Z,
            grip + 0.043 * X + 0.027 * Z + 0.016 * F,
        ]
        if s < 0
        else [
            h,
            h - 0.057 * X + 0.054 * Z,
            coin - 0.017 * X - 0.046 * Z,
            coin - 0.017 * X - 0.008 * Z,
        ]
    )
    arc(u, lambda t: 0.017 - 0.006 * t, group(f"Thumb.{s}"), kid, 13, 7)
# The bent coin is a pair of joined halves with a raised milled rim.
w = group("Penny")
for s in sides:

    def bent(t, v):
        a = pi * v
        return coin + 0.034 * t * (s * sin(a) * X + cos(a) * Z + 0.326 * sin(a) * F)

    grid(8, 21, lambda t, v: (bent(t, v), w, (t, v)), ribbon)
    tube(lambda v: bent(1, v), 0.003, w, brass, 21, 5)
# Three pointed arches top and bottom, seven wires, one traveling
# counter on each wire, all other counters pinned to the uprights.
w = group("Frame")
arc(
    [
        grip - 0.091 * X - 0.102 * Z,
        grip - 0.084 * X - 0.004 * Z,
        grip + 0.084 * X - 0.004 * Z,
        grip + 0.091 * X - 0.102 * Z,
    ],
    0.011,
    w,
    brass,
    19,
)
for s in sides:
    p = grip + 0.196 * s * X - 0.067 * Z
    arc([p, p - 0.696 * Z], 0.021, w, wood, 15, 8)
    arc([p + 0.019 * F, p + 0.019 * F - 0.696 * Z], 0.003, w, brass, 15, 5)
    for i in [0, 0.039, 0.662, 0.689]:
        ring(p - i * Z, 0.023 * X, 0.023 * Y, 0.004, w, copper, 15)
    p = grip - (0.416 - 0.316 * s) * Z
    arc([p - 0.197 * X, p + 0.197 * X], 0.018, w, wood, 13, 8)
    for j in range(3):
        c = p + 0.132 * (j - 1) * X
        arc(
            [
                c - 0.063 * X - 0.078 * s * Z,
                c - 0.056 * X - 0.049 * s * Z,
                c - 0.017 * s * Z,
                c + 0.056 * X - 0.049 * s * Z,
                c + 0.063 * X - 0.078 * s * Z,
            ],
            0.009,
            w,
            wood,
            17,
        )
        ring(c - 0.039 * s * Z, 0.018 * X, 0.019 * Z, 0.003, w, brass, 15)
for i in range(7):
    p = grip - (0.227 + 0.064 * i) * Z
    arc([p - 0.196 * X, p + 0.196 * X], 0.003, w, brass, 5)
    for j in range(4):
        for s in sides:
            oval(
                p + s * (0.157 - j * 0.027) * X,
                0.013 * X,
                0.021 * Y,
                0.021 * Z,
                ribbon if (i % 2) == (s < 0) else ivory,
                w,
                11,
                7,
            )
    oval(
        p,
        0.013 * X,
        0.021 * Y,
        0.021 * Z,
        ivory if i % 2 else ribbon,
        group(f"Count.{i}"),
        13,
        8,
    )

mesh.finish("Copper in the morning")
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
        0.024
        + 0.071 * breath
        + 0.083 * step * cos(p)
        - 0.349 * inhale
        + 0.341 * vent
        + 0.213 * hit
        + 0.192 * trace,
    ) @ Q(
        X,
        0.013
        + 0.018 * cos(p)
        + 0.089 * step
        - 0.118 * inhale
        + 0.176 * vent
        - 0.298 * hit
        + 0.173 * back
        + 0.331 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.193
            + 0.146 * breath
            + 0.281 * inhale
            - 0.391 * vent
            + 0.184 * hit
            + 0.332 * trace,
        )
        @ Q(
            X,
            -0.142
            + 0.045 * cos(p)
            - 0.115 * inhale
            + 0.053 * vent
            - 0.187 * trace
            + 0.318 * bow,
        ),
    )
    key(
        "Plume",
        Q(
            Y,
            0.053
            + 0.103 * breath
            + 0.161 * step * cos(p)
            - 0.228 * inhale
            + 0.367 * vent
            - 0.118 * hit
            - 0.237 * trace
            + 0.179 * bow,
        ),
    )
    key(
        "Purse",
        Q(
            X,
            -0.117
            + 0.069 * breath
            - 0.374 * step * cos(p)
            - 0.241 * inhale
            - 0.203 * vent
            + 0.168 * hit
            - 0.311 * trace
            - 0.198 * kneel,
        ),
    )
    key(
        "Frame",
        Q(
            X,
            0.038 * breath
            - 0.073 * step * cos(p)
            - 0.038 * inhale
            - 0.063 * vent
            + 0.046 * hit
            - 0.151 * trace,
        ),
    )
    key(
        "Penny",
        Q(
            Z,
            0.224 * breath
            + 0.343 * step * cos(p)
            - 0.418 * inhale
            + 0.348 * vent
            + 0.508 * hit
            - 0.674 * trace
            + 0.239 * kneel,
        ),
    )
    for i in range(7):
        count = cue(3 + i * 4, 9 + i * 4, 41 + i * 1.5, 45 + i * 1.5)
        slide = (
            0.015 * sin(p + 0.64 * i)
            + 0.015 * step * cos(2 * p + i)
            + 0.026 * count
            - 0.021 * vent
            + 0.029 * hit * sin(4 * p + i)
            + 0.020 * trace * sin(4 * p + i)
            + 0.014 * kneel * sin(3 * p + i)
        )
        key(f"Count.{i}", Q(X, 0.34 * sin(p + i) + 13 * slide), X * slide)
    for s in sides:
        key(
            f"Mantle.{s}",
            Q(
                X,
                0.056
                + 0.031 * breath
                + 0.219 * step
                + 0.106 * inhale
                + 0.213 * vent
                + 0.131 * hit
                + 0.216 * trace
                + 0.036 * bow,
            )
            @ Q(
                Y,
                -s
                * (
                    0.014 + 0.016 * breath + 0.067 * step + 0.029 * vent + 0.093 * trace
                ),
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.022
                + 0.019 * breath
                - 0.417 * step * max(0, cos(p) * s)
                - 0.169 * vent
                - 0.093 * hit
                - 0.067 * trace
                - 0.17 * kneel,
            )
            @ Q(Y, -s * (0.023 + 0.034 * step + 0.049 * inhale + 0.036 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.016 * breath
                + 0.026 * step * cos(p)
                + 0.027 * inhale
                - 0.021 * vent
                + 0.024 * hit
                - 0.032 * listen
                + 0.015 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                0.076
                + 0.025 * breath
                + 0.044 * step
                + 0.339 * inhale
                - 0.089 * vent
                + 0.084 * hit
                - 0.054 * trace,
            ) @ Q(
                X,
                -0.017
                + 0.036 * breath
                - 0.141 * step * cos(p)
                + 0.871 * inhale
                - 1.391 * vent
                + 0.193 * hit
                - 0.213 * trace
                - 0.062 * kneel,
            )
            target = h + V(
                (
                    -0.021 * breath
                    - 0.047 * step
                    - 0.142 * inhale
                    + 0.308 * vent
                    - 0.021 * hit
                    + 0.037 * trace,
                    -0.025 * breath
                    - 0.103 * step * cos(p)
                    + 0.279 * inhale
                    - 0.649 * vent
                    + 0.161 * hit
                    - 0.038 * trace
                    - 0.026 * bow,
                    0.024 * cos(p)
                    + 0.085 * step
                    + 0.281 * inhale
                    + 0.139 * vent
                    + 0.121 * hit
                    + 0.064 * trace
                    - 0.098 * kneel,
                )
            )
        else:
            hand = Q(
                X,
                -0.017
                + 0.031 * breath
                + 0.052 * step * cos(p)
                - 0.166 * inhale
                + 0.198 * vent
                - 0.267 * hit
                + 0.089 * trace
                + 0.476 * kneel,
            )
            target = h + V(
                (
                    0.036 * breath
                    + 0.055 * step
                    + 0.181 * inhale
                    + 0.146 * vent
                    + 0.059 * hit
                    - 0.076 * trace,
                    -0.037 * breath
                    + 0.097 * step * cos(p)
                    - 0.209 * inhale
                    + 0.231 * vent
                    + 0.094 * hit
                    - 0.117 * trace
                    - 0.117 * bow,
                    0.019
                    + 0.021 * breath
                    + 0.037 * step
                    + 0.249 * inhale
                    - 0.157 * vent
                    + 0.122 * hit
                    + 0.294 * trace
                    - 0.452 * bow,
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
