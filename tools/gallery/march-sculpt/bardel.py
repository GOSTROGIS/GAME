"""Bardel Pith • Limb porter. Blender 4.3 -- model.glb."""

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
    "Bardel Pith", bpy.data.armatures.new("The Rivet Hospice")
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
rng = random.Random(816513)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.094, 1.925))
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
    if s == 1:
        elbow = V((0.442, 0.272, 1.612))
        wrist = V((0.378, 0.157, 1.891))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.077 * Z, f"Hand.{s}")


def bar(x):
    return V((x, 0.072, 1.821 - 0.105 * x * x))


handle = arms[-1][2] - 0.067 * Z + 0.022 * F
joint("Maul", handle, handle - 0.736 * Z, "Hand.-1")
joint("Yoke", bar(0), bar(0.762), "Chest")
joint("Bell", bar(-0.684), bar(-0.684) - 0.257 * Z, "Yoke")
joint("Hook", bar(0.696), bar(0.696) - 0.189 * Z, "Yoke")
for s in sides:
    a = bar(0.712 + s * 0.096) - 0.249 * Z
    joint(f"Socket.{s}", a, a - 0.303 * Z, "Hook")
    joint(f"Piston.{s}", a - 0.303 * Z, a - 0.661 * Z, f"Socket.{s}")
joint("Lens", head + 0.071 * Z, head + 0.163 * Z, "Head")

mesh.sculpt()
panel = mesh.front = paint(
    "Cane sack",
    Path(__file__).resolve().parents[3] / "site/factions/brass_ward/bardel_pith.png",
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
    return (x / 453, 1 - y / 680)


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
mm = 0.000561


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 121, -98, 112),
    (-207, 168, -69, 149),
    (-173, 177, -33, 175),
    (-121, 179, -17, 195),
    (-79, 179, -3, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 185, 19, 222),
    (176, 152, 17, 197),
    (234, 117, 27, 156),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the porter’s full cheeks and scarred brow.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 6 * g(x - 132, z + 129, 39, 46)
    f += 21 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 46 * g(x, z + 38, 25, 52)
        + 35 * g(x, z + 85, 35, 34)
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


# Fit a separate complexion atlas to Bardel. Fine pores and liver spots wrap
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
    - 0.394 * dapple(80, 2, 61, 39)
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
tone *= 1 - 0.67 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.574, 0.421, 0.347]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Bardel • cheeks", width=W, height=D)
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


grid(96, 113, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Annealing", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Forge dust", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.5 + 26 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0082, 0.00196, eye if s > 0 else sun),
        (0.0037, 0.0028, sable if s > 0 else spark),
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
    ear = pt(s * 186, -7, -54)
    oval(ear, 0.016 * X, 0.019 * Y, 0.036 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.014, Z * 0.028 + 0.005 * Y, 0.0057, H, skin)
    oval(ear + s * 0.019 * X, 0.002 * X, 0.01 * Y, 0.018 * Z, blush, H)


def mouth(u, v, k):
    x = 156 * (u - 0.5)
    z = (
        -168
        - 4 * abs(2 * u - 1) ** 2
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
rgba[:, :, :3] = np.array([0.476, 0.327, 0.279]) + grad * np.array(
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
silver = finish("Iron filings", (0.108, 0.093, 0.087), rough=0.892)
for s in sides:
    for i in range(73):
        x = rand(-0.061, 0.98)
        z = rand(-265, -218 + 164 * abs(x) ** 1.81)
        w = section(z)[0]
        q = facepos(s * x * w, z, 1.4)
        arc(
            [
                q,
                q + 0.0016 * s * X + 0.003 * F - 0.005 * Z,
                q + 0.0033 * F + rand(-0.004, 0.005) * s * X - rand(0.006, 0.017) * Z,
            ],
            lambda t: 0.0023 * (1.022 - t),
            H,
            rng.choice([hair, soot, hair, silver, tar]),
            6,
            4,
        )
    for i in range(48):
        x = rand(4, 81)
        z = -126 - 26 * (x / 81) ** 2 + rand(-12, 3)
        tube(
            lambda t: facepos(
                s * (x + 28 * t), z - 21 * t - 6 * t * (x / 81), 3 + 11 * sin(t * pi)
            ),
            lambda t: 0.0021 * (1.126 - t),
            H,
            rng.choice([hair, hair, tar, silver]),
            8,
            5,
        )
    for i in range(32):
        x = rand(73, 95)
        z = -159 + rand(-13, 7)
        tube(
            lambda t: facepos(s * (x + 9 * t), z - 54 * t, 2 + 13 * sin(t * pi)),
            lambda t: 0.0026 * (1.1 - t),
            H,
            rng.choice([tar, hair, soot]),
            8,
            5,
        )
    for j in range(3):
        tube(
            lambda t: facepos(
                s * (9 + 99 * t), 86 + 15 * j + 8 * sin(pi * t * 1.32), 0.58
            ),
            lambda t: 0.00064 * sin(pi * t),
            H,
            blush,
            25,
            4,
        )

iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
# Two copper irises. The measuring loupe at the temple racks down independently.
lens = finish("Furnace glass", (0.079, 0.024, 0.004), 0.562, 0.181)
fleck = finish("Dying embers", (0.618, 0.127, 0.016), glow=0.41)
velvet = finish("Claret velvet", (0.123, 0.004, 0.005), rough=0.94)
for s in sides:
    eyeC = pt(s * 93, -244, -2)
    arc(
        [
            eyeC + s * 0.046 * X,
            pt(s * 181, -103, 2),
            pt(s * 195, 29, 19),
            pt(s * 138, 161, 26),
            pt(0, 237, 31),
        ],
        0.014,
        H,
        leather,
    )
    oval(eyeC, 0.052 * X, 0.036 * Y, 0.052 * Z, leather, H, 23, 13)
    for i in range(3):
        c = eyeC + (0.012 + 0.012 * i) * F
        r = 0.049 - 0.004 * i
        ring(c, r * X, r * Z, 0.006, H, [copper, iron, brass][i])
    oval(c, 0.038 * X, 0.014 * Y, 0.038 * Z, lens, H, 27, 14)
    for j in range(3):
        tube(
            lambda t: c
            + (0.011 + j * 0.001) * F
            + (0.024 - j * 0.0021)
            * (X * cos(t * 1.719 + 0.211 * j) + Z * sin(t * 1.719 + 0.211 * j)),
            lambda t: 0.0021 * sin(t * pi),
            H,
            fleck,
            12,
            5,
        )
    bead(c - 0.022 * X + 0.018 * Z + 0.011 * F, 0.004, H, spark)
    for j in range(11):
        bead(
            c + 0.043 * (X * sin(j * tau / 11) + Z * cos(j * tau / 11)) + 0.004 * F,
            0.003,
            H,
            patina,
        )
arc(
    [head + 0.145 * F, head + 0.169 * F + 0.009 * Z, head + 0.152 * F + 0.026 * Z],
    0.007,
    H,
    brass,
)
for s in sides:
    arc([pt(s * 53, -288, 37), pt(s * 22, -259, 41), pt(0, -259, 29)], 0.006, H, brass)


# A row of black sutures passes over the brow into the bald plate.
def scalp(t, dx=0):
    return facepos(
        -13 - 99 * t + 0.058 * 33 * sin(t * 19) + dx,
        44 + 158 * t - 1.6 * sin(47 * t),
        1.29,
    )


tube(scalp, 0.003, H, fold, 34)
for j in range(9):
    t = 0.063 + j * 0.104
    arc(
        [scalp(t - 0.037, -11), scalp(t) + 0.0049 * F, scalp(t + 0.017, 14)],
        0.0014,
        H,
        hair,
        7,
        5,
    )
    bead(scalp(t + 0.017, 14), 0.002, H, scar)
a = pt(181, -31, 56)
b = pt(132, -124, 228)
c = b + 0.033 * X + 0.013 * Z + 0.039 * F
arc([a, b, c], 0.006, H, brass)
for pt0 in (a, b, c):
    bead(pt0, 0.014, H, copper)
for j in range(3):
    p = a.lerp(b, 0.417 + j * 0.186)
    ring(p, 0.027 * X, 0.027 * F, 0.004, H, patina)
l = group("Lens")
d = c + 0.034 * F - 0.058 * Z
arc([head + 0.071 * Z + 0.061 * X, c, d], 0.006, l, iron, 9)
for j in range(2):
    ring(d + 0.013 * j * F, 0.031 * X, 0.031 * Z, 0.005, l, brass)
oval(d + 0.008 * F, 0.029 * X, 0.009 * F, 0.029 * Z, lens, l)
# Coarse, wiry beard anchored to cheeks and chin.
for s in sides:
    for j in range(29):
        k = j / 29
        start = facepos(s * (6 + 139 * k), -172 + 84 * k**1.98, 4.1)
        end = (
            start
            + (0.05 + 0.062 * k) * F
            - (0.274 + 0.055 * cos(k * 2 * pi) + rand(-0.091, 0.051)) * Z
            + 0.017 * s * X
        )

        def strand(t, r=0, j0=0):
            return (
                start.lerp(end, t)
                + sin(t * pi) * 0.023 * F
                + (0.004 + r) * (cos(t * 28 + j0) * X + sin(t * 28 + j0) * F)
            )

        tube(
            strand,
            lambda t: (0.017 - 0.005 * k) * (1.018 - t) ** 0.64,
            H,
            rng.choice([wood, hair, whisker, hair]),
            17,
            6,
        )
        for i in range(2):
            tube(
                lambda t: strand(t, 0.012 * (1 - t), i * pi),
                lambda t: 0.0028 * (1.021 - t),
                H,
                rng.choice([silver, hair, wood, whisker, tar]),
                17,
                4,
            )
        if j in (4, 19):
            ring(strand(0.766), 0.009 * X, 0.009 * Y, 0.0028, H, brass, 11)
    for i in range(28):
        x = 2.1 * i
        arc(
            [
                facepos(s * (5 + x), -117, 2),
                facepos(s * (22 + x), -143, 34),
                facepos(s * (66 + x), -167, 21),
                pt(s * (98 + x * 0.296), -223, -216 - rand(0, 56)),
            ],
            lambda t: 0.0041 * (1.02 - t),
            H,
            rng.choice([whisker, silver, hair]),
            12,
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


# Split oilskin over rows of overlapping copper scales.
for j in range(13):
    t = 0.152 + 0.042 * j
    for i in range(11):
        angle = (i - 5 + 0.5 * (j % 2)) * 0.142
        p = jerkin(t, angle, 0.015)
        w = jw(t)
        q = Q(Z, angle)
        oval(
            p,
            q @ (0.026 * X),
            q @ (0.009 * Y + 0.011 * Z),
            q @ (0.038 * Z - 0.001 * Y),
            rng.choice([brass, copper, brass]),
            w,
            9,
            7,
        )
        bead(p + q @ (0.012 * F - 0.011 * Z), 0.0038, w, iron)
for s in sides:

    def cloth(u, v):
        a = s * (0.29 + 0.31 * sin(u * pi) + v * (pi - 0.353 - 0.302 * sin(u * pi)))
        t = min(1, 0.907 * u / 0.625)
        point = jerkin(
            0.887 - t * 0.779,
            a,
            0.044 + 0.016 * sin(v * 31 + u * 4) + 0.007 * cos(66 * v),
        )
        if u > 0.625:
            d = (u - 0.625) / 0.375
            point += d * V(
                (
                    0.092 * sin(a),
                    -0.121 * cos(a),
                    -0.592
                    + 0.094 * sin(7 * v)
                    + 0.035 * sin(v * 44)
                    + 0.032 * sin(v * 189),
                )
            )
        return point

    def cw(u):
        return mix("Chest", f"Apron.{s}", ease((u - 0.23) / 0.294))

    grid(
        52,
        74,
        lambda u, v: (cloth(u, v), cw(u), uv(113 + 66 * v, 155 + 367 * u)),
        panel,
    )
    for i in range(2):
        tube(lambda t: cloth(t, i), 0.007, cw, leather, 45)
    for j in range(51):
        v = rand(0.003, 0.993)
        p = cloth(1, v)
        arc(
            [
                p,
                p + 0.004 * Y - 0.023 * Z,
                p + rand(-0.014, 0.022) * X - rand(0.018, 0.082) * Z,
            ],
            lambda t: 0.0041 * (1 - t),
            cw(1),
            rng.choice([wood, leather, hemp]),
            5,
            4,
        )
    for j in range(4):
        p = cloth(0.136 + j * 0.093, 0.013)
        ring(p + 0.008 * F, 0.014 * X, 0.014 * Z, 0.004, cw(0.136 + j * 0.093), brass)
    grid(
        21,
        45,
        lambda t, v: (
            jerkin(
                0.747 + 0.196 * t, s * v * pi, 0.041 + 0.022 * t + 0.012 * sin(v * 61)
            )
            + 0.118 * t * Z,
            torso,
            uv(88 + 69 * v, 131 - 19 * t),
        ),
        panel,
    )
    for i in range(2):

        def sash(t, delta):
            return jerkin(
                0.705 - 0.441 * t + delta,
                s * (t * 2.66 - 1.33 + i * pi),
                0.064 + 0.014 * (s > 0),
            )

        leather_band(sash, lambda t: jw(0.705 - t * 0.441), 0.061)
    buckle(sash(0.5, 0) + 0.008 * Y, 0.469 * s, torso, 0.037)
    buckle(jerkin(0.478, 0, 0.087) + 0.118 * s * X, 0.496 * s, torso, 0.032)
leather_band(lambda t, d: jerkin(0.215 + d, tau * t, 0.078), lambda t: waist, 0.072)
buckle(jerkin(0.215, 0.128, 0.091), 0.094, waist, 0.048)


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

    limit = 0.485 if upper == "Thigh.-1" else 1
    grid(
        38,
        27,
        lambda u, v: (point(u * limit, v), weights(u * limit), patch(u * limit, v)),
        panel,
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 396 + 107 * u),
    )
    if s > 0:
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 620 - 38 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (127, 575))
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
            102 + 15 * sin(tau * v),
            164 + 101 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (109, 145))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(104, 191 if i < 0.55 else 293, 14, 17),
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
    if s < 0:
        continue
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

for s in (-1,):
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h - 0.037 * Z, 0.041 * X, 0.053 * Y, 0.071 * Z, skin, w, 19, 13)
    oval(h, 0.046 * X, 0.049 * Y, 0.047 * Z, skin, w, 17, 13)
    for j in range(4):
        origin = h + 0.026 * s * X + (0.039 - 0.023 * j) * F - (0.044 + j * 0.007) * Z
        if s < 0:
            origin = (
                h + 0.027 * s * X + (0.039 - 0.024 * j) * F - (0.043 + 0.014 * j) * Z
            )
            seq = [
                origin,
                origin - 0.033 * Z - 0.003 * s * X,
                origin - 0.052 * Z - 0.039 * s * X,
                origin - 0.038 * Z - 0.061 * s * X,
                origin - 0.016 * Z - 0.058 * s * X,
            ]
        else:
            seq = [
                origin,
                origin - 0.041 * Z,
                origin - (0.081 - 0.004 * j) * Z - 0.014 * X,
                origin - (0.11 - 0.006 * j) * Z - 0.033 * X,
            ]
        arc(seq, lambda t: 0.013 - 0.004 * t, w, skin, 14, 7)
        for k in seq[1:]:
            oval(k, 0.011 * X, 0.012 * Y, 0.012 * Z, skin, w)
        oval(seq[-1] - 0.005 * s * X, 0.008 * X, 0.006 * Y, 0.008 * Z, blush, w)
        arc(
            [origin, origin + 0.025 * Z - 0.004 * X * s, h + 0.036 * X * s],
            0.002,
            w,
            blush,
            8,
            5,
        )
    w = group(f"Thumb.{s}")
    p = h + 0.049 * F - 0.04 * Z
    seq = [
        h + 0.029 * F - 0.014 * Z,
        p,
        p - 0.026 * s * X - 0.026 * Z,
        p - (0.044 if s > 0 else 0.012) * s * X - 0.047 * Z,
    ]
    arc(seq, lambda t: 0.019 - 0.007 * t, w, skin, 16, 9)
    oval(seq[-1], 0.013 * X, 0.012 * Y, 0.012 * Z, skin, w)
# Bell, padded yoke, load hook and prosthetics. Each cranked knee can
# search for a foothold while its hip swings from the common velvet hook.
y = group("Yoke")
tube(
    lambda t: bar(-0.759 + 1.518 * t),
    lambda t: 0.065 + 0.023 * sin(pi * t),
    y,
    wood,
    53,
    13,
)
for s in sides:
    for j in range(7):
        p = bar(s * (0.154 + j * 0.044))
        textile(p, 0.048 * X, 0.089 * Y, 0.097 * Z, y, (99 + 9 * j, 64))
        ring(p, 0.089 * Y, 0.094 * Z, 0.0038, y, leather)
    for j in (0.106, 0.286, 0.311, 0.54, 0.683, 0.711, 0.753):
        p = bar(s * j)
        r = 0.069 if j > 0.5 else 0.094
        ring(p, r * Y, r * Z, 0.009, y, brass)
        for i in range(8):
            bead(p + r * (cos(i * pi / 4) * Y + sin(i * pi / 4) * Z), 0.006, y, patina)
    buckle(bar(0.299 * s) + 0.106 * F, 0.082 * s, y, 0.029)
    oval(bar(0.759 * s), 0.023 * X, 0.061 * Y, 0.062 * Z, iron, y, 13, 8)


def link(p, w, n):
    for i in range(n):
        ring(
            p - 0.031 * i * Z,
            0.019 * (X if i % 2 == 0 else Y),
            0.029 * Z,
            0.005,
            w,
            brass,
            14,
            6,
        )


w = group("Bell")
p = bar(-0.684)
link(p - 0.082 * Z, w, 4)
c = p - 0.331 * Z


def bell(t, v):
    r, z = profile(
        [
            (0.019, 0.148),
            (0.094, 0.103),
            (0.106, 0.011),
            (0.112, -0.052),
            (0.134, -0.09),
            (0.111, -0.091),
            (0.081, 0.056),
            (0.001, 0.063),
        ],
        t,
    )
    return c + r * (cos(tau * v) * F + sin(tau * v) * X) + z * Z


grid(27, 36, lambda t, v: (bell(t, v), w, uv(25 + 36 * v, 131 + 91 * t)), panel)
for t in [0.152, 0.238, 0.437, 0.554]:
    tube(lambda v: bell(t, v), 0.006, w, copper, 30)
oval(c - 0.081 * Z, 0.027 * X, 0.027 * Y, 0.084 * Z, iron, w, 12, 9)
for i in range(21):
    bead(bell(0.501, i / 21), 0.006, w, brass)
w = group("Hook")
p = bar(0.696)
u = [
    p,
    p + 0.081 * X - 0.051 * Z,
    p + 0.106 * X - 0.131 * Z,
    p + 0.071 * X - 0.206 * Z,
    p - 0.034 * X - 0.214 * Z,
    p - 0.094 * X - 0.197 * Z,
    p - 0.097 * X - 0.146 * Z,
]
arc(u, lambda t: 0.031 + 0.006 * sin(2 * pi * t), w, velvet, 26, 11)
for s in sides:
    arc([a + s * 0.029 * Y for a in u], 0.005, w, brass, 23, 6)
    for j in range(10):
        c = path(u, 0.1 * j)
        bead(c + s * 0.031 * Y, 0.0048, w, patina)
    bead(u[-1], 0.036, w, brass)
    a = bar(0.712 + s * 0.096) - 0.249 * Z
    arc([p - 0.224 * Z, a], 0.014, w, iron)
    ring(a, 0.019 * X, 0.034 * Z, 0.008, w, brass)


def piston(a, b, wt):
    arc([a, b], 0.024, wt, edge, 8, 12)
    for s in sides:
        arc([a + 0.041 * s * X, b + 0.041 * s * X], 0.013, wt, iron, 6, 8)
        arc(
            [a + 0.044 * s * X, a.lerp(b, 0.52) + 0.044 * s * X], 0.018, wt, brass, 7, 8
        )
    for j in [0, 0.087, 0.369, 0.452, 0.859, 0.941, 1]:
        ring(a.lerp(b, j), 0.062 * X, 0.048 * Y, 0.008, wt, brass, 19, 6)
    arc([a, a.lerp(b, 0.097)], 0.066, wt, iron, 3, 12)
    arc([a.lerp(b, 0.859), b], 0.065, wt, copper, 5, 12)
    oval(a, 0.071 * X, 0.056 * F, 0.061 * Z, iron, wt, 16, 8)
    ring(a + 0.051 * F, 0.043 * X, 0.041 * Z, 0.009, wt, brass, 16, 6)
    bead(a + 0.051 * F, 0.019, wt, brass)


def toe(a, wt):
    oval(a - 0.089 * F, 0.069 * X, 0.071 * Y, 0.071 * Z, leather, wt)
    oval(a + 0.028 * F, 0.076 * X, 0.124 * Y, 0.059 * Z, iron, wt, 18, 10)
    oval(a + 0.028 * F - 0.044 * Z, 0.078 * X, 0.124 * Y, 0.026 * Z, leather, wt, 18, 7)
    ring(a + 0.028 * F - 0.034 * Z, 0.077 * X, 0.121 * F, 0.008, wt, brass)
    for i in range(13):
        b = i * pi / 12
        bead(
            a + 0.031 * F - 0.022 * Z + 0.076 * cos(b) * X + 0.123 * sin(b) * F,
            0.006,
            wt,
            copper,
        )


for s in sides:
    a = bar(0.712 + s * 0.096) - 0.249 * Z
    c = a - 0.303 * Z
    w = group(f"Socket.{s}")
    link(a, w, 3)
    arc([a - 0.065 * Z, c], lambda t: 0.061 + 0.017 * cos(t * pi), w, brass, 13, 14)
    for i in (0.066, 0.116, 0.222, 0.256):
        ring(
            a - i * Z, (0.08 - i * 0.116) * X, (0.08 - i * 0.116) * Y, 0.007, w, leather
        )
    for i in range(6):
        bead(a - 0.075 * F - (0.084 + 0.019 * i) * Z, 0.006, w, iron)
    w = group(f"Piston.{s}")
    piston(c, c - 0.302 * Z, w)
    toe(c - 0.336 * Z + 0.024 * F, w)
a, k, h = legs[-1]
piston(k, h, group("Shin.-1"))
w = group("Foot.-1")
ring(h + 0.059 * F - 0.069 * Z, 0.079 * X, 0.141 * Y, 0.006, w, copper, 28, 6)
for i in range(17):
    b = pi * i / 16
    bead(
        h + 0.061 * F - 0.068 * Z + 0.08 * cos(b) * X + 0.142 * sin(b) * F,
        0.005,
        w,
        brass,
    )
# Crooked fingers hook over the beam. The free fist balances a square drift.
h = arms[1][2]
w = group("Hand.1")
oval(h, 0.053 * X, 0.058 * Y, 0.039 * Z, skin, w)
oval(h + 0.058 * F, 0.062 * X, 0.063 * Y, 0.038 * Z, skin, w)
for i in range(4):
    a = h + 0.033 * F + (0.041 - 0.025 * i) * X
    pts = [
        a,
        a + 0.092 * F + 0.017 * Z,
        a + 0.141 * F - 0.015 * Z,
        a + 0.164 * F - 0.056 * Z,
        a + 0.153 * F - 0.086 * Z,
    ]
    arc(pts, 0.015, w, skin, 13, 8)
    oval(pts[-1] + 0.011 * F, 0.009 * X, 0.004 * F, 0.013 * Z, blush, w)
    for c in pts[1:-1]:
        bead(c, 0.016, w, skin)
arc(
    [h, h - 0.046 * X + 0.041 * F, h - 0.059 * X + 0.057 * F - 0.053 * Z],
    0.019,
    group("Thumb.1"),
    skin,
    10,
)
w = group("Maul")
d = (-Z + 0.096 * F - 0.063 * X).normalized()
arc([handle - 0.102 * d, handle + 0.665 * d], 0.028, w, wood, 13, 12)
for j in range(16):
    p = handle + d * (0.024 * j - 0.063)
    ring(p, 0.029 * X, 0.031 * Y, 0.006, w, leather if j % 7 else brass, 11)
p = handle + 0.684 * d


def block(u, v):
    a = tau * v

    def edge(c):
        return (1 if c > 0 else -1) * abs(c) ** 0.269

    r = spline([0.0001, 0.112, 0.119, 0.121, 0.115, 0.0001], u)
    return p + (0.154 - 0.308 * u) * Z + r * X * edge(cos(a)) + r * Y * edge(sin(a))


grid(14, 24, lambda t, v: (block(t, v), w, uv(14 + 47 * v, 554 + 52 * t)), panel)
for t in (0.197, 0.243, 0.76, 0.817):
    tube(lambda v: block(t, v), 0.007, w, iron if t < 0.76 else brass, 28)
for i in range(4):
    tube(lambda t: block(0.21 + 0.58 * t, 0.125 + 0.25 * i), 0.007, w, iron, 7)

mesh.finish("Teach them the slope")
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
        0.027
        + 0.029 * breath
        - 0.107 * step * cos(p)
        - 0.301 * inhale
        + 0.226 * vent
        + 0.236 * hit
        - 0.244 * trace,
    ) @ Q(
        X,
        0.125
        + 0.025 * cos(p)
        + 0.06 * step
        - 0.163 * inhale
        + 0.238 * vent
        - 0.197 * hit
        - 0.109 * trace
        + 0.297 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.094 * breath
            - 0.164 * inhale
            - 0.309 * vent
            - 0.084 * hit
            + 0.363 * listen,
        )
        @ Q(
            X,
            -0.052
            + 0.041 * cos(p)
            - 0.109 * inhale
            - 0.246 * vent
            + 0.163 * hit
            + 0.077 * trace
            + 0.224 * bow,
        ),
    )
    key(
        "Lens",
        Q(
            X,
            0.077 * breath
            + 0.089 * step * cos(p)
            + 0.123 * inhale
            - 0.327 * vent
            + 0.211 * hit
            - 0.464 * listen
            + 0.227 * kneel,
        ),
    )
    yoke = Q(
        Y,
        0.027 * sin(p + 0.25)
        - 0.059 * step * sin(p)
        - 0.11 * inhale
        + 0.109 * vent
        + 0.09 * hit
        + 0.116 * trace
        - 0.039 * kneel,
    )
    key("Yoke", yoke)
    drag = cue(14, 37, 42, 53)
    wave = (
        0.059 * sin(p - 0.531)
        + 0.226 * step * sin(p - 0.531)
        + 0.169 * inhale
        + 0.228 * drag
        - 0.522 * vent
        + 0.146 * recover
        + 0.339 * hit
        - 0.137 * trace
        - 0.299 * kneel
    )
    key(
        "Hook",
        Q(X, wave)
        @ Q(
            Z,
            0.057 * breath
            + 0.131 * step
            - 0.253 * inhale
            + 0.379 * vent
            + 0.246 * hit
            - 0.129 * trace,
        ),
    )
    key(
        "Bell",
        Q(
            X,
            -0.047 * sin(p + 0.27)
            - 0.152 * step * sin(p)
            - 0.151 * inhale
            + 0.239 * vent
            - 0.185 * hit
            - 0.233 * trace
            - 0.473 * kneel,
        ),
    )
    for s in sides:
        loadphase = p + 0.412 * s
        key(
            f"Socket.{s}",
            Q(
                X,
                0.086 * sin(loadphase)
                + 0.221 * step * sin(loadphase)
                + 0.271 * drag
                - 0.216 * vent
                + 0.136 * hit
                + 0.169 * listen
                - 0.147 * bow,
            ),
        )
        key(
            f"Piston.{s}",
            Q(
                X,
                0.159
                + 0.099 * cos(loadphase)
                + 0.339 * step * (1 + cos(loadphase))
                + 0.421 * drag
                - 0.127 * vent
                + 0.332 * hit
                + 0.687 * listen
                + 0.139 * kneel,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.027
                + 0.019 * breath
                - 0.309 * step * max(0, cos(p) * s)
                - 0.191 * vent
                - 0.143 * hit
                - 0.08 * trace
                - 0.191 * kneel,
            )
            @ Q(Y, -s * (0.017 + 0.031 * step + 0.059 * inhale + 0.061 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.013 * breath
                + 0.016 * step * cos(p)
                - 0.037 * inhale
                + 0.044 * vent
                - 0.047 * hit
                + 0.069 * listen
                + 0.022 * kneel,
            ),
        )
    key(
        "Maul",
        Q(
            X,
            -0.034 * sin(p)
            - 0.062 * step * cos(p)
            - 0.124 * inhale
            + 0.072 * vent
            + 0.093 * hit
            - 0.191 * trace,
        ),
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s == 1:
            hand = turn @ yoke
            target = chest + turn @ (bar(0) - chest + yoke @ (h - bar(0)))
            pole = Y + 0.523 * X - 0.294 * Z
        else:
            hand = Q(
                Y,
                0.039 * breath
                + 0.207 * inhale
                - 0.039 * vent
                + 0.118 * hit
                + 0.093 * kneel,
            ) @ Q(
                X,
                -0.081
                + 0.069 * breath
                - 0.142 * step * cos(p)
                - 0.817 * inhale
                - 1.249 * vent
                - 0.249 * hit
                - 0.292 * kneel
                - 0.386 * trace,
            )
            target = h + V(
                (
                    0.016 * breath
                    - 0.047 * step
                    - 0.216 * inhale
                    + 0.083 * vent
                    - 0.121 * hit
                    - 0.047 * trace,
                    -0.074 * breath
                    - 0.135 * step * cos(p)
                    - 0.017 * inhale
                    - 0.749 * vent
                    + 0.121 * hit
                    - 0.113 * trace
                    - 0.221 * kneel,
                    0.132
                    + 0.158 * step
                    + 0.729 * inhale
                    + 0.417 * vent
                    + 0.246 * hit
                    + 0.367 * trace
                    + 0.069 * bow,
                )
            )
            d = target - start
            target -= d.normalized() * max(
                0, d.length - (a - k).length - (h - k).length + 0.006
            )
            pole = -0.63 * X + 0.798 * Y - 0.437 * Z
        top, bottom, slide = solve(a, k, h, start, target, pole)
        key(f"Arm.{s}", turn.inverted() @ top, turn.inverted() @ slide)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)


bake(rig, tuple(counts.values()), pose)
