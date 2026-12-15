"""Coryn Flint • Spring minder. Blender 4.3 -- model.glb."""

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
    "Coryn Flint", bpy.data.armatures.new("The Blind Caravan")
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
rng = random.Random(17534)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.126, 1.843))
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
    shoulder = V((s * 0.266, 0, 1.644))
    elbow = V((s * 0.417, -0.074, 1.305))
    wrist = V((-0.378, -0.514, 1.593)) if s < 0 else V((0.391, -0.448, 1.351))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.042 * Z, f"Hand.{s}")
    joint(f"Fringe.{s}", arms[s][1], arms[s][1] - 0.491 * Z, f"Arm.{s}")
    joint(f"Flask.{s}", root + 0.299 * s * X, root + 0.299 * s * X - 0.286 * Z, "Root")
grip = arms[-1][2] + 0.075 * F
cup = arms[1][2] + 0.088 * Z + 0.049 * F
tip = grip + 0.592 * X + 0.046 * Z
joint("Pitcher", grip, grip + 0.143 * X, "Hand.-1")
joint("Porcelain", cup, cup + 0.08 * Z, "Hand.1")
joint("Rain", tip, tip - 0.209 * Z, "Pitcher")
for i in range(4):
    p = V((-0.18 + 0.086 * i, -0.287, 1.099))
    joint(f"Vessel.{i}", p, p - 0.187 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Salt and wool",
    Path(__file__).resolve().parents[3] / "site/factions/brine_caravan/coryn_flint.png",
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
eye = finish("Cold milk", (0.441, 0.379, 0.334), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.062, 0.024, 0.023))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.49, 0.263, 0.081), 0.74, 0.333)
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


skin = finish("Tanned skin", (0.159, 0.077, 0.043))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.039, 0.009, 0.007))
hair = finish("Sloe curls", (0.021, 0.011, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000591


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 91, -98, 112),
    (-207, 109, -67, 149),
    (-173, 131, -39, 175),
    (-121, 149, -18, 195),
    (-79, 157, -3, 213),
    (-41, 181, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the spring minder’s high cheeks and blinded eyes.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + 29 * g(x - 132, z + 129, 39, 46)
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


# Fit a separate complexion atlas to Coryn. Fine pores and liver spots wrap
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


tone = np.random.default_rng(271).normal(0.877, 0.069, (D, W))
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
for j in range(135):
    i = rng.randrange(W)
    k = rng.randrange(122, 216) if j % 4 else rng.randrange(34, D - 19)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.413, 0.291, 0.214]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Salt tears", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Coryn • weathered cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-12.3 + 29.7 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.021, 0.501)
    for r, d, m in [(0.0091, 0.00191, eye), (0.0049, 0.0031, sclera)]:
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
        z = 31 + 26 * sin(pi * i / 23) - 0.359 * i + s * 6 + rand(-3, 3)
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
    x = 139 * (u - 0.5)
    z = (
        -168
        - 13 * abs(2 * u - 1) ** 2
        + ((8 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((25 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (10.2 + 5.3 * sin(pi * v) - 11.2 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.158, 0.047, 0.027), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.12 * (1 - Vlip**6.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.321, 0.195, 0.129]) + grad * np.array(
    [-0.068, -0.079, -0.059]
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


def gem(c, r, w, m, n, k):
    oval(c, r * X, r * Y, r * Z, m, w, n, k)


tar = finish("Peat", (0.014, 0.008, 0.007))
verm = finish("Turquoise warp", (0.007, 0.068, 0.074))
blue = finish("Lapis", (0.017, 0.041, 0.112), rough=0.245)
clay = finish("Blue china", (0.584, 0.558, 0.537), rough=0.223)
rose = finish("Campfire", (0.462, 0.169, 0.09), 0.861, 0.228)
brine = finish("Brine", (0.219, 0.346, 0.42), 0.487, 0.114)
salt = finish("Saltstone", (0.641, 0.557, 0.481))
ring(facepos(0, -113, 7), 0.013 * X, 0.012 * Z, 0.0021, H, brass, 23, 6)
for s in sides:
    for i in range(2):

        def tearline(t):
            return facepos(
                s * (92 + 21 * i + 3 * cos(t * 17 + i) + 6 * sin(t * 23)),
                -26 - (112 + 42 * i) * t,
                2,
            )

        tube(tearline, lambda t: 0.0014 + 0.0005 * sin(19 * t), H, salt, 24, 5)
        for j in range(11):
            gem(
                tearline(rand(0.012, 0.965)) + 0.003 * rand(-1, 1) * X,
                rand(0.0006, 0.0019),
                H,
                pearl,
                7,
                5,
            )
    for i in range(27):
        p = facepos(s * rand(123, 156), rand(55, 117), 1)
        arc(
            [
                p,
                p + 0.032 * s * X + 0.035 * Z,
                p + rand(0.047, 0.091) * s * X - 0.106 * Z,
                p + rand(0.082, 0.171) * s * X - rand(0.223, 0.314) * Z,
            ],
            lambda t: 0.0046 * (1 - t * 0.911),
            H,
            hair if i % 6 else straw,
            17,
            5,
        )


def cowl(t, v):
    a = tau * v
    r = (
        0.161
        + 0.061 * sin(t * pi)
        + 0.015 * sin(a * 9 + 4 * t)
        + 0.004 * cos(18 * a + 21 * t)
    )
    return head + V(
        (
            sin(a) * r * (1 + 0.127 * t),
            -0.101 + 0.367 * t + 0.023 * sin(7 * a),
            cos(a) * r - 0.026 - 0.146 * t * t,
        )
    )


grid(
    37,
    93,
    lambda t, v: (cowl(t, v), H, uv(435 + t * 127, 93 + 61 * sin(v * tau * 3))),
    panel,
)
for i in [0.021, 0.076, 0.148]:
    tube(lambda v: cowl(i, v), 0.006, H, verm if i < 0.125 else straw, 117, 7)
stitch(lambda v: cowl(0.041, v), H, linen, 97, 0.0016)
oval(head + 0.133 * Y - 0.094 * Z, 0.194 * X, 0.197 * Y, 0.209 * Z, verm, H)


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
            (x * 1.061 + fold) * sin(a),
            -(y * 1.237 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(543 + 81 * sin(tau * v), 611 - 339 * u),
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


def vessel(p, r, w, m):
    def turn(t, v):
        k, h = profile(
            [
                (0.05, -0.461),
                (0.371, -0.461),
                (0.746, -0.23),
                (0.955, 0.19),
                (1, 0.486),
                (0.916, 0.481),
                (0.862, 0.157),
                (0.663, -0.143),
                (0.036, -0.319),
            ],
            t,
        )
        return p + r * (k * (X * sin(v * tau) + F * cos(v * tau)) + Z * h)

    grid(21, 33, lambda t, v: (turn(t, v), w, (t, v)), m)
    for t in [0.142, 0.509]:
        tube(lambda v: turn(t, v), r * 0.047, w, brass, 37, 5)
    for i in range(8):
        tube(
            lambda t: turn(0.377 + t * 0.096, (i + 0.4 * cos(t * pi * 2)) / 8)
            + 0.001 * (X * sin(i * tau / 8) + F * cos(i * tau / 8)),
            0.002,
            w,
            blue if m == clay else brass,
            16,
            5,
        )


for j in range(3):

    def wrap(t, v):
        a = tau * v
        r = (
            0.257
            + t * 0.141
            + 0.019 * sin(13 * a + 2 * t)
            + 0.016 * cos(a * 23 + 6 * t)
            + 0.028 * j
        )
        return V(
            (
                r * sin(a),
                -(r - 0.043) * cos(a),
                1.173
                - (0.827 - 0.148 * j) * t
                + (
                    0.065 * cos(a - 0.92 * j)
                    + 0.032 * sin(a * 2 + 1.38 * j)
                    + 0.011 * sin(47 * a)
                )
                * t
                * t,
            )
        )

    def weave(t, v):
        return mix(
            "Root",
            f"Apron.{1 if v%1<.5 else -1}",
            ease(t / 0.37) * ease(3.6 * abs(sin(tau * v))),
        )

    grid(
        23,
        109,
        lambda t, v: (
            wrap(t, v),
            weave(t, v),
            uv(372 + 111 * sin(v * tau * 4), 721 + 353 * t - 79 * j),
        ),
        panel,
    )
    for i in range(56):
        v = rand(0, 1)
        p = wrap(1, v)
        arc(
            [p, p - 0.033 * Z, p + rand(-0.031, 0.021) * X - rand(0.038, 0.079) * Z],
            lambda t: 0.008 * (1.02 - t),
            weave(1, v),
            tar if i % 4 else straw,
            6,
            4,
        )
        gem(p, rand(0.002, 0.006), weave(1, v), salt, 6, 4)


def blanket(t, v):
    a = tau * v
    k = (
        0.173
        + 0.304 * t
        + 0.049 * sin(t * pi)
        + 0.031 * cos(17 * a + t * 5)
        + 0.011 * sin(33 * a)
    )
    return V(
        (
            k * sin(a),
            -0.062 - (k - 0.032 * t) * cos(a) + 0.209 * t,
            1.873
            - 0.628 * t
            - 0.324 * max(0, cos(a)) ** 3 * (1 - t) ** 2
            - 0.111 * cos(a) * t
            - 0.281 * cos(a) ** 2 * t
            - 0.104 * sin(a * 2) * t
            + 0.037 * cos(a * 9) * t,
        )
    )


grid(
    33,
    109,
    lambda t, v: (blanket(t, v), torso, uv(206 + 87 * sin(v * tau * 4), 122 + t * 204)),
    panel,
)
for j in [0.747, 0.832, 0.957]:
    tube(lambda v: blanket(j, v), 0.009, torso, straw if j == 0.832 else verm, 131, 6)
for j in range(49):
    p = blanket(0.989, j / 49)
    q = p - rand(0.069, 0.201) * Z
    arc(
        [p, p - 0.046 * Z + 0.011 * Y, q],
        lambda t: 0.01 * (1.101 - t),
        torso,
        verm if j % 3 else straw,
        8,
        5,
    )
    oval(q, 0.004 * X, 0.004 * Y, 0.013 * Z, brine, torso, 7, 5)
for s in sides:
    for i in range(4):

        def drape(t):
            return (
                path(
                    [
                        head + 0.149 * s * X + 0.036 * Y - 0.07 * Z,
                        V((0.213 * s, -0.281, 1.571)),
                        V((0.102 * s, -0.326, 1.408)),
                        V((-0.211 * s, -0.217, 1.239)),
                        V((-0.301 * s, 0.049, 1.211)),
                    ],
                    t,
                )
                + 0.035 * i * Z
            )

        tube(
            drape,
            0.036,
            torso,
            panel,
            37,
            9,
            lambda t, v: uv(516 + 61 * sin(tau * v), 247 + 143 * t),
        )
        stitch(lambda t: drape(t) + 0.036 * F, torso, straw, 22, 0.002)
    w = group(f"Flask.{s}")
    c = root + 0.346 * s * X + 0.023 * F - 0.214 * Z
    arc([c, c + 0.213 * Z - 0.031 * s * X], 0.031, w, wood)
    oval(c, 0.081 * X, 0.121 * Y, 0.14 * Z, leather, w)
    ring(c, 0.083 * X, 0.141 * Z, 0.008, w, thread)
    ring(c + 0.151 * Z, 0.038 * X, 0.038 * Y, 0.006, w, brass)
    arc([c + 0.163 * Z, jerkin(0.304, s * 1.25, 0.055)], 0.015, w, straw)
for i in range(3):
    tube(
        lambda t: jerkin(
            0.211 + 0.101 * t + 0.027 * cos(tau * 17 * t + i * 2.094), t * tau, 0.067
        ),
        0.019,
        waist,
        straw,
        138,
        6,
    )
for i in range(4):
    p = V((-0.18 + 0.086 * i, -0.287, 1.099))
    w = group(f"Vessel.{i}")
    q = p - (0.144 + 0.107 * (i % 2)) * Z - 0.063 * Y + 0.028 * sin(i * 4) * X
    for s in sides:
        arc(
            [jerkin(0.216, -0.622 + 0.331 * i, 0.074), p, q + 0.04 * s * X],
            0.0045,
            w,
            thread,
        )
    vessel(q, 0.058, w, [clay, copper, brass, clay][i])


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

    limit = 0.721 if upper.startswith("Arm") else 1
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
            263 + 42 * sin(tau * v),
            447 + 178 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 277))
    w = group(f"Fringe.{s}")

    def tatter(t, v):
        a = v * tau
        r = 0.102 + 0.036 * t + 0.017 * cos(8 * a)
        return k + V((r * sin(a), r * cos(a), -0.419 * t + 0.072 * t * sin(11 * a)))

    grid(
        17,
        59,
        lambda t, v: (tatter(t, v), w, uv(127 + 44 * cos(6 * v * tau), 427 + t * 193)),
        panel,
    )
    for i in range(17):
        p = tatter(0.942, i / 17)
        arc([p, p - 0.121 * Z + 0.011 * Y], lambda t: 0.006 * (1 - t), w, verm, 6, 5)
    ring(h, 0.041 * X, 0.041 * Y, 0.004, group(lower), brass)
    w = group(f"Hand.{s}")
    oval(h + 0.023 * F, 0.057 * X, 0.059 * F, 0.043 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.037 - 0.025 * j) * X
            seq = [
                p - 0.04 * F,
                p - 0.014 * F + 0.034 * Z,
                p + 0.023 * F + 0.029 * Z,
                p + 0.036 * F,
                p + 0.03 * F - 0.019 * Z,
            ]
        else:
            p = cup + (0.037 * j - 0.055) * Y + 0.069 * X
            seq = [h, h + 0.042 * X, p - 0.047 * Z, p + 0.014 * X, p + 0.019 * Z]
        arc(seq, lambda t: 0.014 - 0.005 * t, w, skin, 14, 7)
        oval(seq[-1] + 0.006 * F, 0.006 * X, 0.007 * F, 0.009 * Z, blush, w)
    pts = (
        [
            h,
            h + 0.052 * X + 0.017 * F,
            grip + 0.046 * X - 0.029 * Z,
            grip + 0.037 * X + 0.011 * F - 0.039 * Z,
        ]
        if s < 0
        else [
            h,
            h - 0.039 * X + 0.019 * Z,
            cup - 0.085 * X,
            cup - 0.076 * X + 0.036 * Z,
        ]
    )
    arc(pts, lambda t: 0.018 - 0.007 * t, group(f"Thumb.{s}"), skin)
w = group("Porcelain")
vessel(cup, 0.091, w, clay)
oval(cup + 0.019 * Z, 0.074 * X, 0.074 * F, 0.003 * Z, brine, w, 22, 6)
arc(
    [
        cup - 0.058 * X + 0.071 * F + 0.041 * Z,
        cup - 0.012 * X + 0.087 * F + 0.013 * Z,
        cup + 0.029 * X + 0.076 * F - 0.008 * Z,
        cup + 0.016 * X + 0.057 * F - 0.027 * Z,
    ],
    0.0026,
    w,
    brass,
    11,
    5,
)
w = group("Pitcher")
c = grip + 0.093 * X - 0.261 * Z
axis = 0.494 * X + 0.869 * Z
right = 0.869 * X - 0.494 * Z


def turn(t, v):
    r, h = profile(
        [
            (0.003, -0.197),
            (0.128, -0.197),
            (0.134, -0.183),
            (0.119, -0.148),
            (0.166, -0.056),
            (0.179, 0.001),
            (0.161, 0.074),
            (0.084, 0.153),
            (0.071, 0.221),
            (0.112, 0.282),
            (0.104, 0.282),
            (0.079, 0.181),
            (0.01, 0.129),
        ],
        t,
    )
    return (
        c
        + axis * h
        + (r + 0.001 * cos(17 * v * tau) * sin(t * 71))
        * (right * sin(v * tau) + F * cos(v * tau))
    )


grid(
    69,
    67,
    lambda t, v: (turn(t, v), w, uv(343 + 72 * sin(3 * v * tau), 609 - 234 * t)),
    panel,
)
for i in [0.103, 0.246, 0.427, 0.621, 0.674, 0.751]:
    tube(lambda t: turn(i, t), 0.007, w, rose if i < 0.547 else brass, 67, 7)
for j in range(20):
    p = turn(0.45, j / 20)
    gem(p, 0.006, w, brass, 7, 6)
arc(
    [
        c - 0.091 * right + 0.234 * axis,
        grip + 0.046 * X,
        grip - 0.067 * X,
        grip - 0.12 * X - 0.126 * Z,
        c - 0.144 * X + 0.024 * Z,
    ],
    0.019,
    w,
    rose,
    32,
    11,
)
arc(
    [
        c + 0.063 * right + 0.212 * axis,
        c + 0.142 * right + 0.268 * axis,
        tip - 0.147 * X + 0.037 * Z,
        tip - 0.042 * X + 0.027 * Z,
        tip,
    ],
    lambda t: 0.052 - 0.038 * t,
    w,
    rose,
    33,
    15,
)
ring(tip, 0.016 * (X + Z) * 0.707, 0.016 * F, 0.004, w, brass)
for j in range(2):
    arc(
        [
            tip,
            tip + 0.033 * X - 0.047 * Z,
            tip + 0.058 * X - 0.155 * Z,
            tip + 0.061 * X - 0.192 * Z,
        ],
        lambda t: 0.0032 + 0.0013 * cos(37 * t + j * 2),
        group("Rain"),
        [brine, pearl][j],
        21,
        5,
    )

mesh.finish("Across the surface of the salt")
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
        0.012
        + 0.039 * breath
        + 0.088 * step * cos(p)
        - 0.271 * inhale
        + 0.263 * vent
        - 0.196 * hit
        + 0.134 * trace,
    ) @ Q(
        X,
        0.046
        + 0.021 * cos(p)
        + 0.071 * step
        - 0.132 * inhale
        + 0.097 * vent
        - 0.207 * hit
        + 0.119 * back
        + 0.371 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.079
            + 0.041 * breath
            + 0.291 * inhale
            - 0.24 * vent
            + 0.211 * hit
            + 0.362 * trace,
        )
        @ Q(X, -0.326 + 0.049 * cos(p) - 0.047 * inhale - 0.183 * trace + 0.359 * bow),
    )
    key(
        "Pitcher",
        Q(
            X,
            0.051
            + 0.038 * breath
            - 0.101 * step * cos(p)
            + 0.029 * inhale
            - 0.09 * vent
            + 0.387 * hit
            - 0.781 * trace
            - 0.197 * kneel,
        ),
    )

    key(
        "Porcelain",
        Q(
            Y,
            0.056 * breath
            + 0.044 * step
            - 0.192 * inhale
            + 0.134 * vent
            + 0.251 * hit
            - 0.406 * trace,
        ),
    )
    key(
        "Rain",
        Q(
            X,
            0.067 * sin(p - 0.413)
            - 0.147 * step * cos(p - 0.36)
            - 0.237 * inhale
            + 0.309 * vent
            + 0.196 * hit
            - 0.197 * trace,
        ),
    )
    for j in range(4):
        key(
            f"Vessel.{j}",
            Q(
                X,
                -0.093
                + 0.086 * sin(2 * p - j * 0.173)
                - 0.314 * step * cos(p - 0.31 * j)
                - 0.237 * inhale
                - 0.217 * vent
                + 0.241 * hit
                - 0.223 * trace
                - 0.177 * kneel,
            ),
        )
    for s in sides:
        key(
            f"Flask.{s}",
            Q(
                X,
                0.136
                + 0.041 * breath
                + 0.271 * step
                + 0.151 * inhale
                + 0.182 * vent
                + 0.156 * hit
                + 0.124 * trace
                + 0.014 * bow,
            ),
        )
        key(
            f"Fringe.{s}",
            Q(
                X,
                0.044
                + 0.142 * breath
                - 0.271 * step * cos(p)
                + 0.227 * inhale
                - 0.256 * vent
                + 0.209 * hit
                - 0.221 * trace
                + 0.122 * kneel,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.143 * step * max(0, cos(p) * s)
                - 0.111 * vent
                - 0.068 * hit
                - 0.071 * trace
                - 0.113 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.012 * breath
                + 0.024 * step * cos(p)
                + 0.057 * inhale
                - 0.051 * vent
                + 0.036 * hit
                - 0.072 * listen
                + 0.021 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(Z, 0.008 + 0.376 * inhale - 1.452 * vent)
                @ Q(
                    Y,
                    0.031
                    + 0.025 * breath
                    - 0.037 * step
                    - 0.337 * inhale
                    + 0.354 * vent
                    + 0.094 * hit
                    - 0.061 * trace,
                )
                @ Q(
                    X,
                    0.037
                    + 0.027 * breath
                    + 0.163 * step * cos(p)
                    - 0.501 * inhale
                    + 0.612 * vent
                    - 0.342 * hit
                    + 0.118 * trace
                    - 0.047 * kneel,
                )
            )
            target = h + V(
                (
                    0.031
                    - 0.011 * breath
                    - 0.043 * step
                    - 0.231 * inhale
                    + 0.193 * vent
                    - 0.063 * hit
                    - 0.071 * trace,
                    -0.024 * breath
                    - 0.183 * step * cos(p)
                    + 0.045 * inhale
                    - 0.657 * vent
                    + 0.129 * hit
                    - 0.099 * trace
                    - 0.174 * bow,
                    0.033
                    + 0.013 * cos(p)
                    + 0.119 * step
                    + 0.181 * inhale
                    - 0.196 * vent
                    + 0.097 * hit
                    + 0.076 * trace
                    + 0.029 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.071
                + 0.026 * breath
                - 0.131 * step * cos(p)
                - 0.129 * inhale
                + 0.086 * vent
                + 0.118 * hit
                - 0.107 * listen
                - 0.037 * kneel,
            )
            target = h + V(
                (
                    -0.082
                    + 0.014 * breath
                    + 0.113 * step
                    + 0.183 * inhale
                    + 0.176 * vent
                    + 0.128 * hit
                    + 0.197 * trace,
                    -0.088
                    - 0.017 * breath
                    + 0.091 * step * cos(p)
                    - 0.229 * inhale
                    + 0.309 * vent
                    + 0.039 * hit
                    - 0.164 * trace
                    - 0.158 * bow,
                    0.044
                    + 0.012 * breath
                    + 0.051 * step
                    + 0.186 * inhale
                    + 0.074 * vent
                    + 0.097 * hit
                    + 0.429 * trace
                    - 0.137 * bow,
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
