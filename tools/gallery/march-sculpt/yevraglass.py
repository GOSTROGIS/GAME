"""Yevra Glass • Seam witness. Blender 4.3 -- model.glb."""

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
    "Yevra Glass", bpy.data.armatures.new("The Black Signal")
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
rng = random.Random(174416)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.029, 1.963))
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
    elbow = V(
        (
            s * 0.561 if s < 0 else 0.383,
            -0.068 if s < 0 else -0.052,
            1.766 if s < 0 else 1.32,
        )
    )
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.572, -0.231, 2.115)) if s < 0 else V((0.556, -0.293, 1.176))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.064 * Z, f"Hand.{s}")
    joint(f"Seam.{s}", chest + 0.141 * X * s, chest - 0.579 * Z + 0.513 * s * X, "Root")
    joint(
        f"Prism.{s}",
        head + 0.113 * s * X - 0.077 * Z,
        head + 0.119 * s * X - 0.189 * Z,
        "Head",
    )
grip = arms[1][2] - 0.037 * Z + 0.055 * F
joint("Crescent", grip, grip + 0.657 * Z, "Hand.1")
joint("Crown", head + 0.127 * Y, head + 0.132 * Y + 0.291 * Z, "Head")
joint("Pulse", arms[-1][2], arms[-1][2] + 0.127 * X, "Hand.-1")
for j in range(4):
    joint(
        f"Talon.{j}",
        arms[-1][2] + 0.056 * X + 0.036 * Z,
        arms[-1][2] + 0.192 * X + 0.067 * Z,
        "Hand.-1",
    )

mesh.sculpt()
panel = mesh.front = paint(
    "Salt taffeta",
    Path(__file__).resolve().parents[3] / "site/factions/black_signal/yevra_glass.png",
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
        bs.inputs["Base Color"].default_value = (*color, 1)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Emission Color"].default_value = (*color, 1)
        bs.inputs["Emission Strength"].default_value = glow
    return m


cyan = finish("Touch", (0.003, 0.681, 0.993), 0.093, 0.221, 2.317)
pink = finish("Command", (0.966, 0.002, 0.281), 0.133, 0.227, 2.241)
bright = finish("Splinter", (0.479, 0.617, 0.805), 0.879, 0.181, 0.477)
silver = finish("Liquid mirror", (0.279, 0.274, 0.349), 0.843, 0.203)
jet = finish("Night violet", (0.022, 0.006, 0.043), 0.461, 0.249)
bronze = finish("Salt gold", (0.268, 0.119, 0.087), 0.74, 0.249)
amethyst = finish("Amethyst", (0.093, 0.019, 0.127), 0.617, 0.208)
tar = finish("Cracked heel", (0.011, 0.008, 0.021), 0.243, 0.427)

sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Honey", (0.169, 0.093, 0.048), 0.13, 0.33)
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


skin = finish("Salt skin", (0.279, 0.202, 0.307))
blush = finish("Warm ochre", (0.141, 0.049, 0.136))
fold = finish("Folds", (0.029, 0.003, 0.018))
hair = finish("Sloe curls", (0.014, 0.009, 0.012))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.032, 0.006, 0.041))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000533


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 91, -98, 112),
    (-207, 147, -67, 149),
    (-173, 161, -39, 175),
    (-121, 174, -18, 195),
    (-79, 191, -3, 213),
    (-41, 181, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the witness’s cracked eyes and upturned grin.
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


# Fit a separate complexion atlas to Yevra. Fine pores and liver spots wrap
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
for j in range(135):
    i = rng.randrange(W)
    k = rng.randrange(122, 216) if j % 4 else rng.randrange(34, D - 19)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.559, 0.466, 0.577]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Wax face", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Yevra • weathered cheeks", width=W, height=D)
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
            -8 + 11 * u + sin(pi * u) * (-12.9 + 31.5 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.477 - s * 0.021, 0.501)
    for r, d, m in [
        (0.0091, 0.00191, cyan if s < 0 else pink),
        (0.0047, 0.0028, sable),
    ]:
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
            lambda u: aperture(u, k) + 0.0008 * F, 0.0023 if k else 0.0007, H, fold, 25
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
    x = 201 * (u - 0.5)
    z = (
        -168
        + 51 * abs(2 * u - 1) ** 2
        + ((23 if k else -23) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((39 if k else -39) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (10.7 + 4.9 * sin(pi * v) - 11.4 * v**3))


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
rgba[:, :, :3] = np.array([0.435, 0.362, 0.428]) + grad * np.array(
    [-0.323, -0.286, -0.313]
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
# A silver fault from pupil to pupil, with paired hairline fractures.
for i in range(13):
    u = 0.109 + 0.061 * i
    for k in [0, 1]:
        p = mouth(u, 0, k) + 0.001 * F
        q = mouth(u, 0, 1 - k) + 0.001 * F
        arc(
            [p, p.lerp(q, 0.531 if k else 0.409)],
            lambda t: 0.0033 * (1 - 0.988 * t),
            H,
            pearl,
            6,
            6,
        )
for s in sides:

    def fissure(t):
        x = 175 * t
        z = 6 * sin(32 * t) + 4 * cos(81 * t) + 11 * s * t - 6
        if 0.312 < t < 0.581:
            z -= 11
        return facepos(s * x, z, 6)

    tube(fissure, 0.00167, H, bright, 81, 6)
    for i in range(6):
        t = 0.601 + 0.068 * i
        p = fissure(t)
        d = s * X + (-1) ** i * Z
        arc(
            [p, p + 0.012 * d, p + 0.013 * d + 0.008 * Z, p + 0.028 * d],
            lambda u: 0.001 * (1 - u),
            H,
            bright,
            9,
            4,
        )
    p = head + 0.113 * s * X - 0.077 * Z
    ring(p, 0.011 * X, 0.018 * Z, 0.0026, H, silver)
    arc(
        [p - 0.01 * Z, p - 0.045 * Z, p - 0.103 * Z],
        lambda t: 0.016 * sin(pi * t),
        group(f"Prism.{s}"),
        amethyst,
        5,
        4,
    )
    bead(p - 0.097 * Z, 0.005, group(f"Prism.{s}"), pink)
# Coiled black wings of hair sweep back into two hooked points.
oval(head + 0.08 * Y + 0.061 * Z, 0.141 * X, 0.121 * Y, 0.139 * Z, hair, H, 27, 16)
for s in sides:
    for i in range(43):
        v = i / 42
        a = 0.037 + 2.201 * v
        p = head + 0.128 * X * sin(a) * s - 0.141 * Y * cos(a) + (0.112 - 0.169 * v) * Z
        q = head + 0.228 * s * X + 0.046 * Y + (0.115 - 0.161 * v) * Z
        r = head + 0.164 * s * X + 0.093 * Y + 0.222 * Z

        def swirl(t):
            return path(
                [
                    p,
                    p + 0.028 * Z + 0.062 * s * X,
                    q,
                    q + 0.026 * s * X + 0.123 * Z,
                    r,
                    r + 0.052 * X * s + 0.043 * Z,
                ],
                t,
            )

        tube(swirl, lambda t: 0.018 * (1 - t**2), H, hair, 23, 7)
        tube(lambda t: swirl(t) + 0.021 * (1 - t * t) * F, 0.0017, H, jet, 24, 5)


def crystal(a, b, width, w, m, light):
    axis = (b - a).normalized()
    u = axis.cross(Y).normalized()
    v = axis.cross(u)

    def point(t, j):
        d = cos(tau * j / 4) * u + sin(tau * j / 4) * v
        return a.lerp(b, t) + d * width * (
            0.32 + 0.78 * t / 0.55 if t < 0.55 else 1.1 * (1 - t) / 0.45
        )

    for j in range(4):
        p = point(0, j)
        q = point(0.55, j)
        grid(
            2,
            1,
            lambda t, k: (
                point(1.1 * t if t < 0.8 else 1, j).lerp(
                    point(1.1 * t if t < 0.8 else 1, j + 1), k
                ),
                w,
                (t, k),
            ),
            m if j % 2 else jet,
        )
        arc([p, q, b], 0.002, w, silver, 5, 4)
        if light:
            arc(
                [q.lerp(b, 0.491), b], lambda t: 0.008 * (1 - 0.866 * t), w, light, 8, 5
            )


w = group("Crown")
for j in range(7):
    d = Q(Y, 0.467 * (j - 3)) @ Z
    p = head + 0.128 * Y
    crystal(
        p + 0.109 * d,
        p + (0.411 + 0.081 * cos((j - 3) * 0.619)) * d,
        0.049,
        w,
        amethyst,
        pink,
    )
# Narrow lapidary highlights separate the hooked hair from the diadem.
for s in sides:
    for j in range(13):
        v = j / 13
        p = head + 0.012 * s * X + 0.126 * F + 0.092 * Z
        q = head + 0.197 * s * X + 0.097 * F + (0.041 + 0.043 * v) * Z
        r = head + 0.232 * s * X + 0.015 * Y + 0.194 * Z
        arc(
            [p, p + 0.074 * s * X + 0.071 * v * Z, q, r, r - 0.027 * s * X + 0.033 * Z],
            lambda t: 0.0024 * (1 - t),
            H,
            amethyst,
            26,
            5,
        )
    for i in range(4):
        a = s * (0.591 + 0.128 * i)
        p = head + 0.092 * F + 0.058 * Z
        d = Q(Y, a) @ Z
        arc(
            [p + 0.118 * d, p + 0.236 * d, p + 0.247 * d + 0.023 * Y],
            lambda t: 0.0036 * (1 - t),
            H,
            bronze,
            13,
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
            (x * 0.911 + fold) * sin(a),
            -(y * 0.974 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(579 + 31 * sin(tau * v), 646 - 193 * u),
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


# Coloured tiers of silk catch the light from their own hanging
# prisms. Facing and lining share the same skirt pivots.
def silk(j, t, v, d=0):
    a = v * tau
    u = 0.441 + 0.135 * j
    k = (
        0.209
        + 0.023 * (2 - j)
        + (0.311 + 0.043 * j) * t
        + 0.046 * t * sin(9 * a - 2 * t)
        + 0.026 * sin(17 * a + t * 6)
        + d
    )
    z = (
        1.169
        - (u * t)
        + 0.086 * t * cos(3 * a + t * 0.391)
        + 0.085 * t * cos(a)
        + 0.041 * t * sin(11 * a)
    )
    return V((k * sin(a), -(k - 0.008) * cos(a) + 0.059 * t, z))


def silkW(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v<.5 else -1}",
        ease(t / 0.577) * ease(abs(sin(tau * v)) * 3),
    )


for j in range(3):
    grid(
        28,
        97,
        lambda t, v: (
            silk(j, t, v),
            silkW(t, v),
            uv(224 + 193 * (0.5 + 0.49 * sin(3 * tau * v)), 684 + 137 * j + 158 * t),
        ),
        panel,
    )
    tube(lambda v: silk(j, 1, v), 0.0044, lambda v: silkW(1, v), silver, 143, 5)
    for i in range(59):
        v = i / 59
        p = silk(j, 1, v)
        r = rand(0.041, 0.092)
        if p.z < 0.157:
            r = 0.022
        w = silkW(1, v)
        arc(
            [p, p - 0.49 * r * Z, p - r * Z],
            lambda t: 0.012 * sin(pi * t),
            w,
            silver if i % 3 else amethyst,
            4,
            4,
        )
        if i % 4 == 0:
            bead(p - r * Z, 0.0052, w, cyan if j % 2 else pink)
# Fluted cuirass of ten overlapping chevrons.
for j in range(10):

    def plate(t, v):
        d = 0.031 + 0.023 * t
        p = jerkin(0.883 - 0.074 * j - 0.129 * t, tau * v, d)
        p.z -= 0.123 * (1 - abs(sin(tau * v)) ** 0.68)
        return p

    w = jw(0.825 - 0.074 * j)
    grid(8, 65, lambda t, v: (plate(t, v), w, (v, t)), amethyst if j % 3 == 0 else jet)
    tube(lambda v: plate(1, v), 0.004, w, bronze, 65, 5)
    tube(lambda v: plate(0.976, (v - 0.5) * 0.257) + 0.004 * F, 0.005, w, pink, 29, 6)
    bead(plate(0.961, 0) + 0.011 * F, 0.008, w, bright)
for j in range(12):
    a = tau * j / 12
    p = jerkin(0.769, a, 0.032)
    d = sin(a) * X + cos(a) * F
    crystal(p, p + 0.171 * Z + 0.061 * d, 0.041, torso, jet, None)
# Two broken helical signals move independently of the skirt.
for s in sides:
    w = group(f"Seam.{s}")

    def signal(t, r=0):
        a = s * 0.861 + tau * (t * 1.253 - 0.327)
        k = 0.728 + 0.044 * sin(tau * t) + r
        return V(
            (k * sin(a), -k * cos(a), 0.324 + 1.218 * t + 0.153 * s * cos(tau * t))
        )

    for j in range(3):
        tube(
            lambda t: signal(t, 0.014 * j),
            lambda t: (0.007 if j == 0 else 0.0021) * sin(pi * t) ** 0.7,
            w,
            cyan if s > 0 else pink,
            103,
            5,
        )
    for j in range(17):
        t = 0.051 + j * 0.054
        bead(
            signal(t, rand(0.012, 0.043)),
            rand(0.0027, 0.007),
            w,
            cyan if s > 0 else pink,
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
    # Three pointed scales per shoulder. The listening arm bears
    # seven moving metal bangles for the rhythm of the tapped message.
    oval(a, 0.137 * X, 0.128 * Y, 0.127 * Z, jet, group(upper), 23, 16)
    for i in range(3):

        def barb(t, v):
            u = 0.069 + 0.109 * i + 0.151 * t
            d = path([a, k, h], u)
            return (
                d.lerp(sleeve(u, v), 1.212 + 0.128 * t - 0.936 * t**3)
                + t * t * (0.186 - 0.024 * i) * s * X
                + t * t * Z * (0.196 - 0.197 * i) * (0.713 + 0.287 * sin(tau * v))
            )

        grid(
            13,
            37,
            lambda t, v: (barb(t, v), group(upper), (t, v)),
            jet if i % 2 else amethyst,
        )
        tube(lambda v: barb(1, v), 0.0047, group(upper), bronze, 37, 5)
        if i == 0:
            tube(lambda v: barb(0.881, v), 0.004, group(upper), pink, 37)
    if s > 0:
        for i in range(4):
            u = 0.529 + 0.1 * i

            def guard(t, v):
                q = u + 0.156 * t
                d = path([a, k, h], q)
                return d.lerp(sleeve(q, v), 1.337 - 0.219 * t)

            grid(8, 21, lambda t, v: (guard(t, v), group(lower), (t, v)), amethyst)
            tube(lambda v: guard(0, v), 0.005, group(lower), silver, 21)
    else:
        for i in range(7):
            u = 0.587 + 0.056 * i
            tube(lambda v: sleeve(u, v), 0.021, group(lower), amethyst, 27)
            tube(
                lambda v: sleeve(u, v)
                + (sleeve(u, v) - path([a, k, h], u)).normalized() * 0.021,
                0.006,
                group(lower),
                pink,
                31,
            )
    w = group(f"Hand.{s}")
    oval(h, 0.047 * X, 0.043 * F, 0.052 * Z, skin, w)
    if s > 0:
        for i in range(4):
            p = grip + (0.039 - 0.024 * i) * Z
            seq = [
                p - 0.042 * F + 0.039 * X,
                p + 0.016 * F + 0.047 * X,
                p + 0.042 * F + 0.023 * X,
                p + 0.031 * F - 0.016 * X,
                p + 0.019 * F - 0.029 * X,
            ]
            arc(seq, lambda t: 0.013 - 0.005 * t, w, skin, 15, 8)
            arc(
                [seq[-1], seq[-1] - 0.047 * X - 0.025 * Z],
                lambda t: 0.009 * (1 - t),
                w,
                jet,
                7,
                6,
            )
        arc(
            [
                h,
                h - 0.043 * X + 0.031 * F,
                grip - 0.031 * X + 0.047 * Z,
                grip + 0.011 * F + 0.041 * Z,
            ],
            0.016,
            group("Thumb.1"),
            skin,
        )
    else:
        oval(h + 0.053 * X + 0.035 * Z, 0.086 * X, 0.049 * Y, 0.023 * Z, skin, w)
        for j in range(4):
            p = h + 0.089 * X + 0.029 * Z + (0.031 - 0.021 * j) * Y
            d = V((0.124 - 0.009 * j, 0.062 - 0.031 * j, 0.031 - 0.017 * j))
            arc(
                [p, p + 0.51 * d + 0.019 * Z, p + d, p + 1.23 * d - 0.021 * Z],
                lambda t: 0.012 - 0.006 * t,
                group(f"Talon.{j}"),
                skin,
                13,
                7,
            )
            arc(
                [p + 1.19 * d - 0.019 * Z, p + 1.46 * d - 0.059 * Z],
                lambda t: 0.008 * (1 - t),
                group(f"Talon.{j}"),
                silver,
                7,
                5,
            )
        arc(
            [
                h,
                h + 0.028 * X + 0.043 * F,
                h + 0.069 * X + 0.076 * F + 0.029 * Z,
                h + 0.093 * X + 0.083 * F + 0.019 * Z,
            ],
            lambda t: 0.018 - 0.011 * t,
            group("Thumb.-1"),
            skin,
        )
# The crescent curves away from the hand. Silver teeth line the concave edge.
w = group("Crescent")
arc([grip - 0.159 * Z, grip + 0.166 * Z], 0.019, w, jet, 18, 11)
for t in [-0.14, -0.067, 0.087, 0.118]:
    ring(grip + t * Z, 0.031 * X, 0.031 * Y, 0.006, w, silver, 17)
crystal(grip - 0.119 * Z, grip - 0.248 * Z, 0.029, w, amethyst, cyan)


def hook(t, v):
    a = -1.348 + 3.179 * t
    d = X * cos(a) + Z * sin(a)
    k = 0.284 + sin(pi * t) ** 0.723 * (0.046 * cos(tau * v) + 0.022)
    return grip - 0.062 * X + 0.391 * Z + d * k + 0.023 * Y * sin(tau * v) * sin(pi * t)


grid(61, 17, lambda t, v: (hook(t, v), w, (t, v)), silver)
for i in [0, 0.5]:
    tube(lambda t: hook(t, i), lambda t: 0.009 * sin(pi * t), w, cyan, 61, 6)
for j in range(16):
    t = 0.071 + 0.053 * j
    p = hook(t, 0.5)
    q = p.lerp(grip - 0.062 * X + 0.391 * Z, 0.169)
    arc([p, q + 0.016 * Z], lambda t: 0.013 * (1 - t), w, cyan, 8, 5)
# A pair of open signal coils turns about the raised wrist.
w = group("Pulse")
p = arms[-1][2]
for i in [0, 1]:
    tube(
        lambda t: p + Q(Z, tau * t) @ (0.219 * X) + (0.204 * t - 0.186 * i) * Z,
        lambda t: 0.006 * sin(pi * t),
        w,
        cyan if i else pink,
        51,
        5,
    )

mesh.finish("A borrowed dance")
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
        -0.045
        + 0.084 * breath
        + 0.093 * step * cos(p)
        + 0.411 * inhale
        - 0.427 * vent
        + 0.246 * hit
        - 0.361 * trace,
    ) @ Q(
        X,
        0.039
        + 0.035 * cos(p)
        + 0.077 * step
        - 0.211 * inhale
        + 0.158 * vent
        - 0.186 * hit
        + 0.157 * back
        + 0.319 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.093
            + 0.168 * breath
            - 0.331 * inhale
            + 0.312 * vent
            - 0.315 * hit
            - 0.531 * trace,
        )
        @ Q(X, -0.131 + 0.046 * cos(p) - 0.156 * inhale - 0.231 * listen + 0.317 * bow),
    )
    key(
        "Crown",
        Q(
            Y,
            0.037
            + 0.089 * breath
            + 0.124 * step * cos(p)
            - 0.218 * inhale
            + 0.213 * vent
            - 0.173 * hit
            - 0.272 * trace
            + 0.169 * bow,
        ),
    )
    key(
        "Pulse",
        Q(
            Z,
            0.771 * breath
            + 1.189 * step * cos(p)
            - 1.479 * inhale
            + 1.951 * vent
            - 1.154 * hit
            + 0.942 * trace
            - 0.764 * kneel,
        ),
    )
    key(
        "Crescent",
        Q(
            X,
            0.032 * breath
            - 0.061 * step * cos(p)
            + 0.087 * inhale
            - 0.068 * vent
            - 0.041 * hit
            + 0.119 * trace,
        ),
    )
    for j in range(4):
        staccato = cue(2 + j * 6, 6 + j * 6, 8 + j * 6, 17 + j * 6)
        key(
            f"Talon.{j}",
            Q(
                Y,
                0.087 * sin(p + 0.638 * j)
                - 0.109 * step
                + 0.379 * staccato
                + 0.317 * vent
                - 0.198 * hit
                + 0.139 * trace * sin(3 * p + j)
                + 0.22 * kneel,
            ),
        )
    for s in sides:
        key(
            f"Seam.{s}",
            Q(
                Z,
                0.258 * sin(p + s * 0.897)
                + s
                * (
                    0.889 * step * cos(p)
                    - 1.113 * inhale
                    + 1.426 * vent
                    + 0.462 * hit
                    + 1.229 * trace
                    - 0.573 * bow
                ),
            ),
        )
        key(
            f"Prism.{s}",
            Q(
                X,
                0.087 * breath
                + 0.098 * step * cos(p)
                + 0.211 * inhale
                - 0.301 * vent
                + 0.319 * hit
                - 0.191 * trace
                - 0.266 * bow,
            ),
        )
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.018
                + 0.013 * breath
                - 0.276 * step * max(0, cos(p) * s)
                - 0.046 * vent
                - 0.084 * hit
                - 0.039 * trace
                - 0.096 * kneel,
            )
            @ Q(Y, -s * (0.031 + 0.023 * step + 0.029 * inhale + 0.046 * hit)),
        )
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.027 * breath
                + 0.041 * step * cos(p)
                + 0.059 * inhale
                - 0.036 * vent
                + 0.051 * hit
                - 0.077 * listen
                + 0.033 * kneel,
            ),
        )
    for s, (a, k, h) in arms.items():
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y,
                -0.039
                + 0.129 * breath
                - 0.071 * step
                - 0.162 * inhale
                + 0.283 * vent
                + 0.124 * hit
                - 0.137 * trace,
            ) @ Q(
                X,
                0.036
                + 0.085 * breath
                + 0.113 * step * cos(p)
                - 0.169 * inhale
                + 0.089 * vent
                - 0.184 * hit
                + 0.195 * trace
                + 0.261 * kneel,
            )
            target = h + V(
                (
                    -0.044 * breath
                    - 0.061 * step
                    - 0.139 * inhale
                    - 0.146 * vent
                    + 0.054 * hit
                    + 0.135 * trace,
                    -0.043 * breath
                    - 0.119 * step * cos(p)
                    - 0.263 * inhale
                    + 0.339 * vent
                    + 0.115 * hit
                    - 0.129 * trace
                    - 0.237 * bow,
                    0.052 * cos(p)
                    - 0.087 * step
                    - 0.128 * inhale
                    - 0.297 * vent
                    - 0.221 * hit
                    + 0.094 * trace
                    - 0.611 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.094
                + 0.049 * breath
                + 0.063 * step
                + 0.627 * inhale
                - 0.096 * vent
                + 0.086 * hit
                + 0.068 * trace,
            ) @ Q(
                X,
                0.039
                + 0.065 * breath
                + 0.227 * step * cos(p)
                - 0.631 * inhale
                + 1.627 * vent
                - 0.419 * hit
                + 0.263 * trace
                - 0.061 * kneel,
            )
            target = h + V(
                (
                    0.038 * breath
                    + 0.059 * step
                    + 0.271 * inhale
                    - 0.451 * vent
                    - 0.078 * hit
                    + 0.128 * trace,
                    -0.02 * breath
                    + 0.093 * step * cos(p)
                    + 0.243 * inhale
                    - 0.657 * vent
                    + 0.112 * hit
                    - 0.147 * trace
                    - 0.091 * bow,
                    0.048
                    + 0.031 * breath
                    + 0.127 * step
                    + 0.458 * inhale
                    + 0.291 * vent
                    + 0.161 * hit
                    + 0.481 * trace
                    + 0.039 * bow,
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
