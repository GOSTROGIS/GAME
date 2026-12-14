"""Tolla Rusk • Grave shepherd. Blender 4.3 -- model.glb."""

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
    "Tolla Rusk", bpy.data.armatures.new("The Vigil of Cold Ash")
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
rng = random.Random(26614)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.084, 1.889))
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
    shoulder = V((s * 0.227, 0, 1.604))
    elbow = V((s * 0.351, -0.012, 1.296))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.501, -0.311, 1.604)) if s < 0 else V((0.231, -0.347, 1.344))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.061 * Z, f"Hand.{s}")
    joint(f"Veil.{s}", head + 0.141 * Y, head + 0.394 * Y - 0.992 * Z, "Chest")
    joint(f"Cuff.{s}", arms[s][1], arms[s][1] - 0.286 * Z, f"Forearm.{s}")
grip = {s: arms[s][2] - 0.064 * Z + 0.036 * F for s in sides}
joint("Crook", grip[-1], grip[-1] + 0.517 * Z, "Hand.-1")
small = grip[-1] + 0.547 * Z
joint("Chime", small, small - 0.182 * Z, "Crook")
joint("Parsley", grip[1], grip[1] + 0.359 * Z, "Hand.1")
for j in range(3):
    p = V((-0.162 + 0.051 * j, -0.248, 1.201))
    joint(f"Flock.{j}", p, p - 0.182 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Burnt moss",
    Path(__file__).resolve().parents[3] / "site/factions/cinder_vigil/tolla_rusk.png",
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


sable = finish("Kohl", (0.009, 0.006, 0.004))
tear = finish("Obsidian", (0.008, 0.008, 0.008), 0.48, 0.137)
amber = finish("Topaz", (0.34, 0.124, 0.026), 0.26, 0.27)
eye = finish("Honey", (0.111, 0.061, 0.031), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.052, 0.031, 0.022))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.49, 0.263, 0.081), 0.74, 0.333)
copper = finish("Wire", (0.162, 0.081, 0.024), 0.61, 0.39)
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


skin = finish("Hearth ash", (0.202, 0.12, 0.073))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.067, 0.027, 0.014))
hair = finish("Ash curls", (0.142, 0.109, 0.081))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.141, 0.126, 0.107))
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
    (-242, 109, -98, 112),
    (-207, 127, -67, 149),
    (-173, 139, -39, 175),
    (-121, 152, -18, 195),
    (-79, 173, -3, 213),
    (-41, 178, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the widow’s sunken cheeks and severe jawline.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 14 * g(x - 132, z + 129, 39, 46)
    f += 24 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 51 * g(x, z + 46, 23, 52)
        + 42 * g(x, z + 102, 35, 34)
    )
    f -= 21 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 4 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 4.153 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 9.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Tolla. Fine pores and liver spots wrap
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
    - 0.583 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.069
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(135):
    i = rng.randrange(W)
    k = rng.randrange(122, 216) if j % 4 else rng.randrange(34, D - 19)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.534, 0.385, 0.277]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Windburn", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Tolla • weathered cheeks", width=W, height=D)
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


grid(145, 151, lambda u, v: (skull(u, v), H, (v, u)), complexion)
oval(head - 0.181 * Z, 0.076 * X, 0.086 * Y, 0.153 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-8.1 + 22.6 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.494 - s * 0.009, 0.509)
    for r, d, m in [(0.0091, 0.00191, eye), (0.0051, 0.0044, sable)]:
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
            lambda u: aperture(u, k) + 0.0008 * F, 0.0017 if k else 0.0007, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 43 + 13 * sin(i * pi / 23) - 0.461 * i + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0016 * (1.1 - t),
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
    x = 134 * (u - 0.5)
    z = (
        -168
        - 24 * abs(2 * u - 1) ** 2
        + ((2 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((9 if k else -13) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (3.8 + 3.2 * sin(pi * v) - 6.7 * v**3))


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
rgba[:, :, :3] = np.array([0.421, 0.295, 0.212]) + grad * np.array(
    [-0.043, -0.056, -0.039]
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
tar = finish("Funeral crepe", (0.011, 0.009, 0.008), rough=0.962)
twine = finish("Sisal", (0.231, 0.114, 0.037))
parsley = finish("Grave parsley", (0.091, 0.167, 0.008))
lime = finish("Fresh shoots", (0.226, 0.314, 0.021))
smolder = finish("Coal seam", (0.897, 0.114, 0.009), rough=0.716, glow=1.651)
wool = finish("Turf", (0.046, 0.049, 0.016))
ivory = finish("Mourning linen", (0.374, 0.264, 0.212))
red = finish("Wax cord", (0.141, 0.014, 0.011))
# Soot pressed into the two marks above the widow's brows.
for s in sides:

    def mark(t):
        a = tau * t
        return facepos(s * (66 + 31 * sin(a)), 98 + 27 * cos(a), 3)

    tube(mark, 0.0044, H, tar, 32, 6)
    for i in range(132):
        p = mark(rand(0, 1)) + V((rand(-0.006, 0.006), 0, rand(-0.005, 0.005)))
        bead(p, rand(0.00058, 0.00151), H, tar)
    for i in range(13):
        p = facepos(s * rand(144, 166), rand(4, 92), 3)

        def wisp(t):
            return (
                path(
                    [
                        p,
                        p + 0.022 * s * X - 0.038 * Z,
                        p + 0.027 * s * X + 0.023 * Y - 0.09 * Z,
                        p + 0.029 * s * X + 0.081 * Y - 0.151 * Z,
                    ],
                    t,
                )
                + 0.006 * sin(17 * t + i) * X
            )

        tube(wisp, lambda t: 0.004 * (1 - t), H, hair if i % 2 else ivory, 15, 5)
    for i in range(7):
        z = rand(-43, -15)
        x = rand(65, 112)
        tube(
            lambda t: facepos(s * (x + 47 * t), z - 13 * sin(t * pi), 1.7),
            lambda t: 0.00067 * sin(pi * t),
            H,
            fold,
            19,
            4,
        )
    for i in range(4):
        tube(
            lambda t: facepos(
                s * (48 + i * 14 + 54 * t), -101 - 91 * t + 9 * sin(pi * t), 0.31
            ),
            lambda t: 0.00087 * sin(pi * t),
            H,
            fold,
            21,
            4,
        )
    tube(
        lambda t: head
        + V((0.061 * s, 0.012, -0.111)).lerp(V((0.039 * s, -0.061, -0.243)), t),
        0.006,
        H,
        blush,
        14,
        6,
    )


def cap(t, v):
    a = v * tau
    rr = 0.144 * (1 - 0.472 * t + 0.034 * cos(27 * a + 5 * t))
    return head + V(
        (
            rr * sin(a),
            -0.011 - (rr + 0.024) * cos(a) + 0.079 * t,
            0.137 * cos(a) * (1 - t) + 0.024 + 0.161 * t + 0.009 * sin(11 * a),
        )
    )


grid(29, 71, lambda t, v: (cap(t, v), H, (t, v)), ivory)
for i in range(3):
    tube(lambda v: cap(0.109 * i, v), 0.011, H, ivory, 63, 6)
oval(head + 0.098 * Y + 0.071 * Z, 0.167 * X, 0.115 * Y, 0.133 * Z, tar, H, 24, 15)
for s in sides:

    def gauze(t, v):
        p = head + V(
            (
                0.126 * s * sin(pi * v / 2),
                0.086 * cos(pi * v / 2) + 0.058,
                0.151 - 0.089 * v,
            )
        )
        q = V(
            (
                s * (0.55 * sin(pi * v / 2) + 0.037 * cos(51 * v + t * 5)),
                0.54 * cos(pi * v / 2) + 0.131,
                0.427 + 0.151 * v + 0.056 * sin(37 * v) + 0.029 * sin(109 * v),
            )
        )
        return p.lerp(q, t) + sin(t * pi) * V((0.114 * s, 0.084, 0.072))

    def gw(t):
        return (
            mix("Head", "Chest", ease(t / 0.211))
            if t < 0.22
            else mix("Chest", f"Veil.{s}", ease((t - 0.22) / 0.474))
        )

    grid(34, 56, lambda t, v: (gauze(t, v), gw(t), (t, v)), tar)
    for j in range(9):
        tube(lambda t: gauze(t, 0.111 * j), 0.0038, gw, leather, 37, 5)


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
            (x * 0.894 + fold) * sin(a),
            -(y * 0.848 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(371 + 22 * sin(tau * v), 771 - 227 * u),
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


# Ragged ash-black hem with glowing cinders at torn tips.
def skirt(t, v, d=0):
    a = v * tau
    k = (
        0.209
        + 0.258 * t
        + 0.019 * sin(19 * a + t * 3)
        + 0.014 * cos(11 * a - t * 4)
        + d
    )
    return V(
        (
            k * sin(a),
            -(k - 0.008) * cos(a) + 0.033 * t,
            1.226 - 0.96 * t + 0.068 * t**7 * sin(13 * a) + 0.043 * t**9 * sin(44 * a),
        )
    )


def weight(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.431) * ease(3 * abs(sin(tau * v))),
    )


grid(
    39,
    137,
    lambda t, v: (
        skirt(t, v),
        weight(t, v),
        uv(287 + 24 * sin(tau * v * 8), 837 + t * 293),
    ),
    panel,
)
tube(lambda v: skirt(1, v), 0.009, lambda v: weight(1, v), tar, 152, 6)
for j in range(36):
    v = rand(0.003, 0.981)
    t = rand(0.734, 0.971)
    tube(
        lambda u: skirt(t + 0.023 * u, v + 0.011 * u, 0.002),
        lambda u: 0.004 * sin(pi * u),
        weight(t, v),
        smolder,
        11,
        5,
    )
    for i in range(4):
        bead(
            skirt(t + rand(-0.021, 0.021), v + rand(-0.01, 0.01), 0.003),
            rand(0.001, 0.003),
            weight(t, v),
            smolder,
        )


def bib(t, v, d=0):
    return skirt(0.906 * t, (v - 0.5) * 0.216, 0.021 + d + 0.008 * sin(22 * v + 2 * t))


def bw(t, v):
    return weight(0.906 * t, (v - 0.5) * 0.216)


grid(
    38, 42, lambda t, v: (bib(t, v), bw(t, v), uv(442 + 184 * v, 577 + 637 * t)), panel
)
for i in [0, 1]:
    stitch(lambda t: bib(t, i, 0.002), lambda t: bw(t, i), twine, 49, 0.0027)
for j in range(4):

    def seam(t):
        return bib(
            0.21 + 0.193 * j + 0.076 * sin(3 * t + j * 4), 0.17 + t * 0.71, 0.003
        )

    tube(seam, 0.004, lambda t: bw(0.21 + 0.193 * j, 0.17 + t * 0.71), leather, 21)
    for i in range(11):
        p = seam(i / 11)
        arc(
            [p + 0.013 * Z, p + 0.004 * F - 0.013 * Z + 0.009 * X],
            0.0026,
            bw(0.21 + 0.193 * j, 0.17 + i * 0.064),
            thread,
            5,
        )


def sash(t, d):
    return jerkin(0.314 + d, t * tau, 0.059)


leather_band(sash, lambda t: waist, 0.094)


# The shepherd's old funerary plaid folds towards a spiral horn clasp.
def plaid(t, v):
    a = tau * v
    k = 0.114 + 0.309 * t + 0.013 * cos(18 * a + t * 5)
    return V(
        (
            k * sin(a),
            -0.037 - 0.721 * k * cos(a),
            1.741 - 0.457 * t + 0.284 * t * abs(sin(a)) + 0.052 * sin(11 * a) * t,
        )
    )


grid(
    22,
    89,
    lambda t, v: (plaid(t, v), torso, uv(353 + 49 * sin(2 * tau * v), 304 + 86 * t)),
    panel,
)
for j in range(7):
    tube(
        lambda v: plaid(0.101 + 0.131 * j, v),
        0.0028,
        torso,
        thread if j % 2 else leather,
        108,
        5,
    )
for i in range(19):
    tube(lambda t: plaid(t, i / 19), 0.002, torso, twine, 25, 5)
p = plaid(0.397, 0)
tube(
    lambda t: p + F * 0.018 + (0.063 - 0.051 * t) * (Q(Y, t * 9) @ X),
    lambda t: 0.019 * (1 - 0.843 * t),
    torso,
    brass,
    38,
    9,
)


def chime(p, w, size):
    arc(
        [p, p - 0.087 * size * Z],
        lambda t: size * (0.014 + 0.041 * t * t),
        w,
        brass,
        12,
        17,
    )
    ring(
        p - 0.086 * size * Z,
        0.057 * size * X,
        0.057 * size * Y,
        0.005 * size,
        w,
        edge,
        17,
    )
    bead(p - 0.097 * size * Z, 0.014 * size, w, copper)


for j in range(3):
    w = group(f"Flock.{j}")
    p = V((-0.162 + 0.051 * j, -0.248, 1.201))
    q = p - 0.113 * Z + 0.073 * F - 0.061 * Z * (j % 2)
    arc([sash(0.93 + j * 0.02, 0), p, q], 0.005, w, twine)
    chime(q, w, 0.809)
for s in sides:
    p = sash(0.829, 0)
    q = p + V((0.033 * s, -0.159, -0.412 + 0.049 * s))
    arc([p, p - 0.121 * Z, q], 0.017, waist, twine, 22)
    for i in sides:
        arc(
            [q, q + 0.019 * i * X - 0.047 * Z, q + 0.026 * i * X - 0.118 * Z],
            lambda t: 0.031 * (1 - 0.72 * t),
            waist,
            tar,
            14,
            7,
        )
    for i in range(16):
        d = Q(Z, tau * i / 16) @ X
        arc(
            [q + 0.037 * d, q + 0.041 * d - rand(0.046, 0.103) * Z],
            lambda t: 0.011 * (1 - t),
            waist,
            hair,
            6,
            4,
        )
for j in [0, 1]:
    tube(
        lambda v: skirt(0.937 + 0.013 * j, v, 0.004),
        0.004,
        lambda v: weight(0.937 + 0.013 * j, v),
        wool,
        137,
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
            366 + 19 * sin(tau * v),
            732 + 229 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 277))
    for j in range(4):
        u = 0.139 + j * 0.099
        tube(lambda v: sleeve(u, v), 0.027, sw(u), wool, 27, 6)
    w = group(f"Cuff.{s}")

    def cuff(t, v):
        a = tau * v
        d = 0.081 + 0.041 * t + 0.013 * cos(11 * a)
        return k + d * (sin(a) * X + cos(a) * Y) - (0.411 + 0.069 * cos(8 * a)) * t * Z

    grid(
        18,
        59,
        lambda t, v: (cuff(t, v), w, uv(296 + 29 * sin(tau * v), 651 + t * 299)),
        panel,
    )
    for i in range(17):
        p = cuff(1, rand(0, 1))
        bead(p, rand(0.002, 0.006), w, smolder)
    for u in [0.67, 0.73, 0.79, 0.85, 0.91]:
        tube(lambda v: sleeve(u, v), 0.021, group(lower), wool, 24, 6)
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
# The ram's horn tapers into the bell, wrapped in crimson at the neck.
w = group("Crook")
c = grip[-1]


def trunk(t):
    return c + V((0.016 * cos(t * 29), 0.011 * sin(t * 27), -1.39 + 1.728 * t))


tube(trunk, lambda t: 0.023 + 0.004 * sin(t * 25), w, wood, 42, 11)
for j in range(6):
    tube(
        lambda t: trunk(t) + Q(Z, t * 17 + tau * j / 6) @ (0.021 * X),
        0.004,
        w,
        twine if j % 2 else leather,
        74,
        5,
    )


def horn(t):
    a = pi + 0.091 + t * 5.617
    return c + 0.462 * Z + (0.144 - 0.076 * t**3) * (X * sin(a) + Z * cos(a))


tube(horn, lambda t: 0.059 * (1.039 - t**1.51), w, copper, 61, 12)
for j in range(29):
    t = j / 30
    r = 0.059 * (1.037 - t**1.51)
    ring(
        horn(t),
        r * Y,
        (horn(t) - c - 0.462 * Z).normalized() * r,
        0.005,
        w,
        red if j in [1, 2, 3, 5, 12, 13] else brass,
        17,
        5,
    )
arc([small, horn(0.568)], 0.008, w, red)
arc([small, small - 0.043 * Z], 0.005, group("Chime"), red)
chime(small - 0.043 * Z, group("Chime"), 0.721)
# Lobed leaflets spread on alternating short petioles.
p = grip[1]
w = group("Parsley")
for i in range(22):
    u = Q(Z, i * 2.399) @ X
    v = Z.cross(u)
    d = (0.292 + rand(0, 0.132)) * Z + (0.079 + rand(0, 0.191)) * u + 0.071 * X
    arc([p - 0.531 * d + 0.039 * u, p + 0.012 * u, p + d], 0.005, w, lime, 13, 5)
    for j in range(3):
        q = p + 0.029 * u + (0.669 + 0.157 * j) * d
        for s in sides:
            a = 0.047 * s * v + 0.022 * Z
            arc([q, q + a], 0.0027, w, lime, 4)
            for k in [-1, 0, 1]:
                b = Q(Z, k * 0.711) @ a
                oval(
                    q + a + 0.419 * b,
                    0.436 * v.cross(Z) * 0.027,
                    0.019 * Z,
                    0.713 * b,
                    parsley if (i + j) % 3 else lime,
                    w,
                    6,
                    4,
                )

mesh.finish("A grave too warm")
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
        -0.067
        + 0.073 * breath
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
            + 0.109 * breath
            + 0.291 * inhale
            - 0.24 * vent
            + 0.211 * hit
            + 0.362 * trace,
        )
        @ Q(X, -0.172 + 0.046 * cos(p) - 0.047 * inhale - 0.183 * trace + 0.359 * bow),
    )
    key(
        "Chime",
        Q(
            X,
            0.167
            + 0.166 * breath
            - 0.499 * step * cos(p)
            + 0.349 * inhale
            - 1.207 * vent
            + 0.387 * hit
            - 0.781 * trace
            - 0.197 * kneel,
        ),
    )
    key(
        "Crook",
        Q(
            X,
            0.021 * sin(p)
            - 0.012 * step * cos(p)
            + 0.076 * inhale
            - 0.034 * vent
            - 0.071 * hit
            + 0.084 * trace,
        ),
    )
    key(
        "Parsley",
        Q(
            X,
            0.067 * sin(p - 0.413)
            - 0.147 * step * cos(p - 0.36)
            - 0.237 * inhale
            + 0.249 * vent
            + 0.196 * hit
            - 0.197 * trace,
        ),
    )
    for j in range(3):
        key(
            f"Flock.{j}",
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
            f"Veil.{s}",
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
            f"Cuff.{s}",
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
                - 0.287 * step * max(0, cos(p) * s)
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
            hand = Q(
                Y,
                -0.044
                + 0.025 * breath
                - 0.037 * step
                - 0.124 * inhale
                + 0.041 * vent
                + 0.094 * hit
                - 0.061 * trace,
            ) @ Q(
                X,
                0.037
                + 0.027 * breath
                + 0.163 * step * cos(p)
                - 0.561 * inhale
                + 1.564 * vent
                - 0.342 * hit
                + 0.118 * trace
                - 0.047 * kneel,
            )
            target = h + V(
                (
                    -0.028 * breath
                    - 0.043 * step
                    - 0.167 * inhale
                    + 0.411 * vent
                    - 0.063 * hit
                    - 0.071 * trace,
                    -0.024 * breath
                    - 0.183 * step * cos(p)
                    + 0.069 * inhale
                    - 0.667 * vent
                    + 0.129 * hit
                    - 0.099 * trace
                    - 0.174 * bow,
                    0.042
                    + 0.024 * cos(p)
                    + 0.119 * step
                    + 0.279 * inhale
                    - 0.041 * vent
                    + 0.097 * hit
                    + 0.076 * trace
                    + 0.029 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.279
                + 0.037 * breath
                - 0.131 * step * cos(p)
                - 0.129 * inhale
                + 0.086 * vent
                + 0.118 * hit
                - 0.107 * listen
                - 0.037 * kneel,
            )
            target = h + V(
                (
                    0.033 * breath
                    + 0.113 * step
                    + 0.183 * inhale
                    + 0.311 * vent
                    + 0.128 * hit
                    + 0.197 * trace,
                    -0.027 * breath
                    + 0.091 * step * cos(p)
                    - 0.217 * inhale
                    + 0.249 * vent
                    + 0.039 * hit
                    - 0.164 * trace
                    - 0.158 * bow,
                    0.031
                    + 0.026 * breath
                    + 0.051 * step
                    + 0.186 * inhale
                    + 0.089 * vent
                    + 0.097 * hit
                    + 0.396 * trace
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
