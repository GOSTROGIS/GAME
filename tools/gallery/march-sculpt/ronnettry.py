"""Ronnet Try • Council carter. Blender 4.3 -- model.glb."""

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
    "Ronnet Try", bpy.data.armatures.new("Keepers of the White Wells")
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
rng = random.Random(41756)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.031, 1.928))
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
    wrist = V((0.417 * s, -0.428 - 0.057 * s, 1.397 - 0.094 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
grip = arms[-1][2] - 0.049 * Z + 0.039 * F
cap = grip + 0.391 * Z - 0.137 * X
joint("Crook", grip, cap, "Hand.-1")
joint("Bucket", cap, cap - 0.324 * Z, "Crook")
joint("Drape", chest + 0.247 * X + 0.416 * Z, chest + 0.284 * X - 0.276 * Z, "Chest")
for j in range(3):
    p = chest + 0.189 * (j - 1) * X + (0.273 - 0.051 * abs(j - 1)) * F
    joint(f"Purse.{j}", p, p - 0.241 * Z, "Root")
stone = arms[1][2] + 0.119 * F + 0.082 * Z
joint("Stone", stone, stone + 0.107 * F, "Hand.1")

mesh.sculpt()
panel = mesh.front = paint(
    "Carter’s brocade",
    Path(__file__).resolve().parents[3] / "site/factions/white_wells/ronnet_try.png",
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
mm = 0.000554


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 116, -92, 112),
    (-207, 148, -79, 149),
    (-173, 161, -49, 175),
    (-121, 177, -24, 195),
    (-79, 181, -13, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the carter’s full cheeks and downcast expression.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 7 * g(x - 131, z + 123, 39, 46)
    f += 23 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 49 * g(x, z + 32, 31, 52)
        + 39 * g(x, z + 89, 41, 34)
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


# Fit a separate complexion atlas to Ronnet. Fine pores and liver spots wrap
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
    - 0.269 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
# Rust-red freckles cluster below the lip of the brass cup and across the
# bridge. Compensate for the narrower lateral UV span over the temples.
for j in range(819):
    i = rng.randrange(8, W - 8)
    k = rng.randrange(int(0.63 * D), D - 12) if j % 4 else rng.randrange(132, 241)
    r = rand(1.16, 3.29)
    dx = rand(1.128, 1.594) if abs(x[k, i]) < 119 else rand(0.83, 1.17)
    yv, xv = np.mgrid[-5:6, -7:8]
    stain = np.clip(1.53 - ((xv / dx) ** 2 + yv**2) / r**2, 0, 1)
    tone[k - 5 : k + 6, i - 7 : i + 8] *= 1 - stain * rand(0.093, 0.421)

for j in range(171):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.481 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.479, 0.334, 0.239]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ronnet • cheeks", width=W, height=D)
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


grid(116, 129, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Caravan lamp", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Moonrise", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-8.9 + 22 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.468 - s * 0.021, 0.447)
    for r, d, m in [
        (0.0098, 0.00241, eye),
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
        x = 16 + i * 3.58
        z = 48 - 29 * (i / 33) ** 1.83 + 8 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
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
        - 13 * abs(2 * u - 1) ** 2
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
rgba[:, :, :3] = np.array([0.397, 0.261, 0.189]) + grad * np.array(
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
# A little brass measure worn upside down. The ear of the measure stands
# clear of the skull on the high side of a hammered lip.
cup = finish("Measuring brass", (0.357, 0.191, 0.063), 0.826, 0.272)
chalk = finish("White well", (0.543, 0.491, 0.427), 0.137, 0.413)
felt = finish("Orchard felt", (0.021, 0.027, 0.026), rough=0.872)
salt = finish("Salt crust", (0.324, 0.268, 0.213), rough=0.867)
stain = finish("Tanned leather", (0.127, 0.059, 0.026), rough=0.839)
q = Q(Y, -0.147)
p = head + 0.141 * Z + 0.014 * X


def cupR(t):
    return spline([0.071, 0.068, 0.061, 0.056, 0.055, 0.052, 0.001], t)


def rim(t, v):
    return p + q @ (
        (0.074 * t + 0.0018 * sin(v * 41)) * Z
        + cupR(t) * (X * cos(v * tau) + Y * sin(v * tau))
    )


grid(17, 31, lambda t, v: (rim(t, v), H, (v, t)), cup)
for t in [0, 0.049, 0.679, 0.751]:
    tube(lambda v: rim(t, v), 0.003, H, copper if t < 0.44 else brass, 31, 6)
ring(
    p + q @ (0.083 * X + 0.024 * Z),
    q @ (0.023 * X),
    q @ (0.019 * Z),
    0.0041,
    H,
    cup,
    23,
    7,
)
for j in range(19):
    bead(rim(0.122, j / 19), 0.0024, H, patina)
for s in sides:
    # Drooping moustache, rain lines and salt collected in the beard.
    for i in range(76):
        x = rand(0.5, 74)
        p = facepos(s * x, -118 + rand(-14, 4), 2.3)
        tip = pt(s * (71 + 0.419 * x), -231 + rand(-11, 18), -179 - rand(-14, 22))
        arc(
            [p, p + 0.017 * F - 0.007 * Z, p.lerp(tip, 0.651) + 0.011 * F, tip],
            lambda t: 0.0047 * (1.026 - t),
            H,
            rng.choice([wood, whisker, wood, hair, tar]),
            11,
            5,
        )
    for i in range(4):
        tube(
            lambda t: facepos(
                s * (71 + 73 * t),
                -26 + 8 * i - 13 * sin(t * pi) + 11 * t * (i - 2),
                0.871,
            ),
            lambda t: 0.00057 * sin(t * pi),
            H,
            blush,
            15,
            4,
        )
    for j in range(63):
        z = rand(-266, -174)
        x = s * section(z)[0] * rand(0.071, 0.938)
        if z > -204 and abs(x) < 79:
            continue
        p = facepos(x, z, 1.04)
        arc(
            [
                p,
                p + 0.0021 * F - 0.004 * Z,
                p + 0.003 * F + rand(-0.003, 0.003) * X - rand(0.006, 0.011) * Z,
            ],
            lambda t: 0.0016 * (1.061 - t),
            H,
            rng.choice([whisker, wood, whisker]),
            5,
            4,
        )
for j in range(4):
    tube(
        lambda t: facepos(
            213 * (t - 0.5), 71 + 17 * j + 7 * sin(7 * t) + 4 * cos(16 * t), 0.82
        ),
        lambda t: 0.00069 * sin(pi * t),
        H,
        blush,
        22,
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
        uv(364 + 21 * sin(tau * v), 424 - 74 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(216 + 77 * t, 539 + 21 * v)),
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


# Embroidered teal robe, backed with a faded yellow wrap.
def gown(t, v):
    a = tau * v
    r = 0.244 + 0.144 * t + 0.021 * sin(a * 17 - 3 * t) + 0.013 * sin(24 * a + t)
    return V(
        (
            r * sin(a),
            -r * cos(a) + 0.061 * t,
            1.219 - 0.657 * t + 0.043 * t * cos(5 * a) + 0.017 * t * sin(29 * a),
        )
    )


def gw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.483) * ease(3.5 * abs(sin(tau * v))),
    )


grid(
    37,
    93,
    lambda t, v: (gown(t, v), gw(t, v), uv(227 + 71 * sin(tau * v), 859 + 189 * t)),
    panel,
)
for i in [0, 1]:
    tube(
        lambda v: gown(0.923 + 0.048 * i, v),
        0.0046,
        lambda v: gw(1, v),
        straw if i else felt,
        161,
        5,
    )
for i in range(24):
    a = i / 24

    def branch(t, v):
        b = a + v
        return gown(t, b) + 0.007 * (sin(tau * b) * X + cos(tau * b) * F)

    tube(
        lambda t: branch(0.571 + 0.356 * t, 0.006 * sin(3 * t)),
        0.0037,
        gw(0.699, a),
        straw,
        15,
        4,
    )
    for j in range(4):
        s = 1 if j % 2 else -1
        t = 0.641 + j * 0.063
        arc(
            [
                branch(t, 0.003),
                branch(t - 0.021, 0.011 * s),
                branch(t - 0.087, 0.016 * s),
            ],
            lambda u: 0.0067 * sin(pi * u),
            gw(t, a),
            straw,
            9,
            4,
        )
# Deep pleats break at the shoulder blades. Weighted front and back use
# the same seam. The saltstiff hem is free to trail behind his stride.
for s in sides:

    def wrap(t, v):
        a = pi * v
        q = V((s * (0.161 + 0.169 * sin(a)), 0.014 - 0.247 * cos(a), 1.693))
        k = q + V(
            (
                s * (0.061 + 0.033 * cos(v * 21 + 2 * t)),
                0.122 + 0.251 * v,
                -(1.147 + 0.131 * sin(v * pi)),
            )
        )
        r = q.lerp(k, t)
        r += V(
            (
                s * 0.018 * cos(a * 11 + 4 * t),
                0.019 * sin(53 * v + t * 3),
                0.029 * cos(9 * a) + 0.013 * cos(88 * v),
            )
        )
        r.x -= s * (0.041 + 0.061 * v) * (1 - t) ** 4
        r.y += 0.039 * t * sin(9 * t)
        return r

    def ww(t):
        return mix("Chest", "Drape", ease((t - 0.17) / 0.417))

    grid(
        46,
        72,
        lambda t, v: (
            wrap(t, v),
            ww(t),
            uv((482 if s == 1 else 192) + v * 81, (246 if s == 1 else 893) + 119 * t),
        ),
        panel,
    )
    for i in [0, 1]:
        tube(lambda t: wrap(t, i), 0.007, ww, straw if s == 1 else felt, 41)
    for j in range(34):
        v = rand(0, 1)
        p = wrap(1, v)
        arc(
            [p, p + 0.014 * Y - 0.043 * Z, p - 0.092 * Z + 0.011 * X],
            lambda t: 0.0041 * (1 - t),
            ww(1),
            straw if s == 1 else felt,
            7,
            4,
        )
    # Shoulder folds and toggles.
    for j in range(3):
        p = V((s * (0.153 + 0.034 * j), 0.026, 1.681 - 0.037 * j))
        textile(
            p,
            0.151 * X,
            0.213 * Y,
            0.069 * Z,
            torso,
            (549, 306) if s > 0 else (249, 296),
        )
    for j in range(3):
        if s < 0:
            continue
        t = 0.41 + 0.123 * j
        leather_band(
            lambda u, d: jerkin(t + d, 0.991 * (u - 0.5), 0.029), lambda t: torso, 0.026
        )
        buckle(jerkin(t, 0.071, 0.042), 0.057, torso, 0.014)
# String of water chits, pierced wheel and the keeper's purses.
p = V((-0.093, -0.237, 1.681))
for j in range(2):
    ring(p, (0.061 - 0.013 * j) * X, (0.061 - 0.013 * j) * Z, 0.005, torso, cup, 27)
for i in range(8):
    arc(
        [p, p + 0.056 * (X * cos(i * pi / 4) + Z * sin(i * pi / 4))],
        0.0031,
        torso,
        patina,
    )
bead(p, 0.014, torso, cup)


def necklace(t):
    return V(
        (-0.171 + 0.306 * t, -0.174 - 0.117 * sin(t * pi), 1.627 - 0.249 * sin(pi * t))
    )


tube(necklace, 0.007, torso, wood, 26)
for j in range(13):
    p = necklace(j / 12)
    oval(p, 0.024 * X, 0.019 * F, 0.028 * Z, chalk if j % 4 else salt, torso, 11, 7)
leather_band(lambda t, d: jerkin(0.286 + d, tau * t, 0.063), lambda t: waist, 0.079)
buckle(jerkin(0.286, 0.08, 0.083), 0.089, waist, 0.053)
for j in range(3):
    w = group(f"Purse.{j}")
    c = chest + 0.189 * (j - 1) * X + (0.273 - 0.051 * abs(j - 1)) * F
    p = c + 0.056 * F - (0.197 + 0.059 * (j == 1)) * Z
    for side in sides:
        arc(
            [
                c + 0.014 * side * X,
                p + 0.071 * X * side + 0.087 * Z,
                p + 0.091 * X * side,
            ],
            0.012,
            w,
            leather,
        )

    def bag(t, v):
        r = spline([0.011, 0.084, 0.097, 0.081, 0.074, 0.081], t) + 0.004 * sin(
            17 * tau * v + 5 * t
        )
        return p + (0.214 * t - 0.178) * Z + r * (sin(tau * v) * X + cos(tau * v) * Y)

    grid(23, 28, lambda t, v: (bag(t, v), w, uv(151 + 71 * v, 814 - 143 * t)), panel)
    for t in [0.751, 0.789, 0.968]:
        tube(lambda v: bag(t, v), 0.005, w, wood if t < 0.9 else brass, 29)
    for k in range(7):
        a = tau * k / 7
        oval(
            p + 0.047 * (X * cos(a) + Y * sin(a)) + 0.034 * Z,
            0.023 * X,
            0.021 * F,
            rand(0.021, 0.033) * Z,
            chalk if k % 3 else salt,
            w,
            11,
            7,
        )
    oval(p + 0.047 * Z, 0.029 * X, 0.026 * F, 0.024 * Z, chalk, w)


def rear(t, v):
    r = t * 0.079
    return V(
        (
            (0.322 + r) * (2 * v - 1),
            0.281 + 0.339 * t + 0.013 * cos(31 * v + 4 * t) + 0.031 * sin(7 * v),
            1.701 - 1.203 * t + 0.023 * sin(41 * v),
        )
    )


grid(34, 56, lambda t, v: (rear(t, v), ww(t), uv(568 + v * 65, 244 + t * 109)), panel)
for i in range(3):
    tube(
        lambda v: rear(0.931 + 0.023 * i, v), 0.006, ww(1), wood if i != 1 else pale, 81
    )
# A padded collar sits between the loop of chits and the neck seam.
for i in range(4):
    tube(
        lambda t: V(
            (
                0.139 * sin(t * tau),
                -0.033 - 0.124 * cos(t * tau),
                1.692 + 0.024 * i - 0.046 * cos(t * tau) + 0.012 * sin(t * 17 + i),
            )
        ),
        0.029,
        torso,
        panel,
        51,
        8,
        sampled(239, 283, 31, 11),
    )
    tube(
        lambda t: V(
            (
                0.168 * sin(t * tau),
                -0.033 - 0.153 * cos(t * tau),
                1.692 + 0.024 * i - 0.046 * cos(t * tau) + 0.012 * sin(t * 17 + i),
            )
        ),
        0.0026,
        torso,
        straw,
        57,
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 978 + 365 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1441 - 69 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (203, 1411))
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
        [0.089, 0.098, 0.094, 0.078, 0.084, 0.077, 0.073, 0.062, 0.039],
        lambda u, v: uv(
            581 + 58 * sin(tau * v),
            363 + 81 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (519, 271))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(589, 411 if i < 0.55 else 465, 14, 17),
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
# A thick glove closes over the shaft. His free palm cups a single chit,
# which may leave it only when the line of white stones begins to move.
for s in sides:
    a, k, h = arms[s]
    w = group(f"Hand.{s}")
    oval(h, 0.043 * X, 0.049 * F, 0.039 * Z, leather, w, 17, 12)
    if s < 0:
        oval(h - 0.026 * Z, 0.053 * X, 0.051 * F, 0.067 * Z, leather, w)
    else:
        oval(h + 0.059 * F, 0.059 * X, 0.089 * F, 0.029 * Z, leather, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.036 - 0.024 * j) * Z
            u = [
                p - 0.046 * X - 0.034 * F,
                p - 0.051 * X + 0.011 * F,
                p - 0.026 * X + 0.037 * F,
                p + 0.014 * X + 0.038 * F,
                p + 0.027 * X + 0.023 * F,
            ]
        else:
            p = h + 0.027 * (j - 1.5) * X
            u = [
                p + 0.061 * F,
                p + 0.117 * F,
                p + 0.148 * F + 0.011 * Z,
                p + 0.166 * F + 0.039 * Z,
                p + 0.151 * F + 0.047 * Z,
            ]
        arc(u, lambda t: 0.0141 - 0.0046 * t, w, skin, 14, 7)
        arc(u[:3], lambda t: 0.016 - 0.0026 * t, w, leather, 9, 7)
        for q in u[1:-1]:
            bead(q, 0.014, w, skin)
        oval(u[-1] + 0.006 * F, 0.008 * X, 0.0026 * F, 0.008 * Z, blush, w)
    if s < 0:
        u = [
            h + 0.031 * X,
            h + 0.046 * X + 0.041 * F,
            grip + 0.047 * X + 0.021 * Z,
            grip + 0.033 * X + 0.041 * F + 0.008 * Z,
        ]
    else:
        u = [
            h - 0.033 * X,
            h - 0.063 * X + 0.041 * F + 0.034 * Z,
            h - 0.057 * X + 0.086 * F + 0.061 * Z,
            h - 0.031 * X + 0.104 * F + 0.081 * Z,
        ]
    arc(u, lambda t: 0.021 - 0.009 * t, group(f"Thumb.{s}"), skin, 14, 8)
    arc(u[:2], 0.022, group(f"Thumb.{s}"), leather, 8, 7)
w = group("Stone")
oval(stone, 0.043 * X, 0.037 * Y, 0.031 * Z, chalk, w, 21, 12)
for i in range(8):
    a = i * tau / 8
    p = stone + 0.019 * (X * cos(a) + Y * sin(a))
    bead(p + 0.024 * Z, 0.002, w, pearl)
w = group("Crook")
arc(
    [grip - 1.136 * Z, grip + 0.373 * Z],
    lambda t: 0.021 + 0.004 * sin(7 * t),
    w,
    wood,
    21,
    11,
)
for i in [0, 0.086, 1.212, 1.341, 1.421]:
    p = grip + (i - 1.11) * Z
    arc([p, p + 0.081 * Z], lambda t: 0.027 + 0.003 * sin(3 * pi * t), w, iron, 13, 9)
    for j in [0, 1]:
        ring(p + 0.079 * j * Z, 0.031 * X, 0.031 * Y, 0.004, w, brass, 14)


def hook(t):
    return (
        grip
        + 0.371 * Z
        + (0.068 * cos(pi * t) - 0.068) * X
        + 0.104 * sin(pi * t) * Z
        + 0.016 * t * Z
    )


tube(hook, 0.022, w, iron, 29, 9)
for i in range(11):
    bead(hook(i / 10) + 0.021 * F, 0.004, w, brass)
w = group("Bucket")
p = cap
for i in range(3):
    ring(
        p - 0.037 * i * Z,
        0.019 * (X if i % 2 == 1 else Y),
        0.027 * Z,
        0.0055,
        w,
        brass,
        17,
    )
c = p - 0.218 * Z
tube(
    lambda t: c + 0.083 * (X * cos(pi * t) + Z * sin(pi * t)) + 0.044 * Z,
    0.006,
    w,
    cup,
    29,
    6,
)


def pail(t, v):
    r, z = profile(
        [
            (0.002, -0.093),
            (0.096, -0.092),
            (0.083, 0.034),
            (0.089, 0.057),
            (0.079, 0.059),
            (0.071, -0.069),
            (0.001, -0.068),
        ],
        t,
    )
    return c + r * (sin(tau * v) * X + cos(tau * v) * Y) + z * Z


grid(26, 32, lambda t, v: (pail(t, v), w, uv(51 + 77 * v, 371 - 114 * t)), panel)
for t in [0.169, 0.277, 0.444, 0.484]:
    tube(lambda v: pail(t, v), 0.0051, w, cup, 33, 6)
for j in sides:
    bead(c + 0.081 * j * X + 0.043 * Z, 0.012, w, copper)
for j in range(94):
    p = pail(rand(0.171, 0.259), rand(0.001, 0.999))
    bead(p, rand(0.0016, 0.0047), w, salt)

mesh.finish("What the orchard weighs")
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
        + 0.281 * inhale
        - 0.258 * vent
        - 0.173 * hit
        + 0.181 * trace,
    ) @ Q(
        X,
        0.036
        + 0.029 * cos(p)
        + 0.047 * step
        - 0.126 * inhale
        + 0.191 * vent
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
            0.057
            + 0.041 * cos(p)
            + 0.147 * inhale
            - 0.161 * vent
            - 0.213 * trace
            + 0.23 * bow,
        ),
    )
    key(
        "Drape",
        Q(
            X,
            0.053
            + 0.041 * breath
            + 0.169 * step * cos(p)
            + 0.163 * inhale
            - 0.086 * vent
            + 0.196 * hit
            + 0.124 * trace
            - 0.317 * kneel,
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
    for j in range(3):
        key(
            f"Purse.{j}",
            Q(
                X,
                -0.059
                + 0.057 * sin(p - j * 0.611)
                - 0.312 * step * max(0, cos(p + j * 2.11))
                - 0.116 * inhale
                - 0.157 * vent
                + 0.068 * hit
                - 0.196 * trace
                - 0.217 * bow,
            ),
        )
    key(
        "Crook",
        Q(
            X,
            0.027 * sin(p)
            + 0.074 * step * cos(p)
            - 0.113 * inhale
            + 0.093 * vent
            - 0.079 * hit
            + 0.066 * trace,
        ),
    )
    key(
        "Bucket",
        Q(
            X,
            0.119 * sin(p - 0.553)
            + 0.421 * step * cos(p - 0.631)
            - 0.356 * inhale
            + 0.619 * vent
            - 0.279 * hit
            - 0.214 * trace
            + 0.261 * kneel,
        ),
    )
    flight = cue(37, 49, 49.01, 70)
    key(
        "Stone",
        Q(
            X,
            0.149 * sin(p)
            + 0.211 * step
            - 0.163 * inhale
            + 4.841 * flight
            + 0.161 * hit
            - 0.236 * trace,
        ),
        flight * (0.976 * F + 0.116 * Z + 0.057 * X),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.041
                + 0.046 * breath
                - 0.095 * step
                - 0.131 * inhale
                + 0.059 * vent
                + 0.049 * hit
                - 0.033 * trace,
            ) @ Q(
                X,
                0.017
                + 0.039 * breath
                + 0.074 * step * cos(p)
                - 0.19 * inhale
                + 0.143 * vent
                - 0.064 * hit
                + 0.12 * trace
                - 0.069 * kneel,
            )
            target = h + V(
                (
                    -0.016 * breath
                    - 0.041 * step
                    - 0.129 * inhale
                    - 0.096 * vent
                    + 0.041 * hit
                    - 0.019 * trace,
                    -0.044 * breath
                    - 0.121 * step * cos(p)
                    - 0.144 * inhale
                    + 0.174 * vent
                    + 0.039 * hit
                    - 0.156 * trace
                    - 0.063 * bow,
                    0.023 * cos(p)
                    - 0.121 * step
                    + 0.129 * inhale
                    - 0.047 * vent
                    + 0.141 * hit
                    + 0.214 * trace
                    - 0.037 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                -0.087
                + 0.053 * breath
                - 0.119 * step * cos(p)
                - 0.314 * inhale
                + 0.081 * vent
                - 0.251 * hit
                - 0.314 * listen,
            ) @ Q(
                X,
                -0.044
                + 0.038 * breath
                - 0.126 * step * cos(p)
                - 0.344 * inhale
                + 0.046 * vent
                + 0.147 * hit
                + 0.063 * listen
                - 0.066 * kneel,
            )
            target = h + V(
                (
                    0.026 * breath
                    + 0.056 * step
                    + 0.271 * inhale
                    - 0.469 * vent
                    - 0.079 * hit
                    - 0.137 * trace,
                    -0.051 * breath
                    + 0.186 * step * cos(p)
                    + 0.392 * inhale
                    - 0.447 * vent
                    + 0.114 * hit
                    - 0.013 * trace
                    + 0.141 * bow,
                    0.067
                    + 0.023 * cos(p)
                    - 0.162 * step
                    + 0.419 * inhale
                    + 0.117 * vent
                    + 0.116 * hit
                    + 0.209 * trace
                    - 0.163 * bow,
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
