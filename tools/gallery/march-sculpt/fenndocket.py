"""Fenn Docket • Bed clerk. Blender 4.3 -- model.glb."""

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
    "Fenn Docket", bpy.data.armatures.new("The Saints of the Last Bed")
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
rng = random.Random(95837)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.063, 1.928))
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
    shoulder = V((s * 0.313, 0, 1.643))
    elbow = V((s * 0.433, -0.046, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.598, -0.391, 1.557)) if s < 0 else V((0.229, -0.401, 1.241))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    anchor = V((s * 0.176, 0.132, 1.557))
    elbow = V((s * 0.356, 0.192, 1.961))
    joint(f"Wing.{s}", anchor, elbow, "Chest")
    joint(f"Fan.{s}", elbow, elbow + V((s * 0.261, 0.263, -0.964)), f"Wing.{s}")
grip = arms[-1][2] - 0.026 * Z + 0.046 * F
joint("Quill", grip, grip - 0.26 * Z, "Hand.-1")
joint("Plume", grip + 0.189 * Z, grip + 0.557 * Z, "Quill")
joint("Ink", grip - 0.266 * Z, grip - 0.349 * Z, "Quill")
book = arms[1][2] + 0.104 * Z - 0.051 * F + 0.048 * X
joint("Ledger", book, book + 0.237 * Z, "Hand.1")
for s in sides:
    p = book + 0.087 * F - 0.196 * Z + 0.046 * s * X
    joint(f"Key.{s}", p, p - 0.286 * Z, "Ledger")

mesh.sculpt()
panel = mesh.front = paint(
    "Pearl damask",
    Path(__file__).resolve().parents[3]
    / "site/factions/order_of_the_last_bed/fenn_docket.png",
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
mm = 0.000581


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 131, -102, 112),
    (-207, 162, -78, 149),
    (-173, 177, -47, 175),
    (-121, 192, -21, 195),
    (-79, 198, -5, 213),
    (-41, 189, 2, 218),
    (0, 180, 11, 219),
    (59, 183, 11, 224),
    (114, 179, 16, 221),
    (176, 165, 18, 196),
    (234, 127, 22, 153),
    (271, 71, 24, 82),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the bed clerk’s rounded jowls and sly smile.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + -13 * g(x - 116, z + 127, 39, 46)
    f += 24 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 31 * g(x, z + 31, 28, 52)
        + 37 * g(x, z + 71, 47, 34)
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


# Fit a separate complexion atlas to Fenn. Fine pores and liver spots wrap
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
    - 0.203 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.009
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
# Light age marks over the dome, nose and temples.
for j in range(196):
    i = rng.randrange(8, W - 8)
    k = rng.randrange(int(0.63 * D), D - 12) if j % 4 else rng.randrange(132, 241)
    r = rand(1.16, 3.29)
    dx = rand(1.128, 1.594) if abs(x[k, i]) < 119 else rand(0.83, 1.17)
    yv, xv = np.mgrid[-5:6, -7:8]
    stain = np.clip(1.53 - ((xv / dx) ** 2 + yv**2) / r**2, 0, 1)
    tone[k - 5 : k + 6, i - 7 : i + 8] *= 1 - stain * rand(0.073, 0.247)

for j in range(139):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
edge = np.abs(x) / np.maximum(1, np.array([section(v)[0] for v in z[:, 0]])[:, None])
stubble = np.clip((-z - 209 + 168 * edge**1.81) / 32, 0, 1) * np.clip(
    1.62 * np.cos(a), 0, 1
)
tone *= 1 - 0.139 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.568, 0.417, 0.322]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Fenn • cheeks", width=W, height=D)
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


grid(121, 129, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.176 * Z, 0.083 * X, 0.081 * Y, 0.152 * Z, skin, torso, 26, 17)
sun = finish("Gilt light", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Candle", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-9.2 + 22.4 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.018, 0.426)
    for r, d, m in [
        (0.0093, 0.0025, eye),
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
        z = 47 - 21 * i / 33 + 17 * sin(i * pi / 21) + s * 4 + rand(-3, 3)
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
        + 22 * abs(2 * u - 1) ** 2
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
rgba[:, :, :3] = np.array([0.456, 0.307, 0.238]) + grad * np.array(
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
goldleaf = finish("Ward gilt", (0.626, 0.306, 0.078), 0.711, 0.271, 0.069)
violet = finish("Fever ink", (0.064, 0.019, 0.089), 0.093, 0.407)
lustre = finish("Violet silk", (0.181, 0.066, 0.221), 0.19, 0.314)
vellum = finish("Discharge leaf", (0.741, 0.529, 0.312), rough=0.841)
ivory = finish("Counterpane", (0.584, 0.451, 0.296), rough=0.823)
pewter = finish("Frosted tips", (0.739, 0.622, 0.512), rough=0.761)
# Thin pince-nez and upturned whiskers. The line of the hair follows the
# upper lip before lifting free and curling toward each cheek.
for s in sides:
    l = head + V((0.052 * s, -0.141, -0.016))
    ring(l, 0.034 * X, 0.031 * Z, 0.0021, H, brass, 41)
    ring(l, 0.032 * X, 0.029 * Z, 0.0008, H, patina, 41)
    p = head + V((s * 0.126, -0.023, -0.024))
    arc(
        [l + s * 0.034 * X, p + 0.048 * F, p, p + 0.039 * Y - 0.031 * Z],
        0.0021,
        H,
        brass,
    )
    bead(l + s * 0.034 * X, 0.0036, H, goldleaf)
    for j in range(97):
        a = rand(0.018, 2.851)
        p = head + V((0.094 * s, 0.023 + 0.081 * cos(a), 0.028 - 0.039 * sin(a)))
        h = V((s * rand(0.026, 0.083), rand(-0.039, 0.052), rand(-0.083, -0.041)))
        tube(
            lambda u: p
            + u * h
            + sin(u * 9 + a * 4) * 0.014 * Z
            + 0.009 * cos(u * 9 + a * 3) * F,
            lambda t: 0.0039 * (1 - t**0.693),
            H,
            pewter if j % 3 else ivory,
            13,
            4,
        )
    m = [
        facepos(s * x, z, r)
        for x, z, r in [
            (1, -137, 1),
            (29, -131, 18),
            (69, -144, 24),
            (111, -149, 29),
            (136, -132, 32),
            (127, -112, 33),
        ]
    ]
    arc(m, lambda t: 0.0125 * (1 - 0.664 * t**1.7), H, violet, 24, 9)
    for j in range(17):
        t = j * pi / 8
        tube(
            lambda u: path(m, u)
            + (0.011 - 0.009 * u) * (cos(t + u * 4) * F + sin(t + u * 4) * Z),
            lambda u: 0.0031 * (1 - u**1.396),
            H,
            lustre if j % 3 == 1 else violet,
            23,
            4,
        )
arc(
    [
        head - 0.023 * X + 0.142 * F,
        head + 0.167 * F + 0.004 * Z,
        head + 0.023 * X + 0.142 * F,
    ],
    0.0021,
    H,
    brass,
)
# Needle halo mounted behind the nape. Every eighth ray extends beyond
# the tick marks, with a bead of solder at each end of the wire.
c = head + 0.184 * Y + 0.019 * Z
ring(c, 0.176 * X, 0.176 * Z, 0.0036, H, goldleaf, 59)
for i in range(72):
    a = tau * i / 72
    d = cos(a) * X + sin(a) * Z
    r = 0.201 + 0.096 * (i % 4 == 0) + 0.027 * (i % 2 == 0)
    arc([c + 0.149 * d, c + r * d], lambda t: 0.0023 - 0.0019 * t, H, goldleaf, 3, 5)
    bead(c + 0.176 * d, 0.0043, H, brass)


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
            (x * 1.255 + fold) * sin(a),
            -(y * 1.321 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(451 + 51 * sin(tau * v), 546 - 211 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(433 + 55 * t, 1215 + 15 * v)),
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


# The two sides of the stole are distinct from the hem. The same button
# treatment returns above the waist, so the centre seam stays aligned.
def dress(t, v, extra=0):
    a = tau * v
    r = (
        0.323
        + 0.178 * t
        + 0.021 * cos(14 * a + t * 2)
        + 0.016 * sin(29 * a + t * 4)
        + extra
    )
    return V(
        (
            r * sin(a),
            -(r - 0.017) * cos(a) + 0.033 * t,
            1.176
            - 0.954 * t
            - 0.019 * t * sin(3 * a)
            - 0.011 * t * cos(23 * a)
            + 0.017 * t * sin(a * 17),
        )
    )


def apron(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.533) * ease(abs(sin(tau * v)) * 3.5),
    )


grid(
    39,
    104,
    lambda t, v: (dress(t, v), apron(t, v), uv(467 + 69 * sin(tau * v), 622 + 726 * t)),
    panel,
)
for j in range(3):
    t = 0.896 + 0.047 * j
    tube(
        lambda v: dress(t, v, 0.004),
        0.0043,
        lambda v: apron(t, v),
        brass if j != 1 else ivory,
        116,
    )
for s in sides:

    def stole(t, v, r=0):
        u = 0.097 * s + s * 0.054 * (v - 0.5)
        if t < 0.38:
            return jerkin(0.948 - 0.696 * t / 0.38, tau * u, 0.034 + r)
        return dress((t - 0.38) * 1.263, u, 0.046 + r)

    def swt(t):
        return (
            jw(0.948 - 0.696 * t / 0.38)
            if t < 0.38
            else apron((t - 0.38) * 1.263, s * 0.097)
        )

    grid(
        62,
        17,
        lambda t, v: (
            stole(t, v),
            swt(t),
            uv(281 + 96 * v + 42 * (1 - t), 319 + 757 * t),
        ),
        panel,
    )
    for v in [0, 1]:
        tube(lambda t: stole(t, v, 0.003), 0.005, swt, brass, 64)
    for j in range(19):
        p = stole(1, j / 18)
        arc([p, p - 0.053 * Z + 0.009 * F], 0.0031, swt(1), goldleaf, 4, 5)
        bead(p - 0.021 * Z, 0.0037, swt(1), brass)
    for j in range(6):
        t = 0.041 + 0.152 * j
        for side in sides:
            tube(
                lambda v: stole(t + side * sin(v * pi) * 0.012, 0.17 + 0.66 * v, 0.008),
                0.0021,
                swt(t),
                goldleaf,
                17,
                5,
            )
        bead(stole(t, 0.5, 0.009), 0.0078, swt(t), goldleaf)
for i in range(3):
    tube(
        lambda v: jerkin(
            0.254 + 0.017 * cos(v * 69 + tau * i / 3),
            v * tau,
            0.041 + 0.012 * sin(v * 69 + tau * i / 3),
        ),
        0.009,
        waist,
        brass,
        139,
    )
    tube(
        lambda v: jerkin(0.927 + 0.032 * i, v * tau, 0.009),
        0.014,
        torso,
        ivory if i != 1 else brass,
        49,
    )
# Long old remiges hang in stacked fans. Their broad shafts merge into
# down at the shoulders, with space to spread during the ink flourish.
for s in sides:
    q = V((s * 0.176, 0.132, 1.557))
    p = V((s * 0.356, 0.192, 1.961))
    w = group(f"Wing.{s}")
    arc(
        [q - 0.083 * Z - 0.051 * Y, q + 0.163 * Z + 0.051 * s * X, p],
        lambda u: 0.042 + 0.024 * sin(u * pi),
        w,
        ivory,
        16,
        11,
    )
    oval(p, 0.074 * X, 0.073 * Y, 0.079 * Z, ivory, w)
    w = group(f"Fan.{s}")
    arc(
        [p, p + V((s * 0.119, 0.174, -0.269)), p + V((s * 0.196, 0.184, -0.681))],
        lambda t: 0.063 * (1 - t * t),
        w,
        ivory,
        16,
        11,
    )
    for row in range(4):
        for j in range(12):
            u = j / 11
            v = row / 3
            base = p + V(
                (s * (0.016 + 0.055 * u), 0.074 * (1 - v) + 0.037 * u, -0.178 * u)
            )
            tip = p + V(
                (
                    s * (0.051 + 0.326 * u + 0.089 * sin(pi * v)),
                    0.281 + 0.181 * (1 - v) - 0.048 * u,
                    -(0.593 + (1 - v) * (0.669 + 0.041 * u) + 0.221 * u),
                )
            )

            def plume(t, b):
                a = (b - 0.5) * 2
                r = sin(t * pi) ** 0.47
                return base.lerp(tip, t) + V(
                    (
                        s * (0.104 + 0.087 * v) * sin(t * pi) + 0.068 * a * r,
                        0.006 * sin(7 * t) - 0.037 * a * a * r - 0.051 * sin(pi * t),
                        0.018 * a * r + 0.006 * sin(t * 59) * a * a,
                    )
                )

            grid(
                18,
                6,
                lambda t, b: (
                    plume(t, b),
                    w,
                    uv(405 + 38 * b + 11 * (j % 3), 696 + 377 * t),
                ),
                panel,
            )
            tube(
                lambda t: plume(t, 0.5),
                lambda t: 0.0043 * (1 - t**1.51),
                w,
                pewter if j % 3 else ivory,
                16,
                4,
            )
    # Layered coverts mask the bend while preserving two pivot points.
    for j in range(7):
        c = q.lerp(p, 0.151 + j * 0.137) - 0.054 * Y
        axis = V((s * 0.047, -0.029, 0.082))
        oval(
            c,
            axis,
            0.032 * Y,
            V((s * 0.039, 0, -0.032)),
            pewter if j % 2 else ivory,
            group(f"Wing.{s}"),
            9,
            6,
        )
    for j in range(8):
        for k in (0, 1):
            c = p + V(
                (
                    s * (0.062 + j * 0.026),
                    0.027 + 0.013 * j,
                    -0.073 - 0.022 * j - 0.075 * k,
                )
            )
            axis = V((s * 0.079, 0.029, -0.126))
            oval(
                c,
                axis,
                0.043 * Y,
                V((s * 0.034, 0, 0.031)),
                pewter if j % 3 else ivory,
                w,
                9,
                6,
            )
    # Shingle the shoulders on the reverse. Proximal coverts aim down
    # over the spine and the distal fan sweeps back along each radius.
    for distal in [False, True]:
        w = group(f"Fan.{s}" if distal else f"Wing.{s}")
        for j in range(9):
            u = 1 - j / 9
            c = (
                p + V((s * 0.155 * u, 0.081 + 0.144 * u, -0.046 - 0.381 * u))
                if distal
                else q.lerp(p, 1 - u) + V((-0.012 * s, 0.057, 0.014))
            )
            for k in [-1, 0, 1]:
                base = c + 0.043 * s * k * X
                tip = base + V(
                    (
                        s * (0.036 * k + (0.049 if distal else -0.013)),
                        0.042 + 0.037 * distal,
                        -0.168 - 0.074 * distal,
                    )
                )

                def barb(t, v):
                    b = 2 * v - 1
                    return (
                        base.lerp(tip, t)
                        + sin(pi * t) ** 0.667
                        * (0.042 * b * X + Y * (0.022 * (1 - b * b) - 0.011 * abs(k)))
                        + 0.008 * sin(t * pi) * k * X
                    )

                grid(
                    9,
                    5,
                    lambda t, v: (barb(t, v), w, (t, v)),
                    [ivory, vellum, pewter][(j + k) % 3],
                )
                tube(
                    lambda t: barb(t, 0.5),
                    lambda t: 0.0031 * (1 - t * t),
                    w,
                    pewter,
                    8,
                    4,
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
        lambda u, v: uv(231 + 16 * sin(tau * v), 1031 + 243 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1462 - 54 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (302, 1441))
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
        [0.132, 0.152, 0.129, 0.128, 0.131, 0.142, 0.144, 0.101, 0.049],
        lambda u, v: uv(464 + 33 * sin(v * tau), 655 + u * 226),
    )
    textile(a, 0.139 * X, 0.149 * Y, 0.126 * Z, group(upper), (433, 419))
    for j in range(3):
        t = 0.771 + 0.041 * j
        tube(
            lambda v: sleeve(t + 0.019 * sin(v * tau), v),
            0.0071,
            sw(t),
            goldleaf if j != 1 else ivory,
            31,
            6,
        )
    p = k + 0.069 * F

    def bell(t, v):
        return (
            p
            + 0.118 * X * sin(tau * v)
            + (0.139 + 0.077 * t) * F * cos(tau * v)
            - (0.501 + 0.058 * cos(v * 17)) * t * Z
            + 0.029 * t * X * sin(37 * v)
        )

    grid(
        18,
        41,
        lambda t, v: (
            bell(t, v),
            group(upper),
            uv(519 + 54 * sin(tau * v), 719 + t * 331),
        ),
        panel,
    )
    for v in [0.039, 0.117, 0.257, 0.619]:
        tube(lambda t: bell(t, v), 0.0036, group(upper), brass, 19, 5)
    w = group(f"Hand.{s}")
    oval(h, 0.064 * X, 0.059 * F, 0.073 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.039 - 0.029 * j) * Z
            points = [
                p - 0.051 * X - 0.039 * F,
                p - 0.052 * X + 0.011 * F,
                p - 0.034 * X + 0.041 * F,
                p + 0.017 * X + 0.041 * F,
                p + 0.021 * X + 0.027 * F,
            ]
        else:
            p = h + (0.042 - 0.029 * j) * Z
            points = [
                p,
                p + 0.032 * F - 0.033 * X,
                p - 0.068 * X + 0.044 * F,
                p - 0.134 * X + 0.041 * F,
                p - 0.153 * X + 0.009 * F,
            ]
        arc(points, lambda t: 0.016 - 0.004 * t, w, skin, 14, 7)
        for r in points[1:-1]:
            bead(r, 0.014, w, skin)
        oval(points[-1] + 0.009 * F, 0.009 * X, 0.004 * F, 0.008 * Z, blush, w, 9, 6)
    if s < 0:
        arc(
            [
                h + 0.041 * X - 0.021 * Z,
                h + 0.061 * X - 0.013 * Z,
                grip + 0.047 * X + 0.034 * Z,
                grip + 0.032 * X + 0.055 * Z + 0.019 * F,
            ],
            0.016,
            group("Thumb.-1"),
            skin,
            11,
        )
    else:
        arc(
            [h + 0.01 * X, h - 0.041 * X + 0.078 * Z, h - 0.094 * X + 0.089 * Z],
            0.019,
            group("Thumb.1"),
            skin,
            11,
        )
w = group("Quill")
arc(
    [grip - 0.257 * Z, grip + 0.207 * Z],
    lambda t: 0.022 + 0.006 * cos(t * 34),
    w,
    goldleaf,
    33,
    10,
)
for t in [-0.196, -0.161, -0.093, 0.081, 0.147]:
    ring(grip + t * Z, 0.026 * X, 0.026 * F, 0.005, w, brass, 17)
for s in sides:
    arc(
        [
            grip + 0.007 * s * X - 0.24 * Z,
            grip + 0.012 * s * X - 0.276 * Z,
            grip - 0.304 * Z,
        ],
        lambda t: 0.012 * (1 - 0.82 * t),
        w,
        brass,
        8,
        6,
    )
w = group("Ink")
oval(grip - 0.308 * Z, 0.019 * X, 0.019 * F, 0.053 * Z, violet, w)
bead(grip - 0.347 * Z, 0.022, w, lustre)
p = grip + 0.186 * Z
w = group("Plume")


def shaft(t):
    return p + 0.426 * t * Z + 0.082 * t * t * X + 0.019 * sin(t * pi) * F


for s in sides:

    def feather(t, v):
        r = sin(pi * t) ** 0.61
        return shaft(t) + v * r * (
            0.114 * s * X + 0.027 * F + (0.038 + 0.031 * sin(t * 53)) * Z
        )

    grid(
        53,
        12,
        lambda t, v: (feather(t, v), w, uv(132 + 72 * s * v, 301 - 218 * t)),
        panel,
    )
    for j in range(31):
        t = 0.021 + j * 0.029
        tube(
            lambda u: feather(t + 0.063 * u, u),
            lambda u: 0.0029 - 0.0023 * u,
            w,
            ivory if j % 6 else lustre,
            8,
            4,
        )
tube(shaft, lambda t: 0.011 * (1 - t**0.619), w, goldleaf, 34, 7)
# Paired keys hang from their own bookmarks so the return swing is
# slightly late on the second one.
w = group("Ledger")


def folio(x, y, z):
    return book + Q(Y, 0.257) @ V((x, -y, z))


for t in [-0.053, 0.053]:
    grid(
        17,
        22,
        lambda u, v: (
            folio(0.294 * (v - 0.5), t, 0.461 * (u - 0.5)),
            w,
            uv(723 - 73 * v, 472 - 93 * u),
        ),
        panel,
    )
    for s in sides:
        arc([folio(x, t, s * 0.23) for x in [-0.146, 0.146]], 0.01, w, violet)
        arc([folio(s * 0.146, t, z) for z in [-0.23, 0.23]], 0.008, w, violet)
        ring(
            folio(s * 0.111, t * 1.014, 0.189), 0.023 * X, 0.028 * Z, 0.003, w, goldleaf
        )
for s in sides:
    grid(
        19,
        4,
        lambda u, v: (
            folio(0.138 * s, 0.094 * (v - 0.5), 0.441 * (u - 0.5)),
            w,
            (u, v),
        ),
        vellum if s < 0 else violet,
    )
    grid(
        11,
        4,
        lambda u, v: (
            folio(0.276 * (u - 0.5), 0.094 * (v - 0.5), 0.219 * s),
            w,
            (u, v),
        ),
        vellum,
    )
    p = book + 0.087 * F - 0.196 * Z + 0.046 * s * X
    w2 = group(f"Key.{s}")
    arc([p - 0.111 * F + 0.009 * Z, p, p - 0.127 * Z], 0.006, w2, lustre, 13, 6)
    p -= 0.157 * Z
    for k in range(3):
        ring(
            p + 0.018 * (cos(tau * k / 3) * Z + sin(tau * k / 3) * X),
            0.016 * X,
            0.016 * Z,
            0.0051,
            w2,
            goldleaf,
            13,
        )
    arc([p - 0.016 * Z, p - 0.196 * Z], 0.009, w2, goldleaf, 4)
    for t in [0.137, 0.166, 0.189]:
        arc([p - t * Z, p - t * Z + 0.029 * s * X], 0.0067, w2, brass, 3)
w = group("Ledger")
for s in sides:
    for j in range(3):
        arc(
            [
                folio(0.071 * s, 0.056, 0.117 - 0.064 * j),
                folio(0.007 * s, 0.057, 0.117 - 0.064 * j),
                folio(0, 0.057, 0.154 - 0.064 * j),
            ],
            0.003,
            w,
            brass,
        )
ring(folio(0, 0.058, 0.066), 0.031 * X, 0.017 * Z, 0.004, w, brass)

mesh.finish("The twice-booked bed")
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
        - 0.304 * inhale
        + 0.227 * vent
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
            -0.092
            + 0.031 * cos(p)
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
            f"Wing.{s}",
            Q(
                Y,
                s
                * (
                    0.028
                    + 0.043 * breath
                    + 0.047 * step * cos(p)
                    - 0.132 * inhale
                    + 0.306 * vent
                    + 0.18 * hit
                    - 0.046 * listen
                    - 0.113 * bow
                ),
            ),
        )
        key(
            f"Fan.{s}",
            Q(
                Y,
                -s
                * (
                    0.066
                    + 0.038 * breath
                    + 0.072 * step
                    - 0.061 * inhale
                    + 0.836 * vent
                    + 0.271 * hit
                    + 0.513 * trace
                    + 0.138 * bow
                ),
            )
            @ Q(
                X,
                0.027
                + 0.029 * breath
                + 0.071 * step
                + 0.139 * inhale
                + 0.042 * vent
                - 0.047 * hit
                + 0.198 * listen
                - 0.12 * bow,
            ),
        )
        key(
            f"Key.{s}",
            Q(
                X,
                0.061 * s
                + 0.083 * sin(p + 0.613 * s)
                + 0.437 * step * cos(p + 0.487 * s)
                + 0.286 * inhale
                - 0.461 * vent
                + 0.231 * hit
                - 0.216 * trace
                + 0.14 * bow,
            )
            @ Q(Y, 0.091 * s * sin(p)),
        )
    key(
        "Ledger",
        Q(
            X,
            0.043
            + 0.027 * breath
            + 0.036 * step * cos(p)
            - 0.127 * inhale
            + 0.096 * vent
            + 0.1 * hit
            + 0.044 * trace,
        ),
    )
    key(
        "Plume",
        Q(
            X,
            0.066 * breath
            - 0.15 * step * cos(p)
            - 0.166 * inhale
            + 0.194 * vent
            - 0.397 * recover
            + 0.174 * hit
            - 0.117 * trace,
        ),
    )
    key(
        "Quill",
        Q(
            Y,
            0.019 * breath
            + 0.018 * step
            - 0.073 * inhale
            + 0.038 * vent
            + 0.026 * hit
            - 0.044 * trace,
        ),
    )
    flight = cue(39, 49, 49.01, 63)
    key(
        "Ink",
        Q(
            Z,
            0.027 * breath
            + 0.074 * step
            + 0.137 * inhale
            + 0.31 * vent
            + 0.21 * hit
            - 0.132 * trace,
        ),
        -flight * 0.997 * Z,
    )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = (
                Q(
                    Z,
                    0.031
                    - 0.044 * breath
                    + 0.072 * step * cos(p)
                    - 0.229 * inhale
                    + 0.071 * vent
                    + 0.038 * hit
                    - 0.021 * trace,
                )
                @ Q(
                    Y,
                    -0.071
                    + 0.067 * breath
                    + 0.032 * step
                    - 0.41 * inhale
                    - 0.029 * vent
                    + 0.161 * hit
                    + 0.166 * trace
                    + 0.32 * bow,
                )
                @ Q(
                    X,
                    -0.041
                    + 0.043 * cos(p)
                    + 0.168 * step * cos(p)
                    + 0.253 * inhale
                    - 1.327 * vent
                    - 0.187 * recover
                    - 0.411 * hit
                    + 0.123 * listen
                    - 0.428 * trace
                    - 0.49 * kneel,
                )
            )
            target = h + V(
                (
                    -0.036 * breath
                    - 0.064 * step
                    - 0.126 * inhale
                    + 0.251 * vent
                    - 0.059 * hit
                    + 0.166 * trace
                    - 0.092 * kneel,
                    -0.037 * breath
                    - 0.146 * step * cos(p)
                    + 0.131 * inhale
                    - 0.468 * vent
                    - 0.13 * hit
                    - 0.194 * trace
                    - 0.097 * bow,
                    0.009
                    + 0.039 * cos(p)
                    - 0.021 * step
                    + 0.263 * inhale
                    - 0.102 * vent
                    + 0.097 * hit
                    - 0.087 * trace
                    - 0.113 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                -0.047
                + 0.049 * breath
                - 0.091 * step * cos(p)
                - 0.126 * inhale
                + 0.179 * vent
                - 0.178 * hit
                - 0.176 * listen,
            ) @ Q(
                X,
                -0.038
                + 0.037 * breath
                - 0.116 * step * cos(p)
                - 0.232 * inhale
                + 0.119 * vent
                + 0.126 * hit
                + 0.846 * trace
                - 0.118 * kneel,
            )
            target = h + V(
                (
                    0.021 * breath
                    + 0.043 * step
                    + 0.11 * inhale
                    + 0.241 * vent
                    - 0.042 * hit
                    - 0.167 * trace
                    + 0.046 * bow,
                    -0.036 * breath
                    - 0.069 * step * cos(p)
                    - 0.187 * inhale
                    + 0.168 * vent
                    + 0.05 * hit
                    - 0.179 * trace
                    - 0.071 * bow,
                    0.029
                    + 0.016 * cos(p)
                    + 0.037 * step
                    + 0.216 * inhale
                    + 0.061 * vent
                    + 0.128 * hit
                    + 0.131 * trace
                    - 0.083 * bow,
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
