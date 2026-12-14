"""Iskar Fettle • Wrench bearer. Blender 4.3 -- model.glb."""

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
    "Iskar Fettle", bpy.data.armatures.new("The Rivet Hospice")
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
rng = random.Random(41845)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.047, 1.928))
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
    shoulder = V((s * 0.253, 0, 1.643))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.459, -0.379, 1.585)) if s < 0 else V((0.423, -0.19, 0.946))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
grip = arms[-1][2] - 0.029 * Z + 0.046 * F
tip = grip - 1.35 * Z
joint("Wrench", grip, tip, "Hand.-1")
joint("Cradle", grip - 0.379 * Z, grip - 0.493 * Z, "Wrench")
bag = V((0.241, -0.128, 1.16))
joint("Sling", bag, bag - 0.293 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Hospice sackcloth",
    Path(__file__).resolve().parents[3] / "site/factions/brass_ward/iskar_fettle.png",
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
eye = finish("Unlit eye", (0.049, 0.021, 0.012), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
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
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000552


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 105, -118, 112),
    (-207, 123, -89, 149),
    (-173, 136, -54, 175),
    (-121, 153, -21, 195),
    (-79, 164, -6, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the fitter’s hanging cheeks and strained jaw.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 17 * g(x - 124, z + 126, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x, z + 49, 28, 52)
        + 42 * g(x, z + 88, 37, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 1.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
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


# Fit a separate complexion atlas to Iskar. Fine pores and liver spots wrap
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
    - 0.428 * dapple(80, 2, 61, 39)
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
tone *= 1 - 0.476 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.543, 0.384, 0.296]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Iskar • cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-9.8 + 23 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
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
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0026 * (1.021 - t),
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
    x = 156 * (u - 0.5)
    z = (
        -168
        - 17 * abs(2 * u - 1) ** 2
        + ((5 if k else -6) * sin(pi * u) * (1 - v))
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
rgba[:, :, :3] = np.array([0.437, 0.279, 0.213]) + grad * np.array(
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
# The cap and unequal watch glasses hang from the rivet plate. Rather
# than painting circles across a face, build the gaskets and depth stops.
rust = finish("Scaled iron", (0.154, 0.047, 0.017), 0.722, 0.493)
oxide = finish("Soured brass", (0.272, 0.129, 0.042), 0.799, 0.414)
wound = finish("Coagulum", (0.161, 0.009, 0.003), 0.107, 0.318)
cherry = finish("Cradle leather", (0.103, 0.016, 0.011), 0.12, 0.263)
cloud = finish("Smoke lens", (0.121, 0.081, 0.059), 0.71, 0.163)
wire = finish("Lost silver", (0.369, 0.317, 0.259), 0.42, 0.424)


def pate(t, v, r=0):
    a = tau * v
    b = t * 1.555
    return head + V(
        (
            (0.113 + r) * cos(b) * sin(a),
            0.014 - (0.147 + r) * cos(b) * cos(a),
            0.041 + 0.129 * sin(b) + 0.018 * cos(a) * cos(b),
        )
    )


grid(21, 51, lambda t, v: (pate(t, v), H, (t, v)), rust)
for i in range(10):
    tube(lambda t: pate(0.929 * t, i / 10), 0.0026, H, copper, 19, 5)
    for u in [0.078, 0.721]:
        bead(pate(u, i / 10, 0.002), 0.005, H, brass)
for u in [0.006, 0.128, 0.826]:
    tube(lambda v: pate(u, v), 0.0037, H, oxide, 41)
for s in sides:
    l = head + V((0.057 * s, -0.135, -0.001))
    r = 0.052 if s < 0 else 0.029
    oval(l - 0.027 * F, 0.998 * r * X, 0.054 * F, 0.998 * r * Z, iron, H, 25, 13)
    oval(l, r * X, 0.031 * F, r * Z, cloud, H, 31, 17)
    for j in range(3):
        ring(
            l + (0.011 - 0.017 * j) * F,
            r * X,
            r * Z,
            0.005,
            H,
            brass if j < 1 else copper,
            35,
            7,
        )
    for j in range(8):
        p = l + r * (X * cos(j * pi / 4) + Z * sin(j * pi / 4))
        bead(p, 0.0051, H, iron)
        bead(p + 0.007 * F, 0.0027, H, edge)
    bead(l + 0.027 * F - 0.291 * r * X + 0.291 * r * Z, 0.0029, H, pearl)
    for j in range(3):
        arc(
            [
                l + s * 0.91 * r * X - 0.018 * j * F,
                head + 0.124 * s * X + 0.097 * F - 0.021 * j * Z,
                head + 0.107 * s * X - 0.023 * F - 0.039 * j * Z,
                head + 0.069 * s * X + 0.11 * Y,
            ],
            0.0031,
            H,
            brass if j == 1 else tar,
            27,
        )
    for j in range(79):
        a = rand(0.021, 1.451)
        p = head + 0.084 * s * X + 0.015 * Y - 0.091 * sin(a) * Z
        h = V((s * rand(0.036, 0.097), rand(-0.026, 0.113), rand(-0.063, 0.026)))
        tube(
            lambda u: p
            + u * h
            + sin(u * 8 + a * 9) * 0.009 * Z
            + 0.008 * cos(u * 7) * F,
            lambda t: 0.0027 * (1 - t**0.491),
            H,
            wire if j % 3 else hemp,
            12,
            4,
        )
    for j in range(92):
        z = rand(-261, -204)
        x = s * rand(2, 95)
        p = facepos(x, z, 1)
        arc(
            [p, p + 0.006 * F - 0.006 * Z, p + 0.004 * F - rand(0.005, 0.017) * Z],
            lambda t: 0.00098 * (1 - 0.94 * t),
            H,
            wire if j % 3 == 1 else whisker,
            4,
            4,
        )
    for j in range(4):
        tube(
            lambda t: facepos(
                s * (43 + 52 * t + 7 * j + 4 * sin(t * 6)),
                -101 - t * (91 - 9 * j) + j * 3,
                1,
            ),
            lambda t: 0.00083 * sin(pi * t),
            H,
            skin if j != 1 else blush,
            11,
            4,
        )
arc(
    [
        head - 0.025 * X + 0.135 * F,
        head + 0.018 * Z + 0.15 * F,
        head + 0.028 * X + 0.135 * F,
    ],
    0.005,
    H,
    brass,
)
oval(head - 0.154 * Z + 0.037 * Y, 0.076 * X, 0.082 * Y, 0.135 * Z, skin, torso, 23, 14)
for s in sides:
    for j in range(4):
        arc(
            [
                head + 0.064 * s * X - 0.008 * F - 0.071 * Z,
                head + 0.044 * s * X + 0.032 * F - 0.153 * Z,
                head + 0.021 * s * X + 0.029 * F - 0.242 * Z + 0.008 * j * X,
            ],
            0.0036,
            torso,
            skin,
        )
for i in range(42):
    p = pate(rand(0.013, 0.449), rand(-0.177, 0.25), 0.0019)
    oval(
        p,
        rand(0.001, 0.006) * X,
        0.0016 * F,
        rand(0.001, 0.004) * Z,
        oxide if i % 2 else iron,
        H,
        5,
        4,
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
        uv(441 + 44 * sin(tau * v), 731 - 346 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(397 + 55 * t, 291 + 15 * v)),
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


# Ragged open-sided surgical apron. Mending varies by patch. The front
# and rear hems follow the corresponding thighs on the turn.
def dress(t, v, extra=0):
    a = tau * v
    r = (
        0.245
        + 0.119 * t
        + 0.018 * cos(14 * a + t * 2)
        + 0.013 * sin(29 * a + t * 4)
        + extra
    )
    return V(
        (
            r * sin(a),
            -(r - 0.019) * cos(a) + 0.052 * t,
            1.184
            - 0.579 * t
            - 0.082 * t * sin(3 * a)
            - 0.015 * t * cos(23 * a)
            + 0.023 * t * sin(a * 37),
        )
    )


def apron(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.481) * ease(abs(sin(tau * v)) * 3.5),
    )


grid(
    33,
    116,
    lambda t, v: (dress(t, v), apron(t, v), uv(417 + 92 * sin(tau * v), 578 + 234 * t)),
    panel,
)
for i in range(138):
    v = i / 138
    tube(
        lambda t: dress(0.981 + 0.109 * t, v + 0.002 * sin(t * 7), 0.004),
        lambda t: 0.0041 * (1 - t),
        apron(1, v),
        straw if i % 3 else dark,
        6,
        4,
    )
for u, v in [(0.181, 0.043), (0.563, 0.892), (0.327, 0.443), (0.661, 0.602)]:

    def patch(t, q):
        return dress(u + 0.209 * t, v + 0.062 * q, 0.012)

    grid(
        13,
        11,
        lambda t, q: (patch(t, q), apron(u + 0.209 * t, v + 0.062 * q), (t, q)),
        leather,
    )
    for j in range(8):
        t = j / 8
        for a in [0, 1]:
            for x, y, dx, dy in [(t, a, 0.031, 0.063), (a, t, 0.069, 0.023)]:
                arc(
                    [patch(x + s * dx, y + s * dy) for s in sides],
                    0.0022,
                    apron(u + 0.209 * x, v + 0.062 * y),
                    hemp,
                    5,
                    4,
                )
for i in range(11):
    v = rand(0.038, 0.094)
    length = rand(0.029, 0.501)
    tube(
        lambda t: dress(0.406 + t * length, v + 0.002 * cos(8 * t), 0.017),
        lambda t: 0.006 * (1 - t**1.51),
        lambda t: apron(0.406 + t * length, v),
        wound,
        16,
        5,
    )
for j in range(3):
    t = 0.214 + 0.027 * j
    tube(lambda v: jerkin(t, v * tau, 0.015), 0.023, jw(t), leather, 69)
buckle(jerkin(0.226, -0.419, 0.046), 0.21, waist, 0.034)
# The leather carry sling is continuous. The reverse is polished where
# it has moved against the spine for a winter of unfilled shifts.
for side in [-1, 1]:

    def strap(t, v):
        a = 1.164 - 2.181 * t + 0.379 * (v - 0.5)
        if side < 0:
            a = pi - a
        return jerkin(0.253 + 0.635 * t, a, 0.046 + 0.011 * sin(v * pi))

    def belt(t):
        return jw(0.253 + 0.635 * t)

    grid(45, 11, lambda t, v: (strap(t, v), belt(t), (v, t)), cherry)
    for i in [0, 1]:
        tube(lambda t: strap(t, i), 0.006, belt, leather, 41)
        for j in range(21):
            bead(
                strap((j + 0.2) / 21, i * 0.873 + 0.063),
                0.0039,
                belt((j + 0.2) / 21),
                copper,
            )
    if side > 0:
        buckle(strap(0.638, 0.5) + 0.008 * F, 0.521, torso, 0.047)
for i in range(4):
    arc(
        [
            V((-0.174 + i * 0.023, -0.149, 1.682)),
            V((-0.216 + i * 0.023, -0.043, 1.743)),
            V((-0.168 + i * 0.023, 0.118, 1.689)),
        ],
        0.019,
        torso,
        cherry,
    )
hosepts = [
    V(q)
    for q in [
        (-0.214, -0.032, 1.691),
        (-0.193, -0.208, 1.534),
        (-0.261, -0.232, 1.369),
        (-0.293, -0.081, 1.214),
        (-0.211, -0.209, 1.114),
    ]
]
tube(
    lambda t: path(hosepts, t),
    lambda t: 0.014 + 0.0029 * sin(tau * 32 * t),
    lambda t: mix("Chest", "Root", ease(t)),
    tar,
    132,
    10,
)
w = group("Sling")
oval(bag - 0.101 * Z, 0.104 * X, 0.119 * Y, 0.216 * Z, cherry, w, 21, 17)
for j in [0, 1, 2]:
    p = bag + 0.047 * (j - 1) * X + 0.096 * F
    arc([p - 0.18 * Z, p + 0.061 * Z], 0.017, w, iron)
    bead(p + 0.067 * Z, 0.021, w, oxide)
    arc([p - 0.022 * Z, p - 0.151 * Z + 0.027 * F], 0.026, w, cherry)
buckle(bag + 0.163 * F - 0.101 * Z, 0.091, w, 0.031)
for j in [0, 1]:
    p = V((-0.179 - 0.053 * j, -0.235, 1.099))
    ring(p, 0.022 * X, 0.023 * Z, 0.004, waist, edge, 19)
    arc(
        [
            p - 0.023 * Z,
            p - 0.118 * Z + (0.026 if j else -0.026) * X,
            p - 0.237 * Z + (0.044 if j else -0.044) * X,
        ],
        0.0041,
        waist,
        iron,
    )
# Saddle inserts meet the front strap and the polished back. The leather
# is tacked down into bosses rather than floating across the clavicle.
for side in sides:
    a = 1.164 - 2.181 * 0.888 + 0.379 * 0.5
    p = jerkin(0.835, a if side > 0 else pi - a, 0.048)
    t = V((-0.169, -0.126 if side > 0 else 0.107, 1.685))
    arc([t, p], 0.047, torso, cherry, 9, 9)
    for j in range(3):
        bead(t.lerp(p, 0.216 * j + 0.174) + side * 0.048 * F, 0.009, torso, brass)
for j in range(2):
    tube(
        lambda v: jerkin(0.931 + j * 0.041, tau * v, 0.017),
        0.013,
        torso,
        leather if j else oxide,
        51,
        7,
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
        (
            [0.117, 0.113, 0.113, 0.102, 0.084, 0.078, 0.063, 0.052, 0.053]
            if s < 0
            else [0.112, 0.113, 0.101, 0.09, 0.057, 0.033, 0.025, 0.019, 0.029]
        ),
        lambda u, v: uv(231 + 16 * sin(tau * v), 1031 + 243 * u),
    )
    for i in [] if s > 0 else [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.006, lw(i), tar, 32)
    for i in [] if s > 0 else [0.712, 0.877]:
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1412 - 64 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (319, 1371))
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
    if s < 0:
        sleeve, sw = limb(
            a,
            k,
            h,
            upper,
            lower,
            [0.084, 0.091, 0.097, 0.092, 0.087, 0.059, 0.051, 0.041, 0.038],
            lambda t, v: uv(267 + 13 * sin(v * tau), 257 + t * 138),
        )
        for j in range(5):
            t = 0.74 + 0.048 * j
            tube(
                lambda v: sleeve(t + 0.021 * sin(v * tau + j * 0.421), v),
                0.009,
                sw(t),
                linen if j != 2 else wound,
                27,
                6,
            )
        textile(a, 0.105 * X, 0.109 * Y, 0.109 * Z, group(upper), (319, 298))
        oval(h, 0.061 * X, 0.047 * F, 0.068 * Z, skin, group("Hand.-1"))
        for j in range(4):
            p = grip + (0.046 - 0.029 * j) * Z
            points = [
                p - 0.063 * X - 0.039 * F,
                p - 0.069 * X + 0.011 * F,
                p - 0.04 * X + 0.042 * F,
                p + 0.021 * X + 0.043 * F,
                p + 0.041 * X + 0.029 * F,
            ]
            arc(points, lambda t: 0.016 - 0.004 * t, group("Hand.-1"), skin, 14, 7)
            for r in points[1:-1]:
                bead(r, 0.014, group("Hand.-1"), skin)
            oval(
                points[-1] + 0.009 * F,
                0.009 * X,
                0.004 * F,
                0.008 * Z,
                blush,
                group("Hand.-1"),
                9,
                6,
            )
        arc(
            [
                h + 0.041 * X - 0.021 * Z,
                h + 0.07 * X - 0.013 * Z,
                grip + 0.063 * X + 0.034 * Z,
                grip + 0.032 * X + 0.058 * Z + 0.019 * F,
            ],
            0.016,
            group("Thumb.-1"),
            skin,
            11,
        )
    else:
        for j in range(3):
            ring(
                a - 0.019 * j * Z,
                0.095 * X,
                0.093 * Y,
                0.009,
                group(upper),
                rust if j != 1 else iron,
                24,
                6,
            )
        for j in range(7):
            bead(
                a + 0.095 * (sin(j * 0.4) * X + cos(j * 0.4) * F) - 0.019 * Z,
                0.009,
                group(upper),
                brass,
            )
        # A hard socket in the thigh and two irregularly wrapped wire cages.
        # The exposed struts stop at hinges to preserve daylight at the joints.
        oval(a, 0.093 * X, 0.092 * Y, 0.091 * Z, skin, group(upper))
        for i in range(7):
            u = rand(0.008, 0.081)
            v = rand(0.08, 1.41)
            span = rand(0.479, 1.249)
            tube(
                lambda t: a
                + 0.093
                * V(
                    (
                        sin(v + 0.11 * sin(t * 7)) * cos(0.987 - t * span),
                        -cos(v + 0.11 * sin(t * 7)) * cos(0.987 - t * span),
                        sin(0.987 - t * span),
                    )
                ),
                lambda t: 0.0041 * (0.877 + 0.196 * sin(t * 19)) * (1 - t**0.653),
                group(upper),
                wound,
                18,
                5,
            )
        for start, end, w, rad in [
            (legs[1][1], legs[1][2], group("Shin.1"), 0.081),
            (a, k, group(upper), 0.067),
            (k, h, group(lower), 0.051),
        ]:
            d = (end - start).normalized()
            side = d.cross(Y).normalized()
            out = side.cross(d).normalized()

            def armature(t, v):
                return start.lerp(end, t) + rad * (1.116 - 0.481 * t) * (
                    side * cos(v * tau) + out * sin(v * tau)
                )

            bead(start, rad * 1.027, w, iron)
            bead(start + rad * side, 0.027, w, copper)
            if rad > 0.08:
                tube(
                    lambda t: start.lerp(end, t),
                    lambda t: rad * (0.99 - 0.581 * t),
                    w,
                    oxide,
                    18,
                    17,
                )
            for i in range(6):
                tube(
                    lambda t: armature(t, i / 6),
                    0.009,
                    w,
                    brass if i % 2 else rust,
                    11,
                    6,
                )
            for t in [0.096, 0.217, 0.816, 0.917]:
                ring(
                    start.lerp(end, t),
                    rad * (1.116 - 0.481 * t) * side,
                    rad * (1.116 - 0.481 * t) * out,
                    0.009,
                    w,
                    oxide,
                    21,
                    6,
                )
            grid(4, 27, lambda t, v: (armature(0.094 + 0.128 * t, v), w, (v, t)), iron)
            for j in range(9):
                bead(armature(0.131, j / 9), 0.0061, w, brass)
            if rad < 0.08:
                for j in range(6):
                    tube(
                        lambda v: armature(0.318 + 0.031 * j + 0.033 * cos(v * tau), v),
                        0.014,
                        w,
                        linen if j not in [1, 4] else wound,
                        24,
                        6,
                    )
        w = group("Hand.1")
        bead(h, 0.037, w, iron)
        for j in range(5):
            k = j - 2
            q = h + 0.027 * k * X - 0.098 * Z + 0.029 * F
            points = [
                h + 0.013 * k * X,
                q,
                q + V((0.008 * k, 0.019, -0.077)),
                q + V((0.009 * k, -0.016, -0.136)),
                q + V((0.009 * k, -0.057, -0.158)),
            ]
            if not j:
                w = group("Thumb.1")
                points = [
                    h,
                    h - 0.061 * X - 0.054 * F - 0.053 * Z,
                    h - 0.083 * X - 0.094 * Z,
                    h - 0.071 * X + 0.023 * F - 0.117 * Z,
                ]
            else:
                w = group("Hand.1")
            for u, v in zip(points, points[1:]):
                bead(u, 0.017, w, oxide)
                bead(u + 0.015 * F, 0.006, w, iron)
                arc([u, v], 0.012, w, rust, 4, 7)
                arc([u + 0.012 * F, v + 0.012 * F], 0.0031, w, edge, 3, 4)
# Two forged crescents. Closed bevels and a pinned hub catch the fire.
w = group("Wrench")
arc([grip - 1.13 * Z, grip + 0.232 * Z], 0.049, w, iron, 12, 8)
for s in sides:
    arc(
        [grip - 1.13 * Z + 0.039 * s * X, grip + 0.23 * Z + 0.039 * s * X],
        0.011,
        w,
        oxide,
        11,
        7,
    )
    for j in range(11):
        bead(grip + 0.036 * s * X + 0.021 * F + 0.098 * (j - 10) * Z, 0.0071, w, oxide)
for s in sides:
    p = grip + (0.194 if s > 0 else -1.094) * Z
    for i in sides:
        jaw = [
            p + s * Z * z + i * X * x
            for x, z in [
                (0, -0.049),
                (0.018, 0.009),
                (0.073, 0.044),
                (0.101, 0.091),
                (0.104, 0.161),
                (0.076, 0.229),
            ]
        ]

        def forged(t, v):
            a = tau * v
            k = path(jaw, t)
            c = path(jaw, min(1, t + 0.001)) - path(jaw, max(0, t - 0.001))
            r = spline([0.048, 0.054, 0.054, 0.041, 0.029, 0.002], t)
            return k + r * (cos(a) * c.cross(Y).normalized() + 0.88 * sin(a) * F)

        grid(21, 10, lambda t, v: (forged(t, v), w, (t, v)), oxide)
        for v in [0.203, 0.827]:
            tube(lambda t: forged(t, v), 0.0034, w, brass, 18, 4)
        for j in range(6):
            bead(forged(0.176 + 0.091 * j, 0.247), 0.0071, w, rust)
    for j in range(3):
        ring(p - 0.026 * j * s * Z, 0.049 * X, 0.048 * F, 0.008, w, copper)
pin = grip - 0.379 * Z
bead(pin, 0.093, w, rust)
ring(pin + 0.061 * F, 0.069 * X, 0.069 * Z, 0.009, w, brass)
for s in sides:
    arc([pin, pin + 0.132 * s * X], 0.032, w, iron)
    ring(pin + 0.111 * s * X, 0.037 * F, 0.037 * Z, 0.008, w, oxide)
w = group("Cradle")
arc(
    [
        pin + 0.088 * F - 0.039 * X,
        pin + 0.103 * F - 0.026 * Z,
        pin + 0.088 * F + 0.039 * X,
    ],
    0.011,
    w,
    edge,
)
for i in range(5):
    bead(pin + 0.097 * F + 0.016 * (i - 2) * X, 0.0063, w, brass)

mesh.finish("The winter cradle")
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
        0.019
        + 0.053 * breath
        + 0.117 * step * cos(p)
        - 0.234 * inhale
        + 0.332 * vent
        - 0.173 * hit
        + 0.181 * trace,
    ) @ Q(
        X,
        0.036
        + 0.029 * cos(p)
        + 0.047 * step
        - 0.126 * inhale
        + 0.168 * vent
        - 0.161 * hit
        + 0.116 * back
        + 0.331 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Y,
            0.083
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.017
            + 0.041 * cos(p)
            + 0.147 * inhale
            - 0.161 * vent
            - 0.213 * trace
            + 0.23 * bow,
        ),
    )
    for s in sides:
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.231 * step * max(0, cos(p) * s)
                - 0.171 * vent
                - 0.079 * hit
                - 0.089 * trace
                - 0.164 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.013 * breath
                + 0.016 * step * cos(p)
                - 0.033 * inhale
                + 0.171 * vent * (s > 0)
                + 0.031 * hit
                - 0.054 * trace
                + 0.036 * bow,
            ),
        )
    key(
        "Cradle",
        Q(
            Y,
            0.461 * sin(p + 0.631)
            + 0.136 * step
            + 0.531 * inhale
            - 0.697 * vent
            + 0.278 * hit
            + 0.649 * trace
            - 0.309 * bow,
        ),
    )
    key(
        "Sling",
        Q(
            X,
            0.026
            + 0.069 * breath
            + 0.209 * step * cos(p)
            - 0.117 * inhale
            + 0.223 * vent
            - 0.104 * hit
            + 0.094 * trace
            - 0.077 * bow,
        ),
    )
    key(
        "Wrench",
        Q(
            Y,
            0.019 * breath
            + 0.018 * step
            - 0.072 * inhale
            + 0.066 * vent
            + 0.036 * hit
            - 0.044 * trace,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.063
                    - 0.042 * breath
                    + 0.066 * step * cos(p)
                    - 0.227 * inhale
                    + 0.091 * vent
                    + 0.039 * hit
                    - 0.031 * trace,
                )
                @ Q(
                    Y,
                    0.024
                    + 0.037 * breath
                    + 0.071 * step
                    - 0.173 * inhale
                    - 0.14 * vent
                    + 0.122 * hit
                    + 0.076 * trace
                    + 0.36 * bow,
                )
                @ Q(
                    X,
                    -0.036
                    + 0.054 * cos(p)
                    + 0.224 * step * cos(p)
                    + 0.316 * inhale
                    - 1.463 * vent
                    - 0.189 * recover
                    - 0.389 * hit
                    + 0.108 * listen
                    - 0.135 * trace
                    - 0.53 * kneel,
                )
            )
            target = h + V(
                (
                    -0.026 * breath
                    - 0.037 * step
                    - 0.131 * inhale
                    + 0.221 * vent
                    - 0.069 * hit
                    - 0.049 * trace
                    - 0.121 * kneel,
                    -0.044 * breath
                    - 0.137 * step * cos(p)
                    + 0.219 * inhale
                    - 0.494 * vent
                    - 0.113 * hit
                    - 0.121 * trace
                    - 0.097 * bow,
                    0.064
                    + 0.019 * cos(p)
                    - 0.031 * step
                    + 0.121 * inhale
                    - 0.19 * vent
                    + 0.064 * hit
                    + 0.161 * trace
                    + 0.037 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                -0.029
                + 0.059 * breath
                - 0.066 * step * cos(p)
                - 0.263 * inhale
                + 0.186 * vent
                - 0.431 * hit
                - 0.267 * listen,
            ) @ Q(
                X,
                -0.057
                + 0.024 * breath
                - 0.314 * step * cos(p)
                - 0.66 * inhale
                + 0.419 * vent
                + 0.229 * hit
                - 1.124 * trace
                - 0.091 * kneel,
            )
            target = h + V(
                (
                    0.043 * breath
                    + 0.036 * step
                    - 0.244 * inhale
                    + 0.21 * vent
                    - 0.019 * hit
                    - 0.487 * trace
                    + 0.171 * bow,
                    -0.056 * breath
                    + 0.157 * step * cos(p)
                    - 0.268 * inhale
                    + 0.446 * vent
                    + 0.048 * hit
                    - 0.223 * trace
                    + 0.071 * bow,
                    0.053
                    + 0.046 * cos(p)
                    + 0.043 * step
                    + 0.428 * inhale
                    + 0.161 * vent
                    + 0.239 * hit
                    + 0.489 * trace
                    + 0.138 * bow,
                )
            )
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.006
        )
        top, bottom, slide = solve(
            a, k, h, start, target, 0.421 * s * X + 0.637 * Y - 0.781 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
