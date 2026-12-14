"""Neris Cade • Brine cook. Blender 4.3 -- model.glb."""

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
    "Neris Cade", bpy.data.armatures.new("The Bitter Guard")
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
rng = random.Random(16652)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.017, 1.922))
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
    shoulder = V((s * 0.261, 0, 1.624))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.493, -0.311, 1.481)) if s < 0 else V((0.478, -0.206, 1.023))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.071 * Z, f"Hand.{s}")
grip = {s: arms[s][2] - 0.063 * Z + 0.033 * F for s in sides}
skimmer = grip[-1] + 0.337 * Z
pot = grip[1] - 0.31 * Z
joint("Skimmer", grip[-1], skimmer, "Hand.-1")
joint("Pot", grip[1], pot, "Hand.1")
joint("Steam", skimmer, skimmer + 0.12 * F, "Skimmer")
joint(
    "Writ",
    chest - 0.21 * X - 0.24 * Y,
    chest - 0.27 * X - 0.241 * Y - 0.189 * Z,
    "Root",
)


def lock(t):
    return path(
        [
            head + 0.096 * X + 0.051 * Y,
            head + 0.124 * X + 0.014 * Y - 0.108 * Z,
            V((0.152, -0.129, 1.739)),
            V((0.242, -0.215, 1.666)),
            V((0.301, -0.229, 1.529)),
            V((0.279, -0.269, 1.351)),
            V((0.253, -0.279, 1.229)),
            V((0.247, -0.283, 1.122)),
        ],
        t,
    )


for j in range(4):
    joint(
        f"Braid.{j}",
        lock(0.291 + 0.171 * j),
        lock(0.462 + 0.171 * j),
        "Chest" if j == 0 else f"Braid.{j-1}",
    )
for j in range(5):
    p = (
        chest
        + (0.021 + 0.049 * j) * X
        + (0.299 - 0.019 * j) * F
        - 0.054 * sin(pi * j / 4) * Z
    )
    joint(f"Spoon.{j}", p, p - 0.149 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Indigo salt wool",
    Path(__file__).resolve().parents[3] / "site/factions/bitter_guard/neris_cade.png",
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
eye = finish("Boiler grey", (0.071, 0.113, 0.132), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.062, 0.024, 0.023))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.316, 0.174, 0.068), 0.74, 0.333)
copper = finish("Wire", (0.291, 0.113, 0.038), 0.61, 0.39)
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


skin = finish("Salt skin", (0.323, 0.174, 0.111))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Copper root", (0.147, 0.028, 0.007))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000572


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 116, -98, 112),
    (-207, 156, -67, 149),
    (-173, 164, -39, 175),
    (-121, 176, -18, 195),
    (-79, 187, -3, 213),
    (-41, 189, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the cook’s broad jaw and cheek planes.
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
    f += 21 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 37 * g(x, z + 38, 32, 52)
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


# Fit a separate complexion atlas to Neris. Fine pores and liver spots wrap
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


tone = np.random.default_rng(271).normal(0.913, 0.058, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.339 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.013
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(967):
    i = rng.randrange(W)
    k = rng.randrange(122, 216) if j % 4 else rng.randrange(34, D - 19)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.61, 0.448, 0.362]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Furnace freckles", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Neris • weathered cheeks", width=W, height=D)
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


grid(109, 127, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.7 + 25.9 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.021, 0.501)
    for r, d, m in [(0.0091, 0.00191, eye), (0.0047, 0.0028, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00131, H, pearl)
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
rgba[:, :, :3] = np.array([0.539, 0.383, 0.306]) + grad * np.array(
    [-0.023, -0.124, -0.081]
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
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
tar = finish("Sealed soot", (0.019, 0.016, 0.014))
ruby = finish("Red wax", (0.176, 0.019, 0.012), rough=0.321)
twine = finish("Gut fibre", (0.271, 0.133, 0.039), rough=0.873)
wool = finish("Indigo felt", (0.01, 0.016, 0.039), rough=0.829)
pelt = finish("Fox fur", (0.116, 0.057, 0.026), rough=0.926)
tip = finish("Copper fire", (0.364, 0.092, 0.022), 0.116, 0.473)
rootHair = finish("Auburn strand", (0.077, 0.014, 0.003), rough=0.754)
halite = finish("Halite", (0.517, 0.468, 0.401), 0.101, 0.457)
silver = finish("Tasting silver", (0.397, 0.374, 0.346), 0.814, 0.29)


def dome(a, t, r=0):
    z0 = 119 * cos(a) + 27 * cos(2 * a) + 18
    z = z0 + (283 - z0) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * max(0.0001, abs(cos(a))) ** (-0.214), z)
    return p + (p - head).normalized() * (0.009 + r)


grid(24, 72, lambda t, v: (dome(tau * v, t), H, (t, v)), hair)
for s in sides:
    for i in range(38):
        a = s * (0.073 + i * 0.071)

        def sweep(t):
            return dome(
                a + 0.971 * s * t,
                1 - t + 0.081 * t * sin(t * 6 + i),
                0.008 + 0.007 * sin(7 * t + i) + 0.005 * sin(21 * t + i),
            )

        tube(
            sweep,
            lambda t: 0.013 * (1 - 0.471 * t),
            H,
            rng.choice([hair, hair, rootHair]),
            21,
            6,
        )
        for j in range(2):
            tube(
                lambda t: sweep(t)
                + 0.013 * (sweep(t) - head).normalized()
                + j * 0.004 * X,
                0.00131,
                H,
                tip if j == 1 else hair,
                21,
                4,
            )
    for j in range(31):
        a = s * rand(0.944, 2.241)
        p = dome(a, 0.041)
        h = rand(0.09, 0.281)

        def loose(t):
            return (
                p
                + 0.022 * s * X
                + 0.016 * (X * cos(19 * t + j) + Y * sin(14 * t + j))
                + 0.116 * t * Y
                - h * t * Z
            )

        tube(
            loose,
            lambda t: 0.0087 * (1.03 - t),
            H,
            rng.choice([tip, rootHair, hair]),
            18,
            5,
        )
        tube(lambda t: loose(t) + 0.017 * s * X, 0.0011, H, tip, 21, 4)
    for j in range(9):
        q = facepos(s * (47 + 9 * j), 9, 2)
        arc(
            [q, q + 0.003 * F, q + 0.006 * F + 0.003 * s * X + 0.003 * Z],
            lambda t: 0.00082 * (1 - t),
            H,
            sable,
            5,
            4,
        )


def strandW(t):
    if t <= 0.41:
        return mix("Head", "Braid.0", ease((t - 0.089) / 0.254))
    i = min(2, int((t - 0.41) / 0.171))
    return mix(f"Braid.{i}", f"Braid.{i+1}", ease((t - 0.41 - i * 0.171) / 0.126))


for i in range(3):

    def braid(t):
        a = t * 41 + i * tau / 3
        return lock(t) + (0.037 - 0.019 * t * t) * (X * cos(a) + Y * sin(a))

    tube(
        braid, lambda t: 0.041 - 0.021 * t * t, strandW, hair if i else rootHair, 116, 8
    )
    for j in range(8):
        tube(
            lambda t: braid(t)
            + (0.041 - 0.022 * t * t)
            * (X * cos(17 * t + j * pi / 4) + Y * sin(17 * t + j * pi / 4)),
            0.0023,
            strandW,
            tip if j % 3 else rootHair,
            97,
            4,
        )
for t in [0.459, 0.673, 0.847]:
    for i in range(4):
        r = 0.073 - 0.031 * t * t + 0.003 * cos(11 * i)
        ring(
            lock(t) + 0.007 * i * Z,
            r * X,
            r * Y,
            0.005,
            strandW(t),
            twine if i % 2 else linen,
            18,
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
        uv(524 + 32 * sin(tau * v), 487 - 108 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(532 + 71 * t, 422 + 11 * v)),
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


# The indigo skirts and the oxblood apron share weights at the hips.
def skirt(t, v, r=0):
    a = tau * v
    k = (
        0.243
        + 0.253 * t
        + 0.022 * sin(17 * a + t * 4)
        + 0.011 * cos(33 * a - t * 7)
        + r
    )
    return V(
        (
            k * sin(a),
            -(k + 0.011) * cos(a) + 0.051 * t,
            1.242 - 0.94 * t + 0.021 * t * cos(9 * a) + 0.013 * t * sin(27 * a),
        )
    )


def hemWeight(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.513) * ease(3.5 * abs(sin(tau * v))),
    )


grid(
    39,
    99,
    lambda t, v: (
        skirt(t, v),
        hemWeight(t, v),
        uv(317 + 28 * sin(tau * v), 809 + 378 * t),
    ),
    panel,
)


def saltspot(p, w, r):
    q = Q(Z, rand(0, 6)) @ Q(Y, rand(-1, 1))
    oval(p, q @ (r * X), q @ (r * 0.671 * F), q @ (r * 1.166 * Z), halite, w, 5, 4)


for i in range(327):
    t = rand(0.947, 0.997)
    v = rand(0.018, 0.984)
    saltspot(skirt(t, v, 0.003), hemWeight(t, v), rand(0.002, 0.01))


def bib(t, v):
    a = (v - 0.5) * 0.221
    if t < 0.331:
        return jerkin(0.817 - 0.536 * t / 0.331, a * tau, 0.023)
    u = (t - 0.331) * 1.356
    return skirt(u, a, 0.039 + 0.01 * sin(v * 29 + t * 7))


def apronW(t, v):
    if t < 0.331:
        return mix("Chest", "Root", ease(t / 0.331))
    return hemWeight((t - 0.331) * 1.356, (v - 0.5) * 0.221 % 1)


grid(
    51,
    42,
    lambda t, v: (bib(t, v), apronW(t, v), uv(436 + 214 * v, 347 + t * 821)),
    panel,
)
for i in [0, 1]:
    tube(lambda t: bib(t, i), 0.006, lambda t: apronW(t, i), leather, 46, 6)
for j in range(136):
    v = rand(0.011, 0.985)
    t = rand(0.878, 1)
    saltspot(bib(t, v) + 0.004 * F, apronW(t, v), rand(0.002, 0.006))
for s in sides:

    def strap(t, d):
        return jerkin(0.697 + 0.192 * t, s * (0.449 + 0.314 * t + d * 3.9), 0.049)

    leather_band(strap, lambda t: torso, 0.051)
    buckle(strap(0.379, 0) + 0.014 * F, -0.124 * s, torso, 0.036)

    def neckline(t):
        return jerkin(0.879, s * t * pi, 0.019)

    tube(neckline, 0.017, torso, wool, 36)
for i in range(3):

    def cord(t):
        return jerkin(
            0.274 + 0.024 * i + 0.016 * sin(83 * t + i * 2),
            tau * t,
            0.059 + 0.006 * cos(84 * t + i * 2),
        )

    tube(cord, 0.014, waist, twine, 133, 6)
for i in range(2):
    p = jerkin(0.311, -0.411, 0.067)
    q = p + (0.041 * i) * X + 0.073 * F - 0.429 * Z
    for j in range(3):
        tube(
            lambda t: p.lerp(q, t)
            + 0.009 * (cos(34 * t + j * 2.094) * X + sin(34 * t + j * 2.094) * Y),
            0.011,
            waist,
            twine,
            39,
            6,
        )
    for j in range(11):
        arc(
            [q, q - 0.017 * Z, q - 0.087 * Z + 0.007 * rand(-2, 2) * X],
            0.004,
            waist,
            twine,
            5,
            4,
        )
    for j in range(4):
        ring(q + 0.011 * j * Z, 0.026 * X, 0.027 * Y, 0.007, waist, twine, 17, 5)
# Five spoons and a wax-sealed writ swing against the apron.
u = []
for j in range(5):
    w = group(f"Spoon.{j}")
    p = (
        chest
        + (0.021 + 0.049 * j) * X
        + (0.299 - 0.019 * j) * F
        - 0.054 * sin(pi * j / 4) * Z
    )
    q = p + 0.071 * F - (0.106 + 0.046 * sin(pi * j / 4)) * Z
    u.append(p)
    ring(p, 0.011 * X, 0.014 * Z, 0.003, w, brass, 13)
    arc([p, q], 0.005, w, silver, 6, 6)
    oval(q, 0.019 * X, 0.008 * F, 0.032 * Z, silver, w, 11, 7)
arc(u, 0.004, waist, brass, 29)
w = group("Writ")
p = chest - 0.21 * X - 0.24 * Y
q = p - 0.071 * X + 0.067 * F - 0.217 * Z
arc([p, q], 0.041, w, linen, 7, 13)
for i in [0.337, 0.412, 0.581]:
    ring(p.lerp(q, i), 0.042 * X, 0.042 * Y, 0.005, w, twine, 16)
oval(p.lerp(q, 0.431) + 0.041 * F, 0.026 * X, 0.009 * F, 0.024 * Z, ruby, w)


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

    limit = 0.491 if upper.startswith("Arm") else 1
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 1024 + 314 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1441 - 53 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (217, 1391))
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
        [0.103, 0.116, 0.114, 0.097, 0.079, 0.069, 0.063, 0.048, 0.037],
        lambda u, v: uv(
            351 + 21 * sin(tau * v),
            284 + 118 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 277))
    for i in range(6):
        t = 0.349 + i * 0.027
        tube(
            lambda v: sleeve(t + 0.009 * sin(21 * v + i), v), 0.017, sw(t), wool, 29, 6
        )
    for i in range(4):
        t = 0.922 + i * 0.019
        tube(lambda v: sleeve(t, v), 0.013, sw(t), leather, 23, 6)
    for i in range(21):
        saltspot(
            sleeve(rand(0.912, 0.973), rand(0.051, 0.955)),
            group(lower),
            rand(0.002, 0.007),
        )
    for i in range(31):
        c = boot(0.873, i / 31)
        arc(
            [c, c + 0.019 * Z, c - 0.047 * Z],
            lambda t: 0.023 * (1 - 0.779 * t),
            shoe,
            pelt,
            7,
            5,
        )
    for i in range(26):
        saltspot(boot(rand(0.06, 0.37), rand(0.01, 0.981)), shoe, rand(0.003, 0.009))
# Four fingers close around the grip or the carrying loop.
for s in sides:
    c = grip[s]
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.042 * X, 0.049 * Y, 0.045 * Z, leather, w, 17, 11)
    oval(h - 0.033 * Z, 0.043 * X, 0.051 * Y, 0.067 * Z, leather, w, 15, 13)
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
# The skimmer is pierced, not printed. Each square cell wraps around a
# circular hole and joins the next on a shared outer edge.
w = group("Skimmer")
c = grip[-1]
arc([c - 1.149 * Z, c + 0.227 * Z], 0.021, w, brass, 16, 11)
for i in [0.017, 0.114, 1.02, 1.218, 1.275]:
    p = c + (-1.141 + i) * Z
    arc([p, p + 0.048 * Z], lambda t: 0.029 - 0.004 * sin(pi * t), w, copper, 7, 8)
    ring(p, 0.031 * X, 0.031 * Y, 0.004, w, edge, 15, 5)
for i in range(-8, 9):
    for j in range(-8, 9):
        if i * i + j * j > 73:
            continue

        def pierce(t, v):
            a = tau * v
            n = cos(a)
            k = sin(a)
            r = 0.0048 + (0.00974 / max(abs(n), abs(k)) - 0.0048) * t
            x = 0.0194 * i + n * r
            z = 0.0194 * j + k * r
            return (
                skimmer
                + x * X
                + z * Z
                + 0.63 * (x * x + z * z) * F
                - 0.003 * (1 - t) ** 2 * Y
            )

        grid(2, 8, lambda t, v: (pierce(t, v), w, (t, v)), brass)
for j in [0.166, 0.174, 0.181]:
    ring(
        skimmer + 0.018 * F,
        j * X,
        j * Z,
        0.009,
        w,
        copper if j < 0.17 else brass,
        54,
        6,
    )
for j in range(98):
    a = rand(-0.911, 1.321) if j % 3 else rand(0, tau)
    p = skimmer + 0.024 * F + rand(0.161, 0.191) * (X * sin(a) + Z * cos(a))
    saltspot(p, w, rand(0.003, 0.012))
# Riveted brine pot with a double chain and salt tide line.
w = group("Pot")
c = pot
for s in sides:
    p = grip[1]
    q = pot + 0.107 * s * X + 0.073 * Z
    for j in range(9):
        ring(
            p.lerp(q, j / 8),
            0.013 * (X if j % 2 else Y),
            0.019 * Z + 0.009 * s * X,
            0.004,
            w,
            brass,
            11,
            5,
        )
    ring(q, 0.026 * X, 0.024 * Z, 0.006, w, iron, 13, 6)


def basin(t, v):
    r, z = profile(
        [
            (0.007, -0.109),
            (0.097, -0.103),
            (0.117, -0.061),
            (0.121, 0.014),
            (0.106, 0.062),
            (0.113, 0.096),
            (0.097, 0.091),
            (0.076, -0.041),
            (0.001, -0.073),
        ],
        t,
    )
    return c + r * (X * cos(v * tau) + Y * sin(v * tau)) + z * Z


grid(24, 33, lambda t, v: (basin(t, v), w, uv(745 + 104 * v, 1028 - 116 * t)), panel)
oval(c + 0.069 * Z, 0.103 * X, 0.103 * Y, 0.011 * Z, silver, w, 24, 6)
ring(c + 0.092 * Z, 0.11 * X, 0.11 * Y, 0.006, w, iron)
for i in range(115):
    p = basin(0.561 + rand(-0.12, 0.119), 0.793 + rand(-0.278, 0.116))
    saltspot(p, w, rand(0.002, 0.011))
w = group("Steam")
steam = finish("Veil of salt", (0.563, 0.631, 0.684), 0.098, 0.414, 0.561)
steam.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.563,
    0.631,
    0.684,
    1,
)
for j in range(9):

    def eddy(t):
        a = 6.1 * t + tau * j / 9
        return (
            skimmer
            + 1.107 * t * F
            + (0.033 + 0.187 * sin(pi * t) ** 2) * (X * sin(a) + Z * cos(a))
        )

    tube(eddy, lambda t: 0.008 * sin(pi * t), w, steam, 26, 5)
    for i in range(14):
        saltspot(eddy(rand(0.067, 0.99)) + 0.071 * sin(i) * X, w, rand(0.004, 0.014))

mesh.finish("An appeal in the brine")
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
        "Writ",
        Q(
            X,
            -0.041
            + 0.073 * breath
            - 0.237 * step * cos(p)
            - 0.168 * inhale
            - 0.124 * vent
            + 0.241 * hit
            - 0.147 * trace
            - 0.113 * kneel,
        ),
    )
    for j in range(4):
        key(
            f"Braid.{j}",
            Q(
                X,
                -0.026
                + 0.026 * sin(2 * p - j * 0.683)
                + 0.051 * step * cos(p - 0.481 * j)
                + 0.024 * inhale
                - 0.083 * vent
                + 0.062 * hit
                - 0.039 * trace
                - 0.016 * bow,
            )
            @ Q(
                Y,
                -0.031 * sin(p - j * 0.51)
                - 0.061 * step
                + 0.044 * inhale
                - 0.117 * vent
                - 0.09 * hit
                + 0.034 * trace,
            ),
        )
    for j in range(5):
        key(
            f"Spoon.{j}",
            Q(
                X,
                -0.044
                + 0.038 * sin(2 * p - j * 0.59)
                - 0.193 * step * cos(p - 0.681 * j)
                - 0.169 * inhale
                - 0.144 * vent
                + 0.183 * hit
                - 0.163 * trace
                - 0.167 * bow,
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
        "Skimmer",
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
        "Pot",
        Q(
            X,
            0.116 * sin(p - 0.637)
            - 0.316 * step * cos(p - 0.761)
            - 0.287 * inhale
            + 0.49 * vent
            + 0.327 * hit
            - 0.329 * trace,
        ),
    )
    key("Steam")
    ray = rig.pose.bones["Steam"]
    ray.scale = V((1, 1, 1)) * (0.0001 + cue(37, 49, 49.01, 67))
    ray.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.061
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
                - 0.491 * inhale
                + 0.324 * vent
                - 0.064 * hit
                + 0.167 * trace
                - 0.044 * kneel,
            )
            target = h + V(
                (
                    -0.036 * breath
                    - 0.041 * step
                    - 0.12 * inhale
                    + 0.273 * vent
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
                    + 0.319 * inhale
                    - 0.091 * vent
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
