"""Hester Morrel • President of the tasting bench. Blender 4.3 -- model.glb."""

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
    "Hester Morrel", bpy.data.armatures.new("The Choir Beneath the Roots")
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
rng = random.Random(71888)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.039, 1.915))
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
    shoulder = V((s * 0.311, 0, 1.617))
    elbow = V((s * 0.449, -0.039, 1.283))
    wrist = V((s * 0.384, -0.197 + 0.048 * s, 1.005 - 0.019 * s))
    wrist = V((-0.573, -0.283, 1.466)) if s < 0 else V((0.539, -0.281, 1.543))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(
        f"Apron.{s}", chest + 0.132 * s * X, chest + 0.172 * s * X - 0.553 * Z, "Root"
    )
    joint(f"Thumb.{s}", arms[s][2], arms[s][2] - 0.059 * Z, f"Hand.{s}")
    joint(f"Petal.{s}", arms[s][1], arms[s][1] - 0.349 * Z, f"Arm.{s}")
    joint(
        f"Rootlet.{s}",
        head + 0.202 * s * X + 0.139 * Z,
        head + 0.374 * s * X - 0.312 * Z,
        "Head",
    )
grip = arms[-1][2] - 0.026 * Z + 0.043 * F
pome = arms[1][2] + 0.134 * Z + 0.067 * F
joint("Saw", grip, grip + 0.224 * Z, "Hand.-1")
joint("Fruit", pome, pome + 0.083 * Z, "Hand.1")
joint("Sap", pome - 0.079 * Z + 0.037 * F, pome - 0.269 * Z + 0.092 * F, "Fruit")
for i in range(4):
    p = V((-0.169 + 0.053 * i, -0.341, 1.153))
    joint(f"Taster.{i}", p, p - 0.217 * Z, "Root")
joint("Key", V((0.081, -0.351, 1.156)), V((0.081, -0.351, 0.919)), "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Garnet brocade",
    Path(__file__).resolve().parents[3] / "site/factions/root_choir/hester_morrel.png",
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
eye = finish("Honey", (0.041, 0.024, 0.019), 0.13, 0.33)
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


skin = finish("Autumn blush", (0.267, 0.157, 0.102))
blush = finish("Warm ochre", (0.149, 0.076, 0.055))
fold = finish("Folds", (0.039, 0.009, 0.007))
hair = finish("Sloe curls", (0.356, 0.283, 0.213))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.353, 0.217, 0.106), 0.18, 0.5)
sclera = finish("Ivory", (0.213, 0.192, 0.155))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000583


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-301, 1, -89, 0.1),
    (-270, 102, -81, 123),
    (-242, 139, -76, 139),
    (-207, 169, -67, 149),
    (-173, 181, -39, 175),
    (-121, 192, -18, 195),
    (-79, 197, -3, 213),
    (-41, 181, 4, 218),
    (0, 180, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 138, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the taster’s high cheeks and double chin.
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
    f = -32 * g(x - 113, z + 62, 56, 42) + -9 * g(x - 132, z + 129, 39, 46)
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
    f -= 19 * g(x, z + 258, 91, 23) - 11 * g(x, z + 232, 88, 9)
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


# Fit a separate complexion atlas to Hester. Fine pores and liver spots wrap
# around the face, with a narrow warm ridge along the bridge and hooded orbit.
import numpy as np

W, D = 640, 420
a = np.arange(W)[None, :] * tau / W
a -= 0.68 * np.sin(a)
z = np.arange(D)[:, None] * 584 / D - 301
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
pix[:, :, :3] = tone[:, :, None] * [0.636, 0.482, 0.396]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Orchard dew", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Hester • weathered cheeks", width=W, height=D)
im.pixels.foreach_set(pix.ravel())
im.pack()
tex = tree.nodes.new("ShaderNodeTexImage")
tex.image = im
tree.links.new(tex.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])


def skull(u, v):
    z = u * 584 - 301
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
            -8 + 11 * u + sin(pi * u) * (-9.9 + 23.1 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.501 - s * 0.005, 0.468)
    for r, d, m in [(0.0091, 0.00191, eye), (0.0051, 0.0038, sable)]:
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
            lambda u: aperture(u, k) + 0.0008 * F, 0.0015 if k else 0.0007, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 22 + 29 * sin(i * pi / 23) + s * 5 + 0.568 * i + rand(-3, 3)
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
    x = 139 * (u - 0.5)
    z = (
        -168
        - 13 * abs(2 * u - 1) ** 2
        + ((8 if k else -6) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((25 if k else -31) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (10.2 + 5.3 * sin(pi * v) - 11.2 * v**3))


# Feather the vermilion into the surrounding skin at the outer lip edge.
lip = finish("Rose earth", (0.158, 0.047, 0.027), rough=0.83)
lip.use_nodes = True
t = lip.node_tree
liptex = t.nodes.new("ShaderNodeTexImage")
gradient = bpy.data.images.new("Vermilion border", width=96, height=48)
U = np.linspace(0, 1, 96)[None, :]
Vlip = np.linspace(0, 1, 48)[:, None]
grad = (np.sin(U * pi) ** 0.12 * (1 - Vlip**6.8))[:, :, None]
rgba = np.ones((48, 96, 4), np.float32)
rgba[:, :, :3] = np.array([0.542, 0.423, 0.359]) + grad * np.array(
    [-0.551, -0.472, -0.379]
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
tar = finish("Coal lips", (0.009, 0.006, 0.008), rough=0.273)
ivory = finish("Nut flesh", (0.684, 0.411, 0.152), rough=0.469)
rootwood = finish("Apple bark", (0.127, 0.054, 0.019), rough=0.841)
sapwood = finish("Heartwood", (0.381, 0.219, 0.116), rough=0.674)
leaf = finish("Old velvet", (0.016, 0.023, 0.004), rough=0.941)
garnet = finish("Confession", (0.261, 0.006, 0.003), rough=0.181)
new = finish("New shoots", (0.113, 0.079, 0.013))
verm = finish("Claret", (0.146, 0.006, 0.004))
silver = finish("Fret silver", (0.484, 0.467, 0.434), 0.819, 0.217)
ash = finish("Chalk waves", (0.569, 0.456, 0.367))
bead(facepos(-118, -93, 2), 0.0038, H, tar)


def apple(p, r, w):
    for i in range(5):
        q = Q(Z, tau * i / 5) @ X
        oval(
            p + 0.289 * r * q,
            0.701 * r * X,
            0.701 * r * F,
            0.913 * r * Z,
            garnet,
            w,
            13,
            9,
        )
    arc([p + 0.637 * r * Z, p + r * Z + 0.471 * r * X], 0.003, w, wood, 6)
    oval(p + 0.936 * r * Z, 0.691 * r * X, 0.271 * r * F, 0.071 * r * Z, new, w, 11, 7)


oval(head + 0.046 * Y + 0.107 * Z, 0.164 * X, 0.138 * Y, 0.119 * Z, hair, H, 21, 16)
for s in sides:
    p = head + 0.11 * s * X - 0.071 * Z
    ring(p, 0.011 * X, 0.022 * Z, 0.003, H, brass, 14)
    bead(p - 0.027 * Z, 0.0093, H, garnet)
    for i in range(37):
        v = i / 36
        p = (
            head
            + 0.123 * s * sin(v * 1.361) * X
            + (0.142 - 0.064 * v) * F
            + (0.126 - 0.083 * v * v) * Z
        )
        q = head + (0.084 + 0.087 * v) * s * X + 0.091 * F + (0.183 - 0.147 * v) * Z
        c = head + 0.194 * s * X + 0.033 * Y + (0.159 - 0.141 * v) * Z

        def wave(t):
            return (
                path(
                    [
                        p,
                        p + 0.043 * s * X + 0.035 * Z,
                        q,
                        c,
                        head + 0.169 * Y + 0.108 * Z,
                    ],
                    t,
                )
                + 0.012 * cos(21 * t + i * 0.577) * Z
                + 0.014 * sin(27 * t + i * 0.581) * X
            )

        tube(wave, 0.017, H, hair if i % 3 else ash, 23, 6)
        tube(lambda t: wave(t) + 0.016 * F, 0.0022, H, ash, 24, 4)
    for i in range(8):
        p = head + V((0.067 * i * s * 0.41, -0.106 + 0.021 * i, 0.192))
        q = head + V((0.086 * s + 0.034 * s * i, 0.011, 0.411 + 0.031 * sin(i * 6)))

        def rootstrand(t):
            return p.lerp(q, t) + V(
                (
                    0.039 * sin(i + t * 11),
                    0.026 * sin(t * 9 + i),
                    0.036 * cos(9 * t + i),
                )
            )

        tube(
            rootstrand,
            lambda t: 0.018 * (1.064 - t),
            H,
            rootwood if i % 3 else sapwood,
            28,
            7,
        )
        for j in range(4):
            c = rootstrand(0.339 + 0.178 * j)
            d = V((s * rand(0.037, 0.086), rand(-0.062, 0.031), rand(0.031, 0.081)))
            arc(
                [c, c + 0.037 * X * s, c + d], lambda t: 0.0057 * (1 - t), H, sapwood, 9
            )
            oval(c + d, 0.024 * X, 0.009 * Y, 0.014 * Z, new, H, 8, 6)
        if i >= 5:
            apple(rootstrand(0.636), 0.042, H)
    for i in range(6):
        w = group(f"Rootlet.{s}")
        p = head + 0.217 * s * X + 0.132 * Z + 0.076 * F
        q = head + 0.374 * s * X + 0.237 * F - rand(0.237, 0.471) * Z

        def rootlet(t):
            return p.lerp(q, t) + V(
                (
                    0.034 * sin(11 * t + i),
                    0.039 * cos(13 * t + 2 * i),
                    0.018 * sin(14 * t + 2 * i),
                )
            )

        tube(rootlet, lambda t: 0.009 * (1 - t), w, sapwood, 21, 5)
        for j in range(4):
            c = rootlet(0.113 + 0.221 * j)
            arc(
                [c, c + 0.041 * s * X, c + 0.047 * s * X - 0.079 * Z],
                lambda t: 0.0037 * (1 - t),
                w,
                linen,
                8,
                4,
            )
# Crown twists gather low behind the nape and knot around the orchard pin.
bun = head + 0.174 * Y + 0.048 * Z
for i in range(11):
    a = tau * i / 11
    p = Q(Y, a) @ X
    d = Q(Y, a) @ Z

    def plait(t):
        return (
            bun
            + 0.142 * p * cos(pi * t)
            + (0.109 * sin(pi * t) - 0.023) * Y
            + 0.017 * (cos(29 * t) * p + sin(29 * t) * d)
        )

    tube(plait, 0.031, H, hair if i % 3 else ash, 39, 7)
    tube(lambda t: plait(t) + 0.029 * Y, 0.005, H, ash, 43, 5)
    arc(
        [bun + 0.147 * p, bun + 0.206 * p - 0.104 * Y, bun + 0.129 * p - 0.19 * Y],
        0.019,
        H,
        hair,
        11,
    )
p = bun + 0.142 * Y
ring(p, 0.042 * X, 0.041 * Z, 0.006, H, brass)
for i in range(5):
    q = Q(Y, tau * i / 5)
    oval(
        p + q @ (0.019 * Z), q @ (0.011 * X), 0.009 * Y, q @ (0.022 * Z), brass, H, 9, 5
    )
bead(p + 0.007 * Y, 0.014, H, garnet)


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
            (x * 1.237 + fold) * sin(a),
            -(y * 1.312 + fold) * cos(a) - 0.017 - 0.018 * u,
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
        uv(522 + 81 * sin(tau * v), 516 - 129 * u),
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


def ball(t, v, d=0):
    a = tau * v
    r = (
        0.288
        + 0.398 * t
        + 0.021 * sin(21 * a + 4 * t)
        + 0.012 * cos(31 * a + t * 4)
        + d
    )
    return V(
        (
            r * sin(a),
            -(r - 0.033) * cos(a) + 0.037 * t,
            1.257 - 0.963 * t + 0.027 * sin(13 * a) * t,
        )
    )


def bw(t, v):
    return mix(
        "Root",
        f"Apron.{1 if v%1<.5 else -1}",
        ease(t / 0.431) * ease(abs(sin(tau * v)) * 3.3),
    )


grid(
    36,
    107,
    lambda t, v: (ball(t, v), bw(t, v), uv(247 + 41 * sin(tau * v * 6), 863 + 464 * t)),
    panel,
)


def stem(t, v):
    return ball(t, (v - 0.5) * 0.121, 0.022)


grid(
    42,
    32,
    lambda t, v: (
        stem(t, v),
        bw(t, (v - 0.5) * 0.121),
        uv(497 + (v - 0.5) * (68 + t * 211), 558 + 841 * t),
    ),
    panel,
)
for j in range(3):
    t = 0.204 + 0.312 * j
    for s in sides:
        for k in range(3):
            v = 0.5 + s * (0.173 + 0.101 * k)
            p = stem(t + 0.043 * k, v) + 0.006 * F
            arc(
                [stem(t + 0.126, 0.5), stem(t + 0.141, v), p],
                0.0038,
                bw(t, 0.021 * s),
                brass,
                13,
            )
            bead(p, 0.011, bw(t, 0.021 * s), brass)
for j in [0, 1]:
    tube(lambda t: stem(t, j), 0.009, lambda t: bw(t, (j - 0.5) * 0.121), brass, 44)
for j in [0.921, 0.952, 1]:
    tube(lambda v: ball(j, v), 0.008, lambda v: bw(j, v), brass, 121, 6)
for j in range(11):
    a = tau * j / 11
    c = jerkin(0.771, a, 0.018)
    d = F * cos(a) + X * sin(a)
    u = d.cross(Z)

    def blade(t, v):
        return (
            c
            + 0.114 * t * d
            + (0.127 + 0.061 * abs(sin(a))) * t * Z
            + 0.089 * (v * 2 - 1) * sin(t * pi) * u
            + 0.033 * sin(pi * v) * d
        )

    grid(17, 9, lambda t, v: (blade(t, v), torso, (t, v)), tar)
    tube(lambda t: blade(t, 0.5), 0.003, torso, brass, 17, 5)
for i in range(6):
    tube(
        lambda t: jerkin(0.294 + 0.026 * i + 0.024 * cos(2 * tau * t), tau * t, 0.064),
        0.023,
        waist,
        brass if i % 2 else copper,
        67,
    )
for i in range(4):
    w = group(f"Taster.{i}")
    p = V((-0.169 + 0.053 * i, -0.341, 1.153))
    q = p - (0.182 + 0.047 * cos(i * 3)) * Z - 0.084 * Y
    arc([jerkin(0.296, -0.461 + 0.156 * i, 0.059), p], 0.005, waist, brass)
    arc([p, q], 0.005, w, brass)
    oval(q, 0.021 * X, 0.008 * Y, 0.037 * Z, silver, w)
w = group("Key")
p = V((0.081, -0.351, 1.156))
arc([jerkin(0.319, 0.239, 0.031), p], 0.006, waist, brass)
for i in range(3):
    ring(
        p - 0.063 * Z + 0.024 * (Q(Y, tau * i / 3) @ Z),
        0.02 * X,
        0.02 * Z,
        0.005,
        w,
        brass,
    )
arc([p, p - 0.241 * Z - 0.061 * Y], 0.008, w, brass)
for i in range(3):
    c = p - (0.181 + 0.021 * i) * Z - 0.058 * Y
    arc([c, c + 0.031 * X], 0.005, w, brass)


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
            263 + 42 * sin(tau * v),
            447 + 178 * u,
        ),
    )
    textile(a, 0.11 * X, 0.119 * Y, 0.112 * Z, group(upper), (364, 277))
    oval(a, 0.151 * X, 0.169 * F, 0.137 * Z, verm, group(upper), 25, 17)
    w = group(f"Petal.{s}")

    def petal(t, v):
        r = 0.181 + 0.044 * sin(t * pi) + 0.021 * cos(tau * v * 13)
        return k + V(
            (
                r * sin(tau * v),
                r * cos(tau * v),
                -0.497 * t + 0.063 * cos(7 * v * tau) * t,
            )
        )

    grid(
        23,
        53,
        lambda t, v: (petal(t, v), w, uv(223 + 47 * sin(v * tau * 4), 483 + 286 * t)),
        panel,
    )
    for j in [0.021, 0.091, 0.846, 0.921]:
        tube(lambda v: petal(j, v), 0.008, w, brass, 59)
    c = h + 0.041 * F
    w = group(f"Hand.{s}")
    oval(h, 0.048 * X, 0.047 * F, 0.052 * Z, skin, w)
    for j in range(4):
        if s < 0:
            p = grip + (0.037 - 0.026 * j) * Z
            seq = [
                p - 0.04 * X - 0.019 * F,
                p - 0.037 * X + 0.021 * F,
                p - 0.013 * X + 0.041 * F,
                p + 0.021 * X + 0.039 * F,
                p + 0.033 * X + 0.02 * F,
            ]
        else:
            p = pome + (0.033 * j - 0.043) * Y + 0.073 * X
            seq = [
                h,
                h + 0.049 * Z + 0.053 * X,
                p - 0.053 * Z,
                p + 0.01 * X,
                p + 0.012 * Z,
            ]
        arc(seq, lambda t: 0.014 - 0.006 * t, w, skin, 14, 7)
        oval(seq[-1] + 0.006 * F, 0.006 * X, 0.007 * F, 0.009 * Z, tar, w)
    pts = (
        [
            h,
            h + 0.038 * X + 0.027 * Z,
            grip + 0.029 * X + 0.054 * Z,
            grip + 0.053 * Z + 0.019 * F,
        ]
        if s < 0
        else [
            h,
            h - 0.033 * X + 0.034 * Z,
            pome - 0.087 * X,
            pome - 0.076 * X + 0.032 * Z,
        ]
    )
    arc(pts, lambda t: 0.019 - 0.007 * t, group(f"Thumb.{s}"), skin)
    ring(h, 0.047 * X, 0.049 * Y, 0.006, w, brass)
# An arched hand saw with an open interior, tiny silver teeth and winding nut.
w = group("Saw")
arc(
    [grip - 0.099 * Z, grip + 0.118 * Z],
    lambda t: 0.018 + 0.005 * cos(11 * t),
    w,
    amber,
    17,
    9,
)
for j in [-1, 1]:
    ring(grip + 0.081 * j * Z, 0.026 * X, 0.026 * Y, 0.004, w, brass)
p = grip + 0.098 * Z
arc(
    [
        p,
        p + 0.101 * Z,
        p + 0.136 * Z + 0.027 * X,
        p + 0.144 * Z + 0.149 * X,
        p + 0.111 * Z + 0.183 * X,
        p + 0.181 * X,
    ],
    0.006,
    w,
    silver,
    29,
    8,
)
arc([p, p + 0.181 * X], 0.004, w, silver, 13)
for i in range(23):
    q = p + 0.008 * i * X
    arc([q, q - 0.011 * Z + 0.003 * X], lambda t: 0.0042 * (1 - t), w, silver, 4, 5)
for i in [0, 0.181]:
    bead(p + i * X, 0.011, w, brass)
# Five chambers on the cut through the fruit's equator.
w = group("Fruit")
normal = (F + 0.871 * Z).normalized()
side = (Z - 0.871 * F).normalized()


def pulp(t, v):
    a = tau * v
    b = 1.57 * t
    return pome + 0.096 * (cos(b) * (cos(a) * X + sin(a) * side) - sin(b) * normal)


grid(21, 41, lambda t, v: (pulp(t, v), w, (t, v)), garnet)
oval(pome, 0.091 * X, 0.091 * side, 0.003 * normal, ivory, w, 37, 8)
for j in range(5):
    q = Q(normal, tau * j / 5) @ side
    oval(
        pome + 0.027 * q + 0.003 * normal,
        0.014 * q,
        0.007 * q.cross(normal),
        0.004 * normal,
        tar,
        w,
        9,
        7,
    )
w = group("Sap")
for j in range(2):
    p = pome - 0.056 * Z + 0.026 * X * j + 0.041 * F
    q = p - (0.118 + 0.093 * j) * Z + 0.036 * F
    arc([p, p + 0.046 * F - 0.039 * Z, q], 0.003, w, tear, 16)
    bead(q, 0.006, w, tear)

mesh.finish("Both sides of a confession")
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
        0.012
        + 0.039 * breath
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
        @ Q(X, -0.083 + 0.031 * cos(p) - 0.047 * inhale - 0.183 * trace + 0.359 * bow),
    )
    key(
        "Sap",
        Q(
            X,
            0.101
            + 0.113 * breath
            - 0.361 * step * cos(p)
            + 0.349 * inhale
            - 0.29 * vent
            + 0.387 * hit
            - 0.781 * trace
            - 0.197 * kneel,
        ),
    )
    key(
        "Saw",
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
        "Fruit",
        Q(
            Y,
            0.056 * breath
            + 0.044 * step
            - 0.192 * inhale
            + 0.134 * vent
            + 0.251 * hit
            - 0.406 * trace,
        ),
    )
    key(
        "Key",
        Q(
            X,
            0.067 * sin(p - 0.413)
            - 0.147 * step * cos(p - 0.36)
            - 0.237 * inhale
            + 0.309 * vent
            + 0.196 * hit
            - 0.197 * trace,
        ),
    )
    for j in range(4):
        key(
            f"Taster.{j}",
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
            f"Rootlet.{s}",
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
            f"Petal.{s}",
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
                - 0.146 * step * max(0, cos(p) * s)
                - 0.111 * vent
                - 0.068 * hit
                - 0.071 * trace
                - 0.071 * kneel,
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
                - 0.792 * inhale
                + 1.41 * vent
                - 0.342 * hit
                + 0.118 * trace
                - 0.047 * kneel,
            )
            target = h + V(
                (
                    -0.028 * breath
                    - 0.043 * step
                    - 0.167 * inhale
                    + 0.481 * vent
                    - 0.063 * hit
                    - 0.071 * trace,
                    -0.024 * breath
                    - 0.183 * step * cos(p)
                    + 0.069 * inhale
                    - 0.716 * vent
                    + 0.129 * hit
                    - 0.099 * trace
                    - 0.174 * bow,
                    0.042
                    + 0.024 * cos(p)
                    + 0.119 * step
                    + 0.279 * inhale
                    - 0.132 * vent
                    + 0.097 * hit
                    + 0.076 * trace
                    + 0.029 * kneel,
                )
            )
        else:
            hand = Q(
                Y,
                0.071
                + 0.026 * breath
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
                    + 0.176 * vent
                    + 0.128 * hit
                    + 0.197 * trace,
                    -0.027 * breath
                    + 0.091 * step * cos(p)
                    - 0.229 * inhale
                    + 0.309 * vent
                    + 0.039 * hit
                    - 0.164 * trace
                    - 0.158 * bow,
                    0.031
                    + 0.026 * breath
                    + 0.051 * step
                    + 0.186 * inhale
                    + 0.074 * vent
                    + 0.097 * hit
                    + 0.429 * trace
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
