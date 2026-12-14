"""Dara Kest • Keeper of the Unwalked Season. Blender 4.3 -- model.glb."""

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
    "Dara Kest", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(58147)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.022, 1.926))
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
    shoulder = V((s * 0.261, 0, 1.641))
    elbow = V((s * 0.382, -0.039, 1.296))
    wrist = V((s * 0.447, -0.164 - 0.046 * s, 1.032 + 0.024 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
plait = [
    V(p)
    for p in [
        (-0.079, 0.063, 1.924),
        (-0.139, -0.083, 1.889),
        (-0.207, -0.213, 1.801),
        (-0.203, -0.259, 1.711),
        (-0.177, -0.298, 1.575),
        (-0.136, -0.307, 1.444),
    ]
]
for j in range(5):
    joint(f"Plait.{j}", plait[j], plait[j + 1], "Head" if j == 0 else f"Plait.{j-1}")
vanes = []
for i in range(7):
    a = V((0.119 + 0.026 * i, -0.219 + 0.024 * i, 1.756 - 0.004 * i))
    vanes.append(a)
    joint(f"Vane.{i}", a, a + 0.175 * X - 0.205 * Z, "Chest")
for s in sides:
    h = arms[s][2]
    joint(f"Thumb.{s}", h + 0.029 * F, h - 0.09 * Z, f"Hand.{s}")
    joint(f"Chalk.{s}", h - 0.067 * Z, h - 0.152 * Z, f"Hand.{s}")
    a = V((s * 0.204, -0.183, 1.159))
    joint(f"Survey.{s}", a, a - 0.271 * Z, "Root")
    joint(f"Lock.{s}", head + s * 0.093 * X, head + s * 0.11 * X - 0.163 * Z, "Head")
for i in range(6):
    p = V((0.136 * (-1) ** i, -0.511 - 0.349 * i, 0.034))
    joint(f"Pine.{i}", p, p + 0.174 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "March wool",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-dara_kest_heat_mourner.webp",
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
eye = finish("Ox eye", (0.073, 0.056, 0.022), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.051, 0.029, 0.021))
leather = finish("Saddle hide", (0.043, 0.027, 0.018))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.287, 0.173, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.106, 0.065, 0.033), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 578, 1 - y / 880)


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


skin = finish("Cold palms", (0.332, 0.161, 0.113))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.036, 0.021, 0.015))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.176, 0.123, 0.083), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000521


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 107, -98, 112),
    (-207, 141, -67, 149),
    (-173, 151, -39, 175),
    (-121, 167, -18, 195),
    (-79, 181, -3, 213),
    (-41, 184, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the ecologist’s broad cheeks and short brow.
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
    f += 23 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 39 * g(x, z + 38, 31, 52)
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


# Fit a separate complexion atlas to Dara. Fine pores and liver spots wrap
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


tone = np.random.default_rng(9348).normal(0.931, 0.058, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.507 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.029
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.601, 0.428, 0.357]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windburn", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Dara • weathered cheeks", width=W, height=D)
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
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-11.9 + 28 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.461 + s * 0.019, 0.529)
    for r, d, m in [(0.0083, 0.0017, eye), (0.0047, 0.0028, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00137, H, pearl)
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
    oval(facepos(s * 28, -104, 1), 0.006 * X, 0.002 * F, 0.0021 * Z, umber, H)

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
rgba[:, :, :3] = np.array([0.571, 0.376, 0.313]) + grad * np.array(
    [-0.059, -0.124, -0.111]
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
tar = finish("Sole", (0.021, 0.016, 0.014), 0.137, 0.591)
chalk = finish("Frost chalk", (0.644, 0.589, 0.535), rough=0.829)
bone = finish("Wool thread", (0.421, 0.351, 0.267), rough=0.829)
iron = finish("Survey steel", (0.143, 0.137, 0.121), 0.751, 0.312)
pine = finish("Black pine", (0.047, 0.034, 0.031), 0.227, 0.461)
scar = finish("Thorn cut", (0.154, 0.041, 0.029), rough=0.894)
fibre = finish("Walnut twine", (0.084, 0.049, 0.034), rough=0.817)
for x, z in [(-104, -31), (-131, -43)]:
    arc(
        [
            facepos(x, z, 1.9),
            facepos(x + 14, z - 17, 2.4),
            facepos(x + 19, z - 44, 1.7),
            facepos(x + 37, z - 66, 1.8),
        ],
        lambda t: 0.00143 * (1.026 - t),
        H,
        scar,
        21,
    )
    tube(
        lambda t: facepos(x + 12 - 19 * t, z - 17 - 16 * t, 2.1),
        lambda t: 0.00083 * (1.02 - t),
        H,
        scar,
        13,
        5,
    )


# Spring curls under a long, three-strand braid held by three crimped sleeves.
def curl(t, a, r=0):
    low = 189 * cos(a) - 13
    z = low + (282 - low) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (0.014 + r) * (p - head).normalized()


grid(21, 57, lambda t, v: (curl(t, v * tau), H, (v, t)), hair)
for i in range(131):
    a = i * tau / 131
    k = rand(0.641, 0.98)
    phase = rand(0, tau)
    length = rand(0.031, 0.108) * (1 - 0.789 * max(0, cos(a)))

    def wave(t):
        return (
            curl(
                k * (1 - t),
                a + 0.647 * (1 - t) + 0.046 * sin(17 * t + i),
                0.012 * sin(5 * t),
            )
            + 0.009 * sin(14 * t + phase) * X
            + 0.008 * cos(16 * t + i) * Y
            - length * t**4 * Z
        )

    tube(
        wave,
        lambda t: 0.0079 * (1.017 - 0.831 * t),
        H,
        rng.choice([hair, hair, fibre]),
        24,
        5,
    )
    tube(
        lambda t: wave(t) + 0.005 * (wave(t) - head).normalized(),
        lambda t: 0.0017 * (1.03 - t),
        H,
        fibre,
        19,
        4,
    )
for s in sides:
    for i in range(21):
        p = rand(0, 6.283)
        k = rand(0.107, 0.189)
        tube(
            lambda t: head
            + V(
                (
                    s * (0.102 + 0.031 * t + 0.014 * sin(13 * t + p)),
                    0.03 - 0.108 * (1 - t) + 0.014 * cos(11 * t + p),
                    0.082 - 0.047 * t - k * t,
                )
            ),
            lambda t: 0.0039 * (1 - 0.911 * t),
            lambda t: mix("Head", f"Lock.{s}", ease(t / 0.641)),
            rng.choice([hair, hair, fibre]),
            18,
            5,
        )
    ring(
        head + 0.105 * s * X - 0.083 * Z - 0.008 * Y,
        0.011 * X,
        0.016 * Z,
        0.002,
        H,
        brass,
    )


def braidw(t):
    u = max(0, min(4, t * 5 - 0.5))
    j = min(3, int(u))
    return mix(f"Plait.{j}", f"Plait.{j+1}", u - j)


def basis(t):
    u = (path(plait, min(1, t + 0.001)) - path(plait, max(0, t - 0.001))).normalized()
    v = u.cross(X).normalized()
    return v.cross(u), v


for j in range(3):

    def braid(t):
        a = t * 54 + j * tau / 3
        x, y = basis(t)
        return path(plait, t) + (0.017 - 0.007 * t) * (
            sin(a) * x + 0.659 * cos(2 * a) * y
        )

    tube(braid, lambda t: 0.016 - 0.01 * t, braidw, hair, 85, 8)
    for k in range(3):
        tube(
            lambda t: braid(t)
            + (0.014 - 0.01 * t)
            * (basis(t)[0] * sin(43 * t + k) + basis(t)[1] * cos(43 * t + k)),
            0.0019,
            braidw,
            fibre,
            73,
            4,
        )
for t in [0.214, 0.58, 0.849]:
    x, y = basis(t)
    for j in range(4):
        ring(
            path(plait, t + 0.009 * j),
            (0.04 - 0.022 * t) * x,
            (0.036 - 0.021 * t) * y,
            0.005,
            braidw(t),
            brass if j in (0, 3) else copper,
        )


# Fanned black pine blades hang separately from cord eyelets.
def needle(start, u, v, w, m):
    arc([start, start + u], 0.0019, w, m, 12, 5)
    for k in range(5):
        a = start + u * (0.083 + k * 0.173)
        for s in sides:
            arc(
                [a, a + 0.14 * u + s * (1 - 0.14 * k) * v],
                lambda t: 0.0023 * (1.029 - t),
                w,
                m,
                7,
                4,
            )


for i, p in enumerate(vanes):
    w = group(f"Vane.{i}")
    n = V((0.104 + 0.024 * i, -0.107 + 0.007 * i, -0.283 + 0.021 * i))
    v = n.normalized().cross(Y).normalized()

    def blade(t, k, h=0):
        d = 0.043 * (0.73 + 0.27 * sin(pi * t))
        return (
            p
            + n * t
            + 0.019 * sin(t * pi) * Z
            + d * v * (k * 2 - 1)
            + Y * (h + 0.007 * (k * 2 - 1) ** 2)
        )

    for h in [-0.007, 0.007]:
        grid(
            19,
            7,
            lambda t, k: (blade(t, k, h), w, uv(355 + 15 * k, 168 + 59 * t)),
            panel,
        )
    for k in [0, 1]:
        grid(19, 4, lambda t, r: (blade(t, k, 0.014 * (r - 0.5)), w, (t, r)), pine)
        grid(9, 3, lambda t, r: (blade(k, t, 0.014 * (r - 0.5)), w, (t, r)), pine)
        tube(lambda t: blade(t, k, -0.008), 0.003, w, copper, 21, 5)
    for t in [0.073, 0.931]:
        bead(blade(t, 0.5, -0.008), 0.005, w, brass)
    needle(blade(0.819, 0.5, -0.012), -0.619 * n, 0.021 * v, w, bone)
    ring(p, 0.018 * X, 0.018 * Z, 0.005, torso, brass)
    arc([p, p - 0.054 * X + 0.083 * Y], 0.008, torso, leather)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.243, 0.196, 1.087),
            (0.231, 0.183, 1.279),
            (0.236, 0.182, 1.411),
            (0.271, 0.211, 1.519),
            (0.273, 0.158, 1.608),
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
        uv(285 + 18 * sin(tau * v), 246 - 52 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(263 + 19 * t, 299 + 11 * v)),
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


wool = finish("Coal yarn", (0.037, 0.031, 0.03), rough=0.914)
for i in range(4):
    tube(
        lambda t: V(
            (
                0.153 * sin(t * tau),
                -0.034 - (0.156 + 0.007 * i) * cos(t * tau),
                1.706 + 0.027 * i - 0.049 * cos(t * tau) + 0.009 * sin(t * tau * 3 + i),
            )
        ),
        0.032,
        torso,
        wool,
        49,
        11,
    )
    for j in range(2):
        tube(
            lambda t: V(
                (
                    0.182 * sin(t * tau),
                    -0.034 - (0.183 + 0.007 * i) * cos(t * tau),
                    1.704
                    + 0.027 * i
                    + 0.009 * j
                    - 0.049 * cos(t * tau)
                    + 0.009 * sin(t * tau * 3 + i),
                )
            ),
            0.002,
            torso,
            pine,
            47,
            4,
        )


def fringe(fn, w):
    for i in range(53):
        t = i / 52
        p = fn(t)
        arc(
            [
                p,
                p + 0.009 * Y - 0.011 * Z,
                p + V((rand(-0.017, 0.017), 0.014, -rand(0.014, 0.041))),
            ],
            lambda k: 0.0029 * (1.015 - k),
            w,
            wool if i % 4 else fibre,
            6,
            4,
        )


for s in sides:

    def cape(t, v):
        a = s * (0.165 + 2.986 * v)
        return V(
            (
                (0.164 + 0.247 * t) * sin(a),
                -0.027 - (0.143 + 0.117 * t) * cos(a),
                1.744
                - 0.238 * t
                + 0.039 * sin(v * 7)
                - 0.051 * t * sin(4 * v * pi)
                - 0.041 * t * v,
            )
        )

    grid(
        24,
        64,
        lambda t, v: (
            cape(t, v),
            torso,
            uv(163 + 19 * v, 206 + 19 * t + 13 * sin(v * 27)),
        ),
        panel,
    )
    fringe(lambda t: cape(1, t), torso)
    stitch(lambda t: cape(0.942, t), torso, bone, 46, 0.00141)

    def skirt(t, v):
        a = s * (0.079 + v * 3.069 + 0.121 * t)
        return V(
            (
                (0.246 + 0.114 * t + 0.017 * sin(28 * v)) * sin(a),
                -0.026 - (0.207 + 0.089 * t + 0.017 * sin(23 * v + 5 * t)) * cos(a),
                1.209
                - 0.607 * t
                - 0.128 * v * t
                + 0.117 * s * t * sin(7 * v)
                + 0.029 * sin(v * 41) * t**4,
            )
        )

    w = group(f"Apron.{s}")

    def sk(t):
        return mix("Root", f"Apron.{s}", ease(t / 0.321))

    grid(
        33,
        84,
        lambda t, v: (
            skirt(t, v),
            sk(t),
            uv(187 + 12 * sin(v * 16 + t * 3), 488 + 43 * t + 19 * cos(v * 21)),
        ),
        panel,
    )
    fringe(lambda t: skirt(1, t), w)
    for v in [0.017, 0.192, 0.861]:
        tube(lambda t: skirt(t, v), 0.0031, sk, wool, 29)
        stitch(lambda t: skirt(t, v + 0.007), sk, bone, 31, 0.00089)
    for v in [0.127, 0.519, 0.89]:
        p = skirt(0.902, v)
        needle(p, Z * 0.126 + Y * 0.041 * cos(tau * v * 0.5), 0.021 * X, w, bone)


def band(t, v):
    return jerkin(0.357 + 0.492 * t, -1.163 + 2.17 * t + 4.617 * v, 0.024)


leather_band(band, lambda t: jw(0.357 + 0.492 * t), 0.043)
buckle(band(0.719, 0) + 0.013 * F, 0.649, torso, 0.032)


def belt(t, v):
    return jerkin(0.271 + v * 1.408, t * tau, 0.036)


leather_band(belt, lambda t: waist, 0.057)
buckle(belt(0.047, 0) + 0.016 * F, -0.066, waist, 0.034)

# Her calendar is a bound packet of scored stone leaves.
for s in sides:
    w = group(f"Survey.{s}")
    p = V((s * 0.232, -0.226, 0.934))
    arc([p + 0.147 * Z + 0.066 * Y, p + 0.116 * Z, p + 0.013 * Z], 0.023, w, leather)
    if s < 0:
        for j in (-1, 1):
            a = p + 0.021 * j * X
            arc([a, a + 0.211 * Z + 0.026 * j * X], 0.021, w, linen, 15, 11)
            ring(a + 0.211 * Z + 0.026 * j * X, 0.024 * X, 0.024 * Y, 0.003, w, bone)
        for i in range(9):
            q = p - 0.005 * i * Y
            for j in [-1, 1]:
                grid(
                    8,
                    8,
                    lambda t, v: (
                        q
                        + 0.202 * (t - 0.5) * X
                        + 0.253 * (v - 0.5) * Z
                        + 0.0026 * j * Y,
                        w,
                        (t, v),
                    ),
                    leather if i in [0, 8] else bone,
                )
            ring(q + 0.115 * Z, 0.101 * X, 0.004 * Y, 0.004, w, pine)
            for k in sides:
                arc(
                    [q + 0.1 * k * X - 0.126 * Z, q + 0.1 * k * X + 0.126 * Z],
                    0.003,
                    w,
                    leather,
                )
        arc([p - 0.104 * X, p - 0.058 * Y, p + 0.104 * X], 0.016, w, leather, 16)
        buckle(p + 0.071 * F, 0, w, 0.019)
        for j in range(3):
            arc(
                [
                    p + 0.081 * X + 0.077 * Z,
                    p + 0.111 * X + 0.021 * Z,
                    p + 0.085 * X - 0.168 * Z,
                    p - 0.129 * X - 0.183 * Z,
                    p - 0.118 * X + 0.079 * Y + 0.16 * Z,
                ],
                0.004,
                w,
                fibre if j else bone,
                39,
                5,
            )
            p += 0.007 * F
    else:
        textile(p, 0.073 * X, 0.065 * Y, 0.119 * Z, w, (408, 457), 19, 14)
        arc([p - 0.063 * X, p + 0.066 * F, p + 0.063 * X], 0.018, w, leather, 13)
        buckle(p + 0.073 * F, 0, w, 0.019)
        for j in range(3):
            a = p - 0.106 * X + 0.146 * Z + 0.036 * (j - 1) * X
            arc([a, a + 0.087 * Z], 0.016, w, [brass, bone, copper][j], 9, 9)
            for v in [0, 0.065, 0.086]:
                ring(a + v * Z, 0.016 * X, 0.016 * Y, 0.004, w, iron)
        arc(
            [p - 0.091 * X - 0.056 * Z, p - 0.107 * X + 0.073 * Z],
            0.017,
            w,
            brass,
            11,
            9,
        )
        arc([p - 0.124 * X - 0.086 * Z, p - 0.084 * X + 0.087 * Z], 0.005, w, iron)
p = V((-0.061, -0.259, 1.031))
ring(p, 0.033 * X, 0.033 * Z, 0.006, waist, brass)
oval(p, 0.032 * X, 0.006 * Y, 0.032 * Z, iron, waist)
for i in range(8):
    arc(
        [
            p + 0.007 * F,
            p + 0.007 * F + 0.03 * (sin(i * tau / 8) * X + cos(i * tau / 8) * Z),
        ],
        0.0014,
        waist,
        bone,
    )
arc([p + 0.036 * Z, p + 0.117 * Z], 0.004, waist, brass)
w = group("Survey.-1")
c = V((-0.234, -0.269, 0.998))
oval(c, 0.019 * X, 0.004 * Y, 0.019 * Z, iron, w)
for j in range(4):
    q = c + (0.013 * j - 0.02) * X + (0.027 + 0.004 * sin(j)) * Z
    oval(q, 0.005 * X, 0.004 * Y, 0.009 * Z, iron, w)
for a in [-1, 1]:
    for b in [-1, 1]:
        bead(V((-0.232 + a * 0.086, -0.269, 0.934 + b * 0.111)), 0.005, w, brass)
for j in range(29):
    a = tau * j / 29
    p = belt(j / 29, 0)
    bead(p + 0.004 * (X * sin(a) + F * cos(a)), 0.005, waist, iron)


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
        lambda u, v: uv(205 + 17 * sin(tau * v), 595 + 85 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(151 + 14 * sin(tau * v), 853 - 74 * u)),
        panel,
    )
    if s == 1:
        # Pale overshoe, elevated rim, separate heel and crossed paw seal.
        def hood(t, v):
            return boot(t, v) + V(
                (0.005 * sin(tau * v), -0.006 * cos(tau * v), 0.006 + 0.022 * t)
            )

        grid(19, 41, lambda t, v: (hood(t, v), shoe, (t, v)), chalk)
        ring(h + 0.043 * Z, 0.055 * X, 0.069 * Y, 0.013, shoe, bone, 31, 8)
        ring(h + 0.027 * Z, 0.057 * X, 0.074 * Y, 0.008, shoe, leather, 31)
        ring(h - 0.092 * Z - 0.063 * Y, 0.083 * X, 0.157 * Y, 0.009, shoe, pine, 38)
        oval(h + 0.03 * Y - 0.079 * Z, 0.083 * X, 0.062 * Y, 0.024 * Z, pine, shoe)
        c = h - 0.147 * Y - 0.008 * Z
        a = 0.039 * X
        b = 0.031 * Y + 0.026 * Z
        ring(c, a, b, 0.0037, shoe, wool, 29)
        oval(c, 0.014 * X, 0.009 * Y, 0.011 * Z, pine, shoe)
        for j in [-1, 0, 1]:
            oval(
                c + 0.014 * j * X + 0.454 * b,
                0.004 * X,
                0.006 * Y,
                0.007 * Z,
                wool,
                shoe,
            )
        arc([c - 0.73 * a - 0.72 * b, c + 0.73 * a + 0.72 * b], 0.004, shoe, wool)
        buckle(h + 0.046 * X - 0.061 * Y + 0.016 * Z, -0.17, shoe, 0.017)

    for i in [0.064, 0.131]:
        tube(lambda v: boot(i, v), 0.006, shoe, tar, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.083 * X, 0.154 * Y, 0.0098 * Z, tar, shoe, 28, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.07 * Z, shoe, (166, 781))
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
        [0.101, 0.103, 0.096, 0.086, 0.092, 0.085, 0.068, 0.06, 0.043],
        lambda u, v: uv(
            153 + 11 * sin(tau * v),
            237 + 52 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (162, 247))
    for i in [0.223, 0.314, 0.637, 0.675]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(158, 269 if i < 0.55 else 311, 14, 17),
        )

    for i in range(5):
        tube(
            lambda v: sleeve(0.533 + i * 0.029 + 0.016 * cos(v * 10), v),
            0.014,
            sw(0.54 + i * 0.029),
            wool if i % 3 else fibre,
            29,
        )
    for i in range(8):
        tube(
            lambda v: sleeve(0.719 + i * 0.036 + 0.017 * v, v),
            0.008,
            sw(0.721 + i * 0.036),
            leather if i % 2 else pine,
            29,
        )
    buckle(sleeve(0.862, 0.426) + 0.011 * F, s * 0.174, sw(0.862), 0.023)
    for j in range(4):
        t = 0.731 + j * 0.051
        for v in sides:
            arc(
                [
                    leg(t, 0.5 + v * 0.116),
                    leg(t + 0.024, 0.5) + 0.009 * F,
                    leg(t + 0.051, 0.5 - v * 0.116),
                ],
                0.0041,
                lw(t),
                leather,
                8,
            )
    tube(lambda v: leg(0.648, v), 0.019, lw(0.648), wool, 31)

# The white dust remains in the palm creases and on the thumb pads.
for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.043 * X, 0.046 * Y, 0.039 * Z, skin, w)
    oval(h - 0.039 * Z, 0.038 * X, 0.047 * Y, 0.063 * Z, skin, w, 21, 14)
    oval(
        h - 0.051 * Z - 0.014 * s * X, 0.029 * X, 0.044 * Y, 0.061 * Z, chalk, w, 21, 14
    )
    for i in range(77):
        a = rand(0, tau)
        t = rand(0, 1)
        p = h + V((0.039 * sin(a), 0.046 * cos(a), -0.016 - t * 0.051))
        bead(p, rand(0.001, 0.005), w, chalk if i % 4 else bone)
    f = group(f"Chalk.{s}")
    for j in range(4):
        p = h + 0.018 * s * X + (0.033 - 0.022 * j) * F - 0.069 * Z
        q = p + 0.003 * s * X - 0.037 * Z
        d = q - 0.021 * s * X - (0.028 - 0.002 * j) * Z
        a = d - 0.019 * s * X - 0.011 * Z
        arc([p, q, d, a], lambda t: 0.013 - 0.004 * t, f, chalk, 19, 8)
        oval(a, 0.01 * X, 0.01 * Y, 0.012 * Z, blush, f)
        ring(q, 0.011 * X, 0.011 * Y, 0.0017, f, bone, 16)
        for k in [0, 1]:
            arc(
                [
                    q + 0.003 * k * Z + 0.009 * s * X + 0.01 * F,
                    q + 0.011 * s * X,
                    q + 0.007 * s * X - 0.009 * F,
                ],
                0.001,
                f,
                bone,
                8,
                4,
            )
    w = group(f"Thumb.{s}")
    p = h + 0.034 * F - 0.029 * Z
    q = p - 0.021 * s * X + 0.016 * F - 0.037 * Z
    d = q - 0.019 * s * X - 0.02 * Z
    arc([p, q, d], lambda t: 0.017 - 0.006 * t, w, chalk, 19, 8)
    oval(d, 0.012 * X, 0.011 * Y, 0.013 * Z, skin, w)

glow = finish("Winter vein", (0.32, 0.657, 0.869), glow=1.93)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.495,
    0.791,
    0.891,
    1,
)
for j in range(6):
    p = V((0.136 * (-1) ** j, -0.511 - 0.349 * j, 0.034))
    w = group(f"Pine.{j}")
    ring(p, 0.169 * X, 0.16 * Y, 0.006, w, glow, 31)
    arc(
        [p + 0.129 * Y, p + 0.097 * Z, p + (0.269 + 0.054 * j) * Z + 0.146 * F],
        lambda t: 0.032 * (1.011 - t),
        w,
        chalk,
        11,
        6,
    )
    for k in range(5):
        h = 0.054 + k * (0.039 + 0.008 * j)
        q = p + h * Z + F * (h * 0.39 - 0.013)
        for s in sides:
            d = q + 0.116 * Z + 0.072 * F + s * (0.172 - 0.022 * k) * X
            arc(
                [q, q.lerp(d, 0.71) + 0.031 * s * X, d],
                lambda t: 0.012 * (1.018 - t),
                w,
                glow,
                9,
            )
            bead(d, 0.012, w, glow)
mesh.finish("Calendar of unwalked steps")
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
    hush = cue(5, 26, 55, 84)
    offset = V(
        (
            0.021 * breath
            + 0.034 * step * cos(p)
            - 0.111 * hush
            + 0.052 * vent
            + 0.065 * hit
            - 0.127 * trace,
            -0.012 * breath
            + 0.053 * inhale
            - 0.112 * vent
            + 0.095 * recover
            + 0.097 * hit,
            -0.012
            - 0.011 * breath
            - 0.037 * step
            - 0.019 * step * cos(2 * p)
            - 0.044 * inhale
            - 0.089 * vent
            - 0.076 * back
            - 0.111 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.209 * step * cos(phase) * F + 0.128 * swing**2 * Z
        if s > 0:
            to += (0.178 * hush + 0.244 * trace) * Z + (
                0.107 * hush + 0.132 * vent + 0.131 * trace
            ) * F
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.113 * s * X)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(
            f"Foot.{s}",
            lower.inverted() @ Q(X, (s > 0) * (-0.149 * hush - 0.097 * trace)),
        )
    key(
        "Hem",
        Q(X, -0.021 + 0.011 * breath - 0.061 * step - 0.117 * vent - 0.152 * trace),
    )
    turn = Q(
        Z,
        0.096
        + 0.044 * breath
        + 0.091 * step * cos(p)
        - 0.211 * inhale
        + 0.129 * vent
        - 0.173 * hit
        + 0.283 * trace,
    ) @ Q(
        X,
        0.04
        + 0.029 * cos(p)
        + 0.061 * step
        - 0.103 * inhale
        + 0.289 * vent
        - 0.181 * hit
        + 0.144 * back
        - 0.061 * trace
        + 0.361 * kneel,
    )
    tilt = Q(
        Z,
        -0.144
        + 0.115 * breath
        - 0.177 * inhale
        - 0.011 * vent
        + 0.167 * hit
        - 0.173 * trace,
    ) @ Q(
        X,
        -0.129
        + 0.051 * cos(p)
        + 0.163 * inhale
        + 0.091 * vent
        + 0.037 * trace
        + 0.341 * bow,
    )
    key("Chest", turn)
    key("Head", tilt)
    for i in range(5):
        q = Q(
            X,
            0.022 * cos(p - i * 0.619)
            + 0.083 * step * sin(p - i * 0.411)
            - 0.029 * inhale
            - 0.046 * vent
            + 0.047 * hit
            + 0.039 * trace
            - 0.064 * bow,
        ) @ Q(Y, 0.046 * sin(p - i * 0.371) + 0.039 * step + 0.047 * recover)
        key(f"Plait.{i}", tilt.inverted() @ q if i == 0 else q)
    for i in range(7):
        flare = cue(6 + 2 * i, 24 + 2 * i, 39 + i, 71 + i)
        key(
            f"Vane.{i}",
            Q(
                Y,
                -0.038
                + 0.031 * sin(p + 0.5 * i)
                - 0.127 * step * cos(p - 0.15 * i)
                - (0.553 - 0.044 * i) * flare
                + 0.12 * vent
                - 0.189 * hit
                - 0.118 * trace
                + 0.047 * bow,
            )
            @ Q(X, 0.024 * breath + 0.168 * flare - 0.161 * vent),
        )
    for j in range(6):
        f = 24 + 5 * j
        key(f"Pine.{j}", Q(), -offset.z * Z - offset.x * X)
        b = rig.pose.bones[f"Pine.{j}"]
        b.scale = V((1, 1, 1)) * (0.0001 + cue(f - 8, f, f + 0.01, 61 + 4 * j))
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        ready = cue(5 + s * 3, 25 + s * 4, 33 + s * 2, 49)
        key(
            f"Apron.{s}",
            Q(
                X,
                -0.021
                + 0.019 * breath
                - 0.391 * step * max(0, cos(p) * s)
                - 0.173 * vent
                - 0.093 * hit
                - (0.316 * hush + 0.247 * trace) * (s > 0)
                - 0.154 * kneel,
            )
            @ Q(
                Y,
                -s
                * (0.037 + 0.053 * step + 0.052 * inhale + 0.104 * vent + 0.091 * hit),
            ),
        )
        key(
            f"Survey.{s}",
            Q(
                X,
                -0.061
                + 0.079 * sin(p + s * 0.39)
                - 0.246 * step * max(0, cos(p) * s)
                - 0.224 * vent
                - 0.117 * hit
                - 0.196 * trace
                - 0.173 * kneel
                - 0.207 * hush * (s > 0),
            )
            @ Q(Y, 0.053 * breath + 0.074 * ready),
        )
        key(
            f"Lock.{s}",
            Q(
                X,
                0.071 * sin(p + s * 0.47)
                + 0.117 * step
                - 0.073 * ready
                + 0.137 * vent
                + 0.147 * hit
                + 0.119 * trace
                - 0.097 * kneel,
            )
            @ Q(Y, -s * 0.066 * sin(p + s)),
        )
        key(
            f"Chalk.{s}",
            Q(
                Y,
                s
                * (
                    0.121 * sin(p + s)
                    + 0.144 * step
                    + 0.132 * ready
                    - 0.59 * vent
                    + 0.217 * hit
                    - 0.178 * trace
                    + 0.195 * kneel
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        hand = Q(
            Y,
            -s
            * (0.106 + 0.083 * breath + 0.314 * ready - 0.394 * vent + 0.219 * trace),
        ) @ Q(
            X,
            -0.119
            + 0.081 * breath
            - 0.119 * step * sin(p)
            - 1.816 * ready
            - 0.517 * vent
            - 0.338 * hit
            - 0.239 * kneel
            - 1.41 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.026 * breath
                    + 0.019 * step
                    - 0.364 * ready
                    - 0.204 * vent
                    + 0.111 * hit
                    - 0.159 * trace
                ),
                -0.036 * breath
                + 0.191 * step * cos(p) * s
                - 0.211 * ready
                - 0.531 * vent
                + 0.081 * hit
                - 0.293 * kneel
                - 0.279 * trace,
                0.029 * breath
                + 0.046 * step
                + 0.451 * ready
                + 0.086 * vent
                + 0.144 * hit
                - 0.057 * back
                + (0.291 - 0.167 * s) * trace
                - 0.075 * kneel,
            )
        )
        d = h + disp - start
        target = (
            h
            + disp
            - d.normalized()
            * max(0, d.length - (a - k).length - (h - k).length + 0.003)
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.94 * X + 0.366 * Y - 0.511 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.131 * sin(p)
                + 0.194 * step * cos(p)
                - 0.357 * ready
                + 0.211 * vent
                + 0.261 * hit
                - 0.221 * trace,
            ),
        )


bake(rig, tuple(counts.values()), pose)
