"""Orra Dell • Keeper of Night Invitations. Blender 4.3 -- model.glb."""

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
    "Orra Dell", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(26673)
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
    shoulder = V((s * 0.259, 0, 1.604))
    elbow = V((s * 0.399, -0.046, 1.296))
    wrist = V((s * 0.527, -0.129 - 0.043 * s, 1.057 + 0.021 * s))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
for s in sides:
    h = arms[s][2]
    joint(f"Thumb.{s}", h + 0.031 * F, h - 0.082 * Z, f"Hand.{s}")
    joint(f"Grip.{s}", h - 0.066 * Z, h - 0.141 * Z, f"Hand.{s}")
    joint(f"Lock.{s}", head + 0.091 * s * X, head + 0.104 * s * X - 0.127 * Z, "Head")
    joint(
        f"Hemfold.{s}",
        V((s * 0.134, 0.071, 1.721)),
        V((s * 0.271, 0.111, 1.537)),
        "Chest",
    )
for name, x, y, z in [
    ("Bowls", 0.226, -0.193, 1.18),
    ("Rolls", -0.257, -0.182, 1.207),
    ("Token", -0.057, -0.266, 1.119),
]:
    c = V((x, y, z))
    joint(name, c, c - 0.318 * Z, "Root")
for j in range(4):
    a = V((0, -0.606 - 0.487 * j, 0.029))
    joint(f"Hearth.{j}", a, a + 0.274 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Household cloth",
    Path(__file__).resolve().parents[3]
    / "site/model-catalog/portraits/cast-orra_dell_night_invitations.webp",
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
whisker = finish("Guard hair", (0.166, 0.129, 0.112))
leather = finish("Saddle hide", (0.043, 0.027, 0.018))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.287, 0.173, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.106, 0.065, 0.033), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 622, 1 - y / 1000)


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


skin = finish("Fireproof gloves", (0.317, 0.177, 0.121))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.108, 0.093, 0.081))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.176, 0.123, 0.083), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000537


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 46, -132, 74),
    (-242, 101, -98, 112),
    (-207, 137, -67, 149),
    (-173, 156, -39, 175),
    (-121, 167, -18, 195),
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


# Adapt the Reed Sisters face loft to the quartermaster’s strong jaw and hooded eyes.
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
        + 35 * g(x, z + 38, 32, 52)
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


# Fit a separate complexion atlas to Orra. Fine pores and liver spots wrap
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
    - 0.507 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.082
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
complexion = finish("Host complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Orra • weathered cheeks", width=W, height=D)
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


# Swept-back temple curls and a tightly coiled grey bun.
def curl(t, a, r=0):
    low = 173 * cos(a) + 22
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
                a + 0.148 * (1 - t) + 0.046 * sin(17 * t + i),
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
        rng.choice([hair, fibre, whisker]),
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
            rng.choice([hair, fibre, whisker]),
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
oval(head + 0.102 * Y + 0.051 * Z, 0.098 * X, 0.067 * Y, 0.089 * Z, hair, H, 25, 16)
for j in range(5):
    for s in sides:
        arc(
            [
                head + V((s * x, y, z))
                for x, y, z in [
                    (0.044, -0.039, 0.117),
                    (0.101, -0.012, 0.094 - 0.009 * j),
                    (0.101, 0.063, 0.097 - 0.017 * j),
                    (0.062, 0.13, 0.081 - 0.013 * j),
                    (0, 0.147, 0.017),
                ]
            ],
            0.009,
            H,
            rng.choice([fibre, whisker, hair]),
            29,
        )
for j in range(3):
    arc(
        [
            head + V((0.002, 0.128, 0.061)),
            head + V((-0.071, 0.147, -0.044)),
            head + V((-0.137 + 0.017 * j, 0.156, -0.263)),
            head + V((-0.181, 0.113, -0.323 - 0.017 * j)),
        ],
        0.005,
        H,
        threadred,
        21,
        5,
    )
# Twin swirls follow the ellipsoid into a central rosette. Hold the sweep with a pierced iron comb.
c = head + 0.102 * Y + 0.051 * Z
for j in range(71):

    def swirl(t):
        a = tau * j / 71 + 1.763 * t + 0.045 * sin(13 * t + 0.471 * j)
        q = t * 1.683 + 0.041 * cos(j)
        return (
            c
            + 0.104 * cos(q) * sin(a) * X
            + 0.073 * sin(q) * Y
            + 0.093 * cos(q) * cos(a) * Z
        )

    tube(
        swirl,
        lambda t: 0.0063 * (1.019 - 0.871 * t),
        H,
        [fibre, hair, whisker, hair][j % 4],
        22,
        6,
    )
    tube(
        lambda t: swirl(t) + 0.005 * (swirl(t) - c).normalized(),
        lambda t: 0.0013 * (1.01 - t),
        H,
        whisker,
        19,
        4,
    )
for j in range(2):
    ring(
        c + 0.073 * Y,
        (0.019 + 0.006 * j) * X,
        (0.019 + 0.006 * j) * Z,
        0.003,
        H,
        copper,
    )
arc(
    [
        c + 0.074 * Y - 0.043 * X - 0.029 * Z,
        c + 0.081 * Y,
        c + 0.074 * Y + 0.043 * X + 0.029 * Z,
    ],
    0.004,
    H,
    brass,
    11,
)
bead(c + 0.082 * Y, 0.007, H, threadred)

# Turned neck opening and nested split cowls leave the jaw exposed.
oval(V((0, -0.017, 1.726)), 0.073 * X, 0.074 * Y, 0.154 * Z, skin, torso)
for j in range(5):

    def ruff(a):
        q = tau * a
        return V(
            (
                (0.14 + 0.019 * j) * sin(q),
                -(0.128 + 0.027 * j) * cos(q) - 0.032,
                1.721
                - 0.011 * j
                - (0.027 + 0.016 * j) * max(0, cos(q))
                + 0.016 * sin(2 * q + j * 0.97),
            )
        )

    tube(ruff, 0.024, torso, [bone, fibre, fibre, leather, fibre][j], 57, 9)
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
            (0.235, 0.201, 1.279),
            (0.222, 0.201, 1.411),
            (0.279, 0.209, 1.519),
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
        uv(307 + 12 * sin(tau * v), 284 - 48 * u),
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
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(268 + 19 * t, 356 + 11 * v)),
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


# Four hems are cut on different diagonals and separately bound to each leg.
for s in sides:
    w = group(f"Apron.{s}")
    for j in range(3):

        def skirt(t, v):
            a = s * (0.014 + 0.081 * j + (3.117 - 0.071 * j) * v - 0.041 * t)
            d = 0.019 * t * sin(19 * a + 1.14 * t) + 0.008 * sin(39 * a) + 0.017 * j
            return V(
                (
                    (0.257 + 0.091 * t + d) * sin(a),
                    -(0.226 + 0.072 * t + d) * cos(a) - 0.019,
                    1.173
                    - t
                    * (
                        0.829
                        - 0.097 * j
                        + 0.029 * sin(9 * v + 2 * j)
                        + 0.041 * sin(11 * v)
                        + 0.037 * (s < 0)
                    )
                    + 0.019 * t**6 * sin(v * 131),
                )
            )

        grid(
            22,
            66,
            lambda t, v: (skirt(t, v), w, uv(186 + 16 * sin(v * 27), 611 + 56 * t)),
            panel,
        )
        for v in (0, 1):
            tube(lambda t: skirt(t, v), 0.003, w, thread if not j else leather, 31, 5)
        for k in range(87):
            v = (k + 0.5) / 87
            a = skirt(1, v)
            arc(
                [a, a + 0.008 * F, a + rand(0.003, 0.033) * -Z + rand(-0.01, 0.01) * X],
                0.0018,
                w,
                rng.choice([fibre, thread, bone]),
                5,
                4,
            )

    def mantle(t, v):
        a = s * (0.061 + 3.082 * v - 0.113 * t)
        d = 0.016 * sin(26 * v + 1.31 * t) + 0.013 * sin(46 * v)
        return V(
            (
                (0.184 + 0.248 * t**0.67 + d) * sin(a),
                -(0.191 + 0.097 * t + d) * cos(a) - 0.018,
                1.725
                - (
                    0.207
                    + 0.109 * v
                    + 0.047 * sin(13 * v)
                    + (0.091 + 0.042 * v) * (s > 0)
                )
                * t**1.578
                + 0.009 * t**8 * sin(v * 77),
            )
        )

    def mw(t):
        return mix("Chest", f"Hemfold.{s}", ease(t / 0.783))

    grid(
        26,
        66,
        lambda t, v: (mantle(t, v), mw(t), uv(184 + 13 * sin(v * 15), 175 + 34 * t)),
        panel,
    )
    for k in range(87):
        a = mantle(1, k / 87)
        arc(
            [a, a + 0.011 * s * X, a + rand(0.008, 0.022) * -Z],
            0.0018,
            mw(1),
            fibre,
            5,
            4,
        )
    tube(lambda v: mantle(0.988, v), 0.004, mw(0.988), fibre, 68, 5)
    if s > 0:
        # Refusal stripe reappears over the shoulder and continues down her back.
        for j in range(4):

            def line(t):
                a = 0.313 + 0.516 * sin(pi * t) ** 0.57 + 0.044 * j
                return mantle(a, t) + 0.008 * V((sin(pi * t), -cos(pi * t), 0.51))

            tube(
                line,
                0.009,
                lambda t: mw(0.313 + 0.516 * sin(pi * t) ** 0.57 + 0.044 * j),
                threadred if j != 2 else leather,
                88,
                6,
            )
        for i in range(13):
            t = 0.081 + 0.067 * i
            arc(
                [mantle(t, 0.184), mantle(t, 0.218) + 0.018 * F, mantle(t, 0.251)],
                0.0024,
                mw(t),
                thread,
                8,
                5,
            )


def apron(t, v):
    return V(
        (
            0.046 + 0.25 * (v - 0.5) + 0.036 * t,
            -0.336 - 0.041 * t + 0.016 * sin(18 * v + t),
            1.179 - 0.647 * t - 0.061 * v + 0.016 * sin(11 * v) * t**5,
        )
    )


w = group("Hem")
grid(31, 32, lambda t, v: (apron(t, v), w, uv(294 + 54 * v, 463 + 189 * t)), panel)
for v in [0.039, 0.084, 0.936]:
    tube(lambda t: apron(t, v), 0.004, w, threadred, 34)
for j in range(39):
    a = apron(1, j / 39)
    arc([a, a + rand(0.011, 0.051) * -Z], 0.002, w, bone, 4, 4)
for i in range(3):
    t = 0.214 + 0.069 * i
    leather_band(
        lambda u, v: jerkin(t + v + 0.019 * cos(u * tau + i), tau * u, 0.026),
        lambda u: jw(t),
        0.078,
    )
    tube(
        lambda u: jerkin(t + 0.019 * cos(u * tau + i), tau * u, 0.03),
        0.019,
        jw(t),
        leather,
        58,
        7,
    )
    buckle(jerkin(t, 0.481 * i - 0.4, 0.056), -0.193 * i, jw(t), 0.024)
p = V((-0.093, -0.301, 1.634))
ring(p, 0.041 * X, 0.041 * Z, 0.007, torso, brass)
arc([p - 0.05 * X - 0.013 * Z, p + 0.051 * X + 0.013 * Z], 0.005, torso, copper)
arc(
    [p, V((-0.193, -0.274, 1.399)), V((-0.249, -0.191, 1.214))],
    0.018,
    torso,
    leather,
    23,
)
buckle(V((-0.179, -0.293, 1.471)), 0.343, torso, 0.022)

# The cross-section is a rising spiral with two superimposed cinch straps.
w = group("Rolls")
for i in range(2):
    c = V((-0.321, -0.153, 0.992 - i * 0.245))
    d = V((0.268, -0.963, 0))
    a = Z.cross(d).normalized()

    def roll(t, v):
        return (
            c
            + (0.431 * t - 0.211) * d
            + (0.119 + 0.005 * sin(v * 27 + t * 6))
            * (a * sin(tau * v) + Z * cos(tau * v))
        )

    grid(21, 46, lambda t, v: (roll(t, v), w, uv(131 + t * 36, 410 + 53 * v)), panel)
    for s in sides:
        u = float(s > 0)
        q = c + (0.431 * u - 0.211) * d
        oval(q, a * 0.12, Z * 0.12, d * 0.008, tar, w)
        tube(
            lambda t: q
            + 0.007 * s * d
            + (0.011 + 0.107 * t) * (a * sin(19.4 * t) + Z * cos(19.4 * t)),
            0.017,
            w,
            fibre,
            89,
            8,
        )
    for x in [0.264, 0.769]:
        for j in [-1, 0, 1]:
            tube(
                lambda v: roll(x + 0.047 * j, v),
                0.011,
                w,
                threadred if j else leather,
                46,
            )
        buckle(roll(x, 0.36) + 0.012 * F, -0.076, w, 0.022)
    arc(
        [c + 0.121 * a, c + 0.136 * a + 0.041 * Z, c + 0.091 * a + 0.138 * Z],
        0.016,
        w,
        leather,
    )
w = group("Bowls")
clay = finish("Hearth clay", (0.187, 0.082, 0.044), rough=0.722)
for j in range(3):
    c = V((0.313, -0.226, 0.806 + 0.053 * j))
    r = 0.113 - 0.009 * j

    def basin(t, v):
        f, k = profile(
            [
                (0.018, 0),
                (0.674, 0.017),
                (0.928, 0.053),
                (1, 0.108),
                (0.921, 0.108),
                (0.811, 0.058),
                (0.641, 0.029),
                (0, 0.019),
            ],
            t,
        )
        return c + r * f * (X * cos(tau * v) + Y * sin(tau * v)) + k * Z

    grid(28, 39, lambda t, v: (basin(t, v), w, (t, v)), clay)
    ring(c + 0.107 * Z, r * X, r * Y, 0.005, w, bone, 37)
    arc([c + r * F + 0.062 * Z, c + r * F + 0.095 * Z], 0.002, w, bone)
    for s in sides:
        for k in range(2):
            p = c + r * F + (0.068 + 0.013 * k) * Z
            arc([p, p + 0.016 * s * X + 0.009 * Z], 0.002, w, bone)
c = V((0.313, -0.226, 0.806))
for j in range(5):
    v = tau * j / 5 + 0.253
    h = X * cos(v) + Y * sin(v)
    arc(
        [
            c,
            c + 0.107 * h + 0.024 * Z,
            c + 0.127 * h + 0.136 * Z,
            V((0.233, -0.211, 1.179)),
        ],
        0.005,
        w,
        thread,
        33,
    )
for j in range(3):
    ring(c + (0.054 + 0.043 * j) * Z, 0.124 * X, 0.124 * Y, 0.004, w, thread, 39)
w = group("Token")
textile(V((-0.104, -0.313, 1.07)), 0.068 * X, 0.062 * Y, 0.094 * Z, w, (273, 419))
buckle(V((-0.104, -0.377, 1.067)), 0.11, w, 0.017)
p = V((-0.012, -0.391, 1.118))
arc([p + 0.099 * Y, p, p - 0.094 * Z], 0.004, w, brass)
arc([p - 0.087 * Z, p - 0.157 * Z], 0.021, w, bone, 4, 4)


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

    limit = 0.564 if upper.startswith("Arm") else 1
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
        lambda u, v: uv(144 + 11 * sin(tau * v), 773 + 77 * u),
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
        lambda u, v: (boot(u, v), shoe, uv(151 + 12 * sin(tau * v), 966 - 58 * u)),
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
            153 + 11 * sin(tau * v),
            237 + 52 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (162, 247))
    for i in [0.223, 0.314, 0.471, 0.512]:
        tube(
            lambda t: sleeve(i + 0.011 * sin(tau * 5 * t), t),
            0.006,
            sw(i),
            panel,
            37,
            6,
            sampled(158, 269 if i < 0.55 else 311, 14, 17),
        )

    for i in range(4):
        tube(
            lambda v: sleeve(0.471 + i * 0.029 + 0.013 * cos(v * 14), v),
            0.016,
            sw(0.471 + i * 0.029),
            bone if i % 2 else panel,
            31,
            7,
            sampled(132, 317, 12, 29),
        )
    for i in range(8):
        tube(
            lambda v: sleeve(0.692 + i * 0.038 + 0.013 * v, v),
            0.008,
            sw(0.703 + i * 0.038),
            leather if i % 2 else fibre,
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
            sampled(147, 811, 21, 83),
        )

for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.047 * X, 0.046 * Y, 0.049 * Z, skin, w, 16, 10)
    oval(h - 0.039 * Z, 0.041 * X, 0.053 * Y, 0.074 * Z, skin, w, 19, 14)
    f = group(f"Grip.{s}")
    for j in range(4):
        p = h + 0.023 * s * X + F * (0.037 - 0.023 * j) - 0.068 * Z
        q = p + 0.004 * s * X - 0.039 * Z
        a = q - 0.019 * s * X - (0.039 - 0.003 * j) * Z
        d = a - 0.028 * s * X - 0.017 * Z
        arc([p, q, a, d], lambda t: 0.0129 - 0.004 * t, f, skin, 19, 8)
        for c in [p, q, a, d]:
            oval(c, 0.011 * X, 0.011 * Y, 0.012 * Z, skin, f)
        oval(d - 0.008 * Z, 0.008 * X, 0.007 * Y, 0.004 * Z, blush, f)
        arc(
            [
                p + 0.01 * s * X,
                h + 0.039 * s * X + (p.y - h.y) * Y * 0.66 - 0.022 * Z,
                h + 0.041 * s * X,
            ],
            0.0021,
            w,
            blush,
            11,
            5,
        )
        for k in range(2):
            arc(
                [
                    q + 0.006 * s * X + 0.009 * Y,
                    q + 0.011 * s * X - 0.004 * k * Z,
                    q + 0.006 * s * X - 0.009 * Y,
                ],
                0.00084,
                f,
                fold,
                9,
                4,
            )
    f = group(f"Thumb.{s}")
    p = h + 0.041 * F - 0.029 * Z
    q = p - 0.024 * s * X + 0.017 * F - 0.033 * Z
    d = q - 0.012 * s * X - 0.023 * Z
    arc([p, q, d], lambda t: 0.018 - 0.007 * t, f, skin, 15, 8)
    oval(d, 0.012 * X, 0.011 * Y, 0.013 * Z, skin, f)
    oval(d + 0.009 * F, 0.009 * X, 0.005 * Y, 0.009 * Z, blush, f)

glow = finish("Bed of coals", (0.781, 0.152, 0.026), glow=2.47)
glow.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.593,
    0.106,
    0.033,
    1,
)
for j in range(4):
    p = V((0, -0.606 - 0.487 * j, 0.029))
    w = group(f"Hearth.{j}")
    ring(p, 0.244 * X, 0.244 * Y, 0.007, w, glow, 29)
    for k in range(9):
        a = tau * k / 9
        d = 0.17 * (X * cos(a) + Y * sin(a))
        arc(
            [
                p + d,
                p + 0.89 * d + 0.161 * Z,
                p + 0.081 * X + 0.74 * d + 0.228 * Z,
                p + 0.67 * d + (0.273 + 0.106 * j + 0.097 * cos(3 * a)) * Z,
            ],
            lambda t: 0.026 * (1.011 - t),
            w,
            glow,
            18,
            6,
        )
        bead(
            p + 0.59 * d + (0.293 + 0.106 * j + 0.124 * cos(3 * a)) * Z, 0.009, w, glow
        )
mesh.finish("Invitation without expiry")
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
        + -0.179 * vent
        - 0.173 * hit
        + -0.271 * trace,
    ) @ Q(
        X,
        0.04
        + 0.029 * cos(p)
        + 0.061 * step
        - 0.103 * inhale
        + 0.173 * vent
        - 0.181 * hit
        + 0.144 * back
        - 0.061 * trace
        + 0.361 * kneel,
    )
    tilt = Q(
        Z,
        -0.144
        + 0.077 * breath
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
    for tag, s in [("Rolls", -1), ("Token", 0), ("Bowls", 1)]:
        key(
            tag,
            Q(
                Y,
                -s
                * (
                    0.061
                    + 0.037 * sin(p + s * 0.68)
                    + 0.058 * step
                    + 0.119 * inhale
                    + 0.092 * trace
                    + 0.117 * kneel
                ),
            )
            @ Q(
                X,
                -0.029
                + 0.073 * cos(p + s)
                - 0.256 * step * max(0, s * cos(p))
                - 0.197 * vent
                - 0.169 * hit
                - 0.123 * kneel,
            ),
        )
    for j in range(4):
        f = 22 + 9 * j
        key(f"Hearth.{j}", Q(), -offset)
        b = rig.pose.bones[f"Hearth.{j}"]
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
                - 0.512 * step * max(0, cos(p) * s)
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
        sight = ready if s < 0 else listen
        rod = ready if s > 0 else listen
        lunge = cue(34 + 5 * s, 46 + 3 * s, 49 + s, 75 + 8 * s)
        hand = Q(
            Y,
            -s
            * (0.063 + 0.049 * breath + 0.632 * sight - 0.131 * lunge + 0.229 * trace),
        ) @ Q(
            X,
            -0.176
            + 0.077 * breath
            - 0.119 * step * sin(p)
            - 1.929 * sight
            - 1.379 * rod
            - 1.831 * lunge
            - 0.388 * hit
            - 0.179 * kneel
            - 1.117 * trace,
        )
        disp = V(
            (
                s
                * (
                    0.031 * breath
                    + 0.021 * step
                    - 0.414 * sight
                    - 0.396 * rod
                    - 0.106 * lunge
                    + 0.093 * hit
                    - 0.069 * trace
                ),
                -0.029 * breath
                + 0.196 * step * cos(p) * s
                - 0.349 * sight
                - 0.379 * rod
                - 0.516 * lunge
                + 0.047 * hit
                - 0.263 * kneel
                - 0.321 * trace,
                0.032 * breath
                + 0.058 * step
                + 0.536 * sight
                + 0.562 * rod
                + 0.349 * lunge
                + 0.123 * hit
                - 0.084 * back
                + (0.269 - 0.119 * s) * trace
                - 0.051 * kneel,
            )
        )
        key(
            f"Grip.{s}",
            Q(
                Y,
                s
                * (
                    0.139
                    + 0.128 * cos(p)
                    + 0.163 * step
                    + 0.216 * rod
                    - 0.212 * lunge
                    + 0.269 * hit
                    - 0.253 * trace
                ),
            ),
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
