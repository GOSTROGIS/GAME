"""Lida Parry • Speaker beneath the dial. Blender 4.3 -- model.glb."""

import bpy, sys, random
from pathlib import Path
from math import sin, cos, tau, pi, exp, sqrt

sys.path.insert(0, str(Path(__file__).parent))
from performance import X, Y, Z, Q, V, bake
import numpy as np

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
    "Lida Parry", bpy.data.armatures.new("The Exiles of Noon")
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
rng = random.Random(3651)
rand = rng.uniform
root = V((0, 0, 1.057))
chest = V((0, 0, 1.201))
head = V((0, -0.031, 1.948))
bones["Root"].head = root
bones["Root"].tail = chest
joint("Hem", chest + 0.192 * F, chest + 0.192 * F - 0.352 * Z, "Root")
joint("Chest", chest, head, "Root")
joint("Head", head, head + 0.205 * Z, "Chest")
legs = {}
arms = {}
for s in sides:
    hip = V((s * 0.097, 0, 1.109))
    knee = V((s * 0.111, -0.059, 0.589))
    ankle = V((s * 0.129, 0.019 + s * 0.106, 0.103))
    legs[s] = hip, knee, ankle
    joint(f"Thigh.{s}", hip, knee, "Root")
    joint(f"Shin.{s}", knee, ankle, f"Thigh.{s}")
    joint(f"Foot.{s}", ankle, ankle - 0.128 * Y, f"Shin.{s}")
    shoulder = V((s * 0.189, 0, 1.676))
    elbow = V((s * 0.288, -0.056, 1.304))
    wrist = V((-0.458, -0.463, 1.514)) if s < 0 else V((0.399, -0.271, 1.002))
    arms[s] = shoulder, elbow, wrist
    joint(f"Arm.{s}", shoulder, elbow, "Chest")
    joint(f"Forearm.{s}", elbow, wrist, f"Arm.{s}")
    joint(f"Hand.{s}", wrist, wrist - 0.11 * Y, "Root")

    joint(f"Tail.{s}", chest + 0.16 * s * X, chest + 0.246 * s * X - 0.795 * Z, "Root")
    joint(f"Temple.{s}", head + 0.082 * s * X, head + 0.111 * s * X - 0.179 * Z, "Head")
    joint(f"Fan.{s}", shoulder, shoulder + s * 0.122 * X - 0.322 * Z, "Chest")
    joint(f"Wind.{s}", shoulder, shoulder + s * 0.19 * X - 0.975 * Z, "Chest")
joint("Dial", head + 0.118 * Y, head + 0.122 * Y + 0.363 * Z, "Head")
joint("Braid", head + 0.106 * Y, head + 0.142 * Y - 0.457 * Z, "Head")
grip = arms[-1][2] + V((-0.003, -0.073, -0.016))
joint("Ring", grip, grip - 0.086 * Z, "Hand.-1")
hinge = grip - 0.141 * Z
joint("Lamp", hinge, hinge - 0.424 * Z, "Ring")
well = hinge - 0.238 * Z
joint("Shadow", well, well + 0.139 * Z, "Lamp")
joint("Road", well, well + 0.216 * F, "Lamp")
spindle = arms[1][2] + V((-0.003, -0.077, 0.029))
joint("Gnomon", spindle, spindle + 0.225 * Z, "Hand.1")

mesh.sculpt()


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
eye = finish("Hazel", (0.468, 0.315, 0.062), 0.13, 0.33)
pearl = finish("Snow", (0.821, 0.687, 0.529), 0.13, 0.27)
whisker = finish("Guard hair", (0.275, 0.204, 0.163))
leather = finish("Saddle hide", (0.054, 0.033, 0.022))
floss = finish("Ochre", (0.341, 0.141, 0.047))
brass = finish("Antique gilt", (0.234, 0.163, 0.083), 0.74, 0.333)
copper = finish("Wire", (0.209, 0.081, 0.024), 0.61, 0.39)
wood = finish("Walnut", (0.063, 0.025, 0.008))


def uv(x, y):
    return (x / 680, 1 - y / 1020)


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


skin = finish("Vellum skin", (0.021, 0.02, 0.031))
blush = finish("Warm ochre", (0.011, 0.007, 0.018))
fold = finish("Folds", (0.003, 0.002, 0.006))
hair = finish("Ash locks", (0.016, 0.011, 0.021))
linen = finish("Scoured linen", (0.382, 0.252, 0.152))
straw = finish("Flax twine", (0.212, 0.092, 0.031))
thread = finish("Coat thread", (0.132, 0.113, 0.087), 0.18, 0.5)
sclera = finish("High noon", (0.916, 0.546, 0.104), glow=0.914)
dark = finish("Tarred canvas", (0.042, 0.017, 0.010))
H = group("Head")
torso = group("Chest")
waist = group("Root")
mm = 0.000513


def pt(x, y, z):
    return head + mm * V((x, y, z))


def spline(seq, t):
    return mesh.smooth(list(seq), t * (len(seq) - 1))


profiles = [
    (-281, 1, -147, 0.1),
    (-270, 43, -132, 74),
    (-242, 82, -98, 112),
    (-207, 111, -67, 149),
    (-173, 124, -39, 175),
    (-121, 136, -18, 195),
    (-79, 161, -3, 213),
    (-41, 168, 4, 218),
    (0, 162, 11, 219),
    (59, 154, 14, 224),
    (114, 151, 19, 221),
    (176, 138, 17, 197),
    (234, 124, 24, 161),
    (271, 62, 24, 89),
    (283, 1, 24, 1),
]


# Adapt the Reed Sisters face loft to the exile’s tapered jaw and slim profile.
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
    f = -22 * g(x - 113, z + 62, 56, 42) + 9 * g(x - 132, z + 129, 39, 46)
    f += 25 * g(x - 86, z - 3, 51, 31) - 22 * g(x - 72, z - 45, 57, 23)
    f += 5 * g(x - 16, z - 64, 7, 31)
    f -= (
        17 * g(x, z - 16, 22, 69)
        + 39 * g(x, z + 38, 24, 52)
        + 35 * g(x, z + 85, 35, 34)
    )
    f -= 21 * g(x - 27, z + 96, 17, 19) + 19 * g(x, z + 104, 18, 14)
    f += 7 * g(x - (39 - (z + 93) * 0.671), z + 134, 7, 52)
    f -= 21 * g(x, z + 161, 73, 47) + 4 * g(x - 12, z + 118, 6, 16)
    f += 2 * g(x, z + 245, 7, 14) - 6 * g(x - 23, z + 244, 26, 22)
    f += 3 * g(x - 86, z + 39 + 0.003 * (x - 78) ** 2, 46, 5) + 6 * g(
        x - 154, z - 11 + 0.211 * (x - 143), 29, 4
    )
    f -= 8 * g(x, z + 243, 69, 18)
    for k in range(3):
        f += 0.11 * g(x, z - 85 - k * 22 - 0.0019 * x * x, 66, 3.3)
    f += 16 * g(x, z + 89, 37, 29) + 12 * g(x - 81, z - 42, 73, 18)
    f += 4 * g(x - 102, z + 88, 22, 17) + 8 * g(
        x - 88 + 0.324 * (z + 158), z + 151, 9, 48
    )
    f -= 8 * g(x - 17, z + 88, 56, 34) + 9 * g(x - 84, z + 23, 32, 18)
    # Weathered skin: lateral eye folds, a hollow cheek and nasolabial crease.
    f += 3.1 * g(x - 81 + 0.51 * (z + 159), z + 159, 6, 45)
    f += 1.2 * cos((z + 54) * 0.36 + x * 0.077) * g(x - 136, z + 20, 28, 29)
    f += 0.6 * sin(z * 0.29 + 0.3 * cos(x * 0.07)) * g(x - 31, z - 91, 83, 45)
    f -= 4 * g(x - 114, z + 167, 42, 42) + 9 * g(x, z + 101, 26, 28)
    return f


def facepos(x, z, r=0):
    w, y, d = section(z)
    return pt(x, y - d * max(0.0, 1 - (x / w) ** 2) ** 0.393 + feature(x, z) - r, z)


# Fit a separate complexion atlas to Lida. Fine pores and liver spots wrap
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


tone = np.random.default_rng(4092).normal(0.91, 0.049, (D, W))
tone += (
    0.108 * dapple(114, -70, 48, 45)
    + 0.11 * dapple(0, -77, 23, 55)
    - 0.374 * dapple(80, 2, 61, 39)
)
tone -= 0.17 * dapple(70, -151, 17, 49) + 0.19 * dapple(0, -196, 51, 13)
for k in range(3):
    tone -= (
        0.029
        * np.exp(-(((z - 85 - k * 22 - 0.0019 * x * x) / 4.6) ** 2))
        * dapple(26, 105, 92, 83)
    )
for j in range(110):
    i = rng.randrange(W)
    k = rng.randrange(52, D - 26)
    tone[k : k + rng.choice([1, 2, 3]), i : i + 2] *= rand(0.51, 0.84)
pix = np.ones((D, W, 4), np.float32)
pix[:, :, :3] = tone[:, :, None] * [0.139, 0.121, 0.193]
pix[:, :, 0] += 0.011 * dapple(90, -54, 77, 60)
complexion = finish("Complexion", (0.32, 0.15, 0.091), rough=0.91)
complexion.use_nodes = True
complexion.node_tree.nodes["Principled BSDF"].inputs[
    "Specular IOR Level"
].default_value = 0.163
tree = complexion.node_tree
im = bpy.data.images.new("Lida • weathered cheeks", width=W, height=D)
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


grid(126, 132, lambda u, v: (skull(u, v), H, (v, u)), complexion)

for s in sides:

    def aperture(u, v):
        return facepos(
            s * (28 + 87 * u),
            -7 + 18 * u + sin(pi * u) * (-11 + 27 * v),
            1.6 + 6 * sin(pi * u),
        )

    grid(10, 31, lambda u, v: (aperture(u, v), H, (u, v)), sclera)
    iris = aperture(0.461 + s * 0.001, 0.527)
    for r, d, m in [(0.0085, 0.0021, eye), (0.0049, 0.0032, sable)]:
        oval(iris + F * d, r * X, 0.002 * F, r * Z, m, H, 18, 11)
    bead(iris + 0.0058 * F + 0.004 * Z - 0.002 * X, 0.00176, H, pearl)
    for k in [0, 1]:

        def lid(u, v):
            p = aperture(u, k)
            x, y, z = (p - head) / mm
            return p.lerp(
                facepos(x, z + (22 if k else -16) * sin(pi * u), -0.27), v
            ) + 0.0022 * F * sin(pi * v) * sin(pi * u)

        grid(32, 9, lambda u, v: (lid(u, v), H, (u, v)), skin)
        tube(
            lambda u: aperture(u, k) + 0.0008 * F, 0.00145 if k else 0.0006, H, fold, 25
        )
    for i in range(24):
        x = 16 + i * 4.9
        z = 37 + 18 * sin(i * pi / 24) + s * 3 + rand(-3, 3)
        tube(
            lambda t: facepos(s * (x + 23 * t), z + 9 * sin(t * pi * 0.89), 2.4),
            lambda t: 0.0016 * (1.1 - t),
            H,
            rng.choice([wood, hair, sable]),
            5,
            4,
        )
    tube(
        lambda t: facepos(s * (36 + 88 * t), 3 + 19 * sin(pi * t), 1.6),
        lambda t: 0.0012 * sin(pi * t),
        H,
        fold,
        25,
        5,
    )
    for i in [0, 1]:
        tube(
            lambda t: facepos(s * (39 + 82 * t), -12 - i * 11 - 23 * sin(pi * t), 1),
            lambda t: 0.0003 * sin(pi * t),
            H,
            blush,
            19,
            4,
        )
    oval(facepos(s * 25, -104, 2.9), 0.0054 * X, 0.0025 * F, 0.0024 * Z, umber, H)
    ear = pt(s * 169, -5, -69)
    oval(ear, 0.021 * X, 0.017 * Y, 0.038 * Z, skin, H)
    ring(ear + s * 0.014 * X, Y * 0.016, Z * 0.032, 0.0057, H, skin)
    oval(ear + s * 0.02 * X, 0.002 * X, 0.01 * Y, 0.02 * Z, blush, H)
    bead(ear + s * 0.014 * X - 0.027 * Z, 0.0036, H, brass)


def mouth(u, v, k):
    x = 143 * (u - 0.5)
    z = (
        -168
        - -6 * abs(2 * u - 1) ** 2
        + ((4 if k else -3) * sin(pi * u) * (1 - v))
        + sin(pi * u) * ((19 if k else -24) * v + 2.3 * cos(5 * pi * u) * v)
    )
    return facepos(x, z, sin(pi * u) * (6.1 + 3.8 * sin(pi * v) - 7.6 * v**3))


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
rgba[:, :, :3] = np.array([0.131, 0.106, 0.155]) + grad * np.array(
    [0.061, 0.006, 0.032]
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


# The throat blends from the sternum to the underside of the jaw
# with successive rings attached to both chest and head.
def throat(t, v):
    w, d, z = profile(
        [
            (0.112, 0.106, -0.262),
            (0.084, 0.084, -0.214),
            (0.071, 0.074, -0.158),
            (0.078, 0.083, -0.109),
            (0.084, 0.081, -0.067),
        ],
        t,
    )
    a = v * tau
    return head + V((w * sin(a), 0.009 - d * cos(a) + 0.018 * t, z))


def neck(t):
    return mix("Chest", "Head", ease((t - 0.214) / 0.69))


grid(24, 48, lambda t, v: (throat(t, v), neck(t), (t, v)), skin)
for s in sides:
    tube(
        lambda t: throat(0.19 + 0.68 * t, s * (0.057 + 0.163 * t)),
        lambda t: 0.008 * sin(pi * t),
        lambda t: neck(0.19 + 0.68 * t),
        skin,
        22,
    )
    for i in range(14):
        x = 95 + 2 * i
        tube(
            lambda t: facepos(s * (x + t * 12), 7 + 10 * sin(i * 0.227) - 5 * t, 2.7),
            lambda t: 0.00065 * (1 - t),
            H,
            hair,
            4,
            3,
        )
ash = finish("Thread of grey", (0.055, 0.037, 0.056))
raven = finish("Parting", (0.006, 0.004, 0.009))
tar = finish("Boot black", (0.018, 0.016, 0.015), 0.13, 0.5)
hemp = finish("Coat seam", (0.158, 0.119, 0.083))
smoke = finish("Midnight", (0.018, 0.019, 0.023), 0.11, 0.66)
parchment = finish("Worn ecru", (0.379, 0.322, 0.249))


# Hair cap fitted directly over the loft with a central widow's peak.
def scalp(t, a, r=0):
    line = 11 + 113 * cos(a) + 22 * cos(2 * a) - 21 * exp(-((sin(a) / 0.131) ** 2))
    z = line + (282 - line) * t
    w, y, d = section(z)
    w *= 1 - 0.047 * ease((z - 185) / 65)
    x = w * sin(a)
    p = pt(
        x,
        y
        - d * cos(a) * max(0.00001, abs(cos(a))) ** (-0.214)
        + feature(x, z) * ease((cos(a) - 0.18) / 0.58),
        z,
    )
    return p + (p - head).normalized() * (0.009 + 0.006 * t + r)


grid(31, 96, lambda t, v: (scalp(t, tau * v), H, (t, v)), hair)
leaf = finish("Sun gold", (0.703, 0.389, 0.071), 0.819, 0.239)
coal = finish("Meridian black", (0.009, 0.008, 0.015), 0.13, 0.551)
lacquer = finish("Indigo lacquer", (0.02, 0.019, 0.047), 0.32, 0.366)
gleam = finish("Dawn", (0.907, 0.524, 0.149), glow=0.813)
umberglass = finish("Umberglass", (0.124, 0.032, 0.012), 0.156, 0.213)
bone = finish("Ivory tiles", (0.682, 0.577, 0.378), 0.14, 0.418)


# Shadow warp. A double course of triangles rises and sets at each
# selvedge. Across the field, threads bend around small solar disks.
def weave(name, border):
    mat = finish(name, (0.049, 0.031, 0.021))
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.693
    y, x = np.mgrid[-1:1:256j, -1:1:256j]
    r = np.random.default_rng(613)
    grain = r.normal(0.946, 0.069, x.shape) + 0.026 * np.cos(x * 326) * np.cos(y * 342)
    rr = np.sqrt(x**2 + y**2)
    angle = np.arctan2(x, y)
    if border:
        a = np.minimum.reduce(
            [
                abs(abs(x) - 0.89),
                abs(abs(x) - 0.747),
                abs(abs(x) - 0.544 * abs(y)),
                abs(rr - 0.316),
                abs(abs(x) + abs(y) - 0.647),
            ]
        )
        rgb = np.array([0.182, 0.112, 0.063]) + np.exp(-((a / 0.031) ** 2))[
            :, :, None
        ] * [0.715, 0.577, 0.282]
    else:
        a = np.minimum.reduce(
            [
                abs(rr - 0.692),
                abs(rr - 0.237),
                abs(rr - 0.582 - 0.211 * np.cos(angle * 12)),
            ]
        )
        rgb = np.array([0.129, 0.108, 0.177]) + np.exp(-((a / 0.019) ** 2))[
            :, :, None
        ] * [0.068, 0.059, 0.074]
    pixels = np.ones((256, 256, 4), np.float32)
    pixels[:, :, :3] = grain[:, :, None] * rgb
    im = bpy.data.images.new(name, width=256, height=256)
    im.pixels.foreach_set(pixels.ravel())
    im.pack()
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = im
    tree.links.new(tex.outputs[0], bs.inputs["Base Color"])
    return mat


panel = mesh.front = weave("Night silk", False)
tape = weave("Border of the day", True)


def sun(p, w, r, d=F):
    oval(p, r * X, 0.009 * Y, r * Z, coal, w, 19, 11)
    ring(p + 0.006 * d, r * X, r * Z, 0.073 * r, w, leaf, 24, 5)
    ring(p + 0.008 * d, 0.597 * r * X, 0.597 * r * Z, 0.048 * r, w, brass, 24, 5)
    for j in range(12):
        a = j * tau / 12
        h = X * sin(a) + Z * cos(a)
        arc(
            [
                p + 0.011 * d + 0.417 * h * r,
                p + 0.011 * d + r * h * (1.091 if j % 3 else 1.36),
            ],
            r * 0.048,
            w,
            leaf,
            3,
            4,
        )
    bead(p + 0.014 * d, 0.231 * r, w, gleam)


def beam(p, q, d, r, w, m):
    axis = (q - p).normalized()
    v = axis.cross(Y if abs(axis.y) < 0.98 else X).normalized()
    b = axis.cross(v).normalized()
    outline = [
        (-0.83, -1),
        (0.83, -1),
        (1, -0.83),
        (1, 0.83),
        (0.83, 1),
        (-0.83, 1),
        (-1, 0.83),
        (-1, -0.83),
        (-0.83, -1),
    ]

    def section(u, t):
        l = [0, 0.01, 0.04, 0.96, 0.99, 1][round(5 * u)]
        k = [0.001, 0.93, 1, 1, 0.93, 0.001][round(5 * u)]
        a, c = outline[round(8 * t)]
        return p.lerp(q, l) + k * (a * d * v + c * r * b)

    grid(5, 8, lambda u, t: (section(u, t), w, (u, t)), m)


# White Meridian. A winter stroke for every year she lived, an escaped
# inventory mark at the outer corner of the eye.
for s in sides:
    for j in range(4 if s < 0 else 3):
        x = 94 + 12 * j
        tube(
            lambda t: facepos(s * x, -31 - 4 * j - (27 - 3 * j) * t, 2),
            0.0011,
            H,
            leaf,
            9,
            4,
        )
    tube(
        lambda t: facepos(s * (21 + 116 * t), -6 + 23 * t + 14 * sin(pi * t), 4),
        0.0009,
        H,
        leaf,
        21,
        4,
    )
    for j in range(4):
        arc(
            [
                facepos(s * (111 + j * 3), 3 + j * 3, 4),
                facepos(s * (126 + j * 5), 22 + j * 6, 5),
            ],
            0.0009,
            H,
            raven,
            7,
            4,
        )
    for j in range(16):

        def line(t):
            a = 0.057 * j + 0.031
            return scalp(
                t * 0.451 + 0.046 * cos(pi * t),
                s * (a + (3.1 - a) * t),
                0.008 + 0.004 * sin(t * 7 + j * 0.73),
            )

        tube(line, 0.006, H, raven if j % 3 else hair, 24, 6)
        if j % 4 == 0:
            tube(lambda t: line(t) + 0.006 * Z, 0.0014, H, brass, 22, 4)
    ear = pt(s * 182, -46, -101)
    w = group(f"Temple.{s}")
    ring(ear + 0.016 * s * X, 0.019 * X, 0.043 * Z, 0.0028, w, leaf)
    for j in range(7):
        bead(
            ear + 0.016 * s * X - (0.044 + 0.011 * j) * Z,
            0.0058,
            w,
            bone if j % 2 else leaf,
        )
    oval(
        ear + 0.016 * s * X - 0.133 * Z, 0.011 * X, 0.008 * Y, 0.034 * Z, umberglass, w
    )
    arc(
        [
            pt(161 * s, -91, 61),
            pt(166 * s, -94, 4),
            pt(154 * s, -93, -124),
            pt(138 * s, -89, -211),
        ],
        lambda t: 0.014 * (1.01 - t),
        w,
        raven,
        19,
    )
w = group("Braid")
for j in range(3):

    def plait(t):
        a = t * tau * 6 + j * tau / 3
        return head + V(
            (
                (0.026 - 0.013 * t) * sin(a),
                0.111 + 0.103 * t + 0.016 * cos(a),
                0.087 - 0.734 * t,
            )
        )

    tube(plait, lambda t: 0.024 - 0.009 * t, w, raven if j else hair, 77, 7)
    tube(lambda t: plait(t) + 0.019 * Y, 0.002, w, brass, 71, 4)
for j in range(9):
    ring(
        head + V((0, 0.14 + 0.011 * j, -0.181 - 0.056 * j)),
        (0.043 - 0.002 * j) * X,
        0.039 * Y,
        0.006,
        w,
        leaf,
    )
# An open dial surrounds her face. The broken lower arc leaves room for
# the veil. A narrow gnomon casts its line down the middle of her brow.
w = group("Dial")
center = head + 0.109 * Y + 0.049 * Z


def dial(t, r=0):
    a = (t - 0.5) * 4.111
    return center + (X * sin(a) + Z * cos(a)) * (0.277 + r)


for i in [-0.037, -0.031, 0.021, 0.041]:
    tube(
        lambda t: dial(t, i), 0.0049, w, leaf if i in [-0.037, 0.041] else brass, 67, 6
    )
grid(88, 11, lambda t, v: (dial(t, -0.031 + 0.052 * v), w, (v, 19 * t)), tape)
for j in range(49):
    t = j / 48
    l = 0.087 if j % 4 == 0 else 0.029
    a = dial(t, 0.022)
    b = dial(t, 0.041 + l)
    arc([a, b], lambda u: 0.0081 * (1.061 - u), w, leaf if j % 4 == 0 else brass)
    if j % 4 == 0:
        bead(dial(t, 0.046), 0.009, w, gleam)
        bead(dial(t, -0.036), 0.008, w, brass)
for s in sides:
    for i in [0.036, 0.964]:
        if (i < 0.5) != (s < 0):
            continue
        p = dial(i)
        sun(p + 0.013 * F, w, 0.041)
        arc([p, head + 0.085 * s * X + 0.031 * Y], 0.007, w, brass)
    arc(
        [
            head + 0.092 * s * X + 0.018 * Y,
            head + 0.127 * X * s + 0.128 * Y,
            center + 0.26 * X * s,
        ],
        0.008,
        w,
        brass,
    )
    tube(lambda t: facepos(129 * t * s, 84 + 28 * t, 6), 0.0032, H, leaf, 18)


# Gold brow strip backed by a night-blue cap.
def caul(t, v):
    a = tau * v
    return scalp(0.169 + 0.83 * t, a, 0.017 + 0.008 * sin(17 * a + t * 6) * sin(t * pi))


grid(24, 69, lambda t, v: (caul(t, v), H, (4 * v, t)), panel)
for u in [0, 0.037, 0.091]:
    tube(lambda v: caul(u, v), 0.0034, H, leaf if u != 0.037 else brass, 61)
p = facepos(0, 102, 6)
sun(p, H, 0.019)
arc([p, facepos(0, 39, 6)], 0.0026, H, leaf)
bead(facepos(0, 34, 6), 0.0039, H, gleam)


def jerkin(u, a, extra=0):
    x, y, z = profile(
        [
            (0.202, 0.139, 0.931),
            (0.19, 0.133, 1.087),
            (0.119, 0.089, 1.279),
            (0.141, 0.103, 1.454),
            (0.171, 0.124, 1.521),
            (0.177, 0.106, 1.607),
            (0.169, 0.091, 1.696),
            (0.068, 0.073, 1.766),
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
    return mix("Root", "Chest", ease((t - 0.19) / 0.33))


grid(
    36,
    76,
    lambda u, v: (
        jerkin(u, tau * v),
        jw(u),
        (v * 5, u * 2),
    ),
    panel,
)


def leather_band(fn, w, width):
    grid(
        36,
        6,
        lambda t, v: (fn(t, (v - 0.5) * width), w(t), uv(321 + 22 * t, 358 + 16 * v)),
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


# Narrow velvet split skirt and two separately weighted twists of silk.
def skirt(t, v):
    a = 0.273 + v * (tau - 0.546)
    x, d, z = profile(
        [
            (0.324, 0.322, 0.29),
            (0.281, 0.273, 0.589),
            (0.259, 0.206, 0.968),
            (0.191, 0.151, 1.168),
            (0.152, 0.127, 1.31),
        ],
        t,
    )
    f = (0.018 * sin(19 * a + 4 * t) + 0.009 * cos(29 * a - 2 * t)) * (1 - 0.81 * t)
    return V(
        (
            (x + f) * sin(a),
            -(d + f) * cos(a) + 0.031 - 0.058 * t,
            z + (0.099 * cos(a) - 0.036 * sin(3 * a)) * (1 - t) ** 3,
        )
    )


def weight(t, v):
    if t >= 0.77:
        return waist
    b = ease((0.77 - t) * 1.843)
    factor = ease(abs(v - 0.5) * 19)
    return mix("Root", "Tail.1" if v < 0.5 else "Tail.-1", b * factor)


grid(41, 117, lambda t, v: (skirt(t, v), weight(t, v), (8 * v, 4 * t)), panel)
for i in [0, 0.021, 0.087]:
    tube(
        lambda v: skirt(i, v), 0.005, lambda v: weight(i, v), leaf if i else brass, 118
    )
for s in sides:

    def fall(t, v):
        return skirt(t, 0.032 * v if s == 1 else 1 - 0.032 * v) + 0.005 * F

    grid(
        43,
        9,
        lambda t, v: (fall(t, v), weight(t, 0 if s == 1 else 1), (v, 20 * t)),
        tape,
    )
    for j in [0, 1]:
        tube(
            lambda t: fall(t, j),
            0.0031,
            lambda t: weight(t, 0 if s == 1 else 1),
            leaf,
            38,
        )


# The long central panel shadows the leading leg.
def front(t, v):
    return V(
        (
            (v - 0.5) * (0.276 - 0.092 * t),
            -0.342 + 0.189 * t - 0.01 * sin(v * 29 + t * 6),
            0.356 + 0.854 * t + 0.135 * abs(v - 0.5) * (1 - t),
        )
    )


grid(36, 37, lambda t, v: (front(t, v), mix("Hem", "Root", ease(t)), (v, 4 * t)), panel)
for i in [0, 0.031, 0.093, 0.921, 0.969, 1]:
    tube(
        lambda t: front(t, i), 0.0028, lambda t: mix("Hem", "Root", ease(t)), brass, 26
    )
for j in range(9):
    p = front(0.0, (j + 0.5) / 9)
    oval(p, 0.009 * X, 0.006 * Y, 0.019 * Z, leaf, group("Hem"), 8, 6)
# Traveler’s wrapped sash, pinned metal half moons and chains of office.
for j in range(5):

    def sash(v):
        a = tau * v
        return V(
            (
                (0.186 + 0.008 * sin(9 * a)) * sin(a),
                -0.037 - 0.157 * cos(a),
                1.194 + 0.028 * j + 0.064 * sin(a + 0.68 * j),
            )
        )

    grid(
        8,
        49,
        lambda t, v: (
            sash(v) + 0.043 * t * Z + 0.041 * t * (X * sin(v * tau) + F * cos(v * tau)),
            waist,
            (t, v * 21),
        ),
        tape,
    )
    tube(sash, 0.005, waist, leaf if j % 2 else brass, 46)
sun(V((-0.089, -0.232, 1.271)), waist, 0.054)
for j in range(3):

    def loop(t):
        a = 0.184 + 1.592 * t
        return V(
            (
                0.238 * sin(a),
                -0.037 - 0.217 * cos(a),
                1.236 - (0.119 + 0.034 * j) * sin(t * pi),
            )
        )

    tube(loop, 0.003, waist, brass, 28)
    for i in range(15):
        p = loop(i / 14)
        bead(p, 0.006, waist, leaf)
        if j == 2 and i % 2:
            oval(p - 0.016 * Z, 0.008 * X, 0.005 * Y, 0.017 * Z, bone, waist, 9, 6)
for j in range(6):
    ring(
        head - (0.159 + 0.013 * j) * Z,
        0.081 * X,
        0.089 * Y,
        0.009,
        torso,
        leaf if j % 2 else brass,
        34,
    )
for j in range(5):

    def strand(t):
        a = tau * t
        return V(
            (
                (0.159 + 0.012 * j) * sin(a),
                -0.029 - (0.139 + 0.008 * j) * cos(a),
                1.687 - (0.071 + 0.032 * j) * abs(cos(a)),
            )
        )

    tube(strand, 0.0037, torso, brass, 49)
    for i in range(34):
        p = strand(i / 34)
        bead(p, 0.007, torso, bone if j % 2 else leaf)
sun(V((0, -0.219, 1.479)), torso, 0.061)
for s in sides:
    # Sand-colored lengths drape across the shoulders. The rear split
    # and the staggered stitching follow independent streaming bones.
    def shawl(t, v):
        x, y, z = profile(
            [
                (0.082, -0.186, 1.239),
                (0.108, -0.18, 1.557),
                (0.152, -0.071, 1.739),
                (0.192, 0.074, 1.716),
                (0.219, 0.187, 1.453),
                (0.291, 0.231, 1.034),
                (0.386, 0.298, 0.616),
                (0.371, 0.407, 0.264),
            ],
            t,
        )
        f = 0.013 * sin(v * 29 + 7 * t) + 0.007 * sin(v * 51 - 11 * t)
        return V(
            (
                (
                    x
                    + (0.118 + 0.086 * sin(t * pi)) * (v - 0.5)
                    + 0.052 * sin(t * 13) * max(0, t - 0.46)
                )
                * s,
                y + f + 0.032 * v * cos(t * tau),
                z + f - 0.059 * v + 0.098 * sin(pi * v) * t**6,
            )
        )

    def sw(t):
        return (
            mix("Root", "Chest", ease(7 * t))
            if t < 0.23
            else mix("Chest", f"Wind.{s}", ease((t - 0.392) * 3.42))
        )

    grid(71, 41, lambda t, v: (shawl(t, v), sw(t), (v, t * 7)), parchment)
    for j in [0, 1]:
        grid(
            53,
            7,
            lambda t, v: (
                shawl(t, 0.128 * v if not j else 1 - 0.128 * v)
                - 0.003 * Y * cos(6 * t),
                sw(t),
                (v, t * 31),
            ),
            tape,
        )
        tube(lambda t: shawl(t, j), 0.0036, sw, leaf, 68)
    for j in range(14):
        p = shawl(1, (j + 0.5) / 14)
        a = p - (0.04 + 0.05 * sin(pi * j / 14)) * Z
        arc([p, a], 0.0027, sw(1), brass, 7)
        bead(a, 0.006, sw(1), leaf)
    sun(shawl(0.269, 0.5) + 0.027 * F, torso, 0.042)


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
            + 0.0014 * sin(u * 45 + v * 12) * sin(pi * u) ** 0.5
            + 0.001 * sin(15 * pi * v + 3 * u)
        )

    def weights(u):
        return mix(upper, lower, ease((u - 0.369) / 0.26))

    grid(38, 27, lambda u, v: (point(u, v), weights(u), patch(u, v)), skin)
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
        [0.094, 0.087, 0.081, 0.072, 0.056, 0.061, 0.051, 0.034, 0.033],
        lambda u, v: uv(1540 * v, 3380 * u),
    )
    for i in [0.517, 0.586, 0.662, 0.88, 0.932]:
        tube(lambda t: leg(i + 0.011 * sin(t * tau), t), 0.004, lw(i), brass, 32)
    for i in [0.712, 0.877]:
        ring(leg(i, 0.5), X * 0.021, Z * 0.013, 0.004, lw(i), brass, 16, 5)

    # The free shadows shelter her bare feet. Toes shorten toward the
    # outer edge and are fitted individually to each metatarsal.
    def heel(u, v):
        w, d, z, y = profile(
            [
                (0.046, 0.103, -0.1026, 0.054),
                (0.061, 0.113, -0.088, 0.049),
                (0.062, 0.106, -0.062, 0.053),
                (0.054, 0.089, -0.041, 0.036),
                (0.039, 0.059, -0.014, 0.019),
                (0.032, 0.041, 0.016, 0),
            ],
            u,
        )
        return h + V(
            (
                w * sin(tau * v),
                -y - d * cos(v * tau),
                z + 0.009 * max(0, -s * sin(v * tau)) * sin(pi * u),
            )
        )

    grid(19, 39, lambda t, v: (heel(t, v), shoe, (v, t)), skin)
    oval(h + 0.061 * F - 0.094 * Z, 0.051 * X, 0.112 * Y, 0.0085 * Z, skin, shoe, 24, 7)
    for i in range(5):
        q = h + (-0.047 + i * 0.024) * s * X + (0.194 - 0.009 * i) * F - 0.084 * Z
        oval(
            q,
            (0.015 - 0.0013 * i) * X,
            (0.041 - 0.002 * i) * Y,
            (0.016 - 0.0011 * i) * Z,
            skin,
            shoe,
            16,
            8,
        )
        oval(
            q + 0.021 * F + 0.013 * Z,
            (0.008 - 0.0008 * i) * X,
            (0.01 - 0.0008 * i) * Y,
            0.0018 * Z,
            brass,
            shoe,
            10,
            5,
        )
        arc(
            [q + 0.006 * Z, q - 0.045 * F + 0.026 * Z, h + 0.049 * F - 0.027 * Z],
            0.003,
            shoe,
            skin,
        )
    for j in range(3):
        ring(
            h + 0.017 * j * Z,
            0.039 * X,
            0.046 * Y,
            0.005,
            shoe,
            leaf if j != 1 else lacquer,
        )
    for j in range(10):
        p = h + 0.043 * X * sin(j * tau / 10) + 0.045 * F * cos(j * tau / 10)
        bead(p, 0.007, shoe, leaf)
    a, k, h = arms[s]
    upper, lower = f"Arm.{s}", f"Forearm.{s}"
    sleeve, armw = limb(
        a,
        k,
        h,
        upper,
        lower,
        [0.062, 0.066, 0.057, 0.048, 0.044, 0.049, 0.035, 0.031, 0.027],
        lambda t, v: (v, t),
    )
    oval(h, 0.031 * X, 0.032 * Y, 0.033 * Z, skin, armw(1))
    for j in [
        0.145,
        0.186,
        0.273,
        0.341,
        0.451,
        0.58,
        0.619,
        0.834,
        0.853,
        0.892,
        0.936,
    ]:
        tube(lambda v: sleeve(j, v), 0.006, armw(j), leaf if j < 0.8 else brass, 25, 5)

    def guard(t, v):
        u = 0.623 + 0.212 * t
        return sleeve(u, v) + 0.006 * (sleeve(u, v) - path([a, k, h], u)).normalized()

    grid(11, 27, lambda t, v: (guard(t, v), armw(0.77), (t, 5 * v)), tape)
    w = group(f"Fan.{s}")
    p = a + 0.016 * s * X - 0.029 * Z
    oval(p, 0.076 * X, 0.107 * Y, 0.076 * Z, lacquer, w, 21, 12)
    for j in range(9):
        a0 = j * 0.189 - 0.376
        d = X * s * cos(a0) + Z * sin(a0)
        ray = p + 0.062 * d
        tip = p + (0.131 + 0.036 * sin(j * pi / 8)) * d
        arc([ray, tip], lambda t: 0.013 * (1 - 0.978 * t), w, leaf, 8, 6)
        bead(ray + 0.027 * d, 0.009, w, bone)
    sun(p + 0.098 * F, w, 0.039)

nail = finish("Nail", (0.167, 0.081, 0.014))
stain = finish("Indigo stain", (0.036, 0.029, 0.033))


def finger(pts, w, r=0.012):
    arc(pts, lambda t: r * (1.12 - 0.301 * t), w, skin, 16, 9)
    p = pts[-1]
    oval(p, X * r * 0.842, Y * r * 0.911, Z * r * 0.839, skin, w, 12, 7)
    axis = (p - pts[-2]).normalized()
    cross = axis.cross(F).normalized()
    oval(p + 0.008 * F, 0.006 * axis, 0.005 * cross, 0.0015 * F, nail, w, 10, 6)
    for k in (1, 2):
        p = pts[k]
        arc(
            [
                p - 0.006 * cross + 0.011 * F,
                p + 0.002 * cross + 0.012 * F,
                p + 0.007 * cross + 0.011 * F,
            ],
            0.0008,
            w,
            blush,
            4,
            4,
        )


for s in sides:
    w = group(f"Hand.{s}")
    p = arms[s][2] + 0.068 * F
    oval(
        p + 0.014 * X * s + 0.022 * Y, 0.029 * X, 0.059 * Y, 0.045 * Z, skin, w, 19, 12
    )
    for j in range(4):
        a = p + (0.032 - 0.021 * j) * Z
        finger(
            [
                a + 0.021 * s * X + 0.017 * Y,
                a + 0.037 * s * X + 0.018 * F,
                a + 0.016 * X * s + 0.034 * F,
                a - 0.013 * X * s + 0.029 * F,
                a - 0.022 * X * s + 0.005 * F,
            ],
            w,
            0.011 - 0.00039 * j,
        )
    finger(
        [
            p + 0.059 * Y,
            p + 0.031 * Y - 0.031 * X * s + 0.017 * Z,
            p - 0.026 * X * s + 0.041 * Z,
            p - 0.019 * X * s + 0.026 * F + 0.038 * Z,
        ],
        w,
        0.014,
    )
    ring(
        p + 0.016 * X * s + 0.034 * F - 0.009 * Z, 0.011 * Y, 0.012 * Z, 0.0024, w, leaf
    )
    for j in range(2):
        ring(p + 0.046 * Y - 0.016 * j * Y, 0.043 * X, 0.048 * Z, 0.003, w, brass)
# A gnomon made from the original dial, with graduation marks visible
# from either side and the broken pivot still set in the top.
w = group("Gnomon")
a = spindle
beam(a - 0.139 * Z, a + 0.419 * Z, 0.016, 0.014, w, brass)
for j in range(2):
    p = a + (0.051 - 0.138 * j) * Z
    ring(p, 0.023 * X, 0.023 * Y, 0.007, w, leaf)
for j in range(5):
    p = a + (0.126 + 0.061 * j) * Z
    ring(p, 0.018 * X, 0.019 * Y, 0.005, w, leaf)
p = a + 0.456 * Z
sun(p, w, 0.064)
sun(p, w, 0.064, Y)
for s in sides:
    q = p + s * 0.098 * X + 0.039 * Z
    arc(
        [
            p - 0.181 * Z,
            p + 0.061 * s * X - 0.119 * Z,
            p + 0.088 * s * X - 0.027 * Z,
            q,
        ],
        lambda t: 0.015 * (1.022 - t),
        w,
        leaf,
        26,
    )
ring(p, 0.097 * X, 0.099 * Z, 0.006, w, brass, 32)
b = a - 0.135 * Z
end = b - 0.471 * Z
beam(b, end, 0.011, 0.016, w, leaf)
for j in range(21):
    q = b - 0.021 * j * Z
    arc([q, q + (0.016 if j % 4 else 0.039) * X], 0.0025, w, bone, 3)
oval(end, 0.025 * X, 0.021 * Y, 0.071 * Z, brass, w)

w = group("Ring")
p = grip
beam(p - 0.092 * Z, p + 0.092 * Z, 0.013, 0.015, w, brass)
ring(p - 0.092 * Z, 0.039 * X, 0.049 * Z, 0.007, w, leaf)
bead(p + 0.082 * Z, 0.023, w, coal)
ring(p + 0.087 * Z, 0.024 * X, 0.026 * Y, 0.004, w, leaf)
w = group("Lamp")
p = well
ring(hinge, 0.019 * Y, 0.018 * Z, 0.007, w, leaf)
for s in sides:
    q = p + s * 0.136 * Z
    for i in range(4):
        ring(
            q + s * 0.016 * i * Z,
            (0.134 - 0.021 * i) * X,
            (0.134 - 0.021 * i) * Y,
            0.009,
            w,
            brass if i % 2 else leaf,
            8,
            7,
        )
    oval(q + 0.061 * s * Z, 0.089 * X, 0.091 * Y, 0.042 * Z, coal, w, 16, 9)
    bead(q + 0.093 * s * Z, 0.023, w, leaf)
    for j in range(8):
        d = X * sin((j + 0.5) * pi / 4) + F * cos((j + 0.5) * pi / 4)
        arc(
            [q + 0.121 * d, q + 0.067 * Z * s + 0.057 * d, q + 0.089 * Z * s],
            0.006,
            w,
            leaf,
            16,
        )
for j in range(8):
    d = X * sin((j + 0.5) * pi / 4) + F * cos((j + 0.5) * pi / 4)
    arc(
        [p + 0.13 * Z + 0.122 * d, p + 0.141 * d, p - 0.13 * Z + 0.122 * d],
        0.0055,
        w,
        brass,
        15,
    )
    for s in sides:
        bead(p + 0.12 * s * Z + 0.126 * d, 0.014, w, leaf)
        bead(p + 0.091 * s * Z + 0.131 * d, 0.009, w, bone)
# One side faces the wall. The captive occupies the bright face at the front.
oval(p + 0.044 * Y, 0.105 * X, 0.016 * Y, 0.133 * Z, gleam, w, 24, 14)
sun(p + 0.072 * Y, w, 0.093, Y)


def traveler(p, d, w):
    oval(p + 0.164 * d * Z, 0.061 * d * X, 0.044 * d * Y, 0.078 * d * Z, coal, w, 16, 9)

    def robe(t, v):
        r = 0.071 + 0.036 * cos(t * pi) + 0.009 * sin(tau * v * 7)
        return p + d * (
            r * (X * sin(tau * v) + Y * cos(tau * v))
            + (t * 0.349 - 0.231) * Z
            - 0.026 * t * X
        )

    grid(13, 23, lambda t, v: (robe(t, v), w, (v, t)), coal)
    for s in sides:
        arc(
            [
                p - 0.012 * d * X + 0.061 * d * Z,
                p + 0.129 * d * s * X + 0.076 * d * Z,
                p + 0.161 * d * s * X + 0.167 * d * Z,
            ],
            lambda t: d * 0.021 * (1 - 0.61 * t),
            w,
            coal,
            16,
        )
        bead(p + 0.021 * d * s * X + 0.041 * d * F + 0.175 * d * Z, 0.007 * d, w, gleam)


traveler(p + 0.031 * F, 0.521, group("Shadow"))
# The lost road opens along a meridian of light at the height of the
# lamp. The advancing figure is a second, much larger cast silhouette.
w = group("Road")
c = p + 1.946 * F
for j in [0, 1]:
    ring(c, (0.368 + 0.101 * j) * X, (0.428 + 0.119 * j) * Z, 0.008, w, gleam, 61, 5)
for j in range(32):
    a = j * tau / 32
    d = X * sin(a) + Z * cos(a)
    arc([c + 0.426 * d, c + (0.504 if j % 4 else 0.612) * d], 0.005, w, gleam, 4, 4)
for s in sides:
    tube(
        lambda t: p
        + 1.93 * t * F
        + 0.463 * s * X * t
        - 0.491 * Z * t
        + 0.033 * sin(7 * t) * Z,
        0.006,
        w,
        gleam,
        29,
    )
    tube(
        lambda t: p
        + 1.93 * t * F
        + 0.463 * s * X * t
        - 0.508 * Z * t
        + 0.033 * sin(7 * t) * Z,
        0.013,
        w,
        coal,
        29,
    )
traveler(c, 1.792, w)
mesh.finish("A footstep on the White Meridian")
counts = dict(Idle=137, Move=46, Attack=97, Hit=25, Victory=123, Yield=87)


def pose(name, t, p, key, beat):
    def cue(a, b, c, d):
        return beat("Attack", a / 97, b / 97, c / 97, d / 97)

    step = float(name == "Move")
    inhale = cue(1, 21, 29, 47)
    sweep = cue(13, 28, 40, 65)
    vent = cue(27, 47, 47.01, 69)
    recover = cue(50, 63, 68, 97)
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
            -0.008 * breath + 0.089 * inhale - 0.11 * vent + 0.075 * hit,
            -0.009
            - 0.008 * breath
            - 0.037 * step
            - 0.018 * step * cos(2 * p)
            - 0.061 * inhale
            - 0.052 * vent
            - 0.054 * back
            - 0.118 * kneel,
        )
    )
    key("Root", Q(), offset)
    clearance = 0
    for s, (a, k, h) in legs.items():
        phase = p + pi * (s < 0)
        swing = step * max(0, sin(phase))
        to = h + 0.175 * step * cos(phase) * F + 0.124 * swing**2 * Z
        upper, lower, slide = solve(a, k, h, a + offset, to, F + 0.13 * s * X)
        clearance = max(clearance, ((upper @ (k - a)) + slide).dot(F))
        key(f"Thigh.{s}", upper, slide)
        key(f"Shin.{s}", upper.inverted() @ lower)
        key(f"Foot.{s}", lower.inverted())
    key("Hem", Q(X, -max(0, clearance - 0.095) * 1.58))
    turn = Q(
        Z,
        0.033 * breath
        - 0.116 * step * sin(p)
        + -0.421 * inhale
        + 0.37 * vent
        - 0.217 * hit
        + 0.295 * trace,
    ) @ Q(
        X,
        0.019 * sin(p)
        + 0.087 * step
        - 0.124 * inhale
        + 0.186 * vent
        - 0.253 * hit
        + 0.153 * back
        - 0.147 * trace
        + 0.361 * kneel,
    )
    key("Chest", turn)
    key(
        "Head",
        Q(
            Z,
            -0.067
            + 0.088 * breath
            + 0.321 * inhale
            - 0.378 * vent
            + 0.217 * recover
            - 0.423 * trace
            + 0.306 * listen
            + 0.203 * hit,
        )
        @ Q(
            X,
            -0.037
            + 0.028 * sin(2 * p)
            + 0.17 * inhale
            - 0.169 * vent
            + 0.293 * recover
            + 0.213 * back
            - 0.147 * trace
            + 0.316 * bow,
        ),
    )
    key("Dial", Q())
    key(
        "Braid",
        Q(
            X,
            0.065
            + 0.106 * breath
            + 0.247 * step
            + 0.427 * vent
            + 0.194 * hit
            + 0.221 * bow,
        )
        @ Q(
            Y, 0.117 * sin(2 * p) + 0.269 * step * cos(p) + 0.216 * trace - 0.283 * vent
        ),
    )
    for s, (a, k, h) in arms.items():
        key(
            f"Temple.{s}",
            Q(
                X,
                0.043 * breath
                + 0.113 * step
                - 0.068 * inhale
                - 0.156 * vent
                + 0.115 * hit
                - 0.157 * trace,
            )
            @ Q(Y, 0.031 * breath - 0.122 * bow),
        )
        key(
            f"Tail.{s}",
            Q(
                Y,
                -s
                * (
                    0.013
                    + 0.028 * sin(p + s)
                    + 0.145 * step
                    + 0.159 * kneel
                    + 0.074 * hit
                    + 0.124 * vent
                    + 0.063 * inhale
                ),
            )
            @ Q(X, 0.028 + 0.027 * cos(2 * p + s) - 0.096 * step - 0.038 * vent),
        )
        key(
            f"Wind.{s}",
            turn.inverted()
            @ Q(
                Y,
                -s
                * (
                    0.069
                    + 0.036 * sin(2 * p + s)
                    + 0.11 * step
                    + 0.059 * vent
                    + 0.11 * hit
                    + 0.067 * trace
                ),
            )
            @ Q(
                X,
                0.128
                + 0.113 * cos(p + s)
                + 0.231 * step
                + 0.37 * vent
                + 0.187 * recover
                + 0.243 * hit
                + 0.311 * bow,
            ),
        )
        start = chest + turn @ (a - chest)
        if s < 0:
            disp = V(
                (
                    -0.017 * breath
                    - 0.049 * step
                    + 0.276 * inhale
                    + 0.446 * vent
                    - 0.193 * hit
                    - 0.109 * bow,
                    -0.023 * breath
                    - 0.061 * step * cos(p)
                    - 0.138 * inhale
                    - 0.472 * vent
                    - 0.183 * hit
                    - 0.173 * trace
                    - 0.237 * kneel,
                    0.023 * breath
                    + 0.032 * step
                    + 0.361 * inhale
                    + 0.131 * sweep
                    + 0.077 * vent
                    + 0.133 * hit
                    + 0.563 * trace
                    - 0.275 * kneel,
                )
            )
            hand = Q(Z, 0.133 * inhale + 0.051 * vent) @ Q(
                X,
                0.032 * breath
                - 0.087 * step * cos(p)
                - 0.163 * inhale
                - 0.252 * vent
                - 0.118 * hit
                - 0.169 * back
                - 0.082 * trace
                - 0.185 * kneel,
            )
        else:
            disp = V(
                (
                    0.019
                    + 0.022 * breath
                    + 0.124 * step
                    - 0.149 * inhale
                    + 0.321 * vent
                    + 0.114 * hit
                    + 0.104 * kneel,
                    -0.021 * breath
                    + 0.137 * step * cos(p)
                    - 0.296 * inhale
                    - 0.111 * sweep
                    - 0.041 * vent
                    - 0.176 * back
                    - 0.493 * listen
                    - 0.293 * kneel,
                    0.026 * breath
                    + 0.094 * step
                    + 0.24 * inhale
                    + 0.268 * vent
                    + 0.306 * hit
                    + 0.18 * back
                    + 0.596 * listen
                    + 0.091 * kneel,
                )
            )
            hand = Q(Y, 0.148 - 0.425 * inhale + 0.239 * vent - 0.306 * listen) @ Q(
                X,
                -0.082 * breath
                + 0.174 * step * cos(p)
                - 0.358 * inhale
                - 0.469 * vent
                - 0.481 * hit
                - 0.151 * back
                - 0.923 * listen
                - 0.731 * kneel,
            )
        target = h + disp
        d = target - start
        target -= d.normalized() * max(
            0, d.length - (a - k).length - (h - k).length + 0.002
        )
        top, bottom, slide = solve(
            a, k, h, start, target, s * 0.818 * X + 0.567 * Y - 0.669 * Z
        )
        key(f"Arm.{s}", turn.inverted() @ top)
        key(f"Forearm.{s}", top.inverted() @ bottom)
        key(f"Fan.{s}", turn.inverted() @ top.slerp(turn, 0.48))
        key(f"Hand.{s}", hand, target - h)
        if s < 0:
            key("Ring", Q())
            swing = Q(
                X,
                0.069 * sin(2 * p)
                - 0.211 * step * cos(p)
                + 0.139 * inhale
                - 0.198 * vent
                + 0.169 * recover
                - 0.162 * back,
            ) @ Q(Y, 0.088 * sin(p) + 0.179 * inhale - 0.061 * vent + 0.311 * hit)
            key("Lamp", hand.inverted() @ swing)
            key(
                "Shadow",
                Q(
                    Z,
                    -0.124
                    + 0.369 * sin(3 * p)
                    - 0.461 * step
                    + 0.216 * vent
                    - 0.387 * hit,
                ),
            )
            key("Road", swing.inverted())
            b = rig.pose.bones["Road"]
            b.scale = V((1, 1, 1)) * (0.0001 + cue(34, 47, 47.01, 64))
            b.keyframe_insert("scale", frame=round(t * counts[name]))
        else:
            key("Gnomon", Q())


bake(rig, tuple(counts.values()), pose)
