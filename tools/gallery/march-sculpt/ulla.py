"""Ulla Spadeley • Cellar orchardist. Blender 4.3 -- model.glb."""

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
    "Ulla Spadeley", bpy.data.armatures.new("Root Choir")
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
rng = random.Random(4277)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.079, 1.857))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Apron", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.145, 0, 1.05))
    knee = V((s * 0.172, -0.047, 0.578))
    ankle = V((s * 0.195, 0.014 + s * 0.076, 0.111))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.254, 0, 1.604))
    elbow = V((s * 0.441, -0.099, 1.273))
    wrist = V((-0.469, -0.388, 1.298)) if s < 0 else V((0.296, -0.383, 1.513))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")
    joint(
        f"Braid.{s}",
        head + V((s * 0.133, -0.011, -0.068)),
        head + V((s * 0.182, -0.09, -0.251)),
        "Chest",
    )
    joint(
        f"Hamper.{s}",
        root + V((s * 0.334, -0.045, 0.074)),
        root + V((s * 0.44, -0.075, -0.167)),
        "Root",
    )
joint(
    "Spade",
    arms[-1][2] + V((-0.01665, -0.088, -1.222)),
    arms[-1][2] - 1.14 * Z,
    "Hand.-1",
)
joint(
    "Pear",
    arms[1][2] + F * 0.09 + Z * 0.107,
    arms[1][2] + F * 0.09 + Z * 0.208,
    "Hand.1",
)
joint(
    "Leaf",
    arms[1][2] + F * 0.09 + Z * 0.247,
    arms[1][2] + F * 0.09 + Z * 0.25 + 0.076 * X,
    "Pear",
)

mesh.sculpt()
panel = mesh.front = paint(
    "Ulla's orchard cloth",
    Path(__file__).resolve().parents[3] / "site/factions/root_choir/ulla_spadeley.png",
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
eye = finish("Malt", (0.093, 0.038, 0.007), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.109, 0.037, 0.012))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.432, 0.202, 0.052), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 613, 1 - y / 920)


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


skin = finish("Sunburnt knuckles", (0.284, 0.129, 0.075))
blush = finish("Warm ochre", (0.181, 0.063, 0.034))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.149, 0.113, 0.089))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Split willow", (0.212, 0.092, 0.031))
thread = finish("Root silk", (0.57, 0.265, 0.074), 0.18, 0.5)
leaf = finish("Russet leaf", (0.164, 0.083, 0.012))
sclera = finish("Ivory", (0.165, 0.103, 0.066))
fruit = finish("Lantern pear", (0.903, 0.379, 0.032), 0, 0.37, 0.105)
iron = finish("Auburn horn", (0.107, 0.046, 0.013), 0.25, 0.28)
dark = finish("Dark apron lining", (0.042, 0.017, 0.010))
blue = finish("Indigo", (0.034, 0.038, 0.077))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000656


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 61, -132, 74),
    (-242, 111, -98, 112),
    (-207, 148, -67, 149),
    (-173, 151, -39, 175),
    (-121, 172, -18, 195),
    (-79, 184, -3, 213),
    (-41, 192, 4, 218),
    (0, 189, 11, 219),
    (59, 185, 14, 224),
    (114, 185, 19, 221),
    (176, 171, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to a broad chin and aged cheeks.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 17 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 31 * g(x, z + 38, 27, 52)
        + 39 * g(x, z + 87, 35, 34)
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
    # Weathered skin: lateral eye folds, a heavy jaw and nasolabial crease.
    f += 5.3 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 3.1 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 2.1 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 11 * g(x - 114, z + 167, 42, 42) + 14 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Ulla. Fine pores and liver spots wrap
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


tone = np.random.default_rng(7853).normal(0.87, 0.065, (D, W))
tone += (
    0.17 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.39 * dapple(82, 2, 57, 36)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.083
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(520):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.542, 0.367, 0.267]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("White cellar light", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Ulla • weathered cheeks", width=W, height=D)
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
oval(head - 0.143 * Z, 0.099 * X, 0.099 * Y, 0.134 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (36 + 91 * u),
            -8 + 4 * u + sin(pi * u) * (-10 + 24 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.49 + s * 0.025, 0.47)
    for r, d, m in [(0.0092, 0.0022, eye), (0.0058, 0.0034, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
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
        z = 29 + 20 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.002 * (1.1 - t),
            H,
            rng.choice([wood, hair, whisker]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (37 + 92 * t), -2 + 19 * sin(pi * t), 1.6),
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
    ear = pt(s * 193, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    ring(ear + s * 0.016 * X - 0.042 * Z, X * 0.013, Z * 0.019, 0.003, H, brass)


def mouth(u, v, k):
    x = 153 * (u - 0.5)
    z = (
        -169
        - 8 * abs(2 * u - 1) ** 2
        + sin(pi * u) * ((14 if k else -21) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (4.5 + 4.2 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.446, 0.298, 0.221]) + grad * np.array(
    [-0.042, -0.107, -0.073]
)
gradient.pixels.foreach_set(rgba.ravel())
gradient.pack()
liptex.image = gradient
t.links.new(liptex.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
for k in [0, 1]:
    grid(42, 12, lambda u, v: (mouth(u, v, k), H, (u, v)), lip)
tube(lambda u: mouth(u, 0, 0) + F * 0.00052, 0.00126, H, fold, 34)


# Kerchief over split waves. The rear panel falls past her collar.
def scarf(t, v):
    a = tau * v
    b = t * (1.88 - 0.95 * cos(a) + 0.04 * cos(a * 7))
    return head + V(
        (
            0.166 * sin(b) * sin(a),
            0.042 - 0.225 * sin(b) * cos(a),
            0.211 * cos(b) + 0.006 * sin(a * 12) * sin(b),
        )
    )


grid(
    26,
    58,
    lambda u, v: (scarf(u, v), H, uv(249 + 33 * sin(v * tau), 23 + 53 * u)),
    panel,
)
for t in [0.91, 0.99]:
    tube(lambda v: scarf(t, v), 0.0035, H, blue, 70)
    stitch(lambda v: scarf(t, v) + 0.003 * Z, H, copper, 70)


def veil(u, v):
    return head + V(
        (
            (v - 0.5) * (0.29 + 0.205 * u) - 0.083 * u,
            0.144 + 0.167 * u + 0.022 * cos(31 * v + u),
            0.119 - 0.56 * u + 0.023 * cos(22 * v),
        )
    )


grid(27, 46, lambda u, v: (veil(u, v), H, uv(224 + 47 * v, 64 + 49 * u)), panel)
for s in sides:
    for j in range(22):
        p = [
            head + V((s * 0.012, -0.107, 0.119)) + Z * 0.0013 * j,
            head + V((s * 0.111, -0.125, 0.097 - 0.0017 * j)),
            head + V((s * 0.145, -0.063, -0.003 - 0.002 * j)),
            head + V((s * 0.137, 0.004, -0.134)),
        ]
        arc(
            p,
            0.009 if j < 8 else rand(0.001, 0.004),
            H,
            rng.choice([whisker, hair, hair, wood]),
            16,
            5,
        )
    for i in range(28):
        start = head + V((s * rand(0.024, 0.062), -0.097, rand(0.088, 0.109)))
        mid = head + V(
            (s * rand(0.125, 0.159), rand(-0.112, -0.082), rand(0.024, 0.078))
        )

        def wisp(t):
            p = path(
                [
                    start,
                    mid,
                    head + V((s * 0.141, -0.047, -0.052)),
                    head + V((s * 0.147, -0.115, -0.141)),
                ],
                t,
            )
            return p + 0.007 * X * cos(18 * t + i) + 0.009 * Y * sin(18 * t + i)

        rand_r = rand(0.001, 0.007)
        tube(
            wisp,
            lambda t: rand_r * (1 - 0.72 * t),
            H,
            rng.choice([whisker, hair, wood]),
            22,
            5,
        )

    def plait(t):
        return path(
            [
                head + V((s * 0.135, -0.01, -0.076)),
                V((s * 0.151, -0.207, 1.683)),
                V((s * 0.196, -0.249, 1.491)),
                V((s * 0.159, -0.246, 1.247)),
            ],
            t,
        )

    w = group(f"Braid.{s}")
    for j in range(3):

        def curl(t):
            a = t * 9 * pi + j * tau / 3
            return plait(t) + (0.027 * X * sin(a) + 0.016 * Y * sin(2 * a)) * (
                1 - 0.63 * t * t
            )

        tube(curl, lambda t: 0.024 * (1 - 0.7 * t * t), w, [hair, wood, hair][j], 93, 8)
        for k in range(5):
            tube(
                lambda t: curl(t)
                + (0.021 - 0.015 * t * t)
                * (F * cos(k * 0.54 - 1) + X * sin(k * 0.54 - 1)),
                0.00113,
                w,
                rng.choice([wood, hair, whisker]),
                88,
                4,
            )
    for j in range(4):
        ring(plait(0.93 + 0.009 * j), X * 0.022, Y * 0.017, 0.0035, w, brass)


def jacket(t, a):
    x, d, z = profile(
        [
            (0.302, 0.221, 1.024),
            (0.283, 0.221, 1.214),
            (0.294, 0.237, 1.365),
            (0.312, 0.239, 1.503),
            (0.279, 0.179, 1.611),
            (0.132, 0.115, 1.682),
            (0.092, 0.083, 1.714),
        ],
        t,
    )
    fold = 0.009 * cos(17 * a + 0.8 * sin(11 * t)) + 0.004 * sin(35 * a + t * 13)
    return V(((x + fold) * sin(a), -(d + fold) * cos(a) - 0.035 * t, z))


def jw(t):
    return mix("Root", "Chest", ease((t - 0.17) / 0.45))


grid(
    38,
    76,
    lambda t, v: (
        jacket(t, tau * v),
        jw(t),
        uv(319 + 39 * sin(tau * v), 351 - 156 * t),
    ),
    panel,
)
for j in range(3):
    tube(
        lambda v: jacket(0.84 + 0.039 * j + 0.016 * cos(17 * v * tau), v * tau),
        0.008,
        torso,
        [straw, leather, floss][j],
        91,
    )


# Three nested petticoats. Only the front folds follow the knees.
def skirt(t, a, j):
    end = [0.332, 0.452, 0.602, 0.723][j]
    flutter = (
        0.017 * sin(7 * a) + 0.013 * sin(13 * a + 1.72 * j) - 0.014 * cos(18 * a)
    ) * (1 - t)
    z = end + (1.172 - end) * t + flutter
    r = 0.283 + (0.49 - end * 0.153) * (1 - t) * (0.342 + 0.064 * j) + 0.015 * j
    fold = (
        0.015 * cos(17 * a + 5 * t) + 0.009 * sin(29 * a + 3 * t) + 0.007 * cos(43 * a)
    ) * (1.3 - t)
    return V(((r + fold) * sin(a), -(r * 0.816 + fold) * cos(a) - 0.025 - 0.009 * j, z))


def skw(t, a):
    return mix("Root", "Apron", ease(cos(a) * 1.1) * ease(1.4 - 1.4 * t))


for j in range(4):
    angle = [pi, pi, pi, 1.034][j]

    def panel_uv(t, a):
        if j == 3:
            return uv(367 + 86 * sin(a), 582 - 251 * t + 26 * sin(a * 3) * (1 - t))
        return uv(268 + 69 * sin(a), [737, 653, 603][j] - 49 * t)

    grid(
        28,
        120 if j < 3 else 56,
        lambda t, v: (
            skirt(t, angle * (v * 2 - 1), j),
            skw(t, angle * (v * 2 - 1)),
            panel_uv(t, angle * (v * 2 - 1)),
        ),
        panel,
    )
    for i in [0, 0.043]:
        tube(
            lambda t: skirt(i, angle * (t * 2 - 1), j),
            0.005 if not i else 0.0024,
            lambda t: skw(i, angle * (t * 2 - 1)),
            [leather, floss, wood, copper][j],
            160,
            5,
        )


# Couched embroidery follows each cloth fold. Roots branch below the belt,
# splitting around seven hanging pear motifs on the apron.
def seam(t, a):
    return skirt(t, a, 3) + 0.004 * (F * cos(a) + X * sin(a))


for j in range(-3, 4):
    base = j * 0.247

    def stem(t):
        return base * (0.46 + 0.54 * t) + 0.033 * sin(11 * t + j)

    end = 0.144 + 0.168 * (j % 2)
    tube(
        lambda t: seam(0.98 - t * (0.98 - end), stem(t)),
        lambda t: 0.0019 + 0.0025 * (1 - t),
        lambda t: skw(0.98 - t * (0.98 - end), stem(t)),
        floss,
        35,
        5,
    )
    for i in range(8):
        u = 0.14 + 0.092 * i
        a = stem(u)
        z = 0.98 - u * (0.98 - end)
        sign = (-1) ** (i + j)
        tube(
            lambda t: seam(z - 0.091 * t, a + sign * (0.106 * t + 0.019 * sin(4 * t))),
            lambda t: 0.0024 - 0.0017 * t,
            skw(z, a),
            thread,
            9,
            4,
        )
    for r in [1, 0.66]:
        tube(
            lambda t: seam(
                end + r * 0.047 * cos(t * tau) - 0.046,
                stem(1) + r * 0.041 * sin(t * tau) * (1 - 0.39 * cos(t * tau)),
            ),
            0.0022,
            skw(end, stem(1)),
            thread,
            26,
            5,
        )


# Split hide belt, tongue, rivet holes and forged D-ring.
def belt(v, t):
    a = v * tau
    return V(
        (0.356 * sin(a), -0.294 * cos(a) - 0.025, 1.162 + 0.083 * t - 0.027 * sin(a))
    )


grid(4, 58, lambda u, v: (belt(v, u), waist, uv(303 + 69 * v, 309 - 16 * u)), panel)
for u in [0, 0.94]:
    tube(lambda v: belt(v, u), 0.005, waist, wood, 58)
    stitch(lambda v: belt(v, u) + 0.003 * F, waist, floss, 92)
ring(belt(0.01, 0.5) + 0.012 * F, 0.058 * X, 0.044 * Z, 0.007, waist, brass)
arc([belt(0.01, 0.5) + 0.023 * F, belt(0.04, 0.5) + 0.013 * F], 0.004, waist, copper)
for i in range(4):
    ring(
        belt(0.061 + i * 0.024, 0.46) + 0.005 * F,
        0.005 * X,
        0.006 * Z,
        0.002,
        waist,
        copper,
        11,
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

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), panel)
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
        [0.143, 0.146, 0.131, 0.102, 0.091, 0.094, 0.082, 0.068, 0.061],
        lambda u, v: uv(199 + 13 * sin(v * tau), 700 + 136 * u),
    )
    for i in range(7):
        tube(lambda t: leg(0.693 + 0.037 * (i + t), t), 0.006, lw(0.79), leather, 26)

    def boot(t, v):
        a = tau * v
        q = 1 - 0.46 * t * t
        return h + V(
            (
                0.088 * sin(a) * q,
                -(0.14 * q * cos(a) + 0.056 - 0.042 * t),
                -0.1106 + 0.164 * t - 0.067 * t * max(0, cos(a)),
            )
        )

    grid(
        12,
        40,
        lambda u, v: (boot(u, v), shoe, uv(211 + 21 * sin(tau * v), 879 - u * 44)),
        panel,
    )
    for i in [0.068, 0.174]:
        tube(lambda v: boot(i, v), 0.007, shoe, wood, 40)
    oval(h - 0.056 * Y - 0.101 * Z, 0.089 * X, 0.141 * Y, 0.0098 * Z, dark, shoe, 26, 8)
    textile(h - 0.013 * Y, 0.07 * X, 0.083 * Y, 0.069 * Z, shoe, (206, 838))
    for i in range(4):
        arc(
            [
                h
                + V(
                    (
                        0.053 * k,
                        -0.098 + 0.024 * i,
                        0.027 - 0.013 * i + 0.023 * (1 - k * k),
                    )
                )
                for k in [-1, 0, 1]
            ],
            0.004,
            shoe,
            straw,
            8,
        )
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.129, 0.161, 0.144, 0.146, 0.139, 0.142, 0.089, 0.076, 0.059],
        lambda u, v: uv(
            165 + 23 * sin(tau * v),
            (
                187 + 114 * u
                if u < 0.43
                else (265 + 48 * (u - 0.43) if u < 0.728 else 295 + 94 * (u - 0.728))
            ),
        ),
    )
    textile(a, 0.148 * X, 0.146 * Y, 0.143 * Z, group(upper), (183, 213))
    for i in [0.128, 0.234, 0.402, 0.495, 0.611, 0.663, 0.705]:
        tube(
            lambda t: sleeve(i + 0.014 * sin(7 * t * tau), t),
            0.009 if i < 0.49 else 0.017,
            sw(i),
            panel,
            49,
            8,
            sampled(161, 224 if i < 0.49 else 267, 17, 14),
        )
    for i in [0.237, 0.405]:
        tube(
            lambda t: sleeve(i + 0.014 * sin(7 * t * tau), t) + 0.004 * F,
            0.004,
            sw(i),
            floss,
            52,
            5,
        )
    # Sunburnt forearm and rolled shirt lining.
    d = (h - k).normalized()
    tube(
        lambda u: k.lerp(h, 0.608 + 0.409 * u),
        lambda u: 0.083 - 0.029 * u,
        group(lower),
        panel,
        12,
        24,
        sampled(139, 294, 16, 33),
    )
    w = group(f"Hand.{s}")
    center = h + F * 0.077
    textile(center, 0.077 * X, 0.089 * Y, 0.055 * Z, w, (144, 310))
    for i in range(4):
        j = i - 1.5
        if s < 0:
            finger = [
                center + V((j * 0.027, -0.021, 0.025)),
                center + V((j * 0.031, -0.088, 0.022)),
                center + V((j * 0.029, -0.098, -0.024)),
                center + V((j * 0.027, -0.064, -0.058)),
            ]
        else:
            finger = [
                center + V((0.031, -0.018 + j * 0.02, -0.012)),
                center + V((0.034 - 0.024 * i, -0.077, 0.024)),
                center + V((-0.021 - 0.019 * i, -0.078, 0.073 + i * 0.008)),
            ]
        arc(
            finger,
            lambda u: 0.017 - 0.004 * u + 0.001 * cos(11 * u),
            w,
            panel,
            13,
            9,
            sampled(127, 317, 11, 17),
        )
        oval(finger[-1], 0.012 * X, 0.014 * Y, 0.013 * Z, skin, w, 9, 7)
        oval(finger[-1] + 0.009 * F, 0.008 * X, 0.0038 * Y, 0.009 * Z, linen, w, 9, 5)
    thumb = [
        center + V((-0.051 * s, 0.034, 0.013)),
        center + V((-0.069 * s, -0.008, 0.056 if s > 0 else -0.009)),
        center + V((-0.052 * s, -0.038, 0.101 if s > 0 else -0.044)),
    ]
    arc(thumb, lambda t: 0.026 - 0.01 * t, w, panel, 12, 9, sampled(132, 306, 21, 24))
    bead(thumb[-1], 0.015, w, skin)


# Pears have a raised calyx and a slightly tilted neck. The specimen in
# the lifted hand carries lenticels and a veined leaf on a live stem.
def pear(p, r, w, detailed=False):
    def shape(u, t):
        a = tau * t
        x = (0.71 + 0.291 * cos(pi * u)) * sin(u * pi) ** 0.61
        return p + r * V((0.138 * u * u + x * sin(a), -x * cos(a), 2.17 * (u - 0.5)))

    grid(
        22 if detailed else 11,
        28 if detailed else 14,
        lambda u, v: (shape(u, v), w, uv(426 + 14 * sin(tau * v), 177 - 39 * u)),
        panel,
    )
    tube(
        lambda u: shape(1, 0) + r * (0.26 * X * u + 0.438 * u * Z - 0.21 * u * u * Z),
        0.006,
        w,
        wood,
        9,
    )
    if not detailed:
        return
    for j in range(98):
        t = rand(0.178, 0.899)
        bead(
            shape(t, rand(0, 1)),
            rand(0.00061, 0.0018),
            w,
            rng.choice([pearl, straw, amber]),
        )
    l = group("Leaf")

    def vein(t, v):
        return shape(1, 0) + r * V(
            (
                0.377 + 1.32 * t,
                v * 0.14 * sin(pi * t),
                0.266 + 0.31 * sin(t * pi) - 0.601 * t + v * 0.344 * sin(pi * t),
            )
        )

    grid(
        18,
        8,
        lambda t, v: (vein(t, v * 2 - 1), l, uv(464 + 14 * t, 117 + 14 * v)),
        panel,
    )
    tube(lambda t: vein(t, 0) + 0.001 * F, 0.0021, l, copper, 18, 5)
    for j in range(5):
        for s in sides:
            tube(
                lambda t: vein(0.115 + j * 0.14 + 0.169 * t, t * s) + 0.002 * F,
                0.0009,
                l,
                floss,
                6,
                4,
            )


pear(arms[1][2] + 0.091 * F + 0.123 * Z, 0.087, group("Pear"), True)
# Hollow translucent amber horn mounted in a split ash socket.
sp = group("Spade")
grip = arms[-1][2] + 0.13 * F - 0.017 * Z


def shaft(t):
    return grip + V((0.022 * sin(t * 4), 0.05 * t, -0.897 * t))


tube(
    shaft,
    lambda t: 0.029 + 0.007 * cos(t * tau),
    sp,
    panel,
    33,
    17,
    sampled(99, 486, 16, 142),
)
oval(grip - 0.021 * Z, 0.059 * X, 0.041 * Y, 0.051 * Z, wood, sp, 24, 16)
for u in [0.13, 0.151, 0.17, 0.72, 0.747, 0.943]:
    tube(
        lambda v: shaft(u + 0.024 * v) + 0.036 * (X * cos(tau * v) + Y * sin(tau * v)),
        0.006,
        sp,
        straw if u < 0.2 else copper,
        31,
    )


def shell(t, v):
    x = 2 * v - 1
    width = 0.104 * (1 - 0.92 * t * t)
    return shaft(1) + V(
        (
            x * width,
            0.046 * (1 - x * x) - 0.054 * t * t,
            -0.308 * t + 0.019 * (1 - t) ** 4 * (1 - abs(x)) + 0.029 * x * x * (1 - t),
        )
    )


grid(
    29,
    24,
    lambda t, v: (shell(t, v), sp, uv(104 + (v - 0.5) * 46, 723 + 113 * t)),
    panel,
)
for v in [0, 0.5, 1]:
    tube(
        lambda t: shell(t, v),
        lambda t: 0.008 * (1 - 0.654 * t),
        sp,
        iron if v == 0.5 else copper,
        28,
    )
tube(lambda t: shell(0, t), 0.007, sp, brass, 24)
tube(lambda t: shaft(0.863 + 0.178 * t), lambda t: 0.037 + 0.012 * t, sp, iron, 14, 19)

# Willow stakes weave in front and behind alternate rings.
for s in sides:
    w = group(f"Hamper.{s}")
    p = V((s * 0.433, -0.109, 0.751))

    def willow(t, v, d=0):
        a = tau * v
        return p + V(
            (
                (0.116 + 0.034 * t + d) * cos(a),
                (0.128 + 0.041 * t + d) * sin(a),
                0.239 * t,
            )
        )

    grid(
        12,
        28,
        lambda t, v: (willow(t, v, -0.008), w, uv(171 + 21 * v, 521 - 61 * t)),
        panel,
    )
    for i in range(18):
        tube(
            lambda t: willow(t, i / 18, 0.004 * cos(12 * pi * t)),
            0.0051,
            w,
            straw,
            36,
            5,
        )
    for i in range(14):
        tube(
            lambda v: willow(i / 13, v, 0.0045 * cos(18 * pi * v + i * pi)),
            0.0062,
            w,
            rng.choice([leather, wood, straw]),
            48,
            5,
        )
    for i in [0, 1]:
        tube(lambda v: willow(i, v), 0.012, w, panel, 34, 7, sampled(165, 467, 17, 29))
    for j in [-1, 1]:
        arc(
            [
                willow(0.617, 0.25 * j),
                willow(1, 0.25 * j),
                V((s * 0.326, j * 0.116, 1.172)),
                V((s * 0.287, j * 0.064, 1.198)),
            ],
            0.016,
            w,
            leather,
            18,
            8,
        )
        ring(willow(0.748, 0.25 * j), 0.03 * X, 0.034 * Z, 0.005, w, brass, 17, 5)
    for j in [-1, 1]:
        pear(p + 0.064 * j * Y + Z * (0.231 - 0.012 * j) + X * (0.012 * j), 0.066, w)


mesh.finish("Last orchard under earth")
counts = dict(Idle=112, Move=44, Attack=74, Hit=24, Victory=90, Yield=78)


def pose(name, t, p, key, beat):
    f = round(counts[name] * t)

    def cue(a, b, c, d):
        return beat("Attack", a / 74, b / 74, c / 74, d / 74)

    step = float(name == "Move")
    gasp = cue(0, 16, 17, 32)
    lift = cue(15, 34, 41, 62)
    turn = cue(24, 39, 41, 53)
    sink = cue(43, 57, 58, 74)
    hit = beat("Hit", 0, 0.263, 0.28, 0.73)
    echo = beat("Hit", 0.24, 0.68, 0.683, 1)
    trophy = beat("Victory", 0, 0.319, 0.582, 0.944)
    bow = beat("Victory", 0.413, 0.743, 0.748, 1)
    tired = beat("Yield", 0.043, 0.893)
    breath = sin(p)
    offset = V(
        (
            0.012 * breath
            + 0.047 * step * sin(p)
            - 0.042 * gasp
            + 0.037 * turn
            - 0.073 * hit
            + 0.113 * tired,
            -0.015 * breath + 0.042 * gasp - 0.074 * turn + 0.062 * hit - 0.024 * echo,
            -0.012
            - 0.009 * breath
            - 0.025 * gasp
            - 0.014 * turn
            - 0.043 * step
            - 0.023 * step * cos(2 * p)
            - 0.042 * hit
            - 0.054 * echo
            - 0.018 * bow
            - 0.175 * tired,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + step * 0.174 * cos(phase) * F + 0.091 * swing**2 * Z
        top, bottom, slide = solve(a, k, h, a + offset, to, F + 0.19 * s * X)
        clearance = max(clearance, ((top @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", top, slide)
        key(f"Shin.{s}", top.inverted() @ bottom)
        key(f"Foot.{s}", bottom.inverted())
    key("Apron", Q(X, -max(0, (clearance - 0.11) * 2.06)))
    chest_turn = (
        Q(
            Z,
            0.059 * breath
            + 0.156 * step * sin(p)
            + -0.19 * gasp
            + 0.155 * turn
            + 0.154 * sink
            - 0.334 * hit
            + 0.115 * echo
            + 0.212 * trophy,
        )
        @ Q(
            X,
            0.029 * breath
            + 0.119 * step
            - 0.131 * gasp
            + 0.138 * turn
            - 0.225 * hit
            + 0.119 * echo
            - 0.096 * trophy
            + 0.272 * bow
            + 0.31 * tired,
        )
        @ Q(F, 0.067 * gasp + 0.089 * hit - 0.262 * tired)
    )
    key("Chest", chest_turn)
    key(
        "Head",
        Q(
            Z,
            0.21
            - 0.114 * breath
            - 0.147 * gasp
            + 0.11 * turn
            + 0.193 * hit
            - 0.374 * trophy,
        )
        @ Q(
            X,
            0.063
            + 0.047 * sin(2 * p)
            + 0.232 * gasp
            - 0.169 * turn
            + 0.163 * sink
            - 0.189 * hit
            + 0.175 * echo
            - 0.191 * trophy
            + 0.161 * bow
            + 0.175 * tired,
        ),
    )
    draw = cue(3, 22, 24, 37)
    strike = cue(24, 38, 38.5, 55)
    trail = cue(39, 51, 53, 68)
    for s, (a, k, h) in arms.items():
        start = chest + chest_turn @ (a - chest)
        if s < 0:
            move = V(
                (
                    -0.094 * draw + 0.183 * strike + 0.108 * trail - 0.051 * hit,
                    0.051 * draw
                    - 0.284 * strike
                    - 0.054 * trail
                    + 0.049 * hit
                    + 0.061 * step * cos(p),
                    0.013 * breath
                    + 0.213 * draw
                    - 0.058 * strike
                    + 0.082 * trail
                    + 0.211 * step
                    + 0.191 * hit
                    + 0.278 * tired
                    + 0.061 * echo
                    + 0.042 * bow,
                )
            )
            rotation = Q(
                X,
                -0.041
                - 0.067 * breath
                - 0.346 * draw
                - 1.319 * strike
                - 0.154 * trail
                - 0.56 * trophy
                - 0.333 * step
                - 0.216 * hit,
            ) @ Q(Y, -0.067 * strike)
        else:
            move = V(
                (
                    0.089 * draw + 0.121 * strike + 0.04 * hit - 0.045 * trophy,
                    -0.029 * breath
                    + 0.107 * strike
                    - 0.074 * trophy
                    - 0.106 * bow
                    + 0.043 * step * cos(p),
                    0.017 * breath
                    + 0.017 * draw
                    - 0.093 * strike
                    + 0.19 * trophy
                    - 0.144 * bow
                    - 0.193 * tired
                    - 0.112 * hit,
                )
            )
            rotation = Q(
                X, 0.086 * breath + 0.097 * draw - 0.14 * trophy + 0.18 * hit
            ) @ Q(Y, 0.105 * strike)
        target = h + move
        delta = target - start
        target -= delta.normalized() * max(
            0, delta.length - (a - k).length - (h - k).length + 0.005
        )
        top, bottom, slide = solve(a, k, h, start, target, X * s * 0.76 + Y * 0.24 - Z)
        key(f"Arm.{s}", chest_turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", rotation, target - h)
        key(
            f"Braid.{s}",
            Q(
                Y,
                0.045 * breath
                + s * 0.061 * hit
                - 0.088 * draw
                + 0.144 * trail
                + 0.071 * step * sin(p),
            )
            @ Q(X, -0.062 * step - 0.057 * strike - 0.069 * tired),
        )
        key(
            f"Hamper.{s}",
            Q(
                X,
                0.038 * sin(p + s)
                + 0.105 * step * cos(p) * s
                + 0.114 * trail
                - 0.137 * draw
                + 0.09 * hit,
            ),
        )
    key(
        "Leaf",
        Q(
            Y,
            0.119 * sin(p * 2)
            + 0.284 * hit
            - 0.18 * strike
            + 0.146 * step * cos(2 * p),
        ),
    )


bake(rig, tuple(counts.values()), pose)
