"""Rin Waymark • Reed road keeper. Blender 4.3 -- model.glb."""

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
    "Rin Waymark", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(61619)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.031, 1.941))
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
    shoulder = V((s * 0.227, 0, 1.627))
    elbow = V((s * 0.398, -0.19, 1.296))
    wrist = V((s * 0.419, -0.494 - 0.077 * s, 1.417 + 0.017 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
for s in sides:
    h = arms[s][2]
    joint(f"Lock.{s}", head + 0.091 * s * X, head + 0.104 * s * X - 0.127 * Z, "Head")
    joint(
        f"Hemfold.{s}",
        V((s * 0.134, 0.071, 1.721)),
        V((s * 0.271, 0.111, 1.537)),
        "Chest",
    )
frame = V((-0.254, 0.149, 1.32))
joint("Rack", frame, frame + 0.581 * Z, "Chest")
lamp = V((0.24, -0.169, 1.163))
joint("Lamp", lamp, lamp - 0.389 * Z, "Root")
for s in sides:
    h = arms[s][2]
    joint(
        f"Marker.{s}",
        h + 0.081 * F,
        h + 0.081 * F + 0.151 * (X if s > 0 else Z),
        f"Hand.{s}",
    )

mesh.sculpt()
panel = mesh.front = paint(
    "Fen cloth",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/unwritten-roads/rin-waymark-v1.png",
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
eye = finish("Walnut eyes", (0.073, 0.056, 0.022), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.051, 0.041, 0.037))
leather = finish("Saddle hide", (0.043, 0.027, 0.018))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.287, 0.173, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.106, 0.065, 0.033), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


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


skin = finish("Staff grip", (0.317, 0.177, 0.121))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.013, 0.011, 0.009))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.176, 0.123, 0.083), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000494


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 82, -98, 112),
    (-207, 112, -67, 149),
    (-173, 130, -39, 175),
    (-121, 149, -18, 195),
    (-79, 176, -3, 213),
    (-41, 177, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the traveller’s high cheekbones and rounded brow.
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
    f += 28 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 38 * g(x, z + 38, 24, 52)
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
        f += 0.36 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 1.69 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 0.63 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.57 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Rin. Fine pores and liver spots wrap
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


tone = np.random.default_rng(1167).normal(0.931, 0.058, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.409 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.007
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(314):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.63, 0.481, 0.387]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Mire dust", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Rin • weathered cheeks", width=W, height=D)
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
    iris = aperture(0.466 + s * 0.007, 0.512)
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
rgba[:, :, :3] = np.array([0.562, 0.396, 0.322]) + grad * np.array(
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
bone = finish("Warp", (0.313, 0.279, 0.202), rough=0.771)
iron = finish("Boundary lead", (0.157, 0.144, 0.137), 0.531, 0.43)
pine = finish("Split rail", (0.091, 0.052, 0.023), 0.18, 0.661)
threadred = finish("Sorrel dye", (0.136, 0.033, 0.031), rough=0.787)
fibre = finish("Walnut twine", (0.059, 0.041, 0.029), rough=0.817)


# Spring curls under a long, three-strand braid held by three crimped sleeves.
def curl(t, a, r=0):
    low = 176 * cos(a) + 41
    z = low + (282 - low) * t
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (0.014 + r) * (p - head).normalized()


grid(21, 57, lambda t, v: (curl(t, v * tau), H, (v, t)), hair)
for i in range(127):
    a = i * tau / 127
    k = rand(0.641, 0.98)
    phase = rand(0, tau)
    length = rand(0.031, 0.087) * (1 - 0.789 * max(0, cos(a)))

    def wave(t):
        return (
            curl(
                k * (1 - t),
                a + 0.057 * (1 - t) + 0.046 * sin(17 * t + i),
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
        rng.choice([hair, hair, whisker]),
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
        k = rand(0.087, 0.162)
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
            rng.choice([hair, hair, whisker]),
            18,
            5,
        )
    ring(
        head + 0.105 * s * X - 0.083 * Z - 0.008 * Y,
        0.016 * X,
        0.021 * Z,
        0.002,
        H,
        brass,
    )
bun = head + 0.085 * Y + 0.087 * Z
oval(bun, 0.081 * X, 0.068 * Y, 0.071 * Z, hair, H, 29, 19)
for j in range(35):
    a = rand(0, tau)
    b = X * cos(a) + Z * sin(a)
    tube(
        lambda t: bun
        + 0.083 * sin(t * pi) * b
        - 0.066 * cos(t * pi) * Y
        + 0.012 * sin(13 * t + j) * X,
        0.004,
        H,
        rng.choice([hair, hair, whisker]),
        18,
        5,
    )
for s in sides:
    for i in range(16):
        k = rand(0.103, 0.214)
        tube(
            lambda t: head
            + V(
                (
                    s * (0.081 + 0.022 * t + 0.014 * sin(11 * t + 0.131 * i)),
                    -0.061 + 0.037 * t + 0.012 * cos(17 * t + i),
                    0.061 - k * t,
                )
            ),
            lambda t: 0.0024 * (1.01 - 0.941 * t),
            group(f"Lock.{s}"),
            rng.choice([hair, hair, whisker]),
            31,
            5,
        )

# Turned neck opening and nested split cowls leave the jaw exposed.
oval(V((0, -0.017, 1.726)), 0.073 * X, 0.074 * Y, 0.154 * Z, skin, torso)
for j in range(5):

    def ruff(a):
        q = tau * a
        return V(
            (
                (0.13 + 0.019 * j) * sin(q),
                -(0.111 + 0.026 * j) * cos(q) - 0.032,
                1.721
                - 0.011 * j
                - (0.027 + 0.016 * j) * max(0, cos(q))
                + 0.016 * sin(2 * q + j * 0.97),
            )
        )

    tube(ruff, 0.024, torso, [leather, fibre, tar, leather, fibre][j], 57, 9)
    for i in (1, -1):
        tube(
            lambda t: ruff(t) + 0.023 * V((sin(t * tau), -cos(t * tau), 0.31 * i)),
            0.002,
            torso,
            thread if i == 1 else leather,
            53,
            5,
        )


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.275, 0.222, 0.904),
            (0.243, 0.196, 1.087),
            (0.198, 0.159, 1.279),
            (0.191, 0.16, 1.411),
            (0.248, 0.183, 1.519),
            (0.241, 0.144, 1.608),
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
        uv(493 + 13 * sin(tau * v), 555 - 63 * u),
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
        lambda t, v: (
            fn(t, (v - 0.5) * width),
            w(t),
            uv(466 + 9 * cos(t * tau), 553 + 11 * v),
        ),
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


# A double oilcloth storm coat opens on the left, exposing the reed-fibre kirtle.
for s in sides:
    w = group(f"Apron.{s}")

    def skirt(t, v):
        a = s * (0.381 + 2.813 * v + 0.117 * t + 0.061 * s)
        d = 0.023 * t * sin(18 * a + 1.14 * t) + 0.007 * sin(34 * a)
        return V(
            (
                (0.243 + 0.177 * t + d) * sin(a),
                -(0.211 + 0.081 * t + d) * cos(a) - 0.01,
                1.155
                - t
                * (
                    0.874
                    - 0.076 * v * v
                    + 0.053 * sin(8 * v)
                    + 0.026 * sin(15 * v)
                    + 0.051 * s
                )
                + 0.017 * t**6 * sin(v * 111),
            )
        )

    grid(
        36,
        87,
        lambda t, v: (skirt(t, v), w, uv(529 + 26 * sin(v * 29), 967 + 228 * t)),
        panel,
    )
    for v in (0, 1):
        tube(lambda t: skirt(t, v), 0.006, w, leather, 38, 6)
        stitch(lambda t: skirt(t, v) + 0.006 * F, w, thread, 63)
    for k in range(107):
        v = (k + 0.5) / 107
        a = skirt(1, v)
        arc(
            [a, a + 0.008 * F, a + rand(0.003, 0.039) * -Z + rand(-0.017, 0.017) * X],
            0.0019,
            w,
            rng.choice([fibre, tar, leather]),
            6,
            4,
        )

    def mantle(t, v):
        a = s * (0.569 + 2.67 * v - 0.117 * t)
        d = 0.013 * sin(26 * v + 1.31 * t) + 0.014 * sin(46 * v)
        return V(
            (
                (0.167 + 0.208 * t**0.71 + d) * sin(a),
                -(0.167 + 0.086 * t + d) * cos(a) - 0.011,
                1.711
                - (0.183 + 0.135 * v + 0.026 * sin(13 * v)) * t**1.416
                + 0.009 * t**8 * sin(v * 71),
            )
        )

    def mw(t):
        return mix("Chest", f"Hemfold.{s}", ease(t / 0.711))

    grid(
        17,
        53,
        lambda t, v: (mantle(t, v), mw(t), uv(632 + 15 * sin(v * 15), 384 + 46 * t)),
        panel,
    )
    for t in [0.88, 0.991]:
        tube(lambda v: mantle(t, v), 0.004, mw(t), leather, 57)
    leather_band(
        lambda u, v: jerkin(
            0.186 + 0.593 * u, s * (-1.056 + 2.136 * u) + v, 0.029 + 0.012 * s
        ),
        lambda u: jw(0.186 + 0.593 * u),
        0.217,
    )
    buckle(jerkin(0.56, s * 0.267, 0.055), s * 0.516, torso, 0.019)
for j in range(31):
    p = V(((j - 15) * 0.008, -0.241, 1.168))
    arc(
        [
            p,
            p + 0.021 * F - 0.306 * Z,
            p + 0.029 * F - (0.409 + 0.022 * sin(j * 0.37)) * Z,
        ],
        0.0059,
        group("Hem"),
        rng.choice([pine, fibre, thread, leather]),
        16,
    )
for i in range(5):
    tube(
        lambda u: jerkin(
            0.187 + 0.018 * i + 0.013 * sin(tau * u * 3 + i), tau * u, 0.027
        ),
        0.011,
        waist,
        leather if i % 2 else fibre,
        61,
    )
for j in range(8):
    p = V((-0.139 + 0.037 * j, -0.251, 1.154))
    arc(
        [p, p + 0.031 * F - 0.089 * Z, p + 0.063 * F - (0.123 + 0.021 * j) * Z],
        0.0047,
        group("Hem"),
        thread,
        19,
    )
    ring(
        p + 0.063 * F - (0.124 + 0.021 * j) * Z,
        0.013 * X,
        0.013 * Z,
        0.003,
        group("Hem"),
        brass,
    )

fire = finish("Marsh flame", (0.927, 0.391, 0.093), glow=3.7)
fire.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.751,
    0.326,
    0.071,
    1,
)
w = group("Lamp")
q = lamp - 0.316 * Z + 0.039 * X + 0.066 * F
for s in sides:
    arc(
        [
            lamp,
            lamp + 0.011 * s * X + 0.044 * F - 0.109 * Z,
            q + 0.061 * s * X + 0.123 * Z,
        ],
        0.007,
        w,
        leather,
    )
    ring(q + 0.06 * s * X + 0.133 * Z, 0.013 * X, 0.018 * Z, 0.004, w, copper)
for z, r in [
    (-0.09, 0.063),
    (-0.078, 0.059),
    (0.071, 0.067),
    (0.089, 0.061),
    (0.117, 0.039),
    (0.143, 0.023),
]:
    ring(q + z * Z, r * X, r * Y, 0.007, w, brass if z < 0 else copper, 28)
arc([q + 0.078 * Z, q + 0.157 * Z], lambda t: 0.061 - 0.049 * t, w, tar, 9, 8)
oval(q - 0.079 * Z, 0.064 * X, 0.064 * Y, 0.016 * Z, tar, w)
arc(
    [
        q - 0.071 * Z,
        q - 0.043 * Z,
        q + 0.008 * X + 0.027 * Z,
        q - 0.013 * X + 0.046 * Z,
    ],
    lambda t: 0.026 * (1.01 - t),
    w,
    fire,
    24,
    8,
)
for j in range(9):
    a = tau * j / 9
    p = q + 0.059 * (X * sin(a) + Y * cos(a))
    arc([p - 0.084 * Z, p + 0.081 * Z], 0.004, w, copper)
    bead(p + 0.087 * Z, 0.006, w, brass)
rw = group("Rack")
for t in [0.807, 1.381, 1.667]:
    p = V((-0.356, 0.231, t))
    arc(
        [p - 0.151 * X, p + 0.171 * X, p + 0.189 * X - 0.124 * Y],
        0.017,
        rw,
        pine,
        13,
        8,
    )
    for i in [-1, 0, 1]:
        ring(p + 0.121 * i * X, 0.024 * Y, 0.024 * Z, 0.005, rw, brass)
for i in range(5):
    p = V((-0.229 - 0.058 * i, 0.23, 0.464 + 0.039 * i))
    d = V((-0.038 * i, 0.061, 1.449 + 0.109 * sin(2 * i)))
    arc([p, p + d], 0.014, rw, tar, 5, 8)
    for k in [0.034, 0.179, 0.921, 0.973]:
        ring(p + k * d, 0.017 * X, 0.017 * Y, 0.006, rw, copper if k < 0.95 else brass)
    for z in [0.807, 1.381, 1.667]:
        c = p + d * (z - p.z) / d.z
        for j in range(3):
            ring(c + 0.009 * j * Z, 0.021 * X, 0.026 * Y, 0.004, rw, fibre)
for s in sides:
    arc(
        [
            V((s * x, y, z))
            for x, y, z in [
                (0.221, 0.182, 1.167),
                (0.175, 0.231, 1.566),
                (0.216, 0.114, 1.689),
                (0.183, -0.106, 1.673),
                (0.141, -0.198, 1.49),
            ]
        ],
        0.021,
        torso,
        leather,
        27,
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
            + (0.0009 if upper.startswith("Arm") and u > 0.563 else 0.006)
            * sin(u * 45 + v * 12)
            * sin(pi * u) ** 0.5
            + (0.0007 if upper.startswith("Arm") and u > 0.563 else 0.004)
            * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    limit = 1 if upper.startswith("Arm") else 1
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
        lambda u, v: uv(407 + 21 * sin(tau * v), 1031 + 86 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(444 + 11 * sin(tau * v), 1434 - 57 * u)),
        panel,
    )
    for j in range(3):
        tube(lambda t: boot(0.281 + j * 0.214 + 0.031 * t, t), 0.009, shoe, leather, 37)
        buckle(boot(0.298 + 0.216 * j, 0.083 * s), -0.077 * s, shoe, 0.013)
    for j in range(12):
        q = boot(0.141, j / 12)
        bead(q, 0.0043, shoe, brass)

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
        [0.083, 0.085, 0.082, 0.074, 0.083, 0.064, 0.061, 0.049, 0.038],
        lambda u, v: uv(
            301 + 14 * sin(tau * v),
            531 + 46 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (361, 473))
    for i in [0.223, 0.314, 0.471, 0.512]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(291, 522 if i < 0.55 else 536, 14, 17),
        )

    for i in range(6):
        tube(
            lambda v: sleeve(0.763 + i * 0.041 + 0.013 * v, v),
            0.008,
            sw(0.771 + i * 0.041),
            leather if i % 2 or s < 0 else fibre,
            29,
        )
    for j in range(3):
        t = 0.683 + j * 0.088
        tube(lambda v: leg(t + 0.017 * sin(v * 6.28), v), 0.015, lw(t), leather, 29)
        buckle(leg(t, 0.5 + s * 0.081) + 0.013 * F, s * 0.147, lw(t), 0.016)
    for j in range(4):
        tube(
            lambda v: leg(0.489 + 0.038 * j + 0.022 * cos(v * 7 + j), v),
            0.012,
            lw(0.486 + 0.038 * j),
            panel,
            31,
            6,
            sampled(447, 1019, 17, 97),
        )

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    u = Z if s < 0 else X
    v = X if s < 0 else -Z
    c = h + 0.081 * F
    oval(h + 0.039 * F, 0.059 * u, 0.063 * F, 0.046 * v, leather, w, 17, 13)
    for i in range(4):
        p = c + (0.039 - i * 0.026) * u
        arc(
            [
                p + 0.051 * Y - 0.024 * v,
                p - 0.029 * v,
                p + 0.038 * F - 0.019 * v,
                p + 0.031 * F + 0.018 * v,
                p + 0.026 * v,
            ],
            lambda t: 0.015 - 0.005 * t,
            w,
            tar,
            21,
            8,
        )
        arc(
            [p + 0.036 * F - 0.024 * v, p + 0.043 * F, p + 0.034 * F + 0.014 * v],
            0.002,
            w,
            fibre,
            13,
            5,
        )
    arc(
        [
            c + 0.051 * u + 0.047 * Y,
            c + 0.043 * u + 0.031 * v,
            c + 0.021 * u + 0.026 * v + 0.021 * F,
        ],
        0.017,
        w,
        leather,
        15,
        8,
    )
    w = group(f"Marker.{s}")
    low, high = (-1.227, 0.768) if s < 0 else (-0.366, 0.181)
    arc([c + low * u, c + high * u], 0.022, w, pine, 7, 11)
    for j in range(7):
        a = tau * j / 7
        d = 0.021 * (v * cos(a) + Y * sin(a))
        arc([c + low * u + d, c + high * u + d], 0.0028, w, tar, 6, 4)
    for x in (
        [low, -1.16, -0.913, -0.612, -0.42, -0.117, 0.123, 0.237, 0.577, 0.747]
        if s < 0
        else [low, -0.211, -0.093, 0.101, 0.164]
    ):
        for j in [-1, 0, 1]:
            ring(
                c + (x + 0.009 * j) * u,
                0.024 * v,
                0.024 * Y,
                0.005,
                w,
                brass if j else copper,
                21,
                6,
            )
    if s < 0:
        arc(
            [c + low * u, c + (low - 0.069) * u],
            lambda t: 0.023 * (1.01 - t),
            w,
            iron,
            7,
            6,
        )

mesh.finish("Two measures through the fog")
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
            0.011 * breath
            + 0.024 * step * cos(p)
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
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.113 * s * X)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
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
        + +0.476 * vent
        - 0.173 * hit
        + 0.283 * trace,
    ) @ Q(
        X,
        0.04
        + 0.029 * cos(p)
        + 0.061 * step
        - 0.103 * inhale
        + 0.311 * vent
        - 0.181 * hit
        + 0.144 * back
        - 0.061 * trace
        + 0.361 * kneel,
    )
    tilt = Q(
        Z,
        0.293
        + 0.127 * breath
        - 0.327 * inhale
        - 0.522 * vent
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
    key(
        "Rack",
        Q(
            X,
            0.013 * breath
            + 0.046 * step
            + 0.039 * hit
            - 0.044 * trace
            + 0.031 * vent
            + 0.017 * kneel,
        )
        @ Q(Y, -0.024 * cos(p) + 0.063 * inhale),
    )
    key(
        "Lamp",
        Q(
            Y,
            -0.054
            - 0.083 * cos(p)
            - 0.111 * step
            - 0.165 * inhale
            - 0.154 * trace
            + 0.098 * hit,
        )
        @ Q(
            X,
            -0.091
            + 0.051 * breath
            - 0.231 * step * max(0, cos(p))
            - 0.214 * vent
            - 0.114 * back
            - 0.079 * kneel,
        ),
    )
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
        start = chest + turn @ (a - chest)
        key(
            f"Hemfold.{s}",
            Q(
                Y,
                -s
                * (
                    0.019
                    + 0.117 * sin(p + 0.819 * s)
                    + 0.101 * step
                    + 0.363 * ready
                    + 0.118 * vent
                    + 0.177 * hit
                    + 0.287 * trace
                    + 0.079 * kneel
                ),
            ),
        )
        if s < 0:
            hand = Q(
                Z, -0.039 + 0.071 * breath + 0.166 * ready + 0.157 * vent - 0.166 * hit
            ) @ Q(
                X,
                0.046 * breath
                + 0.053 * step * cos(p)
                - 0.619 * ready
                - 1.582 * vent
                - 0.489 * hit
                - 0.379 * trace
                - 0.914 * kneel,
            )
            disp = V(
                (
                    -0.043
                    + 0.021 * breath
                    - 0.154 * ready
                    + 0.147 * vent
                    - 0.096 * hit,
                    0.021 * cos(p)
                    + 0.061 * step * cos(p)
                    + 0.197 * ready
                    - 0.427 * vent
                    + 0.096 * hit,
                    0.011 * breath
                    + 0.072 * step
                    + 0.153 * ready
                    - 0.091 * vent
                    + 0.098 * hit
                    + 0.162 * trace
                    + 0.101 * kneel,
                )
            )
        else:
            hand = Q(
                Z,
                0.106
                + 0.098 * breath
                - 0.319 * ready
                + 0.474 * vent
                + 0.257 * hit
                + 0.314 * kneel,
            ) @ Q(
                Y,
                -0.127
                - 0.091 * cos(p)
                + 0.632 * ready
                + 0.441 * vent
                - 0.358 * hit
                - 0.671 * trace,
            )
            disp = V(
                (
                    -0.044
                    + 0.023 * breath
                    - 0.149 * ready
                    + 0.127 * vent
                    + 0.079 * hit
                    - 0.069 * trace,
                    0.012 * cos(p)
                    + 0.091 * step * cos(p)
                    + 0.147 * ready
                    + 0.241 * vent
                    + 0.261 * hit
                    + 0.106 * trace,
                    0.031 * breath
                    + 0.063 * step
                    + 0.241 * ready
                    - 0.167 * vent
                    + 0.094 * hit
                    + 0.312 * trace
                    - 0.217 * kneel,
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


bake(rig, tuple(counts.values()), pose)
