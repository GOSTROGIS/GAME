"""Pith Adder • Errand imp. Blender 4.3 -- model.glb."""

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
    "Pith Adder", bpy.data.armatures.new("The Pit of the Ninth Hour")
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
rng = random.Random(119711)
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
    wrist = V((-0.395, -0.236, 0.952)) if s < 0 else V((0.474, -0.333, 1.462))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.066 * Z, f"Hand.{s}")
    e = head + 0.09 * s * X - 0.011 * Z
    joint(f"Ear.{s}", e, e + 0.134 * s * X + 0.023 * Z, "Head")
grip = arms[-1][2] - 0.133 * Z + 0.039 * F
joint("Lantern", grip, grip - 0.487 * Z, "Hand.-1")
joint("Whisper", grip - 0.282 * Z, grip - 0.379 * Z, "Lantern")
fork = arms[1][2] + 0.059 * F + 0.011 * Z
joint("Fork", fork, fork + 0.433 * Z, "Hand.1")
joint("Halo", head + 0.189 * Z, head + 0.327 * Z, "Head")
joint(
    "Bag",
    chest - 0.256 * X + 0.164 * F,
    chest - 0.261 * X + 0.192 * F - 0.356 * Z,
    "Root",
)
tail = [
    V(v)
    for v in [
        (0, 0.128, 1.011),
        (0.094, 0.361, 0.733),
        (0.309, 0.421, 0.575),
        (0.551, 0.391, 0.689),
        (0.627, 0.311, 0.922),
        (0.541, 0.246, 1.132),
        (0.702, 0.189, 1.279),
    ]
]
for i, (a, b) in enumerate(zip(tail, tail[1:])):
    joint(f"Tail.{i}", a, b, "Root" if i == 0 else f"Tail.{i-1}")

mesh.sculpt()
panel = mesh.front = paint(
    "Kiln brocade",
    Path(__file__).resolve().parents[3] / "site/factions/ninth_hour/pith_adder.png",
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


skin = finish("Salt skin", (0.291, 0.103, 0.051))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Black ash", (0.014, 0.013, 0.014))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.318, 0.135, 0.022))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000498


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 88, -127, 112),
    (-207, 117, -94, 149),
    (-173, 124, -66, 175),
    (-121, 141, -33, 195),
    (-79, 166, -11, 213),
    (-41, 183, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the courier’s angled cheeks and deep gloating sneer.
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
    f = -11 * g(x - 113, z + 62, 56, 42) + 26 * g(x - 134, z + 113, 39, 46)
    f += 27 * g(x - 86, z - 3, 51, 31) - 27 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 49 * g(x, z + 43, 24, 52)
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


# Fit a separate complexion atlas to Pith. Fine pores and liver spots wrap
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
    - 0.271 * dapple(80, 2, 61, 39)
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
tone *= 1 - 0.461 * stubble
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.529, 0.294, 0.181]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windfall", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Pith • cheeks", width=W, height=D)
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
oval(head - 0.176 * Z, 0.059 * X, 0.069 * Y, 0.146 * Z, skin, torso, 26, 17)
sun = finish("Pit glow", (0.968, 0.226, 0.017), glow=1.126)
spark = finish("Sulphur", (1, 0.618, 0.191), glow=2.06)
for m, col in [(sun, (0.767, 0.169, 0.008, 1)), (spark, (1, 0.718, 0.158, 1))]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = col

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-13 + 36 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.009, 0.504)
    for r, d, m in [
        (0.0093, 0.00216, sun),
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
        z = 36 + 26 * sin(i * pi / 23) + 19 * (i / 33) ** 2 + s * 4 + rand(-3, 3)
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
    w = group(f"Ear.{s}")

    def leaf(t, v):
        a = tau * v
        k = t * (0.696 + 0.491 * cos(a))
        return pt(
            s * (182 + 205 * k * cos(a)),
            8 - 18 * t + 71 * t**2,
            -44 + 61 * t * sin(a) + 66 * k * cos(a),
        )

    grid(19, 34, lambda t, v: (leaf(t, v), w, (t, v)), blush)
    tube(
        lambda t: leaf(0.974, t), lambda t: 0.0062 - 0.0026 * cos(t * tau), w, skin, 41
    )
    tube(lambda t: leaf(0.561, 0.48 + 0.487 * t), 0.0041, w, fold, 17)


def mouth(u, v, k):
    x = 188 * (u - 0.5)
    z = (
        -168
        + (39 + 8 * (2 * u - 1)) * abs(2 * u - 1) ** 2
        + ((17 if k else -18) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((29 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (13.9 + 6.9 * sin(pi * v) - 14.9 * v**3))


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
    sable,
)
tar = finish("Pitch", (0.018, 0.014, 0.012))
hemp = finish("Hemp", (0.222, 0.142, 0.076))
pale = finish("Hemp fibre", (0.328, 0.236, 0.142))
soot = finish("Charcoal", (0.014, 0.011, 0.009))
patina = finish("Copper loop", (0.469, 0.216, 0.083), 0.69, 0.294)
scar = finish("Spar cut", (0.328, 0.13, 0.088))
iron = finish("Ash iron", (0.079, 0.067, 0.06), 0.739, 0.433)
edge = finish("Hammered edge", (0.38, 0.295, 0.211), 0.779, 0.341)
wine = finish("Fired hide", (0.151, 0.023, 0.012), 0.031, 0.571)
wax = finish("Old wax", (0.261, 0.017, 0.006), 0.104, 0.326)
ember = finish("A spoken name", (0.897, 0.131, 0.003), 0.096, 0.193, 1.574)
coal = finish("Flicker", (0.994, 0.487, 0.023), 0.031, 0.149, 1.874)
for m in [ember, coal]:
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        0.121,
        0.032,
        0.001,
        1,
    )
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = m.metallic
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = m.roughness
# His nostrils separate into a pair of long chitinous points.
oval(facepos(0, -72, 58), 0.036 * X, 0.042 * Y, 0.019 * Z, skin, H, 23, 13)
arc(
    [facepos(0, 37, 2), facepos(0, -46, 19), facepos(0, -71, 64)],
    lambda t: 0.017 + 0.011 * t,
    H,
    skin,
    13,
    9,
)
for s in sides:
    p = facepos(0, -68, 37)
    nose = [
        p + 0.011 * s * X,
        p + 0.069 * F + 0.026 * s * X - 0.013 * Z,
        p + 0.139 * F + 0.044 * s * X - 0.044 * Z,
        p + 0.191 * F + 0.056 * s * X - 0.136 * Z,
    ]
    arc(nose, lambda t: 0.0226 * (1 - t**1.731), H, skin, 21, 11)
    oval(nose[1] + 0.019 * s * X - 0.006 * Z, 0.004 * X, 0.011 * F, 0.005 * Z, fold, H)
    for j in range(7):
        t = rand(0.136, 0.748)
        bead(path(nose, t) + 0.021 * (1 - t**1.67) * Z, rand(0.0017, 0.0034), H, blush)
    for j in range(4):
        tube(
            lambda t: facepos(s * (47 + 53 * t + 4 * j), -87 - t * (63 + 3 * j), 1.1),
            lambda t: 0.0013 * sin(pi * t),
            H,
            skin if j % 2 else fold,
            13,
            5,
        )
    for i in range(43):
        p = facepos(s * rand(3, 63), rand(-249, -214), 4)
        q = p + rand(0.033, 0.08) * F - rand(0.021, 0.064) * Z
        arc(
            [p, p + 0.026 * F, q],
            lambda t: 0.0023 * (1 - t),
            H,
            hair if i % 3 else whisker,
            7,
            4,
        )
    # Receding, wiry curls begin behind each horn.
    for i in range(57):
        a = rand(0.971, 3.172)
        p = head + 0.071 * sin(a) * s * X + 0.081 * cos(a) * F + 0.078 * Z
        q = head + 0.127 * sin(a) * s * X + 0.143 * cos(a) * F + 0.106 * Z
        b = q + rand(0.011, 0.081) * Y - rand(0.041, 0.167) * Z
        tube(
            lambda u: path([p, q, b], u)
            + 0.014 * sin(17 * u + i) * X
            + 0.009 * cos(16 * u + i) * Z,
            lambda t: 0.0052 * (1 - t**1.7),
            H,
            hair,
            17,
            5,
        )
    p = head + 0.049 * s * X + 0.039 * F + 0.093 * Z
    arc(
        [
            p,
            p + 0.013 * s * X + 0.034 * Y + 0.069 * Z,
            p + 0.036 * s * X + 0.087 * Y + 0.117 * Z,
            p + 0.04 * s * X + 0.171 * Y + 0.141 * Z,
        ],
        lambda t: (0.036 + 0.002 * cos(41 * t)) * (1 - t**1.421),
        H,
        tar,
        41,
        9,
    )
for i in range(11):
    u = 0.093 + 0.081 * i
    p = mouth(u, 0, 1)
    d = mouth(u, 0, 0) - p
    arc([p, p + d * 0.686 + 0.0013 * F], lambda t: 0.0041 * (1 - t * t), H, linen, 6, 6)
w = group("Halo")
c = head + 0.238 * Z
for t in [-0.011, 0.011]:
    ring(c + t * Z, 0.269 * X, 0.269 * Y, 0.0074, w, iron, 51, 6)
grid(
    4,
    62,
    lambda t, v: (
        c + (0.023 * t - 0.011) * Z + 0.269 * (X * cos(v * tau) + Y * sin(v * tau)),
        w,
        (t, v),
    ),
    iron,
)
for j in range(14):
    d = sin(tau * j / 14) * X + cos(tau * j / 14) * Y
    arc(
        [c + 0.267 * d + 0.029 * Z, c + 0.267 * d, c + 0.267 * d - 0.093 * Z],
        lambda t: 0.013 * sin((1 - t) * pi) ** 0.611,
        w,
        brass,
        8,
        6,
    )
    bead(c + 0.28 * d, 0.0067, w, copper)
for s in sides:
    for j in range(47):
        p = head + 0.062 * s * X + 0.037 * Y + 0.083 * Z
        q = p + V((s * rand(0.007, 0.083), rand(0.028, 0.076), rand(-0.049, 0.071)))
        r = q + V((s * rand(0.004, 0.029), rand(0.021, 0.079), -rand(0.023, 0.083)))
        tube(
            lambda t: path([p, q, r], t)
            + 0.011 * sin(13 * t + j) * Z
            + 0.008 * cos(17 * t + j) * Y,
            lambda t: 0.0047 * (1 - t**2),
            H,
            hair if j % 2 else whisker,
            12,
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
            (0.791 * x + fold) * sin(a),
            -(0.812 * y + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(482 + 21 * sin(tau * v), 479 - 121 * u),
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


def flap(t, v, r=0):
    a = tau * v
    k = 0.199 + 0.089 * t + 0.014 * cos(13 * a + t * 5) + r
    return V(
        (
            k * sin(a),
            -k * cos(a) + 0.071 * t,
            1.134 - 0.411 * t + 0.091 * sin(3 * a) * t + 0.014 * cos(31 * a) * t,
        )
    )


def fw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.397) * ease(4 * abs(sin(tau * v))),
    )


grid(
    26,
    81,
    lambda t, v: (flap(t, v), fw(t, v), uv(531 + 39 * sin(tau * v), 648 + 181 * t)),
    panel,
)
for i in range(8):
    grid(
        16,
        8,
        lambda t, v: (
            flap(0.947 * t, (i + 0.121 * v) / 8, 0.006),
            fw(t, (i + 0.121 * v) / 8),
            (t, v),
        ),
        wine,
    )
for i in range(87):
    v = i / 87
    arc(
        [flap(0.97, v), flap(1, v) - rand(0.011, 0.056) * Z],
        0.0023,
        fw(0.97, v),
        leather,
        3,
        3,
    )
for i in range(5):
    t = 0.21 + 0.11 * i
    tube(lambda v: jerkin(t, (v - 0.5) * 2.071, 0.016), 0.017, jw(t), leather, 24)
    buckle(jerkin(t, 0.021, 0.039), 0.063, jw(t), 0.021)
for j in range(4):
    tube(
        lambda v: jerkin(0.841 + 0.038 * j, tau * v, 0.021 + 0.011 * j) + 0.006 * j * Z,
        0.014,
        torso,
        wine if j > 0 else leather,
        37,
        6,
    )
grid(
    29,
    9,
    lambda t, v: (
        jerkin(0.244 + 0.546 * t, -1.007 + 1.972 * t + 0.216 * (v - 0.5), 0.047),
        jw(0.244 + 0.546 * t),
        uv(509 + t * 36, 534 + 17 * v),
    ),
    panel,
)
w = group("Bag")
p = V((-0.216, -0.164, 0.997))
oval(p, 0.123 * X, 0.109 * Y, 0.166 * Z, leather, w, 22, 14)
for i in range(5):
    u = p + (0.034 * i - 0.071) * X + 0.103 * Z
    d = 0.055 * X + 0.166 * Z + 0.026 * cos(i * 7) * Z
    arc([u, u + d], 0.023, w, linen, 9, 11)
    ring(u + d * 0.667, 0.026 * X, 0.024 * Y, 0.004, w, wax)
    bead(u + d * 0.667 + 0.026 * F, 0.0091, w, wax)
grid(
    9,
    19,
    lambda t, v: (
        p
        + 0.228 * (v - 0.5) * X
        + 0.113 * F
        + (0.064 - 0.157 * t - 0.03 * sin(pi * v)) * Z,
        w,
        uv(329 + 89 * v, 654 + 113 * t),
    ),
    panel,
)
buckle(p + 0.134 * F - 0.047 * Z, 0, w, 0.031)
# A spade tail stays behind the messenger and follows the hips in six
# unequal bends. Blend the vertices across adjoining segments.
for i in range(6):

    def skinTail(t):
        a = max(0, min(5, i + t - 0.5))
        return mix(f"Tail.{int(a)}", f"Tail.{min(5,int(a)+1)}", ease(a - int(a)))

    tube(
        lambda t: path(tail, (i + t) / 6),
        lambda t: 0.026 - 0.0022 * (i + t),
        skinTail,
        wine,
        14,
        9,
    )
w = group("Tail.5")
p = tail[-1]
for s in sides:
    arc(
        [p - 0.041 * X + 0.069 * s * Z, p, p + 0.079 * X + 0.034 * Z],
        lambda t: 0.034 * sin(pi * t),
        w,
        wine,
        12,
        6,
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
        [0.092, 0.096, 0.11, 0.096, 0.074, 0.057, 0.048, 0.044, 0.039],
        lambda u, v: uv(231 + 16 * sin(tau * v), 852 + 379 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(198 + 21 * sin(tau * v), 1421 - 56 * u)),
        panel,
    )
    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (337, 1372))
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
        [0.087, 0.081, 0.076, 0.073, 0.06, 0.064, 0.053, 0.041, 0.027],
        lambda t, v: uv(273 + 22 * sin(v * tau), 451 + 156 * t),
    )
    for j in range(4):
        w = group(upper)

        def fold(t, v):
            return a + V(
                (
                    s * (0.176 * t + 0.017 * cos(11 * v * tau)),
                    0.131 * cos(v * tau),
                    0.093
                    - 0.171 * t
                    - 0.074 * j
                    + 0.081 * sin(v * tau)
                    + 0.024 * sin(9 * v * tau),
                )
            )

        grid(
            12,
            33,
            lambda t, v: (fold(t, v), w, uv(316 + 47 * v, 377 + 68 * t)),
            wine if j % 2 else panel,
        )
    textile(a, 0.106 * X, 0.114 * Y, 0.091 * Z, group(upper), (329, 407))
    for j in range(5):
        t = 0.576 + 0.071 * j
        tube(lambda v: sleeve(t, v), 0.0051, sw(t), copper if j % 2 else leather, 24)
    w = group(f"Hand.{s}")
    oval(h - 0.027 * Z, 0.046 * X, 0.051 * F, 0.068 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + 0.024 * (j - 1.5) * X + 0.06 * Z
            u = [
                p - 0.039 * F + 0.048 * Z,
                p + 0.028 * F + 0.029 * Z,
                p + 0.031 * F - 0.011 * Z,
                p - 0.017 * F - 0.016 * Z,
            ]
        else:
            p = fork + (0.027 - 0.026 * j) * Z
            u = [
                p + 0.037 * X - 0.041 * F,
                p + 0.039 * X + 0.009 * F,
                p - 0.024 * X + 0.037 * F,
                p - 0.027 * X + 0.011 * F,
            ]
        arc(u, lambda t: 0.0126 - 0.004 * t, w, skin, 12, 6)
        for k in u[1:3]:
            bead(k, 0.012, w, skin)
        arc([u[2], u[-1]], lambda t: 0.007 * (1 - t * t), w, iron, 4, 4)
    arc(
        [h, h - 0.043 * s * X + 0.036 * F, h - 0.024 * s * X + 0.057 * F - 0.026 * Z],
        0.015,
        group(f"Thumb.{s}"),
        skin,
    )
w = group("Fork")
arc([fork - 0.139 * Z, fork + 0.124 * Z], 0.016, w, copper)
for s in sides:
    arc(
        [
            fork + 0.076 * Z,
            fork + 0.044 * s * X + 0.113 * Z,
            fork + 0.047 * s * X + 0.286 * Z,
            fork + 0.067 * s * X + 0.372 * Z,
            fork + 0.043 * s * X + 0.421 * Z,
        ],
        lambda t: 0.011 * (1 - t**4),
        w,
        brass,
        24,
        7,
    )
for t in [-0.121, -0.097, 0.063]:
    ring(fork + t * Z, 0.019 * X, 0.019 * F, 0.004, w, brass, 17)
w = group("Lantern")
ring(grip, 0.046 * X, 0.059 * Z, 0.009, w, iron, 23)
for t in [-0.049, -0.156, -0.428, -0.512]:
    p = grip + t * Z
    r = 0.107 if -0.48 < t < -0.107 else 0.054
    ring(p, r * X, r * F, 0.013, w, iron, 29)
    ring(p + 0.013 * Z, r * X, r * F, 0.004, w, brass, 29)
for i in range(7):
    d = X * cos(tau * i / 7) + F * sin(tau * i / 7)
    arc(
        [
            grip - 0.046 * Z,
            grip - 0.151 * Z + 0.109 * d,
            grip - 0.286 * Z + 0.099 * d,
            grip - 0.429 * Z + 0.109 * d,
            grip - 0.529 * Z,
        ],
        0.0083,
        w,
        copper,
        25,
    )
    arc([grip - 0.163 * Z + 0.104 * d, grip - 0.221 * Z + 0.101 * d], 0.0037, w, brass)
    bead(grip - 0.157 * Z + 0.109 * d, 0.012, w, brass)
w = group("Whisper")
for i in range(3):
    tube(
        lambda t: grip
        + (0.213 * t - 0.397) * Z
        + 0.028 * sin(t * 9 + i * 0.613) * X
        + 0.027 * cos(t * 9 + i * 0.613) * F,
        lambda t: 0.019 * sin(pi * t),
        w,
        coal if i == 0 else ember,
        23,
        7,
    )

mesh.finish("Errand to the cooling pit")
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
        + 0.319 * inhale
        - 0.354 * vent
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
            0.127
            + 0.049 * breath
            - 0.124 * inhale
            + 0.081 * vent
            + 0.112 * hit
            - 0.136 * trace,
        )
        @ Q(
            X,
            -0.069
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
            f"Ear.{s}",
            Q(
                Y,
                s
                * (
                    0.093 * sin(2 * p)
                    + 0.124 * step
                    - 0.217 * inhale
                    + 0.338 * vent
                    + 0.164 * hit
                    - 0.171 * trace
                    + 0.261 * bow
                ),
            ),
        )
    key(
        "Fork",
        Q(
            Y,
            0.039 * breath
            + 0.051 * step
            + 0.063 * inhale
            - 0.109 * vent
            + 0.114 * hit
            + 0.153 * trace,
        ),
    )
    key(
        "Bag",
        Q(
            X,
            -0.129
            + 0.031 * breath
            - 0.179 * step * max(0, cos(p))
            - 0.106 * inhale
            - 0.117 * vent
            + 0.083 * hit
            - 0.177 * trace
            - 0.143 * bow,
        ),
    )
    key(
        "Lantern",
        Q(
            X,
            0.091 * breath
            + 0.361 * step * cos(p - 0.577)
            - 0.673 * inhale
            + 0.615 * vent
            + 0.31 * hit
            - 0.351 * trace
            - 0.241 * bow,
        ),
    )
    key(
        "Halo",
        Q(
            Z,
            0.031 * sin(p)
            + 0.083 * step
            - 0.339 * inhale
            + 0.617 * vent
            + 0.087 * hit
            - 0.309 * trace
            - 0.163 * bow,
        ),
    )
    key(
        "Whisper",
        Q(
            Z,
            0.346 * sin(2 * p)
            + 0.371 * step
            - 0.661 * inhale
            + 2.29 * vent
            + 0.91 * hit
            - 0.716 * trace
            - 0.376 * bow,
        ),
    )
    for i in range(6):
        key(
            f"Tail.{i}",
            Q(
                Y,
                0.096 * sin(p - i * 0.599)
                + 0.047 * step * cos(p - 0.823 * i)
                + 0.098 * inhale
                - 0.097 * vent
                + 0.138 * hit
                - 0.041 * trace
                + 0.071 * bow,
            )
            @ Q(
                Z,
                0.104 * cos(p - i * 0.519)
                + 0.052 * step
                - 0.069 * inhale
                + 0.196 * vent
                - 0.041 * hit
                + 0.053 * trace,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s > 0:
            hand = (
                Q(
                    Z,
                    -0.047
                    + 0.049 * breath
                    - 0.074 * step * cos(p)
                    + 0.133 * inhale
                    - 0.167 * vent
                    - 0.051 * hit
                    + 0.187 * trace,
                )
                @ Q(
                    Y,
                    0.039
                    + 0.037 * breath
                    + 0.11 * step
                    + 0.276 * inhale
                    - 0.046 * vent
                    - 0.063 * hit
                    - 0.197 * trace
                    + 0.141 * bow,
                )
                @ Q(
                    X,
                    0.064
                    + 0.046 * cos(p)
                    + 0.194 * step * cos(p)
                    - 0.319 * inhale
                    + 1.663 * vent
                    + 0.289 * recover
                    - 0.257 * hit
                    + 0.103 * listen
                    + 0.116 * trace
                    + 0.391 * kneel,
                )
            )
            target = h + V(
                (
                    0.032 * breath
                    + 0.046 * step
                    + 0.174 * inhale
                    - 0.307 * vent
                    + 0.031 * hit
                    + 0.079 * trace
                    + 0.083 * kneel,
                    -0.046 * breath
                    - 0.118 * step * cos(p)
                    + 0.271 * inhale
                    - 0.497 * vent
                    - 0.055 * hit
                    - 0.119 * trace
                    - 0.064 * bow,
                    0.031
                    + 0.037 * cos(p)
                    - 0.057 * step
                    + 0.297 * inhale
                    - 0.121 * vent
                    + 0.117 * hit
                    + 0.186 * trace
                    - 0.159 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                -0.07
                + 0.073 * breath
                - 0.067 * step * cos(p)
                - 0.271 * inhale
                + 0.223 * vent
                - 0.198 * hit
                - 0.347 * listen,
            ) @ Q(
                X,
                0.017
                + 0.037 * breath
                - 0.136 * step * cos(p)
                - 0.265 * inhale
                + 0.134 * vent
                + 0.291 * hit
                - 0.173 * trace
                - 0.074 * kneel,
            )
            target = h + V(
                (
                    0.051 * breath
                    - 0.031 * step
                    - 0.063 * inhale
                    - 0.139 * vent
                    - 0.021 * hit
                    + 0.164 * trace
                    - 0.069 * bow,
                    -0.044 * breath
                    - 0.14 * step * cos(p)
                    - 0.236 * inhale
                    + 0.259 * vent
                    - 0.066 * hit
                    - 0.284 * trace
                    - 0.047 * bow,
                    0.091
                    + 0.047 * cos(p)
                    + 0.077 * step
                    + 0.334 * inhale
                    + 0.109 * vent
                    + 0.187 * hit
                    + 0.716 * trace
                    + 0.121 * kneel,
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
