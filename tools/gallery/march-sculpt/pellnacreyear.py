"""Pell Nacreyear • The Road's Older Child. Blender 4.3 -- model.glb."""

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
    "Pell Nacreyear", bpy.data.armatures.new("League of Remaining Hands")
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
rng = random.Random(36441)
rand = rng.uniform
root = V((0, 0.047, 0.757))
chest = V((0, 0.004, 0.847))
head = V((0, -0.093, 1.341))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    a = V((s * 0.085, 0.013, 0.756))
    k = V((s * 0.091, -0.171 + s * 0.047, 0.414))
    h = V((s * 0.101, 0.014 + s * 0.147, 0.086))
    legs[s] = a, k, h
    joint(f"Thigh.{s}", a, k, "Root")
    joint(f"Shin.{s}", k, h, f"Thigh.{s}")
    joint(f"Foot.{s}", h, h + 0.102 * F, f"Shin.{s}")
    a = V((s * 0.162, -0.026, 1.139))
    k = V((s * 0.261, 0.008 + s * 0.039, 0.907))
    h = V((s * 0.312, -0.163 + s * 0.06, 0.732))
    arms[s] = a, k, h
    joint(f"Arm.{s}", a, k, "Chest")
    joint(f"Forearm.{s}", k, h, f"Arm.{s}")
    joint(f"Hand.{s}", h, h - 0.079 * Z, "Root")
    joint(f"Thumb.{s}", h + 0.034 * F, h + 0.032 * F - 0.061 * Z, f"Hand.{s}")
    for j in range(4):
        v = h + F * (0.022 - 0.014 * j) - (0.052 + 0.005 * j) * Z
        joint(f"Finger.{s}.{j}", v, v - 0.039 * Z, f"Hand.{s}")
    joint(f"Lap.{s}", root + s * 0.115 * X, root + s * 0.115 * X - 0.129 * Z, "Root")
    joint(
        f"Hood.{s}", V((s * 0.089, 0.069, 1.171)), V((s * 0.133, 0.161, 1.061)), "Chest"
    )


def road(t):
    return V((0.187 * sin(t * 2 * tau), -0.456 - 1.677 * t, 0.021))


for j in range(10):
    a = road(j / 9)
    joint(f"Turn.{j}", a, a + 0.127 * Z, "Root")

mesh.sculpt()
panel = mesh.front = paint(
    "Sanctuary hide",
    Path(__file__).resolve().parents[3]
    / "assets/characters/npcs/remaining-hands/pell-nacreyear-road-witness-v1.png",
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
eye = finish("Old rain", (0.057, 0.087, 0.066), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.106, 0.067, 0.038))
leather = finish("Saddle hide", (0.027, 0.019, 0.015))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.155, 0.114, 0.076), 0.74, 0.333)
copper = finish("Wire", (0.066, 0.048, 0.034), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 587, 1 - y / 880)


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


skin = finish("Parchment", (0.298, 0.154, 0.096))
blush = finish("Warm ochre", (0.209, 0.115, 0.079))
fold = finish("Folds", (0.084, 0.027, 0.013))
hair = finish("Ash locks", (0.057, 0.051, 0.044))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Reef thread", (0.29, 0.181, 0.104), 0.18, 0.5)
sclera = finish("Ivory", (0.218, 0.196, 0.175))
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000422


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 55, -132, 74),
    (-242, 111, -98, 112),
    (-207, 143, -67, 149),
    (-173, 151, -39, 175),
    (-121, 170, -18, 195),
    (-79, 179, -3, 213),
    (-41, 179, 4, 218),
    (0, 176, 11, 219),
    (59, 174, 14, 224),
    (114, 173, 19, 221),
    (176, 152, 17, 197),
    (234, 117, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the elder’s long jaw and tired eyes.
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
    f = -18 * g(x - 113, z + 62, 56, 42) + 6 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        21 * g(x, z - 16, 22, 69)
        + 41 * g(x, z + 38, 27, 52)
        + 51 * g(x, z + 85, 35, 34)
    )
    f -= 25 * g(x - 29, z + 96, 16, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7.3 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 6 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 7 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 2.7 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 1 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, raised cheekbones and nasolabial crease.
    f += 4.4 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.18 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 1.011 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    f -= 7 * g(x - 37, z + 80, 31, 21) + 5 * g(x, z + 85, 47, 39)
    f -= 8 * g(x - 119, z + 126, 55, 62) + 9 * g(x - 97, z + 33, 44, 18)
    f += 5 * g(x - 11, z - 37, 4, 36) + 6 * g(x - 78, z + 171, 9, 31)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Pell. Fine pores and liver spots wrap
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


tone = np.random.default_rng(8891).normal(0.907, 0.061, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.394 * dapple(80, 2, 61, 39)
)
tone -= 0.07 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.081
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(156):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.644, 0.501, 0.401]
pix[:, :, 0] += 0.039 * dapple(90, -54, 77, 60)
complexion = finish("Road dust", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Pell • cheeks", width=W, height=D)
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
oval(head - 0.146 * Z - 0.047 * F, 0.059 * X, 0.064 * Y, 0.12 * Z, skin, torso, 26, 17)
for s in sides:

    def aperture(u, v):
        return facepos(
            s * (34 + 90 * u),
            -8 + 11 * u + sin(pi * u) * (-10.5 + 26 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.451 + s * 0.038, 0.504)
    for r, d, m in [(0.0067, 0.00163, eye), (0.0036, 0.00231, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0046 * F + 0.003 * Z - 0.002 * X, 0.00109, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0018 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F,
            0.00092 if k else 0.00059,
            H,
            fold,
            25,
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 31 + 14 * sin(i * pi / 23) + s * 4 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0018 * (1.1 - t),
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
            s * (183 + 37 * r * sin(a) + 13 * r * cos(a)),
            4 - 18 * r + 21 * r * sin(a) + 7 * sin(11 * t),
            -51 + 66 * r * cos(a),
        )

    grid(19, 33, lambda t, v: (pinna(t, v), H, (t, v)), skin)
    tube(lambda v: pinna(0.95, v), 0.0024, H, skin, 43, 6)
    tube(lambda v: pinna(0.6, v * 0.779) + 0.001 * F, 0.0016, H, blush, 23, 5)
    oval(pinna(0.22, 0.572), 0.004 * X, 0.002 * Y, 0.007 * Z, fold, H)


def mouth(u, v, k):
    x = 169 * (u - 0.5)
    z = (
        -168
        - 11 * abs(2 * u - 1) ** 2
        + ((4 if k else -4) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((11 if k else -17) * v + 2.3 * cos(5 * pi * u) * v)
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
rgba[:, :, :3] = np.array([0.581, 0.413, 0.336]) + grad * np.array(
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
# A bald crown, wiry silver flyaways and separate eyelid folds.
silver = finish("Rain in the hair", (0.201, 0.187, 0.159), rough=0.793)
grey = finish("Cloudbreak", (0.103, 0.092, 0.078), rough=0.874)


def wisp(a, t, r=0):
    v = cos(a)
    z = (-127 + 176 * (v + 1) * 0.5) * (1 - t) + t * (160 - 37 * v)
    w, y, d = section(z)
    p = pt(w * sin(a), y - d * cos(a) * abs(cos(a) + 1e-8) ** (-0.214), z)
    return p + (p - head).normalized() * (0.003 + r)


grid(26, 47, lambda t, v: (wisp(1.291 + v * 3.701, t), H, (v, t)), hair)
for i in range(329):
    a = rand(1.147, 5.131)
    k = rand(0.44, 1)
    j = rand(0.081, 0.291)
    length = rand(0.391, 1.057)

    def curl(t):
        return (
            wisp(
                a + (0.17 if a < pi else -0.17) * t + 0.038 * cos(j * 29 + t * 4),
                k * (1 - t * length),
                t * 0.014 + 0.002 * sin(t * 12 + i),
            )
            + 0.002 * Y * sin(t * 13 + i)
            + Z * (0.01 * sin(pi * t) - 0.009 * t * t)
        )

    tube(
        curl,
        lambda t: rand(0.00063, 0.00189) * (1 - 0.943 * t),
        H,
        rng.choice([silver, hair, grey, grey]),
        13,
        4,
    )
for s in sides:
    for j in range(3):

        def under(t):
            return facepos(s * (39 + 89 * t), -23 - 11 * j - 18 * sin(t * pi), 1.6)

        tube(under, lambda t: 0.00036 * sin(t * pi), H, fold, 23, 5)
        tube(
            lambda t: under(t) - 0.0015 * Z,
            lambda t: 0.00112 * sin(t * pi),
            H,
            skin,
            23,
            5,
        )
        tube(
            lambda t: facepos(
                s * (121 + 29 * t), 2 - 9 * j + (0.341 - j * 0.36) * t * 41, 1.5
            ),
            lambda t: 0.00052 * (1.012 - t),
            H,
            blush,
            18,
            4,
        )
    for i in range(3):
        tube(
            lambda t: facepos(s * (47 + 41 * t + 9 * i), -101 - 89 * t - 13 * i, 1.67),
            lambda t: 0.00063 * sin(t * pi),
            H,
            fold if i == 0 else blush,
            25,
            5,
        )
    for i in range(9):
        x = rand(113, 149)
        p = facepos(s * x, rand(-86, -47), 1.12)
        bead(p, 0.00053, H, blush)
    for j in range(19):
        x = 21 + 5 * j
        p = facepos(s * x, 32 + 9 * sin(pi * j / 19), 2.7)
        arc(
            [
                p,
                p + 0.007 * s * X + 0.003 * F + 0.004 * Z,
                p + 0.012 * s * X + 0.006 * Z,
            ],
            lambda t: 0.00086 * (1.018 - t),
            H,
            silver,
            9,
            4,
        )


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(269 + 17 * t, 332 + 17 * v)),
        panel,
    )
    for k in [-1, 1]:
        tube(lambda t: fn(t, k * width * 0.5), 0.0021, w, leather, 36, 5)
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


# Offset front closure follows a narrow twist down to a divided hem.
def coat(t, a, d=0):
    x, y, z = profile(
        [
            (0.194, 0.176, 0.587),
            (0.164, 0.151, 0.702),
            (0.131, 0.119, 0.782),
            (0.141, 0.113, 0.865),
            (0.157, 0.127, 0.969),
            (0.161, 0.132, 1.041),
            (0.158, 0.107, 1.126),
            (0.097, 0.091, 1.183),
        ],
        t,
    )
    h = (
        0.003 * sin(17 * a + t * 13)
        + 0.005 * cos(11 * a - 8 * t)
        + 0.004 * sin(39 * a + 3 * t) * (1 - t)
    )
    return V(
        (
            (x + d + h) * sin(a),
            -(y + d + h) * cos(a) + 0.016 - 0.057 * t,
            z + 0.032 * sin(3 * a) * (1 - t) ** 3 + 0.007 * sin(48 * a) * (1 - t) ** 8,
        )
    )


def cw(t, s):
    if t < 0.291:
        return mix(f"Lap.{s}", "Root", ease((t - 0.013) / 0.277))
    return mix("Root", "Chest", ease((t - 0.291) / 0.257))


for s in sides:

    def seam(t, v):
        return (
            0.133 * sin(4 * t)
            - 0.039
            + s * (pi * v + 0.233 * (1 - v) * (1 - ease(t / 0.298)))
        )

    grid(
        49,
        51,
        lambda t, v: (coat(t, seam(t, v)), cw(t, s), uv(259 + 24 * v, 449 - 191 * t)),
        panel,
    )
    for v in [0, 0.021, 0.328, 0.782, 0.971]:
        tube(
            lambda t: coat(t, seam(t, v), 0.002),
            0.0021,
            lambda t: cw(t, s),
            leather,
            37,
            6,
        )
        stitch(
            lambda t: coat(t, seam(t, v + 0.013), 0.0021),
            lambda t: cw(t, s),
            thread,
            29,
            0.00057,
        )
    for i in range(38):
        a = rand(0.19, 3.11) * s
        p = coat(0, a)
        arc(
            [p, p + 0.003 * Y - 0.005 * Z, p + 0.009 * Y - rand(0.008, 0.029) * Z],
            lambda t: 0.0017 * (1.018 - t),
            cw(0, s),
            leather,
            7,
            4,
        )
for i in range(6):
    t = 0.317 + i * 0.096
    p = coat(t, seam(t, 0.033), 0.007)
    ring(p, 0.009 * X, 0.009 * Z, 0.003, cw(t, 1), brass, 16)
    bead(p, 0.006, cw(t, 1), dark)


def belt(t, v):
    return coat(0.268 + v * 1.39, t * tau, 0.011)


leather_band(belt, lambda t: waist, 0.046)
buckle(belt(0.983, 0) + 0.008 * F, 0.069, waist, 0.029)
for j in range(18):
    p = belt((j + 0.617) / 18, 0)
    bead(p, 0.0038, waist, copper)


def crossing(t, v):
    return (
        path(
            [
                V((0.118, -0.094, 0.831)),
                V((0.034, -0.163, 1.012)),
                V((-0.081, -0.158, 1.124)),
                V((-0.112, -0.047, 1.189)),
                V((-0.077, 0.083, 1.139)),
                V((0.069, 0.118, 0.964)),
                V((0.112, 0.086, 0.805)),
            ],
            t,
        )
        + v * X
    )


leather_band(crossing, lambda t: torso, 0.039)
buckle(crossing(0.291, 0) + 0.011 * F, -0.428, torso, 0.024)

# Tucked open hood with a loose fold over each shoulder.
for s in sides:

    def fold(t, v):
        a = s * (0.037 + v * 3.114)
        r = 0.098 + 0.104 * t + 0.013 * sin(3 * pi * t + 4 * v) + 0.004 * sin(v * 41)
        return V(
            (
                r * sin(a),
                -0.049 - 0.83 * r * cos(a) + 0.026 * t,
                1.195
                + 0.047 * v
                - t * (0.142 + 0.059 * cos(3 * pi * v))
                - 0.048 * cos(a),
            )
        )

    def hw(t):
        return mix("Chest", f"Hood.{s}", ease((t - 0.211) / 0.711))

    grid(
        31,
        41,
        lambda t, v: (fold(t, v), hw(t), (uv(316 + 24 * v, 173 + 54 * t))),
        panel,
    )
    for i in [0, 0.149, 0.216, 0.979]:
        tube(lambda v: fold(i, v), 0.004, hw(i), leather, 41)
    for i in range(59):
        v = i / 59
        p = fold(1, v)
        arc(
            [p, p + 0.004 * Y - rand(0.006, 0.026) * Z],
            lambda t: 0.002 * (1.012 - t),
            hw(1),
            dark,
            6,
            4,
        )
    stitch(lambda v: fold(0.934, v), hw(0.934), thread, 44, 0.00063)
    for i in range(3):
        t = i * 0.068
        p = fold(t, 0.012)
        bead(p, 0.005, hw(t), brass)
for i in range(3):
    p = V((0, -0.176 - 0.008 * i, 1.136 - 0.027 * i))
    arc([p - 0.016 * X, p - 0.006 * F, p + 0.016 * X], 0.003, torso, leather, 7, 6)
    bead(p + 0.014 * X, 0.005, torso, brass)
ring(V((0, -0.063, 1.211)), 0.091 * X, 0.091 * Y, 0.009, torso, leather, 36)
grid(
    14,
    34,
    lambda t, v: (
        V(
            (
                (0.081 + t * 0.054) * sin(tau * v),
                -0.059 - (0.081 + t * 0.032) * cos(tau * v),
                1.212 - 0.106 * t,
            )
        ),
        torso,
        uv(258 + 17 * sin(tau * v), 209 + 25 * t),
    ),
    panel,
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
            + 0.0028 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.0021 * sin(15 * pi * v + 3 * u)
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


tar = finish("Road pitch", (0.017, 0.013, 0.01), rough=0.813)
for s in sides:
    a, k, h = legs[s]
    b = group(f"Foot.{s}")
    leg, lw = limb(
        a,
        k,
        h,
        f"Thigh.{s}",
        f"Shin.{s}",
        [0.079, 0.076, 0.072, 0.064, 0.057, 0.061, 0.051, 0.042, 0.041],
        lambda t, v: uv(234 + 11 * sin(tau * v), 481 + 229 * t),
    )

    def boot(t, v):
        a = tau * v
        return h + V(
            (
                (0.058 - 0.021 * t * t) * sin(a),
                -0.057 + 0.044 * t - (0.117 - 0.074 * t * t) * cos(a),
                -0.0856 + 0.142 * t - 0.047 * t * max(cos(a), 0),
            )
        )

    grid(
        24,
        34,
        lambda t, v: (boot(t, v), b, uv(227 + 13 * sin(tau * v), 837 - 77 * t)),
        panel,
    )
    oval(h - 0.058 * Y - 0.078 * Z, 0.059 * X, 0.118 * Y, 0.0078 * Z, tar, b, 31, 9)
    textile(h - 0.011 * Y, 0.045 * X, 0.054 * Y, 0.045 * Z, b, (222, 754))
    for t in [0.062, 0.123, 0.197]:
        tube(lambda v: boot(t, v), 0.003, b, leather, 36)
    stitch(lambda v: boot(0.159, v), b, thread, 46, 0.00061)
    for i in [0, 1, 2]:
        tube(
            lambda t: boot(0.45 + 0.107 * i + 0.069 * t, 0.886 + 0.218 * t),
            0.0027,
            b,
            leather,
            16,
        )
    for i in range(11):
        k0 = 0.639 + 0.031 * i
        tube(
            lambda v: leg(k0 + 0.011 * sin(tau * v * 4), v),
            0.0041,
            lw(k0),
            leather if i % 3 else panel,
            29,
            6,
            sampled(221, 737, 13, 17),
        )
    buckle(leg(0.671, 0.277) + 0.004 * X, -0.129, lw(0.671), 0.019)
    for v in [0.214, 0.72]:
        tube(
            lambda t: leg(0.117 + 0.49 * t, v),
            0.0022,
            lambda t: lw(0.117 + 0.49 * t),
            leather,
            32,
        )
        stitch(
            lambda t: leg(0.117 + 0.49 * t, v + 0.014),
            lambda t: lw(0.117 + 0.49 * t),
            thread,
            33,
            0.00067,
        )
    a, k, h = arms[s]
    hi, lo = f"Arm.{s}", f"Forearm.{s}"
    sleeve, sw = limb(
        a,
        k,
        h,
        hi,
        lo,
        [0.063, 0.061, 0.053, 0.049, 0.051, 0.051, 0.046, 0.043, 0.034],
        lambda t, v: uv(439 + 16 * sin(tau * v), 298 + 68 * t),
    )
    textile(a, 0.061 * X, 0.065 * Y, 0.063 * Z, group(hi), (389, 218), 19, 13)
    for t in [0.133, 0.314, 0.432, 0.471, 0.51, 0.568, 0.731, 0.881, 0.923, 0.96]:
        tube(
            lambda v: sleeve(t + 0.013 * sin(v * 12), v),
            0.005,
            sw(t),
            panel,
            31,
            6,
            sampled(429, 327, 16, 19),
        )
    for i in [0, 1, 2, 3]:
        tube(
            lambda v: sleeve(0.691 + 0.079 * i + 0.026 * v, v),
            0.0034,
            sw(0.691 + 0.079 * i),
            leather,
            33,
        )
        bead(sleeve(0.703 + 0.079 * i, 0.426), 0.004, sw(0.703 + 0.079 * i), brass)

# Dorsal tendons spread from the broad wrist into articulated knuckles.
for s in sides:
    h = arms[s][2]
    w = group(f"Hand.{s}")
    oval(h, 0.036 * X, 0.039 * Y, 0.037 * Z, skin, w, 19, 11)
    oval(h - 0.034 * Z, 0.029 * X, 0.038 * Y, 0.049 * Z, skin, w, 21, 14)
    for j in range(4):
        f = group(f"Finger.{s}.{j}")
        c = h + F * (0.022 - 0.014 * j) - (0.052 + 0.005 * j) * Z
        k = c + 0.014 * s * X
        q = k - 0.031 * Z + 0.002 * F
        d = q - 0.021 * s * X - 0.016 * Z
        a = d - 0.016 * s * X + 0.009 * Z
        arc([k, q, d, a], lambda t: 0.0091 - 0.0021 * t, f, skin, 18, 8)
        for centre in (k, q, d, a):
            oval(centre, 0.0086 * X, 0.008 * Y, 0.009 * Z, skin, f, 12, 9)
        oval(a - 0.003 * s * X - 0.006 * Z, 0.006 * X, 0.005 * Y, 0.002 * Z, linen, f)
        arc(
            [
                h + 0.031 * s * X + 0.011 * Z,
                h + 0.029 * s * X + (k.y - h.y) * Y - 0.029 * Z,
                k + 0.008 * s * X,
            ],
            0.0016,
            w,
            blush,
            11,
        )
        for i in range(2):
            arc(
                [
                    q + 0.007 * s * X + 0.006 * F,
                    q + 0.008 * s * X + 0.003 * Z * i,
                    q + 0.006 * s * X - 0.006 * F,
                ],
                0.00061,
                f,
                blush,
                9,
                4,
            )
    f = group(f"Thumb.{s}")
    p = h + 0.029 * F - 0.022 * Z
    q = p - 0.021 * s * X - 0.027 * Z + 0.013 * F
    d = q - 0.009 * s * X - 0.019 * Z
    arc([p, q, d], lambda t: 0.015 - 0.006 * t, f, skin, 13, 9)
    oval(d, 0.01 * X, 0.01 * Y, 0.012 * Z, skin, f)
    oval(d + 0.008 * F, 0.006 * X, 0.002 * Y, 0.009 * Z, linen, f)

# The forgotten causeway is lit only while Pell traces its turns.
stone = finish("Sanctuary slate", (0.113, 0.112, 0.092), 0.31, 0.62)
line = finish("Route in chalk", (0.866, 0.619, 0.369), glow=1.681)
line.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
    0.781,
    0.477,
    0.209,
    1,
)
for j in range(10):
    p = road(j / 9)
    w = group(f"Turn.{j}")
    u = (road((j + 1) / 9) - road((j - 1) / 9)).normalized()
    a = u.cross(Z)
    b = 0.5 * (road((j + 1) / 9) - p)
    c = 0.5 * (road((j - 1) / 9) - p)
    for i in range(5):
        v = (i - 2) * 0.052
        q = p + v * a
        oval(q, 0.031 * a, 0.099 * u, 0.018 * Z, stone, w, 9, 5)
    arc([p + c + 0.006 * Z, p + 0.032 * Z, p + b + 0.006 * Z], 0.008, w, line, 13)
    for s in sides:
        q = p + 0.121 * s * a
        arc(
            [q, q + 0.039 * Z, q + 0.158 * Z + 0.061 * s * a],
            lambda t: 0.024 * (1.012 - t),
            w,
            stone,
            7,
        )
        bead(q + 0.042 * Z, 0.011, w, line)
mesh.finish("The road that forgot the village")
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
            0.018 * breath
            + 0.032 * step * cos(p)
            + 0.041 * inhale
            - 0.041 * vent
            + 0.066 * hit,
            -0.011 * breath
            + 0.047 * inhale
            - 0.103 * vent
            + 0.041 * recover
            + 0.084 * hit,
            -0.012
            + 0.011 * breath
            - 0.038 * step
            - 0.022 * step * cos(2 * p)
            - 0.054 * inhale
            - 0.071 * vent
            - 0.067 * back
            - 0.106 * kneel,
        )
    )
    key("Root", Q(), offset)
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        lift = step * max(0, sin(phase)) ** 2
        to = h + 0.155 * step * cos(phase) * F + 0.098 * lift * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.209 * s * X)
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
        key(
            f"Lap.{s}",
            Q(
                X,
                -0.071
                + 0.061 * breath
                - 0.211 * lift
                - 0.136 * inhale
                - 0.172 * vent
                - 0.137 * hit
                - 0.117 * kneel,
            ),
        )
    key("Hem", Q(X, 0.031 * breath - 0.041 * step - 0.107 * vent))
    turn = Q(
        Z,
        -0.316
        + 0.041 * breath
        + 0.113 * step * cos(p)
        + 0.473 * inhale
        - 0.286 * vent
        + 0.231 * hit
        - 0.263 * trace,
    ) @ Q(
        X,
        0.071
        + 0.033 * cos(p)
        + 0.099 * step
        - 0.162 * inhale
        + 0.218 * vent
        - 0.242 * hit
        + 0.168 * back
        - 0.091 * trace
        + 0.416 * bow,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            0.801
            + 0.131 * breath
            - 0.551 * inhale
            - 0.216 * vent
            + 0.187 * hit
            - 0.371 * trace,
        )
        @ Q(
            X,
            -0.133
            + 0.046 * cos(p)
            - 0.111 * inhale
            + 0.163 * vent
            - 0.314 * trace
            + 0.319 * bow,
        ),
    )
    for j in range(10):
        f = 22 + 3 * j
        key(f"Turn.{j}", Q(), -offset.z * Z - offset.x * X)
        b = rig.pose.bones[f"Turn.{j}"]
        b.scale = V((1, 1, 1)) * (0.0001 + cue(f - 8, f, f + 0.01, 63 + j * 2))
        b.keyframe_insert("scale", frame=round(t * counts[name]))
    for s, (a, k, h) in arms.items():
        ready = cue(11 + 6 * s, 24 + 4 * s, 31 + 3 * s, 49)
        key(
            f"Hood.{s}",
            Q(
                Y,
                s
                * (
                    0.037 * breath
                    - 0.041 * step * cos(p)
                    + 0.089 * ready
                    - 0.134 * vent
                    + 0.112 * hit
                    + 0.067 * trace
                    - 0.084 * kneel
                ),
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            hand = Q(
                Y, 0.131 + 0.071 * breath + 0.216 * ready - 0.09 * vent + 0.121 * trace
            ) @ Q(
                X,
                0.104
                + 0.072 * breath
                - 0.071 * step * sin(p)
                - 1.201 * ready
                - 0.214 * vent
                - 0.399 * hit
                - 0.271 * kneel
                - 0.971 * trace,
            )
            disp = V(
                (
                    -0.037 * breath
                    - 0.041 * step
                    + 0.147 * ready
                    - 0.064 * vent
                    - 0.079 * hit
                    + 0.083 * trace,
                    -0.041 * breath
                    - 0.134 * step * cos(p)
                    - 0.073 * ready
                    - 0.107 * vent
                    + 0.067 * hit
                    - 0.178 * kneel
                    - 0.124 * trace,
                    0.037 * breath
                    + 0.041 * step
                    + 0.326 * ready
                    + 0.071 * vent
                    + 0.14 * hit
                    - 0.056 * back
                    + 0.301 * trace
                    - 0.041 * kneel,
                )
            )
        else:
            hand = Q(
                Y, -0.184 - 0.078 * breath - 0.073 * ready - 0.269 * vent + 0.074 * hit
            ) @ Q(
                X,
                -0.179
                + 0.096 * breath
                - 0.136 * step * sin(p)
                - 1.031 * ready
                - 0.811 * vent
                - 1.459 * trace
                - 0.311 * hit
                - 0.072 * kneel,
            )
            disp = V(
                (
                    0.027 * breath
                    + 0.04 * step
                    - 0.209 * ready
                    - 0.238 * vent
                    - 0.131 * hit
                    - 0.081 * trace
                    + 0.091 * sin(4 * p) * sweep,
                    -0.023 * breath
                    + 0.157 * step * cos(p)
                    - 0.226 * ready
                    - 0.381 * vent
                    - 0.121 * hit
                    - 0.187 * trace
                    - 0.241 * kneel,
                    0.027 * breath
                    + 0.076 * step
                    + 0.436 * ready
                    + 0.219 * vent
                    + 0.219 * hit
                    + 0.461 * trace
                    + 0.033 * kneel,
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
            a, k, h, start, target, s * 0.81 * X + 0.411 * Y - 0.729 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Hand.{s}", hand, target - h)
        key(
            f"Thumb.{s}",
            Q(
                X,
                0.167 * sin(p)
                + 0.203 * step * cos(p)
                - 0.337 * ready
                + 0.243 * vent
                + 0.193 * hit
                - 0.193 * trace,
            ),
        )
        for j in range(4):
            key(
                f"Finger.{s}.{j}",
                Q(
                    Y,
                    s
                    * (
                        0.093 * sin(p + j * 0.47)
                        + 0.143 * step * cos(p + j * 0.154)
                        - 0.411 * ready
                        + (0.219 if j else -0.558) * vent
                        + 0.256 * hit
                        - 0.298 * trace
                        + 0.164 * bow
                    ),
                ),
            )


bake(rig, tuple(counts.values()), pose)
